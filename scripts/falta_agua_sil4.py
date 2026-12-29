"""Falta de agua com o alvo original (1e-5): casos, limites e figuras 17 e 18."""
import os
import sys
from concurrent.futures import ProcessPoolExecutor

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np
import matplotlib.pyplot as plt

from aegis.falta_agua_sil3 import sorteio
from aegis.falta_agua_sil4 import (ALVO, CASOS, ESCOLHIDO, EXIGIDA, PRIMEIRO,
                                   limites, variacoes)
from aegis.lopa import sil_exigido
from aegis.sil import faixa_sil
from scripts.falta_agua_sil3 import (DOIS_ALTOS, DOIS_BAIXOS, FIGS, num, perda,
                                     pior)
from scripts.plotting import (AQUA, BLUE, INK2, MUTED, ORANGE, RED, apply_style,
                              finish)

TRES = (1.0, 1.0, 1.0)
SITUACOES = [
    ("tudo funciona", {}),
    ("dois transmissores de A presos no alto", dict(falhas_a=DOIS_ALTOS)),
    ("dois transmissores de B presos no alto", dict(falhas_b=DOIS_ALTOS)),
    ("sistema A inteiro fora do ar", dict(a_ativo=False)),
    ("sistema B inteiro fora do ar", dict(b_ativo=False)),
    ("dois dos tres trens parados", dict(trens=(0.0, 1.0, 0.0))),
    ("vazoes de A e B escondem 5 % da falta", dict(vies=0.05)),
    ("vazoes de A e B escondem 10 % da falta", dict(vies=0.10)),
]
ENCHER = [
    ("dois trens, sem defeito", dict(trens=(1.0, 1.0))),
    ("tres trens, sem defeito", dict(trens=TRES)),
    ("tres trens, um regulador emperrado aberto", dict(trens=TRES, regulador_aberto=True)),
    ("dois trens, dois transmissores de A no baixo", dict(trens=(1.0, 1.0), falhas_a=DOIS_BAIXOS)),
    ("tres trens, dois transmissores de A no baixo", dict(trens=TRES, falhas_a=DOIS_BAIXOS)),
]


def _pior(kw):
    return pior(**{"trens": TRES, **kw})


def _encher(kw):
    r = perda(0.4, 0.0, duracao=1800, **kw)
    m = np.maximum(r["nivel"], r["agua"])
    return float(m.max()), (float(r["t"][np.argmax(m >= 100)]) if m.max() >= 100 else None)


def alarme(carga=1.0, resto=0.0, trens=(0.0, 0.0, 0.0), duracao=900):
    """(instante do trip, instante do alarme de resfriamento perdido) [s]."""
    r = perda(carga, resto, duracao=duracao, trens=trens)
    return r["trips"][0][0], r["alarme"]


ROTULOS = [
    "11  projeto da etapa SIL 3", "12  11 + terceiro trem de AFW",
    "13  11 + quatro trens", "14  11 + feed and bleed",
    "15  14 + sistema B reforçado", "16  15 + controle com outra medição",
    "17  16 + terceiro trem de AFW", "18  17 + teste mensal em A (escolhido)",
    "19  18 sem a outra medição", "20  18 sem feed and bleed",
    "21  20 com quatro trens",
]
CORES = {"disparos": BLUE, "agua auxiliar": AQUA, "medicao do controle": ORANGE}
NOMES = {"disparos": "disparos", "agua auxiliar": "água auxiliar",
         "medicao do controle": "medição do controle"}


def rotulos_a_esquerda(ax, y, nomes, pad):
    ax.set_yticks(y, nomes)
    for r in ax.get_yticklabels():
        r.set_ha("left")
    ax.tick_params(axis="y", length=0, pad=pad)


def linha_do_alvo(ax, topo):
    ax.axvline(1.0, ymax=0.94, color=RED, lw=1.2)
    ax.text(1.0, topo, "alvo", ha="center", va="bottom", fontsize=9, color=INK2)


def fig_casos():
    y = np.arange(len(CASOS))[::-1]
    fig, ax = plt.subplots(figsize=(10.5, 5.8))
    base = np.zeros(len(CASOS))
    for parte, cor in CORES.items():
        v = np.array([c.partes()[parte] / ALVO for c in CASOS])
        ax.barh(y, v, left=base, height=0.56, color=cor, label=NOMES[parte],
                edgecolor="#fcfcfb", linewidth=1)
        base += v
    for yi, x in zip(y, base):
        ax.text(max(x, 1.0) + 0.08, yi, f"{x:.1f}".replace(".", ","), va="center", fontsize=9)
    linha_do_alvo(ax, len(CASOS) - 0.42)
    rotulos_a_esquerda(ax, y, ROTULOS, 215)
    ax.set(xlim=(0, 7.4), ylim=(-0.5, len(CASOS) + 0.1),
           xlabel="dano por ano, em vezes o alvo de 10⁻⁵")
    ax.grid(axis="x"); ax.set_axisbelow(True); ax.legend(loc="center right")
    fig.suptitle("17 · Só com todas as camadas o risco cabe no alvo original",
                 x=0.01, ha="left", fontsize=14)
    return finish(fig, os.path.join(FIGS, "fig17_casos_sil4.png"))


