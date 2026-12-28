app_name = "textiles_and_garments"
app_title = "Textiles And Garments"
app_publisher = "Aravind"
app_description = "Textiles and Garments"
app_email = "aravindsprint@gmail.com"
app_license = "mit"
# required_apps = []

from frappe.utils.logger import get_logger
# Create a custom logger for your report
logger = get_logger(module="Production Stock Report", with_more_info=False)
logger.setLevel("DEBUG")  # Capture all level

# Includes in <head>
# ------------------

# include js, css files in header of desk.html
# app_include_css = "/assets/textiles_and_garments/css/textiles_and_garments.css"
# app_include_js = "/assets/textiles_and_garments/js/textiles_and_garments.js"
app_include_js = [
    "/assets/textiles_and_garments/js/general_ledger_override.js",
    "/assets/textiles_and_garments/js/work_order.js",
    "/assets/textiles_and_garments/js/work_order_roll_qi_entry.js"
]

# include js, css files in header of web template
# web_include_css = "/assets/textiles_and_garments/css/textiles_and_garments.css"
# web_include_js = "/assets/textiles_and_garments/js/textiles_and_garments.js"

# include custom scss in every website theme (without file extension ".scss")
# website_theme_scss = "textiles_and_garments/public/scss/website"

# include js, css files in header of web form
# webform_include_js = {"doctype": "public/js/doctype.js"}
# webform_include_css = {"doctype": "public/css/doctype.css"}

# include js in page
# page_js = {"page" : "public/js/file.js"}

# include js in doctype views
doctype_js = {
    "Stock Entry": "public/js/stock_entry.js",
    "Purchase Receipt": "public/js/purchase_receipt.js",
    "Sales Invoice": "public/js/sales_invoice.js",
    "Job Card": "public/js/job_card.js",
    "Quotation": "public/js/quotation.js",
    "Work Order": "public/js/work_order.js",
    "Material Request": "public/js/material_request.js",
    "Purchase Order": "public/js/purchase_order.js",
    "Purchase Receipt": "public/js/purchase_receipt.js",
    "Subcontracting Order": "public/js/subcontracting_order.js",
    "Subcontracting Receipt": "public/js/subcontracting_receipt.js",
    "Payment Entry": "public/js/payment_entry.js",
    "Work Order Payments": "public/js/work_order_payments.js",
    "Serial and Batch Bundle": "public/js/serial_and_batch_bundle.js"
}

# FLEXTRA annual certificate: live public page at /c/<token>
page_renderer = ["textiles_and_garments.flextra.page.CertificatePage"]


# doctype_js = {"doctype" : "public/js/doctype.js"}
# doctype_list_js = {"doctype" : "public/js/doctype_list.js"}
# doctype_tree_js = {"doctype" : "public/js/doctype_tree.js"}
# doctype_calendar_js = {"doctype" : "public/js/doctype_calendar.js"}

# Svg Icons
# ------------------
# include app icons in desk
# app_include_icons = "textiles_and_garments/public/icons.svg"

# Home Pages
# ----------

# application home page (will override Website Settings)
# home_page = "login"

# website user home page (by Role)
# role_home_page = {
# 	"Role": "home_page"
# }

# Generators
# ----------

# automatically create page for each record of this doctype
# website_generators = ["Web Page"]

# Jinja
# ----------

# add methods and filters to jinja environment
jinja = {
	"methods": [
		"textiles_and_garments.textiles_and_garments.doctype.sample_movement_register.sample_movement_register.gate_pass_qr",
	],
}

# jinja = {
# 	"methods": "textiles_and_garments.utils.jinja_methods",
# 	"filters": "textiles_and_garments.utils.jinja_filters"
# }

# Installation
# ------------

# before_install = "textiles_and_garments.install.before_install"
# after_install = "textiles_and_garments.install.after_install"


# Uninstallation
# ------------

# before_uninstall = "textiles_and_garments.uninstall.before_uninstall"
# after_uninstall = "textiles_and_garments.uninstall.after_uninstall"

