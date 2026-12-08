# lambda-mini

Um mini projeto de estudo, em Python puro, para entender a **Lambda Architecture** e compará-la com a **Kappa Architecture**.

Não é um sistema de produção. A ideia é ver cada camada funcionando em poucas linhas de código, sem Spark, Kafka ou banco de dados.

## A analogia da loja

| Na loja | Na arquitetura | Arquivo |
|---|---|---|
| O **caderno** onde cada venda é anotada, sem nunca apagar | Master dataset (log imutável, só acrescenta) | [caderno.py](caderno.py) |
| A **contadora**, que reconta o caderno inteiro toda noite | Batch layer | [contadora.py](contadora.py) |
| O **caixa**, que faz risquinhos só das vendas novas | Speed layer | [caixa.py](caixa.py) |
| O **balcão**, que responde ao cliente somando os dois | Serving layer | [balcao.py](balcao.py) |
| Uma loja **sem contadora**, só com o caixa | Kappa Architecture | [kappa.py](kappa.py) |

A contadora guarda um **marcador** (`counted_sales`): até qual venda ela já contou. O caixa conta só o que vem depois do marcador. O balcão soma os dois. Quando a contadora reconta, o marcador anda e o caixa volta a zero, mas a resposta do balcão continua a mesma.

## Como rodar

Precisa só de Python 3.8 ou mais novo. Não há dependências.

```bash
python demo.py               # roda as 5 etapas em ordem, a partir de uma loja vazia
python -m unittest -v        # roda os testes
```

O `demo.py` apaga os arquivos gerados (`sales.jsonl`, `batch_view.json` e `kappa_view.json`) antes de começar, para que o resultado seja sempre o mesmo.

## O que o projeto mostra

**Lambda:** durante o dia, café = 7 (contadora) + 1 (caixa) = **8**. Depois da recontagem, café = 8 (contadora) + 0 (caixa) = **8**.

**O ponto fraco da Lambda:** a regra de soma está escrita **duas vezes**, em `contadora.py` e em `caixa.py`. A repetição é proposital. Se a regra mudar e só um dos lugares for atualizado, o número do balcão "pula" depois da recontagem.

**Kappa:** existe só um processador, com o próprio marcador (`offset`). Quando a regra muda (por exemplo, devolução passa a contar como venda negativa), ele zera os totais e **relê o log desde o começo** (replay). A regra fica escrita em um lugar só.

| | Lambda | Kappa |
|---|---|---|
| Quando relê tudo? | Sempre, a cada recontagem | Só quando a regra muda |
| Quantas implementações da regra? | 2 | 1 |

## Simplificações (de propósito)

Para manter o código pequeno, o projeto **não** trata de:

- **Concorrência:** um processo de cada vez. Não há travas (locks) entre quem escreve no caderno e quem lê.
- **Leitura a partir do offset:** o `.jsonl` precisa ser percorrido até o marcador (as linhas antigas são puladas sem conversão de JSON). Um log de verdade, como o Kafka, pula direto para o offset.
- **Escala:** tudo cabe na memória. Em produção, a batch layer seria algo como Spark e a speed layer algo como Flink ou Kafka Streams.
- **Tolerância a falhas:** só a escrita das views é atômica (arquivo temporário + `os.replace`). Não há recuperação se o processo cair no meio de uma escrita no caderno.

## Estrutura

```
caderno.py     # Etapa 1: log de vendas (append-only)
contadora.py   # Etapa 2: batch layer -> batch_view.json
caixa.py       # Etapa 3: speed layer (não salva nada)
balcao.py      # Etapa 4: serving layer (batch + speed)
kappa.py       # Etapa 5: Kappa, com replay -> kappa_view.json
demo.py        # roda tudo em ordem
test_loja.py   # testes (unittest)
```
