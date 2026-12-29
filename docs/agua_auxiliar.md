# A água auxiliar depois do desligamento

> Exercício de estudo. Nada aqui certifica nem reivindica SIL para uma planta real.

**A água auxiliar (AFW) enchia o gerador de vapor sem parar depois de um LO-LO. Agora a vazão dela segue o nível, e um isolamento em 70 % protege caso o regulador emperre aberto. Nos casos ensaiados no modelo, a água fica abaixo de 74 % e, depois da recuperação, não volta a descer de 30 %. Se dois transmissores falharem juntos, a correção não segura.**

## 1. O problema: uma torneira aberta sem ninguém olhando

No nível muito baixo (LO-LO), a proteção desliga o reator e abre a AFW. O combustível continua quente e ainda precisa de água para levar esse calor embora.

No modelo, a AFW repõe 9 % da vazão nominal e saem 5 % em vapor. Sobram 4 %, sempre. Cerca de 9 minutos depois, o gerador passa de 100 %. O HI-HI não ajudava: ele fecha a água **principal**, e a que estava enchendo era a **auxiliar**.

## 2. Por que não basta fechar a AFW no HI-HI

As duas águas parecem iguais, mas o risco de cada uma é oposto:

| | Água principal | Água auxiliar |
|---|---|---|
| Fechar é | Seguro | Seguro só enquanto há água no gerador |
| Depois de fechar | Fica travada até alguém rearmar | **Precisa reabrir sozinha** |

Travar a AFW fechada trocaria um transbordamento por um gerador seco. Já houve um caso parecido. Em Davis-Besse, em 1985, um operador apertou os botões errados e isolou os dois geradores. As válvulas da água auxiliar deveriam reabrir sozinhas e não reabriram [1].

## 3. O que as usinas fazem

| Projeto | Solução |
|---|---|
| U.S. EPR | Um controlador ajusta a válvula de nível da água de emergência. Em nível alto, fecham essa válvula **e** a de isolamento. Em nível baixo, elas recebem ordem de abrir [2] |
| AP1000 | Em nível alto com o reator desligado, a água de partida é isolada por 2 de 4 canais: bombas param e válvulas fecham [3] |

No AP1000, essa água não é a função de segurança que resfria o reator: isso cabe a um trocador de calor passivo. Por isso o AEGIS segue a ideia do U.S. EPR.

## 4. A correção

São duas barreiras, ativas só depois de a AFW atuar:

| Nível | Regulador | Isolamento (2 de 3 canais, 1 s) |
|---:|---|---|
| até 35 % | Todo aberto | **Reabre** |
| 35 a 65 % | Fecha aos poucos | Fica como está |
| 65 a 70 % | Fechado | Fica como está |
| 70 % ou mais | Fechado | **Fecha** |

- **O regulador faz o trabalho normal.** Ele usa o canal do meio entre os três. A vazão se acomoda sozinha onde a água que entra iguala o vapor que sai.
- **O isolamento é a segunda chance.** Só atua se o regulador falhar aberto.
- **Na dúvida, água.** Um canal sem sinal conta como nível baixo.
- **Fechar e abrir nunca são votados ao mesmo tempo.** Seriam precisos dois canais altos e dois baixos, e só há três.

Os valores 35, 65 e 70 % são propostos. Os dois primeiros coincidem com os alarmes, e o de 70 % fica abaixo do HI-HI.

**Por que não só abrir e fechar?** Sem o regulador, a válvula faria 16 manobras por hora. Cada reabertura é uma chance de emperrar, que foi a falha de Davis-Besse.

## 5. O resultado no modelo

![Água auxiliar antes e depois](../figs/fig11_agua_auxiliar.png)

Uma hora de simulação, com 5 % de vapor. "Maior" conta desde a entrada da AFW, e vale o maior entre nível e água acumulada. "Final" são os últimos 20 minutos:

| Situação | Maior, antes | Maior, agora | Final, agora |
|---|---:|---:|---:|
| Falta de água a 40 % de carga | 150 % (limite do modelo) | 48 % | 48 % |
| Falta de água a 100 % de carga (cai a 80 %) | 150 % | 48 % | 48 % |
| Água demais a 40 % de carga, depois LO-LO | 150 % | 48 % | 48 % |
| Um transmissor preso no alto ou no baixo | não ensaiado | 48 % | 48 % |
| Regulador emperrado aberto | não se aplica | 74 % | oscila de 30 a 74 % |

