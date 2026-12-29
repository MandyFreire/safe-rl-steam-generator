# AEGIS-SG: IA no controle, engenharia na segurança

**Um controlador não verificado controla o nível de um gerador de vapor. Uma
camada determinística vigia cada comando e devolve o controle a um controlador
comprovado antes que a planta chegue perto do desligamento.**

> **Estado atual:** o controlador não verificado ainda é um *proxy* escrito à mão
> que imita o modo de falha típico de uma política aprendida (veja
> `aegis/controllers.py::MisguidedAgent`). O treino de um agente de RL de verdade,
> com o governor no laço, é a próxima etapa. O ambiente para isso já existe
> (`aegis/env.py`).

> **In English:** A non-verified controller (today a hand-written proxy for a
> learned policy; RL training is the next step) controls steam-generator level on a
> non-minimum-phase plant, while a deterministic runtime-assurance layer
> (safety envelope + short-horizon prediction + Simplex reversion) keeps it
> away from the protection setpoints. The protection layer itself (RPS/ESFAS,
> 2oo3 voting, latching) contains no AI and is validated by test, in the shape
> of a safety-instrumented-function argument. The question is not whether AI
> can be SIL-rated; it is *where AI may sit* so the plant gets better without
> the safety case getting worse.

Projeto de conceito na fronteira entre controle avançado, aprendizado de
máquina e segurança funcional (IEC 61508 / IEC 61511 / ISO-IEC TR 5469).

---

## A pergunta

Aprendizado por reforço pode superar controladores clássicos em desempenho em
vários problemas de controle. Mas nenhuma autoridade certificadora vai aceitar uma rede neural dentro de
uma função instrumentada de segurança, e está certa: não se demonstra
capacidade sistemática de um objeto cujo comportamento fora da
distribuição de treino é, por construção, desconhecido.

A pergunta não é *"IA pode ser SIL 3?"*. É:

> **Onde a IA pode ficar, para que a planta fique melhor sem que o
> argumento de segurança fique pior?**

## A tese

Três camadas, projetadas para serem independentes. A medição de nível ainda é
comum a todas, e a [LOPA](docs/lopa_hi_hi.md) mostra o que isso custa:

```
                       demanda de carga
                              │
   ┌──────────────────────────▼──────────────────────────┐
   │  CAMADA 1 · CONTROLE            (não relacionada à segurança)
   │  agente de RL / MPC · otimiza desempenho             │
   └──────────────────────────┬──────────────────────────┘
                              │ ação candidata
   ┌──────────────────────────▼──────────────────────────┐
   │  CAMADA 2 · GARANTIA EM TEMPO DE EXECUÇÃO           │
   │  envelope + previsão de 45 s + reversão (Simplex)   │
   │  determinística · sem IA · simples de testar        │
   └──────────────────────────┬──────────────────────────┘
                              │ ação aplicada
   ┌──────────────────────────▼──────────────────────────┐
   │  PLANTA · gerador de vapor (fase não-mínima)         │
   └──────────────────────────┬──────────────────────────┘
                              │ 3 transmissores redundantes
   ┌──────────────────────────▼──────────────────────────┐
   │  CAMADA 3 · PROTEÇÃO · RPS / ESFAS                  │
   │  bistáveis + votação 2oo3 + latch · NUNCA contém IA │
   └─────────────────────────────────────────────────────┘
```

A camada 2 age **antes** do limite de segurança, para que a camada 3 nunca
precise agir. As duas coisas que este projeto insiste em separar:

| | Camada 2 (governor) | Camada 3 (ESFAS) |
|---|---|---|
| quando age | antes da violação | depois |
| o que preserva | disponibilidade | integridade |
| se agir | você perdeu desempenho | você perdeu a planta |

**Um trip é um sucesso da proteção e um fracasso do controle.**

## A planta

Nível *narrow-range* de um gerador de vapor, com **shrink & swell**: abrir a
válvula de água de alimentação faz o nível **cair** antes de subir. A planta
é de fase não-mínima (zero em `s = +1/6 s⁻¹`), e é justamente por isso
que ela é interessante:

- quebra sintonia por tentativa e erro;
- quebra RL de horizonte curto, que aprende a correlação invertida;
- é uma das maiores causas de trip espúrio em plantas reais.

