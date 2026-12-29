# Comece aqui

Primeira vez por aqui? Calma, você não precisa entender o projeto inteiro para ver ele funcionando. São três níveis. Cada um funciona sozinho, e você para no que quiser.

| Nível | Tempo | Precisa de | O que você vê |
|---|---|---|---|
| 1. Entender a ideia | 5 min | Só o navegador | Por que o nível da água engana e quem vigia quem |
| 2. Rodar os cenários | 10 min | Só Python | O mesmo controlador com e sem a camada de garantia |
| 3. Escolher um aprofundamento | 15 min cada | O mesmo do nível 2 | Falta de água, SIL ou carga parcial, um de cada vez |

É um modelo de estudo. Não representa nenhuma usina e não reivindica SIL.

## Nível 1. Entender a ideia

Um gerador de vapor é uma grande chaleira. A água precisa ficar no nível certo: se faltar, ele seca, e se sobrar, a água vai junto com o vapor.

**A pegadinha.** Quando você abre a válvula para pôr mais água, o nível **cai** antes de subir, porque a água fria encolhe as bolhas. Quem reage depressa demais faz o contrário do certo.

São três camadas, cada uma com um trabalho:

| Camada | Papel | Pode ter IA? |
|---|---|---|
| 1. Controle | Busca o melhor desempenho | Sim |
| 2. Garantia | Vigia cada comando e devolve o controle a um PID conhecido se houver risco | Não |
| 3. Proteção | Desliga a planta se tudo o mais falhar | Nunca |

Ainda não há IA treinada aqui. O "agente" da camada 1 é um programa escrito à mão que imita o jeito como uma IA costuma falhar.

## Nível 2. Rodar os cenários

1. Instale o Python 3.11 ou mais novo em [python.org](https://www.python.org/downloads/). No Windows, marque a opção "Add python.exe to PATH" na instalação.
2. Baixe o projeto. Quem usa Git faz `git clone https://github.com/MandyFreire/safe-rl-steam-generator.git`. Quem não usa clica em **Code** e depois em **Download ZIP** aqui no GitHub, e descompacta.
3. Abra um terminal dentro da pasta do projeto e crie um ambiente só para ele, para não bagunçar o Python do computador:

   Windows (PowerShell)
   ```
   py -m venv .venv
   .venv\Scripts\activate
   ```

   Mac ou Linux
   ```
   python3 -m venv .venv
   source .venv/bin/activate
   ```

4. Instale as bibliotecas e rode:
   ```
   pip install -r requirements.txt
   python scripts/run_scenarios.py
   ```

Leva cerca de 15 segundos e mostra três tabelas. Olhe duas:

- **Carga normal:** o PID e o agente têm números iguais. Nenhum teste comum mostraria o problema.
- **Rejeição de carga severa:** sozinho, o agente causa 1 desligamento (linha `trips`). Com a garantia (`agente + governor`), causa 0.

Os gráficos ficam em `figs/`.

**O detalhe honesto.** O ganho vem da camada de garantia, e não do agente. Com o PID no lugar dele, o resultado é o mesmo.

## Nível 3. Escolher um aprofundamento

| Pergunta | Leia | Rode |
|---|---|---|
| Por que o nível sobe quando falta água? | [Falta de água](docs/falta_de_agua.md) | `python scripts/falta_agua.py` |
| Como se calcula o SIL, passo a passo? | [LOPA da falta de água](docs/lopa_falta_de_agua.md), com exercícios | `python scripts/lopa_falta_agua.py` |
| Onde a garantia deixa de funcionar? | [Limitações](README.md#limitações-conhecidas) | `python scripts/robustez_modelo.py` |
| O que muda em carga baixa? | [Carga parcial](docs/carga_parcial.md) | `python scripts/carga_parcial.py` |

Comece pela primeira. Ela explica as bolhas com uma panela no fogo.

Para rodar os testes, use `python -m pytest -q`. Leva cerca de um minuto.

## Deu ruim?

| Sintoma | O que fazer |
|---|---|
| `python` não é reconhecido | No Windows, use `py` no lugar de `python`, ou reinstale marcando "Add python.exe to PATH". No Mac e no Linux, use `python3` |
| O PowerShell não deixa ativar o `.venv` | Rode uma vez `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` e tente de novo |
| "No module named 'aegis'" | O terminal não está na pasta do projeto. Entre nela com `cd` e tente de novo |
| O Git mostra figuras alteradas depois dos scripts | É esperado: os arquivos de imagem mudam conforme a versão das bibliotecas |

## Por onde seguir

- [README.md](README.md), com a tese, os resultados e as limitações
- [Conceito](docs/conceito.md), o raciocínio por trás da arquitetura
- [`aegis/governor.py`](aegis/governor.py), a camada que vigia o controlador
