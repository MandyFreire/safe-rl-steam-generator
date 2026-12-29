"""Falta de agua com alvo de SIL 3: contas do historico e a protecao dupla."""
import os
import sys

import numpy as np
import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from aegis import ProtecaoDupla, ThreeElement, run
from aegis.falta_agua_sil3 import (AFW_DOIS_TRENS, ALVO_SIL3, CASOS, ESCOLHIDO,
                                   EXIGIDA, dano_por_medicao, dano_total,
                                   sorteio, variacoes)
from aegis.lopa import sil_exigido
from aegis.lopa_falta_agua import CAUSA, pfd
from aegis.sil import faixa_sil
from scripts.falta_agua_sil3 import (ROTULOS, SITUACOES, controle_enganado,
                                     num, perda)


# --------------------------------- contas ----------------------------------
def test_alvo_pede_sil_3():
    assert EXIGIDA == pytest.approx(1e-4 / 0.147)
    assert sil_exigido(EXIGIDA) == 3


def test_caso_de_hoje_e_o_do_guia():
    """Os dados nao mudaram: o primeiro caso repete a PFDavg ja publicada."""
    assert CASOS[0].pfd == pytest.approx(pfd(), rel=1e-4)


def test_escolhido_a_mao():
    """Teste anual no diverso, trimestral no principal; contas do documento."""
    principal, diverso, juntos = ESCOLHIDO.disparos()
    assert diverso == pytest.approx(6.17e-3 + 2.72e-3 + 0.23e-3, rel=0.005)
    produto = principal * diverso
    # a media do produto fica entre o produto das medias e 4/3 dele
    assert produto < juntos - 0.02 * principal < 4 / 3 * produto
    assert ESCOLHIDO.pfd == pytest.approx(juntos + AFW_DOIS_TRENS)
    assert faixa_sil(ESCOLHIDO.pfd) == 3 and ESCOLHIDO.pfd < EXIGIDA / 2


def test_sorteio_concorda():
    q, erro = sorteio()
    assert abs(q - ESCOLHIDO.pfd) < 4 * erro


def test_quais_casos_atendem():
    """Na PFDavg passam tres; contando a medicao em comum, so os dois ultimos."""
    assert [i for i, c in enumerate(CASOS, 1) if c.pfd <= EXIGIDA] == [8, 10, 11]
    assert [i for i, c in enumerate(CASOS, 1) if dano_total(c) <= ALVO_SIL3] == [10, 11]
    assert CASOS[-1] is ESCOLHIDO and len(CASOS) == len(ROTULOS)


def test_sem_separar_a_medicao_nao_atende():
    assert dano_total(ESCOLHIDO, separada=False) > ALVO_SIL3
    assert dano_por_medicao(True) < dano_por_medicao(False) / 5


def test_o_alvo_antigo_continua_sem_ser_atendido():
    """O SIL 4 fica para depois: com 1e-5 o projeto novo ainda nao passa."""
    assert ESCOLHIDO.pfd > 1e-5 / CAUSA


def test_so_duas_variacoes_quebram_o_resultado():
    falha = [n for n, c, causa in variacoes() if c.pfd > ALVO_SIL3 / causa]
    assert len(falha) == 2 and "25 %" in falha[0] and "AFW" in falha[1]


# -------------------------------- simulacao --------------------------------
@pytest.mark.parametrize("nome,kw", SITUACOES)
@pytest.mark.parametrize("carga,resto", [(1.0, 0.0), (1.0, 0.9), (0.1, 0.0)])
def test_uma_falha_nao_esvazia_o_gerador(nome, kw, carga, resto):
    r = perda(carga, resto, **kw)
    assert r["trips"] and r["agua"].min() > 0


def test_sem_nenhum_disparo_o_gerador_esvazia():
    r = perda(a_ativo=False, b_ativo=False)
    assert not r["trips"] and r["agua"].min() == -50


def test_um_disparo_chama_os_dois_trens():
    r = perda(a_ativo=True, b_ativo=True)
    assert r["afw"].max() > 0.09 * 1.2          # mais que um trem sozinho


def test_transmissores_de_a_presos_nao_fecham_o_trem_de_b():
    from scripts.agua_auxiliar import travado
    dois = [travado("alto"), travado("alto"), None]
    r = perda(0.4, 0.0, duracao=1200, falhas_a=dois)
    assert r["agua"].min() > 0 and r["afw"][-1] > 0


@pytest.mark.parametrize("dupla,atua", [(False, False), (True, True)])
def test_controle_enganado(dupla, atua):
    r = controle_enganado(dupla)
    assert bool(r["trip_log"]) == atua
    assert (r["NR"].min() > 0) == atua


def test_controle_e_sistema_a_enganados_juntos():
    r = controle_enganado(True, tambem_a=True)
    assert "B: LO-LO" in r["trip_log"][0][1] and r["NR"].min() > 0


def test_operacao_normal_nao_muda():
    """Sem defeito, a planta se comporta igual com a protecao nova."""
    a, b = (run(ThreeElement(0.1), duration=200, dupla=d) for d in (False, True))
    assert np.array_equal(a["NR"], b["NR"]) and not b["trip_log"]


def test_dupla_exige_inventario():
    with pytest.raises(ValueError):
        run(ThreeElement(0.1), duration=1, dupla=True, voting="1oo1")


def test_sistemas_nao_se_acionam_sem_motivo():
    p = ProtecaoDupla()
    leitura = ([50.0] * 3, [1.0] * 3, [1.0] * 3)
    for i in range(100):
        p.scan(leitura, leitura, i * 0.1)
    assert not p.tripped and p.s.afw_abertura == 0 and num(6.8e-4) == "6,8·10⁻⁴"
