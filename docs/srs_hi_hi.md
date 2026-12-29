# Especificação da função HI-HI (SRS)

> Exercício de estudo. Nada aqui certifica nem reivindica SIL para uma planta real.

**Testar a cada 3 meses não basta sozinho. Para chegar à PFDavg de 1,4·10⁻³ que a LOPA pede, a proposta também duplica a lógica, acrescenta o desarme das bombas e separa a medição do controle. Com isso, a PFDavg fica em 7,0·10⁻⁴.**

A [LOPA](lopa_hi_hi.md) disse quanto a função pode falhar. A [verificação de SIL](verificacao_sil.md) disse quanto ela falha. A SRS (*safety requirements specification*) junta as duas e diz **o que construir e como provar que funciona**. Quem projeta, testa e opera trabalha a partir dela.

O que está marcado como **proposto** ainda não existe no código do AEGIS.

## 1. A função em uma frase

Quando 2 de 3 transmissores de nível indicarem 80 % ou mais, **parar a água de alimentação** antes que o nível real chegue a 100 %.

| Item | Requisito | Situação |
|---|---|---|
| Perigo | Transbordamento do gerador de vapor | [LOPA](lopa_hi_hi.md) |
| Demanda | 0,13 por ano (baixa demanda) | LOPA |
| Integridade | **SIL 2 e PFDavg ≤ 1,4·10⁻³** | LOPA |
| Estado seguro | Água de alimentação parada; o rearme é manual | No código |
| Disparo | Nível ≥ 80 % em 2 de 3 canais | No código |
| Trip da turbina | Continua no HI-HI, mas não conta na PFDavg | No código |

A especificação traz o SIL **e** a PFD porque a faixa de SIL 2 cobre um fator de 10: a função de hoje está na faixa e mesmo assim não cumpre o alvo.

## 2. Por que 3 meses não bastam

Com tudo testado a cada 3 meses, a PFDavg cai de 5,5·10⁻³ para 1,3·10⁻³. A conta fecha, mas só no papel, por três motivos.

**O teste não revela tudo.** Sobram só 10 % de folga. Se o teste trimestral revelar 90 % das falhas, e a parada anual o resto, a PFDavg sobe para 1,7·10⁻³. Para cumprir o alvo, ele teria de revelar mais de 96 %.

**As válvulas não podem ser testadas com a usina operando.** Fechá-las corta a água do gerador de vapor. Nem o teste de curso parcial serve: a especificação padrão da NRC (o regulador nuclear dos EUA) para usinas Westinghouse diz que essas válvulas não devem ser testadas em potência, porque até um curso parcial aumenta o risco de fechamento, e testa o fechamento na volta da parada de recarga [1]. Com as válvulas testadas só na parada anual, a PFDavg vai a 2,4·10⁻³.

**Testar também tira a proteção do ar.** Com um controlador só, a função fica fora de serviço durante o teste dele. A folga dos 3 meses comporta 19 minutos por trimestre.

![O que falta para o teste trimestral bastar](../figs/fig9_plano_de_teste.png)

As linhas de baixo mostram a saída. A lógica duplicada resolve a maior parcela e permite testar um controlador enquanto o outro protege. O que sobra é a falha comum das duas válvulas, que são iguais. Por isso o terceiro item é um caminho **diferente** para parar a água: desligar as bombas. Usinas Westinghouse fazem o mesmo: no nível muito alto, fecham as válvulas e desarmam as bombas [2].

## 3. Arquitetura

| Parte | Hoje | Exigido | Situação |
|---|---|---|---|
| Transmissores da proteção | 3, em 2oo3, também usados pelo controle | 3, em 2oo3, **exclusivos da proteção** | Proposto |
| Medição do controle | A mesma da proteção | Transmissores próprios | Proposto |
| Lógica | 1 controlador (1oo1) | 2 controladores, basta um (**1oo2**) | Proposto |
| Válvulas de isolamento | 2 em série, basta uma (1oo2) | Igual | Premissa do cálculo |
| Bombas de alimentação | Sem ação do HI-HI | Desarme das duas bombas | Proposto |

A PFDavg da proposta:

| Parte | Teste | PFDavg |
|---|---|---:|
| Transmissores | a cada 3 meses, completo na parada anual | 5,7·10⁻⁴ |
| Lógica | a cada 3 meses, completo na parada anual | 0,4·10⁻⁴ |
| Válvulas e bombas | parada anual | 0,9·10⁻⁴ |
| **Total** | | **7,0·10⁻⁴** |

