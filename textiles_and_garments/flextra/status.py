"""Pure helpers (no frappe import) so they can be unit-tested without a site."""

import re
import secrets
from datetime import date

TOKEN_BYTES = 12  # -> 16 url-safe characters, short enough for a small QR
TOKEN_RE = re.compile(r"^[A-Za-z0-9_-]{16,64}$")
PAGE_PREFIX = "c"  # public page lives at /c/<token>

VALID = "valid"
EXPIRED = "expired"
REVOKED = "revoked"
NOT_YET_VALID = "not_yet_valid"
NOT_FOUND = "not_found"


def new_token() -> str:
	return secrets.token_urlsafe(TOKEN_BYTES)


def is_token(value) -> bool:
	return bool(value) and bool(TOKEN_RE.match(value))


def page_url(base_url: str, token: str) -> str:
	return f"{(base_url or '').rstrip('/')}/{PAGE_PREFIX}/{token}"


def token_from_path(path: str):
	"""'c/<token>' (leading/trailing slashes already stripped) -> token, else None."""
	parts = (path or "").strip("/").split("/")
	if len(parts) == 2 and parts[0] == PAGE_PREFIX and is_token(parts[1]):
		return parts[1]
	return None


def _as_date(value):
	if value is None or isinstance(value, date):
		return value
	return date.fromisoformat(str(value)[:10])


def certificate_state(certificate_status, valid_from, valid_until, today) -> str:
	"""Live status shown on the public page.

	Draft (never activated) certificates are reported as not found, so an
	unissued certificate cannot be confirmed by anyone holding its link.
	"""
	if certificate_status == "Revoked":
		return REVOKED
	if certificate_status != "Active":
		return NOT_FOUND
	today = _as_date(today)
	valid_from, valid_until = _as_date(valid_from), _as_date(valid_until)
	if valid_from and today < valid_from:
		return NOT_YET_VALID
	if valid_until and today > valid_until:
		return EXPIRED
	return VALID


def year_end(year) -> str:
	return f"{int(year)}-12-31"