# Integration Setup
# ------------------
# To set up dependencies/integrations with other apps
# Name of the app being installed is passed as an argument

# before_app_install = "textiles_and_garments.utils.before_app_install"
# after_app_install = "textiles_and_garments.utils.after_app_install"

# Integration Cleanup
# -------------------
# To clean up dependencies/integrations with other apps
# Name of the app being uninstalled is passed as an argument

# before_app_uninstall = "textiles_and_garments.utils.before_app_uninstall"
# after_app_uninstall = "textiles_and_garments.utils.after_app_uninstall"

# Desk Notifications
# ------------------
# See frappe.core.notifications.get_notification_config

# notification_config = "textiles_and_garments.notifications.get_notification_config"

# Permissions
# -----------
# Permissions evaluated in scripted ways

permission_query_conditions = {
	"Sample Movement Register": "textiles_and_garments.textiles_and_garments.doctype.sample_movement_register.sample_movement_register.get_permission_query_conditions",
}

has_permission = {
	"Sample Movement Register": "textiles_and_garments.textiles_and_garments.doctype.sample_movement_register.sample_movement_register.has_permission",
}

# permission_query_conditions = {
# 	"Event": "frappe.desk.doctype.event.event.get_permission_query_conditions",
# }
#
# has_permission = {
# 	"Event": "frappe.desk.doctype.event.event.has_permission",
# }

# DocType Class
# ---------------
# Override standard doctype classes

# override_doctype_class = {
# 	"ToDo": "custom_app.overrides.CustomToDo"
# }

# Document Events
# ---------------
# Hook on document methods and events

# doc_events = {
# 	"*": {
# 		"on_update": "method",
# 		"on_cancel": "method",
# 		"on_trash": "method"
# 	}
# }





_STOCK_VALUATION_GUARD = "textiles_and_garments.stock_valuation_guard.check_voucher"
# Stock ledger integrity (see stock_integrity/README.md, clean-up of 3 Oct 2026).
# Runs after the valuation guard: ledger written, same transaction, "block" rolls back.
_STOCK_INTEGRITY = "textiles_and_garments.stock_integrity.guard.on_submit"
_STOCK_ON_SUBMIT = [_STOCK_VALUATION_GUARD, _STOCK_INTEGRITY]
_PROTECTED_CANCEL = "textiles_and_garments.stock_integrity.protect.guard_cancel"

