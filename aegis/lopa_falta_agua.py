"""
LOPA e PFDavg da funcao de falta de agua (LO-LO): desligar o reator E abrir a
agua auxiliar (AFW).

Exercicio de estudo: nada aqui certifica nem reivindica SIL.

A funcao tem duas acoes, e as duas sao necessarias. Por isso a PFDavg soma:
  sensores + logica   derrubam as duas acoes de uma vez
  desligamento        disjuntores do reator, 1oo2
  AFW                 um trem: bomba, valvula e manutencao

Dois tipos de dado entram na conta:
  taxa por hora       passa pelas formulas de aegis/sil.py (depende do teste)
  chance por demanda  ja e uma PFD; soma direto (INL, usinas dos EUA)

Fontes, contas a mao e limites em docs/lopa_falta_de_agua.md.
"""
from dataclasses import dataclass
from typing import Dict, Tuple

import numpy as np

from aegis.lopa import PISO_CONTROLE, Camada, Cenario
from aegis.proof_test import NA_PARADA, TRIMESTRAL, Plano, pfd_no_tempo
from aegis.sil import (CPU, ENTRADA, HORAS_POR_ANO, SAIDA, SIF, TRANSMISSOR,
                       TRANSMISSOR_CONS, TRANSMISSOR_VAZAO, VIDA_UTIL,
                       Componente, Subsistema)

# ------------------------------- LOPA -------------------------------------
ALVO = 1e-5                 # dano ao nucleo por ano, neste cenario (premissa)
PERDA_TOTAL = 5.94e-2       # INL 2015, perda total da agua principal, por ano
FALTA_PARCIAL = PISO_CONTROLE   # controle que fecha a valvula: piso da norma
CAUSA = PERDA_TOTAL + FALTA_PARCIAL

# Falha de feed and bleed (NRC, Issue 122). So ajuda se o reator desligou.
FEED_BLEED_NRC = 0.10       # adotado pela NRC depois de Davis-Besse
FEED_BLEED_OTIMISTA = 0.015 # valor de antes, que a NRC achou baixo demais

FALTA_DE_AGUA = Cenario("falta de agua de alimentacao", CAUSA, 1.0, (
    Camada("governor", 1.0, "le os mesmos transmissores; nao verificado"),
    Camada("alarme LO + operador", 1.0, "toca depois do disparo na perda total"),
    Camada("LO-LO de nivel", 1.0, "mesma logica e transmissores; nem sempre dispara"),
    Camada("feed and bleed", 1.0, "nao existe no AEGIS"),
))

# ------------------------------- PFDavg -----------------------------------
# Disparo do reator: disjuntor + rele de cada lado (NOG 070 rev. 6, A.2.1).
# A diretriz nao traz beta de disjuntor; 10 % e o maior valor da tabela A.2.9.
DISJUNTOR = Componente("disjuntor", 0.4e-6, 0.10)
RELE = Componente("rele", 0.1e-6, 0.10)


@dataclass(frozen=True)
class TremAFW:
    """Um trem da AFW, em chances por demanda (INL 2020; manutencao, INL 2015)."""
    partida: float = 5.88e-4        # bomba eletrica de reserva nao parte
    primeira_hora: float = 9.13e-5  # por hora, na primeira hora
    demais_horas: float = 8.12e-6   # por hora, depois da primeira
    valvula: float = 3.04e-4        # valvula pneumatica nao abre
    manutencao: float = 3.34e-3     # trem fora de servico na hora da demanda
    missao: float = 8.0             # h

    def parcelas(self) -> Dict[str, float]:
        return {"manutencao": self.manutencao, "partida da bomba": self.partida,
                "valvula": self.valvula,
                "bomba para de funcionar": self.primeira_hora
                + (self.missao - 1) * self.demais_horas}

    @property
    def pfd(self) -> float:
        """Soma das parcelas (levemente conservadora: sao eventos raros)."""
        return sum(self.parcelas().values())


AFW = TremAFW()
AFW_TRES_TRENS = 1.02e-4    # INL, AFW 2020: media das usinas, missao de 8 h


def sif_falta_agua(sensores: str = "2oo3", logica: str = "1oo1",
                   desligamento: str = "1oo2", so_nivel: bool = False,
                   transmissor: Componente = TRANSMISSOR) -> SIF:
    """
    Partes com taxa por hora. Cada canal e uma serie de transmissores (nivel,
    agua e vapor) com a sua entrada analogica. A logica tem duas saidas, uma
    para o desligamento e outra para a AFW, e as duas sao necessarias.
    so_nivel: o LO-LO de nivel, para comparar.
    """
    medidas = (transmissor,) if so_nivel else (
        transmissor, TRANSMISSOR_VAZAO, TRANSMISSOR_VAZAO)
    return SIF("falta de agua -> desligar o reator e abrir a AFW", (
        Subsistema("sensores", sensores, medidas + (ENTRADA,) * len(medidas)),
        Subsistema("logica", logica, (CPU, SAIDA, SAIDA)),
        Subsistema("desligamento", desligamento, (DISJUNTOR, RELE)),
    ))


