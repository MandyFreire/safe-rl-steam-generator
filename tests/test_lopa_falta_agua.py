"""LOPA e PFDavg da falta de agua: contas do guia refeitas a mao e por sorteio."""
import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from aegis.lopa import sil_exigido
from aegis.lopa_falta_agua import (AFW, ALVO, CAUSA, FALTA_DE_AGUA, caminho,
                                   frequencia_dano, parcelas, pfd, pfd_exata,
                                   pfd_monte_carlo)
from aegis.proof_test import MES
from aegis.sil import faixa_sil
from scripts.lopa_falta_agua import alarme_e_disparo, dois_canais_lendo_alto

EXIGIDA = FALTA_DE_AGUA.pfd_exigida(ALVO)


def test_lopa_a_mao():
    assert CAUSA == pytest.approx(0.0594 + 0.0876)
    assert EXIGIDA == pytest.approx(1e-5 / 0.147)
    assert sil_exigido(EXIGIDA) == 4


def test_pfd_a_mao():
    """Os numeros do guia, passo a passo, sem usar o modulo."""
    p = parcelas()
    assert p["sensores"] == pytest.approx((5.0e-6 * 8760)**2 + 2 * 0.485e-6 * 4380)
    assert p["logica"] == pytest.approx(0.62e-6 * 4380)
    assert p["desligamento"] == pytest.approx((0.5e-6 * 8760)**2 / 3 + 0.05e-6 * 4380)
    assert p["AFW"] == pytest.approx(3.34e-3 + 5.88e-4 + 3.04e-4 + 9.13e-5 + 7 * 8.12e-6)
    assert pfd() == pytest.approx(1.35e-2, abs=0.005e-2) and faixa_sil(pfd()) == 1


def test_exata_e_sorteio_concordam():
    q, erro = pfd_monte_carlo()
    assert abs(q - pfd_exata()) < 4 * erro
    assert pfd_exata() < pfd() < 1.1 * pfd_exata()      # simplificada: conservadora


def test_testar_mais_nao_resolve():
    """So a AFW ja passa do exigido, seja qual for o intervalo de teste."""
    assert AFW.pfd > 60 * EXIGIDA and pfd(MES) > EXIGIDA


def test_so_o_conjunto_completo_chega_ao_alvo():
    f = [frequencia_dano(d, a, b) for _, d, a, b in caminho()]
    assert f == sorted(f, reverse=True)
    assert f[-2] > ALVO > f[-1]


def test_feed_and_bleed_nao_ajuda_sem_disparo():
    assert frequencia_dano(1.0, 0.0, 0.1) == frequencia_dano(1.0, 0.0, 1.0)


@pytest.mark.parametrize("n,esvazia", [(1, False), (2, True)])
def test_dois_transmissores_lendo_alto_cegam_controle_e_protecao(n, esvazia):
    r = dois_canais_lendo_alto(n)
    assert (r["NR"].min() < 20) == esvazia
    assert r["trip_log"] == [] and not r["alarm"].any()


def test_alarme_toca_depois_do_disparo_na_perda_total():
    alarme, disparo = alarme_e_disparo(1.0, 0.0)
    assert alarme > disparo


@pytest.mark.parametrize("kw,esperado", [
    (dict(tau=6 * MES), 8.45e-3), (dict(logica="1oo2"), 1.09e-2),
    (dict(sensores="1oo1"), 2.92e-2)])
def test_respostas_dos_exercicios(kw, esperado):
    assert pfd(**kw) == pytest.approx(esperado, rel=0.005)
