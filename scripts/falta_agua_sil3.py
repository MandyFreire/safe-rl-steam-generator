"""Falta de agua com alvo de SIL 3: casos testados, limites e figuras 15 e 16."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np
import matplotlib.pyplot as plt

from aegis import ProtecaoDupla, SensorFault, ThreeElement, run
from aegis.falta_agua_sil3 import (ALVO_SIL3, CASOS, ESCOLHIDO, EXIGIDA,
                                   dano_por_medicao, dano_total, sorteio,
                                   variacoes)
from aegis.lopa import sil_exigido
from aegis.lopa_falta_agua import CAUSA
from aegis.plant import PlantParams, SteamGenerator
from aegis.sensors import FlowRack, SensorRack
from aegis.sil import faixa_sil
from aegis.simulator import VAZAO_AFW
from scripts.agua_auxiliar import travado
from scripts.falta_agua import CARGAS, MANOBRAS, RESTOS
from scripts.plotting import (BLUE, INK2, MUTED, RED, apply_style, finish)

FIGS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "figs")
DT = 0.1
DOIS_ALTOS = [travado("alto"), travado("alto"), None]
DOIS_BAIXOS = [travado("baixo"), travado("baixo"), None]


def perda(carga=1.0, resto=0.0, duracao=200, falhas_a=None, falhas_b=None,
          regulador_aberto=False, vapor=0.05, vies=0.0, semente=7, planta=None, **sistema):
    """
    A agua principal cai de repente para `resto` da carga, com a protecao dupla.
    `sistema`: trens, a_ativo, b_ativo (ver ProtecaoDupla).
    regulador_aberto: o regulador do trem A emperra aberto; so o isolamento atua.
    vies: quanto as vazoes dos dois sistemas escondem da falta, somadas.
    """
    sg = SteamGenerator(PlantParams(q0=carga, **(planta or {})), DT)
    racks = [SensorRack(seed=semente + k, faults=f)
             for k, f in ((0, falhas_a), (400, falhas_b))]
    desvio = [SensorFault("bias", 0.0, value=v) for v in [vies / 2] * 3 + [-vies / 2] * 3]
    vazoes = [FlowRack(seed=semente + k, faults=desvio) for k in (200, 500)]
    rps = ProtecaoDupla(dt=DT, **sistema)
    n = int(duracao / DT)
    rec = {k: np.zeros(n) for k in ("t", "nivel", "agua", "afw")}
    for i in range(n):
        t = i * DT
        a, b = ((r.read(sg.NR, t), *q.read(sg.q_fw, sg.q_st, t))
                for r, q in zip(racks, vazoes))
        s = rps.scan(a, b, t)
        abertura = s.afw_abertura
        if regulador_aberto:
            abertura += (not rps.a.s.afw_isolada) - rps.a.s.afw_abertura
        afw = VAZAO_AFW * abertura if s.afw_actuated else 0.0
        principal = 0.0 if s.reactor_trip or s.fw_isolated else carga * resto
        sg.step(0.0, vapor if rps.tripped else carga, afw_flow=principal + afw)
        rec["t"][i], rec["nivel"][i], rec["agua"][i], rec["afw"][i] = sg.t, sg.NR, sg.m, afw
    rec["alarme"] = next((q for q, m in rps.log if "PERDIDO" in m), None)
    rec["trips"] = [x for x in rps.log if "REACTOR" in x[1]]
    return rec


# Uma falha por vez, que derrubaria a funcao antiga
SITUACOES = [
    ("tudo funciona", {}),
    ("dois transmissores de A presos no alto", dict(falhas_a=DOIS_ALTOS)),
    ("dois transmissores de B presos no alto", dict(falhas_b=DOIS_ALTOS)),
    ("sistema A inteiro fora do ar", dict(a_ativo=False)),
    ("sistema B inteiro fora do ar", dict(b_ativo=False)),
    ("um trem de AFW em manutencao", dict(trens=(0.0, 1.0))),
]


def pior(**kw):
    """Menor agua entre todas as cargas e tamanhos de falta: (agua, carga, resto)."""
    return min((float(perda(q, r, **kw)["agua"].min()), q, r)
               for q in CARGAS for r in RESTOS)


def controle_enganado(dupla, tambem_a=False):
    """
    Dois transmissores leem cada vez mais alto e o controle fecha a agua. Antes,
    sao os mesmos da protecao; agora, so os do controle (e, se tambem_a, os de A).
    """
    f = [SensorFault("drift", 60.0, rate=0.05)] * 2 + [None]
    return run(ThreeElement(0.1), duration=1100, faults=f, dupla=dupla,
               faults_a=f if tambem_a else None)


def manobras_sem_defeito(sementes=(0, 1)):
    """Trips nas manobras bruscas, sem defeito: devem ser zero."""
    from aegis import sequence
    return {nome: sum(len(run(ThreeElement(0.1, 0.025, 0.0003, 0.15), duration=700,
                              load=sequence(seg), seed=s, dupla=True)["trip_log"])
                      for s in sementes) for nome, seg in MANOBRAS}


def num(v):
    m, e = f"{v:.1e}".split("e")
    sup = str(int(e)).translate(str.maketrans("-0123456789", "⁻⁰¹²³⁴⁵⁶⁷⁸⁹"))
    return f"{m.replace('.', ',')}·10{sup}"


ROTULOS = [
    "1  hoje, teste anual", "2  teste a cada 3 meses", "3  + lógica duplicada",
    "4  + segundo trem de AFW", "5  o 4, com 3 trens de AFW",
    "6  o 4, com teste todo mês", "7  o 4, com 4 canais",
    "8  4 canais, teste mensal e 3 trens", "9  segundo disparo, 1 trem de AFW",
    "10  segundo disparo e 2 trens, resto como hoje", "11  tudo junto (escolhido)",
]


def fig_casos():
    y = np.arange(len(CASOS))[::-1]
    v = [c.pfd for c in CASOS]
    fig, ax = plt.subplots(figsize=(10.5, 5.8))
    ax.barh(y, [x - 1e-5 for x in v], left=1e-5, height=0.56,
            color=[BLUE if x <= EXIGIDA else MUTED for x in v])
    for yi, x in zip(y, v):
        ax.text(max(x, EXIGIDA) * 1.1, yi, num(x), va="center", fontsize=9)
    ax.axvline(EXIGIDA, ymax=0.94, color=RED, lw=1.2)
    ax.text(EXIGIDA, len(v) - 0.42, f"máximo com alvo de 10⁻⁴: {num(EXIGIDA)}",
            ha="center", va="bottom", fontsize=9, color=INK2)
    ax.axvline(EXIGIDA / 10, ymax=0.94, color=RED, lw=1.2, ls=":")
    ax.text(EXIGIDA / 10, len(v) - 0.42, f"com 10⁻⁵: {num(EXIGIDA / 10)}",
            ha="center", va="bottom", fontsize=9, color=INK2)
    ax.set_yticks(y, ROTULOS)
    for r in ax.get_yticklabels():
        r.set_ha("left")
    ax.tick_params(axis="y", length=0, pad=255)
    ax.set(xscale="log", xlim=(1e-5, 4e-2), ylim=(-0.5, len(v) + 0.1), xlabel="PFDavg da função")
    ax.grid(axis="x"); ax.set_axisbelow(True)
    fig.suptitle("15 · Três casos ficam abaixo do máximo, e só um com folga",
                 x=0.01, ha="left", fontsize=14)
    return finish(fig, os.path.join(FIGS, "fig15_casos_sil3.png"))


def fig_simulacao():
    fig, (a, b) = plt.subplots(1, 2, figsize=(11, 4.8))
    for dupla, cor, nome in ((False, RED, "antes: medição em comum"),
                             (True, BLUE, "agora: medições separadas")):
        r = controle_enganado(dupla)
        a.plot(r["t"] / 60, r["NR"], color=cor, label=nome)
    a.set_title("Dois transmissores do controle leem alto\ne o controle fecha a água",
                loc="left", fontsize=11)
    a.set(xlim=(0, 1100 / 60), ylim=(-15, 85), xlabel="tempo [min]", ylabel="nível real [%]")
    antes = perda(a_ativo=False, b_ativo=False)      # o unico disparo falhou
    piso = int(np.argmax(antes["agua"] <= -50))
    b.plot(antes["t"][:piso], antes["agua"][:piso], color=RED, label="antes: um disparo só")
    b.plot(antes["t"][piso - 1], antes["agua"][piso - 1], "x", color=RED, ms=8, mew=2)
    b.text(antes["t"][piso - 1] + 1.3, -50, "piso do modelo", fontsize=8.5, color=INK2, va="center")
    r = perda(a_ativo=False)
    b.plot(r["t"], r["agua"], color=BLUE, label="agora: o segundo disparo atua")
    b.set_title("Toda a água principal para\ne o disparo principal não atua",
                loc="left", fontsize=11)
    b.set(xlim=(0, 60), ylim=(-55, 85), xlabel="tempo [s]", ylabel="água que há de fato [%]")
    for ax in (a, b):
        ax.axhline(0, color=MUTED, lw=1.2, ls="--")
        ax.text(0.99, -1.5, "fundo da faixa de medição", va="top", ha="right", fontsize=9,
                color=INK2, transform=ax.get_yaxis_transform())
        ax.grid(axis="y"); ax.legend(loc="upper right")
    fig.suptitle("16 · Duas falhas que esvaziavam o gerador e agora não esvaziam",
                 x=0.01, ha="left", fontsize=14)
    return finish(fig, os.path.join(FIGS, "fig16_disparo_diverso.png"))


if __name__ == "__main__":
    apply_style()
    print(f"alvo {ALVO_SIL3:.0e}/ano -> PFD exigida {EXIGIDA:.2e}, SIL {sil_exigido(EXIGIDA)}\n")
    print("casos: PFDavg, vezes a exigida; dano total por ano com medicoes separadas")
    for i, c in enumerate(CASOS, 1):
        print(f"  {i:>2} {c.nome:<46}{c.pfd:.2e}  faixa SIL {faixa_sil(c.pfd)}  {c.pfd / EXIGIDA:5.2f} x  "
              f"dano {dano_total(c):.1e}  {'atende' if dano_total(c) <= ALVO_SIL3 else 'nao atende'}")
    p, d, j = ESCOLHIDO.disparos()
    print(f"\nescolhido: principal {p:.2e}  diverso {d:.2e}  juntos {j:.2e}  AFW {ESCOLHIDO.afw:.2e}")
    q, erro = sorteio()
    print(f"conferencia por sorteio: {q:.2e} +- {erro:.0e}")
    print(f"dano {CAUSA:.3f} x {ESCOLHIDO.pfd:.2e} = {ESCOLHIDO.dano():.1e}; medicao em comum "
          f"{dano_por_medicao(False):.1e}, separada {dano_por_medicao(True):.1e}; "
          f"total {dano_total(ESCOLHIDO):.1e}\n")
    print("uma premissa por vez")
    for nome, c, causa in variacoes():
        e = ALVO_SIL3 / causa
        print(f"  {nome:<44}{c.pfd:.2e} de {e:.2e}  {'atende' if c.pfd <= e else 'nao atende'}")
    print("\nsimulacao: menor agua entre todas as cargas e faltas [% da faixa]")
    for nome, kw in SITUACOES:
        v, q_, r_ = pior(**kw)
        print(f"  {nome:<42}{v:6.1f}  (carga {100 * q_:.0f} %, sobra {100 * r_:.0f} %)")
    for v in (0.05, 0.10):
        print(f"  vazoes de A e B escondem {100 * v:.0f} % da falta    {pior(vies=v)[0]:6.1f}")
    print("uma hora com AFW: maior nivel ou agua, e faixa no fim")
    for nome, kw in (("dois trens", {}), ("um regulador emperrado aberto", dict(regulador_aberto=True)),
                     ("dois transmissores de A no alto", dict(falhas_a=DOIS_ALTOS)),
                     ("dois transmissores de A no baixo", dict(falhas_a=DOIS_BAIXOS))):
        r = perda(0.4, 0.0, duracao=3600, **kw)
        m = np.maximum(r["nivel"], r["agua"]); fim = r["agua"][-12000:]
        print(f"  {nome:<34}maior {m.max():5.1f}  fim {fim.min():5.1f} a {fim.max():5.1f}")
    print("manobras sem defeito, trips:", manobras_sem_defeito())
    for nome, kw in (("antes", dict(dupla=False)), ("agora", dict(dupla=True)),
                     ("agora, com A tambem enganado", dict(dupla=True, tambem_a=True))):
        r = controle_enganado(**kw)
        print(f"  controle enganado, {nome}: nivel minimo {r['NR'].min():.0f} %, {r['trip_log'][:2]}")
    print(fig_casos()); print(fig_simulacao())
