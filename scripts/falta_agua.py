"""LO-LO de inventario: falta de agua principal, disparos falsos e figura 12."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np
import matplotlib.pyplot as plt

from aegis import SensorFault, ThreeElement, run, sequence
from aegis.protection import ModeloInventario, TripSetpoints
from scripts.agua_auxiliar import ensaio
from scripts.plotting import AQUA, BLUE, INK2, MUTED, RED, apply_style, finish

FIGS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "figs")
CARGAS = (0.1, 0.2, 0.4, 0.7, 1.0)
RESTOS = (0.0, 0.25, 0.5, 0.8, 0.9)     # agua que sobra [fracao da carga]
DURACAO = 400


def falta(carga=1.0, resto=0.0, **kw):
    """A agua principal cai de repente para `resto` da carga."""
    return ensaio(carga=carga, agua=carga * resto, duracao=DURACAO, **kw)


def menor_agua(**kw):
    """Pior caso entre todas as cargas e todos os tamanhos de falta."""
    return min((float(falta(q, r, **kw)["agua"].min()), q, r)
               for q in CARGAS for r in RESTOS)


LIMITES = [
    ("caso base", {}),
    ("shrink e swell 22 % mais fortes", dict(planta=dict(K_sw=110.0))),
    ("shrink e swell 33 % mais rapidos", dict(planta=dict(tau_sw=8.0))),
    ("vazoes escondem 5 % da falta", dict(vies_agua=0.025, vies_vapor=-0.025)),
    ("vazoes escondem 10 % da falta", dict(vies_agua=0.05, vies_vapor=-0.05)),
]
MANOBRAS = [
    ("carga normal", [(100, 250, 1.0, 0.65), (400, 550, 0.65, 1.0)]),
    ("rejeicao 100 -> 45 % em 25 s", [(120, 145, 1.0, 0.45), (500, 560, 0.45, 0.95)]),
    ("rejeicao 100 -> 50 % em 1 s", [(120, 121, 1.0, 0.5)]),
    ("subida 50 -> 100 % em 1 s", [(20, 60, 1.0, 0.5), (400, 401, 0.5, 1.0)]),
]


def manobra(seg, erro=0.0, sementes=(0, 1, 2)):
    """
    Menor inventario previsto e numero de trips numa manobra sem defeito.
    `erro`: quanto as vazoes exageram a falta, somadas [fracao da nominal].
    """
    vies = [SensorFault("bias", 0.0, value=v) for v in [-erro / 2] * 3 + [erro / 2] * 3]
    menor, trips = float("inf"), 0
    for s in sementes:
        r = run(ThreeElement(0.1, 0.025, 0.0003, 0.15), duration=700,
                load=sequence(seg), seed=s, faults_vazao=vies)
        menor = min(menor, float(np.nanmin(r["inv_lo"])))
        trips += len(r["trip_log"])
    return menor, trips


def conta(t_alvo):
    """As parcelas do inventario previsto num instante da perda total."""
    r, k = falta(inventario_baixo=False), ModeloInventario()
    i = int(round(t_alvo / 0.1))
    nivel, agua = r["nivel"][i], r["agua"][i]
    # vazao de agua cai com 3 s; a de vapor ainda e a nominal antes do trip
    sai = k.K_m * k.antecipacao_falta * (1 - np.exp(-t_alvo / 3.0))
    return nivel, nivel - agua, sai, agua - sai


def disparo(r):
    return f"{r['trips'][0][0]:.0f} s" if r["trips"] else "nunca"


def fig_falta():
    fig, (a, b) = plt.subplots(1, 2, figsize=(11, 4.8), sharey=True)
    antes, agora = falta(inventario_baixo=False), falta()
    t = antes["t"]
    piso = int(np.argmax(antes["agua"] <= -50))     # dali em diante o modelo nao vale
    antes = {k: antes[k][:piso] for k in ("t", "nivel", "agua")}
    a.plot(antes["t"], antes["nivel"], color=MUTED, ls="--", label="antes: nível que o sensor lê")
    a.plot(antes["t"], antes["agua"], color=RED, label="antes: água que há de fato")
    a.plot(t, agora["agua"], color=BLUE, label="agora: água que há de fato")
    k = int(round(agora["trips"][0][0] / 0.1))
    a.plot(t[k], agora["agua"][k], "o", color=BLUE, ms=7)
    a.plot(antes["t"][-1], antes["agua"][-1], "x", color=RED, ms=8, mew=2)
    a.text(antes["t"][-1] + 1.3, -50, "piso do modelo (não diz o que vem depois)",
           fontsize=8.5, color=INK2, va="center")
    lo = TripSetpoints().lo_lo
    a.axhline(lo, color=AQUA, lw=1.2, ls=":")
    a.text(59.5, lo + 1.5, f"LO-LO de nível, {lo:.0f} %", fontsize=9, color=INK2, ha="right")
    a.set(xlim=(0, 60), ylim=(-55, 85), xlabel="tempo [s]", ylabel="[% da faixa de medição]")
    a.set_title("Toda a água principal para, a plena carga\n(o ponto marca o disparo novo)",
                loc="left", fontsize=11)
    pc = [100 * q for q in CARGAS]
    for liga, cor, nome in ((False, RED, "antes: só o nível"), (True, BLUE, "agora: com inventário")):
        b.plot(pc, [falta(q, inventario_baixo=liga)["agua"].min() for q in CARGAS],
               color=cor, marker="o", ms=4, label=nome)
    b.set(xlim=(0, 103), xlabel="carga antes do evento [%]")
    b.set_title("Menor água em cada carga, na perda total\n(o modelo para em −50 %)",
                loc="left", fontsize=11)
    for ax in (a, b):
        ax.axhline(0, color=MUTED, lw=1.2, ls="--")
        ax.text(0.99, -1.5, "fundo da faixa de medição", va="top", ha="right",
                fontsize=9, color=INK2, transform=ax.get_yaxis_transform())
        ax.grid(axis="y")
        ax.legend(loc="upper right")
    fig.suptitle("12 · O disparo por inventário não se deixa enganar pelas bolhas",
                 x=0.01, ha="left", fontsize=14)
    return finish(fig, os.path.join(FIGS, "fig12_falta_de_agua.png"))


if __name__ == "__main__":
    apply_style()
    print("falta de agua principal: disparo e menor agua acumulada [% NR]")
    print(f"  {'carga':>6} {'agua que sobra':>15} {'so nivel':>16} {'+ inventario':>16}")
    for q in reversed(CARGAS):
        for r in RESTOS:
            x, y = (falta(q, r, inventario_baixo=i) for i in (False, True))
            print(f"  {100 * q:>5.0f}% {100 * r:>14.0f}% {disparo(x):>7} {x['agua'].min():>8.1f} "
                  f"{disparo(y):>7} {y['agua'].min():>8.1f}")
    print("\na conta na perda total: nivel, swell, agua que ainda sai, inventario previsto")
    for t in (1, 2, 3, 4, 5):
        print(f"  {t} s  " + "  ".join(f"{v:6.1f}" for v in conta(t)))
    print("\nlimites: pior caso entre todas as cargas e faltas")
    for nome, kw in LIMITES:
        v, q, r = menor_agua(**kw)
        print(f"  {nome:<36}{v:6.1f}  (carga {100 * q:.0f} %, sobra {100 * r:.0f} % da agua)")
    print(f"\nmanobras sem defeito (disparo em {TripSetpoints().lo_inv:.0f}): "
          "menor inventario previsto e trips em 3 ensaios")
    for nome, seg in MANOBRAS:
        print(f"  {nome:<32}" + "   ".join(
            f"erro {100 * e:.0f} %: {v:5.1f} ({n})" for e in (0.0, 0.05, 0.10)
            for v, n in [manobra(seg, e)]))
    print(fig_falta())
