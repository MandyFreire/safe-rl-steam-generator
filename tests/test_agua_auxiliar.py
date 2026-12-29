"""Agua auxiliar depois do trip: os dois lados, nao encher demais e nao secar."""
import os
import sys
from itertools import product

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from aegis import MisguidedAgent, run, sequence
from aegis.protection import ProtectionSystem, TripSetpoints
from scripts.agua_auxiliar import CALORES, CASOS, ensaio, travado

DT = 0.1
NAN = float("nan")
CURTO = 1500        # s; bastam para encher (antes da correcao) e estabilizar


def drive(rps, nivel, duracao=5.0, t0=0.0):
    for i in range(int(duracao / DT)):
        rps.scan(nivel, t0 + i * DT)
    return rps.s


def atuada():
    """Protecao logo depois de um LO-LO."""
    rps = ProtectionSystem(dt=DT)
    s = drive(rps, [10.0] * 3)
    assert s.afw_actuated and s.afw_abertura == 1.0
    return rps


# --------------------------- os dois lados ----------------------------
def test_antes_a_afw_enchia_sem_limite():
    assert ensaio(modo="antigo", duracao=CURTO)["maximo"] > 100


@pytest.mark.parametrize("nome,kw", CASOS, ids=[n for n, _ in CASOS])
def test_nao_enche_nem_seca(nome, kw):
    r = ensaio(duracao=CURTO, **kw)
    assert r["t_afw"] is not None and r["maximo"] < 80
    assert r["min_final"] > 20


@pytest.mark.parametrize("vapor", CALORES)
def test_repoe_o_calor_residual(vapor):
    r = ensaio(vapor=vapor, duracao=CURTO)
    assert r["maximo"] < 80 and r["min_final"] > 20
    assert r["manobras"] == [], "com o regulador bom, o isolamento nao atua"


def test_nao_piora_a_queda_inicial():
    """O fundo da queda e do evento, nao da regulacao."""
    a, b = (ensaio(modo=m, duracao=300) for m in ("antigo", "novo"))
    assert b["minimo"] == pytest.approx(a["minimo"], abs=0.1)


def test_isolamento_cobre_o_regulador_emperrado_aberto():
    r = ensaio(modo="aberto", duracao=CURTO)
    textos = [m for _, m in r["manobras"]]
    assert any("isolada" in m for m in textos) and any("reaberta" in m for m in textos)


def test_no_simulador_completo_o_agente_sozinho_nao_enche():
    r = run(MisguidedAgent(DT), duration=800,
            load=sequence([(120, 145, 1.0, 0.45), (500, 560, 0.45, 0.95)]))
    assert r["reactor_trip"].any() and r["NR"][-1] < 65


# ------------------------------- logica -------------------------------
def test_sem_lo_lo_a_afw_nao_abre():
    s = drive(ProtectionSystem(dt=DT), [30.0] * 3)
    assert not s.afw_actuated and s.afw_abertura == 0.0


@pytest.mark.parametrize("nivel,abertura", [(20, 1), (35, 1), (50, 0.5), (65, 0), (69, 0)])
def test_curva_do_regulador(nivel, abertura):
    s = drive(atuada(), [float(nivel)] * 3, t0=5.0)
    assert s.afw_abertura == pytest.approx(abertura) and not s.afw_isolada


@pytest.mark.parametrize("par", [(0, 1), (0, 2), (1, 2)])
def test_dois_canais_isolam_e_dois_reabrem(par):
    rps = atuada()
    drive(rps, [75.0 if i in par else 50.0 for i in range(3)], t0=5.0)
    assert rps.s.afw_isolada
    drive(rps, [30.0 if i in par else 50.0 for i in range(3)], t0=10.0)
    assert not rps.s.afw_isolada and rps.s.afw_actuated


@pytest.mark.parametrize("canal", range(3))
def test_um_canal_nao_isola_nem_reabre(canal):
    rps = atuada()
    drive(rps, [75.0 if i == canal else 50.0 for i in range(3)], t0=5.0)
    assert not rps.s.afw_isolada
    drive(rps, [75.0] * 3, t0=10.0)
    assert rps.s.afw_isolada
    drive(rps, [30.0 if i == canal else 50.0 for i in range(3)], t0=15.0)
    assert rps.s.afw_isolada


def test_isolamento_respeita_o_tempo_de_resposta():
    rps = atuada()
    drive(rps, [75.0] * 3, duracao=0.9, t0=5.0)
    assert not rps.s.afw_isolada
    drive(rps, [75.0] * 3, duracao=0.5, t0=5.9)
    assert rps.s.afw_isolada


def test_sinal_perdido_pede_agua():
    rps = atuada()
    drive(rps, [75.0] * 3, t0=5.0)
    assert rps.s.afw_isolada
    s = drive(rps, [NAN, NAN, 75.0], t0=10.0)
    assert not s.afw_isolada and s.afw_abertura == 1.0


def test_fechar_e_abrir_nunca_sao_votados_juntos():
    """Exaustivo: 7 leituras por canal, em dois passos (pega a histerese)."""
    leituras = (NAN, 10.0, 34.0, 36.0, 50.0, 69.0, 75.0)
    for antes, depois in product(product(leituras, repeat=3), repeat=2):
        rps = ProtectionSystem(dt=DT)
        for y in (antes, depois):
            s = rps.scan(list(y), 0.0)
            assert not (s.votes_afw_fecha >= 2 and s.votes_afw_abre >= 2)


def test_limites_ficam_abaixo_do_hi_hi():
    sp = TripSetpoints()
    assert sp.lo_lo < sp.afw_plena < sp.afw_nula < sp.afw_isola < sp.hi_hi


# ------------------------- limites conhecidos -------------------------
def test_dois_transmissores_presos_no_alto_secam_o_gerador():
    """Falha comum: documentada em docs/agua_auxiliar.md."""
    r = ensaio(falha_apos_afw=[travado("alto"), travado("alto"), None], duracao=CURTO)
    assert r["max_final"] < 0


def test_falta_total_de_agua_a_plena_carga_engana_o_lo_lo():
    """Ja existia: a agua chega ao piso do modelo (-50) e o LO-LO nao disparou."""
    r = ensaio(carga=1.0, agua=0.0, duracao=300)
    assert r["t_afw"] is None and r["agua"].min() <= -50
