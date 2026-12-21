"""FLEXTRA Customer Certificate: generate, retry, activate, revoke, bulk-create.

The annual certificate is a live HTML page (see page.py), not a PDF. Generation
gives the record a permanent verification token, a public page URL and a QR
image pointing at that URL. Nothing is uploaded to R2.

The page URL is stored in ``r2_certificate_url`` (labelled "Certificate Page
URL") so the existing FLEXTRA Server Scripts, which check that field before
activation, linking and tag issuance, keep working without changes.

Once a certificate has a token and URL they never change, so retries and
re-generation always produce the same QR destination for that customer-year.
"""

import io

import frappe
from frappe import _
from frappe.utils import cint, now_datetime, today

from textiles_and_garments.flextra.status import (
	certificate_state,
	is_token,
	new_token,
	page_url,
)

DT = "FLEXTRA Customer Certificate"
SETTINGS = "FLEXTRA Settings"
GENERATE_ROLES = {"FLEXTRA Manager", "System Manager"}
REVOKE_ROLE = "System Manager"
DEFAULT_BASE_URL = "https://certificates.goflextra.com"


# ------------------------------------------------------------------ settings
def get_settings():
	return frappe.get_cached_doc(SETTINGS)


def public_base_url():
	return (get_settings().get("public_base_url") or DEFAULT_BASE_URL).rstrip("/")


def _require_role(roles, action):
	roles = {roles} if isinstance(roles, str) else set(roles)
	if not roles.intersection(frappe.get_roles()):
		frappe.throw(_("You are not permitted to {0} FLEXTRA certificates.").format(action), frappe.PermissionError)


# ---------------------------------------------------------------- doc events
def validate(doc, method=None):
	"""Runs after the 'FLEXTRA Annual Certificate Validation' Server Script."""
	before = doc.get_doc_before_save() if not doc.is_new() else None

	# The token is the QR destination: it can be set once and never changed.
	if before and before.get("verification_token") and doc.get("verification_token") != before.verification_token:
		frappe.throw(_("The verification token cannot be changed once the QR code has been generated."))
	if before and before.get("r2_certificate_url") and doc.get("r2_certificate_url") != before.r2_certificate_url:
		frappe.throw(_("The certificate page URL cannot be changed once the QR code has been generated."))

	became_revoked = doc.certificate_status == "Revoked" and (not before or before.certificate_status != "Revoked")
	if became_revoked and REVOKE_ROLE not in frappe.get_roles():
		frappe.throw(_("Only a System Manager can revoke a FLEXTRA certificate."), frappe.PermissionError)


# ---------------------------------------------------------------- generation
def _unique_token():
	for _i in range(5):
		token = new_token()
		if not frappe.db.exists(DT, {"verification_token": token}):
			return token
	frappe.throw(_("Could not create a unique verification token. Please retry."))


def _qr_png(data):
	import qrcode

	qr = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_H, box_size=10, border=4)
	qr.add_data(data)
	qr.make(fit=True)
	buf = io.BytesIO()
	qr.make_image(fill_color="black", back_color="white").save(buf, format="PNG")
	return buf.getvalue()


def _attach_qr(doc, url):
	# Replace any earlier QR image so retries leave exactly one attachment.
	for old in frappe.get_all(
		"File",
		filters={"attached_to_doctype": DT, "attached_to_name": doc.name, "attached_to_field": "qr_code"},
		pluck="name",
	):
		frappe.delete_doc("File", old, ignore_permissions=True, force=True)

	file_doc = frappe.get_doc({
		"doctype": "File",
		"file_name": f"flextra-qr-{doc.name}.png",
		"attached_to_doctype": DT,
		"attached_to_name": doc.name,
		"attached_to_field": "qr_code",
		"is_private": 0,
		"content": _qr_png(url),
	})
	file_doc.save(ignore_permissions=True)
	return file_doc.file_url


def generate_doc(doc):
	"""Give the certificate its token, page URL and QR. Idempotent."""
	if doc.certificate_status == "Revoked":
		frappe.throw(_("A revoked certificate cannot be regenerated."))

	if not is_token(doc.get("verification_token")):
		doc.verification_token = _unique_token()
	# Never move an existing QR destination, even if the base URL setting changes.
	url = doc.get("r2_certificate_url") or page_url(public_base_url(), doc.verification_token)

	doc.qr_code = _attach_qr(doc, url)
	doc.r2_certificate_url = url
	doc.certificate_pdf = None
	doc.issued_on = doc.issued_on or today()
	doc.generated_on = now_datetime()
	doc.generation_status = "Generated"
	doc.generation_error = None
	doc.flags.ignore_permissions = True
	doc.save()
	return doc


def _record_failure(name, error):
	frappe.db.set_value(
		DT, name, {"generation_status": "Failed", "generation_error": str(error)[:1000]}, update_modified=False
	)


