"""Pure-logic tests for the FLEXTRA annual certificate (no site needed).

Run: python -m pytest tests/test_flextra_certificate_status.py
"""

import importlib.util
import pathlib
import unittest
from datetime import date

_path = pathlib.Path(__file__).resolve().parents[1] / "textiles_and_garments" / "flextra" / "status.py"
_spec = importlib.util.spec_from_file_location("flextra_status", _path)
status = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(status)


class TestCertificateState(unittest.TestCase):
	def state(self, cert_status, today):
		return status.certificate_state(cert_status, "2027-01-01", "2027-12-31", today)

	def test_active_within_year_is_valid(self):
		self.assertEqual(self.state("Active", date(2027, 6, 1)), status.VALID)
		self.assertEqual(self.state("Active", "2027-01-01"), status.VALID)
		self.assertEqual(self.state("Active", "2027-12-31"), status.VALID)

	def test_advance_printing_is_not_yet_valid(self):
		self.assertEqual(self.state("Active", "2026-12-21"), status.NOT_YET_VALID)

	def test_year_rollover_is_expired(self):
		self.assertEqual(self.state("Active", "2028-01-01"), status.EXPIRED)

	def test_revoked_wins_over_dates(self):
		for d in ("2026-12-01", "2027-06-01", "2028-06-01"):
			self.assertEqual(self.state("Revoked", d), status.REVOKED)

	def test_draft_is_unavailable_never_valid(self):
		self.assertEqual(self.state("Draft", "2027-06-01"), status.UNAVAILABLE)
		self.assertEqual(self.state(None, "2027-06-01"), status.UNAVAILABLE)


class TestTokenAndUrl(unittest.TestCase):
	def test_token_shape(self):
		tokens = {status.new_token() for _ in range(500)}
		self.assertEqual(len(tokens), 500)
		for t in tokens:
			self.assertEqual(len(t), 16)
			self.assertTrue(status.is_token(t))

	def test_page_url_and_path_round_trip(self):
		t = status.new_token()
		url = status.page_url("https://certificates.goflextra.com/", t)
		self.assertEqual(url, f"https://certificates.goflextra.com/c/{t}")
		self.assertEqual(status.token_from_path(f"c/{t}"), t)
		self.assertEqual(status.token_from_path(f"/c/{t}/"), t)

	def test_other_paths_are_not_claimed(self):
		for p in ("", "c", "c/", "c/short", "app/c/AAAAAAAAAAAAAAAA", "c/AAAAAAAAAAAAAAAA/x",
				  "c/AAAAAAAAAAAAAAA.pdf", "HTR0001.pdf", "c/<script>aaaaaaaaaaaa"):
			self.assertIsNone(status.token_from_path(p), p)

	def test_asset_paths(self):
		allowed = {"logo.png", "seal.png"}
		self.assertEqual(status.asset_from_path("c/_a/logo.png", allowed), "logo.png")
		self.assertEqual(status.asset_from_path("/c/_a/seal.png/", allowed), "seal.png")
		for p in ("c/_a/../hooks.py", "c/_a/other.png", "c/_a", "c/_a/logo.png/x", "assets/logo.png"):
			self.assertIsNone(status.asset_from_path(p, allowed), p)
		# An asset path is never mistaken for a certificate token.
		self.assertIsNone(status.token_from_path("c/_a/logo.png"))

	def test_year_end(self):
		self.assertEqual(status.year_end(2027), "2027-12-31")
		self.assertEqual(status.year_end("2028"), "2028-12-31")


if __name__ == "__main__":
	unittest.main()
