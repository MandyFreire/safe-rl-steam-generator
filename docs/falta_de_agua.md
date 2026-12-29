# Quando falta água, o nível mente

> Exercício de estudo. Nada aqui certifica nem reivindica SIL para uma planta real.

**Se toda a água principal parasse a plena carga, a proteção de nível baixo não disparava: as bolhas de vapor escondiam a falta. Um segundo disparo desconta as bolhas e desliga o reator em 5 segundos. Em todos os casos ensaiados com a planta nominal, a água fica dentro da faixa de medição. Com vazões erradas em 10 %, não fica.**

## 1. O problema: a panela que ferve

Pense numa panela de água fervendo. As bolhas ocupam espaço e empurram a superfície para cima. Quem olha só a altura acha que há mais água do que há.

No gerador de vapor acontece o mesmo. Quando falta água, as bolhas crescem e o nível sobe. É o *swell*, o contrário do *shrink* da [carga parcial](carga_parcial.md). O sensor não está quebrado. Ele mede certo a coisa errada: a altura, e não a quantidade de água.

Com a perda total da água principal a plena carga, o modelo mostra:

| Tempo | Nível que o sensor lê | Parte que são bolhas | Água que há de fato |
|---:|---:|---:|---:|
| 1 s | 50 % | 1 % | 49 % |
| 3 s | 52 % | 8 % | 44 % |
| 5 s | 54 % | 18 % | 36 % |

A água cai e o nível **sobe**. O disparo por nível (LO-LO), em 20 %, espera uma queda que chega tarde: aos 23 s a água já está 50 % abaixo do fundo da faixa, e o sensor ainda marca 22 %. Ali fica o piso do modelo, que não diz o que vem depois.

Subir o limite de 20 % não resolve. Nos primeiros segundos, o nível está **acima** do valor normal de 50 %.

## 2. A correção: descontar as bolhas

O tamanho das bolhas depende da diferença entre a água que entra e o vapor que sai, e as duas vazões são medidas. Cada canal calcula o nível que vai restar **depois** de desligar o reator:

> inventário previsto = nível medido − bolhas − água que ainda vai sair

| Parcela | Conta | Por quê |
|---|---|---|
| Bolhas | 90 × falta, filtrada em 12 s | É o tempo que elas levam para crescer |
| Água que ainda vai sair | 5 × 7 s × falta | 1 s de resposta da lógica, mais 6 s até o vapor cair depois do desligamento |

"Falta" é a vazão de vapor menos a de água, como fração da nominal.

**Exemplo, 4 segundos depois da perda total:** o sensor lê 53 %. Descontando 13 % de bolhas e 26 % que ainda vão sair, sobram **15 %** (14,6 % sem arredondar).

Se 2 de 3 canais ficarem em **15 %** ou menos por 1 s, a proteção faz o mesmo que no LO-LO de nível: desliga o reator e abre a água auxiliar.

Três decisões, iguais às do disparo por água demais:

- **Os dois disparos se somam.** O LO-LO de nível continua igual e não depende das vazões.
- **Sinal perdido põe o canal em trip.** Perder dois canais desliga o reator.
- **Um canal só não dispara**, nem impede os outros dois de disparar.

**As usinas já fizeram algo parecido.** O manual de treinamento da NRC sobre usinas Westinghouse descreve um desligamento que junta nível baixo (25 %) com vapor saindo mais que a água entrando (diferença de 40 %). O propósito dado é antecipar a perda da capacidade de retirar calor do reator [1]. A ideia de comparar as vazões é a mesma, mas aquele disparo ainda espera o nível cair. A conta das bolhas é deste exercício.

## 3. O resultado no modelo

![Falta de água antes e depois](../figs/fig12_falta_de_agua.png)

"Menor água" é o ponto mais baixo da água acumulada, em % da faixa de medição:

| Carga | Água que sobra | Só nível: disparo | Menor água | Com inventário: disparo | Menor água |
|---:|---:|---:|---:|---:|---:|
| 100 % | nenhuma | nunca | −50 % (piso) | **5 s** | 13 % |
| 100 % | metade | 32 s | −40 % | **11 s** | 11 % |
| 100 % | 90 % | 81 s | −1 % | **67 s** | **7 %** |
| 70 % | nenhuma | 28 s | −50 % (piso) | **7 s** | 16 % |
| 40 % | nenhuma | 36 s | −24 % | **14 s** | 18 % |
| 10 % | nenhuma | 81 s | 10 % | **67 s** | 17 % |

O pior caso não é a perda total, e sim a falta pequena a plena carga. A conta desconta o que sai na proporção da falta. Com falta pequena, ela desconta pouco, mas o vapor que ainda sai depois do desligamento é quase o mesmo.

## 4. Desliga sem motivo?

Uma proteção sensível demais para a usina à toa. Nas manobras mais bruscas, sem defeito nenhum, o menor inventário previsto foi (o disparo é em 15 %):

| Manobra | Vazões certas | Erro de 5 % | Erro de 10 % |
|---|---:|---:|---:|
| Carga normal | 45 % | 38 % | 32 % |
| Queda de 100 para 45 % em 25 s | 28 % | 21 % | 15 %, no limite |
| Queda de 100 para 50 % em 1 s | 24 % | 17 % | **dispara** |
| Subida de 50 para 100 % em 1 s | 25 % | 19 % | **dispara** |

O erro é o das duas vazões somadas, no sentido que exagera a falta.

**Por que 15 %.** Com 20 %, a água ficaria de 3 a 5 pontos mais alta, mas um erro de 5 % nas vazões já desligaria o reator na queda brusca. É um valor proposto.

## 5. Até onde a correção vai

O pior caso entre todas as cargas e todos os tamanhos de falta da tabela, um fator por vez:

| Situação | Menor água | Fica na faixa? |
|---|---:|---|
| Planta nominal, vazões certas | 7 % | Sim |
| Bolhas 22 % mais fortes | 5 % | Sim |
| Bolhas 33 % mais rápidas | 5 % | Sim |
| Vazões escondem 5 % da falta | 0,5 % | Sim, sem folga |
| Vazões escondem 10 % da falta | −4 % | **Não**, mas só com o nível seria −50 % |

- **Este disparo pede vazões melhores que o outro.** A [SRS](srs_hi_hi.md) do HI-HI admite 10 % de erro somado. Aqui, o limite prático é **5 %**, dos dois lados: acima disso, ou a água passa do fundo da faixa, ou o reator desliga à toa.
- **Fundo da faixa não é gerador seco.** O modelo não diz quanta água resta abaixo do zero. O critério é conservador, mas a folga real é desconhecida.
- **Transmissores de nível em comum.** Se dois lerem alto juntos, os dois disparos erram. A solução continua a ser [separar as medições](srs_hi_hi.md#4-separar-as-medições).
- **As constantes são da planta simulada.** Numa usina, viriam de ensaio.
- **Água auxiliar imediata.** O modelo a abre junto com o disparo e supõe que ela funciona. Uma bomba real leva tempo para partir.
- **Partida e parada** não foram ensaiadas.

## 6. SIL e LOPA

**A PFDavg do HI-HI não muda.** Este disparo é de outra função, a de falta de água, que **ainda não tem LOPA nem PFDavg**. O que já se sabe é que cada canal precisa de três transmissores (nível, água e vapor), então ele falha mais que o disparo só por nível, como na [carga parcial](carga_parcial.md#4-o-que-muda-na-pfdavg).

## Efeito no resto do projeto

A linha de base e o agente com governor não mudam. O agente **sozinho**, na rejeição severa, é parado um pouco antes, e o desvio máximo cai de 32,7 para 31,6 %.

## Reproduzir

```bash
python scripts/falta_agua.py            # tabelas e figura
pytest -q tests/test_falta_agua.py
```

`falta(inventario_baixo=False)`, em `scripts/falta_agua.py`, repete o comportamento anterior.

## Fontes

1. NRC, Westinghouse Technology Manual, [capítulo 12, Reactor Protection System](https://www.nrc.gov/docs/ML0230/ML023040213.pdf), rev. 04/1998, tabela 12-1, item 16 (*Low SG Level*), e seção 11.1.2.1.