A conta dá metade do valor exigido. A folga é intencional: cobre dados piores que os usados (seção 7).

A PFDavg cairia na faixa de SIL 3. **Isso não torna a função SIL 3**: faltam tolerância a falhas, capacidade sistemática e tudo o que a conta não mede.

## 4. Separar as medições

Este é o requisito mais importante, porque **nenhuma PFDavg o substitui**. Se dois transmissores compartilhados lerem baixo, o controle enche o gerador e a proteção não vê. A LOPA estimou esse caminho em até 18 vezes o alvo.

1. Nenhum transmissor da proteção alimenta o controle ou o governor.
2. Tomadas de pressão, linhas de impulso, alimentação elétrica e entradas da lógica são separadas entre controle e proteção.
3. Os transmissores do controle e os da proteção não são calibrados na mesma campanha.
4. Um alarme avisa quando a medição do controle e a da proteção diferem mais de **5 %** (valor proposto). Ele não recebe crédito na PFDavg.
5. Falhas que enganem controle e proteção juntos: no máximo 1,9·10⁻⁴ por ano, que é o alvo dividido pela chance de dano.

A NRC segue o mesmo raciocínio: quando os canais de proteção servem também ao controle, pede quatro, em 2oo4; com canais dedicados, três bastam [2].

## 5. Tempo de resposta

O nível continua subindo depois do disparo, por isso o fechamento tem prazo.

| Etapa | Limite |
|---|---:|
| Votação válida até o comando | 1 s (no código) |
| Comando até as válvulas fechadas | **5 s** (proposto) |
| Erro total da leitura, para baixo | 2 % de nível (proposto) |

Com esses limites, a plena carga, o modelo chega a 97,8 % no pior caso com 20 % de excesso de água. É o maior excesso possível a plena carga, com a válvula de controle toda aberta. Para comparar, a especificação padrão da NRC usa 7 s para as válvulas [1].

> **Pendência aberta.** Com 30 % de excesso, o nível passa de 100 % (103,3 %). Isso é possível em carga parcial: a 70 % de carga, a válvula toda aberta dá 50 % de excesso, e nem fechar em 3 s resolve. O *shrink* esconde a água: o nível medido só sobe depois que ela já entrou. A LOPA considerou o HI-HI eficaz; **no modelo, isso só está demonstrado para excessos de até 20 %.** Os caminhos a estudar são um limite de abertura da válvula por carga ou um disparo por diferença entre água e vapor.

O critério de 100 % é o topo da faixa de medição, não o transbordamento. Ele é conservador, mas a folga até a linha de vapor não está no modelo.

## 6. Comportamento em falha, bypass e rearme

| Situação | Requisito (proposto, salvo indicação) |
|---|---|
| Perda de energia ou de ar | As válvulas fecham (desenergiza para atuar) |
| Transmissor com falha detectada | O canal vai para a posição de trip; bastam 1 de 2 dos outros |
| Um controlador com falha detectada | O outro mantém a função; alarme na sala de controle |
| Prazo de reparo | 24 h; depois disso, levar a planta ao estado seguro |
| Bypass | Um canal ou um controlador por vez, com chave, alarme e registro; nunca os dois controladores |
| Acionamento manual | Botão que atua nas válvulas e nas bombas sem passar pela lógica |
| Rearme | Manual, com trava (no código), e só com o nível abaixo de 78 % |
| Disparo indevido | No máximo 1 em 10 anos; **não calculado**, faltam dados de falha segura |
| Vazamento com a válvula fechada | Até 1 % da vazão nominal. No modelo, depois do trip ainda sai 5 % em vapor, então 1 % não enche o gerador |

Hoje o rearme no código não confere o nível: `manual_reset()` limpa o trip em qualquer condição.

## 7. O proof test

O passo a passo está no [procedimento de proof test](proof_test_hi_hi.md). A SRS fixa o que ele precisa garantir:

| Teste | Intervalo | O que precisa revelar |
|---|---|---|
| Transmissores e lógica, em operação | 3 meses | **90 %** das falhas perigosas ocultas |
| Função completa, na parada | 12 meses | Todo o resto, inclusive vazamento e tempo de fechamento |

O que acontece se isso não for cumprido (máximo exigido: 1,4·10⁻³):

