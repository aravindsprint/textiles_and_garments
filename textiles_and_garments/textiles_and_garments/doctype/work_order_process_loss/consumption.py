# Copyright (c) 2026, Aravind and contributors
# For license information, please see license.txt

"""Yarn consumption including correcting Material Issues. Pure logic, no frappe import."""

import re


def corrected_consumption(consumed_qty, manufactured_qty, correction_qty, net_sent_qty):
	"""Return the yarn consumed by a work order for one raw item.

	consumed_qty      Work Order Item.consumed_qty. ERPNext rebuilds it from Manufacture
	                  entries, so a manually added correction can vanish when another entry
	                  (e.g. a yarn return) is submitted. It may or may not include the correction.
	manufactured_qty  consumed by the Manufacture entries themselves
	correction_qty    issued by the Material Issues listed as corrections
	net_sent_qty      sent minus returned

	The larger of the stored and rebuilt figures is used, so a correction already present
	in consumed_qty is not counted twice. The top-up stops at net_sent_qty: a correction
	issues whatever was left in WIP, part of which may have been returned later.
	"""
	if correction_qty <= 0:
		return consumed_qty

	topped_up = min(manufactured_qty + correction_qty, max(net_sent_qty, manufactured_qty))
	return round(max(consumed_qty, topped_up), 6)


def mentions_work_order(text, work_order):
	"""True if text names exactly this work order, not a longer one (WO/26/1309 vs WO/26/13090)."""
	return bool(re.search(rf"(?<![\w/-]){re.escape(work_order)}(?![\w/-])", text or ""))
