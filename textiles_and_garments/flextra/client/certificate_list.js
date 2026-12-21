// FLEXTRA Customer Certificate – list view bulk action.
// Installed as a Client Script by patches/setup_flextra_annual_certificate.py.
frappe.listview_settings["FLEXTRA Customer Certificate"] = Object.assign(
	frappe.listview_settings["FLEXTRA Customer Certificate"] || {}, {
	onload(listview) {
		const roles = frappe.user_roles || [];
		if (!(roles.includes("FLEXTRA Manager") || roles.includes("System Manager"))) return;
		listview.page.add_inner_button(__("Bulk Generate for Year"), () => {
			frappe.prompt([
				{ fieldname: "year", fieldtype: "Int", label: __("Certificate Year"), reqd: 1,
				  default: new Date().getFullYear() + 1 },
				{ fieldname: "activate_after", fieldtype: "Check", label: __("Also activate them"), default: 0,
				  description: __("Only customers whose Brand Adoption is 'Tag Programme Active' with an agreement date are included.") },
			], (v) => {
				frappe.call({
					method: "textiles_and_garments.flextra.certificate.bulk_generate",
					args: v, freeze: true, freeze_message: __("Generating certificates…"),
				}).then((r) => {
					const m = r.message || {};
					const fails = (m.failed || []).map((f) => `<li>${frappe.utils.escape_html(f.customer)}: ${frappe.utils.escape_html(f.error)}</li>`).join("");
					frappe.msgprint({
						title: __("Bulk generation for {0}", [v.year]),
						indicator: (m.failed || []).length ? "orange" : "green",
						message: `${__("Created")}: ${(m.created || []).length}<br>
							${__("Generated")}: ${(m.generated || []).length}<br>
							${__("Activated")}: ${(m.activated || []).length}<br>
							${__("Skipped (revoked)")}: ${(m.skipped || []).length}<br>
							${__("Failed")}: ${(m.failed || []).length}${fails ? `<ul>${fails}</ul>` : ""}`,
					});
					listview.refresh();
				});
			}, __("Bulk Generate Annual Certificates"), __("Generate"));
		});
	},
});
