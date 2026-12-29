# Falta de água: de volta ao alvo original

> Exercício de estudo. Nada aqui certifica nem reivindica SIL para uma planta real.

**O risco agora cabe no alvo original: 5,8·10⁻⁶ de dano por ano, contra 1,0·10⁻⁵. Quem chega lá é um conjunto de camadas, e não uma função SIL 4. O resultado é frágil: ele só vale se a falha comum entre os sistemas ficar abaixo de 3,3 %, e os 2 % usados são premissa.**

É a continuação do [histórico](historico_sil_falta_de_agua.md). O alvo, a frequência da causa e os dados de falha são os do [guia](lopa_falta_de_agua.md). O que muda é o projeto, e uma conta que faltava (seção 3).

## 1. O que se pode e o que não se pode dizer

São duas perguntas, com respostas diferentes:

| Pergunta | Resposta |
|---|---|
| O **risco** cabe no alvo que pediu SIL 4? | **Sim, no cálculo.** 5,8·10⁻⁶ por ano, com folga de 1,7 vez |
| A **função** (disparo + água auxiliar) é SIL 4? | **Não.** A PFDavg dela é 1,1·10⁻⁴, na faixa de SIL 3, e o máximo seria 6,8·10⁻⁵ |

**Frase segura para apresentar:** "a redução de risco que a LOPA pedia de uma função SIL 4 foi repartida entre camadas, e nenhum dos dois sistemas de disparo precisa passar da faixa de SIL 3".

**Frase errada:** "a função é SIL 4".

**Por que não insistir numa função SIL 4.** A primeira edição da IEC 61511-1 diz que aplicações com uma única função SIL 4 são raras e devem ser evitadas onde for razoável. Se a análise pedir SIL 4, manda considerar um processo mais seguro por natureza ou mais camadas de proteção [1]. A segunda edição, de 2016, retirou exigências adicionais para SIL 4. Uma análise da Primatech interpreta isso como sinal de que essas funções não deveriam ser usadas na indústria de processo [2].

E a conta confirma. O caso 21 tem a menor PFDavg de todos, 8,8·10⁻⁵. Esse número está dentro da faixa de SIL 4, mas acima do máximo de 6,8·10⁻⁵. Para SIL 4 a norma ainda pede tolerância a duas falhas [3, tabela 8.4], e os sensores 2oo3 toleram uma.

## 2. A conta

> dano = causa × (disparos + água auxiliar × *feed and bleed*) + medição do controle

- **Disparos:** os sistemas A e B falham juntos, e o reator não desliga.
- **Água auxiliar (AFW):** o reator desliga, mas a água não chega. Resta o *feed and bleed*, em que o operador injeta água direto no circuito do reator.
- **Medição do controle:** os transmissores do controle leem alto, ele fecha a água, e a mesma causa engana A e B.

O *feed and bleed* só entra no segundo termo. Com o reator ligado, ele recebe crédito zero aqui.

## 3. Uma correção na etapa anterior

Cada trem de AFW segue o nível de um sistema. Se o sistema A falha, B dispara, mas o trem de A pode ficar fechado. Sobra **um** trem, que falha em 4,38·10⁻³ das demandas. A etapa do SIL 3 supunha sempre dois.

| Projeto da etapa SIL 3 | Como publicado | Corrigido | Máximo |
|---|---:|---:|---:|
| PFDavg | 3,3·10⁻⁴ | 3,8·10⁻⁴ | 6,8·10⁻⁴ |
| Dano por ano | 5,9·10⁻⁵ | 6,7·10⁻⁵ | 1,0·10⁻⁴ |

**O projeto escolhido naquela etapa continua atendendo**, com menos folga. O caso 10, que passava no limite, deixa de atender: vai de 9,6·10⁻⁵ a 1,1·10⁻⁴. A correção é conservadora: supõe que todo sistema com falha fecha o seu trem.

Outra parcela entrou agora: as barras de controle que não caem, 1,2·10⁻⁶ por demanda [4]. Com o alvo de 10⁻⁴ ela era desprezível.

## 4. Os casos

A numeração continua a do histórico. Limite: **1,0·10⁻⁵** por ano.

