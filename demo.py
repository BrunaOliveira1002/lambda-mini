"""Roda as 5 etapas em ordem, a partir de uma loja vazia.

Apaga os arquivos gerados (caderno e resultados) e executa cada etapa,
para que o resultado seja sempre o mesmo, em qualquer computador.
"""

import runpy
from pathlib import Path

HERE = Path(__file__).parent
GENERATED_FILES = ["sales.jsonl", "batch_view.json", "kappa_view.json"]
STAGES = [
    ("Etapa 1: o caderno", "caderno.py"),
    ("Etapa 2: a contadora (batch)", "contadora.py"),
    ("Etapa 3: o caixa (speed)", "caixa.py"),
    ("Etapa 4: o balcão (serving)", "balcao.py"),
    ("Etapa 5: a loja sem contadora (Kappa)", "kappa.py"),
]


if __name__ == "__main__":
    for name in GENERATED_FILES:
        (HERE / name).unlink(missing_ok=True)

    for title, script in STAGES:
        print()
        print("#" * 50)
        print(f"# {title}")
        print("#" * 50)
        runpy.run_path(str(HERE / script), run_name="__main__")
