"""The ERPNext item behind each product row of a CRM Deal."""

import frappe


def item_codes(products):
	"""One item code per row, in order (None for an empty row).

	The row's Item Code wins. Rows added from Sales One have only the CRM Product, whose
	product_code is the item. A product that is no ERPNext item stands for itself.
	"""
	products = products or []
	links = {row.get("product_code") for row in products if not row.get("custom_item_code")} - {None, ""}
	by_product = {}
	if links:
		by_product = dict(
			frappe.get_all(
				"CRM Product",
				filters={"name": ["in", list(links)]},
				fields=["name", "product_code"],
				as_list=True,
			)
		)
	return [
		row.get("custom_item_code") or by_product.get(row.get("product_code")) or row.get("product_code") or None
		for row in products
	]
