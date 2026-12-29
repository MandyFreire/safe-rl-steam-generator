"""
Falta de agua: os casos testados ate a PFDavg exigida pela LOPA com o alvo de
1e-4 por ano (faixa de SIL 3).

Exercicio de estudo: nada aqui certifica nem reivindica SIL.

O alvo de 1e-4 e uma decisao de projeto, tomada depois de a LOPA com 1e-5 pedir
SIL 4. Os dados de falha sao os mesmos do guia (docs/lopa_falta_de_agua.md): so
a arquitetura e o plano de teste mudam de um caso para outro.

A demanda so nao e atendida se
  os dois disparos falharem (o principal E o diverso), ou
  a agua auxiliar (AFW) falhar.
"""
from dataclasses import dataclass, replace
from typing import Optional, Tuple

import numpy as np

from aegis.lopa import frequencia_causa_comum
from aegis.lopa_falta_agua import AFW, CAUSA, sif_falta_agua
from aegis.proof_test import MES, NA_PARADA, TRIMESTRAL, Plano, pfd_no_tempo
from aegis.sil import TRANSMISSOR, VIDA_UTIL, Componente

ALVO_SIL3 = 1e-4                # dano ao nucleo por ano, decisao de projeto
EXIGIDA = ALVO_SIL3 / CAUSA     # 6,8e-4
MENSAL = Plano(parcial=MES, cobertura=0.90, parada=12 * MES)

# AFW: chance de falha por demanda, missao de 8 h (INL, AFW 2020, tabela 2).
# "Classe" e o criterio de sucesso: 1 de 2 bombas, 1 de 3 bombas.
AFW_UM_TREM = AFW.pfd
AFW_DOIS_TRENS = 2.80e-4
AFW_DOIS_TRENS_95 = 1.31e-3     # limite superior de 95 %
AFW_TRES_TRENS = 8.12e-5

# Fracao das falhas do disparo principal que derruba tambem o diverso (premissa;
# 2 % e o beta da NOG 070, tabela A.2.9, para logicas de sistemas diferentes)
BETA_DIVERSO = 0.02
BETA_MESMO_TIPO = 0.10          # transmissores de nivel iguais (tabela A.2.9)
C_2OO4 = 1.1                    # NOG 070, tabela D.1


@dataclass(frozen=True)
class Caso:
    nome: str
    logica: str = "1oo1"
    plano: Plano = NA_PARADA
    afw: float = AFW_UM_TREM
    diverso: Optional[Plano] = None     # plano de teste do segundo disparo
    beta: float = BETA_DIVERSO
    transmissor: Componente = TRANSMISSOR
    quatro_canais: bool = False         # sensores 2oo4
    logica_diverso: str = "1oo1"

    def _principal(self, t):
        q = 0.0
        h = self.plano.exposicao(t)
        for s in sif_falta_agua(logica=self.logica,
                                transmissor=self.transmissor).subsistemas:
            if s.nome == "sensores" and self.quatro_canais:
                q = q + 4 * (s.lam * h)**3 + C_2OO4 * s.lam_ccf * h
            else:
                q = q + pfd_no_tempo(s, h)
        return q

    def _segundo(self, t):
        """O diverso tem a arquitetura que a funcao tem hoje, com pecas proprias."""
        h = self.diverso.exposicao(t)
        return sum(pfd_no_tempo(s, h) for s in
                   sif_falta_agua(logica=self.logica_diverso,
                                  transmissor=self.transmissor).subsistemas)

    def disparos(self) -> Tuple[float, float, float]:
        """
        (principal, diverso, os dois juntos). A media e do PRODUTO no tempo, e nao
        o produto das medias, porque os testes da parada coincidem.
        """
        t = np.arange(3.0, VIDA_UTIL, 6.0)
        q1 = self._principal(t)
        if self.diverso is None:
            return float(q1.mean()), 1.0, float(q1.mean())
        q2 = self._segundo(t)
        juntos = q1 * q2 + self.beta * q1
        return float(q1.mean()), float(q2.mean()), float(juntos.mean())

    @property
    def sem_agua(self) -> float:
        """Chance de faltar resfriamento mesmo com o disparo feito."""
        return self.afw

    @property
    def um_trem_so(self) -> float:
        """
        Chance de faltar agua quando um dos sistemas falhou e fechou o seu trem.
        Nao entrou na etapa do SIL 3; ver aegis/falta_agua_sil4.py.
        """
        return 0.0

    @property
    def pfd(self) -> float:
        return self.disparos()[2] + self.afw

    def dano(self, causa: float = CAUSA) -> float:
        return causa * self.pfd


# ------------------------------- os casos ---------------------------------
_DUPLA = dict(logica="1oo2", plano=TRIMESTRAL)
ESCOLHIDO = Caso("segundo disparo, diverso, e 2 trens de AFW", afw=AFW_DOIS_TRENS,
                 diverso=NA_PARADA, **_DUPLA)
