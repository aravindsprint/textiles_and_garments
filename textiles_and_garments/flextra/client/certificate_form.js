// FLEXTRA Customer Certificate – form actions.
// Installed as a Client Script by patches/setup_flextra_annual_certificate.py
// (custom DocTypes do not load doctype_js hooks). Edit here, then re-run the patch.
const FLX = "textiles_and_garments.flextra.certificate.";

frappe.ui.form.on("FLEXTRA Customer Certificate", {
	refresh(frm) {
		if (frm.is_new()) return;
		const roles = frappe.user_roles || [];
		const can_manage = roles.includes("FLEXTRA Manager") || roles.includes("System Manager");
		const d = frm.doc;

		if (d.r2_certificate_url) {
			frm.add_custom_button(__("Open Certificate Page"), () => window.open(d.r2_certificate_url, "_blank"));
		}
		if (!can_manage || d.certificate_status === "Revoked") return;

		if (d.generation_status !== "Generated") {
			const label = d.generation_status === "Failed" ? __("Retry Generation") : __("Generate QR & Page");
			frm.add_custom_button(label, () =>
				frappe.call({ method: FLX + "generate", args: { name: d.name }, freeze: true,
					freeze_message: __("Generating…") }).then(() => frm.reload_doc())
			).addClass("btn-primary");
		}
		if (d.generation_status === "Generated" && d.certificate_status === "Draft") {
			frm.add_custom_button(__("Activate"), () =>
				frappe.confirm(__("Activate {0}? Hang Tag Requests for this customer and year will use its QR code.", [d.name]), () =>
					frappe.call({ method: FLX + "activate", args: { name: d.name }, freeze: true })
						.then(() => frm.reload_doc()))
			).addClass("btn-primary");
		}
		if (roles.includes("System Manager")) {
			frm.add_custom_button(__("Revoke"), () =>
				frappe.prompt(
					{ fieldname: "reason", fieldtype: "Small Text", label: __("Revocation Reason"), reqd: 1 },
					(v) => frappe.call({ method: FLX + "revoke", args: { name: d.name, reason: v.reason }, freeze: true })
						.then(() => frm.reload_doc()),
					__("Revoke {0}", [d.name]), __("Revoke")
				), __("Actions"));
		}
	},
});
