"""FLEXTRA annual customer certificate (live HTML page) – site setup.

Idempotent – safe to re-run (bump the patch line in patches.txt to re-run).
Changes nothing for existing Hang Tag Requests while FLEXTRA Settings is Off.

* seeds FLEXTRA Settings (mode Off, public base URL)
* FLEXTRA Customer Certificate (custom DocType): adds hidden verification_token,
  hides certificate_pdf, relabels r2_certificate_url "Certificate Page URL"
* FLEXTRA Brand Adoption (custom DocType): adds brand_name
* Hang Tag Request: adds custom_flextra_uses_annual_certificate
* lets FLEXTRA Manager create/write certificates (revoke stays System Manager,
  enforced in flextra/certificate.py)
* installs the form/list Client Scripts (custom DocTypes ignore doctype_js hooks)
* "Tags" print format: annual requests print the annual QR and certificate number
"""

import os

import frappe
from frappe.custom.doctype.custom_field.custom_field import create_custom_fields

CERT = "FLEXTRA Customer Certificate"
ADOPTION = "FLEXTRA Brand Adoption"
TAG_PRINT_FORMAT = "Tags"
ANNUAL_FLAG = "custom_flextra_uses_annual_certificate"


def execute():
	frappe.reload_doc("textiles_and_garments", "doctype", "flextra_pilot_customer")
	frappe.reload_doc("textiles_and_garments", "doctype", "flextra_settings")

	seed_settings()
	if frappe.db.exists("DocType", CERT):
		update_certificate_doctype()
		grant_manager_permissions()
		install_client_scripts()
	if frappe.db.exists("DocType", ADOPTION):
		upsert_docfield(ADOPTION, {
			"fieldname": "brand_name", "fieldtype": "Data", "label": "Brand Name (on Certificate)",
			"description": "Printed on the FLEXTRA annual certificate. Leave blank to print the customer name.",
		}, after="partner_name")
	add_hang_tag_request_field()
	update_tag_print_format()
	frappe.clear_cache()


def seed_settings():
	s = frappe.get_single("FLEXTRA Settings")
	s.annual_certificate_mode = s.annual_certificate_mode or "Off"
	s.public_base_url = s.public_base_url or "https://certificates.goflextra.com"
	s.flags.ignore_permissions = True
	s.save()


def upsert_docfield(doctype, props, after=None):
	"""Add or update a field on a custom (UI-built) DocType."""
	dt = frappe.get_doc("DocType", doctype)
	existing = next((f for f in dt.fields if f.fieldname == props["fieldname"]), None)
	if existing:
		existing.update(props)
	else:
		row = dt.append("fields", props)
		fields = [f for f in dt.fields if f is not row]
		pos = next((i + 1 for i, f in enumerate(fields) if f.fieldname == after), len(fields))
		fields.insert(pos, row)
		for i, f in enumerate(fields, start=1):
			f.idx = i
		dt.fields = fields
	dt.flags.ignore_permissions = True
	dt.save()


def update_certificate_doctype():
	upsert_docfield(CERT, {
		"fieldname": "verification_token", "fieldtype": "Data", "label": "Verification Token",
		"hidden": 1, "read_only": 1, "unique": 1, "no_copy": 1,
	}, after="customer_year_key")
	upsert_docfield(CERT, {"fieldname": "certificate_pdf", "hidden": 1})
	upsert_docfield(CERT, {"fieldname": "r2_certificate_url", "label": "Certificate Page URL"})


def grant_manager_permissions():
	perm = frappe.db.get_value("Custom DocPerm", {"parent": CERT, "role": "FLEXTRA Manager", "permlevel": 0})
	if perm:
		frappe.db.set_value("Custom DocPerm", perm, {"read": 1, "write": 1, "create": 1})
	else:
		frappe.get_doc({
			"doctype": "Custom DocPerm", "parent": CERT, "parenttype": "DocType", "parentfield": "permissions",
			"role": "FLEXTRA Manager", "permlevel": 0, "select": 1, "read": 1, "write": 1, "create": 1,
			"report": 1, "export": 1, "print": 1,
		}).insert(ignore_permissions=True)
	frappe.clear_cache(doctype=CERT)


def _read_client(fname):
	path = os.path.join(frappe.get_app_path("textiles_and_garments", "flextra", "client"), fname)
	with open(path) as f:
		return f.read()


def install_client_scripts():
	for name, view, fname in (
		("FLEXTRA Customer Certificate - Actions", "Form", "certificate_form.js"),
		("FLEXTRA Customer Certificate - Bulk", "List", "certificate_list.js"),
	):
		cs = frappe.get_doc("Client Script", name) if frappe.db.exists("Client Script", name) else frappe.new_doc("Client Script")
		cs.update({"name": name, "dt": CERT, "view": view, "enabled": 1, "script": _read_client(fname)})
		if cs.is_new():
			cs.name = name
			cs.insert(ignore_permissions=True, set_name=name)
		else:
			cs.save(ignore_permissions=True)


def add_hang_tag_request_field():
	create_custom_fields({
		"Hang Tag Request": [{
			"fieldname": ANNUAL_FLAG, "fieldtype": "Check", "label": "Uses Annual Certificate",
			"insert_after": "custom_flextra_certificate_year", "read_only": 1, "no_copy": 1,
			"description": "Set from FLEXTRA Settings when the request is saved. Submitted requests keep their value.",
		}]
	}, update=True)


def update_tag_print_format():
	if not frappe.db.exists("Print Format", TAG_PRINT_FORMAT):
		return
	html = frappe.db.get_value("Print Format", TAG_PRINT_FORMAT, "html") or ""
	if ANNUAL_FLAG in html:
		return  # already updated
	old_wrapper = '<div class="tag-wrapper">'
	old_src = "{{ frappe.utils.get_url() }}{{ doc.qr_code }}"
	old_name = '<div class="doc-name">{{ doc.name }}</div>'
	if not all(s in html for s in (old_wrapper, old_src, old_name)):
		frappe.log_error(
			"Tags print format layout changed; annual certificate QR/number not added. Update it by hand.",
			"FLEXTRA annual certificate patch",
		)
		return
	html = html.replace(
		old_wrapper,
		old_wrapper + f"\n    {{% set annual = doc.{ANNUAL_FLAG} and doc.custom_flextra_annual_qr_code %}}", 1,
	)
	html = html.replace(
		old_src, "{{ frappe.utils.get_url() }}{{ doc.custom_flextra_annual_qr_code if annual else doc.qr_code }}", 1
	)
	html = html.replace(
		old_name, '<div class="doc-name">{{ doc.custom_flextra_customer_certificate if annual else doc.name }}</div>', 1
	)
	frappe.db.set_value("Print Format", TAG_PRINT_FORMAT, "html", html)
