"""Dois testes de honestidade sobre o resultado principal.

1. De onde vem o ganho? Compara "agente + governor" com "linha de base + governor".
2. Onde está o limite da garantia? Planta real mais severa que o nominal (K_sw e tau_sw
   fora do nominal), comparando: linha de base sozinha, governor com o modelo nominal e
   governor com o modelo certo.

    python scripts/robustez_modelo.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from aegis import ThreeElement, MisguidedAgent, SafetyGovernor, Envelope, run, sequence, evaluate
from aegis.plant import PlantParams

BASE = dict(Kp=0.025, Ki=0.0003, Kd=0.15)
LOAD_SEVERE = sequence([(120, 145, 1.0, 0.45), (500, 560, 0.45, 0.95)])
COLS = ["IAE [%.s]", "desvio maximo [%]", "margem minima ao trip [%]", "trips"]


def baseline():
    return ThreeElement(0.1, **BASE)


def linha(nome, r, gov=None):
    m = evaluate(r)
    extra = f"  vetos {gov.interventions}{'  LOCKOUT' if gov.locked_out else ''}" if gov else ""
    print(f"{nome:<44}" + "".join(f"{m[c]:>12.1f}" for c in COLS) + extra)


def main():
    print(f"{'':<44}" + "".join(f"{c[:11]:>12}" for c in COLS))
    print("--- 1. de onde vem o ganho (rejeição de carga severa) ---")
    linha("linha de base", run(baseline(), duration=800, load=LOAD_SEVERE))
    g = SafetyGovernor(baseline(), PlantParams(), Envelope())
    linha("linha de base + governor", run(baseline(), duration=800, load=LOAD_SEVERE, governor=g), g)
    g = SafetyGovernor(baseline(), PlantParams(), Envelope())
    linha("agente + governor", run(MisguidedAgent(0.1, Kd_wrong=0.55), duration=800,
                                   load=LOAD_SEVERE, governor=g), g)

    print("--- 2. planta real diferente do nominal ---")
    for ksw, tau in [(70, 12), (110, 12), (90, 8), (90, 18)]:
        real = PlantParams(K_sw=ksw, tau_sw=tau)
        print(f"  planta: K_sw = {ksw} (nominal 90), tau_sw = {tau} s (nominal 12)")
        linha("    linha de base sozinha", run(baseline(), duration=800, load=LOAD_SEVERE, params=real))
        g = SafetyGovernor(baseline(), PlantParams(), Envelope())
        linha("    agente + governor (modelo nominal)", run(MisguidedAgent(0.1, Kd_wrong=0.55), duration=800,
              load=LOAD_SEVERE, governor=g, params=real), g)
        g = SafetyGovernor(baseline(), real, Envelope())
        linha("    agente + governor (modelo certo)", run(MisguidedAgent(0.1, Kd_wrong=0.55), duration=800,
              load=LOAD_SEVERE, governor=g, params=real), g)

if __name__ == "__main__":
    main()
