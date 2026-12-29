"""
Testes da PFDavg: exemplo publicado, metodo exato e Monte Carlo.
"""
import os
import sys

import numpy as np
import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from aegis.sil import (Componente, SIF, Subsistema, SOLENOIDE, VALVULA,
                       faixa_sil, intervalo_maximo, pfd_exata,
                       pfd_simplificada, sif_hi_hi)

ANO = 8760.0


def sub(votacao, lam=2e-6, beta=0.1):
    return Subsistema("x", votacao, (Componente("c", lam, beta),))


# ------------------------ exemplo publicado ------------------------
def test_reproduz_tabela_a_6_1_da_nog_070():
    """
    NOG 070 rev. 6, tabela A.6.1 (p. 89): 1 transmissor de pressao, logica
    PSD e 2 valvulas 1oo2 com solenoides. Total publicado: 4,4e-3.
    A PFD da logica (1,2e-3) e dada pela propria tabela.
    """
    pt = pfd_simplificada(sub("1oo1", 0.48e-6), ANO)
    valv = Subsistema("v", "1oo2", (SOLENOIDE, VALVULA))
    assert pt == pytest.approx(2.1e-3, abs=0.05e-3)
    # independente 1,7e-4 + CCF valvulas 8,1e-4 + CCF solenoides 9,2e-5
    assert pfd_simplificada(valv, ANO) == pytest.approx(1.072e-3, rel=0.01)
    assert pt + 1.2e-3 + pfd_simplificada(valv, ANO) == pytest.approx(
        4.4e-3, abs=0.05e-3)


# ------------------- simplificada contra exata ---------------------
@pytest.mark.parametrize("votacao", ["1oo1", "1oo2", "2oo3"])
def test_simplificada_e_conservadora_e_converge_para_a_exata(votacao):
    s = sub(votacao)
    for tau in (ANO / 4, ANO, 5 * ANO):
        assert pfd_simplificada(s, tau) >= pfd_exata(s, tau)
    # erro relativo some quando lam*tau -> 0
    assert pfd_simplificada(s, 10.0) == pytest.approx(pfd_exata(s, 10.0),
                                                      rel=1e-3)


def test_beta_zero_recupera_as_formulas_classicas():
    x = 2e-6 * ANO
    assert pfd_simplificada(sub("1oo2", beta=0), ANO) == pytest.approx(x**2 / 3)
    assert pfd_simplificada(sub("2oo3", beta=0), ANO) == pytest.approx(x**2)


# --------------------- cobertura do proof test ---------------------
def test_cobertura_parcial_em_1oo1_segue_a_formula_da_nog_070():
    """D.1.5.2: PFD = tc * lam * tau/2 + (1 - tc) * lam * T/2."""
    lam, T = 2e-6, 15 * ANO
    esperado = 0.7 * lam * ANO / 2 + 0.3 * lam * T / 2
    assert pfd_simplificada(sub("1oo1", lam), ANO, 0.7, T) == pytest.approx(esperado)


@pytest.mark.parametrize("votacao", ["1oo1", "1oo2", "2oo3"])
def test_cobertura_parcial_converge_para_a_exata(votacao):
    s = sub(votacao, lam=1e-9)
    sif = SIF("x", (s,))
    assert pfd_simplificada(s, ANO, 0.6) == pytest.approx(
        sif.pfd_exata(ANO, 0.6), rel=1e-3)


def test_cobertura_zero_equivale_a_nunca_testar():
    s = sub("2oo3")
    assert pfd_simplificada(s, ANO, 0.0, 15 * ANO) == pytest.approx(
        pfd_simplificada(s, 15 * ANO))


def test_intervalo_maximo_e_a_fronteira_da_faixa_sil_2():
    sif = sif_hi_hi()
    tau = intervalo_maximo(sif)
    assert sif.pfd(0.99 * tau) < 1e-2 < sif.pfd(1.01 * tau)


# --------------------------- Monte Carlo ---------------------------
def _canais_falhos(rng, s, n, t):
    """Sorteia choques individuais, de par e de trio; devolve falhas em t."""
    N = int(s.votacao[-1])
    falho = np.zeros((n, N), bool)
    for c in s.canal:
        def choque(taxa, canais):
            falho[np.ix_(rng.exponential(1 / taxa, n) < t, canais)] = True
        b = c.beta * c.lam_du
        if N == 1:
            choque(c.lam_du, [0])
        elif N == 2:
            for i in range(2):
                choque(c.lam_du - b, [i])
            choque(b, [0, 1])
        else:
            for i in range(3):
                choque(c.lam_du - 1.5 * b, [i])
            for par in ([0, 1], [0, 2], [1, 2]):
                choque(b / 2, par)
            choque(b / 2, [0, 1, 2])
    return falho.sum(axis=1)


def test_monte_carlo_confirma_a_sif_completa():
    """
    Uma demanda por historia, em instante uniforme dentro de tau. Taxas
    dez vezes maiores para ter falhas suficientes; compara com a exata.
    """
    base = sif_hi_hi()
    sif = SIF("x10", tuple(
        Subsistema(s.nome, s.votacao, tuple(
            Componente(c.nome, 10 * c.lam_du, c.beta) for c in s.canal))
        for s in base.subsistemas))
    rng, n, blocos = np.random.default_rng(11), 2000, 400
    falhas = 0
    for t in (np.arange(blocos) + 0.5) / blocos * ANO:   # t estratificado
        perdida = np.zeros(n, bool)
        for s in sif.subsistemas:
            M, N = int(s.votacao[0]), int(s.votacao[-1])
            perdida |= _canais_falhos(rng, s, n, t) > N - M
        falhas += perdida.sum()
    p = falhas / (n * blocos)
    erro = np.sqrt(p * (1 - p) / (n * blocos))
    assert abs(p - sif.pfd_exata(ANO)) < 4 * erro


# --------------------------- SIF do AEGIS --------------------------
def test_caso_base_fica_na_faixa_sil_2_e_uma_valvula_so_nao():
    assert faixa_sil(sif_hi_hi().pfd(ANO)) == 2
    assert faixa_sil(sif_hi_hi(valvulas="1oo1").pfd(ANO)) == 1


def test_premissas_podem_ser_trocadas():
    base = sif_hi_hi().pfd(ANO)
    assert sif_hi_hi(logica="1oo2").pfd(ANO) < base
    turbina = Subsistema("turbina", "1oo1", (Componente("v", 1e-6),))
    assert sif_hi_hi(extras=(turbina,)).pfd(ANO) == pytest.approx(
        base + 1e-6 * ANO / 2)


def test_limites_das_faixas_e_entradas_invalidas():
    assert [faixa_sil(p) for p in (1e-3, 9.99e-3, 1e-2, 0.1)] == [2, 2, 1, 0]
    with pytest.raises(ValueError):
        sub("3oo4")
    with pytest.raises(ValueError):
        sub("1oo2", beta=10)      # 10 % digitado como 10
