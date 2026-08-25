from __future__ import annotations

import ast
import json
import re
import runpy
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
APP = ROOT / "invoicing_platform"
FIXTURES = APP / "fixtures"


def load_fixture(name: str) -> list[dict]:
	return json.loads((FIXTURES / name).read_text(encoding="utf-8"))


class FixtureIntegrityTests(unittest.TestCase):
	def test_every_fixture_is_valid_json(self) -> None:
		for path in FIXTURES.glob("*.json"):
			with self.subTest(path=path.name):
				self.assertIsInstance(json.loads(path.read_text(encoding="utf-8")), list)

	def test_python_files_parse_without_importing_frappe(self) -> None:
		for path in APP.rglob("*.py"):
			with self.subTest(path=path.relative_to(ROOT)):
				ast.parse(path.read_text(encoding="utf-8"), filename=str(path))

	def test_fixture_modules_use_public_app_title(self) -> None:
		for filename in ("client_script.json", "custom_field.json", "print_format.json", "property_setter.json"):
			for record in load_fixture(filename):
				with self.subTest(filename=filename, record=record.get("name")):
					self.assertEqual(record["module"], "Invoicing Platform")

	def test_company_linked_fixtures_use_only_demo_company(self) -> None:
		for filename in (
			"account.json",
			"item_tax_template.json",
			"sales_taxes_and_charges_template.json",
		):
			for record in load_fixture(filename):
				with self.subTest(filename=filename, record=record.get("name")):
					self.assertEqual(record["company"], "Demo Company")

	def test_print_format_defaults_resolve(self) -> None:
		print_names = {record["name"] for record in load_fixture("print_format.json")}
		defaults = {
			record["value"]
			for record in load_fixture("property_setter.json")
			if record.get("property") == "default_print_format"
		}
		self.assertTrue(defaults)
		self.assertLessEqual(defaults, print_names)

	def test_client_script_references_an_exported_tax_template(self) -> None:
		script = load_fixture("client_script.json")[0]["script"]
		template_names = {
			record["name"] for record in load_fixture("sales_taxes_and_charges_template.json")
		}
		self.assertIn("UAE Out of Scope - DEMO", template_names)
		self.assertIn("UAE Out of Scope - DEMO", script)

	def test_tax_accounts_resolve_to_exported_accounts(self) -> None:
		account_names = {record["name"] for record in load_fixture("account.json")}
		for template in load_fixture("sales_taxes_and_charges_template.json"):
			for tax in template["taxes"]:
				self.assertIn(tax["account_head"], account_names)
		for template in load_fixture("item_tax_template.json"):
			for tax in template["taxes"]:
				self.assertIn(tax["tax_type"], account_names)

	def test_hooks_use_exact_whitelists_for_site_specific_records(self) -> None:
		hooks = runpy.run_path(str(APP / "hooks.py"))
		self.assertEqual(hooks["required_apps"], ["erpnext"])
		entries = {entry["dt"]: entry for entry in hooks["fixtures"]}
		fixture_files = {
			"Account": "account.json",
			"Item Group": "item_group.json",
			"Tax Category": "tax_category.json",
			"Sales Taxes and Charges Template": "sales_taxes_and_charges_template.json",
			"Item Tax Template": "item_tax_template.json",
			"Letter Head": "letter_head.json",
		}

		for doctype, filename in fixture_files.items():
			with self.subTest(doctype=doctype):
				field, operator, value = entries[doctype]["filters"][0]
				self.assertEqual(field, "name")
				self.assertIn(operator, {"=", "in"})
				expected_names = {record["name"] for record in load_fixture(filename)}
				configured_names = {value} if operator == "=" else set(value)
				self.assertEqual(configured_names, expected_names)

	def test_naming_rules_are_runtime_state_not_fixtures(self) -> None:
		self.assertFalse((FIXTURES / "document_naming_rule.json").exists())
		install_source = (APP / "install.py").read_text(encoding="utf-8")
		self.assertIn("ensure_naming_rules", install_source)
		self.assertIn("_existing_counter", install_source)

	def test_jinja_blocks_and_delimiters_are_balanced(self) -> None:
		opening_tags = {
			"if": "endif",
			"for": "endfor",
			"block": "endblock",
			"macro": "endmacro",
			"filter": "endfilter",
			"with": "endwith",
			"call": "endcall",
			"raw": "endraw",
		}
		closing_tags = set(opening_tags.values())
		templates = []
		for record in load_fixture("print_format.json"):
			templates.append((record["name"], record["html"]))
		for record in load_fixture("letter_head.json"):
			templates.extend(
				(
					(f"{record['name']} header", record["content"]),
					(f"{record['name']} footer", record["footer"]),
				)
			)

		for name, template in templates:
			with self.subTest(template=name):
				self.assertEqual(template.count("{{"), template.count("}}"))
				self.assertEqual(template.count("{%"), template.count("%}"))
				stack: list[str] = []
				for match in re.finditer(r"{%\s*([a-z_]+)\b.*?%}", template, re.DOTALL):
					tag = match.group(1)
					if tag in opening_tags:
						stack.append(opening_tags[tag])
					elif tag in closing_tags:
						self.assertTrue(stack, f"unexpected {tag}")
						self.assertEqual(stack.pop(), tag)
				self.assertEqual(stack, [])

	def test_no_license_file_is_present(self) -> None:
		license_names = {"license", "license.md", "license.txt", "copying"}
		present = {path.name.lower() for path in ROOT.iterdir() if path.is_file()}
		self.assertTrue(license_names.isdisjoint(present))


if __name__ == "__main__":
	unittest.main()
