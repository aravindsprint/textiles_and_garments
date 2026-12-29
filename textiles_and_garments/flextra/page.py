"""Public certificate page at /c/<token> (registered via the page_renderer hook).

Rendered live from the FLEXTRA Customer Certificate on every request with the
FLEXTRA-approved certificate design, so it always shows the current status.
Self-contained: no site navbar, no login, no cookies, safe to proxy from
certificates.goflextra.com (see cloudflare/certificates_worker.js).

The page's artwork and fonts are served from /c/_a/<file> by this same
renderer, so they load under the same path on erp.pranera.in and through the
Worker, and browsers cache them for a year. The page itself is never cached.
"""

import frappe
from frappe.utils import getdate
from frappe.website.page_renderers.base_renderer import BaseRenderer

from textiles_and_garments.flextra.certificate import get_public_context
from textiles_and_garments.flextra.status import (
	ASSET_PREFIX,
	NOT_FOUND,
	PAGE_PREFIX,
	asset_from_path,
	token_from_path,
)

TEMPLATE = "textiles_and_garments/templates/flextra/certificate_page.html"
NOT_FOUND_TEMPLATE = "textiles_and_garments/templates/flextra/certificate_not_found.html"

ASSET_BASE = f"/{PAGE_PREFIX}/{ASSET_PREFIX}"
ASSET_VERSION = "2027.1"  # bump when any file in public/flextra changes
ASSETS = {
	"futura-book.woff": "font/woff",
	"futura-medium.woff": "font/woff",
	"futura-bold.woff": "font/woff",
	"futura-extra.woff": "font/woff",
	"spectral-regular.woff2": "font/woff2",
	"spectral-medium.woff2": "font/woff2",
	"logo.png": "image/png",
	"heading.png": "image/png",
	"seal.png": "image/png",
}

PAGE_HEADERS = {
	"Cache-Control": "no-store, max-age=0",
	"X-Robots-Tag": "noindex, nofollow",
	"Referrer-Policy": "no-referrer",
	"X-Content-Type-Options": "nosniff",
}


def _period(valid_from, valid_until):
	"""('01 Jan', '31 Dec 2027') as in the approved design; full dates if the years differ."""
	if not (valid_from and valid_until):
		return "", ""
	start, end = getdate(valid_from), getdate(valid_until)
	return (start.strftime("%d %b") if start.year == end.year else start.strftime("%d %b %Y")), end.strftime("%d %b %Y")


class CertificatePage(BaseRenderer):
	def can_render(self):
		return token_from_path(self.path) is not None or asset_from_path(self.path, ASSETS) is not None

	def render(self):
		frappe.local.no_cache = 1
		asset = asset_from_path(self.path, ASSETS)
		if asset:
			return self._asset(asset)
		return self._certificate(token_from_path(self.path))

	# ------------------------------------------------------------ certificate
	def _certificate(self, token):
		base = {"asset_base": ASSET_BASE, "asset_version": ASSET_VERSION}
		try:
			ctx = get_public_context(token)
		except Exception:
			frappe.log_error(frappe.get_traceback(), "FLEXTRA certificate page failed")
			return self._message(
				503, base, "Certificate cannot be verified right now",
				"The certificate service is temporarily unavailable. Please try again in a few minutes.",
			)

		if ctx.state == NOT_FOUND:
			return self._message(
				404, base, "Certificate not found", "No FLEXTRA certificate matches this link.",
			)

		valid_from_display, valid_to_display = _period(ctx.valid_from, ctx.valid_until)
		html = frappe.render_template(
			TEMPLATE,
			{
				**base,
				# Only these whitelisted values reach the public page.
				"brand_name": ctx.brand_name,
				"certificate_year": ctx.year,
				"certificate_number": ctx.certificate_number,
				"valid_from_display": valid_from_display,
				"valid_to_display": valid_to_display,
				"certificate_status": ctx.state,
			},
		)
		return self.build_response(html, 200, PAGE_HEADERS)

	def _message(self, code, base, heading, message):
		html = frappe.render_template(NOT_FOUND_TEMPLATE, {**base, "heading": heading, "message": message})
		return self.build_response(html, code, PAGE_HEADERS)

	# ----------------------------------------------------------------- assets
	def _asset(self, name):
		path = frappe.get_app_path("textiles_and_garments", "public", "flextra", name)
		with open(path, "rb") as f:
			data = f.read()
		return self.build_response(
			data,
			200,
			{
				"Content-Type": ASSETS[name],
				"Cache-Control": "public, max-age=31536000, immutable",
				"X-Content-Type-Options": "nosniff",
				"Access-Control-Allow-Origin": "*",
			},
		)
