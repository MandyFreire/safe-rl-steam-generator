"""
Verificacao de SIL: PFDavg da SIF de nivel HI-HI (isolamento da agua).

Exercicio de estudo: nada aqui certifica nem reivindica SIL.

Dois caminhos de calculo, para um conferir o outro:
  pfd_simplificada  formulas da NOG 070 rev. 6, tabela D.2 (metodo PDS)
  pfd_exata         media no tempo da indisponibilidade, sem aproximar
                    exp(-x) por 1 - x e descontando as falhas de causa comum
                    da parcela independente

Hipoteses dos dois: baixa demanda e proof test simultaneo a cada tau. A
cobertura do teste (tc) diz que fracao das falhas DU ele revela; o resto so
aparece no fim da vida util (NOG 070, secao D.1.5.2). So entram falhas perigosas nao
detectadas (DU); a indisponibilidade durante o reparo e desprezada.

Taxas em falhas por hora; tau em horas.
"""
from dataclasses import dataclass
from math import expm1
from typing import Dict, Tuple

import numpy as np

HORAS_POR_ANO = 8760.0
VIDA_UTIL = 15 * HORAS_POR_ANO

# Fator de causa comum por votacao (NOG 070 rev. 6, tabela D.1)
C_MOON = {"1oo2": 1.0, "2oo3": 2.0}


@dataclass(frozen=True)
class Componente:
    nome: str
    lam_du: float       # falhas DU por hora
    beta: float = 0.0   # fracao de causa comum (so conta com redundancia)


@dataclass(frozen=True)
class Subsistema:
    """Canais identicos em votacao; cada canal e uma serie de componentes."""
    nome: str
    votacao: str        # 1oo1 | 1oo2 | 2oo3
    canal: Tuple[Componente, ...]

    def __post_init__(self):
        if self.votacao not in ("1oo1", "1oo2", "2oo3"):
            raise ValueError(f"votacao nao suportada: {self.votacao}")
        for c in self.canal:
            if c.lam_du < 0 or not 0 <= c.beta <= 0.5:
                raise ValueError(f"dados invalidos: {c}")

    @property
    def lam(self) -> float:
        return sum(c.lam_du for c in self.canal)

    @property
    def lam_ccf(self) -> float:
        """Taxa com que um par especifico de canais falha junto."""
        return sum(c.beta * c.lam_du for c in self.canal)


# -------------------------- cobertura do teste ----------------------------
def _conferir_teste(tau: float, tc: float, vida: float):
    if not 0 < tau <= vida or not 0 <= tc <= 1:
        raise ValueError("use 0 < tau <= vida e 0 <= tc <= 1")


def _momentos(tau: float, tc: float, vida: float):
    """
    Medias de h e h**2 na vida util, com h = tempo de exposicao equivalente:
    h = tc * (tempo desde o ultimo teste) + (1 - tc) * (idade).
    """
    if tc == 1:
        return tau / 2, tau**2 / 3
    n, r = vida / tau, 1 - tc
    j1, j2 = (n - 1) / 2, (n - 1) * (2 * n - 1) / 6
    return (tau / 2 + r * tau * j1,
            tau**2 / 3 + r * tau**2 * j1 + (r * tau)**2 * j2)


# ------------------------- formulas simplificadas -------------------------
def pfd_simplificada(s: Subsistema, tau: float, tc: float = 1.0,
                     vida: float = VIDA_UTIL) -> float:
    """Com tc = 1 e a tabela D.2; exata em tc < 1 quando vida/tau e inteiro."""
    _conferir_teste(tau, tc, vida)
    h1, h2 = _momentos(tau, tc, vida)
    if s.votacao == "1oo1":
        return s.lam * h1
    pares = 1 if s.votacao == "1oo2" else 3
    return pares * s.lam**2 * h2 + C_MOON[s.votacao] * s.lam_ccf * h1


# ------------------------------ metodo exato ------------------------------
def _termos(s: Subsistema):
    """
    Disponibilidade A(t) = soma de coef * exp(-taxa * t).

    Causa comum como choques: em 2oo3, metade de beta*lam derruba um par
    especifico e metade derruba os tres. Isso reproduz C_2oo3 = 2,0.
    """
    lam, b = s.lam, s.lam_ccf
    if s.votacao == "1oo1":
        return [(1.0, lam)]
    if s.votacao == "1oo2":
        # pelo menos 1 de 2 vivo
        return [(2.0, lam), (-1.0, 2 * lam - b)]
    # pelo menos 2 de 3 vivos
    par = trio = b / 2
    so_um = lam - 2 * par - trio
    dois_vivos = 2 * so_um + 3 * par + trio
    tres_vivos = 3 * so_um + 3 * par + trio
    return [(3.0, dois_vivos), (-2.0, tres_vivos)]


def pfd_exata(s: Subsistema, tau: float) -> float:
    # media de 1 - exp(-a t) em [0, tau] = 1 + expm1(-a tau) / (a tau)
    return sum(c * (1 + expm1(-a * tau) / (a * tau))
               for c, a in _termos(s) if a > 0)


