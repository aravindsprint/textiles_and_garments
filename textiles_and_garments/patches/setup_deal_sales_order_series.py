"""Install the CRM Form Script that limits a deal's Sales Order series by fabric and qty.

Idempotent: to roll out a changed script, bump the patch line in patches.txt.
"""

import frappe

NAME = "Sales Order Series by Fabric Qty"


def execute():
	if not frappe.db.exists("DocType", "CRM Form Script"):
		return
	path = frappe.get_app_path("textiles_and_garments", "public", "js", "crm_deal_sales_order_series.js")
	script = frappe.read_file(path, raise_not_found=True)
	if frappe.db.exists("CRM Form Script", NAME):
		frappe.db.set_value("CRM Form Script", NAME, "script", script)
		return
	frappe.get_doc(
		{"doctype": "CRM Form Script", "dt": "CRM Deal", "view": "Form", "enabled": 1, "script": script}
	).insert(set_name=NAME, ignore_permissions=True)
