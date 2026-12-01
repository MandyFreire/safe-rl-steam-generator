# AEGIS-SG: nota de projeto

Documento de apoio ao [README](../README.md): a pergunta, as decisões de arquitetura, o roteiro e os riscos.

## 1. A pergunta

A pergunta comum, "IA pode ser SIL 3?", é a errada. Não se demonstra capacidade sistemática de um objeto cujo
comportamento fora da distribuição de treino é desconhecido por construção. A pergunta útil é:

> **Onde a IA pode ficar, para que a planta fique melhor sem que o argumento de segurança fique pior?**

## 2. Arquitetura em três camadas

1. **Controle** (não relacionada à segurança): aqui a IA pode ficar. RL ou MPC.
2. **Garantia em tempo de execução**: envelope, previsão de curto horizonte e reversão para um controlador
   comprovado (arquitetura Simplex, Sha 2001). Determinística, sem IA.
3. **Proteção** (RPS/ESFAS): bistáveis, votação 2oo3, latch, tempo de resposta. **Nunca** contém IA.

A camada 2 age **antes** do limite de segurança, para que a camada 3 nunca precise agir:
**um trip é um sucesso da proteção e um fracasso do controle.**

Uma condição que a arquitetura exige e que hoje não está atendida: na Simplex, o controlador de reserva precisa ser
seguro em toda a região de operação. Ver "Limitações conhecidas" no README.

## 3. A planta, e por que ela é difícil de propósito

Nível *narrow-range* de gerador de vapor, com **shrink & swell**: abrir a válvula de água de alimentação faz o nível
**cair** antes de subir. A planta é de fase não-mínima, com zero em `s = +1/6 s⁻¹`. Isso:

- quebra sintonia por tentativa e erro;
- engana políticas de horizonte curto, que aprendem a correlação invertida ("nível caindo, fechar a válvula");
- é uma causa clássica de trip espúrio em plantas reais.

A condição `K_sw > K_m · τ_sw` está codificada e coberta por teste. Se ela cair, o modelo vira uma planta trivial e o
projeto perde o objeto.

## 4. Decisões de projeto

| Decisão | Por quê |
|---|---|
| Agente proxy antes do RL | isola a pergunta de arquitetura do custo de treino; o proxy reproduz o modo de falha que interessa |
| Horizonte de previsão de 45 s | curto demais enxerga só a resposta inversa; longo demais veta o tempo todo. Varredura em `aegis/governor.py` |
| *Lockout* após 3 vetos | política que precisa ser contida repetidamente é tratada como degradada até reavaliação humana |
| Mediana dos 3 transmissores no controle | a média deixa um transmissor em deriva enganar o controle, mesmo com a proteção 2oo3 intacta |
| Proteção testada como SIF | cada função de trip tem caso de teste com critério escrito antes (`tests/test_protection.py`) |

## 5. Roteiro

| Etapa | Entrega | Critério de pronto |
|---|---|---|
| 0 | Observador de estados e reserva robusta à variação da planta | governor usa só nível e vazões; zero trips na campanha de variação de `K_sw` e `τ_sw` |
| 1 | Campanha de ensaios | matriz cenário × semente por script; métricas de segurança separadas das de desempenho |
| 2 | MPC com restrição rígida no envelope | MPC melhora o IAE sem reduzir a margem mínima; vira o teto de referência |
| 3 | RL (SAC/PPO) treinado com o governor no laço | política supera a linha de base em pelo menos 2 cenários, com zero trips na avaliação |
| 4 | Robustez a falhas | falha de sensor, atuador travado, deriva de modelo; número de vetos como indicador de saúde da política |
| 5 | OPC UA e painel | processo e diagnóstico expostos; página com trajetórias, métricas e eventos do governor |
| 6 | Caso de segurança | alocação de funções por camada, independência, modos de falha e o que não é reivindicado |

## 6. Riscos

| Risco | Mitigação |
|---|---|
| Treino de RL consumir o projeto | o resultado de arquitetura se sustenta sem RL; MPC é alternativa legítima |
| Virar "mais um RL em simulador" | a diferenciação é a camada de segurança e os testes, não o agente |
| Afirmar demais sobre normas | falar em arquitetura *compatível com* princípios, nunca em conformidade |
| Perfeccionismo no modelo | modelo de ordem reduzida declarado como tal; fidelidade não é o entregável |

## 7. Referências

- IEC 61508 / IEC 61511: segurança funcional, SIL, independência de camadas.
- ISO/IEC TR 5469:2024, *Artificial intelligence — Functional safety and AI systems*.
- IEC 61513: I&C de segurança em instalações nucleares; defesa em profundidade.
- Sha, L. (2001). *Using simplicity to control complexity*. IEEE Software, 18(4), 20–28.
