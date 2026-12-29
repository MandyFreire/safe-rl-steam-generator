# Verificação de SIL da função HI-HI: resultado e sensibilidade

> Exercício de estudo. Nada aqui certifica nem reivindica SIL para uma planta real.

**Com teste anual e cobertura de 100 %, a PFDavg é 5,5·10⁻³, dentro da faixa de SIL 2. O resultado depende da qualidade do proof test: com cobertura de 80 %, sai da faixa em qualquer intervalo.**

A função fecha a água de alimentação quando o nível do gerador de vapor fica muito alto. Definição, dados e fontes estão em [sif_hi_hi.md](sif_hi_hi.md).

Esta conta é do disparo por nível. O disparo por inventário, que atua em carga parcial, usa mais transmissores e tem PFDavg de 1,0·10⁻², na faixa de SIL 1: ver [carga_parcial.md](carga_parcial.md#4-o-que-muda-na-pfdavg).

## Caso base

| Parte | Votação | PFDavg | Peso |
|---|---|---:|---:|
| Transmissores | 2oo3 | 1,9·10⁻³ | 36 % |
| Lógica | 1oo1 | 2,5·10⁻³ | 45 % |
| Válvulas + solenoides | 1oo2 | 1,1·10⁻³ | 20 % |
| **Total** | | **5,5·10⁻³** | |

As duas redundâncias são necessárias. Com uma válvula só, a PFDavg vai a 1,6·10⁻²; com um transmissor só, a 1,2·10⁻². As duas ficam na faixa de SIL 1.

## Intervalo de teste

![PFDavg contra o intervalo de proof test](../figs/fig5_intervalo_teste.png)

PFDavg em 10⁻³. O limite da faixa de SIL 2 é 10.

| Cenário | 3 meses | 6 | 12 | 24 | 36 | 60 | Intervalo máximo |
|---|---:|---:|---:|---:|---:|---:|---:|
| Caso base | 1,3 | 2,6 | 5,5 | 11,8 | 19,1 | 36,3 | 20 meses |
| Dados conservadores | 1,8 | 3,7 | 7,8 | 16,9 | 27,3 | 52,1 | 15 meses |
| Lógica 1oo2 | 0,7 | 1,5 | 3,1 | 7,2 | 12,2 | 24,9 | 31 meses |
| Base, cobertura de 90 % | 9,9 | 11,3 | 14,3 | 20,9 | 28,3 | 45,3 | 3 meses |
| Base, cobertura de 80 % | 20,5 | 22,0 | 25,1 | 31,7 | 38,9 | 55,4 | nenhum |

"Dados conservadores" usa o limite superior de 70 % das taxas e os β de campo, para transmissor e válvula. Não há esses dados para a lógica e o solenoide.

## O que mais pesa

![Impacto de cada fator na PFDavg](../figs/fig6_impacto_sil.png)

1. **Cobertura do teste.** O que o teste não revela se acumula pelos 15 anos de vida útil. Testar com mais frequência não corrige isso; um teste mais completo ou uma revisão geral antes do fim da vida útil corrige.
2. **Intervalo de teste.** Passar de 12 para 24 meses já tira a função da faixa.
3. **Lógica.** É a maior parcela do caso base e a única parte sem redundância.
4. **Causa comum (β).** Domina os transmissores e as válvulas, mas nenhuma variação testada, sozinha, muda a faixa.

A cobertura parcial foi aplicada por igual a todos os componentes. É uma simplificação: na prática, ela difere entre válvula, transmissor e lógica.

## Como o cálculo foi conferido

- **Exemplo publicado:** o código reproduz a tabela A.6.1 da NOG 070 rev. 6, com total de 4,4·10⁻³.
- **Método exato:** sem as aproximações das fórmulas, o caso base dá 5,3·10⁻³. Com cobertura de 80 %, dá 2,3·10⁻², e a conclusão é a mesma.
- **Monte Carlo:** 800 mil demandas simuladas, com taxas dez vezes maiores, concordam com o método exato.

## O que a PFDavg não mostra

| Requisito | Situação |
|---|---|
| Tolerância a falhas de hardware | Atende ao mínimo para SIL 2 em baixa demanda (0), pela rota 2H |
| Capacidade sistemática | Não demonstrada: o código não foi desenvolvido segundo a IEC 61508-3 |
| Independência | Não atendida: os mesmos transmissores alimentam o controle e a proteção ([efeito no risco](lopa_hi_hi.md#o-problema-que-o-sil-não-resolve)) |
| Dados para a aplicação | Vêm de óleo e gás, não de usina nuclear |
| SIL alvo | SIL 2, confirmado depois pela [LOPA](lopa_hi_hi.md). Ela pede PFDavg de até 1,4·10⁻³, que o caso base não atinge |

Também ficaram fora o trip da turbina, o tempo de fechamento das válvulas e a indisponibilidade durante o reparo.

## Reproduzir

```bash
python scripts/verificar_sil.py        # caso base e arquiteturas
python scripts/sensibilidade_sil.py    # tabelas e figuras
pytest -q tests/test_sil.py
```
