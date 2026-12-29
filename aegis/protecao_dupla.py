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

Terceiro trem, opcional: segue o sistema que pedir MENOS agua. Se seguisse o
que pede mais, dois transmissores presos no baixo encheriam o gerador quase tres
vezes mais depressa. O custo: com um sistema fora do ar, sobra o trem do outro.

Alarme de resfriamento perdido: se o nivel continuar no LO-LO minutos depois do
desligamento, a AFW nao esta dando conta e o operador precisa iniciar o feed and
bleed. O alarme so anuncia: o feed and bleed nao existe neste modelo.

Sem IA, como tudo nesta camada. No modelo, B usa a mesma conta de A. Numa planta,
tecnologia, programa e equipe seriam outros: um erro na conta atingiria os dois.
"""
from dataclasses import dataclass

from .protection import ProtectionSystem, TripSetpoints

ATRASO_ALARME = 300.0   # s no LO-LO, depois do trip, ate chamar o operador (premissa)


@dataclass
class EstadoDuplo:
    reactor_trip: bool = False
    turbine_trip: bool = False
    fw_isolated: bool = False
    afw_actuated: bool = False
    afw_abertura: float = 0.0       # soma dos trens; 1 trem aberto = 1,0
    lo_alarm: bool = False
    hi_alarm: bool = False
    resfriamento_perdido: bool = False      # alarme para o feed and bleed
    inventario: tuple = ()
    inventario_lo: tuple = ()


class ProtecaoDupla:
    """
    trens: dois ou tres; fracao da capacidade que cada um consegue entregar
           (0 = trem parado para manutencao ou quebrado).
    a_ativo / b_ativo: False simula o sistema inteiro fora do ar.
    """

    def __init__(self, sp: TripSetpoints | None = None, dt: float = 0.1,
                 trens=(1.0, 1.0), a_ativo: bool = True, b_ativo: bool = True):
        self.a = ProtectionSystem(sp, dt)
        self.b = ProtectionSystem(sp, dt)
        if len(tuple(trens)) not in (2, 3):
            raise ValueError("use dois ou tres trens")
        self._t_seco = [None, None]     # desde quando cada sistema ve nivel baixo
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
        pedidos = [sis.s.afw_abertura * ativo
                   for sis, ativo in zip((self.a, self.b), self.ativo)]
        pedidos.append(min(pedidos))        # terceiro trem, se houver
        s.afw_abertura = sum(cap * p for cap, p in zip(self.trens, pedidos))

        for i, (sis, ativo) in enumerate(zip((self.a, self.b), self.ativo)):
            if not (s.reactor_trip and ativo and sis.s.votes_lo >= 2):
                self._t_seco[i] = None
            elif self._t_seco[i] is None:
                self._t_seco[i] = t
            elif t - self._t_seco[i] >= ATRASO_ALARME and not s.resfriamento_perdido:
                s.resfriamento_perdido = True
                self.log.append((t, f"{'AB'[i]}: RESFRIAMENTO PERDIDO -> chamar feed and bleed"))
        return s

    @property
    def tripped(self) -> bool:
        return self.s.reactor_trip or self.s.turbine_trip
