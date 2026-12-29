"""Falta de agua com o alvo original: contas dos casos, terceiro trem e alarme."""
import os
import sys
from dataclasses import replace

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from aegis import ProtecaoDupla, ThreeElement, run
from aegis.falta_agua_sil3 import ALVO_SIL3, sorteio
from aegis.falta_agua_sil3 import ESCOLHIDO as SIL3
from aegis.falta_agua_sil4 import (ALVO, BARRAS, CASOS, ESCOLHIDO, EXIGIDA,
                                   PARTIDA, PRIMEIRO, limites, variacoes)
from aegis.lopa import sil_exigido
from aegis.proof_test import NA_PARADA
from aegis.sil import faixa_sil
from scripts.falta_agua_sil3 import DOIS_ALTOS, DOIS_BAIXOS, perda
from scripts.falta_agua_sil4 import NOMES_VAR, ROTULOS, TRES, alarme


# --------------------------------- contas ----------------------------------
def test_o_alvo_e_o_original():
    assert ALVO == 1e-5 and EXIGIDA == pytest.approx(6.8e-5, rel=0.01)
    assert sil_exigido(EXIGIDA) == 4


def test_parte_do_projeto_da_etapa_anterior():
    """Mesmos disparos; a conta agora soma as barras e o trem que fecha junto."""
    assert PARTIDA.disparos() == SIL3.disparos()
    a, b, _ = SIL3.disparos()
    assert PARTIDA.pfd == pytest.approx(SIL3.pfd + BARRAS + (a + b) * 4.38e-3, rel=1e-3)
    assert PARTIDA.dano() < ALVO_SIL3       # a conclusao do SIL 3 continua valendo


def test_correcao_derruba_o_caso_10():
    """O caso que passava no limite do SIL 3 nao passa com o trem que fecha junto."""
    c = replace(PARTIDA, logica="1oo1", plano=NA_PARADA)
    assert ALVO_SIL3 < c.dano() < 1.15e-4


def test_escolhido_a_mao():
    """Contas do documento, com os numeros arredondados que estao la."""
    a, b, _ = ESCOLHIDO.disparos()
    assert a == pytest.approx(8.6e-4, rel=0.01) and b == pytest.approx(1.68e-3, rel=0.01)
    disparos = 0.147 * (1.65e-6 + 0.02 * 8.6e-4 + 1.2e-6)
    agua = 0.147 * 8.12e-5 * 0.1 + (0.147 * 2.54e-3 + 6.9e-5) * 4.38e-3 * 0.1
    medicao = 3.3e-3 * (0.02 + 8.6e-4) * (0.02 + 1.68e-3)
    for conta, parte in zip((disparos, agua, medicao), ESCOLHIDO.partes().values()):
        assert conta == pytest.approx(parte, rel=0.02)
    assert ESCOLHIDO.dano() == pytest.approx(5.8e-6, rel=0.01)


def test_quais_casos_atendem_ao_risco():
    atende = [i for i, c in enumerate(CASOS, PRIMEIRO) if c.dano() <= ALVO]
    assert atende == [17, 18] and CASOS[7] is ESCOLHIDO
    assert len(ROTULOS) == len(CASOS) and len(NOMES_VAR) == len(variacoes())


def test_a_funcao_sozinha_nao_chega_ao_sil_4():
    """O risco cabe no alvo; a PFDavg de disparo + AFW, em nenhum caso."""
    assert all(c.pfd > EXIGIDA for c in CASOS)
    assert faixa_sil(ESCOLHIDO.pfd) == 3


def test_sorteio_concorda():
    q, erro = sorteio(12_000_000, caso=ESCOLHIDO)
    a, b, juntos = ESCOLHIDO.disparos()
    conta = juntos + ESCOLHIDO.sem_agua + (a + b) * ESCOLHIDO.um_trem_so
    assert abs(q - conta) < 4 * erro


def test_o_que_quebra_o_resultado():
    falha = {n for n, c, causa in variacoes() if c.dano(causa) > ALVO}
    assert len(falha) == 8 and len(variacoes()) == 12
    m = limites()
    assert 0.03 < m["falha comum entre sistemas"] < 0.035
    assert 3e-4 < m["AFW"] < 5.06e-4 and 0.35 < m["feed and bleed"] < 0.45


# -------------------------------- simulacao --------------------------------
@pytest.mark.parametrize("kw", [
    dict(trens=TRES), dict(trens=(0.0, 0.0, 1.0)),
    dict(trens=TRES, a_ativo=False), dict(trens=TRES, b_ativo=False),
    dict(trens=TRES, falhas_a=DOIS_ALTOS), dict(trens=TRES, falhas_b=DOIS_ALTOS)])
@pytest.mark.parametrize("carga,resto", [(1.0, 0.0), (1.0, 0.9)])
def test_agua_nao_sai_da_faixa(kw, carga, resto):
    r = perda(carga, resto, **kw)
    assert r["trips"] and r["agua"].min() > 0


def test_terceiro_trem_nao_enche_mais_depressa():
    """Dois transmissores presos no baixo: o terceiro trem segue o outro sistema."""
    dois, tres = (perda(0.4, 0.0, duracao=600, falhas_a=DOIS_BAIXOS, trens=t)
                  for t in ((1.0, 1.0), TRES))
    cheio = [r["t"][(r["agua"] >= 100).argmax()] for r in (dois, tres)]
    assert cheio[1] > 0.8 * cheio[0]


def test_alarme_so_quando_a_afw_falha():
    trip, chamou = alarme(duracao=500)
    assert 300 < chamou - trip < 360
    assert alarme(trens=(1.0, 0.0, 0.0), duracao=500)[1] is None


def test_run_aceita_tres_trens():
    r = run(ThreeElement(0.1), duration=20, dupla=True, trens=TRES)
    assert not r["trip_log"]
    with pytest.raises(ValueError):
        ProtecaoDupla(trens=(1.0,))
