// CRM Form Script "Sales Order Series by Fabric Qty" (CRM Deal), installed by
// patches/setup_deal_sales_order_series.py. The rule itself is in utils/so_series_rule.py.
class CRMDeal {
	async onLoad() {
		await this.applySalesOrderSeries()
	}

	async onSave() {
		await this.applySalesOrderSeries()
	}

	// Tells the user at once; the server refuses the save (utils/deal_duplicate_items.py)
	warnDuplicateItem(idx) {
		const code = (row) => row.custom_item_code || row.product_code
		const products = this.doc.products || []
		const added = products.find((row) => row.idx === idx)
		if (!added || !code(added)) return
		const other = products.find((row) => row !== added && code(row) === code(added))
		if (other) {
			toast.error(__('{0} is already in row {1}. The same item can be added only once.', [code(added), other.idx]))
		}
	}

	// clearInvalid only when the products change: opening or saving an old deal keeps its series
	async applySalesOrderSeries(clearInvalid = false) {
		const field = 'custom_sales_order_naming_series'
		const request = (this.seriesRequest = (this.seriesRequest || 0) + 1)
		let result
		try {
			result = await call('textiles_and_garments.api.crm.get_deal_sales_order_series', {
				products: (this.doc.products || []).map((row) => ({
					custom_item_code: row.custom_item_code,
					product_code: row.product_code,
					qty: row.qty,
				})),
			})
		} catch (error) {
			// Never block the deal on this: the server checks again when the order is created
			console.error(error)
			return
		}
		// The products changed again while this was loading
		if (request !== this.seriesRequest) return

		if (!result.restricted) {
			this.removeFieldProperty(field, 'options')
			return
		}
		this.setFieldProperty(field, 'options', result.series.join('\n'))
		if (clearInvalid && this.doc[field] && !result.series.includes(this.doc[field])) {
			this.doc[field] = ''
			toast.warning(__('Please select the Sales Order Naming Series again: {0}', [result.series.join(', ')]))
		}
	}
}

class CRMProducts {
	products_add() {
		this.doc.trigger('applySalesOrderSeries', true)
	}

	products_remove() {
		this.doc.trigger('applySalesOrderSeries', true)
	}

	product_code() {
		this.doc.trigger('warnDuplicateItem', this.currentRowIdx)
		this.doc.trigger('applySalesOrderSeries', true)
	}

	custom_item_code() {
		this.doc.trigger('warnDuplicateItem', this.currentRowIdx)
		this.doc.trigger('applySalesOrderSeries', true)
	}

	qty() {
		this.doc.trigger('applySalesOrderSeries', true)
	}
}
