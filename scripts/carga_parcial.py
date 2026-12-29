"""HI-HI de inventario: excesso de agua em carga parcial, limites e figura 10."""
import os
import sys
from dataclasses import replace

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np
import matplotlib.pyplot as plt

from aegis import ThreeElement, run, sequence
from aegis.lopa import ALVO, HI_HI
from aegis.plant import PlantParams
from aegis.proof_test import (BOMBAS, MES, NA_PARADA, TRIMESTRAL, parcelas,
                              pfd_plano, proposta)
from aegis.sil import HORAS_POR_ANO, sif_hi_hi, sif_inventario
from scripts.plotting import (AQUA, BLUE, INK2, MUTED, RED, apply_style, finish)
from scripts.srs_hi_hi import ensaio

FIGS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "figs")
ABERTA = PlantParams().u_max            # valvula de controle toda aberta
CARGAS = (0.05, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0)
EXIGIDA = HI_HI.pfd_exigida(ALVO)
NOVA = sif_inventario("1oo2")


def maior_agua(carga, inventario=True, abertura=ABERTA, fechamento=5, vies=-2.0,
               sementes=(7,), **kw):
    """
    Pior caso com e sem trip da turbina. Vale o maior entre o nivel e a agua
    acumulada: durante o excesso, o shrink faz o nivel ler menos do que ha.
    """
    pior = 0.0
    for turbina in (False, True):
        for semente in sementes:
            r = ensaio(abertura - carga, fechamento, vies, turbina, semente,
                       carga=carga, inventario=inventario, **kw)
            pior = max(pior, r["nivel"].max(), r["agua"].max())
    return pior


def pior_carga(cargas=CARGAS, **kw):
    return max((maior_agua(q, **kw), q) for q in cargas)


LIMITES = [
    ("caso base (leitura de nivel 2 % baixa, fechamento 5 s)", {}),
    ("fechamento em 7 s", dict(fechamento=7)),
    ("vazoes erram 5 % no total", dict(vies_agua=-0.05)),
    ("vazoes erram 10 % no total", dict(vies_agua=-0.05, vies_vapor=0.05)),
    ("vazoes erram 15 % no total", dict(vies_agua=-0.10, vies_vapor=0.05)),
    ("shrink 22 % mais forte", dict(planta=dict(K_sw=110.0))),
    ("shrink 33 % mais rapido", dict(planta=dict(tau_sw=8.0))),
]


def espurio():
    """Maior inventario visto em manobras que NAO devem disparar."""
    casos = [
        ("carga normal", [(100, 250, 1.0, 0.65), (500, 650, 0.65, 1.0)]),
        ("rejeicao 100 -> 45 % em 25 s", [(120, 145, 1.0, 0.45), (500, 560, 0.45, 0.95)]),
        ("rejeicao 100 -> 50 % em 1 s", [(120, 121, 1.0, 0.5)]),
    ]
    for nome, seg in casos:
        piores, trips = [], 0
        for semente in range(3):
            r = run(ThreeElement(0.1, 0.025, 0.0003, 0.15), duration=700,
                    load=sequence(seg), seed=semente)
            piores.append(np.nanmax(r["inv"]))
            trips += len(r["trip_log"])
        yield nome, max(piores), trips


def fracao_maxima():
    """Fracao das demandas em carga parcial que a PFD exigida ainda admite."""
    nivel = pfd_plano(proposta(), TRIMESTRAL, NA_PARADA, BOMBAS)
    inv = pfd_plano(NOVA, TRIMESTRAL, NA_PARADA, BOMBAS)
    return (EXIGIDA - nivel) / (inv - nivel)


