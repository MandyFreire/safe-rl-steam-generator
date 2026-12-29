"""LO-LO de inventario: a falta de agua que o swell esconde, e os limites declarados."""
import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from aegis.plant import PlantParams
from aegis.protection import ModeloInventario, ProtectionSystem, TripSetpoints
from scripts.falta_agua import CARGAS, LIMITES, MANOBRAS, RESTOS, falta, manobra, menor_agua

DT = 0.1
NAN = float("nan")
NORMAL = [50.0] * 3
CHEIA = [1.0] * 3


def drive(rps, nivel, agua, vapor, duracao=30.0, t0=0.0):
    for i in range(int(duracao / DT)):
        rps.scan(nivel, t0 + i * DT, agua, vapor)
    return rps.s


# ------------------------------ eficacia ------------------------------
def test_antes_a_perda_total_a_plena_carga_nao_disparava():
    """O defeito corrigido: a agua chega ao piso do modelo e nada dispara."""
    r = falta(inventario_baixo=False)
    assert r["trips"] == [] and r["agua"].min() <= -50 and r["nivel"].min() > 20


def test_perda_total_a_plena_carga_dispara_em_segundos():
    r = falta()
    t, motivo = r["trips"][0]
    assert t < 8 and "LO-LO INVENTARIO" in motivo and r["agua"].min() > 10


@pytest.mark.parametrize("carga", CARGAS)
@pytest.mark.parametrize("resto", RESTOS)
def test_a_agua_fica_dentro_da_faixa(carga, resto):
    assert falta(carga, resto)["agua"].min() > 0


@pytest.mark.parametrize("kw", [k for _, k in LIMITES[:4]], ids=[n for n, _ in LIMITES[:4]])
def test_limites_declarados(kw):
    assert menor_agua(**kw)[0] > 0


def test_erro_de_vazao_de_10_por_cento_passa_do_fundo_da_faixa():
    """Limite conhecido, documentado; ainda assim melhor que so o nivel."""
    kw = LIMITES[4][1]
    v = menor_agua(**kw)[0]
    assert menor_agua(inventario_baixo=False)[0] < v < 0


# ------------------------------- logica -------------------------------
def test_antecipacao_vem_da_resposta_e_do_vapor():
    assert ModeloInventario().antecipacao_falta == pytest.approx(
        TripSetpoints().response_time + PlantParams().tau_steam)


@pytest.mark.parametrize("par", [(0, 1), (0, 2), (1, 2)])
def test_dois_canais_desligam_o_reator_e_abrem_a_afw(par):
    agua = [0.0 if i in par else 1.0 for i in range(3)]
    s = drive(ProtectionSystem(dt=DT), NORMAL, agua, CHEIA)
    assert s.reactor_trip and s.afw_actuated and not s.turbine_trip


@pytest.mark.parametrize("canal", range(3))
def test_um_canal_nao_dispara(canal):
    agua = [0.0 if i == canal else 1.0 for i in range(3)]
    s = drive(ProtectionSystem(dt=DT), NORMAL, agua, CHEIA)
    assert s.votes_inv_lo == 1 and not s.reactor_trip


def test_vazao_errada_nao_desliga_o_lo_lo_de_nivel():
    s = drive(ProtectionSystem(dt=DT), [15.0] * 3, [1.2] * 3, [0.4] * 3)
    assert s.votes_inv_lo == 0 and s.reactor_trip


def test_sinal_perdido_poe_o_canal_em_trip():
    um = drive(ProtectionSystem(dt=DT), [NAN, 50.0, 50.0], CHEIA, CHEIA)
    assert um.votes_inv_lo == 1 and not um.reactor_trip
    dois = drive(ProtectionSystem(dt=DT), [NAN, NAN, 50.0], CHEIA, CHEIA)
    assert dois.reactor_trip and dois.afw_actuated


def test_respeita_o_tempo_de_resposta():
    rps = ProtectionSystem(dt=DT)
    drive(rps, [14.0, 14.0, 50.0], CHEIA, CHEIA, duracao=0.9)
    assert rps.s.votes_inv_lo == 2 and not rps.s.reactor_trip
    drive(rps, [14.0, 14.0, 50.0], CHEIA, CHEIA, duracao=0.5, t0=0.9)
    assert rps.s.reactor_trip


def test_sem_vazoes_so_o_nivel_atua():
    rps = ProtectionSystem(dt=DT)
    for i in range(300):
        s = rps.scan(NORMAL, i * DT)
    assert not rps.tripped and s.inventario_lo == []


# --------------------------- disparo indevido ---------------------------
@pytest.mark.parametrize("nome,seg", MANOBRAS, ids=[n for n, _ in MANOBRAS])
@pytest.mark.parametrize("erro", [0.0, 0.05])
def test_manobras_nao_disparam(nome, seg, erro):
    menor, trips = manobra(seg, erro, sementes=(0, 1))
    assert trips == 0 and menor > TripSetpoints().lo_inv


def test_erro_de_vazao_de_10_por_cento_causa_disparo_falso():
    """Limite conhecido: degrau de carga de 50 pontos em 1 s."""
    assert manobra(MANOBRAS[2][1], 0.10, sementes=(0,))[1] > 0
