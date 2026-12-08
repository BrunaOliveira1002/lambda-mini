"""Testes da loja. Rode com: python -m unittest -v

Cada teste usa uma pasta temporária, então seus arquivos não são alterados.
"""

import tempfile
import unittest
from pathlib import Path
from unittest import mock

import balcao
import caderno
import caixa
import contadora
import kappa


class StoreTestCase(unittest.TestCase):
    def setUp(self):
        temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(temp_dir.cleanup)
        folder = Path(temp_dir.name)

        # Aponta todos os arquivos para a pasta temporária
        for patcher in [
            mock.patch.object(caderno, "SALES_FILE", folder / "sales.jsonl"),
            mock.patch.object(contadora, "BATCH_VIEW_FILE", folder / "batch_view.json"),
            mock.patch.object(kappa, "KAPPA_VIEW_FILE", folder / "kappa_view.json"),
        ]:
            patcher.start()
            self.addCleanup(patcher.stop)

    def add_sales(self, *sales):
        for product, quantity in sales:
            caderno.add_sale(product, quantity)


class TestCaderno(StoreTestCase):
    def test_empty_notebook_has_no_sales(self):
        self.assertEqual(caderno.read_all_sales(), [])

    def test_sales_are_appended_in_order(self):
        self.add_sales(("cafe", 2), ("pao", 5))
        self.assertEqual(
            caderno.read_all_sales(),
            [{"product": "cafe", "quantity": 2}, {"product": "pao", "quantity": 5}],
        )

    def test_read_sales_after_skips_counted_lines(self):
        self.add_sales(("cafe", 2), ("pao", 5), ("bolo", 1))
        self.assertEqual(caderno.read_sales_after(2), [{"product": "bolo", "quantity": 1}])


class TestLambda(StoreTestCase):
    def test_batch_sums_every_sale(self):
        self.add_sales(("cafe", 2), ("pao", 5), ("cafe", 1))
        view = contadora.run_batch()
        self.assertEqual(view["counted_sales"], 3)
        self.assertEqual(view["totals"], {"cafe": 3, "pao": 5})

    def test_speed_only_counts_sales_after_the_marker(self):
        self.add_sales(("cafe", 2), ("pao", 5))
        contadora.run_batch()
        self.add_sales(("cafe", 1))
        self.assertEqual(caixa.count_new_sales(), {"new_sales": 1, "totals": {"cafe": 1}})

    def test_serving_adds_batch_and_speed(self):
        self.add_sales(("cafe", 2), ("pao", 5))
        contadora.run_batch()
        self.add_sales(("cafe", 1), ("bolo", 4))
        self.assertEqual(balcao.get_total("cafe"), 3)
        self.assertEqual(balcao.get_total("bolo"), 4)
        self.assertEqual(balcao.get_total("leite"), 0)

    def test_serving_answer_does_not_change_after_recount(self):
        self.add_sales(("cafe", 2), ("pao", 5))
        contadora.run_batch()
        self.add_sales(("cafe", 1))
        before = balcao.get_all_totals()["totals"]
        contadora.run_batch()
        after = balcao.get_all_totals()
        self.assertEqual(after["totals"], before)
        self.assertEqual(after["new_sales"], 0)


class TestKappa(StoreTestCase):
    def test_incremental_processing_reads_only_new_lines(self):
        self.add_sales(("cafe", 2))
        view = kappa.replay(1)
        self.add_sales(("cafe", 1))
        self.assertEqual(kappa.process_new_sales(view), 1)
        self.assertEqual(view["offset"], 2)
        self.assertEqual(view["totals"], {"cafe": 3})

    def test_rule_v1_counts_return_as_sale(self):
        self.add_sales(("cafe", 2))
        kappa.add_return("cafe", 1)
        self.assertEqual(kappa.replay(1)["totals"], {"cafe": 3})

    def test_replay_with_rule_v2_subtracts_return(self):
        self.add_sales(("cafe", 2))
        kappa.add_return("cafe", 1)
        self.assertEqual(kappa.replay(2)["totals"], {"cafe": 1})

    def test_kappa_matches_lambda_when_there_are_no_returns(self):
        self.add_sales(("cafe", 2), ("pao", 5))
        contadora.run_batch()
        self.add_sales(("cafe", 1))
        self.assertEqual(kappa.replay(2)["totals"], balcao.get_all_totals()["totals"])


if __name__ == "__main__":
    unittest.main()
