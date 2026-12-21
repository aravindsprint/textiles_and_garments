# Copyright (c) 2026, Aravind and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.model.document import Document


class FLEXTRASettings(Document):
	def validate(self):
		url = (self.public_base_url or "").strip().rstrip("/")
		if not url.startswith("https://"):
			frappe.throw(_("Public Certificate Base URL must start with https://"))
		self.public_base_url = url
		if self.annual_certificate_mode == "Pilot Customers Only" and not self.pilot_customers:
			frappe.throw(_("Add at least one pilot customer, or choose another mode."))


def uses_annual_certificate(customer):
	"""True when new Hang Tag Requests for this customer use the annual certificate."""
	s = frappe.get_cached_doc("FLEXTRA Settings")
	mode = s.annual_certificate_mode or "Off"
	if mode == "All Customers":
		return True
	if mode == "Pilot Customers Only":
		return bool(customer) and customer in {row.customer for row in s.pilot_customers}
	return False