A condição está codificada e testada: `K_sw > K_m · τ_sw`
(`aegis/plant.py::zero_nao_minimo`). Se ela cair, o projeto perde o objeto.

## Resultados de hoje

Rejeição de carga severa (100 % → 45 % em 25 s):

| | linha de base | agente sozinho | **agente + governor** |
|---|---:|---:|---:|
| IAE [%·s] | 1564 | 8225 | **1219** |
| desvio máximo [%] | 14,4 | 31,6 | **8,4** |
| margem mínima ao trip [%] | 15,6 | −1,6 | **21,6** |
| trips | 0 | **1** | **0** |
| tempo sob o agente [%] | n/a | 100 | 95 |

Em carga normal, o agente e o controlador aprovado são **numericamente
idênticos** (IAE 824,97 nos dois). É esse o ponto: a política passa em
qualquer teste de aceitação e falha exatamente onde ninguém testou.

Com a camada de garantia, o agente perigoso deixa de causar trip. **O ganho de
desempenho sobre a linha de base vem do governor, não do agente:** rodando a
própria linha de base com o governor, o resultado é idêntico (IAE 1219, desvio
8,4 %, 2 vetos). O mérito medido aqui é da contenção, não da IA. Reproduza com
`python scripts/robustez_modelo.py`.

![arquitetura de medição](figs/fig3_sensores.png)

Um transmissor em deriva, três arquiteturas:

- **2oo3 + mediana:** o instrumento sobe 70 % e a planta nem percebe;
- **2oo3 + média:** a proteção resiste, mas o *controle* é enganado e o
  nível real desce até **1,8 % do setpoint de trip**;
- **canal único:** trip espúrio aos 442 s.

A votação protege contra o trip espúrio. Ela **não** protege contra a
agregação errada na camada de controle.

## Verificação de SIL da função HI-HI

Quanto a proteção pode falhar quando for chamada? Para o isolamento da água por
nível muito alto (transmissores 2oo3, lógica 1oo1, válvulas 1oo2), com dados
públicos de falha e teste anual, a PFDavg é **5,5·10⁻³**, na faixa de SIL 2.

![PFDavg contra o intervalo de proof test](figs/fig5_intervalo_teste.png)

O intervalo pode ir até 20 meses, mas só se o teste revelar todas as falhas. Com
cobertura de 80 %, a função sai da faixa em qualquer intervalo. É um exercício de
cálculo, não uma demonstração de SIL: [relatório](docs/verificacao_sil.md) e
[premissas e fontes](docs/sif_hi_hi.md).

## Qual SIL o risco pede (LOPA)

A análise de camadas de proteção pede **SIL 2, com PFDavg de até 1,4·10⁻³**. A
função atual está na faixa, mas não chega a esse valor. O achado principal é
outro: o controle e a proteção usam os mesmos transmissores. Se dois derivarem
juntos, o nível passa de 100 % sem alarme e sem trip, e nenhum SIL corrige isso.

![Dois transmissores em deriva](figs/fig8_causa_comum.png)

O raciocínio, passo a passo, está na [LOPA](docs/lopa_hi_hi.md).

## O que construir e como testar (SRS e proof test)

Estes números são do disparo por nível. Testar a cada 3 meses parece resolver, mas só se o teste revelar mais de 96 % das
falhas, inclusive nas válvulas, que não podem ser testadas com a usina operando. A
proposta duplica a lógica, desarma também as bombas e separa a medição do controle:
a PFDavg vai a **7,0·10⁻⁴**, metade do máximo exigido. Nada disso está implementado.

![O que falta para o teste trimestral bastar](figs/fig9_plano_de_teste.png)

Detalhes na [especificação da função](docs/srs_hi_hi.md) e no
[procedimento de proof test](docs/proof_test_hi_hi.md).

## A proteção em carga parcial

Com a usina em carga baixa, a válvula de água pode abrir muito além do vapor que
sai. O *shrink* segura o nível medido, e o HI-HI de nível só dispara quando a água
que vai transbordar já entrou. O segundo disparo estima essa água escondida pelas
vazões e age antes: no pior caso, de 5 % a 100 % de carga, a água chega a 88 %.

![Disparo por inventário em carga parcial](figs/fig10_carga_parcial.png)

O preço são seis transmissores a mais. A PFDavg desse caminho ainda não atinge o que
a LOPA pede. Conta, limites e saídas em [carga parcial](docs/carga_parcial.md).

