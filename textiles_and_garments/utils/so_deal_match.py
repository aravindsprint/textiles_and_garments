"""Compare a Sales Order's lines with the CRM Deal it is made from (pure logic, no site needed)."""

from collections import defaultdict


def _by_item(lines):
	"""{item: sorted [(qty, rate), ...]}, so that the order of the rows does not matter."""
	items = defaultdict(list)
	for item, qty, rate in lines:
		items[item].append((round(float(qty or 0), 3), round(float(rate or 0), 2)))
	return {item: sorted(rows) for item, rows in items.items()}


def _text(rows):
	return " + ".join(f"qty {qty:g}, rate {rate:.2f}" for qty, rate in rows) if rows else "not there"


def differences(deal_lines, order_lines):
	"""One text per item whose (item, qty, rate) lines differ; qty and rate are in the stock UOM."""
	deal, order = _by_item(deal_lines), _by_item(order_lines)
	return [
		f"{item}: Deal: {_text(deal.get(item))}; Sales Order: {_text(order.get(item))}"
		for item in dict.fromkeys([*deal, *order])
		if deal.get(item) != order.get(item)
	]
