"""Agua auxiliar (AFW) depois do trip: nao encher demais, nao secar. Figura 11."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np
import matplotlib.pyplot as plt

from aegis.plant import PlantParams, SteamGenerator
from aegis.protection import ProtectionSystem, TripSetpoints
from aegis.sensors import FlowRack, SensorFault, SensorRack
from aegis.simulator import VAZAO_AFW
from scripts.plotting import (AQUA, BLUE, INK2, MUTED, ORANGE, RED, apply_style,
                              finish)

FIGS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "figs")
DT = 0.1
CALORES = (0.01, 0.03, 0.05, 0.07, 0.08)    # vapor que sai apos o trip


def _pior(r, a, b):
    """Extremos do nivel e da agua acumulada no trecho [a, b)."""
    x = np.concatenate([r["nivel"][a:b], r["agua"][a:b]])
    return (float(x.min()), float(x.max())) if len(x) else (np.nan, np.nan)


def ensaio(carga=0.4, agua=0.2, vapor=0.05, modo="novo", duracao=3600,
           faults=None, falha_apos_afw=None, semente=7, planta=None, fechamento=5,
           inventario_baixo=True, vies_agua=0.0, vies_vapor=0.0):
    """
    Evento: a agua principal salta para `agua` [fracao da nominal], com a usina em
    `carga`. Depois do trip, saem `vapor` de calor residual.

    modo   "novo"     regulador + isolamento
           "antigo"   AFW sempre aberta, como era antes
           "aberto"   regulador emperrado aberto: so o isolamento protege
           "fechado"  regulador emperrado fechado: limite conhecido
    falha_apos_afw    falhas de sensor que so comecam quando a AFW atua
    inventario_baixo  False desliga o LO-LO de inventario, como era antes dele
    vies_*            erro fixo dos tres canais de vazao [fracao da nominal]
    """
    sg = SteamGenerator(PlantParams(q0=carga, u_max=3.0, **(planta or {})), DT)
    tau_valvula = sg.p.tau_valve
    rack = SensorRack(seed=semente, faults=faults)
    flows = FlowRack(seed=semente + 200, faults=[
        SensorFault("bias", 0.0, value=v) for v in [vies_agua] * 3 + [vies_vapor] * 3])
    sp = TripSetpoints() if inventario_baixo else TripSetpoints(lo_inv=float("-inf"))
    rps, t_afw, t_iso, q_iso = ProtectionSystem(sp, DT), None, None, 0.0
    n = int(duracao / DT)
    rec = {k: np.zeros(n) for k in ("t", "nivel", "agua", "afw")}
    for i in range(n):
        t = i * DT
        s = rps.scan(rack.read(sg.NR, t), t, *flows.read(sg.q_fw, sg.q_st, t))
        if s.afw_actuated and t_afw is None:
            t_afw = t
            for canal, f in zip(rack.channels, falha_apos_afw or ()):
                if f is not None:
                    canal.fault = SensorFault(f.kind, t, f.rate, f.value)
        if s.fw_isolated and t_iso is None:
            t_iso, q_iso = t, sg.q_fw
        afw = {"novo": s.afw_abertura, "antigo": 1.0,
               "aberto": float(not s.afw_isolada), "fechado": 0.0}[modo]
        afw = VAZAO_AFW * afw if s.afw_actuated else 0.0
        if t_iso is not None:           # agua principal fecha em rampa
            sg.p.tau_valve = DT if t < t_iso + fechamento else tau_valvula
            q = q_iso * max(0.0, 1 - (t - t_iso) / fechamento) + afw
        else:
            q = afw if s.afw_actuated else agua
        sg.step(0.0, vapor if rps.tripped else carga, afw_flow=q)
        rec["t"][i], rec["nivel"][i], rec["agua"][i] = sg.t, sg.NR, sg.m
        rec["afw"][i] = afw
    k = n if t_afw is None else int(round(t_afw / DT))
    rec.update(t_afw=t_afw, trips=rps.log, manobras=rps.afw_log)
    rec["minimo"], rec["maximo"] = _pior(rec, k, n)         # desde a atuacao da AFW
    rec["min_final"], rec["max_final"] = _pior(rec, n - n // 3, n)     # terco final
    return rec


def travado(valor):
    """Leitura fixa: o desvio e tao grande que satura a faixa do transmissor."""
    return SensorFault("bias", 0.0, value=1e3 if valor == "alto" else -1e3)


def deriva(taxa):
    return SensorFault("drift", 0.0, rate=taxa)


CASOS = [
    ("falta de agua a 40 % de carga", {}),
    ("falta de agua a 100 % de carga (agua cai a 80 %)", dict(carga=1.0, agua=0.8)),
    ("agua demais a 40 % (valvula toda aberta)", dict(carga=0.4, agua=1.2)),
    ("agua demais a 5 % (valvula toda aberta)", dict(carga=0.05, agua=1.2)),
    ("um transmissor preso no alto", dict(faults=[travado("alto"), None, None])),
    ("um transmissor preso no baixo", dict(faults=[travado("baixo"), None, None])),
    ("regulador emperrado aberto", dict(modo="aberto")),
    ("shrink 22 % mais forte", dict(planta=dict(K_sw=110.0))),
    ("shrink 33 % mais rapido", dict(planta=dict(tau_sw=8.0))),
]
LIMITES = [
    ("dois transmissores presos no alto apos a atuacao",
     dict(falha_apos_afw=[travado("alto"), travado("alto"), None])),
    ("dois transmissores presos no baixo apos a atuacao",
     dict(falha_apos_afw=[travado("baixo"), travado("baixo"), None])),
    ("regulador emperrado fechado", dict(modo="fechado")),
]


def linha(nome, kw):
    r = ensaio(**kw)
    atuou = "nao atua" if r["t_afw"] is None else f"{r['t_afw']:5.0f} s"
    print(f"  {nome:<52}{atuou:>9}  min {r['minimo']:6.1f}  max {r['maximo']:6.1f}  "
          f"final {r['min_final']:5.1f} a {r['max_final']:5.1f}  manobras {len(r['manobras'])}")


def fig_afw():
    fig, (a, b) = plt.subplots(1, 2, figsize=(11, 4.8), sharey=True)
    for modo, cor, nome in (("antigo", RED, "antes: AFW sempre aberta"),
                            ("novo", BLUE, "agora: vazão regulada"),
                            ("aberto", ORANGE, "regulador emperrado: só o isolamento")):
        r = ensaio(modo=modo, inventario_baixo=modo != "antigo")
        a.plot(r["t"] / 60, r["nivel"], color=cor, label=nome)
    for q, cor in zip((0.01, 0.05, 0.08), (AQUA, BLUE, ORANGE)):
        r = ensaio(vapor=q)
        b.plot(r["t"] / 60, r["nivel"], color=cor, label=f"saem {100 * q:.0f} % em vapor")
    a.set_title("Falta água, o reator desliga e a AFW entra", loc="left", fontsize=11)
    b.set_title("Com a correção, para cada calor residual", loc="left", fontsize=11)
    a.set(ylabel="nível real [%]", ylim=(-5, 155))
    for ax in (a, b):
        ax.set(xlim=(0, 60), xlabel="tempo [min]")
        for y, nome in ((100, "limite 100 %"), (0, "fundo da faixa de medição")):
            ax.axhline(y, color=MUTED, lw=1.2, ls="--")
            ax.text(59.5, y + 1.5, nome, fontsize=9, color=INK2, ha="right")
        ax.grid(axis="y")
    a.legend(loc="upper right", bbox_to_anchor=(1.0, 0.95))
    b.legend(loc="upper right", bbox_to_anchor=(1.0, 0.95))
    fig.suptitle("11 · A água auxiliar repõe o que evapora, sem encher nem secar",
                 x=0.01, ha="left", fontsize=14)
    return finish(fig, os.path.join(FIGS, "fig11_agua_auxiliar.png"))


if __name__ == "__main__":
    apply_style()
    print("1 h de simulacao; min e max do nivel e da agua desde a atuacao da AFW [% NR]")
    print("\nantes da correcao")
    for nome, kw in CASOS[:4]:
        linha(nome, dict(kw, modo="antigo", inventario_baixo=False))
    print("\ncom a correcao")
    for nome, kw in CASOS:
        linha(nome, kw)
    print("\ncalor residual (vapor que sai)")
    for q in CALORES:
        linha(f"{100 * q:.0f} %", dict(vapor=q))
    print("\nlimites conhecidos")
    for nome, kw in LIMITES:
        linha(nome, kw)
    print(fig_afw())