def parcelas(tau: float = HORAS_POR_ANO, afw: float = AFW.pfd, tc: float = 1.0,
             **kw) -> Dict[str, float]:
    """PFDavg de cada parte. A AFW nao muda com tau: o dado ja e por demanda."""
    return {**sif_falta_agua(**kw).parcelas(tau, tc), "AFW": afw}


def pfd(*args, **kw) -> float:
    return sum(parcelas(*args, **kw).values())


def pfd_exata(tau: float = HORAS_POR_ANO, afw: float = AFW.pfd, **kw) -> float:
    """Sem somar probabilidades nem aproximar exponenciais."""
    return 1 - (1 - sif_falta_agua(**kw).pfd_exata(tau)) * (1 - afw)


def pfd_monte_carlo(n: int = 2_000_000, tau: float = HORAS_POR_ANO,
                    afw: TremAFW = AFW, semente: int = 1) -> Tuple[float, float]:
    """
    Sorteia n demandas e devolve (fracao de falhas, erro padrao). Nao usa as
    formulas: sorteia quando cada peca quebra e olha se a funcao atua.
    """
    rng = np.random.default_rng(semente)
    demanda = rng.uniform(0.0, tau, n)

    def quebrado(taxa):
        """A peca quebrou antes da demanda? (tempo ate a falha exponencial)"""
        if taxa <= 0:
            return np.zeros(n, bool)
        return rng.exponential(1 / taxa, n) < demanda

    def canais(s: Subsistema, k: int):
        """Canais fora; causa comum como choque em pares e, se 3, no trio."""
        b = s.lam_ccf
        if k == 1:
            return [quebrado(s.lam)]
        if k == 2:
            junto = quebrado(b)
            return [quebrado(s.lam - b) | junto for _ in range(2)]
        trio = quebrado(b / 2)
        par = {p: quebrado(b / 2) for p in ((0, 1), (0, 2), (1, 2))}
        return [quebrado(s.lam - 1.5 * b) | trio
                | np.logical_or.reduce([q for p, q in par.items() if i in p])
                for i in range(3)]

    falhou = np.zeros(n, bool)
    for s in sif_falta_agua().subsistemas:
        m, k = int(s.votacao[0]), int(s.votacao[-1])
        fora = np.sum(canais(s, k), axis=0)
        falhou |= (k - fora) < m
    for p in afw.parcelas().values():
        falhou |= rng.random(n) < p
    q = float(falhou.mean())
    return q, float(np.sqrt(q * (1 - q) / n))


# ---------------------------- o caminho ate o alvo -------------------------
# Segundo disparo, diverso: sensores, logica e disjuntores proprios. A ideia e a
# do 10 CFR 50.62. Os dois numeros sao premissas, nao dados.
DIVERSO = 1e-2              # PFDavg do segundo disparo
COMUM_DIVERSO = 0.02        # falha comum entre sistemas diferentes


def disparo_no_tempo(sensor: Plano = TRIMESTRAL, atuador: Plano = TRIMESTRAL,
                     **kw) -> float:
    """PFDavg de sensores + logica + desligamento com testes parciais."""
    t = np.arange(3.0, VIDA_UTIL, 6.0)
    return float(sum(pfd_no_tempo(s, (atuador if s.nome == "desligamento" else
                                      sensor).exposicao(t)).mean()
                     for s in sif_falta_agua(**kw).subsistemas))


def frequencia_dano(disparo: float, afw: float, feed_bleed: float = 1.0,
                    causa: float = CAUSA) -> float:
    """
    Dano por ano, com os dois ramos separados: sem disparo, o feed and bleed nao
    ajuda (o reator segue ligado); com disparo e sem AFW, ele e a ultima chance.
    """
    return causa * (disparo + afw * feed_bleed)


def caminho():
    """Do que existe ao alvo, uma melhoria por vez: (nome, disparo, AFW, f&b)."""
    hoje = sif_falta_agua().pfd(HORAS_POR_ANO)
    dupla = disparo_no_tempo(logica="1oo2")
    dois = dupla * (DIVERSO + COMUM_DIVERSO)
    return [
        ("hoje, teste anual", hoje, AFW.pfd, 1.0),
        ("+ teste trimestral e logica 1oo2", dupla, AFW.pfd, 1.0),
        ("+ AFW como nas usinas reais", dupla, AFW_TRES_TRENS, 1.0),
        ("+ segundo disparo, diverso", dois, AFW_TRES_TRENS, 1.0),
        ("+ feed and bleed (0,10)", dois, AFW_TRES_TRENS, FEED_BLEED_NRC),
    ]