doc_events = {
    "FLEXTRA Customer Certificate": {
        "validate": "textiles_and_garments.flextra.certificate.validate",
    },
    "CRM Deal": {
        "validate": "textiles_and_garments.utils.deal_duplicate_items.validate"
    },
    "Property Setter": {
        "on_update": "textiles_and_garments.api.crm.sync_so_series_to_deal"
    },
    "Material Request": {
        "on_submit": "textiles_and_garments.create_work_orders.on_submit"
    },
    "Stock Entry": {
        "before_validate": [
            "textiles_and_garments.fix_scrap_item_valuation.fix_scrap_item_valuation",
            "textiles_and_garments.stock_integrity.guard.snap_remainders",
        ],
        "validate": [
            "textiles_and_garments.fix_zero_outgoing_valuation.fix_zero_outgoing_valuation",
            # Roll App "Verify Rolls": one put-away per source Material Transfer
            "textiles_and_garments.api.verify_rolls.validate_verified_transfer",
        ],
        # Same guards as every other stock doctype, then the Verify Rolls
        # put-away's Roll.warehouse sync (no-op for any other Stock Entry).
        "on_submit": _STOCK_ON_SUBMIT + [
            "textiles_and_garments.api.verify_rolls.on_verified_transfer_submit",
        ],
        # Stock integrity: no Material Receipt of stock at rate 0 (MR/25/00909, fixed by SR/00035)
        "before_submit": "textiles_and_garments.stock_integrity.guard.check_zero_rate_receipt",
        "before_cancel": _PROTECTED_CANCEL,
        "on_cancel": "textiles_and_garments.api.verify_rolls.on_verified_transfer_cancel",
    },
    # Stock valuation guard: blocks submit if ERPNext values any SLE absurdly
    # (see stock_valuation_guard.py, incident BM/25/90012 of 21 Feb 2026)
    "Purchase Receipt": {"on_submit": _STOCK_ON_SUBMIT},
    "Subcontracting Receipt": {"on_submit": _STOCK_ON_SUBMIT},
    "Delivery Note": {"on_submit": _STOCK_ON_SUBMIT},
    "Sales Invoice": {
        "on_submit": _STOCK_ON_SUBMIT,
        # Delivery OTP: "OTP Verified and Delivered" = Yes only via api.otp.verify_invoice_otp
        "validate": "textiles_and_garments.api.otp.guard_otp_fields",
        "before_update_after_submit": "textiles_and_garments.api.otp.guard_otp_fields",
    },
    "Purchase Invoice": {"on_submit": _STOCK_ON_SUBMIT},
    "Stock Reconciliation": {"on_submit": _STOCK_ON_SUBMIT, "before_cancel": _PROTECTED_CANCEL},
    # Refuse reposts that would recalculate protected (clean-up) ledger lines
    "Repost Item Valuation": {"validate": "textiles_and_garments.stock_integrity.protect.guard_repost"},
    "Work Order": {
        # "on_submit": [
        # "textiles_and_garments.create_material_transfer_copy.on_submit",
        # "textiles_and_garments.create_material_transfer_copy.create_material_transfer_copy"
        # ]
    },
    "WhatsApp Message": {
        "after_insert": "textiles_and_garments.utils.webhook.on_whatsapp_message_insert",
        "on_update": "textiles_and_garments.utils.webhook.on_whatsapp_message_update",
    },
    # "Address": {
    #     "validate": "textiles_and_garments.overrides.address.validate"
    # }
    "Address": {
        "before_validate": "textiles_and_garments.overrides.address.before_validate"
    },
    # "Purchase Receipt": {
    #     "on_submit": "textiles_and_garments.purchase_receipt.update_awaiting_grn_on_submit",
    #     "on_cancel": "textiles_and_garments.purchase_receipt.clear_awaiting_grn_on_cancel"
    # }
    # "Quality Inspection": {
    #     "on_submit": [
    #         "textiles_and_garments.overrides.quality_inspection.update_roll_weight_on_qi_submit"
    #     ],
    #     "on_cancel": [
    #         "textiles_and_garments.overrides.quality_inspection.revert_roll_weight_on_qi_cancel"
    #     ]
    # }
}


# doc_events = {
#     "GL Entry": {
#         "before_insert": "textiles_and_garments.textiles_and_garments.validation.gl_entry_validation.validate_gl_entry",
#         "before_save": "textiles_and_garments.textiles_and_garments.validation.gl_entry_validation.validate_gl_entry"
#     }
# }



