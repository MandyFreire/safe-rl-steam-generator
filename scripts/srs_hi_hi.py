"""Numeros da SRS da SIF HI-HI: plano de teste, tempo de resposta e figura 9."""
import os
import sys
from dataclasses import replace

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np
import matplotlib.pyplot as plt

from aegis.lopa import ALVO, HI_HI
from aegis.plant import PlantParams, SteamGenerator
from aegis.proof_test import (BOMBAS, MES, NA_PARADA, TRIMESTRAL, parcelas,
                              pfd_plano, proposta)
from aegis.protection import ProtectionSystem
from aegis.sensors import FlowRack, SensorFault, SensorRack
from aegis.sil import TRANSMISSOR_CONS, VALVULA_CONS, sif_hi_hi
from scripts.plotting import (AQUA, BLUE, INK2, ORANGE, RED, SURFACE,
                              apply_style, finish)

FIGS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "figs")
EXIGIDA = HI_HI.pfd_exigida(ALVO)
CONS = dict(transmissor=TRANSMISSOR_CONS, valvula=VALVULA_CONS)
PERFEITO = replace(TRIMESTRAL, cobertura=1.0)
ANUAL = NA_PARADA


def opcoes():
    """Do teste anual de hoje a proposta, uma mudanca por vez."""
    hoje, nova = sif_hi_hi(), proposta()
    return [
        ("hoje: tudo\numa vez por ano", parcelas(hoje, ANUAL, ANUAL)),
        ("tudo a cada 3 meses,\nteste perfeito", parcelas(hoje, PERFEITO, PERFEITO)),
        ("tudo a cada 3 meses,\nteste revela 90 %", parcelas(hoje, TRIMESTRAL, TRIMESTRAL)),
        ("válvulas só na\nparada anual", parcelas(hoje, TRIMESTRAL, NA_PARADA)),
        ("+ lógica duplicada", parcelas(nova, TRIMESTRAL, NA_PARADA)),
        ("+ desarme das bombas\n(proposta)", parcelas(nova, TRIMESTRAL, NA_PARADA, BOMBAS)),
    ]


def sensibilidade():
    def p(sif=None, e=TRIMESTRAL, f=NA_PARADA, **kw):
        return pfd_plano(sif or proposta(), e, f, BOMBAS, **kw)
    def parada(m):
        return dict(e=replace(TRIMESTRAL, parada=m * MES), f=replace(NA_PARADA, parada=m * MES))
    def oculta(r):
        return dict(e=replace(TRIMESTRAL, oculta=r), f=replace(NA_PARADA, oculta=r))
    return [
        ("proposta", p()),
        ("dados conservadores", p(proposta(**CONS))),
        ("logica simples", p(sif_hi_hi())),
        ("teste trimestral revela 80 %", p(e=replace(TRIMESTRAL, cobertura=0.8))),
        ("teste trimestral revela 60 %", p(e=replace(TRIMESTRAL, cobertura=0.6))),
        ("sem teste trimestral", p(e=NA_PARADA)),
        ("parada a cada 18 meses", p(**parada(18))),
        ("parada a cada 24 meses", p(**parada(24))),
        ("18 meses, dados conservadores", p(proposta(**CONS), **parada(18))),
        ("falha comum valvulas-bombas de 10 %", p(beta_diverso=0.10)),
        ("2 % nunca reveladas", p(**oculta(0.02))),
        ("5 % nunca reveladas", p(**oculta(0.05))),
    ]


def ensaio(excesso, fechamento, vies=0.0, turbina=True, semente=7, dt=0.1,
           carga=1.0, inventario=False, vies_agua=0.0, vies_vapor=0.0,
           planta=None, duracao=400):
    """
    Excesso de agua subito [fracao da vazao nominal], a partir de `carga`.
    A agua cai em rampa ate zero em `fechamento` segundos apos o comando.
    `vies` desloca a leitura de nivel dos tres canais; `vies_agua` e
    `vies_vapor`, as de vazao. Sem `inventario`, so o HI-HI de nivel atua.
    """
    sg = SteamGenerator(PlantParams(u_max=3.0, q0=carga, **(planta or {})), dt)
    rack = SensorRack(seed=semente, faults=[SensorFault("bias", 0.0, value=vies)] * 3)
    flows = FlowRack(seed=semente + 200, faults=[
        SensorFault("bias", 0.0, value=v) for v in [vies_agua] * 3 + [vies_vapor] * 3])
    rps, t0, vazao = ProtectionSystem(dt=dt), None, None
    t_, nivel, agua_ = [], [], []
    for i in range(int(duracao / dt)):
        t = i * dt
        vazoes = flows.read(sg.q_fw, sg.q_st, t) if inventario else ()
        s = rps.scan(rack.read(sg.NR, t), t, *vazoes)
        if s.fw_isolated and t0 is None:
            t0, vazao = t, sg.q_fw
            sg.p.tau_valve = dt         # a rampa ja descreve o fechamento
        agua = None if t0 is None else vazao * max(0.0, 1 - (t - t0) / fechamento)
        sg.step(carga + excesso, 0.05 if turbina and s.turbine_trip else carga,
                afw_flow=agua)
        t_.append(sg.t), nivel.append(sg.NR), agua_.append(sg.m)
        if t0 is not None and t > t0 + fechamento + 60:
            break
    return dict(t=np.array(t_), nivel=np.array(nivel), agua=np.array(agua_),
                t_trip=t0, causa=rps.log[-1][1].split(" ->")[0] if t0 is not None else None)


