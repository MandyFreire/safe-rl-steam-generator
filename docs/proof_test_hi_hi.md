# Procedimento de proof test da função HI-HI

> Exercício de estudo, escrito para a arquitetura **proposta** na [especificação](srs_hi_hi.md). Não é um procedimento para uma planta real.

**O proof test não serve para mostrar que a função funciona. Serve para procurar as falhas que ninguém veria até o dia em que ela fosse necessária.** Por isso cada passo diz qual falha procura.

São dois testes que se completam:

| | PT-1, em operação | PT-2, na parada |
|---|---|---|
| Intervalo | 3 meses | 12 meses |
| Cobre | Transmissores, lógica e saídas, até o comando | Tudo, do nível às válvulas fechadas e bombas paradas |
| Precisa revelar | 90 % das falhas ocultas da parte testada | O resto |
| Válvulas e bombas | **Não se movem** | Curso completo, tempo e vazamento |

## Regras para os dois testes

1. **Registrar antes de ajustar.** O valor encontrado (*as found*) mostra se a função teria atuado. Quem ajusta primeiro apaga a falha que o teste deveria revelar.
2. **Um canal por vez, em meses diferentes.** Canal A no mês 1, B no mês 2, C no mês 3. Um erro de calibração repetido nos três no mesmo dia é a falha comum que a [LOPA](lopa_hi_hi.md) mostrou.
3. **Outra pessoa confere.** Quem calibrou um canal não calibra o seguinte. Uma segunda pessoa confere a volta ao serviço.
4. **O canal em teste fica na posição de trip.** Os outros dois continuam protegendo, e basta um deles. A exceção é o passo 4 do PT-1: por alguns minutos o canal sai do trip, e os outros dois precisam concordar.
5. **Falhou, para.** Reparar em até 24 h, repetir o teste e verificar os outros canais para a mesma causa.

## PT-1: em operação, a cada 3 meses

**Antes:** nível estável entre 45 e 55 %, nenhum outro canal ou controlador fora de serviço, sala de controle avisada.

### Transmissor (um canal por mês)

| # | Passo | Aceito se | Falha que procura |
|---|---|---|---|
| 1 | Comparar o canal com os outros dois e com a medição do controle | Diferença ≤ 2 % entre canais da proteção e ≤ 5 % para o controle | Deriva |
| 2 | Pôr o canal em trip e conferir o alarme | Voto e alarme aparecem | Votação ou alarme inoperante |
| 3 | Isolar o transmissor e aplicar pressão equivalente a 0, 25, 50, 75 e 100 %, subindo e descendo. **Anotar antes de ajustar** | Erro ≤ 1 % em todos os pontos | Calibração errada, sinal travado |
| 4 | Tirar o canal da posição de trip, sem devolver o transmissor ao processo. Subir a pressão devagar até o canal votar | Vota entre 79 e 81 % | Limite de disparo errado |
| 5 | Abrir as linhas de impulso e observar a resposta | A leitura volta em segundos ao valor dos outros canais | Linha entupida ou válvula deixada fechada |
| 6 | Segunda pessoa confere válvulas do manifold, limite de disparo e bypass removido | Tudo na posição normal | Erro deixado pelo próprio teste |

Os transmissores de vazão de água e de vapor, usados no disparo por inventário, passam pelos mesmos passos, com duas diferenças. No passo 1, a carga estável permite comparar também água com vapor: a diferença deve ficar em até 10 % da vazão nominal. No passo 4, o canal vota quando o inventário previsto chega a 85 %, e não quando a vazão chega a um valor fixo.

O passo 5 é fácil de esquecer: um transmissor bem calibrado com a linha fechada passa nos passos 3 e 4 e não mede nada.

### Lógica (um controlador por vez, a cada 3 meses)

| # | Passo | Aceito se | Falha que procura |
|---|---|---|---|
| 7 | Confirmar que o outro controlador está em serviço e pôr este em teste, com as saídas bloqueadas | Bloqueio alarmado | Teste sem proteção |
| 8 | Simular cada par de canais acima de 80 %: AB, AC e BC | Comando nos três casos | Votação errada, entrada morta |
| 8a | Com o nível em 50 %, simular em cada par de canais água em 120 % e vapor em 40 % da vazão nominal | Comando nos três casos | Disparo por inventário inoperante |
| 8b | Simular o LO-LO e depois, em cada par de canais, 75 % e 30 % de nível | A água auxiliar isola nos três casos e **reabre** nos três | Isolamento inoperante ou que não reabre |
| 8c | Com o nível em 50 %, simular em cada par de canais água em 0 e vapor em 100 % da vazão nominal | O reator desliga e a água auxiliar abre nos três casos | [Disparo por inventário baixo](falta_de_agua.md) inoperante |
| 9 | Simular cada canal sozinho: A, B e C | Nenhum comando | Votação que virou 1oo3 |
| 10 | Medir o tempo entre o voto e o comando | 1,0 s, com tolerância de 0,2 s | Atraso, ciclo lento |
| 11 | Baixar os sinais para 50 % | O comando **continua** até o rearme manual | Trava inoperante |
| 12 | Medir o sinal em cada saída, sem mover válvulas nem bombas | A saída muda de estado | Saída colada |
| 13 | Rearmar, retirar o bloqueio e conferir a versão do programa | Bloqueio removido, versão aprovada | Bloqueio esquecido, programa trocado |

