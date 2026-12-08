"""Etapa 3: o caixa (camada speed).

Conta só as vendas que a contadora ainda não viu.
O resultado não é salvo: os risquinhos valem só até a próxima recontagem.
"""

from caderno import add_sale, read_all_sales, read_sales_after
from contadora import read_batch_view


def count_new_sales(batch_view=None):
    """Soma por produto só as vendas depois do marcador da contadora.

    Quem já leu a batch view pode passá-la aqui, para que a contadora e o
    caixa usem o mesmo marcador (veja balcao.py).
    """
    if batch_view is None:
        batch_view = read_batch_view()

    # 1. Olha o marcador: até onde a contadora já contou
    counted_sales = batch_view["counted_sales"]

    # 2. Pega só as vendas depois do marcador
    new_sales = read_sales_after(counted_sales)

    # 3. Faz os risquinhos: soma por produto.
    # Mesma soma da contadora.py, repetida de propósito (ponto fraco da Lambda).
    totals = {}
    for sale in new_sales:
        product = sale["product"]
        totals[product] = totals.get(product, 0) + sale["quantity"]

    return {"new_sales": len(new_sales), "totals": totals}


if __name__ == "__main__":
    # Simula o dia seguinte: chegam 3 vendas novas (11, 12 e 13).
    # Só anota se o caderno ainda tiver 10 vendas,
    # para não repetir as vendas se você rodar o arquivo de novo.
    if len(read_all_sales()) == 10:
        add_sale("cafe", 1)
        add_sale("pao", 2)
        add_sale("bolo", 1)

    result = count_new_sales()
    print(f"O caixa olhou {result['new_sales']} vendas novas.")
    print("Risquinhos por produto:")
    for product, total in result["totals"].items():
        print(f"  {product}: {total}")