# doc_events = {
#     # "Stock Entry": {
#     #     "validate": [
#     #         # "textiles_and_garments.plan_stock_reservation.on_submit_create_reservation",
#     #         "textiles_and_garments.stock_entry.validate_stock_entry_before_submit",
#     #         "textiles_and_garments.stock_entry.validate_return_stock_entry",
#     #         # "textiles_and_garments.stock_entry.validate_stock_entry1"
#     #     ],
#     #     "on_submit": [
#     #         "textiles_and_garments.plan_stock_reservation.on_submit_create_reservation",
#     #         "textiles_and_garments.stock_entry.update_psr_on_submit",
#     #         "textiles_and_garments.stock_entry.update_psr_on_return_submit",
#     #         "textiles_and_garments.time_and_action_milestones.stock_entry_on_submit"
#     #         # "textiles_and_garments.stock_entry.validate_stock_entry1"
#     #     ],
#     #     "on_update_after_submit":[
#     #         # "textiles_and_garments.stock_entry.update_psr_on_submit",
#     #     ],
#     #     "on_cancel": [
#     #     "textiles_and_garments.plan_stock_reservation.reset_psr_on_return_cancel", 
#     #     "textiles_and_garments.plan_stock_reservation.on_stock_entry_cancel_reservation"
#     #     ],
#     #     # "on_cancel": "textiles_and_garments.plan_stock_reservation.on_stock_entry_cancel_reservation",
#     #     # "after_insert": "textiles_and_garments.stock_entry.update_psr_on_return_submit"
#     # },
#     # "Purchase Receipt": {
#     #     "on_submit": [
#     #         "textiles_and_garments.plan_stock_reservation.on_submit_create_reservation",
#     #         "textiles_and_garments.time_and_action_milestones.purchase_receipt_on_submit"
#     #     ],
#     #     "before_cancel": "textiles_and_garments.plan_stock_reservation.on_cancel_cancel_reservation"
#     # },
#     # "Subcontracting Receipt": {
#     #     "on_submit": [
#     #         "textiles_and_garments.plan_stock_reservation.on_submit_create_reservation",
#     #         "textiles_and_garments.time_and_action_milestones.subcontracting_receipt_on_submit",
#     #     ],
#     #     "on_cancel": "textiles_and_garments.plan_stock_reservation.on_cancel_cancel_reservation"
#     # },
#     # # "Purchase Order": {
#     # #     "validate": "textiles_and_garments.plan_stock_reservation.validate_purchase_order_qty",
#     # #     "on_update_after_submit": "textiles_and_garments.plan_stock_reservation.on_update_after_submit_po",
#     # #     "on_submit": "textiles_and_garments.time_and_action_milestones.purchase_order",
#     # # },
#     # "Purchase Order": {
#     #     "validate": "textiles_and_garments.plan_stock_reservation.validate_purchase_order_qty",
#     #     "on_update_after_submit": "textiles_and_garments.plan_stock_reservation.on_update_after_submit_po",
#     #     "on_submit": "textiles_and_garments.time_and_action_milestones.purchase_order",
#     #     # "before_cancel": "textiles_and_garments.time_and_action_milestones.on_cancel_remove_links_for_po_in_plans"
#     # },
#     # "Subcontracting Order": {
#     #     "on_submit": "textiles_and_garments.time_and_action_milestones.subcontracting_order",
#     # },
#     "Work Order": {
#         # "before_submit": "textiles_and_garments.plan_stock_reservation.validate_work_order_qty",
#         # "on_submit_wo": "textiles_and_garments.plan_stock_reservation.on_submit_wo",
#         "on_submit": [
#             # "textiles_and_garments.time_and_action_milestones.work_order_on_submit",
#             # "textiles_and_garments.plan_stock_reservation.on_submit_wo",
#             "textiles_and_garments.create_work_orders.on_submit",
#         ],
#         # "on_update_after_submit": "textiles_and_garments.plan_stock_reservation.on_update_after_submit_wo",
#         # "on_cancel": "textiles_and_garments.plan_stock_reservation.on_cancel_wo"
#     }
# }


# Scheduled Tasks
# ---------------

