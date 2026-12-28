"""Pure-logic tests for the deal's Sales Order series rule (no site needed).

Run: python -m pytest tests/test_so_series_rule.py
"""

import importlib.util
import pathlib
import unittest

_path = pathlib.Path(__file__).resolve().parents[1] / "textiles_and_garments" / "utils" / "so_series_rule.py"
_spec = importlib.util.spec_from_file_location("so_series_rule", _path)
rule = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(rule)


class TestSeriesRule(unittest.TestCase):
	def test_limit_is_more_than_300(self):
		self.assertFalse(rule.is_restricted([("Nova 200", "Kg", 300)]))
		self.assertTrue(rule.is_restricted([("Nova 200", "Kg", 300.5)]))
		self.assertTrue(rule.is_restricted([("MARS 200 WOC\t\t", "Kgs", 301)]))

	def test_every_fabric_counts_in_any_case(self):
		for name in ("Mars 200 WOC", "MARS 200 WOC", "nova 200", "Floh 160", "T815", "T 775"):
			self.assertTrue(rule.is_restricted([(name, "Kg", 301)]), name)

	def test_lines_are_not_added_together(self):
		self.assertFalse(rule.is_restricted([("T815", "Kg", 200), ("T775", "Kg", 150)]))
		self.assertFalse(rule.is_restricted([("T815", "Kg", 200), ("T815", "Kg", 200)]))

	def test_one_line_over_the_limit_is_enough(self):
		self.assertTrue(rule.is_restricted([("MARS 200", "Kg", 50), ("T815", "Kg", 10), ("T775", "Kg", 301)]))

	def test_others_do_not_count(self):
		self.assertFalse(rule.is_restricted([("MARS 200", "Kg", 900), ("T815", "Kg", 100)]))
		self.assertFalse(rule.is_restricted([("T815", "Nos", 900)]))
		self.assertFalse(rule.is_restricted([(None, None, None)]))
		self.assertFalse(rule.is_restricted([]))

	def test_options_keep_the_sites_spelling(self):
		options = ["PTMTO/26/.#", "PTMTO/INS/26/#.", "PTMTO/RMG/26/.#", "PTMTO/INS/25/#."]
		self.assertEqual(rule.bulk_options(options), ["PTMTO/INS/26/#.", "PTMTO/RMG/26/.#"])


if __name__ == "__main__":
	unittest.main()
