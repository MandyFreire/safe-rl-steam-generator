"""
Camada de PROTECAO (RPS / ESFAS) - deterministica, simples, auditavel.

Principio de projeto do AEGIS: esta camada NUNCA contem IA.
Ela e a funcao instrumentada de seguranca (SIF): bistaveis por canal,
votacao 2-out-of-3, tempo de resposta declarado, latch e reset manual.
Toda a logica cabe em uma pagina e pode ser testada exaustivamente -
que e exatamente o que uma reivindicacao de SIL exige (IEC 61508 /
IEC 61511; para nuclear, IEC 61513 e a defesa em profundidade da AIEA).

Funcoes implementadas (analogas a uma planta PWR real):
  LO-LO nivel  -> REACTOR_TRIP + atuacao da agua de alimentacao auxiliar (AFW)
  HI-HI nivel  -> TURBINE_TRIP + isolamento da agua de alimentacao (FWI)
  HI-HI inventario -> as mesmas acoes do HI-HI de nivel
  LO-LO inventario -> as mesmas acoes do LO-LO de nivel
  AFW, depois de atuada -> vazao regulada pelo nivel, com isolamento em nivel
                           alto e reabertura automatica em nivel baixo

Por que dois disparos para o mesmo perigo: enquanto entra agua demais, o
shrink segura o nivel medido para baixo. Com excesso grande (carga parcial), o
nivel so chega a 80 % depois que a agua que vai transbordar ja entrou. O
segundo disparo soma ao nivel o que o shrink esconde, a partir das vazoes de
agua e de vapor. Ele nao substitui o primeiro: sem vazoes, o HI-HI de nivel
continua igual.

Na falta de agua acontece o espelho: o swell segura o nivel medido para cima, e
o LO-LO de nivel dispara tarde ou nunca. O LO-LO de inventario desconta o que o
swell acrescenta, com as mesmas vazoes, e tambem so se soma ao de nivel.

Por que a AFW nao trava fechada: ela remove o calor residual do reator. O
isolamento da agua principal pode ficar travado; o da auxiliar, nao. Na duvida
(sinal perdido), o canal pede agua. Com 2oo3, fechar e abrir nunca sao votados
ao mesmo tempo: precisariam de quatro canais.
Alarmes LO/HI apenas anunciam - nao atuam.
"""
from dataclasses import dataclass, field
from math import isfinite
from typing import List


@dataclass
class TripSetpoints:
    lo_lo: float = 20.0     # % NR
    hi_hi: float = 80.0     # % NR
    lo_alarm: float = 35.0
    hi_alarm: float = 65.0
    deadband: float = 2.0   # % histerese para reset do bistavel
    response_time: float = 1.0   # s entre voto valido e atuacao
    hi_inv: float = 85.0         # % NR, inventario previsto apos o isolamento
    lo_inv: float = 15.0         # % NR, inventario previsto apos o trip do reator
    afw_plena: float = 35.0      # % NR, vazao total abaixo daqui; reabre o isolamento
    afw_nula: float = 65.0       # % NR, regulador fechado acima daqui
    afw_isola: float = 70.0      # % NR, isolamento, se o regulador nao fechar


@dataclass
class ModeloInventario:
    """
    Constantes nominais do gerador, declaradas aqui para a protecao nao depender
    do simulador (um teste confere que sao as mesmas de PlantParams).

    antecipacao: a agua continua entrando durante a resposta da logica (1 s) e o
    fechamento em rampa das valvulas (5 s, que equivalem a 2,5 s de vazao cheia).

    antecipacao_falta: a agua continua saindo durante a resposta da logica (1 s) e
    a queda da vazao de vapor depois do trip (constante de tempo de 6 s).
    """
    K_m: float = 5.0            # %/s por fracao de excesso de agua
    K_sw: float = 90.0          # % escondidos por fracao de excesso
    tau_sw: float = 12.0        # s
    antecipacao: float = 3.5    # s
    antecipacao_falta: float = 7.0      # s


