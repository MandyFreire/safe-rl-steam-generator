# LOPA da função HI-HI: qual SIL o risco pede

> Exercício de estudo. Nada aqui certifica nem reivindica SIL para uma planta real.

**O risco pede SIL 2, com PFDavg de no máximo 1,4·10⁻³. A função atual tem 5,5·10⁻³: está na faixa de SIL 2, mas falha quase 4 vezes mais do que o risco admite. E há um problema que nenhum SIL resolve: o controle e a proteção usam os mesmos transmissores.**

A [verificação de SIL](verificacao_sil.md) respondeu "quanto a função falha?". Esta análise responde a pergunta que vem antes: "quanto ela **pode** falhar?".

## A ideia em uma conta

A LOPA (análise de camadas de proteção) segue um acidente do começo ao fim e multiplica:

> frequência do dano = frequência da causa × chance de virar dano × PFD de cada camada

A PFD é a chance de a camada falhar quando é chamada. Uma camada com PFD de 0,1 deixa passar 1 evento em cada 10.

Depois se compara o resultado com um **alvo**, a maior frequência que se aceita para aquele dano. O que falta para chegar ao alvo é o trabalho da função de segurança, e o tamanho desse trabalho define o SIL.

Uma regra guiou as escolhas: **só recebe crédito o que tem fonte ou foi demonstrado no modelo.** Os números foram escolhidos por essa regra, não para chegar ao SIL 2.

## Passo 1: o cenário

| | |
|---|---|
| Causa | Entra mais água do que sai vapor, e o nível sobe |
| Consequência | O gerador de vapor transborda. A água pode chegar à linha de vapor e provocar ruptura de linha ou de tubo [1] |
| Dano | Morte de trabalhador. Em Surry, em 1986, a ruptura de uma tubulação de água de alimentação matou quatro pessoas [2]. A causa foi outra (erosão e corrosão); o caso serve só para dimensionar o dano |

## Passo 2: quanto risco se aceita

**Alvo: 10⁻⁵ por ano**, ou uma vez em 100 mil anos, para este cenário.

A escolha segue um artigo da IChemE sobre critérios de risco [3]. No Reino Unido, um risco individual acima de 10⁻³ por ano é intolerável para trabalhadores, e abaixo de 10⁻⁶ é amplamente aceitável. O artigo desconta uma ordem de grandeza do limite superior, porque a pessoa está exposta a outros riscos, e adota o meio da faixa que sobra.

Numa empresa, esse número vem da política de risco dela, não do analista.

## Passo 3: com que frequência a causa acontece

**0,13 por ano**, cerca de uma vez a cada 8 anos. É a frequência média de aumento da vazão de água de alimentação em usinas PWR da Babcock & Wilcox, usada pela NRC [4].

Para conferir: a IEC 61511 não deixa supor que um controle comum falhe menos que 10⁻⁵ por hora, ou 0,088 por ano [5, p. 157]. As duas fontes, independentes, ficam próximas. Usamos a maior.

O controlador do AEGIS não é verificado e ninguém sabe a sua taxa real de falha. O 0,13 supõe que ele não seja pior que um controle convencional.

## Passo 4: a chance de virar dano

**0,054.** Dado o transbordamento, a NRC usou 0,027 para ruptura de tubo e 0,027 para falha do casco [4]. Somamos as duas.

Sem nenhuma proteção, o dano ocorreria 0,13 × 0,054 = **7,0·10⁻³ vezes por ano**, 700 vezes o alvo.

Também seria possível descontar a chance de não haver ninguém por perto. Não descontamos, porque não há dado para isso.

## Passo 5: quais camadas contam

Para receber crédito, a camada precisa ser **eficaz** (evita o dano sozinha e a tempo), **independente** (da causa e das outras camadas) e **auditável** (dá para testar).

