"""Testes do plano de proof test: casos conhecidos e requisitos da SRS."""
import os
import sys
from dataclasses import replace

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from aegis.lopa import ALVO, HI_HI
from aegis.proof_test import (BOMBAS, MES, NA_PARADA, TRIMESTRAL, Plano,
                              parcelas, pfd_plano, proposta)
from aegis.sil import TRANSMISSOR_CONS, VALVULA_CONS, Componente, sif_hi_hi
from scripts.srs_hi_hi import pior_pico

EXIGIDA = HI_HI.pfd_exigida(ALVO)


@pytest.mark.parametrize("tau", [3, 12])
def test_teste_perfeito_repete_o_calculo_de_sil(tau):
    p = Plano(None, 0.0, tau * MES)
    s = sif_hi_hi()
    assert pfd_plano(s, p, p) == pytest.approx(s.pfd(tau * MES), rel=1e-4)


@pytest.mark.parametrize("tc", [0.6, 0.9])
def test_cobertura_parcial_repete_o_calculo_de_sil(tc):
    """Teste parcial + completo = formula fechada com vida igual a parada."""
    p = Plano(3 * MES, tc, 12 * MES)
    s = sif_hi_hi()
    assert pfd_plano(s, p, p) == pytest.approx(s.pfd(3 * MES, tc, 12 * MES), rel=1e-4)


def test_fracao_nunca_revelada_repete_o_calculo_com_vida_util():
    p = Plano(None, 0.0, 12 * MES, oculta=0.1)
    s = sif_hi_hi()
    assert pfd_plano(s, p, p) == pytest.approx(s.pfd(12 * MES, 0.9), rel=1e-4)


def test_segundo_caminho_a_mao():
    """Integral de [(l h)**2 + b h] * m h em [0, T], dividida por T."""
    s, m = proposta(), 1e-5
    v, T = s.subsistemas[2], NA_PARADA.parada
    com = parcelas(s, TRIMESTRAL, NA_PARADA, Componente("x", m), 0.0)["valvulas"]
    assert com == pytest.approx(m * (v.lam**2 * T**3 / 4 + v.lam_ccf * T**2 / 3),
                                rel=1e-3)


def test_srs_so_a_proposta_completa_cumpre_a_pfd_exigida():
    assert pfd_plano(sif_hi_hi(), TRIMESTRAL, TRIMESTRAL) > EXIGIDA
    assert pfd_plano(sif_hi_hi(), TRIMESTRAL, NA_PARADA, BOMBAS) > EXIGIDA
    assert pfd_plano(proposta(), TRIMESTRAL, NA_PARADA) > EXIGIDA
    assert pfd_plano(proposta(), TRIMESTRAL, NA_PARADA, BOMBAS) < EXIGIDA


def test_srs_proposta_resiste_a_dados_conservadores():
    s = proposta(transmissor=TRANSMISSOR_CONS, valvula=VALVULA_CONS)
    assert pfd_plano(s, TRIMESTRAL, NA_PARADA, BOMBAS) < EXIGIDA


def test_srs_tempo_de_resposta():
    """5 s de fechamento e 2 % de erro seguram 20 % de excesso, nao 30 %."""
    assert pior_pico(0.20, 5, -2) < 100
    assert pior_pico(0.30, 5, -2) > 100


@pytest.mark.parametrize("kw", [{"parcial": 13 * MES}, {"cobertura": 1.1},
                                {"oculta": 0.2}, {"parada": 0}])
def test_rejeita_plano_invalido(kw):
    with pytest.raises(ValueError):
        replace(TRIMESTRAL, **kw)
