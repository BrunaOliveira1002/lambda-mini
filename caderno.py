"""Etapa 1: o caderno de vendas (master dataset).

Regra do caderno: só acrescentar linhas, nunca apagar nem corrigir.
"""

import json
from itertools import islice
from pathlib import Path

# O caderno fica na mesma pasta deste arquivo
SALES_FILE = Path(__file__).parent / "sales.jsonl"


def add_sale(product, quantity, sale_type=None):
    """Anota uma venda (ou devolução) no fim do caderno."""
    sale = {"product": product, "quantity": quantity}
    if sale_type is not None:
        sale["type"] = sale_type
    # "a" = append: escreve sempre no final, sem apagar o que já existe
    with open(SALES_FILE, "a", encoding="utf-8") as file:
        file.write(json.dumps(sale) + "\n")


def read_sales_after(offset):
    """Lê só as vendas depois da linha `offset` (0 = desde o começo).

    As linhas antes do marcador são puladas sem serem convertidas de JSON.
    Simplificação: um log de verdade (como o Kafka) pula direto para o
    offset, sem precisar passar pelas linhas anteriores.
    """
    if not SALES_FILE.exists():
        return []
    with open(SALES_FILE, "r", encoding="utf-8") as file:
        return [json.loads(line) for line in islice(file, offset, None)]


def read_all_sales():
    """Lê o caderno inteiro e devolve a lista de vendas."""
    return read_sales_after(0)


# Este bloco só roda quando executamos o arquivo diretamente
if __name__ == "__main__":
    simulated_sales = [
        ("cafe", 2),
        ("pao", 5),
        ("leite", 1),
        ("cafe", 1),
        ("bolo", 3),
        ("pao", 2),
        ("leite", 2),
        ("cafe", 4),
        ("bolo", 1),
        ("pao", 3),
    ]

    # Só anota as vendas simuladas se o caderno estiver vazio,
    # para não duplicar se o arquivo for rodado de novo.
    if not read_all_sales():
        for product, quantity in simulated_sales:
            add_sale(product, quantity)

    all_sales = read_all_sales()
    print(f"O caderno tem {len(all_sales)} vendas:")
    for sale in all_sales:
        print(sale)