Com o vapor variando de 1 a 8 %, o nível para entre 62 e 38 %. O *shrink* 22 % mais forte ou 33 % mais rápido não muda o resultado.

**A queda inicial não depende desta correção.** Quem decide isso é o momento em que o LO-LO dispara. No primeiro caso, só com o disparo por nível, a água chegava a 4 % abaixo do fundo da faixa de medição. Com o [disparo por inventário baixo](falta_de_agua.md), criado depois, ela para em 16 %. O zero da faixa não significa gerador seco, mas o modelo não diz quanta água sobra abaixo dele.

## 6. Até onde a correção vai

| Falha | O que acontece |
|---|---|
| Dois transmissores presos no alto depois de a AFW entrar | A AFW fecha e **o gerador seca**. Esse caminho não existia antes |
| Dois transmissores presos no baixo | A AFW não fecha e o gerador enche, como antes |
| Regulador emperrado fechado | **O gerador seca**. Também é novo, e é o motivo de as usinas terem mais de um trem de AFW. O modelo tem um só |

Regulador, isolamento e LO-LO leem os mesmos três transmissores. É a mesma fraqueza que a [LOPA](lopa_hi_hi.md#o-problema-que-o-sil-não-resolve) apontou, agora dos dois lados.

Outros limites:

- O calor residual é constante no modelo. Na realidade, ele cai com o tempo.
- Acima de 9 % de vapor, a AFW não dá conta, com ou sem regulador.
- `manual_reset()` desliga a AFW junto com o trip, em qualquer nível. Já era assim.

### Um achado vizinho: o LO-LO também se engana

É o espelho do problema da [carga parcial](carga_parcial.md). Quando falta água, as bolhas crescem e o nível medido fica **acima** do que a água restante indicaria (*swell*). Se toda a água principal parar a plena carga, a água acumulada já está 50 % abaixo do fundo da faixa quando o nível real ainda marca 22 %, e o LO-LO, em 20 %, **não disparou**. Esse é o limite inferior do modelo, que não diz o que vem depois.

Isso foi corrigido em seguida, com um segundo disparo: veja [a falta de água](falta_de_agua.md).

## 7. SIL, LOPA e especificação

- **A PFDavg do HI-HI não muda.** Ele continua fechando só a água principal, com os mesmos componentes.
- **A LOPA não cobria este caminho.** Ela trata do excesso de água principal. A AFW pede dois cenários próprios. O de a água auxiliar não entrar está na [LOPA da falta de água](lopa_falta_de_agua.md). O de encher demais e o de ela fechar depois de entrar **não foram calculados**.
- **Um não se resolve à custa do outro.** Uma segunda válvula em série fecha com mais certeza, mas também é mais uma que pode não abrir.

## Reproduzir

```bash
python scripts/agua_auxiliar.py            # tabelas e figura
pytest -q tests/test_agua_auxiliar.py
```

`ensaio(modo="antigo")`, em `scripts/agua_auxiliar.py`, repete o comportamento anterior.

## Fontes

1. NRC, B&W Technology Crosstraining Course Manual, [capítulo 16, Davis-Besse Loss of All Feedwater](https://www.nrc.gov/docs/ml1122/ML11221A300.pdf), rev. 05/2008, seção 16.2.4 e sequência de eventos (01:42:00).
2. AREVA, [U.S. EPR Final Safety Analysis Report, seção 10.4.9](https://www.nrc.gov/docs/ML1307/ML13073A735.pdf), rev. 4, itens 10.4.9.2.2.3 e 10.4.9.5.1.2 a 10.4.9.5.1.5. O isolamento em nível alto é justificado ali pela ruptura de tubo do gerador.
3. Westinghouse, [AP1000 Design Control Document, seção 7.3](https://www.nrc.gov/docs/ML1117/ML11171A467.pdf), rev. 19, itens 7.3.1.2.7 e 7.3.1.2.13 e tabela 7.3-1.
