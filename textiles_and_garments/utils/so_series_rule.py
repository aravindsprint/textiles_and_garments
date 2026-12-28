"""Which Sales Order naming series a CRM Deal may use (pure logic, no site needed).

A deal with a line of BULK_LIMIT_KG or more of a bulk fabric may only be ordered in the
BULK_SERIES. Each line is checked on its own. Every other deal keeps the full list.
"""

import re

BULK_FABRICS = ("MARS 200 WOC", "NOVA 200", "FLOH 160", "T815", "T775")
BULK_LIMIT_KG = 300
KG_UOMS = ("kg", "kgs")  # the items are stocked in "Kgs"
BULK_SERIES = ("PTMTO/INS/26/#.", "PTMTO/RMG/26/#.")


def _fabric_key(name):
	"""'Mars 200 WOC' and 'MARS-200 woc' are the same fabric; 'MARS 200' is another one."""
	return re.sub(r"[^A-Z0-9]", "", (name or "").upper())


def _series_key(series):
	"""The series without its counter, so '/#.', '/.#' and '/.####' compare as equal."""
	return re.sub(r"[.#\s]", "", series or "").upper()


_FABRIC_KEYS = {_fabric_key(fabric) for fabric in BULK_FABRICS}
_SERIES_KEYS = {_series_key(series) for series in BULK_SERIES}


def is_bulk_fabric(name):
	return _fabric_key(name) in _FABRIC_KEYS


def is_restricted(lines):
	"""True when any one line of (fabric, uom, qty) is a bulk fabric at or above the limit.

	Lines are never added together. Collars and cuffs in Nos don't count.
	"""
	return any(
		(uom or "").strip().lower() in KG_UOMS and is_bulk_fabric(fabric) and float(qty or 0) >= BULK_LIMIT_KG
		for fabric, uom, qty in lines
	)


def bulk_options(options):
	"""The bulk series among the Sales Order's own series options, spelled as they are there."""
	return [series for series in options if _series_key(series) in _SERIES_KEYS]