def fig_carga():
    fig, (a, b) = plt.subplots(1, 2, figsize=(11, 4.8))
    antes = ensaio(ABERTA - 0.4, 5, -2, carga=0.4)
    depois = ensaio(ABERTA - 0.4, 5, -2, carga=0.4, inventario=True)
    for r, cor, nome in ((antes, RED, "só HI-HI de nível"), (depois, BLUE, "com HI-HI de inventário")):
        a.plot(r["t"], r["nivel"], color=cor, label=nome)
        k = int(round(r["t_trip"] / 0.1))
        a.plot(r["t"][k], r["nivel"][k], "o", color=cor, ms=7)
    a.set(xlim=(0, 60), ylim=(20, 150), xlabel="tempo [s]", ylabel="nível real [%]")
    a.set_title("A 40 % de carga, a válvula abre toda\n(o ponto marca o disparo)",
                loc="left", fontsize=11)
    pc = [100 * q for q in CARGAS]
    b.plot(pc, [maior_agua(q, False) for q in CARGAS], color=RED, marker="o", ms=4,
           label="só HI-HI de nível")
    b.plot(pc, [maior_agua(q) for q in CARGAS], color=BLUE, marker="o", ms=4,
           label="com HI-HI de inventário")
    b.set(xlim=(0, 103), ylim=(20, 155), xlabel="carga antes do evento [%]",
          ylabel="maior nível ou água acumulada [%]")
    b.set_title("Pior caso em cada carga\n(o modelo satura em 150 %)", loc="left", fontsize=11)
    for ax in (a, b):
        ax.axhline(100, color=MUTED, lw=1.2, ls="--")
        ax.text(1, 101, "limite 100 %", va="bottom", fontsize=9, color=INK2)
        ax.grid(axis="y")
    a.legend(loc="lower right"); b.legend(loc="lower left")
    fig.suptitle("10 · O disparo por inventário age antes de o nível subir", x=0.01,
                 ha="left", fontsize=14)
    return finish(fig, os.path.join(FIGS, "fig10_carga_parcial.png"))


if __name__ == "__main__":
    apply_style()
    print("valvula toda aberta: maior nivel ou agua acumulada [% NR]")
    print(f"  {'carga':>6} {'so nivel':>9} {'disparo':>9}   {'+ inventario':>12} {'disparo':>9}")
    for q in CARGAS:
        r0, r1 = (ensaio(ABERTA - q, 5, -2, carga=q, inventario=i) for i in (False, True))
        t = [f"{r['t_trip']:.0f} s" if r["t_trip"] is not None else "nunca" for r in (r0, r1)]
        print(f"  {100 * q:>5.0f}% {maior_agua(q, False):>9.1f} {t[0]:>9}   "
              f"{maior_agua(q):>12.1f} {t[1]:>9}")
    print("\nlimites: pior carga de cada caso, com inventario")
    for nome, kw in LIMITES:
        v, q = pior_carga(**kw)
        print(f"  {nome:<56}{v:6.1f}  (carga {100 * q:.0f} %)")
    print("\nmanobras sem defeito, linha de base (disparo em 85)")
    for nome, v, n in espurio():
        print(f"  {nome:<32} inventario maximo {v:5.1f}   trips {n}")
    print(f"\nPFDavg do caminho de carga parcial (exigida {EXIGIDA:.2e})")
    print(f"  hoje, teste anual        nivel {sif_hi_hi().pfd(HORAS_POR_ANO):.2e}   "
          f"inventario {sif_inventario().pfd(HORAS_POR_ANO):.2e}")
    for m in (3, 2, 1):
        p = replace(TRIMESTRAL, parcial=m * MES)
        print(f"  proposta da SRS, {m} mes(es) nivel {pfd_plano(proposta(), p, NA_PARADA, BOMBAS):.2e}   "
              f"inventario {pfd_plano(NOVA, p, NA_PARADA, BOMBAS):.2e}")
    print("  parcelas com 3 meses     " + "  ".join(
        f"{k} {v:.1e}" for k, v in parcelas(NOVA, TRIMESTRAL, NA_PARADA, BOMBAS).items()))
    print(f"  com 3 meses, atende se ate {100 * fracao_maxima():.0f} % das demandas "
          "vierem em carga parcial")
    print(fig_carga())
