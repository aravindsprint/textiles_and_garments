"""An item may stand in only one product row of a CRM Deal (CRM Deal validate, see hooks.py)."""

from collections import defaultdict

import frappe
from frappe import _

from textiles_and_garments.utils.deal_items import item_codes


def _rows_by_item(products):
	rows = defaultdict(list)
	for row, code in zip(products or [], item_codes(products)):
		if code:
			rows[code].append(row.idx)
	return rows


def validate(doc, method=None):
	"""Refuse a repeated item. Repeats that the saved deal already had don't block other edits."""
	before = doc.get_doc_before_save()
	old = _rows_by_item(before.get("products") if before else None)
	repeated = [
		_("{0} (rows {1})").format(frappe.bold(code), ", ".join(str(idx) for idx in rows))
		for code, rows in _rows_by_item(doc.get("products")).items()
		if len(rows) > 1 and len(rows) > len(old.get(code, []))
	]
	if repeated:
		frappe.throw(
			_("The same item can be added only once in a Deal: {0}. Please change the quantity in one row instead.").format(
				", ".join(repeated)
			),
			title=_("Duplicate Item"),
		)
