"""Connections cards for the FLEXTRA annual certificate.

The link chain is Sales Invoice -> Hang Tag Request -> FLEXTRA Customer
Certificate (one certificate per customer per year, shared by all that year's
requests). Both links are stored on the Hang Tag Request, so the certificate
and the invoice could not show which requests use them.

This adds two custom Links (the same rows Customize Form -> Links creates):
  - FLEXTRA Customer Certificate: Hang Tag Requests that use the certificate
  - Sales Invoice: Hang Tag Requests made against the invoice

Idempotent: a link that already exists is left as it is. No data changes.
"""

import frappe

GROUP = "FLEXTRA"

LINKS = [
	# (parent doctype, linked doctype, field on the linked doctype)
	("FLEXTRA Customer Certificate", "Hang Tag Request", "custom_flextra_customer_certificate"),
	("Sales Invoice", "Hang Tag Request", "sales_invoice"),
]


def _field_exists(doctype, fieldname):
	return frappe.db.exists("DocField", {"parent": doctype, "fieldname": fieldname}) or frappe.db.exists(
		"Custom Field", {"dt": doctype, "fieldname": fieldname}
	)


def execute():
	for parent, link_doctype, link_fieldname in LINKS:
		if not (frappe.db.exists("DocType", parent) and frappe.db.exists("DocType", link_doctype)):
			continue
		if not _field_exists(link_doctype, link_fieldname):
			continue
		if frappe.db.exists(
			"DocType Link",
			{"parent": parent, "link_doctype": link_doctype, "link_fieldname": link_fieldname},
		):
			continue

		idx = (frappe.db.get_value("DocType Link", {"parent": parent}, "max(idx)") or 0) + 1
		frappe.get_doc(
			{
				"doctype": "DocType Link",
				"name": frappe.generate_hash(length=10),
				"parent": parent,
				"parenttype": "DocType",
				"parentfield": "links",
				"idx": idx,
				"link_doctype": link_doctype,
				"link_fieldname": link_fieldname,
				"group": GROUP,
				"custom": 1,
			}
		).db_insert()
		frappe.clear_cache(doctype=parent)
