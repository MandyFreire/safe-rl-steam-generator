"""Sensibilidade da PFDavg da SIF HI-HI: tabelas e figuras 5 e 6."""
import os
import sys
from dataclasses import replace

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

from aegis.sil import (HORAS_POR_ANO, TRANSMISSOR, TRANSMISSOR_CONS, VALVULA,
                       VALVULA_CONS, faixa_sil, intervalo_maximo, sif_hi_hi)
from scripts.plotting import (AQUA, BLUE, INK2, MUTED, ORANGE, RED,
                              apply_style, finish)

FIGS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "figs")
MES = HORAS_POR_ANO / 12
BASE = sif_hi_hi()
CONS = sif_hi_hi(transmissor=TRANSMISSOR_CONS, valvula=VALVULA_CONS)
CENARIOS = [("caso base", BASE, BLUE), ("dados\nconservadores", CONS, ORANGE),
            ("lógica 1oo2", sif_hi_hi(logica="1oo2"), AQUA)]
COBERTURAS = [(1.0, "#86b6ef"), (0.9, "#3987e5"), (0.8, "#1c5cab"), (0.6, "#0d366b")]


def _eixo(ax, titulo):
    ax.axhline(10, color=RED, lw=1.2)
    ax.set(title=titulo, xlim=(0, 60), ylim=(0, 80),
           xlabel="intervalo de proof test [meses]")
    ax.set_xticks([3, 12, 24, 36, 48, 60])
    ax.title.set_ha("left"); ax.title.set_x(0)
    ax.grid(axis="y")


def fig_intervalo():
    m = np.linspace(3, 60, 115)
    fig, ax = plt.subplots(1, 2, figsize=(13, 4.9), sharey=True)
    for nome, sif, cor in CENARIOS:
        ax[0].plot(m, [1e3 * sif.pfd(x * MES) for x in m], color=cor, label=nome)
    for tc, cor in COBERTURAS:
        ax[1].plot(m, [1e3 * BASE.pfd(x * MES, tc) for x in m], color=cor,
                   label=f"{100 * tc:.0f} %")
    _eixo(ax[0], "cobertura do teste de 100 %")
    _eixo(ax[1], "caso base, por cobertura do teste (vida útil de 15 anos)")
    ax[0].set_ylabel("PFDavg [× 10⁻³]")
    ax[0].text(59.5, 9.4, "limite da faixa SIL 2", fontsize=8.5, color=INK2,
               ha="right", va="top")
    for a in ax:
        for linha in a.lines[:-1]:
            a.text(61, linha.get_ydata()[-1], linha.get_label(), fontsize=9,
                   color=INK2, va="center")
    fig.suptitle("5 · Quanto o proof test pode esperar", x=0.01, ha="left", fontsize=14)
    return finish(fig, os.path.join(FIGS, "fig5_intervalo_teste.png"))


def impactos(tau=12 * MES):
    """PFDavg com um fator por vez no extremo bom e no ruim."""
    def t(**k): return sif_hi_hi(transmissor=replace(TRANSMISSOR, **k)).pfd(tau)
    def v(**k): return sif_hi_hi(valvula=replace(VALVULA, **k)).pfd(tau)
    b = BASE.pfd(tau)
    return [
        ("intervalo de teste\n6 a 24 meses", BASE.pfd(6 * MES), BASE.pfd(24 * MES)),
        ("cobertura do teste\n100 a 80 %", b, BASE.pfd(tau, 0.8)),
        ("lógica\n1oo2 a 1oo1", sif_hi_hi(logica="1oo2").pfd(tau), b),
        ("β do transmissor\n5 a 15 %", t(beta=0.05), t(beta=0.15)),
        ("β da válvula\n4 a 12 %", v(beta=0.04), v(beta=0.12)),
        ("λDU do transmissor\n1,9 a 2,5 × 10⁻⁶/h", b, t(lam_du=2.5e-6)),
        ("λDU da válvula\n2,3 a 2,4 × 10⁻⁶/h", b, v(lam_du=2.4e-6)),
    ]


def fig_impacto():
    b = 1e3 * BASE.pfd(12 * MES)
    linhas = sorted(impactos(), key=lambda r: r[2] - r[1])
    fig, ax = plt.subplots(figsize=(9.5, 5.6))
    for i, (_, lo, hi) in enumerate(linhas):
        lo, hi = 1e3 * lo, 1e3 * hi
        ax.plot([lo, hi], [i, i], color=BLUE, lw=9, solid_capstyle="butt")
        if lo < b - 0.05:
            ax.text(lo - 0.25, i, f"{lo:.1f}".replace(".", ","), ha="right", va="center", fontsize=9)
        ax.text(hi + 0.25 if hi > b + 0.05 else b + 0.25, i, f"{hi:.1f}".replace(".", ","),
                ha="left", va="center", fontsize=9)
    ax.axvline(b, ymax=0.93, color=MUTED, lw=1)
    ax.axvline(10, ymax=0.93, color=RED, lw=1.2)
    topo = len(linhas) - 0.45
    ax.text(b, topo, "caso base", ha="center", va="bottom", fontsize=8.5, color=INK2)
    ax.text(10, topo, "limite SIL 2", ha="center", va="bottom", fontsize=8.5, color=INK2)
    ax.set_yticks(range(len(linhas)), [r[0] for r in linhas])
    ax.tick_params(axis="y", length=0)
    ax.set(xlim=(0, 28), ylim=(-0.6, topo + 0.35), xlabel="PFDavg [× 10⁻³], um fator por vez")
    ax.xaxis.set_major_formatter(FuncFormatter(lambda x, _: f"{x:.0f}"))
    ax.grid(axis="x"); ax.set_axisbelow(True)
    fig.suptitle("6 · O que mais mexe na PFDavg, com teste anual", x=0.01, ha="left", fontsize=14)
    return finish(fig, os.path.join(FIGS, "fig6_impacto_sil.png"))


if __name__ == "__main__":
    apply_style()
    print("PFDavg x 1e-3 (faixa SIL) por intervalo de teste em meses")
    casos = [(n, s, 1.0) for n, s, _ in CENARIOS] + [
        (f"base, cobertura {100 * tc:.0f} %", BASE, tc) for tc, _ in COBERTURAS[1:]] + [
        ("conservador, cobertura 80 %", CONS, 0.8),
        ("logica 1oo2, cobertura 80 %", sif_hi_hi(logica="1oo2"), 0.8)]
    for nome, sif, tc in casos:
        nome = nome.replace("\n", " ")
        v = [sif.pfd(m * MES, tc) for m in (3, 6, 12, 24, 36, 60)]
        print(f"  {nome:<30}" + "  ".join(f"{1e3 * p:5.2f}({faixa_sil(p)})" for p in v)
              + f"   max {intervalo_maximo(sif, tc=tc) / MES:.1f} meses")
    print("exato, base 12 meses:", f"{BASE.pfd_exata(12 * MES):.2e}",
          "| cobertura 80 %:", f"{BASE.pfd_exata(12 * MES, 0.8):.2e}")
    print("impactos (12 meses)")
    for nome, lo, hi in impactos():
        print(f"  {nome!r}: {1e3 * lo:.2f} a {1e3 * hi:.2f}")
    print(fig_intervalo()); print(fig_impacto())
