"""Testes da LOPA: exemplo publicado, alvo e falha comum na simulacao."""
import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from aegis.controllers import ThreeElement
from aegis.lopa import (ALVO, HI_HI, PISO_CONTROLE, Camada, Cenario,
                        frequencia_causa_comum, sil_exigido)
from aegis.sensors import SensorFault
from aegis.sil import Componente
from aegis.simulator import run


def test_reproduz_tabela_b_2_da_nog_070():
    """NOG 070 rev. 6, tabela B.2 (p. 156): separador com uma entrada."""
    psv = Camada("PSV", 0.0048)
    gas = Cenario("saida de gas bloqueada", PISO_CONTROLE, 1.0, (psv,))
    liq = Cenario("saida de liquido bloqueada", 0.1, 1.0,
                  (Camada("operador", 0.1), psv))
    assert gas.frequencia(0.0166) == pytest.approx(7.0e-6, abs=0.05e-6)
    assert liq.frequencia(0.0188) == pytest.approx(9.0e-7, abs=0.05e-7)
    assert gas.frequencia(0.0166) + liq.frequencia(0.0188) == pytest.approx(
        8e-6, abs=0.5e-6)


def test_pfd_exigida_leva_exatamente_ao_alvo():
    p = HI_HI.pfd_exigida(ALVO)
    assert HI_HI.frequencia(p) == pytest.approx(ALVO)


def test_risco_abaixo_do_alvo_dispensa_a_sif():
    assert Cenario("raro", 1e-6, 1.0).pfd_exigida(ALVO) == 1.0


@pytest.mark.parametrize("pfd,sil", [(1.0, 0), (5e-2, 1), (5e-3, 2), (5e-4, 3),
                                     (5e-5, 4), (5e-6, 5)])
def test_sil_exigido(pfd, sil):
    assert sil_exigido(pfd) == sil


def test_causa_comum_a_mao():
    t = Componente("t", 1e-6, 0.10)
    assert frequencia_causa_comum(t) == pytest.approx(2 * 0.10 * 1e-6 * 8760)


@pytest.mark.parametrize("kw", [{"causa": 0, "p_dano": 1}, {"causa": 1, "p_dano": 0},
                                {"causa": 1, "p_dano": 1,
                                 "camadas": (Camada("x", 0.0),)}])
def test_rejeita_dados_invalidos(kw):
    with pytest.raises(ValueError):
        Cenario("x", **kw)


@pytest.mark.parametrize("n_canais,transborda", [(1, False), (2, True)])
def test_deriva_comum_cega_controle_e_protecao(n_canais, transborda):
    """Um canal em deriva nao faz diferenca; dois enchem o SG sem trip."""
    f = SensorFault("drift", 60, rate=-0.05)
    r = run(ThreeElement(0.1), duration=1100,
            faults=[f] * n_canais + [None] * (3 - n_canais))
    assert (r["NR"].max() > 100) == transborda
    assert r["trip_log"] == [] and not r["alarm"].any()