| Mudança na proposta | PFDavg | Atende? |
|---|---:|---|
| **Proposta** | 7,0·10⁻⁴ | Sim |
| Teste trimestral revela só 60 % | 1,2·10⁻³ | Sim |
| Sem teste trimestral | 2,2·10⁻³ | **Não** |
| Parada a cada 18 meses | 8,5·10⁻⁴ | Sim |
| Falha comum entre válvulas e bombas de 10 %, e não 2 % | 1,1·10⁻³ | Sim |
| Dados de falha conservadores | 1,3·10⁻³ | Sim |
| Dados conservadores e parada a cada 18 meses | 1,5·10⁻³ | **Não** |
| Lógica simples (1oo1) | 1,5·10⁻³ | **Não** |
| 2 % das falhas nunca reveladas em 15 anos | 1,3·10⁻³ | Sim |
| 5 % das falhas nunca reveladas em 15 anos | 2,3·10⁻³ | **Não** |

A última linha é a lição do proof test: **uma falha que nenhum teste procura pesa mais que qualquer intervalo.** Por isso o teste da parada precisa ser completo.

## 8. O que falta

- **Implementar.** Medição separada, lógica duplicada, desarme das bombas e bypass não estão no código.
- **Carga parcial.** É a pendência da seção 5.
- **Acesso aos transmissores.** Os 90 % supõem que se possa testar o transmissor com a usina operando. Na especificação padrão da NRC, os canais são comparados a cada 12 h, testados eletronicamente a cada 184 dias, e calibrados a cada 18 meses [3]. Se só a parte eletrônica for testada em operação, a cobertura cai, e a conta precisa ser refeita. O mínimo que ainda atende é 43 %, ou 84 % com dados conservadores.
- **Capacidade sistemática.** O código não foi desenvolvido segundo a IEC 61508-3.
- **Valores propostos.** Os números marcados como propostos são escolhas deste exercício. Numa planta, vêm do projeto e dos fabricantes.
- **Bombas.** O cálculo supõe duas bombas elétricas, desligadas por disjuntor e relé (0,5·10⁻⁶ por hora cada, tabela A.2.1 de [4]). A falha comum de 2 % com as válvulas é premissa, inspirada no valor de [4] para lógicas de sistemas diferentes.

## Onde está cada item da norma

A IEC 61511-1 lista o conteúdo da SRS na cláusula 10.3. A lista foi lida por meio da NOG 070 [4, tabela E.1], não da norma original.

| Item da norma | Aqui |
|---|---|
| Função, estado seguro, demanda, SIL (a, d, f, j) | Seção 1 |
| Causa comum (c) | Seções 2 e 4 |
| Proof test (g, h) | Seção 7 e [procedimento](proof_test_hi_hi.md) |
| Tempo de resposta (i) | Seção 5 |
| Medições, disparo e saídas (k, l, m) | Seções 1, 3 e 6 |
| Manual, energia, rearme, disparo indevido (n, o, p, q) | Seção 6 |
| Falhas, bypass, reparo (r, w, x, y) | Seção 6 |
| Interfaces com outros sistemas (t) | Seção 4 |
| Lista de instrumentos, partida, modos de operação, software, ambiente e acidente maior (b, e, s, u, v, z, aa, bb, cc) | **Não cobertos** |

## Reproduzir

```bash
python scripts/srs_hi_hi.py            # tabelas e figura
pytest -q tests/test_proof_test.py     # inclui os requisitos desta SRS
```

A conta de testes combinados repete os resultados de `aegis/sil.py` nos casos em que os dois se aplicam.

## Fontes

1. TSTF-491, rev. 2, [Removal of Main Steam and Main Feedwater Valve Isolation Times](https://www.nrc.gov/docs/ML0615/ML061500078.pdf), 2006. Reproduz a base do requisito SR 3.7.3.1 da NUREG-1431.
2. NRC, NUREG-1431, [bases da seção 3.3.2](https://www.nrc.gov/docs/ML0721/ML072120168.pdf), rev. 3, p. B 3.3.2-35 e 36. A ação do nível muito alto (P-14) também está no [Westinghouse Technology Systems Manual, seção 12.2](https://www.nrc.gov/docs/ML1122/ML11223A301.pdf).
3. NRC, NUREG-1431, [seção 3.3.2](https://www.nrc.gov/docs/ML1023/ML102300357.pdf), rev. 3: requisitos SR 3.3.2.1, 3.3.2.5 e 3.3.2.9.
4. Offshore Norge, [Diretriz 070, revisão 6 (out/2023)](https://www.offshorenorge.no/contentassets/adc7e1512f90400cb7fe9f314600bed6/070---recommended-guidelines-for-the-application-of-iec-61508-and-iec-61511-rev.-06.pdf), seção 7.7, tabelas A.2.1, A.2.9 e E.1.
