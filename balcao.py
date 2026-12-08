"""Etapa 4: o balcão (camada serving).

Responde ao cliente juntando o número da contadora com os risquinhos do caixa.
"""

from caixa import count_new_sales
from contadora import read_batch_view, run_batch


def get_all_totals():
    """Total de cada produto: contadora + caixa.

    A batch view é lida UMA vez e passada ao caixa. Assim os dois usam o
    mesmo marcador, mesmo que a contadora termine uma recontagem no meio.
    """
    batch_view = read_batch_view()
    speed_view = count_new_sales(batch_view)

    totals = dict(batch_view["totals"])
    for product, quantity in speed_view["totals"].items():
        totals[product] = totals.get(product, 0) + quantity

    return {
        "counted_sales": batch_view["counted_sales"],
        "new_sales": speed_view["new_sales"],
        "totals": totals,
    }


def get_total(product):
    """Quantas unidades do produto foram vendidas até agora."""
    return get_all_totals()["totals"].get(product, 0)


def show_store():
    """Mostra de onde vem cada número e o total por produto."""
    result = get_all_totals()
    print(f"Marcador da contadora: venda {result['counted_sales']}")
    print(f"Vendas novas no caixa: {result['new_sales']}")
    for product in sorted(result["totals"]):
        print(f"  {product}: {result['totals'][product]}")


if __name__ == "__main__":
    print("=== Durante o dia (contadora + caixa) ===")
    show_store()

    print()
    print("A noite chegou: a contadora reconta o caderno inteiro...")
    run_batch()

    print()
    print("=== Depois da recontagem (só contadora) ===")
    show_store()
