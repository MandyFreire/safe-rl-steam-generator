"""HI-HI de inventario: a protecao em carga parcial e os limites declarados."""
import os
import sys

import numpy as np
import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from aegis import ThreeElement, run, sequence
from aegis.lopa import ALVO, HI_HI
from aegis.plant import PlantParams
from aegis.proof_test import BOMBAS, NA_PARADA, TRIMESTRAL, pfd_plano
from aegis.protection import ModeloInventario, ProtectionSystem
from aegis.sil import HORAS_POR_ANO, Subsistema, faixa_sil, sif_inventario
from scripts.carga_parcial import CARGAS, maior_agua
from scripts.srs_hi_hi import ensaio

DT = 0.1
NORMAL = [50.0] * 3


def drive(rps, nivel, agua, vapor, duracao=30.0, t0=0.0):
    for i in range(int(duracao / DT)):
        rps.scan(nivel, t0 + i * DT, agua, vapor)
    return rps.s


# ------------------------------ eficacia ------------------------------
def test_so_o_nivel_nao_segura_carga_parcial():
    """O defeito corrigido: tarde demais a 70 %, nunca a 10 %."""
    assert maior_agua(0.7, inventario=False) > 100
    assert ensaio(1.1, 5, -2, carga=0.1)["t_trip"] is None


@pytest.mark.parametrize("carga", CARGAS)
def test_inventario_segura_a_valvula_toda_aberta(carga):
    assert maior_agua(carga, sementes=(0, 1, 2)) < 100


@pytest.mark.parametrize("abertura", [0.5, 0.6, 0.7, 0.9])
def test_inventario_segura_aberturas_parciais(abertura):
    assert maior_agua(0.4, abertura=abertura) < 100


@pytest.mark.parametrize("kw", [
    dict(fechamento=7),
    dict(vies_agua=-0.05, vies_vapor=0.05),
    dict(planta=dict(K_sw=110.0)),
    dict(planta=dict(tau_sw=8.0)),
])
def test_limites_declarados(kw):
    assert max(maior_agua(q, **kw) for q in (0.05, 0.4, 1.0)) < 100


def test_erro_de_vazao_de_15_por_cento_passa_do_limite():
    """Limite conhecido, documentado na SRS."""
    assert max(maior_agua(q, vies_agua=-0.10, vies_vapor=0.05) for q in CARGAS) > 100


# ------------------------------- logica -------------------------------
def test_constantes_sao_as_da_planta_nominal():
    p, m = PlantParams(), ModeloInventario()
    assert (m.K_m, m.K_sw, m.tau_sw) == (p.K_m, p.K_sw, p.tau_sw)


@pytest.mark.parametrize("par", [(0, 1), (0, 2), (1, 2)])
def test_dois_canais_de_vazao_disparam(par):
    agua = [1.2 if i in par else 0.4 for i in range(3)]
    s = drive(ProtectionSystem(dt=DT), NORMAL, agua, [0.4] * 3)
    assert s.turbine_trip and s.fw_isolated and not s.reactor_trip


@pytest.mark.parametrize("canal", range(3))
def test_um_canal_de_vazao_nao_dispara(canal):
    agua = [1.2 if i == canal else 0.4 for i in range(3)]
    s = drive(ProtectionSystem(dt=DT), NORMAL, agua, [0.4] * 3)
    assert s.votes_inv == 1 and not s.turbine_trip


def test_sinal_perdido_poe_o_canal_em_trip():
    nan = float("nan")
    um = drive(ProtectionSystem(dt=DT), NORMAL, [nan, 1.0, 1.0], [1.0] * 3)
    assert um.votes_inv == 1 and not um.turbine_trip
    dois = drive(ProtectionSystem(dt=DT), NORMAL, [nan, 1.0, 1.0], [1.0, nan, 1.0])
    assert dois.turbine_trip


def test_vazao_errada_nao_desliga_o_hi_hi_de_nivel():
    s = drive(ProtectionSystem(dt=DT), [85.0] * 3, [0.0] * 3, [1.2] * 3)
    assert s.votes_inv == 0 and s.turbine_trip


def test_respeita_o_tempo_de_resposta():
    rps = ProtectionSystem(dt=DT)
    drive(rps, [90.0, 90.0, 50.0], [1.0] * 3, [1.0] * 3, duracao=0.9)
    assert rps.s.votes_inv == 2 and not rps.s.turbine_trip
    drive(rps, [90.0, 90.0, 50.0], [1.0] * 3, [1.0] * 3, duracao=0.5, t0=0.9)
    assert rps.s.turbine_trip


def test_rearme_nao_esquece_a_agua_escondida():
    rps = ProtectionSystem(dt=DT)
    drive(rps, NORMAL, [1.2] * 3, [0.4] * 3)
    rps.manual_reset()
    assert not rps.tripped
    drive(rps, NORMAL, [0.4] * 3, [0.4] * 3, duracao=2.0, t0=30.0)
    assert rps.s.turbine_trip, "a agua acumulada ainda esta la"


def test_exige_as_duas_vazoes():
    with pytest.raises(ValueError):
        ProtectionSystem(dt=DT).scan(NORMAL, 0.0, q_agua=[1.0] * 3)


# --------------------------- disparo indevido ---------------------------
@pytest.mark.parametrize("seg", [
    [(100, 250, 1.0, 0.65), (300, 450, 0.65, 1.0)],
    [(120, 145, 1.0, 0.45), (300, 360, 0.45, 0.95)],
    [(60, 61, 1.0, 0.5)],
])
def test_manobras_de_carga_nao_disparam(seg):
    r = run(ThreeElement(DT, 0.025, 0.0003, 0.15), duration=500, load=sequence(seg))
    assert r["trip_log"] == [] and np.nanmax(r["inv"]) < 80


# -------------------------------- PFDavg --------------------------------
def test_pfd_do_canal_com_tres_transmissores_a_mao():
    s = sif_inventario().subsistemas[0]
    lam, T = (1.9 + 1.4 + 1.4) * 1e-6, HORAS_POR_ANO
    assert isinstance(s, Subsistema) and s.lam == pytest.approx(lam)
    assert sif_inventario().parcelas(T)["sensores"] == pytest.approx(
        (lam * T)**2 + 2 * 0.1 * lam * T / 2)


def test_pfd_do_caminho_de_carga_parcial_ainda_nao_atende():
    """Achado da SRS: o disparo existe, mas a PFDavg dele passa da exigida."""
    exigida = HI_HI.pfd_exigida(ALVO)
    assert faixa_sil(sif_inventario().pfd(HORAS_POR_ANO)) == 1
    assert pfd_plano(sif_inventario("1oo2"), TRIMESTRAL, NA_PARADA, BOMBAS) > exigida