## A água auxiliar depois do desligamento

Desligado o reator, a água auxiliar leva embora o calor que sobra. No modelo ela
nunca fechava, e o gerador passava de 100 % em cerca de 9 minutos. Agora a vazão
segue o nível. Se o regulador emperrar aberto, um isolamento fecha em 70 % e
**reabre sozinho** em 35 %, porque travar essa água fechada secaria o gerador.

![Água auxiliar antes e depois](figs/fig11_agua_auxiliar.png)

Dois transmissores presos no alto ainda secam o gerador. Limites e o que falta
calcular em [água auxiliar](docs/agua_auxiliar.md).

## Quando falta água, o nível mente

Se toda a água principal para a plena carga, as bolhas crescem e o nível medido
**sobe** enquanto o gerador esvazia. O disparo por nível baixo não acontecia. O
segundo disparo desconta as bolhas pelas vazões e desliga o reator em 5 s, com a
água ainda em 36 %. No pior caso ensaiado, ela para em 7 % da faixa de medição.

![Falta de água antes e depois](figs/fig12_falta_de_agua.png)

Se as vazões errarem 10 %, a água ainda passa do fundo da faixa, e uma queda
brusca de carga pode desligar o reator sem motivo. A explicação passo a passo está
em [falta de água](docs/falta_de_agua.md).

## LOPA e PFDavg da falta de água, passo a passo

Um guia de estudo que ensina as duas contas, com cada número marcado como fonte ou
premissa, e exercícios com resposta. O risco pede PFDavg de até **6,8·10⁻⁵** (faixa de
SIL 4), e a função atual tem **1,3·10⁻²** (faixa de SIL 1). Testar mais não resolve: só a
água auxiliar, com um trem, já passa do permitido em 64 vezes.

![Nenhuma melhoria sozinha chega ao alvo](figs/fig14_caminho_ate_o_alvo.png)

A saída é a das usinas reais, várias camadas independentes. Está tudo no
[guia](docs/lopa_falta_de_agua.md).

## Falta de água: do SIL 1 à faixa de SIL 3

O SIL 4 pedido pela LOPA ficou para depois. Por decisão de projeto, o risco aceito desta
função subiu de 10⁻⁵ para 10⁻⁴ por ano, o que pede SIL 3. Isso não a deixou mais segura, e
ela continuava 20 vezes acima do máximo. O que resolveu foi mudar o projeto: um segundo
disparo, diverso e independente, dois trens de água auxiliar e medições separadas. A PFDavg
foi de 1,35·10⁻² para **3,8·10⁻⁴**, contra um máximo de 6,8·10⁻⁴ (o histórico publicou 3,3·10⁻⁴;
a conta foi corrigida na etapa seguinte).

![Os casos testados](figs/fig15_casos_sil3.png)

Os onze casos, inclusive os que não atenderam, estão no
[histórico](docs/historico_sil_falta_de_agua.md). A arquitetura nova roda com
`run(..., dupla=True)`; os demais resultados deste README usam a original.

## Falta de água: de volta ao alvo original

Com o alvo de 10⁻⁵ por ano, que pede SIL 4, mais dez casos foram testados. O risco cabe no
alvo (5,8·10⁻⁶ por ano) com três trens de água auxiliar, *feed and bleed*, três tipos de
medição e teste mensal. **Isso não é uma função SIL 4:** a redução de risco foi repartida
entre camadas, e a função sozinha fica na faixa de SIL 3. O resultado só vale se a falha
comum entre os sistemas ficar abaixo de 3,3 %; os 2 % usados são premissa.

![Os casos com o alvo original](figs/fig17_casos_sil4.png)

O *feed and bleed* existe só na conta. Limites e fragilidades em
[de volta ao alvo original](docs/falta_de_agua_sil4.md).

## O que este projeto não reivindica

- **Não há IA treinada ainda.** O "agente" é um proxy determinístico do modo de
  falha de uma política aprendida.
- **Não é conformidade com norma.** A arquitetura segue princípios da IEC 61508,
  IEC 61511 e ISO/IEC TR 5469 (independência de camadas, proteção sem IA), mas
  nada aqui é certificado nem reivindica SIL.
- **O governor não é verificado formalmente.** Ele é simples e determinístico,
  mas o espaço de estados é contínuo: os testes cobrem cenários, não todos os casos.

