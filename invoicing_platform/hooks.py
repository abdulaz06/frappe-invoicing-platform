app_name = "invoicing_platform"
app_title = "Invoicing Platform"
app_publisher = "Portfolio Edition"
app_description = "Service invoicing customization for Frappe and ERPNext"
app_email = "maintainer@example.com"
app_license = "Proprietary"

required_apps = ["erpnext"]

before_install = "invoicing_platform.install.validate_prerequisites"
after_install = "invoicing_platform.install.ensure_naming_rules"
after_migrate = "invoicing_platform.install.ensure_naming_rules"

fixtures = [
	{"dt": "Custom Field", "filters": [["module", "=", "Invoicing Platform"]]},
	{"dt": "Property Setter", "filters": [["module", "=", "Invoicing Platform"]]},
	{"dt": "Print Format", "filters": [["module", "=", "Invoicing Platform"]]},
	{"dt": "Letter Head", "filters": [["name", "=", "Demo Company Letter Head"]]},
	{
		"dt": "Account",
		"filters": [
			[
				"name",
				"in",
				[
					"Demo Main AED - DEMO",
					"Demo USD - DEMO",
					"Demo Cash AED - DEMO",
					"Receivables - DEMO",
					"Receivables - AED - DEMO",
					"Receivables - USD - DEMO",
					"Receivables - INR - DEMO",
					"VAT Output - DEMO",
					"Service Revenue - DEMO",
					"Advisory Income - DEMO",
					"Compliance Income - DEMO",
					"Consulting Income - DEMO",
					"Other Service Income - DEMO",
					"Opening Balance Equity - DEMO",
				],
			],
		],
	},
	{
		"dt": "Item Group",
		"filters": [
			["name", "in", ["Advisory Services", "Compliance Services", "Consulting Services", "Other Services"]]
		],
	},
	{"dt": "Tax Category", "filters": [["name", "in", ["Zero Rated", "Out of Scope"]]]},
	{
		"dt": "Sales Taxes and Charges Template",
		"filters": [
			[
				"name",
				"in",
				["UAE VAT 5% - DEMO", "UAE VAT 0% (Zero Rated) - DEMO", "UAE Out of Scope - DEMO"],
			],
		],
	},
	{
		"dt": "Item Tax Template",
		"filters": [
			[
				"name",
				"in",
				["Demo Standard Rated 5% - DEMO", "Demo Zero Rated - DEMO", "Demo Out of Scope - DEMO"],
			],
		],
	},
	{"dt": "Client Script", "filters": [["module", "=", "Invoicing Platform"]]},
]
