"""
Protecao com dois disparos independentes e dois trens de agua auxiliar (AFW).

Muda so a funcao de falta de agua:
  disparo   qualquer um dos dois sistemas desliga o reator e chama os dois trens
  AFW       cada trem e regulado e isolado pelo nivel do SEU sistema
  medicao   o controle, o sistema A e o sistema B nao dividem transmissores

Por que um trem por sistema: se os dois trens seguissem o nivel do sistema A,
dois transmissores de A presos no alto fechariam toda a AFW, e o disparo de B
nao serviria para nada.

O excesso de agua (HI-HI) continua so com o sistema A, como na SRS.

Sem IA, como tudo nesta camada. No modelo, B usa a mesma conta de A. Numa planta,
tecnologia, programa e equipe seriam outros: um erro na conta atingiria os dois.
"""
from dataclasses import dataclass

from .protection import ProtectionSystem, TripSetpoints


@dataclass
class EstadoDuplo:
    reactor_trip: bool = False
    turbine_trip: bool = False
    fw_isolated: bool = False
    afw_actuated: bool = False
    afw_abertura: float = 0.0       # soma dos trens; 1 trem aberto = 1,0
    lo_alarm: bool = False
    hi_alarm: bool = False
    inventario: tuple = ()
    inventario_lo: tuple = ()


class ProtecaoDupla:
    """
    trens: fracao da capacidade que cada trem de AFW consegue entregar
           (0 = trem parado para manutencao ou quebrado).
    a_ativo / b_ativo: False simula o sistema inteiro fora do ar.
    """

    def __init__(self, sp: TripSetpoints | None = None, dt: float = 0.1,
                 trens=(1.0, 1.0), a_ativo: bool = True, b_ativo: bool = True):
        self.a = ProtectionSystem(sp, dt)
        self.b = ProtectionSystem(sp, dt)
        self.trens, self.ativo = tuple(trens), (a_ativo, b_ativo)
        self.log = []
        self.s = EstadoDuplo()

    def scan(self, a, b, t: float) -> EstadoDuplo:
        """a, b: (niveis, vazoes de agua, vazoes de vapor) de cada sistema."""
        s = self.s
        for nome, sis, leitura, ativo in zip("AB", (self.a, self.b), (a, b), self.ativo):
            if not ativo:
                continue
            niveis, q_agua, q_vapor = leitura
            antes = len(sis.log)
            sis.scan(niveis, t, q_agua, q_vapor)
            for quando, motivo in sis.log[antes:]:
                if "REACTOR" in motivo or nome == "A":
                    self.log.append((quando, f"{nome}: {motivo}"))

        pede = [sis.s.reactor_trip and ativo
                for sis, ativo in zip((self.a, self.b), self.ativo)]
        if any(pede):                       # um chama, os dois trens partem
            s.reactor_trip = s.afw_actuated = True
            self.a.s.afw_actuated = self.b.s.afw_actuated = True
        s.turbine_trip = self.a.s.turbine_trip
        s.fw_isolated = self.a.s.fw_isolated
        s.lo_alarm = self.a.s.lo_alarm or self.b.s.lo_alarm
        s.hi_alarm = self.a.s.hi_alarm or self.b.s.hi_alarm
        s.inventario, s.inventario_lo = self.a.s.inventario, self.a.s.inventario_lo
        # um sistema fora do ar nao regula o seu trem: conta como fechado
        s.afw_abertura = sum(
            cap * sis.s.afw_abertura * ativo
            for cap, sis, ativo in zip(self.trens, (self.a, self.b), self.ativo))
        return s

    @property
    def tripped(self) -> bool:
        return self.s.reactor_trip or self.s.turbine_trip
