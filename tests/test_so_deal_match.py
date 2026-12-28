"""Pure-logic tests for the Sales Order against deal check (no site needed).

Run: python -m pytest tests/test_so_deal_match.py
"""

import importlib.util
import pathlib
import unittest

_path = pathlib.Path(__file__).resolve().parents[1] / "textiles_and_garments" / "utils" / "so_deal_match.py"
_spec = importlib.util.spec_from_file_location("so_deal_match", _path)
match = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(match)

DEAL = [("A", 100), ("B", 500)]


class TestDealMatch(unittest.TestCase):
	def test_same_lines_in_any_order(self):
		self.assertEqual(match.differences(DEAL, [("B", 500.0), ("A", 100.0004)]), [])

	def test_qty_may_differ_by_five_percent_either_way(self):
		for qty in (95, 97.5, 105):
			self.assertEqual(match.differences(DEAL, [("A", qty), ("B", 500)]), [], qty)
		for qty in (94.99, 105.01):
			self.assertEqual(len(match.differences(DEAL, [("A", qty), ("B", 500)])), 1, qty)
		self.assertEqual(match.differences([("A", 0.3)], [("A", 0.315)]), [])

	def test_each_line_is_checked_on_its_own(self):
		# The total is the same, but both lines are off by more than 5%
		self.assertEqual(len(match.differences(DEAL, [("A", 130), ("B", 470)])), 2)

	def test_items_must_be_the_same(self):
		self.assertEqual(len(match.differences(DEAL, [("A", 100)])), 1)
		self.assertEqual(len(match.differences(DEAL, [("C", 100), ("B", 500)])), 2)

	def test_repeated_item_on_an_old_deal(self):
		deal = [("A", 100), ("A", 50)]
		self.assertEqual(match.differences(deal, [("A", 52), ("A", 96)]), [])
		self.assertEqual(len(match.differences(deal, [("A", 150)])), 1)


if __name__ == "__main__":
	unittest.main()