CASOS = (
    Caso("hoje: teste anual"),
    Caso("teste a cada 3 meses", plano=TRIMESTRAL),
    Caso("+ logica duplicada", **_DUPLA),
    Caso("+ segundo trem de AFW", afw=AFW_DOIS_TRENS, **_DUPLA),
    Caso("igual, com 3 trens de AFW", afw=AFW_TRES_TRENS, **_DUPLA),
    Caso("igual ao 4, teste todo mes", logica="1oo2", plano=MENSAL, afw=AFW_DOIS_TRENS),
    Caso("igual ao 4, com 4 canais (2oo4)", afw=AFW_DOIS_TRENS, quatro_canais=True, **_DUPLA),
    Caso("4 canais, teste todo mes e 3 trens", logica="1oo2", plano=MENSAL,
         afw=AFW_TRES_TRENS, quatro_canais=True),
    Caso("segundo disparo, com 1 trem de AFW", diverso=NA_PARADA, **_DUPLA),
    Caso("segundo disparo e 2 trens; o resto como hoje", afw=AFW_DOIS_TRENS, diverso=NA_PARADA),
    ESCOLHIDO,
)


def variacoes():
    """(nome, caso, causa por ano): uma premissa por vez, sobre o escolhido."""
    from aegis.lopa_falta_agua import FALTA_PARCIAL
    from aegis.sil import TRANSMISSOR_CONS
    e = ESCOLHIDO
    anual18 = replace(TRIMESTRAL, parada=18 * MES), Plano(None, 0.0, 18 * MES)
    oculta = replace(TRIMESTRAL, oculta=0.02), replace(NA_PARADA, oculta=0.02)
    return [
        ("caso escolhido", e, CAUSA),
        ("falha comum entre os disparos de 5 %", replace(e, beta=0.05), CAUSA),
        ("falha comum entre os disparos de 10 %", replace(e, beta=0.10), CAUSA),
        ("falha comum entre os disparos de 25 %", replace(e, beta=0.25), CAUSA),
        ("transmissor de nivel conservador", replace(e, transmissor=TRANSMISSOR_CONS), CAUSA),
        ("sem o teste trimestral", replace(e, plano=NA_PARADA), CAUSA),
        ("parada a cada 18 meses", replace(e, plano=anual18[0], diverso=anual18[1]), CAUSA),
        ("2 % das falhas nunca reveladas em 15 anos",
         replace(e, plano=oculta[0], diverso=oculta[1]), CAUSA),
        ("perda total no limite de 95 % (0,139)", e, 0.139 + FALTA_PARCIAL),
        ("AFW no limite de 95 % (1,31e-3)", replace(e, afw=AFW_DOIS_TRENS_95), CAUSA),
    ]


def dano_por_medicao(separada: bool, caso: Caso = ESCOLHIDO) -> float:
    """
    Dano por ano pelo caminho que a PFDavg nao ve: dois transmissores de nivel
    leem alto juntos, o controle fecha a agua e o disparo principal nao percebe.
    Teto: conta toda falha DU como leitura alta.

    separada: o controle tem transmissores proprios. Como sao do mesmo tipo, uma
    fracao BETA_MESMO_TIPO das falhas ainda atinge os da protecao.
    """
    principal, diverso, _ = caso.disparos()
    cego = BETA_MESMO_TIPO + principal if separada else 1.0
    segundo = 1.0 if caso.diverso is None else diverso + caso.beta
    return frequencia_causa_comum() * cego * segundo


def dano_total(caso: Caso, separada: bool = True) -> float:
    """O que a PFDavg conta mais o caminho da medicao em comum."""
    return caso.dano() + dano_por_medicao(separada, caso)


# ------------------------------ conferencia -------------------------------
def sorteio(n: int = 4_000_000, semente: int = 1,
            caso: Optional[Caso] = None) -> Tuple[float, float]:
    """
    Sorteia n demandas contra um caso (sem caso, o escolhido): (fracao de falhas, erro padrao).
    Nao usa formula de votacao: sorteia cada canal quebrado e conta os votos.
    """
    rng = np.random.default_rng(semente)
    e, falhas, feitas = caso or ESCOLHIDO, 0, 0
    while feitas < n:
        k = min(500_000, n - feitas)
        t = rng.uniform(0.0, 12 * MES, k)

        def quebrado(taxa, h):
            return rng.random(k) < -np.expm1(-taxa * h)

        def sistema(logica, h):
            fora = np.zeros(k, bool)
            for s in sif_falta_agua(logica=logica).subsistemas:
                b, m, c = s.lam_ccf, int(s.votacao[0]), int(s.votacao[-1])
                if c == 1:
                    canais = [quebrado(s.lam, h)]
                elif c == 2:
                    junto = quebrado(b, h)
                    canais = [quebrado(s.lam - b, h) | junto for _ in range(2)]
                else:
                    trio = quebrado(b / 2, h)
                    p01, p02, p12 = (quebrado(b / 2, h) for _ in range(3))
                    canais = [quebrado(s.lam - 1.5 * b, h) | trio | x | y
                              for x, y in ((p01, p02), (p01, p12), (p02, p12))]
                fora |= (c - np.sum(canais, axis=0)) < m
            return fora

        a = sistema(e.logica, e.plano.exposicao(t))
        b_so = sistema(e.logica_diverso, e.diverso.exposicao(t))
        b = b_so | (rng.random(k) < e.beta)     # a parte comum so vale junto com A
        falta = (a & b) | (rng.random(k) < e.sem_agua)
        if e.um_trem_so:
            falta |= (a | b_so) & (rng.random(k) < e.um_trem_so)
        falhas += int(falta.sum())
        feitas += k
    q = falhas / n
    return q, float(np.sqrt(q * (1 - q) / n))