def pico(excesso, fechamento, vies=0.0, turbina=True, semente=7, dt=0.1):
    """Maior nivel real [% NR] a plena carga, so com o HI-HI de nivel."""
    return ensaio(excesso, fechamento, vies, turbina, semente, dt)["nivel"].max()


def pior_pico(excesso, fechamento, vies=0.0):
    """Pior caso entre sementes de ruido, com e sem trip da turbina."""
    return max(pico(excesso, fechamento, vies, tb, s)
               for tb in (False, True) for s in range(5))


def folga_para_teste(sif):
    """Horas por trimestre fora de servico que ainda cabem na PFD exigida."""
    return (EXIGIDA - pfd_plano(sif, PERFEITO, PERFEITO)) * 3 * MES


def fig_plano():
    linhas = opcoes()[::-1]
    fig, ax = plt.subplots(figsize=(9.5, 5.2))
    y = np.arange(len(linhas))
    esq = np.zeros(len(linhas))
    for chave, nome, cor in (("sensores", "transmissores", BLUE), ("logica", "lógica", ORANGE),
                             ("valvulas", "válvulas e bombas", AQUA)):
        v = np.array([1e3 * p[chave] for _, p in linhas])
        ax.barh(y, v, left=esq, color=cor, height=0.5, label=nome,
                edgecolor=SURFACE, linewidth=1.5)
        esq += v
    for yi, tot in zip(y, esq):
        perto = 0 < 1e3 * EXIGIDA - tot < 0.4       # nao escrever sobre a linha
        ax.text((1e3 * EXIGIDA if perto else tot) + 0.08, yi,
                f"{tot:.1f}".replace(".", ","), va="center", fontsize=9)
    ax.axvline(1e3 * EXIGIDA, ymax=0.92, color=RED, lw=1.2)
    ax.text(1e3 * EXIGIDA, len(linhas) - 0.45, "máximo exigido (1,4)", ha="center",
            va="bottom", fontsize=9, color=INK2)
    ax.set_yticks(y, [n for n, _ in linhas])
    ax.tick_params(axis="y", length=0)
    ax.set(xlim=(0, 6), ylim=(-0.5, len(linhas) - 0.1), xlabel="PFDavg [× 10⁻³]")
    ax.grid(axis="x"); ax.set_axisbelow(True)
    ax.legend(loc="lower right")
    fig.suptitle("9 · O que falta para o teste trimestral bastar", x=0.01, ha="left",
                 fontsize=14)
    return finish(fig, os.path.join(FIGS, "fig9_plano_de_teste.png"))


if __name__ == "__main__":
    apply_style()
    print(f"PFD exigida {EXIGIDA:.2e}\n\nopcoes (PFDavg x 1e-3)")
    for nome, p in opcoes():
        tot = sum(p.values())
        print(f"  {nome.replace(chr(10), ' '):<42}{1e3 * tot:5.2f}  "
              f"{'atende' if tot <= EXIGIDA else 'nao atende':<11}"
              + "  ".join(f"{k} {1e3 * v:.2f}" for k, v in p.items()))
    print("\nsensibilidade da proposta")
    for nome, v in sensibilidade():
        print(f"  {nome:<42}{1e3 * v:5.2f}  {'atende' if v <= EXIGIDA else 'nao atende'}")
    print(f"\nlogica simples: cabem {60 * folga_para_teste(sif_hi_hi()):.0f} min "
          "por trimestre com a funcao fora de servico")
    print("\npico de nivel [% NR] a plena carga: leitura exata / 2 % baixa")
    for f in (3, 5, 7, 10):
        print(f"  fechamento {f:>2} s  " + "  ".join(
            f"excesso {100 * e:.0f} %: {pior_pico(e, f):.1f}/{pior_pico(e, f, -2):.1f}"
            for e in (0.1, 0.2, 0.25, 0.3, 0.5)))
    print(fig_plano())