scheduler_events = {
    "cron": {
        "*/1 * * * *": [
            "textiles_and_garments.textiles_and_garments.doctype.dye_chart.dye_chart.every_five_minutes",
        ],
        "30 18 30 * *": [
            "textiles_and_garments.tasks.create_sales_invoice_for_LIC_in_MANONMANI",
            "textiles_and_garments.tasks.create_sales_invoice_for_MIRAAI_in_MANONMANI",
            "textiles_and_garments.tasks.create_sales_invoice_for_VASANTH_in_P_THANGAVELU",
            "textiles_and_garments.tasks.create_sales_invoice_for_RELIANCE_INDUSTRIES_LIMITED_in_P_THANGAVELU",
            "textiles_and_garments.tasks.create_sales_invoice_for_TAMILNADU_GENERATION_AND_DISTRIBUTION_in_P_THANGAVELU",
            "textiles_and_garments.tasks.create_sales_invoice_for_TAMILNADU_GENERATION_AND_DISTRIBUTION_2_in_P_THANGAVELU",
            "textiles_and_garments.tasks.create_sales_invoice_for_LIC_OF_INDIA_in_P_THANGAVELU",

        ],
        # "*/10 * * * *": [
        #     "textiles_and_garments.tasks.create_sales_invoice_for_LIC_in_MANONMANI",
        #     "textiles_and_garments.tasks.create_sales_invoice_for_MIRAAI_in_MANONMANI",
        #     "textiles_and_garments.tasks.create_sales_invoice_for_VASANTH_in_P_THANGAVELU",
        #     "textiles_and_garments.tasks.create_sales_invoice_for_RELIANCE_INDUSTRIES_LIMITED_in_P_THANGAVELU",
        #     "textiles_and_garments.tasks.create_sales_invoice_for_TAMILNADU_GENERATION_AND_DISTRIBUTION_in_P_THANGAVELU",
        #     "textiles_and_garments.tasks.create_sales_invoice_for_TAMILNADU_GENERATION_AND_DISTRIBUTION_2_in_P_THANGAVELU",
        #     "textiles_and_garments.tasks.create_sales_invoice_for_LIC_OF_INDIA_in_P_THANGAVELU",

        # ],
        # "*/10 * * * *": [
        #     "textiles_and_garments.tasks.every_five_minutes",
        # ]
    },
	# "all": [
	# 	"textiles_and_garments.tasks.all"
	# ],
	"hourly": [
        "textiles_and_garments.stock_valuation_guard.check_recent_reposts",
        "textiles_and_garments.stock_integrity.monitor.check_failed_reposts",
        "textiles_and_garments.stock_integrity.monitor.refill_after_reposts",
	],
	"daily": [
        "textiles_and_garments.leave_allocation.auto_create_earned_leave_allocations",
        "textiles_and_garments.stock_valuation_guard.daily_monitor",
        "textiles_and_garments.stock_integrity.monitor.nightly_scan",
        "textiles_and_garments.textiles_and_garments.doctype.sample_movement_register.reminders.send_daily_reminders",
		# "textiles_and_garments.tasks.daily"
	],
	"weekly": [
        "textiles_and_garments.textiles_and_garments.doctype.sample_movement_register.reminders.send_weekly_digest",
	],
	# "hourly": [
	# 	"textiles_and_garments.tasks.hourly"
	# ],
	# "weekly": [
	# 	"textiles_and_garments.tasks.weekly"
	# ],
	# "monthly": [
	# 	"textiles_and_garments.tasks.monthly"
	# ],
    # "all": [
    #     "textiles_and_garments.textiles_and_garments.doctype.dye_chart.dye_chart.every_five_minutes"
    # ]
}

# Testing
# -------

# before_tests = "textiles_and_garments.install.before_tests"

# Overriding Methods
# ------------------------------
#
# override_whitelisted_methods = {
# 	"frappe.desk.doctype.event.event.get_events": "textiles_and_garments.event.get_events"
# }
#
# each overriding function accepts a `data` argument;
# generated from the base implementation of the doctype dashboard,
# along with any modifications made in other Frappe apps
# override_doctype_dashboards = {
# 	"Task": "textiles_and_garments.task.get_dashboard_data"
# }

# exempt linked doctypes from being automatically cancelled
#
# auto_cancel_exempted_doctypes = ["Auto Repeat"]

# Ignore links to specified DocTypes when deleting documents
# -----------------------------------------------------------

# ignore_links_on_delete = ["Communication", "ToDo"]

# Request Events
# ----------------
# before_request = ["textiles_and_garments.utils.before_request"]
# after_request = ["textiles_and_garments.utils.after_request"]

# Job Events
# ----------
# before_job = ["textiles_and_garments.utils.before_job"]
# after_job = ["textiles_and_garments.utils.after_job"]

