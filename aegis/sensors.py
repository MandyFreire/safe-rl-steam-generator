"""Transmissores redundantes de nivel e de vazao, com ruido e modos de falha."""
from dataclasses import dataclass
import numpy as np


@dataclass
class SensorFault:
    kind: str = "none"      # none | drift | stuck | bias
    t_start: float = 1e9
    rate: float = 0.0       # %/s para drift
    value: float = 0.0      # % para bias


class LevelTransmitter:
    FAIXA = (-10.0, 120.0)      # %

    def __init__(self, name: str, noise: float = 0.25, rng=None,
                 fault: SensorFault | None = None):
        self.name = name
        self.noise = noise
        self.rng = rng or np.random.default_rng(0)
        self.fault = fault or SensorFault()
        self._held = None

    def read(self, true_NR: float, t: float) -> float:
        f = self.fault
        y = true_NR + self.rng.normal(0.0, self.noise)
        if t >= f.t_start:
            if f.kind == "drift":
                y = y + f.rate * (t - f.t_start)
            elif f.kind == "bias":
                y = y + f.value
            elif f.kind == "stuck":
                if self._held is None:
                    self._held = y
                y = self._held
        return float(np.clip(y, *self.FAIXA))


class SensorRack:
    """Rack de 3 canais independentes (redundancia para votacao 2oo3)."""

    def __init__(self, seed: int = 7, noise: float = 0.25, faults=None):
        rng = np.random.default_rng(seed)
        faults = faults or [None, None, None]
        self.channels = [
            LevelTransmitter(f"LT-{i+1}", noise,
                             np.random.default_rng(rng.integers(1e6)), faults[i])
            for i in range(3)
        ]

    def read(self, true_NR: float, t: float):
        return [c.read(true_NR, t) for c in self.channels]


class FlowTransmitter(LevelTransmitter):
    FAIXA = (0.0, 1.5)          # fracao da vazao nominal


class FlowRack:
    """
    3 canais de vazao de agua e 3 de vapor, exclusivos da protecao.
    faults: ate 6 falhas, na ordem agua 1-3, vapor 1-3.
    """

    def __init__(self, seed: int = 7, noise: float = 0.006, faults=None):
        rng = np.random.default_rng(seed)
        faults = faults or [None] * 6
        self.channels = [
            FlowTransmitter(f"FT-{i+1}", noise,
                            np.random.default_rng(rng.integers(1e6)), faults[i])
            for i in range(6)
        ]

    def read(self, q_agua: float, q_vapor: float, t: float):
        """Devolve (3 leituras de agua, 3 leituras de vapor)."""
        y = [c.read(q, t) for c, q in zip(self.channels,
                                          [q_agua] * 3 + [q_vapor] * 3)]
        return y[:3], y[3:]
