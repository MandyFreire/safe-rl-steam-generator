"""
Falta de agua: os casos testados com o alvo original, 1e-5 por ano.

Exercicio de estudo: nada aqui certifica nem reivindica SIL.

O alvo, a causa e os dados de falha sao os do guia (docs/lopa_falta_de_agua.md).
Duas perguntas diferentes, que nao devem ser confundidas:
  risco    o dano por ano, com todas as camadas, cabe em 1e-5?
  funcao   disparo + AFW, sozinhos, cabem na PFDavg de SIL 4 que a LOPA pediu?

  dano = causa x (disparos + AFW x feed and bleed) + medicao do controle

O feed and bleed so ajuda se o reator desligou, por isso nao multiplica os
disparos. Aqui nao se da nenhum credito a ele no outro ramo.

Cada trem de AFW segue o nivel de um sistema. Se um sistema falha, supoe-se que
os trens dele fecham e sobra um so. A etapa do SIL 3 nao contava isso.
"""
from dataclasses import dataclass, replace

from aegis.falta_agua_sil3 import (AFW_DOIS_TRENS, AFW_TRES_TRENS, AFW_UM_TREM,
                                   BETA_DIVERSO, BETA_MESMO_TIPO, MENSAL, Caso)
from aegis.lopa import frequencia_causa_comum
from aegis.lopa_falta_agua import (ALVO, CAUSA, FALTA_PARCIAL, FEED_BLEED_NRC)
from aegis.proof_test import MES, NA_PARADA, TRIMESTRAL, Plano
from aegis.sil import TRANSMISSOR_CONS

EXIGIDA = ALVO / CAUSA          # 6,8e-5, faixa de SIL 4

# INL, AFW 2020, tabela 2, missao de 8 h
AFW_QUATRO_TRENS = 5.71e-5      # basta 1 de 4 ou mais bombas
AFW_TRES_TRENS_95 = 5.06e-4     # limite superior de 95 %, 1 de 3 bombas

# Barras de controle que nao caem: 5,5 % de 2,2e-5 (NUREG/CR-5500, vol. 2). No
# alvo de 1e-4 eram despreziveis; aqui entram.
BARRAS = 0.055 * 2.2e-5


@dataclass(frozen=True)
class Caso4(Caso):
    feed_bleed: float = 1.0                 # 1 = sem credito
    beta_controle: float = BETA_MESMO_TIPO  # falha comum: controle e sistema A
    beta_trio: float | None = None          # B tambem falha, dado que os dois falharam

    @property
    def sem_agua(self) -> float:
        return self.afw * self.feed_bleed

    @property
    def um_trem_so(self) -> float:
        return AFW_UM_TREM * self.feed_bleed

    @property
    def pfd(self) -> float:
        """Disparo + AFW: a funcao instrumentada, sem o feed and bleed."""
        a, b, juntos = self.disparos()
        return juntos + BARRAS + self.afw + (a + b) * AFW_UM_TREM

    def partes(self, causa: float = CAUSA) -> dict:
        """Dano por ano, por origem."""
        a, b, juntos = self.disparos()
        trio = self.beta if self.beta_trio is None else self.beta_trio
        cego = frequencia_causa_comum() * (self.beta_controle + a)
        return {"disparos": causa * (juntos + BARRAS),
                "agua auxiliar": causa * self.sem_agua
                + (causa * (a + b) + cego) * self.um_trem_so,
                "medicao do controle": cego * (b + trio)}

    def dano(self, causa: float = CAUSA) -> float:
        return sum(self.partes(causa).values())


# ------------------------------- os casos ---------------------------------
_A = dict(logica="1oo2", plano=TRIMESTRAL)
_B = dict(logica_diverso="1oo2", diverso=TRIMESTRAL)
_FB = dict(feed_bleed=FEED_BLEED_NRC)
_CTL = dict(beta_controle=BETA_DIVERSO)

