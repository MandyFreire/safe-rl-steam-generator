# A proteção em carga parcial

> Exercício de estudo. Nada aqui certifica nem reivindica SIL para uma planta real.

**O HI-HI de nível agia tarde demais em carga parcial. Um segundo disparo, que estima a água escondida, corrige isso no modelo: com a válvula toda aberta, de 5 % a 100 % de carga, a água chega no máximo a 88 %. O custo é que esse caminho depende de mais transmissores, e a PFDavg dele ainda não atinge o que a [LOPA](lopa_hi_hi.md) pede.**

## 1. O problema: o nível conta a história atrasado

A válvula de água pode abrir até 120 % da vazão nominal. A plena carga, saem 100 % em vapor e sobram 20 %. A 40 % de carga, sobram 80 %.

Enquanto entra água demais, as bolhas de vapor encolhem e o nível medido fica **abaixo** do que a água acumulada indicaria. É o *shrink*. No modelo, depois do transitório:

> nível escondido = 90 × excesso de água

| Excesso | Nível escondido | Onde a água para se o disparo for a 80 % |
|---:|---:|---:|
| 10 % | 9 % | perto de 89 % |
| 20 % | 18 % | perto de 98 % |
| 80 % | 72 % | muito acima de 100 % |

A tabela é uma aproximação: não conta o tempo de fechamento nem o atraso do *shrink*.

Baixar o limite de 80 % não resolve. Com 80 % de excesso, no instante certo de fechar as válvulas o nível medido ainda está em 48 %, **abaixo do valor normal de 50 %**. Nenhum limite de nível separa essa situação da operação comum.

## 2. A correção: medir o que o nível esconde

O excesso de água é mensurável: é a vazão de água menos a vazão de vapor. Com ele, cada canal da proteção calcula o **inventário previsto**, o nível que vai restar depois de fechar as válvulas:

> inventário previsto = nível medido + água escondida + água que ainda vai entrar

| Parcela | Conta | Por quê |
|---|---|---|
| Água escondida | 90 × excesso, filtrado em 12 s | O *shrink* leva esse tempo para se formar |
| Água que ainda vai entrar | 5 × 3,5 s × excesso | 1 s de resposta da lógica, mais 5 s de fechamento em rampa, que valem 2,5 s de vazão cheia |

Se 2 de 3 canais passarem de **85 %** por 1 s, a proteção faz o mesmo que no HI-HI de nível: desarma a turbina e isola a água.

Três decisões de projeto:

- **Os dois disparos são somados, não trocados.** O HI-HI de nível continua igual e não depende das vazões. Uma vazão errada nunca o desliga.
- **Sinal perdido põe o canal em trip.** Os outros dois continuam votando, e basta um deles.
- **O rearme não apaga a água escondida.** Se a água acumulada ainda estiver lá, a proteção volta a disparar.

A outra saída estudada era limitar a abertura da válvula conforme a carga. Ela não protege contra a própria válvula emperrada aberta, que é uma das causas do evento.

## 3. O resultado no modelo

![Disparo por inventário em carga parcial](../figs/fig10_carga_parcial.png)

Válvula toda aberta, leitura de nível 2 % baixa e fechamento em 5 s:

| Carga | Só HI-HI de nível | Com inventário | Quando dispara |
|---:|---:|---:|---|
| 5 % | nunca dispara | 88,4 % | 14 s |
| 40 % | 150 % (limite do modelo) | 86,1 % | 15 s, antes 32 s |
| 70 % | 129,8 % | 85,3 % | 18 s, antes 36 s |
| 100 % | 101,8 % | 85,3 % | 38 s, antes 55 s |

O número é o maior entre o nível e a água acumulada. É mais rigoroso que o critério da [SRS](srs_hi_hi.md), que olha só o nível e dá 97,8 % a plena carga com o disparo por nível.

**Por que 85 %.** Em manobras sem defeito, o inventário previsto chega a 56 % na carga normal, 68 % na rejeição de 100 para 45 % em 25 s e 75 % na queda de 100 para 50 % em 1 s. Nenhuma dispara, e sobram 10 pontos. Com 90 %, a proteção passaria de 100 % se as vazões errassem 10 % ou se o *shrink* fosse mais forte que o previsto.

### Até onde a correção vai

Um fator por vez, na pior carga:

