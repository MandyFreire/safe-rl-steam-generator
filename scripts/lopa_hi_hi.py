"""LOPA da SIF HI-HI: tabelas e figuras 7 e 8."""
import os
import sys
from dataclasses import replace

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np
import matplotlib.pyplot as plt

from aegis.controllers import ThreeElement
from aegis.lopa import (ALVO, HI_HI, PISO_CONTROLE, Camada,
                        frequencia_causa_comum, sil_exigido)
from aegis.sensors import SensorFault
from aegis.sil import HORAS_POR_ANO, intervalo_maximo, sif_hi_hi
from aegis.simulator import run
from scripts.plotting import (BLUE, INK2, MUTED, ORANGE, RED, apply_style,
                              finish)

FIGS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "figs")
MES = HORAS_POR_ANO / 12
PFD_ATUAL = sif_hi_hi().pfd(HORAS_POR_ANO)
T_FALHA = 60.0


class ValvulaAberta(ThreeElement):
    """Linha de base cujo comando trava em `u` a partir de T_FALHA."""

    def __init__(self, u, dt=0.1):
        super().__init__(dt)
        self.u, self.dt, self.t = u, dt, 0.0

    def reset(self):
        super().reset()
        self.t = 0.0

    def __call__(self, level, q_steam, **k):
        self.t += self.dt
        u = super().__call__(level, q_steam, **k)
        return self.u if self.t > T_FALHA else u


def instante(rec, nivel):
    """Primeiro instante em que o nivel real passa de `nivel` (ou None)."""
    acima = rec["NR"] >= nivel
    return float(rec["t"][np.argmax(acima)]) if acima.any() else None


def tempo_para_operador(u):
    """Segundos entre o alarme HI (65 %) e o HI-HI (80 %), so com o disparo por nivel."""
    r = run(ValvulaAberta(u), duration=300, disparo_inventario=False)
    return instante(r, 80) - instante(r, 65)


def dois_canais_em_deriva(taxa=-0.05, duracao=1100):
    """Dois dos tres transmissores passam a ler cada vez mais baixo."""
    f = SensorFault("drift", T_FALHA, rate=taxa)
    return run(ThreeElement(0.1), duration=duracao, faults=[f, f, None])


def variacoes():
    c = HI_HI
    op = lambda p: replace(c, camadas=c.camadas[:1] + (Camada("operador", p),))
    return [
        ("caso base", c, ALVO),
        ("causa no piso da IEC 61511 (0,088/ano)", replace(c, causa=PISO_CONTROLE), ALVO),
        ("chance de dano 1 %", replace(c, p_dano=0.01), ALVO),
        ("chance de dano 10 %", replace(c, p_dano=0.10), ALVO),
        ("credito ao operador, PFD 0,7", op(0.7), ALVO),
        ("credito ao operador, PFD 0,1", op(0.1), ALVO),
        ("alvo 1e-4", c, 1e-4),
        ("alvo para 4 mortes (2,5e-6)", c, ALVO / 4),
        ("alvo 1e-6", c, 1e-6),
    ]


def fig_cascata():
    f0 = HI_HI.causa
    f1 = HI_HI.frequencia()
    f2 = HI_HI.frequencia(PFD_ATUAL)
    cc = frequencia_causa_comum() * HI_HI.p_dano
    linhas = [("excesso de água", f0, MUTED),
              ("vira dano grave\n(× 0,054)", f1, MUTED),
              ("governor e alarme\n(sem crédito)", f1, MUTED),
              ("HI-HI atual\n(× 0,0055)", f2, BLUE),
              ("falha comum dos\ntransmissores", cc, ORANGE)]
    fig, ax = plt.subplots(figsize=(9.5, 4.9))
    y = np.arange(len(linhas))[::-1].astype(float)
    y[-1] -= 0.4
    for yi, (_, v, cor) in zip(y, linhas):
        ax.barh(yi, v - 1e-6, left=1e-6, color=cor, height=0.55)
        m, e = f"{v:.1e}".split("e")
        sup = str(int(e)).translate(str.maketrans("-0123456789", "⁻⁰¹²³⁴⁵⁶⁷⁸⁹"))
        ax.text(v * 1.15, yi, f"{m.replace('.', ',')}·10{sup}", va="center", fontsize=9)
    ax.axvline(ALVO, color=RED, lw=1.2)
    ax.text(ALVO, 4.45, "alvo", color=INK2, fontsize=9, ha="center", va="bottom")
    ax.set_yticks(y, [l[0] for l in linhas])
    ax.tick_params(axis="y", length=0)
    ax.set(xscale="log", xlim=(1e-6, 1), ylim=(-0.85, 4.4), xlabel="frequência [por ano]")
    ax.grid(axis="x"); ax.set_axisbelow(True)
    fig.suptitle("7 · Do excesso de água ao dano, camada por camada", x=0.01,
                 ha="left", fontsize=14)
    return finish(fig, os.path.join(FIGS, "fig7_lopa.png"))


