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

DEAL = [("A", 100, 385), ("B", 500, 16)]


class TestDealMatch(unittest.TestCase):
	def test_same_lines_in_any_order(self):
		self.assertEqual(match.differences(DEAL, [("B", 500.0, 16.0), ("A", 100.0004, 385.001)]), [])

	def test_qty_rate_and_items(self):
		self.assertEqual(len(match.differences(DEAL, [("A", 75, 385), ("B", 500, 16)])), 1)
		self.assertEqual(len(match.differences(DEAL, [("A", 100, 375), ("B", 500, 16)])), 1)
		self.assertEqual(len(match.differences(DEAL, [("A", 100, 385)])), 1)
		self.assertEqual(len(match.differences(DEAL, [("C", 100, 385), ("B", 500, 16)])), 2)

	def test_repeated_item_on_an_old_deal(self):
		deal = [("A", 100, 385), ("A", 50, 380)]
		self.assertEqual(match.differences(deal, [("A", 50, 380), ("A", 100, 385)]), [])
		self.assertEqual(len(match.differences(deal, [("A", 150, 385)])), 1)


if __name__ == "__main__":
	unittest.main()
