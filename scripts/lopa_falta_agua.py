"""LOPA e PFDavg da falta de agua: todas as tabelas do guia e figuras 13 e 14."""
import os
import sys
from dataclasses import replace

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np
import matplotlib.pyplot as plt

from aegis.lopa import frequencia_causa_comum, sil_exigido
from aegis.lopa_falta_agua import (AFW, ALVO, CAUSA, FALTA_DE_AGUA,
                                   FALTA_PARCIAL, FEED_BLEED_NRC,
                                   FEED_BLEED_OTIMISTA, PERDA_TOTAL, caminho,
                                   frequencia_dano, parcelas, pfd, pfd_exata,
                                   pfd_monte_carlo, sif_falta_agua)
from aegis.proof_test import MES, pfd_no_tempo
from aegis.sensors import SensorFault
from aegis.controllers import ThreeElement
from aegis.sil import HORAS_POR_ANO, TRANSMISSOR_CONS, faixa_sil
from aegis.simulator import run
from scripts.falta_agua import falta
from scripts.plotting import (BLUE, INK2, MUTED, ORANGE, RED, apply_style,
                              finish)

FIGS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "figs")
EXIGIDA = FALTA_DE_AGUA.pfd_exigida(ALVO)


def variacoes():
    """(nome, cenario, alvo), um fator por vez; as duas ultimas combinam dois."""
    c = FALTA_DE_AGUA
    return [
        ("caso base", c, ALVO),
        ("so a perda total (0,0594)", replace(c, causa=PERDA_TOTAL), ALVO),
        ("perda total no limite de 5 % (0,0111)", replace(c, causa=0.0111 + FALTA_PARCIAL), ALVO),
        ("perda total no limite de 95 % (0,139)", replace(c, causa=0.139 + FALTA_PARCIAL), ALVO),
        ("feed and bleed 0,10 em tudo", replace(c, p_dano=FEED_BLEED_NRC), ALVO),
        ("feed and bleed 0,015 em tudo", replace(c, p_dano=FEED_BLEED_OTIMISTA), ALVO),
        ("alvo 1e-4", c, 1e-4),
        ("alvo 1e-6", c, 1e-6),
        ("feed and bleed 0,10 e alvo 1e-4", replace(c, p_dano=FEED_BLEED_NRC), 1e-4),
        ("feed and bleed 0,015 e alvo 1e-4", replace(c, p_dano=FEED_BLEED_OTIMISTA), 1e-4),
    ]


def dois_canais_lendo_alto(n_canais=2, taxa=0.05, duracao=1100):
    """`n_canais` dos tres transmissores de nivel passam a ler cada vez mais alto."""
    f = SensorFault("drift", 60.0, rate=taxa)
    return run(ThreeElement(0.1), duration=duracao,
               faults=[f] * n_canais + [None] * (3 - n_canais))


def alarme_e_disparo(carga, resto):
    """Quando o nivel real passa por 35 % (alarme LO) e quando a protecao dispara."""
    antes, agora = falta(carga, resto, inventario_baixo=False), falta(carga, resto)
    baixo = antes["nivel"] <= 35
    alarme = float(antes["t"][np.argmax(baixo)]) if baixo.any() else float("inf")
    return alarme, agora["trips"][0][0]


def num(v):
    m, e = f"{v:.1e}".split("e")
    sup = str(int(e)).translate(str.maketrans("-0123456789", "⁻⁰¹²³⁴⁵⁶⁷⁸⁹"))
    return f"{m.replace('.', ',')}·10{sup}"


def fig_media():
    """De onde vem a PFDavg: a chance sobe entre os testes, e a media e a area."""
    s = sif_falta_agua().subsistemas
    t = np.linspace(0, HORAS_POR_ANO * (1 - 1e-9), 500)
    fig, eixos = plt.subplots(1, 2, figsize=(11, 4.6), sharey=True)
    for ax, sub, nome in zip(eixos, (s[1], s[0]), ("Lógica, 1oo1: sobe em linha reta",
                                                  "Sensores, 2oo3: sobe em curva")):
        q, media = 1e3 * pfd_no_tempo(sub, t), 1e3 * pfd_no_tempo(sub, t).mean()
        for ano in (0, 1):
            ax.plot(12 * ano + t / MES, q, color=BLUE)
        ax.plot([12, 12], [0, q[-1]], color=BLUE, lw=1, ls=":")
        ax.axhline(media, color=ORANGE, lw=1.4, ls="--")
        ax.text(0.3, media + 0.35, f"média (PFDavg): {media:.1f}".replace(".", ","),
                fontsize=9, color=INK2)
        ax.text(12.4, q[-1] - 0.2, "proof test", fontsize=9, color=INK2)
        ax.set(xlim=(0, 24), ylim=(0, 16), xlabel="tempo [meses]")
        ax.set_xticks(range(0, 25, 6))
        ax.set_title(nome, loc="left", fontsize=11)
        ax.grid(axis="y")
    eixos[0].set_ylabel("chance de estar quebrado [× 10⁻³]")
    fig.suptitle("13 · A PFDavg é a média do dente de serra", x=0.01, ha="left", fontsize=14)
    return finish(fig, os.path.join(FIGS, "fig13_media_pfd.png"))