| Camada | Eficaz? | Independente? | Crédito |
|---|---|---|---|
| Governor | Só se a causa for o comando do controlador. Com a válvula emperrada, não | Não: numa planta real, leria os mesmos transmissores | Nenhum |
| Alarme HI + operador | Não: do alarme (65 %) ao HI-HI (80 %) passam de 16 a 49 s no modelo | Não: mesmos transmissores | Nenhum |
| HI-HI | Sim, com o disparo por inventário. Só com o nível, apenas para excessos de até 20 % da vazão nominal ([carga parcial](carga_parcial.md)) | Em parte: ver "O problema que o SIL não resolve" | É a função que estamos dimensionando |

O erro mais comum em LOPA é dar crédito 0,1 ao operador por hábito. Aqui, só isso baixaria o resultado de SIL 2 para SIL 1. A própria NRC usou 0,7 de chance de falha do operador nesse tipo de evento [4].

## Passo 6: o SIL

> PFD máxima = alvo ÷ frequência sem a função = 10⁻⁵ ÷ 7,0·10⁻³ = **1,4·10⁻³**

A faixa de SIL 2 vai de 10⁻³ a 10⁻². O valor cai dentro dela, perto do limite com o SIL 3.

![Frequência do dano após cada camada](../figs/fig7_lopa.png)

A escala é logarítmica: cada linha vertical vale 10 vezes a anterior.

## Estar na faixa não basta

| | PFDavg | Reduz o risco em | Dano por ano |
|---|---:|---:|---:|
| O que o risco pede | 1,4·10⁻³ | 702 vezes | 1,0·10⁻⁵ |
| Função atual, teste anual | 5,5·10⁻³ | 183 vezes | 3,8·10⁻⁵ |

As duas linhas são "SIL 2", mas a segunda deixa o risco 3,8 vezes acima do alvo. A faixa de SIL cobre um fator de 10. Por isso a especificação deve trazer **o SIL e a PFD exigida**, não só o SIL.

A tabela vale para o disparo por nível. Em carga parcial quem atua é o disparo por inventário, com PFDavg de 1,0·10⁻² no teste anual. Se todas as demandas viessem em carga parcial, o dano seria de 7,2·10⁻⁵ por ano, 7 vezes o alvo.

Dois jeitos de fechar essa diferença no disparo por nível, sempre com teste que revele todas as falhas:

- testar a cada **3 meses**, com a arquitetura atual;
- duplicar a lógica (1oo2) e testar a cada **5 meses**.

Na prática, nenhum teste revela tudo e as válvulas não podem ser testadas com a usina operando. A [especificação da função](srs_hi_hi.md) parte daí e mostra o que mais precisa mudar.

## O problema que o SIL não resolve

A conta acima supõe que o que causa o excesso de água não derruba a proteção junto. No AEGIS, isso não é verdade: o controle usa a mediana dos três transmissores, e o HI-HI vota com os mesmos três.

Se dois deles passarem a ler baixo pelo mesmo motivo, como um erro de calibração:

1. o controle acredita que falta água e abre a válvula;
2. o alarme e o HI-HI leem o mesmo valor errado e não atuam.

A causa do acidente é também a falha da proteção. O modelo confirma: o nível real passa de 100 % sem alarme e sem trip.

![Dois transmissores em deriva](../figs/fig8_causa_comum.png)

A deriva foi acelerada para caber em minutos. Com um único transmissor em deriva, a mediana resolve e nada acontece.

Com os dados da verificação, essa falha comum ocorre até 3,3·10⁻³ vezes por ano e causa dano até 1,8·10⁻⁴ vezes por ano, **18 vezes o alvo**. É um teto, porque conta toda falha perigosa como leitura baixa. Ainda assim, mais de 94 % dessas falhas teriam de ser inofensivas para o alvo ser cumprido.

O disparo por inventário também não resolve: ele usa os mesmos transmissores de nível, e com a deriva lenta as vazões quase não diferem. Melhorar a lógica ou as válvulas não muda esse número. O que muda é **separar a medição do controle da medição da proteção**. A IEC 61511 pede independência entre as duas [5, p. 47]. A NRC aceitou um arranjo 2oo3 em que **um** dos três canais serve também ao controle [1]; no AEGIS são os três.

