"""Etapa 5: a loja sem contadora (Kappa Architecture).

Só existe o caixa. Ele guarda um marcador próprio (offset) e lê o caderno
a partir dali. Quando a regra muda, ele relê o caderno desde a venda 1.
"""

from pathlib import Path

from caderno import add_sale, read_all_sales, read_sales_after
from contadora import save_json_atomically

KAPPA_VIEW_FILE = Path(__file__).parent / "kappa_view.json"


# As regras de soma. Cada versão diz quanto uma linha do caderno vale.
def rule_v1(sale):
    """Regra antiga: toda linha conta como venda."""
    return sale["quantity"]


def rule_v2(sale):
    """Regra nova: devolução conta como venda negativa."""
    if sale.get("type") == "devolucao":
        return -sale["quantity"]
    return sale["quantity"]


RULES = {1: rule_v1, 2: rule_v2}


def add_return(product, quantity):
    """Anota uma devolução no fim do caderno (sem apagar a venda original)."""
    add_sale(product, quantity, sale_type="devolucao")


def process_new_sales(view):
    """O caixa lê só as linhas depois do marcador e atualiza os totais.

    Este é o ÚNICO lugar do arquivo onde a soma por produto acontece.
    """
    new_sales = read_sales_after(view["offset"])
    rule = RULES[view["rule_version"]]

    for sale in new_sales:
        product = sale["product"]
        view["totals"][product] = view["totals"].get(product, 0) + rule(sale)

    view["offset"] += len(new_sales)  # o marcador anda até a última linha lida
    return len(new_sales)


def replay(rule_version):
    """Começa do zero com uma regra e relê o caderno desde a venda 1."""
    view = {"rule_version": rule_version, "offset": 0, "totals": {}}
    process_new_sales(view)
    return view


def save_view(view):
    """Salva o resultado do caixa (agora ele precisa guardar, não há contadora)."""
    save_json_atomically(KAPPA_VIEW_FILE, view)


def show(view):
    print(f"  regra v{view['rule_version']}, marcador na linha {view['offset']}")
    for product in sorted(view["totals"]):
        print(f"    {product}: {view['totals'][product]}")


if __name__ == "__main__":
    print("1) O caixa lê o caderno inteiro com a regra v1:")
    view = replay(1)
    show(view)

    # Um cliente devolve 1 café. Só anota se ainda não foi anotada,
    # para não repetir a devolução se você rodar o arquivo de novo.
    if len(read_all_sales()) == 13:
        add_return("cafe", 1)

    print()
    print("2) Chega a devolução de 1 café. O caixa lê só a linha nova:")
    new_count = process_new_sales(view)
    print(f"  linhas novas lidas: {new_count}")
    show(view)
    print("  -> errado! A regra v1 contou a devolução como venda.")

    print()
    print("3) A regra muda para v2. O caixa relê o caderno desde a venda 1:")
    view = replay(2)
    show(view)
    save_view(view)
    print("  -> certo! Resultado salvo em kappa_view.json")
