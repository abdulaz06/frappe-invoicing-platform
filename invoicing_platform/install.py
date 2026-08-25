from __future__ import annotations

import re

import frappe

COMPANY_NAME = "Demo Company"
COMPANY_ABBREVIATION = "DEMO"

REQUIRED_ACCOUNTS = (
	"Banks - DEMO",
	"Cash in Hand - DEMO",
	"Accounts Receivable - DEMO",
	"Duties and Taxes - DEMO",
	"Direct Revenue - DEMO",
	"Share Holder Equity - DEMO",
)

NAMING_RULES = (
	{
		"name": "Invoicing Platform Customer Naming Rule",
		"document_type": "Customer",
		"prefix": "CUST-",
		"prefix_digits": 4,
		"priority": 100,
		"conditions": [],
		"name_filter": "CUST-%",
		"name_pattern": r"^CUST-(\d+)$",
	},
	{
		"name": "Invoicing Platform Invoice Naming Rule",
		"document_type": "Sales Invoice",
		"prefix": "INV-.YYYY.-",
		"prefix_digits": 4,
		"priority": 90,
		"conditions": [{"field": "is_return", "condition": "=", "value": "0"}],
		"name_filter": "INV-%",
		"name_pattern": r"^INV-\d{4}-(\d+)$",
	},
	{
		"name": "Invoicing Platform Credit Note Naming Rule",
		"document_type": "Sales Invoice",
		"prefix": "CN-.YYYY.-",
		"prefix_digits": 4,
		"priority": 100,
		"conditions": [{"field": "is_return", "condition": "=", "value": "1"}],
		"name_filter": "CN-%",
		"name_pattern": r"^CN-\d{4}-(\d+)$",
	},
	{
		"name": "Invoicing Platform Receipt Naming Rule",
		"document_type": "Payment Entry",
		"prefix": "RCPT-.YYYY.-",
		"prefix_digits": 4,
		"priority": 100,
		"conditions": [],
		"name_filter": "RCPT-%",
		"name_pattern": r"^RCPT-\d{4}-(\d+)$",
	},
)


def validate_prerequisites() -> None:
	"""Fail early when the synthetic demo company has not been prepared."""
	if not frappe.db.exists("Company", COMPANY_NAME):
		frappe.throw(
			"Create Demo Company through the ERPNext setup wizard before installing Invoicing Platform."
		)

	actual_abbreviation = frappe.db.get_value("Company", COMPANY_NAME, "abbr")
	if actual_abbreviation != COMPANY_ABBREVIATION:
		frappe.throw("Demo Company must use the abbreviation DEMO before this app is installed.")

	missing = [name for name in REQUIRED_ACCOUNTS if not frappe.db.exists("Account", name)]
	if not frappe.db.exists("Cost Center", "Main - DEMO"):
		missing.append("Main - DEMO (Cost Center)")

	if missing:
		frappe.throw(
			"The demo chart of accounts is missing required ERPNext records: " + ", ".join(missing)
		)


def ensure_naming_rules() -> None:
	"""Create missing rules without overwriting their live counters on migrate."""
	for definition in NAMING_RULES:
		if frappe.db.exists("Document Naming Rule", definition["name"]):
			continue

		payload = {
			key: value
			for key, value in definition.items()
			if key not in {"name_filter", "name_pattern"}
		}
		payload.update(
			{
				"doctype": "Document Naming Rule",
				"counter": _existing_counter(definition),
			}
		)

		rule = frappe.get_doc(payload)
		rule.insert(ignore_permissions=True)
		rule.clear_doctype_map()


def _existing_counter(definition: dict) -> int:
	"""Start a recreated rule after any matching documents already on the site."""
	pattern = re.compile(definition["name_pattern"])
	names = frappe.get_all(
		definition["document_type"],
		filters={"name": ["like", definition["name_filter"]]},
		pluck="name",
		limit_page_length=0,
	)
	counters = [int(match.group(1)) for name in names if (match := pattern.match(name))]
	return max(counters, default=0)