def fig_caminho():
    nomes = ["hoje, teste anual", "+ teste trimestral\ne lógica duplicada",
             "+ AFW como nas\nusinas reais", "+ segundo disparo,\ndiverso",
             "+ feed and bleed"]
    f = [frequencia_dano(d, a, b) for _, d, a, b in caminho()]
    y = np.arange(len(f))[::-1]
    fig, ax = plt.subplots(figsize=(9.5, 4.8))
    ax.barh(y, [v - 1e-6 for v in f], left=1e-6, height=0.52,
            color=[MUTED] + [BLUE] * (len(f) - 1))
    for yi, v in zip(y, f):
        perto = v < 1.5 * ALVO          # nao escrever sobre a linha do alvo
        ax.text((ALVO if perto else v) * 1.12, yi, num(v), va="center", fontsize=9)
    ax.axvline(ALVO, ymax=0.93, color=RED, lw=1.2)
    ax.text(ALVO, len(f) - 0.42, "alvo", ha="center", va="bottom", fontsize=9, color=INK2)
    ax.set_yticks(y, nomes)
    ax.tick_params(axis="y", length=0)
    ax.set(xscale="log", xlim=(1e-6, 1e-2), ylim=(-0.5, len(f) - 0.05),
           xlabel="frequência do dano [por ano]")
    ax.grid(axis="x"); ax.set_axisbelow(True)
    fig.suptitle("14 · Nenhuma melhoria sozinha chega ao alvo", x=0.01, ha="left", fontsize=14)
    return finish(fig, os.path.join(FIGS, "fig14_caminho_ate_o_alvo.png"))


if __name__ == "__main__":
    apply_style()
    print(f"LOPA: causa {CAUSA:.4f}/ano ({PERDA_TOTAL} + {FALTA_PARCIAL:.4f}) | alvo {ALVO:.0e}")
    print(f"PFD exigida {EXIGIDA:.2e} -> SIL {sil_exigido(EXIGIDA)}\n")
    print("variacoes da LOPA (atende = funcao atual, teste anual)")
    for nome, c, alvo in variacoes():
        p = c.pfd_exigida(alvo)
        print(f"  {nome:<40}{p:.1e}  SIL {sil_exigido(p)}  "
              f"{'atende' if pfd() <= p else 'nao atende'}")
    print("\nPFDavg por parte, teste anual")
    for k, v in parcelas().items():
        print(f"  {k:<14}{v:.2e}  {100 * v / pfd():.0f} %")
    print(f"  total         {pfd():.3e} -> faixa de SIL {faixa_sil(pfd())}; "
          f"{pfd() / EXIGIDA:.0f} x a exigida; dano {CAUSA * pfd():.1e}/ano")
    print("  AFW: " + "  ".join(f"{k} {v:.2e}" for k, v in AFW.parcelas().items()))
    q, erro = pfd_monte_carlo()
    print(f"conferencia: exata {pfd_exata():.3e} | Monte Carlo {q:.3e} +- {erro:.0e}\n")
    print("intervalo de teste")
    for m in (1, 3, 6, 12, 18, 24):
        print(f"  {m:>2} meses  {pfd(m * MES):.2e}  SIL {faixa_sil(pfd(m * MES))}")
    print("mudancas, teste anual")
    for nome, kw in (("so o LO-LO de nivel", dict(so_nivel=True)), ("logica 1oo2", dict(logica="1oo2")),
                     ("sensores 1oo1", dict(sensores="1oo1")),
                     ("transmissor conservador", dict(transmissor=TRANSMISSOR_CONS)),
                     ("teste revela 90 %", dict(tc=0.9))):
        print(f"  {nome:<26}{pfd(**kw):.2e}  SIL {faixa_sil(pfd(**kw))}")
    print("\ncaminho ate o alvo: dano por ano e vezes o alvo")
    for nome, d, a, b in caminho():
        f = frequencia_dano(d, a, b)
        print(f"  {nome:<36}disparo {d:.1e}  AFW {a:.1e}  {f:.1e}  {f / ALVO:6.1f}")
    cc = frequencia_causa_comum()
    print(f"\nfalha comum dos transmissores de nivel: {cc:.1e}/ano, {cc / ALVO:.0f} x o alvo")
    r = dois_canais_lendo_alto()
    print(f"dois lendo alto: nivel real chega a {r['NR'].min():.0f} %, "
          f"atuacoes {r['trip_log']}, alarme {bool(r['alarm'].any())}")
    print("alarme LO e disparo [s]")
    for q_, r_ in ((1.0, 0.0), (1.0, 0.5), (1.0, 0.9), (0.4, 0.0)):
        print("  carga {:.0f} %, sobra {:.0f} %: {:.0f} e {:.0f}".format(
            100 * q_, 100 * r_, *alarme_e_disparo(q_, r_)))
    print(fig_media()); print(fig_caminho())
