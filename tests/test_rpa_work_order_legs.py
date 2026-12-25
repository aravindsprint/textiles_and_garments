"""
Work Order qty check of Roll Pick Assignment: which other assignments count.
Run without a site:  python -m pytest tests/test_rpa_work_order_legs.py
"""

import importlib.util
import pathlib
import sys
import types

import pytest


class _D(dict):
	__getattr__ = dict.get


BUILDINGS = {
	"NAP_E1/GF/D10 - PSS": "NAP",
	"NAP_E1/GF/D02 - PSS": "NAP",
	"In Transit - JV - PSS": "JV_WAREHOUSE",
	"JV/A101(INWARD) - PSS - PSS": "JV_WAREHOUSE",
	"JV/QR03 - PSS": "JV_WAREHOUSE",
	"IN TRANSIT  - PRANERA DYEING (SATHIYA) - PSS": "SATHIYA PROCESS",
	"DYE/UNDER DYEING (SATHIYA) (WIP) - PSS": "SATHIYA PROCESS",
	"DYE/LOT SECTION (SATHIYA) - PSS": "SATHIYA PROCESS",
	"IN TRANSIT  - PRANERA DYEING - PSS": "OM SAKTHI DYEING",
}
NAP, STAGING = "NAP_E1/GF/D10 - PSS", "NAP_E1/GF/D02 - PSS"
JV_TRANSIT, JV_BIN = "In Transit - JV - PSS", "JV/A101(INWARD) - PSS - PSS"
SATHIYA_TRANSIT = "IN TRANSIT  - PRANERA DYEING (SATHIYA) - PSS"
SATHIYA_WIP = "DYE/UNDER DYEING (SATHIYA) (WIP) - PSS"
OMS = "IN TRANSIT  - PRANERA DYEING - PSS"


@pytest.fixture
def rpa(monkeypatch):
	frappe = types.ModuleType("frappe")
	frappe._ = lambda s: s
	frappe.whitelist = lambda *a, **k: (lambda f: f)
	frappe.rows = []
	frappe.db = types.SimpleNamespace(has_column=lambda *a: True, sql=lambda *a, **k: frappe.rows)
	frappe.get_all = lambda dt, filters, fields: [
		_D(name=w, building=BUILDINGS.get(w)) for w in filters["name"][1]
	]
	model, document = types.ModuleType("frappe.model"), types.ModuleType("frappe.model.document")
	document.Document = object
	utils = types.ModuleType("frappe.utils")
	utils.cint, utils.flt = int, lambda v, p=None: round(float(v or 0), p or 9)
	for m in (frappe, model, document, utils):
		monkeypatch.setitem(sys.modules, m.__name__, m)

	path = (
		pathlib.Path(__file__).resolve().parents[1]
		/ "textiles_and_garments/textiles_and_garments/doctype/roll_pick_assignment/roll_pick_assignment.py"
	)
	spec = importlib.util.spec_from_file_location("rpa_under_test", path)
	mod = importlib.util.module_from_spec(spec)
	spec.loader.exec_module(mod)
	return mod


def assigned(rpa, other, this):
	rpa.frappe.rows = [_D(item="GKF11807", qty=3870, source_warehouse=other[0], target_warehouse=other[1])]
	return rpa.get_work_order_assigned_qty(
		"WO/26/13924", source_warehouses=[this[0]], target_warehouse=this[1]
	).get("GKF11807", 0)


@pytest.mark.parametrize(
	"other, this, counted",
	[
		# WO/26/13924: RPA-2801 took it NAP -> JV, OR/26/00282 takes it on to Sathiya
		((NAP, JV_TRANSIT), (JV_BIN, SATHIYA_WIP), 0),
		((JV_BIN, SATHIYA_WIP), (NAP, JV_TRANSIT), 0),  # created in the other order
		((NAP, STAGING), (STAGING, SATHIYA_TRANSIT), 0),  # staged inside NAP first
		# still counted
		((NAP, JV_TRANSIT), (NAP, JV_TRANSIT), 3870),  # duplicate of the same hop
		((NAP, STAGING), (NAP, STAGING), 3870),  # duplicate inside one building
		((JV_BIN, SATHIYA_TRANSIT), (JV_BIN, SATHIYA_WIP), 3870),  # same dye house, other warehouse
		((NAP, SATHIYA_TRANSIT), (JV_BIN, SATHIYA_WIP), 3870),  # already sent direct from NAP
		((NAP, OMS), (NAP, SATHIYA_TRANSIT), 3870),  # same fabric to two dye houses
		(("unknown", "also unknown"), (JV_BIN, SATHIYA_WIP), 3870),  # no Building set
	],
)
def test_only_consecutive_hops_are_left_out(rpa, other, this, counted):
	assert assigned(rpa, other, this) == counted


def test_without_warehouses_everything_counts(rpa):
	rpa.frappe.rows = [_D(item="A", qty=5, source_warehouse=NAP, target_warehouse=JV_TRANSIT)]
	assert rpa.get_work_order_assigned_qty("WO") == {"A": 5}


def test_split_picks_of_one_item_are_summed(rpa):
	rpa.frappe.rows = [
		_D(item="A", qty=5, source_warehouse=NAP, target_warehouse=SATHIYA_TRANSIT),
		_D(item="A", qty=7, source_warehouse=JV_BIN, target_warehouse=SATHIYA_WIP),
	]
	assert rpa.get_work_order_assigned_qty(
		"WO", source_warehouses=[NAP], target_warehouse=SATHIYA_WIP
	) == {"A": 12}