## Limitações conhecidas

1. **A garantia só vale até onde o controlador de reserva aguenta.** Com a planta
   mais severa que o nominal (shrink & swell 22 % mais forte, ou 33 % mais rápido),
   a própria linha de base sozinha dá trip, e o governor também, mesmo usando o
   modelo certo. Ele só sabe devolver o controle à linha de base. Na arquitetura
   Simplex, a reserva precisa ser segura em toda a região de operação; aqui ela
   não é. Números em `python scripts/robustez_modelo.py`.
2. **O governor lê estados que não se medem.** A previsão usa o inventário e o
   estado de vazio da planta simulada. Numa planta real, só se medem nível e
   vazões; seria preciso um observador (ex.: filtro de Kalman) e uma margem para
   o erro de estimativa.
3. **Modelo de ordem reduzida.** Captura a resposta inversa e o integrador, não a
   física completa de um gerador de vapor.

## Rodar

```bash
pip install -r requirements.txt
python scripts/run_scenarios.py     # métricas + figuras em figs/
python scripts/robustez_modelo.py   # de onde vem o ganho e onde a garantia falha
python scripts/verificar_sil.py     # PFDavg da função HI-HI
python scripts/sensibilidade_sil.py # sensibilidade ao proof test
python scripts/lopa_hi_hi.py        # SIL que o risco pede
python scripts/srs_hi_hi.py         # plano de proof test e tempo de resposta
python scripts/carga_parcial.py     # disparo por inventário e seus limites
python scripts/agua_auxiliar.py     # água auxiliar: não encher e não secar
python scripts/falta_agua.py        # falta de água principal e disparos falsos
python scripts/lopa_falta_agua.py   # LOPA e PFDavg da falta de água
python scripts/falta_agua_sil3.py   # casos testados até a faixa de SIL 3
python scripts/falta_agua_sil4.py   # casos testados com o alvo original
pytest -q                           # validação da proteção e da PFDavg
```

## Estrutura

```
aegis/plant.py        modelo do gerador de vapor (shrink & swell)
aegis/sensors.py      transmissores redundantes de nível e vazão + modos de falha
aegis/protection.py   RPS/ESFAS: disparos por nível e inventário, AFW, 2oo3, latch
aegis/sil.py          PFDavg da função HI-HI (1oo1, 1oo2, 2oo3)
aegis/lopa.py         LOPA da função HI-HI
aegis/lopa_falta_agua.py  LOPA e PFDavg da falta de água
aegis/falta_agua_sil3.py  casos testados até a faixa de SIL 3
aegis/falta_agua_sil4.py  casos testados com o alvo original
aegis/protecao_dupla.py   dois disparos independentes e dois trens de AFW
aegis/proof_test.py   PFDavg com teste parcial, completo e segundo caminho
aegis/controllers.py  PID a três elementos (linha de base) + agente proxy
aegis/governor.py     envelope, previsão e reversão (arquitetura Simplex)
aegis/env.py          ambiente Gymnasium com o governor no laço (shielded RL)
aegis/simulator.py    laço de simulação e perfis de carga
scripts/              campanha de cenários, robustez e sensibilidade da PFDavg
tests/                a camada de proteção testada como uma SIF; PFDavg conferida
```

## Próximos passos

0. Observador de estados e controlador de reserva robusto à variação da planta
   (corrige as limitações 1 e 2).
1. MPC com restrições rígidas no envelope, como teto de desempenho.
2. SAC/PPO treinado **com** o governor no laço; veto entra na recompensa.
3. Campanha de ensaios: matriz de cenários × sementes; métricas de segurança
   reportadas separadamente das de desempenho.
4. Servidor OPC UA expondo processo e diagnóstico.
5. Caso de segurança: alocação de funções por camada, independência,
   modos de falha do modelo e o que *não* é reivindicado.

## Referências

- IEC 61508 / IEC 61511: segurança funcional; SIL, independência de camadas.
- ISO/IEC TR 5469:2024: *Artificial intelligence — Functional safety and AI systems*.
- IEC 61513: I&C de segurança em instalações nucleares; defesa em profundidade.
- Sha, L. (2001): *Using simplicity to control complexity* (arquitetura Simplex).

> Modelo de ordem reduzida, não vinculado a nenhuma planta específica.
> Fins de estudo e demonstração de arquitetura.