@frappe.whitelist()
def generate(name):
	"""Generate or retry. Failures are recorded on the record, not lost."""
	_require_role(GENERATE_ROLES, "generate")
	doc = frappe.get_doc(DT, name)
	try:
		generate_doc(doc)
	except Exception as e:
		frappe.db.rollback()
		frappe.log_error(frappe.get_traceback(), f"FLEXTRA certificate generation failed: {name}")
		_record_failure(name, e)
		frappe.db.commit()
		frappe.throw(_("Generation failed: {0}. The error is saved on the certificate; use Retry.").format(e))
	return {"qr_code": doc.qr_code, "url": doc.r2_certificate_url}


@frappe.whitelist()
def activate(name):
	_require_role(GENERATE_ROLES, "activate")
	doc = frappe.get_doc(DT, name)
	if doc.certificate_status == "Active":
		return doc.certificate_status
	doc.certificate_status = "Active"
	doc.flags.ignore_permissions = True
	doc.save()  # Server Script checks Brand Adoption + generation
	return doc.certificate_status


@frappe.whitelist()
def revoke(name, reason):
	_require_role(REVOKE_ROLE, "revoke")
	if not (reason or "").strip():
		frappe.throw(_("Enter a revocation reason."))
	doc = frappe.get_doc(DT, name)
	doc.certificate_status = "Revoked"
	doc.revocation_reason = reason.strip()
	doc.flags.ignore_permissions = True
	doc.save()
	return doc.certificate_status


# ---------------------------------------------------------------------- bulk
def _eligible_customers():
	return frappe.get_all(
		"FLEXTRA Brand Adoption",
		filters={"adoption_stage": "Tag Programme Active", "agreement_date": ["is", "set"]},
		pluck="customer",
		order_by="customer asc",
	)


@frappe.whitelist()
def bulk_generate(year, activate_after=0):
	"""Create (if missing), generate and optionally activate certificates for
	every customer whose Brand Adoption has the tag programme active."""
	_require_role(GENERATE_ROLES, "generate")
	year = cint(year)
	if year < 2027:
		frappe.throw(_("Enter a certificate year from 2027 onward."))
	activate_after = cint(activate_after)

	result = {"created": [], "generated": [], "activated": [], "skipped": [], "failed": []}
	for customer in _eligible_customers():
		frappe.db.savepoint("flextra_bulk")
		name = frappe.db.get_value(DT, {"customer": customer, "certificate_year": year})
		try:
			if name:
				doc = frappe.get_doc(DT, name)
			else:
				doc = frappe.get_doc({"doctype": DT, "customer": customer, "certificate_year": year})
				doc.flags.ignore_permissions = True
				doc.insert()
				result["created"].append(doc.name)
			doc.flags.ignore_permissions = True

			if doc.certificate_status == "Revoked":
				result["skipped"].append({"certificate": doc.name, "customer": customer, "reason": "Revoked"})
				continue
			if doc.generation_status != "Generated":
				generate_doc(doc)
				result["generated"].append(doc.name)
			if activate_after and doc.certificate_status == "Draft":
				doc.certificate_status = "Active"
				doc.save()
				result["activated"].append(doc.name)
		except Exception as e:
			frappe.db.rollback(save_point="flextra_bulk")
			frappe.log_error(frappe.get_traceback(), f"FLEXTRA bulk certificate failed: {customer} {year}")
			if name:
				_record_failure(name, e)
			result["failed"].append({"customer": customer, "certificate": name, "error": str(e)[:300]})
	frappe.db.commit()
	return result


# --------------------------------------------------------------- public page
def get_public_context(token):
	"""Everything the public page shows. Looked up by token only, never by name."""
	ctx = frappe._dict(state="not_found", checked_on=today())
	if not is_token(token):
		return ctx
	cert = frappe.db.get_value(
		DT,
		{"verification_token": token},
		["name", "customer", "brand_adoption", "certificate_year", "valid_from", "valid_until", "issued_on",
		 "certificate_status"],
		as_dict=True,
	)
	if not cert:
		return ctx
	ctx.state = certificate_state(cert.certificate_status, cert.valid_from, cert.valid_until, ctx.checked_on)
	if ctx.state == "not_found":
		return ctx

	brand = None
	if cert.brand_adoption:
		brand = frappe.db.get_value("FLEXTRA Brand Adoption", cert.brand_adoption, "brand_name")
	ctx.update(
		certificate_number=cert.name,
		brand_name=(brand or "").strip() or frappe.db.get_value("Customer", cert.customer, "customer_name") or cert.customer,
		year=cert.certificate_year,
		valid_from=cert.valid_from,
		valid_until=cert.valid_until,
		issued_on=cert.issued_on,
	)
	return ctx
