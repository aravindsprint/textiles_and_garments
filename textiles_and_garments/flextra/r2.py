"""R2 connection check for the per-request certificate upload (Hang Tag Request).

Open as System Manager:
    /api/method/textiles_and_garments.flextra.r2.healthcheck

It writes a tiny object under _healthcheck/, reads it back and deletes it,
using the same site-config keys as Hang Tag Request. It never returns a secret.
"""

import frappe
from frappe.utils import now_datetime

CONF_KEYS = ("flextra_r2_account_id", "flextra_r2_access_key", "flextra_r2_secret_key")


@frappe.whitelist()
def healthcheck():
	frappe.only_for("System Manager")
	conf = frappe.conf
	missing = [k for k in CONF_KEYS if not conf.get(k)]
	if missing:
		return {"ok": False, "step": "config", "missing": missing}

	import boto3
	from botocore.config import Config

	bucket = conf.get("flextra_r2_bucket") or "certificates"
	key = f"_healthcheck/{frappe.local.site}-{now_datetime():%Y%m%d%H%M%S}.txt"
	result = {"ok": False, "bucket": bucket, "access_key": conf.flextra_r2_access_key[:8] + "…", "object": key}
	step = "connect"
	try:
		s3 = boto3.client(
			"s3",
			endpoint_url=f"https://{conf.flextra_r2_account_id}.r2.cloudflarestorage.com",
			aws_access_key_id=conf.flextra_r2_access_key,
			aws_secret_access_key=conf.flextra_r2_secret_key,
			config=Config(signature_version="s3v4"),
			region_name="auto",
		)
		step = "upload"
		s3.put_object(Bucket=bucket, Key=key, Body=b"ok", ContentType="text/plain")
		step = "read back"
		s3.head_object(Bucket=bucket, Key=key)
		step = "delete"
		s3.delete_object(Bucket=bucket, Key=key)
		result["ok"] = True
	except Exception as e:
		result.update(step=step, error=f"{type(e).__name__}: {str(e)[:300]}")
	return result