## PT-2: função completa, na parada anual

| # | Passo | Aceito se | Falha que procura |
|---|---|---|---|
| 1 | Repetir os passos do PT-1 nos três canais e nos dois controladores | Critérios do PT-1 | As mesmas, sem depender do escalonamento |
| 2 | Calibrar os transmissores em bancada ou com padrão rastreável. Inspecionar tomadas e linhas de impulso | Erro ≤ 1 % | O que o PT-1 não vê: linha parcialmente entupida, desgaste do sensor |
| 3 | **Teste de ponta a ponta:** pressurizar dois transmissores até o disparo, com as válvulas abertas e as bombas prontas para desarmar | Válvulas fecham, bombas desarmam, turbina recebe o trip | Falha nas emendas entre um teste parcial e outro |
| 4 | Medir o fechamento de cada válvula | ≤ 5 s | Atuador fraco, atrito |
| 5 | Repetir com **só** o solenoide da válvula 1 e depois **só** o da válvula 2 | Cada válvula fecha sozinha | Falha escondida pela redundância |
| 6 | Repetir com **só** o controlador 1 e depois **só** o 2 | Cada um aciona tudo | Idem |
| 7 | Cortar a energia e, depois, o ar de cada válvula | A válvula fecha | Mola quebrada, falha que não é segura |
| 8 | Medir o vazamento com cada válvula fechada | ≤ 1 % da vazão nominal | Sede gasta |
| 9 | Desarmar cada bomba por seu próprio disjuntor | A bomba para | Disjuntor ou relé colado |
| 10 | Usar o botão manual | Válvulas fecham e bombas desarmam sem a lógica | Fiação do acionamento manual |
| 10a | Fechar e **reabrir** as válvulas da água auxiliar e percorrer o curso do regulador | Fecham, reabrem e param onde foi pedido | Válvula que emperra em qualquer posição |
| 11 | Rearmar, retirar bypasses e conferir as posições, com segunda pessoa | Tudo normal | Erro deixado pelo teste |

Os passos 5 e 6 existem porque **o teste de ponta a ponta esconde falhas**. Com duas válvulas em série, a água para mesmo que uma esteja emperrada. O teste passa, e a redundância já não existe.

O passo 8 também não é detalhe. A NOG 070 atribui a vazamento cerca de 15 % das falhas perigosas desse tipo de válvula [1]. Sem ele, o teste da parada não revela essa parte.

## Folha de registro

| Campo | Valor |
|---|---|
| Teste e canal ou controlador | |
| Data, hora de início e de fim | |
| Executou / conferiu | |
| Padrão usado e validade da calibração | |
| Valor **encontrado** em cada ponto | |
| Valor **deixado** em cada ponto | |
| Limite de disparo encontrado | |
| Tempo de resposta ou de fechamento | |
| A função teria atuado como encontrada? (sim / não) | |
| Falha: componente, modo, causa e como foi descoberta | |
| Tempo fora de serviço | |
| Bypasses removidos (assinatura das duas pessoas) | |

## O que fazer com os resultados

- **Comparar com o cálculo.** A PFDavg supõe 1,9 falha oculta por milhão de horas em cada transmissor. Com três, isso é cerca de uma falha a cada 20 anos. Duas falhas em poucos anos já pedem revisão da taxa e do intervalo.
- **Duas falhas iguais em canais diferentes** contam como possível causa comum e exigem investigação antes do próximo teste.
- **Um disparo real pode valer como teste** só dos componentes que comprovadamente atuaram, se ocorrer na segunda metade do intervalo e se gerar o mesmo registro [1].
- **Teste atrasado** conta como intervalo maior. Refazer a conta antes de aceitar o atraso.

## O que já é testado no código

Parte dos passos 8 a 11 tem equivalente em `tests/test_protection.py`. No HI-HI de nível, ele verifica um dos três pares de canais. No de inventário, `tests/test_carga_parcial.py` verifica os três pares, cada canal sozinho, o tempo de 1 s e a perda de sinal. No nível, o canal sozinho, o tempo de 1 s e a trava são verificados no LO-LO, que usa a mesma lógica. É teste de software: não substitui o proof test, porque não vê sensor, fiação, saída nem válvula.

## Fonte

1. Offshore Norge, [Diretriz 070, revisão 6 (out/2023)](https://www.offshorenorge.no/contentassets/adc7e1512f90400cb7fe9f314600bed6/070---recommended-guidelines-for-the-application-of-iec-61508-and-iec-61511-rev.-06.pdf): vazamento, tabela A.2.1; disparo como teste, seção 10.4.1; registro da condição encontrada, seção 10.6.1; conteúdo e sobreposição dos testes, seção F.4.

As tolerâncias (1 %, 2 %, 5 %, 0,2 s) e o vazamento são valores propostos neste exercício, coerentes com a [especificação](srs_hi_hi.md).
