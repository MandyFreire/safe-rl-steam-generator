# SIF de nível muito alto (HI-HI): definição e premissas

Premissas da verificação de SIL. O resultado está em [verificacao_sil.md](verificacao_sil.md).

> Exercício de portfólio. O resultado não certifica nada nem reivindica SIL para uma planta real.

## Função de segurança

| Item | Definição |
|---|---|
| Perigo | Enchimento excessivo do gerador de vapor |
| Sensores | 3 transmissores de nível, votação **2oo3** (já no código, `aegis/protection.py`) |
| Lógica | 1 controlador de segurança, **1oo1** (premissa, ajustável no código) |
| Elemento final | 2 válvulas de isolamento da água de alimentação em série, cada uma com seu solenoide, **1oo2**: basta uma fechar (premissa, ainda não modelada) |
| Disparo | Nível ≥ 80 % NR em 2 de 3 canais. O disparo por inventário é tratado em [carga_parcial.md](carga_parcial.md) |
| Estado seguro | Água de alimentação isolada |
| Tempo de resposta | 1 s entre voto válido e comando (código); o tempo de fechamento da válvula não está modelado |
| Rearme | Manual, com trava |

O código também comanda o trip da turbina no HI-HI. Ele fica **fora** deste cálculo, que trata só do isolamento da água.

## Alvo e modo de operação

- **SIL 2** em baixa demanda: 10⁻³ ≤ PFDavg < 10⁻² [1]. O alvo foi adotado antes da análise de risco; a [LOPA](lopa_hi_hi.md) confirmou o SIL 2, com PFDavg de até 1,4·10⁻³.
- Baixa demanda: no máximo uma demanda por ano (premissa).

## Dados de falha

Taxas em falhas por 10⁶ h.

| Componente | λDU | λDU 70 % | λD | DC | β |
|---|---:|---:|---:|---:|---:|
| Transmissor de nível | 1,9 | 2,5 | 6,3 | 70 % | 10 % |
| Entrada analógica | 0,1 | n/d | n/d | n/d | 5 % (só se redundante) |
| CPU | 0,3 | n/d | n/d | n/d | 5 % (só se redundante) |
| Saída digital | 0,16 | n/d | n/d | n/d | 5 % (só se redundante) |
| Solenoide, um por válvula | 0,3 | n/d | n/d | n/d | 7 % |
| Válvula + atuador (sem solenoide) | 2,3 | 2,4 | 2,5 | 5 % | 8 % |

**De onde vem cada coluna**

- **λDU e β:** NOG 070 rev. 6 [1], tabelas A.2.1 (p. 68) e A.2.9 (p. 73). A diretriz se baseia principalmente no PDS Data Handbook 2021, do SINTEF.
- **λDU 70 %, λD e DC:** páginas de exemplo do PDS 2021 [2, 3], ainda não conferidas no PDF original.
- "λDU 70 %" é o limite superior de confiança, reservado para o caso conservador. Para o transmissor, a seção 4.2.4 de [2] traz também 2,0 em um dos grupos de dados. Usamos 2,5, o da tabela-resumo e o mais conservador.
- λDD = λD − λDU: 4,4 para o transmissor e 0,2 para a válvula. É uma conta nossa, não um valor publicado.
- A lógica soma 0,56: uma entrada, uma CPU e uma saída, todas simples.
- Os dados vêm de instalações de óleo e gás, não de usinas nucleares.

**β para a sensibilidade:** um estudo de campo do SINTEF, de 2015, sugere valores maiores, 15 % para transmissores de processo e 12 % para válvulas ESD/PSD [4].

**Conferência com dados nucleares:** o INL publica 8,15·10⁻⁴ por demanda para sensor de nível e 1,89·10⁻⁴ por demanda para válvula pneumática que não fecha [5]. São probabilidades por demanda, não taxas por hora, e por isso não entram direto nas equações.

## Parâmetros do cálculo

| Parâmetro | Caso base | Faixa |
|---|---|---|
| Intervalo de proof test | 12 meses | 3 a 60 meses |
| Cobertura do proof test, igual em todos os componentes | 100 % | 60 a 100 % |
| Indisponibilidade durante o reparo | desprezada | fixo |
| Vida útil | 15 anos | fixo |

São premissas do projeto.

A causa comum usa o fator por votação da NOG 070 (tabela D.1): 1,0 para 1oo2 e 2,0 para 2oo3.

## Fora da PFDavg, mas exigido para o SIL

- **Tolerância a falhas de hardware:** para SIL 2 em baixa demanda, o mínimo é 0 (IEC 61511-1, tabela 6, reproduzida em [1], tabela 8.4). Sensores e válvulas toleram 1 falha e a lógica tolera 0, então a arquitetura atende. Esse critério pressupõe a rota 2H.
- **Capacidade sistemática:** o código do AEGIS não foi desenvolvido segundo a IEC 61508-3. Isso é declarado como limite.
- **Independência:** os transmissores do AEGIS também alimentam o controle. A falha comum entre controle e proteção não aparece na PFDavg.

## Fontes

1. Offshore Norge, [Diretriz 070, revisão 6 (out/2023)](https://www.offshorenorge.no/contentassets/adc7e1512f90400cb7fe9f314600bed6/070---recommended-guidelines-for-the-application-of-iec-61508-and-iec-61511-rev.-06.pdf). A faixa de SIL 2 está na tabela 8.1.
2. SINTEF, *PDS Data Handbook 2021*, [páginas de exemplo de set/2021](https://www.sintef.no/globalassets/project/pds/presentations/pds-data-handbook-2021-example-pages-2021-09-07.pdf).
3. SINTEF, *PDS Data Handbook 2021* (relatório 2021:00370), [páginas de exemplo de jan/2023](https://cdn.shopify.com/s/files/1/0715/0085/7646/files/PDS_Data_Handbook_2021_example_pages_2023-01-26.pdf).
4. SINTEF A26922, 2015, [Common cause failures in SIS](https://www.sintef.no/globalassets/project/pds/reports/sintef-a26922-common-cause-failures-in-safety-instrumented-systems-beta....pdf), sumário executivo.
5. INL, [Industry-Average Performance, atualização de 2020](https://nrcoe.inl.gov/publicdocs/AvgPerf/AvgPara2020.pdf), tabela 1.