# User Data Protection
# --------------------

# user_data_fields = [
# 	{
# 		"doctype": "{doctype_1}",
# 		"filter_by": "{filter_by}",
# 		"redact_fields": ["{field_1}", "{field_2}"],
# 		"partial": 1,
# 	},
# 	{
# 		"doctype": "{doctype_2}",
# 		"filter_by": "{filter_by}",
# 		"partial": 1,
# 	},
# 	{
# 		"doctype": "{doctype_3}",
# 		"strict": False,
# 	},
# 	{
# 		"doctype": "{doctype_4}"
# 	}
# ]

# Authentication and authorization
# --------------------------------

# auth_hooks = [
# 	"textiles_and_garments.auth.validate"
# ]

# Automatically update python controller files with type annotations for this app.
# export_python_type_annotations = True

# default_log_clearing_doctypes = {
# 	"Logging DocType Name": 30  # days to retain logs
# }




# =============================================================================
# MONKEY PATCHING - General Ledger Override
# =============================================================================

# def apply_general_ledger_patches():
#     """Apply monkey patches for General Ledger report"""
#     import frappe
    
#     try:
#         from erpnext.accounts.report.general_ledger import general_ledger
        
#         # Import custom functions
#         from textiles_and_garments.overrides.general_ledger import (
#             custom_execute, 
#             custom_get_conditions
#         )
        
#         # Apply patches
#         general_ledger.execute = custom_execute
#         general_ledger.get_conditions = custom_get_conditions
        
#         print("\n" + "="*60)
#         print("✓ General Ledger Monkey Patches Applied Successfully")
#         print("="*60 + "\n")
        
#         # Log to Frappe
#         frappe.log_error(
#             "General Ledger monkey patches applied successfully",
#             "Monkey Patch Success"
#         )
        
#     except ImportError as e:
#         print(f"\n✗ Import Error in General Ledger patch: {str(e)}\n")
#         frappe.log_error(str(e), "General Ledger Patch Import Error")
        
#     except Exception as e:
#         print(f"\n✗ Error applying General Ledger patches: {str(e)}\n")
#         frappe.log_error(str(e), "General Ledger Patch Error")

# def apply_batch_report_patches():
#     """Apply monkey patches for Batch-Wise Balance History report"""
#     import frappe
    
#     try:
#         from erpnext.stock.report.batch_wise_balance_history import batch_wise_balance_history
        
#         # Import custom function
#         from textiles_and_garments.overrides.batch_wise_balance_history import (
#             custom_execute
#         )
        
#         # Apply patch
#         batch_wise_balance_history.execute = custom_execute
        
#         print("\n" + "="*60)
#         print("✓ Batch-Wise Balance History Monkey Patch Applied Successfully")
#         print(f"  User: {frappe.session.user if frappe.session else 'N/A'}")
#         print("="*60 + "\n")
        
#         # Log to Frappe (only log once to avoid spam)
#         if frappe.db:
#             frappe.log_error(
#                 f"Batch-Wise Balance History monkey patch applied successfully for user: {frappe.session.user if frappe.session else 'System'}",
#                 "Monkey Patch Success"
#             )
        
#     except ImportError as e:
#         print(f"\n✗ Import Error in Batch Report patch: {str(e)}\n")
#         if frappe.db:
#             frappe.log_error(str(e), "Batch Report Patch Import Error")
        
#     except Exception as e:
#         print(f"\n✗ Error applying Batch Report patches: {str(e)}\n")
#         if frappe.db:
#             frappe.log_error(str(e), "Batch Report Patch Error")



# Also apply after migration
# after_migrate = [
#     "textiles_and_garments.hooks.apply_general_ledger_patches",
#     # "textiles_and_garments.hooks.apply_batch_report_patches"
# ]    

# # Apply patches after migration
# after_migrate = "textiles_and_garments.hooks.apply_general_ledger_patches"
