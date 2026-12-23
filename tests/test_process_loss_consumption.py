"""Pure-logic tests for process loss yarn consumption (no site needed).

Run: python -m pytest tests/test_process_loss_consumption.py
"""

import importlib.util
import pathlib
import unittest

_path = (
	pathlib.Path(__file__).resolve().parents[1]
	/ "textiles_and_garments/textiles_and_garments/doctype/work_order_process_loss/consumption.py"
)
_spec = importlib.util.spec_from_file_location("process_loss_consumption", _path)
consumption = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(consumption)
corrected = consumption.corrected_consumption


class TestCorrectedConsumption(unittest.TestCase):
	def test_correction_missing_from_consumed_qty(self):
		# WO/26/13090: a yarn return reset consumed_qty; 4.565 kg of the issue was returned
		self.assertEqual(corrected(2.769, 2.769, 90.78, 93.549 - 4.565), 88.984)
		self.assertEqual(corrected(0.052, 0.052, 1.628, 1.68), 1.68)
		self.assertEqual(corrected(0.01, 0.01, 0.326, 0.336), 0.336)

	def test_correction_already_in_consumed_qty_is_not_doubled(self):
		# WO/26/13087
		self.assertEqual(corrected(123.561, 31.325, 92.236, 123.561), 123.561)

	def test_no_correction_leaves_stored_figure(self):
		# WO/26/9932, and WO/26/9968 where the stored figure is below the Manufacture total
		self.assertEqual(corrected(1860.229, 1860.229, 0, 1860.217), 1860.229)
		self.assertEqual(corrected(5.322, 5.52, 0, 5.52), 5.322)

	def test_real_loss_still_shows(self):
		self.assertEqual(corrected(10, 10, 70, 100), 80)

	def test_over_consumption_in_manufacture_is_kept(self):
		self.assertEqual(corrected(105, 105, 2, 100), 105)


class TestMentionsWorkOrder(unittest.TestCase):
	def test_exact_work_order_only(self):
		remark = "Consume remaining WIP yarn for WO/26/13090 (corrected 24 Nov)."
		self.assertTrue(consumption.mentions_work_order(remark, "WO/26/13090"))
		self.assertFalse(consumption.mentions_work_order(remark, "WO/26/1309"))
		self.assertFalse(consumption.mentions_work_order("For WO/26/8749-1.", "WO/26/8749"))
		self.assertTrue(consumption.mentions_work_order("For WO/26/8749-1.", "WO/26/8749-1"))
		self.assertFalse(consumption.mentions_work_order(None, "WO/26/13090"))


if __name__ == "__main__":
	unittest.main()