# ---------------------------- funcao completa -----------------------------
@dataclass(frozen=True)
class SIF:
    nome: str
    subsistemas: Tuple[Subsistema, ...]

    def parcelas(self, tau: float, tc: float = 1.0,
                 vida: float = VIDA_UTIL) -> Dict[str, float]:
        return {s.nome: pfd_simplificada(s, tau, tc, vida)
                for s in self.subsistemas}

    def pfd(self, tau: float, tc: float = 1.0,
            vida: float = VIDA_UTIL) -> float:
        """Soma das parcelas simplificadas (levemente conservadora)."""
        return sum(self.parcelas(tau, tc, vida).values())

    def pfd_exata(self, tau: float, tc: float = 1.0,
                  vida: float = VIDA_UTIL, n: int = 401) -> float:
        """
        Media do produto das disponibilidades (regra do trapezio). Com
        tc < 1 percorre a vida util inteira; vida/tau deve ser inteiro.
        """
        _conferir_teste(tau, tc, vida)
        ciclos = 1 if tc == 1 else round(vida / tau)
        if tc < 1 and abs(ciclos * tau - vida) > 1e-6 * vida:
            raise ValueError("vida deve ser multiplo de tau")
        u = np.linspace(0.0, tau, n)
        h = u + (1 - tc) * tau * np.arange(ciclos)[:, None]
        disp = np.ones_like(h)
        for s in self.subsistemas:
            disp *= sum(c * np.exp(-a * h) for c, a in _termos(s))
        q = 1 - disp
        return float((q[:, :-1] + q[:, 1:]).mean() / 2)


def intervalo_maximo(sif: SIF, alvo: float = 1e-2, tc: float = 1.0,
                     vida: float = VIDA_UTIL) -> float:
    """Maior tau (h) com PFDavg < alvo; 0 se nem teste frequente resolve."""
    lo, hi = 1.0, vida
    if sif.pfd(lo, tc, vida) >= alvo:
        return 0.0
    if sif.pfd(hi, tc, vida) < alvo:
        return vida
    for _ in range(60):
        meio = (lo + hi) / 2
        lo, hi = (meio, hi) if sif.pfd(meio, tc, vida) < alvo else (lo, meio)
    return lo


def faixa_sil(pfd: float) -> int:
    """
    Faixa de PFDavg em baixa demanda (IEC 61511-1, tabela 4); 0 = nenhuma.
    Estar na faixa nao demonstra o SIL: faltam tolerancia a falhas de
    hardware e capacidade sistematica.
    """
    for sil, teto in ((4, 1e-4), (3, 1e-3), (2, 1e-2), (1, 1e-1)):
        if pfd < teto:
            return sil
    return 0


# ------------------------- dados e SIF do AEGIS ---------------------------
# NOG 070 rev. 6 (2023): lam_du da tabela A.2.1, beta da tabela A.2.9.
# Dados de oleo e gas, nao de usina nuclear.
TRANSMISSOR = Componente("transmissor de nivel", 1.9e-6, 0.10)
# A NOG 070 nao traz beta para vazao; usamos o do transmissor de nivel.
TRANSMISSOR_VAZAO = Componente("transmissor de vazao", 1.4e-6, 0.10)
ENTRADA = Componente("entrada analogica", 0.10e-6, 0.05)
CPU = Componente("CPU", 0.30e-6, 0.05)
SAIDA = Componente("saida digital", 0.16e-6, 0.05)
SOLENOIDE = Componente("solenoide", 0.30e-6, 0.07)
VALVULA = Componente("valvula + atuador", 2.3e-6, 0.08)


# Caso conservador: limite superior de 70 % do PDS Data Handbook 2021 e
# betas de campo do SINTEF A26922 (2015). Logica e solenoide: sem esses dados.
TRANSMISSOR_CONS = Componente("transmissor de nivel", 2.5e-6, 0.15)
VALVULA_CONS = Componente("valvula + atuador", 2.4e-6, 0.12)


def sif_hi_hi(sensores: str = "2oo3", logica: str = "1oo1",
              valvulas: str = "1oo2",
              transmissor: Componente = TRANSMISSOR,
              valvula: Componente = VALVULA,
              extras: Tuple[Subsistema, ...] = ()) -> SIF:
    """
    Premissas declaradas, faceis de trocar:
      logica   "1oo1" (um controlador de seguranca) ou "1oo2"
      extras   vazio = so o isolamento da agua. Para incluir o trip da
               turbina, passe um Subsistema com os dados da valvula dela.
    """
    return SIF("HI-HI -> isolamento da agua de alimentacao", (
        Subsistema("sensores", sensores, (transmissor,)),
        Subsistema("logica", logica, (ENTRADA, CPU, SAIDA)),
        Subsistema("valvulas", valvulas, (SOLENOIDE, valvula)),
        *extras,
    ))


def sif_inventario(logica: str = "1oo1", valvulas: str = "1oo2",
                   transmissor: Componente = TRANSMISSOR,
                   vazao: Componente = TRANSMISSOR_VAZAO,
                   valvula: Componente = VALVULA) -> SIF:
    """
    Disparo por inventario: cada canal precisa de nivel, vazao de agua e vazao
    de vapor, e a logica le tres entradas em vez de uma. As valvulas sao as
    mesmas do HI-HI de nivel.
    """
    return SIF("HI-HI de inventario -> isolamento da agua de alimentacao", (
        Subsistema("sensores", "2oo3", (transmissor, vazao, vazao)),
        Subsistema("logica", logica, (ENTRADA,) * 3 + (CPU, SAIDA)),
        Subsistema("valvulas", valvulas, (SOLENOIDE, valvula)),
    ))