PARTIDA = Caso4("projeto da etapa SIL 3", afw=AFW_DOIS_TRENS, diverso=NA_PARADA, **_A)
ESCOLHIDO = Caso4("+ sistema A testado todo mes", logica="1oo2", plano=MENSAL,
                  afw=AFW_TRES_TRENS, **_B, **_FB, **_CTL)
CASOS = (       # numerados a partir do 11, na sequencia do historico
    PARTIDA,
    replace(PARTIDA, nome="terceiro trem de AFW", afw=AFW_TRES_TRENS),
    replace(PARTIDA, nome="quatro trens de AFW", afw=AFW_QUATRO_TRENS),
    replace(PARTIDA, nome="feed and bleed, com 2 trens", **_FB),
    replace(PARTIDA, nome="+ sistema B com logica 1oo2 e teste trimestral", **_FB, **_B),
    replace(PARTIDA, nome="+ controle com outro tipo de medicao", **_FB, **_B, **_CTL),
    replace(PARTIDA, nome="+ terceiro trem de AFW", afw=AFW_TRES_TRENS, **_FB, **_B, **_CTL),
    ESCOLHIDO,
    replace(ESCOLHIDO, nome="18 sem o outro tipo de medicao", beta_controle=BETA_MESMO_TIPO),
    replace(ESCOLHIDO, nome="18 sem feed and bleed", feed_bleed=1.0),
    replace(ESCOLHIDO, nome="18 sem feed and bleed, com 4 trens", feed_bleed=1.0,
            afw=AFW_QUATRO_TRENS),
)
PRIMEIRO = 11


def variacoes():
    """(nome, caso, causa): sobre o escolhido."""
    e = ESCOLHIDO
    oculta = dict(plano=replace(MENSAL, oculta=0.02), diverso=replace(TRIMESTRAL, oculta=0.02))
    fraco = dict(plano=Plano(MES, 0.7, 12 * MES), diverso=Plano(3 * MES, 0.7, 12 * MES))
    return [
        ("caso escolhido", e, CAUSA),
        ("falha comum entre sistemas de 5 %", replace(e, beta=0.05, beta_controle=0.05), CAUSA),
        ("falha comum entre sistemas de 10 %", replace(e, beta=0.10, beta_controle=0.10), CAUSA),
        ("B falha junto em 25 % das vezes que controle e A falham",
         replace(e, beta_trio=0.25), CAUSA),
        ("transmissor de nivel conservador", replace(e, transmissor=TRANSMISSOR_CONS), CAUSA),
        ("testes em operacao revelam 70 %, e nao 90 %", replace(e, **fraco), CAUSA),
        ("2 % das falhas nunca reveladas em 15 anos", replace(e, **oculta), CAUSA),
        ("perda total no limite de 95 %", e, 0.139 + FALTA_PARCIAL),
        ("feed and bleed falha metade das vezes", replace(e, feed_bleed=0.5), CAUSA),
        ("sem feed and bleed", replace(e, feed_bleed=1.0), CAUSA),
        ("AFW no limite de 95 %", replace(e, afw=AFW_TRES_TRENS_95), CAUSA),
        ("falha comum de 5 % e AFW no limite de 95 %",
         replace(e, beta=0.05, beta_controle=0.05, afw=AFW_TRES_TRENS_95), CAUSA),
    ]


def limite(muda, baixo: float, alto: float) -> float:
    """Maior valor de uma premissa que ainda cumpre o alvo (bissecao)."""
    if muda(baixo).dano() > ALVO or muda(alto).dano() <= ALVO:
        raise ValueError("o alvo nao e cruzado neste intervalo")
    for _ in range(30):
        meio = (baixo + alto) / 2
        baixo, alto = (meio, alto) if muda(meio).dano() <= ALVO else (baixo, meio)
    return baixo


def limites() -> dict:
    e = ESCOLHIDO
    return {
        "falha comum entre sistemas": limite(
            lambda v: replace(e, beta=v, beta_controle=v), 0.02, 0.5),
        "AFW": limite(lambda v: replace(e, afw=v), 8e-5, 1e-2),
        "feed and bleed": limite(lambda v: replace(e, feed_bleed=v), 0.1, 1.0),
    }
