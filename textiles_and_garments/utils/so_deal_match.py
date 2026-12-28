"""Compare a Sales Order's lines with the CRM Deal it is made from (pure logic, no site needed).

Each line's item must be the same and its qty within QTY_TOLERANCE_PERCENT. The rate may differ.
"""

from collections import defaultdict

QTY_TOLERANCE_PERCENT = 5


def _by_item(lines):
	"""{item: sorted [qty, ...]}, so that the order of the rows does not matter."""
	items = defaultdict(list)
	for item, qty in lines:
		items[item].append(round(float(qty or 0), 3))
	return {item: sorted(rows) for item, rows in items.items()}


def _within(deal_qty, order_qty):
	# Rounded, so that exactly 5% passes whatever the float error
	return round(abs(order_qty - deal_qty), 3) <= round(abs(deal_qty) * QTY_TOLERANCE_PERCENT / 100, 3)


def _same(deal_rows, order_rows):
	"""Line by line: quantities of a repeated item are never added together."""
	return len(deal_rows) == len(order_rows) and all(map(_within, deal_rows, order_rows))


def _text(rows):
	return " + ".join(f"qty {qty:.3f}".rstrip("0").rstrip(".") for qty in rows) if rows else "not there"


def differences(deal_lines, order_lines):
	"""One text per item whose (item, qty) lines do not match; qty is in the stock UOM."""
	deal, order = _by_item(deal_lines), _by_item(order_lines)
	return [
		f"{item}: Deal: {_text(deal.get(item))}; Sales Order: {_text(order.get(item))}"
		for item in dict.fromkeys([*deal, *order])
		if not _same(deal.get(item, []), order.get(item, []))
	]