| Situação | Pior caso | Segura? |
|---|---:|---|
| Válvulas fecham em 7 s, e não em 5 s | 92,7 % | Sim |
| Vazões erram 5 % da nominal, somadas | 92,4 % | Sim |
| Vazões erram 10 %, somadas | 96,0 % | Sim |
| Vazões erram 15 %, somadas | 101,4 % | **Não** |
| *Shrink* 22 % mais forte | 94,7 % | Sim |
| *Shrink* 33 % mais rápido | 98,0 % | Sim, com pouca folga |

Fatores somados não foram ensaiados e podem passar do limite. Os 10 % de erro nas vazões viraram requisito na SRS.

## 4. O que muda na PFDavg

No HI-HI de nível, um canal é um transmissor. No de inventário, são **três em série**: nível, água e vapor. Se um falhar sem aviso, o canal não serve.

| PFDavg (exigida: 1,4·10⁻³) | Disparo por nível | Disparo por inventário |
|---|---:|---:|
| Hoje, teste anual | 5,5·10⁻³ | **1,0·10⁻²**, faixa de SIL 1 |
| Proposta da SRS, teste a cada 3 meses | 7,0·10⁻⁴ | **1,7·10⁻³** |
| Idem, a cada 2 meses | 5,6·10⁻⁴ | 1,3·10⁻³ |
| Idem, a cada mês | 4,1·10⁻⁴ | 8,9·10⁻⁴ |

Isto não piora o que existia: em carga parcial e com a válvula toda aberta, a proteção anterior sempre deixava a água passar de 100 %. Mas o disparo novo **ainda não cumpre a LOPA**, nem com a arquitetura proposta. As saídas:

1. Testar transmissores e lógica a cada 2 meses.
2. Usar transmissores de vazão que falhem menos ou de tipos diferentes.
3. Mostrar que parte das demandas vem a plena carga. Com o teste trimestral, o conjunto atende se até 76 % vierem em carga parcial. Não temos dado sobre isso, por isso a conta supõe 100 %.

A taxa do transmissor de vazão é 1,4 falha perigosa oculta por milhão de horas (NOG 070 rev. 6, tabela A.2.1). A diretriz não traz a falha comum desse transmissor. Usamos 10 %, igual ao de nível.

## 5. O que continua em aberto

- **Medir vazão em carga baixa é difícil.** Um medidor por pressão diferencial tem sinal proporcional ao quadrado da vazão: a 10 % da vazão, sobra 1 % do sinal. Os 10 % de erro admitidos precisam ser confirmados com um instrumento real.
- **Transmissores de nível comuns ao controle.** O disparo novo também lê o nível. Se dois transmissores derivarem juntos, ele não vê. A solução continua a ser [separar as medições](srs_hi_hi.md#4-separar-as-medições).
- **O modelo está dentro da proteção.** As constantes 90, 12 s e 5 são da planta simulada. Numa usina, viriam de ensaio, e a mudança delas passaria a exigir controle de alterações.
- **Disparo indevido.** Mais transmissores dão mais chances de parar a usina sem motivo. Isso não foi calculado.
- **Partida.** Os ensaios partem de um regime estável, a 50 % de nível. Partida e parada não foram ensaiadas.

## Efeito no resto do projeto

O disparo novo está ativo em todos os cenários. A linha de base e o agente com governor não mudam. O agente **sozinho**, na rejeição severa, agora é parado antes: o desvio máximo cai de 55,4 para 33,4 %. O primeiro pico, que chegava a 105 %, agora fica em 72 %.

Os 83 % que aparecem no fim desse ensaio têm outra origem, descrita abaixo.

### Um problema vizinho: a água auxiliar

Depois do desligamento, o nível cai, o LO-LO aciona a água auxiliar (AFW) e ela passa a encher o gerador: entram 9 % e saem 5 % em vapor. O isolamento do HI-HI fecha a água principal, **não a auxiliar**, e o nível volta a subir sem parar. Já era assim antes desta mudança. Numa usina, regular essa vazão cabe ao operador ou a um controle próprio; aqui nada faz isso. Fica como pendência.

## Reproduzir

```bash
python scripts/carga_parcial.py            # tabelas e figura
pytest -q tests/test_carga_parcial.py
```

`aegis.run(..., disparo_inventario=False)` repete o comportamento anterior.