| Caso | O que muda | Disparos | Água auxiliar | Medição | Dano por ano | Atende? |
|---:|---|---:|---:|---:|---:|---|
| 11 | Projeto da etapa SIL 3 | 7,8·10⁻⁶ | 5,0·10⁻⁵ | 9,9·10⁻⁶ | 6,7·10⁻⁵ | Não |
| 12 | 11 + terceiro trem de AFW | 7,8·10⁻⁶ | 2,0·10⁻⁵ | 9,9·10⁻⁶ | 3,8·10⁻⁵ | Não |
| 13 | 11 + quatro trens | 7,8·10⁻⁶ | 1,7·10⁻⁵ | 9,9·10⁻⁶ | 3,4·10⁻⁵ | Não |
| 14 | 11 + *feed and bleed* | 7,8·10⁻⁶ | 5,0·10⁻⁶ | 9,9·10⁻⁶ | 2,3·10⁻⁵ | Não |
| 15 | 14 + sistema B com lógica 1oo2 e teste trimestral | 5,7·10⁻⁶ | 4,5·10⁻⁶ | 7,3·10⁻⁶ | 1,7·10⁻⁵ | Não |
| 16 | 15 + controle com outro tipo de medição | 5,7·10⁻⁶ | 4,4·10⁻⁶ | 1,6·10⁻⁶ | 1,2·10⁻⁵ | Não |
| 17 | 16 + terceiro trem de AFW | 5,7·10⁻⁶ | 1,4·10⁻⁶ | 1,6·10⁻⁶ | 8,7·10⁻⁶ | Sim, folga de 13 % |
| **18** | **17 + sistema A testado todo mês** | 2,9·10⁻⁶ | 1,4·10⁻⁶ | 1,5·10⁻⁶ | **5,8·10⁻⁶** | **Sim** |
| 19 | 18 sem o outro tipo de medição | 2,9·10⁻⁶ | 1,5·10⁻⁶ | 7,3·10⁻⁶ | 1,2·10⁻⁵ | Não |
| 20 | 18 sem *feed and bleed* | 2,9·10⁻⁶ | 1,4·10⁻⁵ | 1,5·10⁻⁶ | 1,8·10⁻⁵ | Não |
| 21 | 20 com quatro trens | 2,9·10⁻⁶ | 1,0·10⁻⁵ | 1,5·10⁻⁶ | 1,5·10⁻⁵ | Não |

![Os casos testados](../figs/fig17_casos_sil4.png)

**O que os casos ensinam:**

- **Mais bombas não bastam.** Do caso 12 ao 13, um trem a mais quase não muda nada. A camada diferente (14) vale mais que os trens iguais.
- **Os casos 19 e 20 provam que nada é enfeite.** Sem a medição diferente, ou sem o *feed and bleed*, o alvo é perdido.
- **Primeiro caem as falhas simples, depois sobram as comuns.** No caso 18, a maior parte do que resta nos disparos é a falha comum entre A e B.

## 5. O projeto escolhido

| Item | Exigido |
|---|---|
| Sistema A | Como antes, agora com teste **mensal** |
| Sistema B | Lógica 1oo2 e teste trimestral. Outro princípio de medição, outra lógica, outros disjuntores |
| Controle | Transmissores de um **terceiro** tipo, diferente de A e de B |
| Água auxiliar | Três trens, e um basta. O terceiro segue o sistema que pedir menos água |
| Alarme | Nível no LO-LO por 5 minutos depois do desligamento: chamar o *feed and bleed* |
| *Feed and bleed* | Equipamento, procedimento e treino para o operador agir a tempo |

**Por que o terceiro trem segue quem pede menos.** Na outra opção, dois transmissores presos no baixo encheriam o gerador em 80 s, contra 227 s com dois trens. Do jeito escolhido, são 196 s.

### A conta do caso 18, à mão

O sistema A, testado todo mês, tem PFDavg de 8,6·10⁻⁴. O B, trimestral, 1,68·10⁻³. A média do produto dos dois é 1,65·10⁻⁶.

> disparos = 0,147 × (1,65·10⁻⁶ + 2 % × 8,6·10⁻⁴ + 1,2·10⁻⁶) = **2,9·10⁻⁶**

A água auxiliar com três trens falha em 8,12·10⁻⁵ [5]. O *feed and bleed* falha em 0,10 [6]. Se um sistema falhou, resta um trem:

> três trens: 0,147 × 8,12·10⁻⁵ × 0,10 = 1,19·10⁻⁶
>
> um trem: (0,147 × 2,54·10⁻³ + 6,9·10⁻⁵) × 4,38·10⁻³ × 0,10 = 0,19·10⁻⁶
>
> soma = **1,4·10⁻⁶**

Os 6,9·10⁻⁵ são a frequência com que controle e A se enganam juntos: 3,3·10⁻³ × (2 % + 8,6·10⁻⁴).

> medição = 3,3·10⁻³ × (2 % + 8,6·10⁻⁴) × (2 % + 1,68·10⁻³) = **1,5·10⁻⁶**

> total = **5,8·10⁻⁶ por ano**

**Conferência.** Um sorteio de 20 milhões de demandas, que conta votos em vez de usar as fórmulas de votação, dá 2,8·10⁻⁵ (± 0,1·10⁻⁵) por demanda. A conta dá 2,8·10⁻⁵. O sorteio usa as mesmas premissas e não inclui as barras nem a medição do controle.

## 6. O resultado se sustenta?

**Só em parte.** Das onze variações abaixo, oito perdem o alvo:

| Mudança | Dano por ano | Atende? |
|---|---:|---|
| **Caso 18** | 5,8·10⁻⁶ | Sim |
| Transmissor de nível com dado conservador | 7,0·10⁻⁶ | Sim |
| Perda total da água principal no limite de 95 % | 8,2·10⁻⁶ | Sim |
| Testes em operação revelam 70 %, e não 90 % | 9,8·10⁻⁶ | Sim, sem folga |
| *Feed and bleed* falha metade das vezes | 1,1·10⁻⁵ | **Não** |
| Água auxiliar no limite de 95 % (5,06·10⁻⁴ [5]) | 1,2·10⁻⁵ | **Não** |
| 2 % das falhas nunca reveladas em 15 anos | 1,2·10⁻⁵ | **Não** |
| Falha comum entre sistemas de 5 % | 1,7·10⁻⁵ | **Não** |
| Sem *feed and bleed* | 1,8·10⁻⁵ | **Não** |
| B cai em 25 % das vezes em que controle e A caem juntos | 2,2·10⁻⁵ | **Não** |
| Falha comum de 5 % e água auxiliar no limite de 95 % | 2,3·10⁻⁵ | **Não** |
| Falha comum entre sistemas de 10 % | 4,9·10⁻⁵ | **Não** |

![O que quebra o resultado](../figs/fig18_fragilidade_sil4.png)

Até onde cada premissa pode ir, sozinha:

| Premissa | Usado | Limite |
|---|---:|---:|
| Falha comum entre sistemas | 2 % | 3,3 % |
| Falha da água auxiliar | 8,1·10⁻⁵ | 3,6·10⁻⁴ |
| Falha do *feed and bleed* | 0,10 | 0,40 |

**A falha comum é o ponto fraco.** Na etapa do SIL 3, o resultado aguentava cerca de 20 %. Aqui, aguenta 3,3 %. Os 2 % vêm de um exemplo da NOG 070 para **lógicas** de sistemas diferentes [3, p. 80], e aqui valem para o sistema inteiro, sensores incluídos. Para transmissores do mesmo tipo a diretriz usa 10 %, e com isso o alvo se perde por quase 5 vezes.

Então a pergunta que decide o projeto não é de cálculo: **existem três formas de medir esse nível que não falhem pelo mesmo motivo?** Este estudo não respondeu isso.

## 7. O que está no código e o que é só conta

| Item | Onde está |
|---|---|
| Terceiro trem, os dois disparos, medições separadas | Código e simulação (`run(..., dupla=True, trens=(1, 1, 1))`) |
| Alarme de resfriamento perdido | Código e simulação. Só anuncia |
| Lógica 1oo2, testes, taxas de falha, tipos de medição | Só conta |
| ***Feed and bleed*** | **Só conta.** O modelo não tem o circuito do reator |

Menor água entre todas as cargas e tamanhos de falta, com três trens, em % da faixa de medição:

| Situação | Menor água |
|---|---:|
| Tudo funciona | 15 % |
| Sistema A ou sistema B fora do ar | 7 % |
| Dois transmissores de A presos no alto | 16 % |
| Dois transmissores de B presos no alto | 7 % |
| Dois dos três trens parados | 7 % |
| Vazões dos dois sistemas escondem 5 % da falta | 9 % |
| Vazões dos dois sistemas escondem 10 % da falta | 4 % |