@dataclass
class ProtectionState:
    reactor_trip: bool = False
    turbine_trip: bool = False
    afw_actuated: bool = False
    fw_isolated: bool = False
    lo_alarm: bool = False
    hi_alarm: bool = False
    votes_lo: int = 0
    votes_hi: int = 0
    votes_inv: int = 0
    votes_inv_lo: int = 0
    channel_lo: List[bool] = field(default_factory=lambda: [False] * 3)
    channel_hi: List[bool] = field(default_factory=lambda: [False] * 3)
    channel_inv: List[bool] = field(default_factory=lambda: [False] * 3)
    channel_inv_lo: List[bool] = field(default_factory=lambda: [False] * 3)
    inventario: List[float] = field(default_factory=list)   # % NR, por canal
    inventario_lo: List[float] = field(default_factory=list)
    afw_regulador: float = 0.0      # abertura pedida, fracao da capacidade da AFW
    afw_isolada: bool = False       # sem trava: reabre sozinha em nivel baixo
    votes_afw_fecha: int = 0
    votes_afw_abre: int = 0
    channel_afw_fecha: List[bool] = field(default_factory=lambda: [False] * 3)
    channel_afw_abre: List[bool] = field(default_factory=lambda: [False] * 3)

    @property
    def afw_abertura(self) -> float:
        """Fracao da capacidade da AFW que chega ao gerador."""
        return self.afw_regulador if self.afw_actuated and not self.afw_isolada else 0.0