def fig_causa_comum():
    r = dois_canais_em_deriva()
    t = r["t"] / 60
    fig, ax = plt.subplots(figsize=(9.5, 4.9))
    ax.plot(t, r["ch1"], color=ORANGE, lw=1)
    ax.plot(t, r["NR"], color=BLUE)
    ax.axhline(80, color=RED, lw=1.2)
    ax.text(0.2, 81.5, "HI-HI (80 %)", fontsize=9, color=INK2)
    ax.text(t[-1] + 0.2, r["NR"][-1], "nível real", va="center", fontsize=9, color=INK2)
    ax.text(t[-1] + 0.2, r["ch1"][-1], "o que os canais\ncom defeito leem", va="center",
            fontsize=9, color=INK2)
    ax.set(xlim=(0, t[-1]), ylim=(30, 115), xlabel="tempo [min]", ylabel="nível [% NR]")
    ax.set_xticks(range(0, 19, 3))
    ax.grid(axis="y")
    fig.suptitle("8 · Dois transmissores em deriva: o nível sobe e a proteção não atua",
                 x=0.01, ha="left", fontsize=14)
    return finish(fig, os.path.join(FIGS, "fig8_causa_comum.png"))


if __name__ == "__main__":
    apply_style()
    exigida = HI_HI.pfd_exigida(ALVO)
    print(f"sem a SIF: {HI_HI.frequencia():.2e}/ano | alvo {ALVO:.0e}")
    print(f"PFD exigida {exigida:.2e} (RRF {1 / exigida:.0f}) -> SIL {sil_exigido(exigida)}")
    print(f"PFD atual   {PFD_ATUAL:.2e} (RRF {1 / PFD_ATUAL:.0f}) -> "
          f"{HI_HI.frequencia(PFD_ATUAL):.2e}/ano, "
          f"{HI_HI.frequencia(PFD_ATUAL) / ALVO:.1f} x o alvo\n")
    print("variacoes")
    for nome, c, alvo in variacoes():
        p = c.pfd_exigida(alvo)
        print(f"  {nome:<42}{p:.1e}  SIL {sil_exigido(p)}  "
              f"{'atende' if PFD_ATUAL <= p else 'nao atende'}")
    print("  SIL 2 exigido para chance de dano entre "
          f"{ALVO / 1e-2 / HI_HI.causa:.4f} e {ALVO / 1e-3 / HI_HI.causa:.4f}\n")
    cc = frequencia_causa_comum()
    print(f"causa comum dos transmissores: {cc:.2e}/ano, dano {cc * HI_HI.p_dano:.2e}/ano, "
          f"{cc * HI_HI.p_dano / ALVO:.0f} x o alvo\n")
    print("intervalo maximo de teste para a PFD exigida")
    for nome, kw in (("logica 1oo1", {}), ("logica 1oo2", {"logica": "1oo2"})):
        print(f"  {nome}: {intervalo_maximo(sif_hi_hi(**kw), exigida) / MES:.1f} meses")
    print("segundos do alarme ao HI-HI, por abertura da valvula")
    for u in (1.05, 1.10, 1.20):
        print(f"  {u:.2f}: {tempo_para_operador(u):.0f} s")
    r = dois_canais_em_deriva()
    print(f"deriva em 2 canais: 80 % aos {instante(r, 80):.0f} s, 100 % aos "
          f"{instante(r, 100):.0f} s, atuacoes: {r['trip_log']}")
    print(fig_cascata()); print(fig_causa_comum())