## E se os números forem outros?

Um fator por vez:

| Variação | PFD máxima | SIL pedido | A função atual atende? |
|---|---:|---:|---|
| **Caso base** | 1,4·10⁻³ | **2** | Não |
| Causa no piso da IEC 61511 (0,088 por ano) | 2,1·10⁻³ | 2 | Não |
| Operador com PFD de 0,7 | 2,0·10⁻³ | 2 | Não |
| Operador com PFD de 0,1 | 1,4·10⁻² | 1 | Sim |
| Chance de dano de 1 % | 7,7·10⁻³ | 2 | Sim |
| Chance de dano de 10 % | 7,7·10⁻⁴ | 3 | Não |
| Alvo de 10⁻⁴ por ano | 1,4·10⁻² | 1 | Sim |
| Alvo para quatro mortes (2,5·10⁻⁶) | 3,6·10⁻⁴ | 3 | Não |
| Alvo de 10⁻⁶ por ano | 1,4·10⁻⁴ | 3 | Não |

O SIL 2 se mantém para chances de dano entre 0,8 % e 7,7 %. O alvo e a chance de dano decidem o resultado, e são os dois números que uma equipe de LOPA deveria discutir primeiro.

A linha de quatro mortes divide o alvo pelo número de vítimas, como na tabela de risco societal de [3].

## Limites

- A frequência e a chance de dano vêm de usinas Babcock & Wilcox, cujo gerador de vapor é diferente do modelado aqui. São as que encontramos com fonte pública.
- A NRC não detalha de onde tirou o 0,027.
- Uma LOPA real é feita por uma equipe, a partir de um HAZOP. Esta cobre um único cenário. O enchimento pela [água auxiliar](agua_auxiliar.md), depois do desligamento, é outro e não foi calculado.
- Ficaram fora o dano radiológico, o ambiental e o financeiro.
- Os trechos da IEC 61511 foram lidos por meio da NOG 070, não da norma original.

## Como o cálculo foi conferido

O código reproduz a tabela B.2 da NOG 070 rev. 6, a LOPA de um separador: 7,0·10⁻⁶ e 9,0·10⁻⁷ por ano, total de 8·10⁻⁶. O caso dos transmissores em deriva também é um teste automático.

```bash
python scripts/lopa_hi_hi.py      # tabelas e figuras
pytest -q tests/test_lopa.py
```

## Fontes

1. NRC, [Generic Letter 89-19](https://www.nrc.gov/reading-rm/doc-collections/gen-comm/gen-letters/1989/gl89019.html), 1989: proteção contra transbordamento do gerador de vapor.
2. UCS, [Pipe Rupture at Surry Nuclear Plant Kills Four Workers](https://blog.ucs.org/dlochbaum/pipe-rupture-at-surry/). A causa está na NRC, [Information Notice 86-106, suplemento 1](https://www.nrc.gov/reading-rm/doc-collections/gen-comm/info-notices/1986/in86106s1.html).
3. Stanley, Nicholls, Burnup e Smith, [Risk tolerability targets; misconceived, misunderstood and misapplied](https://www.icheme.org/media/16956/hazards-28-paper-50.pdf), IChemE, Hazards 28, 2018, seções 4 e 5 e tabela 1.
4. NRC, NUREG-0933, [Issue 100: Once-Through Steam Generator Level](https://www.nrc.gov/sr0933/section-3-new-generic-issues/issue-100-once-through-steam-generator-level). O 0,13 é atribuído ali ao NUREG/CR-3862.
5. Offshore Norge, [Diretriz 070, revisão 6 (out/2023)](https://www.offshorenorge.no/contentassets/adc7e1512f90400cb7fe9f314600bed6/070---recommended-guidelines-for-the-application-of-iec-61508-and-iec-61511-rev.-06.pdf), seção 8.7 e anexo B.