class ProtectionSystem:
    """RPS/ESFAS 2oo3 com latch. Reset apenas por acao manual explicita."""

    def __init__(self, sp: TripSetpoints | None = None, dt: float = 0.1,
                 voting: str = "2oo3", modelo: ModeloInventario | None = None):
        self.sp = sp or TripSetpoints()
        self.mod = modelo or ModeloInventario()
        self.dt = dt
        self.voting = voting
        self.reset()

    def reset(self):
        self.s = ProtectionState()
        self._t_lo = None      # instante em que o voto LO ficou valido
        self._t_hi = None
        self._t_inv = None
        self._t_inv_lo = None
        self._t_afw = None
        self._shrink = [0.0] * 3    # fracao escondida, uma por canal
        self.t = 0.0
        self.log = []               # so trips
        self.afw_log = []           # isolamentos e reaberturas da AFW
        return self.s

    # --- bistaveis por canal, com histerese ---
    def _bistables(self, readings, prev, setpoint, direction):
        out = []
        for y, p in zip(readings, prev):
            if direction == "lo":
                trig = y <= setpoint if not p else y <= setpoint + self.sp.deadband
            else:
                trig = y >= setpoint if not p else y >= setpoint - self.sp.deadband
            out.append(bool(trig))
        return out

    def _vote(self, bits) -> bool:
        n = sum(bits)
        if self.voting == "2oo3":
            return n >= 2
        if self.voting == "1oo3":
            return n >= 1
        if self.voting == "1oo1":       # canal unico, para comparacao didatica
            return bits[0]
        raise ValueError(self.voting)

    def _inventario_previsto(self, readings, q_agua, q_vapor):
        """
        Duas previsoes por canal, a partir do nivel sem o shrink ou o swell:
          alta    nivel que restara depois de fechar as valvulas de agua
          baixa   nivel que restara depois de desligar o reator
        Sinal perdido leva o canal para a posicao de trip nas duas.
        """
        k, alta, baixa = self.mod, [], []
        for i, (y, qa, qv) in enumerate(zip(readings, q_agua, q_vapor)):
            if not (isfinite(y) and isfinite(qa) and isfinite(qv)):
                alta.append(float("inf"))
                baixa.append(float("-inf"))
                continue
            excesso = qa - qv           # negativo quando falta agua
            self._shrink[i] += self.dt / k.tau_sw * (excesso - self._shrink[i])
            agua = y + k.K_sw * self._shrink[i]
            alta.append(agua + k.K_m * k.antecipacao * max(excesso, 0.0))
            baixa.append(agua + k.K_m * k.antecipacao_falta * min(excesso, 0.0))
        return alta, baixa

    def _desligar_reator(self, t, motivo):
        self.s.reactor_trip = True
        self.s.afw_actuated = True
        self.log.append((t, f"{motivo} -> REACTOR TRIP + AFW"))

    def _isolar_agua(self, t, motivo):
        self.s.turbine_trip = True
        self.s.fw_isolated = True
        self.log.append((t, f"{motivo} -> TURBINE TRIP + FW ISOLATION"))

    def _controlar_afw(self, readings, t):
        """
        Duas barreiras contra o enchimento, so depois de a AFW atuar:
          regulador   vazao proporcional ao nivel (mediana dos canais)
          isolamento  2oo3 em nivel alto, se o regulador falhar aberto
        Sinal perdido conta como nivel baixo nas duas.
        """
        s, sp = self.s, self.sp
        y = [v if isfinite(v) else float("-inf") for v in readings]
        s.channel_afw_fecha = self._bistables(y, s.channel_afw_fecha, sp.afw_isola, "hi")
        s.channel_afw_abre = self._bistables(y, s.channel_afw_abre, sp.afw_plena, "lo")
        s.votes_afw_fecha = sum(s.channel_afw_fecha)
        s.votes_afw_abre = sum(s.channel_afw_abre)

        falta = (sp.afw_nula - sorted(y)[1]) / (sp.afw_nula - sp.afw_plena)
        s.afw_regulador = min(1.0, max(0.0, falta))

        # abrir tem prioridade sobre fechar em qualquer votacao
        abre = self._vote(s.channel_afw_abre)
        muda = abre if s.afw_isolada else self._vote(s.channel_afw_fecha) and not abre
        if not (s.afw_actuated and muda):
            self._t_afw = None
        elif self._t_afw is None:
            self._t_afw = t
        elif t - self._t_afw >= sp.response_time:
            s.afw_isolada = not s.afw_isolada
            self._t_afw = None
            self.afw_log.append((t, "nivel alto -> AFW isolada" if s.afw_isolada
                                 else "nivel baixo -> AFW reaberta"))

    def scan(self, readings, t: float, q_agua=None, q_vapor=None) -> ProtectionState:
        """
        readings         : nivel dos 3 canais [% NR]
        q_agua, q_vapor  : vazoes dos 3 canais [fracao da nominal]. Sem elas, so
                           os disparos por nivel ficam ativos.
        """
        if (q_agua is None) != (q_vapor is None):
            raise ValueError("informe as duas vazoes, ou nenhuma")
        s, sp = self.s, self.sp
        self.t = t

        s.channel_lo = self._bistables(readings, s.channel_lo, sp.lo_lo, "lo")
        s.channel_hi = self._bistables(readings, s.channel_hi, sp.hi_hi, "hi")
        s.votes_lo, s.votes_hi = sum(s.channel_lo), sum(s.channel_hi)

        s.lo_alarm = sum(y <= sp.lo_alarm for y in readings) >= 2
        s.hi_alarm = sum(y >= sp.hi_alarm for y in readings) >= 2

        # --- LO-LO: trip do reator + AFW ---
        if self._vote(s.channel_lo):
            if self._t_lo is None:
                self._t_lo = t
            elif t - self._t_lo >= sp.response_time and not s.reactor_trip:
                self._desligar_reator(t, "LO-LO NR")
        else:
            self._t_lo = None

        # --- LO-LO de inventario: as mesmas acoes, sem o engano do swell ---
        if q_agua is not None:
            s.inventario, s.inventario_lo = self._inventario_previsto(
                readings, q_agua, q_vapor)
            s.channel_inv_lo = self._bistables(s.inventario_lo, s.channel_inv_lo,
                                               sp.lo_inv, "lo")
            s.votes_inv_lo = sum(s.channel_inv_lo)
        if q_agua is not None and self._vote(s.channel_inv_lo):
            if self._t_inv_lo is None:
                self._t_inv_lo = t
            elif t - self._t_inv_lo >= sp.response_time and not s.reactor_trip:
                self._desligar_reator(t, "LO-LO INVENTARIO")
        else:
            self._t_inv_lo = None

        self._controlar_afw(readings, t)

        # --- HI-HI: trip da turbina + isolamento de agua ---
        if self._vote(s.channel_hi):
            if self._t_hi is None:
                self._t_hi = t
            elif t - self._t_hi >= sp.response_time and not s.turbine_trip:
                self._isolar_agua(t, "HI-HI NR")
        else:
            self._t_hi = None

        # --- HI-HI de inventario: as mesmas acoes, antes de o nivel subir ---
        if q_agua is not None:
            s.channel_inv = self._bistables(s.inventario, s.channel_inv,
                                            sp.hi_inv, "hi")
            s.votes_inv = sum(s.channel_inv)
        if q_agua is not None and self._vote(s.channel_inv):
            if self._t_inv is None:
                self._t_inv = t
            elif t - self._t_inv >= sp.response_time and not s.turbine_trip:
                self._isolar_agua(t, "HI-HI INVENTARIO")
        else:
            self._t_inv = None

        return s

    @property
    def tripped(self) -> bool:
        return self.s.reactor_trip or self.s.turbine_trip

    def manual_reset(self):
        """Reset so e permitido por acao humana deliberada (latch)."""
        shrink = self._shrink       # rearmar nao apaga a agua que ja entrou
        self.reset()
        self._shrink = shrink
