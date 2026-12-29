"""
Plano de proof test da SIF HI-HI: PFDavg com testes de alcances diferentes.

Exercicio de estudo: nada aqui certifica nem reivindica SIL.

aegis/sil.py supoe um unico teste para a funcao toda. Aqui cada parte tem o
seu: um teste frequente que revela uma fracao das falhas DU, um completo na
parada e, se houver, um resto que nenhum teste revela. A PFD instantanea vem
das mesmas formulas simplificadas (NOG 070 rev. 6, tabela D.2) antes da media,
com o tempo de exposicao equivalente no lugar de t; a media e numerica.

Tempos em horas.
"""
from dataclasses import dataclass
from typing import Dict, Optional

import numpy as np

from aegis.sil import (C_MOON, HORAS_POR_ANO, SIF, VIDA_UTIL, Componente,
                       Subsistema, sif_hi_hi)

MES = HORAS_POR_ANO / 12


@dataclass(frozen=True)
class Plano:
    """
    parcial    intervalo do teste em operacao (None = so testa na parada)
    cobertura  fracao das falhas DU que o teste em operacao revela
    parada     intervalo do teste completo
    oculta     fracao das falhas DU que nem o teste completo revela
    """
    parcial: Optional[float]
    cobertura: float
    parada: float
    oculta: float = 0.0

    def __post_init__(self):
        if self.parada <= 0 or (self.parcial is not None and
                                not 0 < self.parcial <= self.parada):
            raise ValueError("use 0 < parcial <= parada")
        if min(self.cobertura, self.oculta) < 0 or self.cobertura + self.oculta > 1:
            raise ValueError("cobertura e oculta devem somar no maximo 1")

    def exposicao(self, t):
        """Tempo equivalente sem teste, ponderado pelo que cada teste revela."""
        c = 0.0 if self.parcial is None else self.cobertura
        h = (1 - c - self.oculta) * (t % self.parada) + self.oculta * t
        return h if self.parcial is None else h + c * (t % self.parcial)


def pfd_no_tempo(s: Subsistema, h):
    """PFD de um subsistema apos o tempo de exposicao h."""
    if s.votacao == "1oo1":
        return s.lam * h
    pares = 1 if s.votacao == "1oo2" else 3
    return pares * (s.lam * h)**2 + C_MOON[s.votacao] * s.lam_ccf * h


# Desarme das bombas de agua de alimentacao, como segundo caminho para parar a
# agua. NOG 070 rev. 6, tabela A.2.1: disjuntor 0,4 e rele 0,1 por 1e6 h. Duas
# bombas, e as duas precisam parar. A falha comum com as valvulas e premissa.
BOMBAS = Componente("desarme das duas bombas", 2 * (0.4e-6 + 0.1e-6))
BETA_DIVERSO = 0.02


def parcelas(sif: SIF, eletronica: Plano, finais: Plano,
             bombas: Optional[Componente] = None,
             beta_diverso: float = BETA_DIVERSO,
             vida: float = VIDA_UTIL, passo: float = 6.0) -> Dict[str, float]:
    """
    PFDavg de cada parte. `eletronica` vale para sensores e logica; `finais`,
    para as valvulas e as bombas. Com bombas, a agua so continua se as valvulas
    e as bombas falharem, juntas ou por uma causa comum.
    """
    t = np.arange(passo / 2, vida, passo)
    saida = {}
    for s in sif.subsistemas:
        h = (finais if s.nome == "valvulas" else eletronica).exposicao(t)
        q = pfd_no_tempo(s, h)
        if s.nome == "valvulas" and bombas is not None:
            q = q * bombas.lam_du * h + beta_diverso * bombas.lam_du * h
        saida[s.nome] = float(q.mean())
    return saida


def pfd_plano(*args, **kw) -> float:
    return sum(parcelas(*args, **kw).values())


# ------------------------ plano proposto na SRS ---------------------------
TRIMESTRAL = Plano(parcial=3 * MES, cobertura=0.90, parada=12 * MES)
NA_PARADA = Plano(parcial=None, cobertura=0.0, parada=12 * MES)


def proposta(**kw) -> SIF:
    """Arquitetura da SRS: logica 1oo2 (as bombas entram em `parcelas`)."""
    return sif_hi_hi(logica="1oo2", **kw)
