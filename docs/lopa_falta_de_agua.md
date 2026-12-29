# LOPA e PFDavg da falta de água, passo a passo

> Exercício de estudo. Nada aqui certifica nem reivindica SIL para uma planta real.

**O risco pede PFDavg de até 6,8·10⁻⁵, na faixa de SIL 4. A função que existe tem 1,3·10⁻², na faixa de SIL 1, e falha 198 vezes mais do que poderia. Testar com mais frequência não resolve. O caminho é dividir o trabalho entre camadas independentes, como as usinas reais fazem.**

> **O que veio depois.** Este guia registra a função como ela era e o alvo de 10⁻⁵ por ano. O alvo desta função passou depois a 10⁻⁴, e o projeto foi melhorado até a faixa de SIL 3. O caminho está no [histórico](historico_sil_falta_de_agua.md).

Este texto ensina a fazer as duas contas. A LOPA responde **quanto a função pode falhar**. A PFDavg responde **quanto ela falha**. Cada conta pode ser refeita com uma calculadora, e há [exercícios com resposta](#exercícios) no fim.

## Como ler os números

Todo número traz uma destas marcas:

| Marca | Significado |
|---|---|
| **[n]** | Vem da fonte de número n, no fim do texto |
| **(P)** | Premissa: uma escolha deste exercício, que outra pessoa poderia fazer diferente |
| sem marca | Conta feita a partir dos anteriores, ou resultado do modelo do AEGIS |

Nenhuma LOPA é incontestável, porque toda LOPA tem premissas. O que se pode exigir é que nenhuma fique escondida. As que mais pesam estão testadas na [Parte 3](#parte-3-comparar-e-questionar).

**Vocabulário**

| Termo | Em uma frase |
|---|---|
| SIF | Função instrumentada de segurança: sensor, lógica e elemento final que levam a planta a um estado seguro |
| Demanda | Cada vez que a função é chamada a agir |
| PFD | Chance de a função falhar quando é chamada |
| PFDavg | A média dessa chance ao longo do tempo entre testes |
| Falha DU | Falha perigosa que ninguém percebe até o teste ou até a demanda |
| Proof test | Teste periódico que procura as falhas DU |
| AFW | Água auxiliar, que resfria o reator quando a principal falta |
| Causa comum | Um motivo só que derruba peças redundantes ao mesmo tempo |

---

# Parte 1: LOPA

## Passo 1: descrever a função e o cenário

**O que fazer.** Escreva a história inteira, da causa ao dano, antes de qualquer número. Um cenário tem **uma** consequência. Se houver duas consequências diferentes, são dois cenários.

| | Falta de água |
|---|---|
| Causa | A água principal para, ou entra menos água do que sai vapor |
| Se nada atuar | O gerador de vapor seca e o reator perde o caminho por onde o calor sai |
| Consequência | Dano ao núcleo do reator |
| Função | Desligar o reator **e** abrir a água auxiliar |
| Disparo | Nível ≤ 20 % ou [inventário previsto](falta_de_agua.md) ≤ 15 %, em 2 de 3 canais |

Aconteceu quase tudo isso em Davis-Besse, em 1985: a usina perdeu a água principal e a auxiliar ao mesmo tempo. A NRC estimou cerca de 30 minutos entre o início e o dano ao núcleo, se a água não voltasse [1].

**Repare no "e".** A função tem duas ações, e as duas são necessárias. Desligar o reator sem AFW ainda deixa o calor residual sem saída. Abrir a AFW com o reator ligado não basta, porque ela só repõe 9 % da vazão no modelo. Esse "e" volta no Passo 10.

## Passo 2: escolher o alvo

**O que fazer.** Defina a maior frequência aceitável para **esta** consequência. Faça isso antes de calcular o resto, para não escolher o alvo que dá o resultado desejado.

**Alvo: 10⁻⁵ por ano (P)**, ou uma vez em 100 mil anos.

**Por quê.** A NRC usa 10⁻⁴ por ano de reator como objetivo para o dano ao núcleo [2]. Esse valor soma **todos** os cenários de uma usina. Dar um décimo dele a um cenário só é a premissa.

O número é igual ao da [LOPA do nível alto](lopa_hi_hi.md), mas a justificativa é outra. Lá a consequência era a morte de um trabalhador. Aqui é o dano ao núcleo. **Não se copia um alvo de um cenário para outro sem conferir a consequência.**

## Passo 3: achar a frequência da causa

**O que fazer.** Liste as causas **independentes** que levam ao mesmo cenário, ache a frequência de cada uma e some.

| Causa | Por ano | De onde vem |
|---|---:|---|
| Perda total da água principal | 0,0594 | Média das usinas dos EUA, 1993 a 2015: 124 eventos em 2.096 anos de reator [3] |
| O controle fecha a válvula e falta parte da água | 0,0876 | Piso da IEC 61511 para falha de um controle comum: 10⁻⁵ por hora [4, p. 157] |
| **Soma** | **0,147** | Uma vez a cada 7 anos |

A segunda linha, à mão:

> 10⁻⁵ por hora × 8.760 horas por ano = 0,0876 por ano

**Confira o dado antes de usar.** Dividir 124 por 2.096 dá 0,0592, perto da média publicada. A diferença existe porque a média publicada vem de um ajuste estatístico entre usinas.

**Por que duas causas.** A primeira só conta a perda **completa** [3]. No AEGIS, [perder 10 % da água](falta_de_agua.md#3-o-resultado-no-modelo) também exige a função. O controlador do AEGIS não é verificado, então ele recebe o menor valor que a norma deixa supor. Pode haver alguma contagem dupla, porque os 124 eventos incluem fechamentos indevidos de todas as válvulas. O erro fica do lado seguro.

**Baixa demanda?** Sim. A fórmula da PFDavg vale para até uma demanda por ano, e aqui é 0,147.

## Passo 4: a chance de a causa virar dano

**O que fazer.** Pergunte: se a causa acontece e **nenhuma** proteção atua, o dano é certo? Só use um número menor que 1 se houver fonte.

**Valor: 1 (P).** Sem desligamento ou sem água, nada no AEGIS retira o calor.

Na LOPA do nível alto, esse valor era 0,054, porque a NRC publicou a chance de um transbordamento romper algo. Aqui não achamos dado equivalente. Usar 1 é conservador, e o efeito está na Parte 3.

## Passo 5: decidir quais camadas contam

**O que fazer.** Liste tudo o que poderia impedir o dano. Cada camada só recebe crédito se passar nas **três** perguntas:

1. **É eficaz?** Evita o dano sozinha e a tempo?
2. **É independente?** Da causa, da SIF e das outras camadas?
3. **É auditável?** Dá para testar e provar?

| Camada | O que a reprova | PFD |
|---|---|---:|
| Governor | Lê os mesmos transmissores e não é verificado | 1 |
| Alarme LO + operador | Usa os mesmos transmissores e toca tarde: na perda total, 19 s depois do início, e a função dispara aos 5 s | 1 |
| Disparo só por nível | Usa a mesma lógica e os mesmos transmissores, e nem sempre dispara a tempo | 1 |
| *Feed and bleed* | Não existe no AEGIS | 1 |

PFD igual a 1 quer dizer **nenhum crédito**.

**O que é *feed and bleed*.** O operador injeta água direto no circuito do reator e a deixa sair por uma válvula de alívio. O calor sai sem passar pelo gerador de vapor. É a última saída nas usinas reais. A NRC usava 0,015 para a chance de falha. Depois de Davis-Besse, achou o valor baixo demais e passou a 0,10 [1].

**Armadilha comum:** dar 0,1 ao operador por hábito. A tabela informativa da norma traz esse valor [4, p. 157], mas ele só vale se houver tempo, alarme independente e procedimento.

## Passo 6: calcular a PFD exigida

**O que fazer.** Multiplique tudo, menos a SIF. Depois divida o alvo pelo resultado.

> dano sem a SIF = causa × chance de dano × camadas
>
> = 0,147 × 1 × (1 × 1 × 1 × 1) = **0,147 por ano**

> PFD exigida = alvo ÷ dano sem a SIF
>
> = 10⁻⁵ ÷ 0,147 = **6,8·10⁻⁵**

O inverso é o fator de redução de risco (RRF): 1 ÷ 6,8·10⁻⁵ = **14.700 vezes**.

## Passo 7: ler o SIL

**O que fazer.** Ache a faixa que contém a PFD exigida [4, tabela 8.1].

| SIL | PFDavg | Exigida |
|---|---|:---:|
| 1 | 10⁻² a 10⁻¹ | |
| 2 | 10⁻³ a 10⁻² | |
| 3 | 10⁻⁴ a 10⁻³ | |
| **4** | **10⁻⁵ a 10⁻⁴** | **6,8·10⁻⁵** |

**O que um SIL 4 quer dizer.** Não é "compre equipamento SIL 4". É um aviso de que se está pedindo demais de uma função só. Além da PFD, a tabela de arquitetura da norma pede tolerância a **duas** falhas para SIL 4 [4, tabela 8.4], e a lógica e a AFW daqui não toleram nenhuma. A resposta de engenharia é voltar ao Passo 5 e **criar camadas independentes**. A [Parte 4](#parte-4-como-chegar-ao-alvo) faz isso.

---

# Parte 2: PFDavg

## Passo 8: entender de onde sai a fórmula

Uma peça em espera quebra sem avisar. Logo depois do teste, ela está boa. Com o tempo, a chance de já ter quebrado cresce até o teste seguinte. A demanda pode chegar em qualquer momento, então o que interessa é a **média**.

![A PFDavg é a média do dente de serra](../figs/fig13_media_pfd.png)

**Uma peça (1oo1).** Com λ falhas por hora, a chance de estar quebrada no tempo t é quase λt, enquanto λt for pequeno. A média de uma rampa é metade da altura:

> PFDavg = λτ ÷ 2, em que τ é o intervalo entre testes

**Duas peças, basta uma (1oo2).** As duas precisam estar quebradas: (λt)². A média de t² entre 0 e τ é τ² ÷ 3:

> PFDavg = (λτ)² ÷ 3

**Três peças, bastam duas (2oo3).** Falha se duas quebrarem. Há três pares possíveis, então são 3 × (λt)²:

> PFDavg = 3 × (λτ)² ÷ 3 = (λτ)²

**Repare:** a média do quadrado não é o quadrado da média. (λτ ÷ 2)² daria (λτ)² ÷ 4, menos que o valor certo. É um erro comum, e ele é otimista.

**Causa comum.** As contas acima supõem que as peças quebram por motivos separados. Uma fração β das falhas derruba várias de uma vez. Essa parte se comporta como uma peça só:

> parcela comum = C × β × λτ ÷ 2

C é 1,0 em 1oo2 e 2,0 em 2oo3 [4, tabela D.1]. O 2oo3 tem C maior porque basta perder dois de três canais.

As fórmulas completas são as da tabela D.2 de [4]:

| Votação | Independente | + Comum |
|---|---|---|
| 1oo1 | λτ ÷ 2 | não há |
| 1oo2 | (λτ)² ÷ 3 | 1,0 × β × λτ ÷ 2 |
| 2oo3 | (λτ)² | 2,0 × β × λτ ÷ 2 |

## Passo 9: juntar os dados

**O que fazer.** Para cada peça, anote o valor, a fonte e **a unidade**. Há dois tipos de dado, e misturá-los é o erro mais fácil de cometer:

- **Por hora (λ):** passa pela fórmula e depende do intervalo de teste.
- **Por demanda:** já é uma PFD. Soma direto.

**Dados por hora** (falhas DU por milhão de horas [4, tabelas A.2.1 e A.2.9]):

| Peça | λ | β |
|---|---:|---:|
| Transmissor de nível | 1,9 | 10 % |
| Transmissor de vazão | 1,4 | 10 % (P) |
| Entrada analógica | 0,1 | 5 % |
| CPU | 0,3 | não se aplica, é uma só |
| Saída digital | 0,16 | não se aplica |
| Disjuntor | 0,4 | 10 % (P) |
| Relé | 0,1 | 10 % (P) |

A diretriz não traz β para vazão, disjuntor nem relé. Usamos 10 %, o maior valor da tabela.

**Dados por demanda**, para a AFW:

| O que pode falhar | Valor | Fonte |
|---|---:|---|
| Trem em manutenção na hora da demanda | 3,34·10⁻³ | [5] |
| Bomba não parte | 5,88·10⁻⁴ | [6] |
| Válvula não abre | 3,04·10⁻⁴ | [6] |
| Bomba para na primeira hora | 9,13·10⁻⁵ | [6] |
| Bomba para depois, por hora | 8,12·10⁻⁶ | [6] |

**Premissas do cálculo (P):** teste a cada 12 meses (τ = 8.760 h) que revela todas as falhas; um controlador só; a AFW do AEGIS tem **um** trem, com bomba elétrica; ela precisa funcionar 8 horas, como no estudo do INL [7].

## Passo 10: desenhar a função em blocos

**O que fazer.** Para cada bloco pergunte: se ele falhar, a função falha? Se sim, ele está **em série**, e as PFDs somam. Se outro bloco cobre a falta dele, há **redundância**, e entra a votação.

```
 sensores 2oo3 ──► lógica 1oo1 ──► desligamento 1oo2 ──► AFW, 1 trem
 (nível, água      (CPU + 2        (2 disjuntores,       (bomba, válvula,
  e vapor em        saídas)         basta 1 abrir)        manutenção)
  cada canal)
```

O desligamento e a AFW saem da lógica por fios separados, mas ficam em série na conta. É o "e" do Passo 1.

**Qual disparo contar?** O de inventário. A plena carga, com perda total, [só ele dispara](falta_de_agua.md#3-o-resultado-no-modelo). Cada canal dele precisa de três transmissores.

## Passo 11: calcular cada bloco

### Sensores, 2oo3

Cada canal é uma série de três transmissores, cada um com a sua entrada:

> λ do canal = 1,9 + 1,4 + 1,4 + 3 × 0,1 = **5,0** por milhão de horas
>
> β × λ do canal = 10 % × 4,7 + 5 % × 0,3 = **0,485** por milhão de horas

> λτ = 5,0·10⁻⁶ × 8.760 = 0,0438
>
> independente = 0,0438² = 1,92·10⁻³
>
> comum = 2,0 × 0,485·10⁻⁶ × 4.380 = 4,25·10⁻³
>
> **soma = 6,17·10⁻³**

A causa comum é mais que o dobro da outra parcela. **Acrescentar canais iguais ajuda pouco quando a causa comum manda.**

### Lógica, 1oo1

São uma CPU e **duas** saídas, porque as duas ações são necessárias:

> λ = 0,3 + 2 × 0,16 = 0,62 por milhão de horas
>
> 0,62·10⁻⁶ × 4.380 = **2,72·10⁻³**

### Desligamento, 1oo2

> λ de cada lado = 0,4 + 0,1 = 0,5 por milhão de horas
>
> independente = (0,5·10⁻⁶ × 8.760)² ÷ 3 = 6,4·10⁻⁶
>
> comum = 10 % × 0,5·10⁻⁶ × 4.380 = 2,19·10⁻⁴
>
> **soma = 2,25·10⁻⁴**

As barras de controle que não caem ficaram fora. Num estudo da NRC sobre usinas Westinghouse, elas são 5,5 % de 2,2·10⁻⁵ [8], perto de 1,2·10⁻⁶, desprezível aqui.

### AFW, um trem

> bomba para em 8 h = 9,13·10⁻⁵ + 7 × 8,12·10⁻⁶ = 1,48·10⁻⁴
>
> 3,34·10⁻³ + 5,88·10⁻⁴ + 3,04·10⁻⁴ + 1,48·10⁻⁴ = **4,38·10⁻³**

Três quartos disso são o trem **parado para manutenção**. A peça não quebrou. Ela só não estava lá.

## Passo 12: somar e ler a faixa

| Bloco | PFDavg | Peso |
|---|---:|---:|
| Sensores | 6,17·10⁻³ | 46 % |
| Lógica | 2,72·10⁻³ | 20 % |
| Desligamento | 0,23·10⁻³ | 2 % |
| AFW | 4,38·10⁻³ | 32 % |
| **Total** | **1,35·10⁻²** | |

A faixa é a de **SIL 1**. Isso vale só para a PFDavg. Um SIL também exige tolerância a falhas e capacidade sistemática, e o código do AEGIS não foi desenvolvido segundo a IEC 61508-3.

## Passo 13: conferir por outro caminho

**O que fazer.** Nunca entregue um número calculado de um jeito só.

| Método | PFDavg |
|---|---:|
| Fórmulas, à mão | 1,35·10⁻² |
| Exato, sem aproximar exponenciais nem somar probabilidades | 1,28·10⁻² |
| Sorteio de 2 milhões de demandas, sem usar fórmula nenhuma | 1,29·10⁻² (± 0,01·10⁻²) |

As fórmulas dão 5 % a mais. É o esperado: elas contam duas vezes os casos em que dois blocos falham juntos. O erro fica do lado seguro.

**Os dados fazem sentido?** Um trem de AFW deu 4,4·10⁻³. A NRC tratou 10⁻³ como típico de dois trens e 1,8·10⁻⁵ de três [1]. A média recente das usinas, com qualquer número de trens, é 1,0·10⁻⁴ [7]. Um trem ser pior que dois, e dois piores que três, é coerente.

---

# Parte 3: comparar e questionar

## Passo 14: a função atende?

> dano com a função = 0,147 × 1,35·10⁻² = **2,0·10⁻³ por ano**

| | PFDavg | Dano por ano |
|---|---:|---:|
| O que o risco pede | 6,8·10⁻⁵ | 1,0·10⁻⁵ |
| O que existe | 1,35·10⁻² | 2,0·10⁻³ |
| Razão | **198 vezes** | **198 vezes** |

**Não atende.** E o intervalo de teste não conserta:

| Teste a cada | PFDavg | Vezes a exigida |
|---:|---:|---:|
| 1 mês | 5,0·10⁻³ | 73 |
| 3 meses | 6,3·10⁻³ | 93 |
| 6 meses | 8,5·10⁻³ | 124 |
| 12 meses | 1,35·10⁻² | 198 |
| 24 meses | 2,6·10⁻² | 389 |

Mesmo com sensores e lógica perfeitos, sobraria a AFW, com 4,4·10⁻³. **Ela sozinha já é 64 vezes o permitido.** Os dados da AFW são por demanda e não mudam com τ nesta tabela.

## Passo 15: e se as premissas forem outras?

**O que fazer.** Mude uma premissa por vez e veja se a **conclusão** muda, não só o número.

| Variação | PFD exigida | SIL | Atende? |
|---|---:|---:|---|
| **Caso base** | 6,8·10⁻⁵ | **4** | Não |
| Só a perda total como causa | 1,7·10⁻⁴ | 3 | Não |
| Perda total no limite inferior de 5 % (0,0111 [3]) | 1,0·10⁻⁴ | 3 | Não |
| Perda total no limite superior de 95 % (0,139 [3]) | 4,4·10⁻⁵ | 4 | Não |
| *Feed and bleed* com 0,10 | 6,8·10⁻⁴ | 3 | Não |
| *Feed and bleed* com 0,015 | 4,5·10⁻³ | 2 | Não |
| Alvo de 10⁻⁴ por ano | 6,8·10⁻⁴ | 3 | Não |
| Alvo de 10⁻⁶ por ano | 6,8·10⁻⁶ | além do 4 | Não |
| *Feed and bleed* com 0,10 **e** alvo de 10⁻⁴ | 6,8·10⁻³ | 2 | Não |
| *Feed and bleed* com 0,015 **e** alvo de 10⁻⁴ | 4,5·10⁻² | 1 | Sim |

O **SIL exigido** depende das premissas: vai de 1 a além do 4. A **conclusão** não depende de nenhuma delas isolada: a função atual não atende. Só atenderia juntando as duas escolhas mais favoráveis da tabela.

As linhas de *feed and bleed* são generosas. Elas aplicam o crédito a tudo, e ele só ajuda **se o reator já desligou**. Para o caso em que o desligamento também falha, a NRC usou 0,50 [1].

E se a PFDavg for pior que a calculada?

| Mudança na função | PFDavg |
|---|---:|
| Caso base | 1,35·10⁻² |
| Transmissor de nível com dado conservador (2,5 por milhão de horas e β de 15 %) | 1,56·10⁻² |
| O teste revela só 90 % das falhas, em 15 anos | 3,1·10⁻² |

A origem do dado conservador está nas [premissas do nível alto](sif_hi_hi.md#dados-de-falha).

## Passo 16: o que nenhuma PFDavg mostra

A LOPA supõe que a causa não derruba a proteção junto. No AEGIS, derruba.

O controle e a proteção leem os **mesmos** três transmissores de nível. Se dois passarem a ler alto pelo mesmo motivo:

1. o controle acredita que há água demais e fecha a válvula;
2. a proteção lê o mesmo valor errado e não dispara.

O modelo confirma: o nível real passa do fundo da faixa, sem alarme e sem disparo.

> 2,0 × 10 % × 1,9·10⁻⁶ × 8.760 = **3,3·10⁻³ por ano**, 333 vezes o alvo

É um teto, porque conta toda falha DU como leitura alta. Ainda assim, é **maior** que os 2,0·10⁻³ do Passo 14. A [LOPA do nível alto](lopa_hi_hi.md#o-problema-que-o-sil-não-resolve) achou a mesma fraqueza do outro lado. A solução também é a mesma: [separar as medições](srs_hi_hi.md#4-separar-as-medições).

---

# Parte 4: como chegar ao alvo

A conta agora separa os dois ramos, porque o *feed and bleed* só entra em um deles:

> dano = causa × (falha do disparo + falha da AFW × falha do *feed and bleed*)

"Disparo" reúne sensores, lógica e desligamento. Uma melhoria por vez, **supondo já separadas as medições do controle e da proteção**:

| Melhoria | Disparo | AFW | Dano por ano | Vezes o alvo |
|---|---:|---:|---:|---:|
| Hoje, teste anual | 9,1·10⁻³ | 4,4·10⁻³ | 2,0·10⁻³ | 198 |
| + teste trimestral e lógica duplicada | 1,7·10⁻³ | 4,4·10⁻³ | 8,9·10⁻⁴ | 89 |
| + AFW como a média das usinas reais [7] | 1,7·10⁻³ | 1,0·10⁻⁴ | 2,6·10⁻⁴ | 26 |
| + segundo disparo, independente e diferente | 5,1·10⁻⁵ | 1,0·10⁻⁴ | 2,2·10⁻⁵ | 2,2 |
| + *feed and bleed* com 0,10 [1] | 5,1·10⁻⁵ | 1,0·10⁻⁴ | 8,9·10⁻⁶ | **0,9** |

![Nenhuma melhoria sozinha chega ao alvo](../figs/fig14_caminho_ate_o_alvo.png)

**Só o conjunto completo chega, e com pouca folga.** O segundo disparo, um segundo trem e a medição separada foram simulados depois, com outro alvo: veja [do SIL 1 à faixa de SIL 3](historico_sil_falta_de_agua.md).

**O segundo disparo não é invenção daqui.** A regra 10 CFR 50.62 dos EUA obriga toda usina PWR a ter um equipamento diverso e independente do sistema de desligamento, que aciona a água auxiliar e o trip da turbina. Para os projetos Combustion Engineering e Babcock & Wilcox, exige também um segundo sistema de desligamento, diverso [9].

**A conta do segundo disparo:**

> 1,7·10⁻³ × (1·10⁻² + 2 %) = 5,1·10⁻⁵

O 1·10⁻² é a PFDavg suposta para ele (P). Os 2 % são a falha comum entre os dois sistemas (P), inspirados no valor de [4] para lógicas de sistemas diferentes. **A falha comum pesa o dobro da outra parcela.** Por isso ele precisa ser *diferente*, e não só mais um.

Multiplicar duas médias é um pouco otimista, pelo motivo do Passo 8. A correção é de até 33 % [4, p. 157], e com ela o resultado seria 0,97 do alvo.

Os testes trimestrais seguem o plano da [SRS](srs_hi_hi.md#7-o-proof-test): revelam 90 % das falhas, e a parada anual revela o resto (P). Aqui, os disjuntores também entram no teste trimestral (P).

---

# Exercícios

Use calculadora. As respostas estão escondidas.

**1.** Se a única causa fosse a perda total da água principal, qual seria o SIL exigido?

<details><summary>Resposta</summary>

10⁻⁵ ÷ 0,0594 = 1,7·10⁻⁴, na faixa de **SIL 3**.
</details>

**2.** Recalcule os sensores com teste a cada 6 meses (τ = 4.380 h). A PFDavg cai pela metade?

<details><summary>Resposta</summary>

λτ = 5,0·10⁻⁶ × 4.380 = 0,0219. Independente: 0,0219² = 4,8·10⁻⁴. Comum: 2 × 0,485·10⁻⁶ × 2.190 = 2,12·10⁻³. Soma: **2,6·10⁻³**.

Cai **mais** que a metade (era 6,17·10⁻³). A parcela comum cai pela metade, mas a independente cai a um quarto, porque depende de τ². A função inteira vai a 8,5·10⁻³.
</details>

**3.** Duplique a lógica (1oo2, β de 5 %) e mantenha o teste anual. Quanto muda o total?

<details><summary>Resposta</summary>

λτ = 0,62·10⁻⁶ × 8.760 = 5,43·10⁻³. Independente: (5,43·10⁻³)² ÷ 3 = 9,8·10⁻⁶. Comum: 5 % × 2,72·10⁻³ = 1,36·10⁻⁴. Soma: 1,46·10⁻⁴, quase 19 vezes menor que antes.

O total só vai de 1,35·10⁻² para **1,09·10⁻²**. Melhorar uma parte que pesa 20 % nunca reduz o total em mais de 20 %.
</details>

**4.** Alguém propõe aplicar 0,10 de *feed and bleed* à função atual e diz que o dano cai 10 vezes. Onde está o erro?

<details><summary>Resposta</summary>

O crédito só vale no ramo em que o reator desligou e a AFW falhou:

0,147 × (9,1·10⁻³ + 4,38·10⁻³ × 0,10) = **1,4·10⁻³ por ano**.

Antes eram 2,0·10⁻³. A queda é de 29 %, não de 10 vezes, porque o disparo domina.
</details>

**5.** Com um canal só (1oo1), quanto dariam os sensores? O 2oo3 vale a pena?

<details><summary>Resposta</summary>

5,0·10⁻⁶ × 4.380 = **2,19·10⁻²**, contra 6,17·10⁻³ em 2oo3: 3,5 vezes pior. O total iria a 2,92·10⁻². Além disso, com um canal só, uma falha segura já desligaria a usina à toa.
</details>

**6.** Você recebe dois dados: uma válvula com 3·10⁻⁴ **por demanda** e outra com 0,3·10⁻⁶ **por hora**. Qual falha mais, com teste anual?

<details><summary>Resposta</summary>

A segunda precisa virar PFD: 0,3·10⁻⁶ × 4.380 = 1,3·10⁻³. Ela falha **4 vezes mais**, embora o número pareça mil vezes menor. Nunca compare dados de unidades diferentes.
</details>

# Lista de conferência

Para usar em qualquer LOPA e PFDavg:

- [ ] O cenário tem uma causa inicial, uma consequência e uma história entre elas
- [ ] O alvo foi escolhido antes do resultado e serve para **esta** consequência
- [ ] A frequência do controle como causa não é menor que 10⁻⁵ por hora
- [ ] Cada crédito passou nas três perguntas: eficaz, independente, auditável
- [ ] A especificação traz a PFD exigida, não só o SIL
- [ ] Taxas por hora e chances por demanda não foram misturadas
- [ ] Toda redundância tem parcela de causa comum
- [ ] A manutenção entrou na conta
- [ ] Um segundo método confirmou a PFDavg
- [ ] As premissas que mais pesam foram variadas, e a conclusão se manteve
- [ ] Os sensores que causam a demanda não são os mesmos da proteção

# Limites

- **Cenário único.** Uma LOPA real é feita por uma equipe, a partir de um HAZOP.
- **Dados de origens diferentes.** Sensores e lógica vêm de óleo e gás. A AFW vem de usinas nucleares dos EUA, com a rotina de testes delas.
- **A causa inclui usinas BWR.** O INL publica um valor só, para 110 usinas PWR e BWR.
- **Ano de reator.** A frequência do INL é por ano com o reator crítico. Tratá-la como ano de calendário é levemente conservador.
- **Apoio não incluído.** Falta de energia elétrica, de ar ou de água no tanque da AFW não entrou.
- **O modelo não chega ao núcleo.** Ele mostra o gerador de vapor até o fundo da faixa de medição. O dano ao núcleo vem das fontes, não da simulação.
- **Entradas analógicas.** Aqui cada canal tem as suas entradas (P). Em [carga parcial](carga_parcial.md#4-o-que-muda-na-pfdavg), todas foram contadas na lógica, um modo mais conservador. Do outro jeito, o total subiria cerca de 7 %.
- **Encher demais com a AFW** é outro cenário, ainda sem cálculo.
- **A norma foi lida por meio da NOG 070**, não no original. Os valores do INL e da NRC foram lidos no texto das páginas publicadas, listadas abaixo.

# Reproduzir

```bash
python scripts/lopa_falta_agua.py            # todas as tabelas e figuras
pytest -q tests/test_lopa_falta_agua.py      # contas à mão, sorteio e exercícios
```

As contas estão em `aegis/lopa_falta_agua.py`.

# Fontes

1. NRC, NUREG-0933, [Issue 122: Davis-Besse Loss of All Feedwater Event of June 9, 1985](https://www.nrc.gov/sr0933/section-3-new-generic-issues/issue-122-davis-besse-loss-all-feedwater-event-june-9-1985-short-term-actions-potential-inability). Tempo até o dano: item 122.1. *Feed and bleed* de 0,015: item 122.1.A. Valores de 0,10 e 0,50, adotados por julgamento da equipe: item 122.2. AFW de dois e três trens: itens 122.1.B e 122.1.C.
2. NRC, [SECY-00-0077](https://www.nrc.gov/reading-rm/doc-collections/commission/secys/2000/secy2000-0077/2000-0077scy.pdf), 2000: 10⁻⁴ por ano de reator como objetivo subsidiário para o dano ao núcleo.
3. INL, [Initiating Event Data Sheets, atualização de 2015](https://nrcoe.inl.gov/publicdocs/AvgPerf/InitiatingEventDataSheets2015.pdf), seção 2.3, tabelas 2-9 e 2-10.
4. Offshore Norge, [Diretriz 070, revisão 6 (out/2023)](https://www.offshorenorge.no/contentassets/adc7e1512f90400cb7fe9f314600bed6/070---recommended-guidelines-for-the-application-of-iec-61508-and-iec-61511-rev.-06.pdf): tabelas 8.1 (p. 39), 8.4 (p. 40), A.2.1 (p. 68), A.2.9 (p. 73), D.1 e D.2 (p. 172) e seção B.2.1 (p. 157), que cita a IEC 61511-1, 8.2.2, e a IEC 61511-3, tabela F4.1.
5. INL, [Unavailability Data Sheets, atualização de 2015](https://nrcoe.inl.gov/publicdocs/AvgPerf/UnavailabilityDataSheets2015.pdf), tabela 1-1: bomba elétrica da AFW, dados de 2002 a 2015.
6. INL, [Industry-Average Performance, atualização de 2020](https://nrcoe.inl.gov/publicdocs/AvgPerf/AvgPara2020.pdf), tabela 1: MDP-FTS-NS, MDP-FTR<1H, MDP-FTR>1H e AOV-FTO.
7. INL, [System Study: Auxiliary Feedwater, 2020](https://nrcoe.inl.gov/publicdocs/SystemStudies/afw-2020.pdf), tabela 2: média das usinas, missão de 8 horas. Inclui manutenção e causa comum. Exclui recuperação e supõe disponíveis os sistemas de apoio.
8. NRC, NUREG/CR-5500, vol. 2, [sumário executivo](https://nrcoe.inl.gov/publicdocs/SystemStudies/rps-w-executive-summary-1995.pdf): sistema de desligamento Westinghouse, série 7300, sem ação do operador.
9. [10 CFR 50.62](https://www.law.cornell.edu/cfr/text/10/50.62), parágrafos (c)(1) e (c)(2).