**O tempo do operador.** Sem nenhuma água auxiliar, a plena carga, o alarme toca 5 minutos e meio depois da perda. Para Davis-Besse, a NRC cita cerca de 30 minutos até o dano ao núcleo [6]. Restariam uns 24, se o tempo daquela usina valesse aqui. Com um trem funcionando, o alarme não toca.

O mesmo relato conta que os operadores hesitaram em iniciar o *feed and bleed*, porque ele contamina a contenção e eles esperavam recuperar a água auxiliar [6]. Por isso o 0,10 depende de procedimento e treino, e não só de equipamento.

## 8. Limites

- **Não há SIL 4 aqui**, nem na função nem no sistema. Também falta a capacidade sistemática: o código não foi desenvolvido segundo a IEC 61508-3.
- **Erro de projeto não está na conta.** No modelo, A e B usam a mesma fórmula. Um erro nela derruba os dois, e nenhum teste periódico o revela.
- **Energia.** O dado da água auxiliar supõe energia e apoio disponíveis [5]. Três bombas elétricas na mesma energia não seriam três trens. Pelo menos um deveria ser movido a vapor.
- **O 0,10 do *feed and bleed*** foi adotado por julgamento da equipe da NRC, e não medido [6].
- **Encher demais** continua sem LOPA. Com três trens, dois transmissores de um sistema presos no baixo ainda enchem o gerador, um pouco mais depressa. O alarme de resfriamento também toca à toa nesse caso.
- **Teste mensal** tem custo: cada teste tira um canal de serviço e é uma chance de erro humano ou de desligar à toa. Isso não foi calculado.
- **A norma** foi consultada pela NOG 070, por uma cópia da edição de 2003 e por um artigo sobre a de 2016. O texto de 2016 sobre SIL 4 não foi lido no original.

## 9. O que deixaria o resultado firme

Em ordem de importância:

1. Mostrar que a falha comum fica abaixo de 3,3 %, com uma análise de causa comum dos três tipos de medição. Sem isso, o resultado continua dependendo de uma premissa.
2. Um disparo que não use nível nem vazão do gerador, como a temperatura ou a pressão do circuito do reator. Ele cobriria os disparos e a medição de uma vez. Exige pôr esse circuito no modelo.
3. A LOPA de encher demais com a água auxiliar.

## Reproduzir

```bash
python scripts/falta_agua_sil4.py            # casos, limites e figuras 17 e 18
pytest -q tests/test_falta_agua_sil4.py
```

As contas estão em `aegis/falta_agua_sil4.py`.

## Fontes

1. [IS/IEC 61511-1:2003](https://law.resource.org/pub/in/bis/S05/is.iec.61511.1.2003.pdf), 9.3.1 e 9.3.2 (adoção indiana da primeira edição da IEC 61511-1).
2. Primatech, [Changes in the Second Edition of IEC 61511](https://www.primatech.com/images/docs/changes-in-the-second-edition-of-iec-61511.pdf), 2017.
3. Offshore Norge, [Diretriz 070, revisão 6 (out/2023)](https://www.offshorenorge.no/contentassets/adc7e1512f90400cb7fe9f314600bed6/070---recommended-guidelines-for-the-application-of-iec-61508-and-iec-61511-rev.-06.pdf): tabela 8.4 (p. 40) e exemplo da seção A.3.3 (p. 80).
4. NRC, NUREG/CR-5500, vol. 2, [sumário executivo](https://nrcoe.inl.gov/publicdocs/SystemStudies/rps-w-executive-summary-1995.pdf): 5,5 % de 2,2·10⁻⁵.
5. INL, [System Study: Auxiliary Feedwater, 2020](https://nrcoe.inl.gov/publicdocs/SystemStudies/afw-2020.pdf), tabela 2, missão de 8 horas: classe 3 (basta 1 de 3 bombas), média 8,12·10⁻⁵ e limite de 95 % 5,06·10⁻⁴; classe 4 (basta 1 de 4 ou mais), média 5,71·10⁻⁵.
6. NRC, NUREG-0933, [Issue 122](https://www.nrc.gov/sr0933/section-3-new-generic-issues/issue-122-davis-besse-loss-all-feedwater-event-june-9-1985-short-term-actions-potential-inability): *feed and bleed* de 0,10, tempo até o dano e hesitação dos operadores.
