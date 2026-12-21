"""Public certificate page at /c/<token> (registered via the page_renderer hook).

Rendered live from the FLEXTRA Customer Certificate on every request, so it
always shows the current status. Self-contained HTML: no site navbar, no login,
no cookies needed, safe to proxy from certificates.goflextra.com.
"""

import frappe
from frappe.utils import format_date
from frappe.website.page_renderers.base_renderer import BaseRenderer

from textiles_and_garments.flextra.certificate import get_public_context
from textiles_and_garments.flextra.status import token_from_path

TEMPLATE = "textiles_and_garments/templates/flextra/certificate_page.html"
SEAL_URL = "https://erp.pranera.in/files/20b6a52.png"

STATES = {
	"valid": ("Valid", "This certificate is valid today."),
	"expired": ("Expired", "This certificate's validity year has ended."),
	"revoked": ("Revoked", "This certificate has been revoked by FLEXTRA and is no longer valid."),
	"not_yet_valid": ("Not yet valid", "This certificate becomes valid on {valid_from}."),
	"not_found": ("Not found", "No FLEXTRA certificate matches this code."),
}


class CertificatePage(BaseRenderer):
	def can_render(self):
		return token_from_path(self.path) is not None

	def render(self):
		frappe.local.no_cache = 1
		ctx = get_public_context(token_from_path(self.path))
		label, message = STATES[ctx.state]
		fmt = lambda d: format_date(d, "dd MMM yyyy") if d else ""
		ctx.update(
			status_label=label,
			status_message=message.format(valid_from=fmt(ctx.get("valid_from"))),
			valid_from_display=fmt(ctx.get("valid_from")),
			valid_until_display=fmt(ctx.get("valid_until")),
			issued_on_display=fmt(ctx.get("issued_on")),
			checked_on_display=fmt(ctx.checked_on),
			seal_url=SEAL_URL,
		)
		html = frappe.render_template(TEMPLATE, ctx)
		return self.build_response(
			html,
			404 if ctx.state == "not_found" else 200,
			{
				"Cache-Control": "no-store, max-age=0",
				"X-Robots-Tag": "noindex, nofollow",
				"Referrer-Policy": "no-referrer",
			},
		)
