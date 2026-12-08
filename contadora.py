"""Etapa 2: a contadora (camada batch).

Reconta o caderno inteiro do zero e salva o resultado (a batch view).
"""

import json
import os
from pathlib import Path

from caderno import read_all_sales

BATCH_VIEW_FILE = Path(__file__).parent / "batch_view.json"


def save_json_atomically(path, data):
    """Salva primeiro num arquivo temporário e depois troca de uma vez.

    Assim ninguém lê um arquivo pela metade se o programa cair no meio.
    """
    temp_path = path.with_suffix(".tmp")
    with open(temp_path, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=2)
    os.replace(temp_path, path)


def run_batch():
    """Reconta todas as vendas do caderno e salva os totais por produto."""
    all_sales = read_all_sales()

    # Começa do zero: nada do resultado anterior é aproveitado.
    # Esta mesma soma também existe no caixa.py. A repetição é proposital:
    # ela mostra o ponto fraco da Lambda (veja a Etapa 5, kappa.py).
    totals = {}
    for sale in all_sales:
        product = sale["product"]
        totals[product] = totals.get(product, 0) + sale["quantity"]

    batch_view = {
        "counted_sales": len(all_sales),  # o marcador de página
        "totals": totals,
    }

    save_json_atomically(BATCH_VIEW_FILE, batch_view)
    return batch_view


def read_batch_view():
    """Lê o último resultado da contadora."""
    if not BATCH_VIEW_FILE.exists():
        return {"counted_sales": 0, "totals": {}}
    with open(BATCH_VIEW_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


if __name__ == "__main__":
    result = run_batch()
    print(f"A contadora recontou {result['counted_sales']} vendas.")
    print("Totais por produto:")
    for product, total in result["totals"].items():
        print(f"  {product}: {total}")