NOMES_VAR = [
    "caso 18", "falha comum entre sistemas: 5 %", "falha comum entre sistemas: 10 %",
    "B cai em 25 % das falhas de controle + A", "transmissor de nível conservador",
    "teste em operação revela 70 %", "2 % das falhas nunca reveladas",
    "perda total no limite de 95 %", "feed and bleed falha em 50 %",
    "sem feed and bleed", "AFW no limite de 95 %", "falha comum 5 % + AFW no limite",
]


def fig_fragilidade():
    v = [(n, c.dano(k) / ALVO) for n, (_, c, k) in zip(NOMES_VAR, variacoes())]
    v = v[:1] + sorted(v[1:], key=lambda x: x[1])
    y = np.arange(len(v))[::-1]
    fig, ax = plt.subplots(figsize=(10.5, 5.8))
    ax.barh(y, [x for _, x in v], height=0.56,
            color=[BLUE if x <= 1 else MUTED for _, x in v])
    for yi, (_, x) in zip(y, v):
        ax.text(max(x, 1.0) + 0.06, yi, f"{x:.1f}".replace(".", ","), va="center", fontsize=9)
    linha_do_alvo(ax, len(v) - 0.42)
    rotulos_a_esquerda(ax, y, [n for n, _ in v], 245)
    ax.set(xlim=(0, 5.4), ylim=(-0.5, len(v) + 0.1),
           xlabel="dano por ano, em vezes o alvo de 10⁻⁵")
    ax.grid(axis="x"); ax.set_axisbelow(True)
    fig.suptitle("18 · O resultado depende de os sistemas serem mesmo diferentes",
                 x=0.01, ha="left", fontsize=14)
    return finish(fig, os.path.join(FIGS, "fig18_fragilidade_sil4.png"))


if __name__ == "__main__":
    apply_style()
    print(f"alvo {ALVO:.0e}/ano -> PFD exigida de uma funcao so: {EXIGIDA:.2e}, "
          f"SIL {sil_exigido(EXIGIDA)}\n")
    print("casos: PFDavg de disparo + AFW; dano por ano com todas as camadas")
    for i, c in enumerate(CASOS, PRIMEIRO):
        p = c.partes()
        print(f"  {i} {c.nome:<48}{c.pfd:.2e} faixa SIL {faixa_sil(c.pfd)}  dano {c.dano():.2e} = "
              + " + ".join(f"{v:.1e}" for v in p.values())
              + ("  atende" if c.dano() <= ALVO else "  nao atende"))
    a, b, j = ESCOLHIDO.disparos()
    print(f"\nescolhido: A {a:.2e}  B {b:.2e}  juntos {j:.2e}")
    q, erro = sorteio(20_000_000, caso=ESCOLHIDO)
    conta = j + ESCOLHIDO.sem_agua + (a + b) * ESCOLHIDO.um_trem_so
    print(f"sorteio, sem barras nem medicao do controle: {q:.2e} +- {erro:.0e}; conta {conta:.2e}\n")
    print("sobre o escolhido")
    for nome, c, causa in variacoes():
        d = c.dano(causa)
        print(f"  {nome:<58}{d:.2e}  {'atende' if d <= ALVO else 'nao atende'}")
    print("ate onde cada premissa pode ir sozinha:",
          {k: f"{v:.3g}" for k, v in limites().items()})
    with ProcessPoolExecutor() as ex:
        print("\nsimulacao com tres trens: menor agua entre todas as cargas e faltas [% da faixa]")
        for (nome, _), v in zip(SITUACOES, ex.map(_pior, [k for _, k in SITUACOES])):
            print(f"  {nome:<44}{v[0]:6.1f}")
        print("meia hora com AFW, carga 40 %: maior nivel ou agua; quando passa de 100 %")
        for (nome, _), (m, t) in zip(ENCHER, ex.map(_encher, [k for _, k in ENCHER])):
            print(f"  {nome:<46}{m:6.1f}  {'' if t is None else f'{t:.0f} s'}")
    print("sem nenhuma AFW, a plena carga: trip e alarme em", alarme())
    print("com um trem so:", alarme(trens=(1.0, 0.0, 0.0)))
    print(fig_casos()); print(fig_fragilidade())
