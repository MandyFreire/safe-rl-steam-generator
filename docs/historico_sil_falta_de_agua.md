# Falta de água: do SIL 1 à faixa de SIL 3

> Exercício de estudo. Nada aqui certifica nem reivindica SIL para uma planta real.

**A função de falta de água agora tem PFDavg de 3,3·10⁻⁴, na faixa de SIL 3 e com metade do máximo permitido. Duas coisas mudaram, e elas não são iguais: o risco aceito subiu de 10⁻⁵ para 10⁻⁴ por ano, o que não deixa nada mais seguro, e o projeto melhorou 41 vezes, o que deixa.**

**Depois desta etapa,** o projeto voltou ao alvo original de 10⁻⁵ e coube nele por camadas, sem virar uma função SIL 4. Está em [De volta ao alvo original](falta_de_agua_sil4.md).

**Correção posterior:** a conta desta etapa não incluía o trem de água auxiliar que fecha junto com o sistema que falhou. Com ele, a PFDavg vai de 3,3·10⁻⁴ a 3,8·10⁻⁴, e o dano, de 5,9·10⁻⁵ a 6,7·10⁻⁵. O projeto escolhido continua atendendo a esta etapa, mas o caso 10 deixa de atender (1,1·10⁻⁴). Os números abaixo são os originais.

Este é o registro do caminho, com os casos que não deram certo. O método das contas está no [guia da LOPA e da PFDavg](lopa_falta_de_agua.md).

## 1. A história em ordem

| # | Quando | O que aconteceu | PFD exigida | PFDavg |
|---:|---|---|---:|---:|
| 1 | Projeto original | A função só olhava o nível. Não havia SIL alvo nem cálculo | não definida | não calculada |
| 2 | 29/12/2026 | A simulação mostrou que, na perda total, ela não disparava. Entrou o [disparo por inventário](falta_de_agua.md) | não definida | não calculada |
| 3 | 29/12/2026 | A [LOPA](lopa_falta_de_agua.md), com risco aceito de 10⁻⁵ por ano, pediu **SIL 4**. A função estava na faixa de **SIL 1** | 6,8·10⁻⁵ | 1,35·10⁻² |
| 4 | 29/12/2026 | **Decisão de projeto:** aceitar 10⁻⁴ por ano. O risco passa a pedir **SIL 3**. A função continuava 20 vezes acima do máximo | 6,8·10⁻⁴ | 1,35·10⁻² |
| 5 | 29/12/2026 | Onze casos testados. O escolhido tem segundo disparo, dois trens de água auxiliar e medições separadas | 6,8·10⁻⁴ | **3,3·10⁻⁴** |
| 6 | 29/12/2026 | **De volta a 10⁻⁵ por ano.** Mais dez casos. O [risco coube no alvo](falta_de_agua_sil4.md) (5,8·10⁻⁶ por ano) com três trens, *feed and bleed* e três tipos de medição. A função sozinha segue na faixa de SIL 3 | 6,8·10⁻⁵ | 1,1·10⁻⁴ |

O SIL 2 que aparece em outros documentos é de **outra função**, a de [nível muito alto](verificacao_sil.md). O alvo dela continua em 10⁻⁵ por ano.

**Para contar em um minuto:**

> A proteção existia, mas ninguém tinha calculado quanto ela podia falhar. A LOPA pediu SIL 4, e ela estava em SIL 1. Pedir SIL 4 a uma função só é sinal de que o projeto precisa mudar. Aceitamos um risco dez vezes maior para esta etapa, de forma declarada, e mesmo assim a função não passava. Testar mais e duplicar peças iguais não bastou. O que resolveu foi um segundo disparo, diferente e independente, e um segundo trem de água auxiliar.

## 2. A mudança do alvo, sem rodeios

O alvo mudou **depois** de o resultado ser conhecido. É a primeira coisa que um avaliador vai perguntar, então a resposta fica registrada:

- **É uma decisão de projeto, não uma conclusão técnica.** Não achamos fonte que justifique 10⁻⁴ por ano para um cenário só.
- **O que a fonte diz.** A NRC usa 10⁻⁴ por ano de reator como referência para o dano ao núcleo [1], e compara esse valor com a frequência **total** da usina, somando todos os cenários [2, p. 28]. Com o alvo novo, este cenário sozinho poderia gastar tudo.
- **Na prática, ele não gasta tudo.** O projeto novo fica em 5,9·10⁻⁵ por ano, contando o caminho da [seção 5](#5-o-caminho-que-a-pfdavg-não-vê). Ainda é 6 vezes o alvo original.
- **Os dados de falha não mudaram.** São os do guia. A novidade é o dado publicado para dois e três trens de água auxiliar.

Numa planta real, essa mudança exigiria aprovação de quem responde pelo risco, e a comparação com os outros cenários da usina.

## 3. Os onze casos

Máximo permitido: 10⁻⁴ ÷ 0,147 = **6,8·10⁻⁴**.

"Dano por ano" soma o que a PFDavg conta e o caminho da medição em comum, já **supondo** transmissores separados em todos os casos. O limite é 1,0·10⁻⁴.

| Caso | O que muda | PFDavg | Faixa | Dano por ano | Atende? |
|---:|---|---:|:---:|---:|---|
| 1 | Hoje, com teste anual | 1,35·10⁻² | SIL 1 | 2,3·10⁻³ | Não |
| 2 | Teste a cada 3 meses | 6,9·10⁻³ | SIL 2 | 1,4·10⁻³ | Não |
| 3 | 2 + lógica duplicada | 6,1·10⁻³ | SIL 2 | 1,2·10⁻³ | Não |
| 4 | 3 + segundo trem de água auxiliar | 2,0·10⁻³ | SIL 2 | 6,3·10⁻⁴ | Não |
| 5 | 4, mas com 3 trens | 1,8·10⁻³ | SIL 2 | 6,0·10⁻⁴ | Não |
| 6 | 4, mas com teste todo mês | 1,1·10⁻³ | SIL 2 | 5,0·10⁻⁴ | Não |
| 7 | 4, mas com 4 canais (2oo4) | 1,2·10⁻³ | SIL 2 | 5,1·10⁻⁴ | Não |
| 8 | 4 canais, teste todo mês e 3 trens | 5,5·10⁻⁴ | SIL 3 | 4,2·10⁻⁴ | **Só na PFDavg** |
| 9 | 3 + segundo disparo, com 1 trem | 4,4·10⁻³ | SIL 2 | 6,6·10⁻⁴ | Não |
| 10 | Segundo disparo e 2 trens, o resto como hoje | 5,8·10⁻⁴ | SIL 3 | 9,6·10⁻⁵ | Sim, sem folga |
| **11** | **Tudo junto: 3 + segundo disparo + 2 trens** | **3,3·10⁻⁴** | **SIL 3** | **5,9·10⁻⁵** | **Sim** |

![Os casos testados](../figs/fig15_casos_sil3.png)

**O que os casos ensinam:**

- **Peças iguais têm um teto.** Do caso 4 ao 7, o que sobra é a falha comum dos transmissores. Mais canais do mesmo tipo e mais testes diminuem essa parcela, mas não a eliminam.
- **O caso 8 passa na PFDavg e reprova no risco.** Ele não tem segundo disparo. Se dois transmissores enganarem controle e proteção juntos, nada mais segura.
- **Os casos 4 e 9 mostram que são duas fraquezas.** Resolver só a água auxiliar ou só o disparo não chega.
- **O caso 10 é o mais barato, mas não tem folga.** Com 4 % a mais de dano, ele deixa de atender. Por isso a escolha foi o 11.

## 4. O projeto escolhido

```
 sistema A: 3 canais ─► lógica 1oo2 ─► disjuntores A ─┐            ┌─► trem 1
                                                      ├─ um basta ─┤   (nível de A)
 sistema B: 3 canais ─► lógica 1oo1 ─► disjuntores B ─┘            └─► trem 2
                                                                       (nível de B)
 controle:  transmissores próprios
```

| Item | Exigido |
|---|---|
| Sistema A | O disparo que já existia, com lógica duplicada e teste trimestral |
| Sistema B | A mesma arquitetura de hoje, com teste anual. Transmissores de **outro princípio de medição**, outra lógica, outros disjuntores |
| Água auxiliar | Dois trens, e um basta. Qualquer disparo chama os dois |
| Regulagem | Cada trem segue o nível do seu sistema |
| Controle | Não usa transmissor da proteção |

**A ideia do sistema B não é daqui.** A regra 10 CFR 50.62 exige nas usinas PWR dos EUA um equipamento diverso e independente do sistema de desligamento, que aciona a água auxiliar [3]. E a NOG 070, num exemplo em que duas lógicas atuam juntas, sugere princípios de medição diferentes para reduzir a falha comum [4, p. 80].

**Por que cada trem segue o seu sistema.** Se os dois seguissem o nível de A, dois transmissores de A presos no alto fechariam toda a água auxiliar, e o disparo de B não serviria para nada.

### A conta, à mão

Sistema B é a função de hoje sem a água auxiliar, com teste anual:

> 6,17·10⁻³ + 2,72·10⁻³ + 0,23·10⁻³ = **9,1·10⁻³**

Sistema A tem teste trimestral que revela 90 % das falhas, e a parada anual revela o resto. O tempo médio sem teste é:

> 0,9 × 1.095 h + 0,1 × 4.380 h = 1.423,5 h

Os sensores dominam. A parcela comum deles:

> 2,0 × 0,485·10⁻⁶ × 1.423,5 = 1,38·10⁻³

A independente é 0,19·10⁻³, e a lógica com o desligamento, 0,12·10⁻³. A soma dá **1,7·10⁻³**.

Os dois disparos juntos falham por coincidência ou por causa comum. O produto das médias é 1,53·10⁻⁵. A média do produto, que é a certa porque os testes da parada coincidem, é 1,83·10⁻⁵:

> 1,83·10⁻⁵ + 2 % × 1,68·10⁻³ = **5,2·10⁻⁵**

Falta a água auxiliar. Para usinas em que basta uma de duas bombas, o INL publica 2,80·10⁻⁴, com manutenção e causa comum incluídas [5]:

> PFDavg = 5,2·10⁻⁵ + 2,80·10⁻⁴ = **3,3·10⁻⁴**

**Conferência.** Um sorteio de 4 milhões de demandas, que conta votos em vez de usar fórmulas, dá 3,25·10⁻⁴ (± 0,09·10⁻⁴).

### Tolerância a falhas

Para SIL 3, a tabela de arquitetura da norma pede tolerância a **uma** falha [4, tabela 8.4]. A linha publicada na NOG 070 cita alta demanda e modo contínuo. Usamos o mesmo valor aqui, que é de baixa demanda.

| Parte | Falhas toleradas |
|---|:---:|
| Sensores de A (2oo3) | 1 |
| Lógica de A (1oo2) | 1 |
| Desligamento de A (1oo2) | 1 |
| Água auxiliar (1 de 2) | 1 |

O sistema B acrescenta outra chance de disparo. A lógica dele não é redundante, mas se ela falhar o sistema A continua inteiro.

## 5. O caminho que a PFDavg não vê

Se dois transmissores de nível lerem alto juntos, o controle fecha a água, e a proteção que usa os mesmos transmissores não percebe. O teto desse caminho é 3,3·10⁻³ por ano, como no [guia](lopa_falta_de_agua.md#passo-16-o-que-nenhuma-pfdavg-mostra).

| Situação | Dano por ano |
|---|---:|
| Hoje | 3,3·10⁻³ |
| Com o segundo disparo, sem separar a medição do controle | 9,7·10⁻⁵ |
| Com os dois | **9,9·10⁻⁶** |

Só o segundo disparo não basta: esse caminho sozinho gastaria 97 % do alvo. **Separar a medição é condição para o SIL 3 daqui, não um extra.** A última linha supõe que 10 % das falhas do controle ainda atinjam o sistema A, porque os transmissores são do mesmo tipo.

O total do projeto:

> 0,147 × 3,3·10⁻⁴ + 9,9·10⁻⁶ = **5,9·10⁻⁵ por ano**, contra 10⁻⁴

## 6. O resultado se sustenta?

Uma premissa por vez, sobre o caso 11:

| Mudança | PFDavg | Máximo | Atende? |
|---|---:|---:|---|
| **Caso escolhido** | 3,3·10⁻⁴ | 6,8·10⁻⁴ | Sim |
| Falha comum entre A e B de 5 %, e não 2 % | 3,8·10⁻⁴ | 6,8·10⁻⁴ | Sim |
| Falha comum entre A e B de 10 % | 4,7·10⁻⁴ | 6,8·10⁻⁴ | Sim |
| Falha comum entre A e B de 25 % | 7,2·10⁻⁴ | 6,8·10⁻⁴ | **Não** |
| Transmissor de nível com dado conservador | 3,6·10⁻⁴ | 6,8·10⁻⁴ | Sim |
| Sem o teste trimestral | 5,0·10⁻⁴ | 6,8·10⁻⁴ | Sim |
| Parada a cada 18 meses | 3,6·10⁻⁴ | 6,8·10⁻⁴ | Sim |
| 2 % das falhas nunca reveladas em 15 anos | 3,9·10⁻⁴ | 6,8·10⁻⁴ | Sim |
| Perda total no limite superior de 95 % | 3,3·10⁻⁴ | 4,4·10⁻⁴ | Sim |
| Água auxiliar no limite superior de 95 % (1,31·10⁻³ [5]) | 1,4·10⁻³ | 6,8·10⁻⁴ | **Não** |

**A última linha é a maior fragilidade.** A água auxiliar responde por 84 % da PFDavg, e a incerteza publicada sobre ela é grande. A PFDavg se define com a média, e com a média o projeto atende. Uma água auxiliar pior que a média das usinas não atenderia.

## 7. O que foi testado na simulação

O segundo disparo, os dois trens e a medição separada estão no código (`aegis/protecao_dupla.py`). A menor água entre todas as cargas e todos os tamanhos de falta, em % da faixa de medição:

| Situação | Menor água |
|---|---:|
| Tudo funciona | 12 % |
| Sistema A inteiro fora do ar | 7 % |
| Sistema B inteiro fora do ar | 7 % |
| Dois transmissores de B presos no alto | 7 % |
| Dois transmissores de A presos no alto | 16 % |
| Um trem em manutenção | 7 % |
| Vazões dos dois sistemas escondem 5 % da falta | 6 % |
| Vazões dos dois sistemas escondem 10 % da falta | 1 % |

A linha dos transmissores de A é a mais alta porque ali o nível falso também aciona o HI-HI, que desliga a turbina e poupa água. O teste mais exigente do segundo disparo é o do sistema A fora do ar.

![Antes e agora](../figs/fig16_disparo_diverso.png)

Nas quatro manobras bruscas sem defeito, em dois ensaios cada, não houve desligamento à toa.

**O que é simulação e o que é só conta.** A lógica duplicada, os intervalos de teste e as taxas de falha entram apenas no cálculo. A arquitetura antiga continua sendo o padrão de `run`, para os resultados anteriores poderem ser repetidos. A nova é ligada com `dupla=True`.

## 8. Limites

- **Estar na faixa não é ter SIL 3.** Falta a capacidade sistemática: o código não foi desenvolvido segundo a IEC 61508-3.
- **A falha comum de 2 % é premissa.** Vem do valor da NOG 070 para lógicas de sistemas diferentes [4, tabela A.2.9]. O resultado aguenta até cerca de 22 %.
- **No modelo, A e B fazem a mesma conta.** Um erro na própria conta atingiria os dois. Numa planta, B teria outro programa, feito por outra equipe.
- **Encher demais ficou um pouco mais provável.** Dois transmissores de um sistema presos no baixo mantêm o trem dele aberto, e o gerador enche até o limite do modelo. Isso [já acontecia](agua_auxiliar.md#6-até-onde-a-correção-vai), mas agora há dois sistemas em que pode acontecer. Esse cenário ainda não tem LOPA.
- **Desligar à toa também.** São dois sistemas capazes de desligar o reator. A frequência não foi calculada, por falta de dados de falha segura.
- **Apoio não incluído.** O dado do INL supõe energia e sistemas de apoio disponíveis. Dois trens ligados à mesma energia não seriam independentes.
- **As fontes do INL e da NRC** foram lidas no texto extraído das páginas publicadas. Confira nos links antes de citar.

## 9. O que faltava para o SIL 4

O alvo original é 1,0·10⁻⁵ por ano, e o projeto está em 5,9·10⁻⁵:

| De onde vem o que sobra | Por ano | Peso |
|---|---:|---:|
| Água auxiliar | 4,1·10⁻⁵ | 70 % |
| Medição do controle | 1,0·10⁻⁵ | 17 % |
| Os dois disparos juntos | 0,8·10⁻⁵ | 13 % |

A ordem de ataque sai da tabela: primeiro a água auxiliar (terceiro trem e *feed and bleed*), depois a medição do controle. Os dois disparos e a medição somam sozinhos 1,7 vez o alvo, então **melhorar só a água auxiliar não chega ao SIL 4**. A arquitetura também teria de tolerar duas falhas.

**O que aconteceu depois:** a ordem se confirmou, e foi preciso mexer nos três itens. Veja [De volta ao alvo original](falta_de_agua_sil4.md).

## Reproduzir

```bash
python scripts/falta_agua_sil3.py            # casos, limites e figuras 15 e 16
pytest -q tests/test_falta_agua_sil3.py
```

As contas estão em `aegis/falta_agua_sil3.py`.

## Fontes

1. NRC, [SECY-00-0077](https://www.nrc.gov/reading-rm/doc-collections/commission/secys/2000/secy2000-0077/2000-0077scy.pdf), 2000.
2. NRC, [Regulatory Guide 1.174, revisão 3](https://www.nrc.gov/docs/ML1731/ML17317A256.pdf), 2018, p. 28: critérios expressos sobre a frequência total de dano ao núcleo (*total CDF*).
3. [10 CFR 50.62](https://www.law.cornell.edu/cfr/text/10/50.62), parágrafo (c)(1).
4. Offshore Norge, [Diretriz 070, revisão 6 (out/2023)](https://www.offshorenorge.no/contentassets/adc7e1512f90400cb7fe9f314600bed6/070---recommended-guidelines-for-the-application-of-iec-61508-and-iec-61511-rev.-06.pdf): tabela 8.4 (p. 40), tabela A.2.9 (p. 73), exemplo da seção A.3.3 (p. 80), correção para sistemas múltiplos (seção D.1.4, p. 173) e C de 2oo4 (tabela D.1, p. 172).
5. INL, [System Study: Auxiliary Feedwater, 2020](https://nrcoe.inl.gov/publicdocs/SystemStudies/afw-2020.pdf), tabela 2 (p. 4), missão de 8 horas: classe 2 (basta 1 de 2 bombas), média 2,80·10⁻⁴ e limite de 95 % 1,31·10⁻³; classe 3 (basta 1 de 3), média 8,12·10⁻⁵. As classes estão definidas na p. 1.
