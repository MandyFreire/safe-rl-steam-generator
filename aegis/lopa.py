"""
LOPA da funcao HI-HI: qual SIL o risco pede.

Exercicio de estudo: nada aqui certifica nem reivindica SIL.

A conta da LOPA e uma multiplicacao:
  frequencia do dano = causa x chance de a causa virar dano x PFD das camadas
A PFD exigida da SIF e o que falta para essa frequencia chegar ao alvo.

Frequencias por ano. Fontes e justificativas em docs/lopa_hi_hi.md.
"""
from dataclasses import dataclass
from math import prod
from typing import Tuple

from aegis.sil import HORAS_POR_ANO, TRANSMISSOR, C_MOON, faixa_sil

# Piso para falha perigosa do controle como causa (IEC 61511-1, 8.2.2,
# citada na NOG 070 rev. 6, secao B.2.1)
PISO_CONTROLE = 1e-5 * HORAS_POR_ANO


@dataclass(frozen=True)
class Camada:
    nome: str
    pfd: float          # 1.0 = sem credito
    motivo: str = ""


@dataclass(frozen=True)
class Cenario:
    nome: str
    causa: float                        # eventos por ano
    p_dano: float                       # chance de dano, dado o evento
    camadas: Tuple[Camada, ...] = ()    # todas, menos a SIF

    def __post_init__(self):
        if self.causa <= 0 or not 0 < self.p_dano <= 1:
            raise ValueError("use causa > 0 e 0 < p_dano <= 1")
        if any(not 0 < c.pfd <= 1 for c in self.camadas):
            raise ValueError("a PFD de cada camada deve estar em (0, 1]")

    def frequencia(self, pfd_sif: float = 1.0) -> float:
        """Frequencia do dano; sem argumento, como se a SIF nao existisse."""
        return (self.causa * self.p_dano * pfd_sif
                * prod(c.pfd for c in self.camadas))

    def pfd_exigida(self, alvo: float) -> float:
        """Maior PFDavg da SIF que ainda cumpre o alvo (1 = dispensa a SIF)."""
        return min(1.0, alvo / self.frequencia())


def sil_exigido(pfd: float) -> int:
    """SIL cuja faixa contem a PFD exigida; 5 = alem do SIL 4, reprojetar."""
    return 5 if pfd < 1e-5 else faixa_sil(pfd)


def frequencia_causa_comum(transmissor=TRANSMISSOR, votacao: str = "2oo3") -> float:
    """
    Vezes por ano em que a causa comum derruba canais suficientes para cegar
    a votacao. E teto: conta toda falha DU como leitura baixa.
    """
    return (C_MOON[votacao] * transmissor.beta * transmissor.lam_du
            * HORAS_POR_ANO)


# --------------------------- cenario do AEGIS -----------------------------
ALVO = 1e-5             # por ano e por cenario
AGUA_EM_EXCESSO = 0.13  # NRC, Issue 100 (dado de NUREG/CR-3862)
P_DANO = 0.054          # NRC, Issue 100: 0,027 tubo + 0,027 casco

HI_HI = Cenario("excesso de agua de alimentacao", AGUA_EM_EXCESSO, P_DANO, (
    Camada("governor", 1.0, "le os mesmos transmissores; nao verificado"),
    Camada("alarme HI + operador", 1.0, "mesmos transmissores; sem tempo"),
))
