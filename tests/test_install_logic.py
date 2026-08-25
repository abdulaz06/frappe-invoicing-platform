from __future__ import annotations

import importlib.util
import sys
import types
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
INSTALL_PATH = ROOT / "invoicing_platform" / "install.py"


class FakeDB:
	def __init__(self) -> None:
		self.existing: set[tuple[str, str]] = set()

	def exists(self, doctype: str, name: str) -> bool:
		return (doctype, name) in self.existing


class FakeRule:
	def __init__(self, payload: dict, inserted: list[dict]) -> None:
		self.payload = payload
		self.inserted = inserted
		self.cache_cleared = False

	def insert(self, ignore_permissions: bool = False) -> None:
		assert ignore_permissions
		self.inserted.append(self.payload)

	def clear_doctype_map(self) -> None:
		self.cache_cleared = True


def load_install_module(names_by_filter: dict[str, list[str]] | None = None):
	fake = types.ModuleType("frappe")
	fake.db = FakeDB()
	fake.inserted = []
	fake.query_kwargs = []
	names_by_filter = names_by_filter or {}

	def get_all(_doctype: str, **kwargs):
		fake.query_kwargs.append(kwargs)
		return names_by_filter.get(kwargs["filters"]["name"][1], [])

	def get_doc(payload: dict):
		return FakeRule(payload, fake.inserted)

	fake.get_all = get_all
	fake.get_doc = get_doc
	fake.throw = lambda message: (_ for _ in ()).throw(RuntimeError(message))

	spec = importlib.util.spec_from_file_location("public_install", INSTALL_PATH)
	module = importlib.util.module_from_spec(spec)
	with patch.dict(sys.modules, {"frappe": fake}):
		assert spec.loader is not None
		spec.loader.exec_module(module)
	return module, fake


class InstallLogicTests(unittest.TestCase):
	def test_existing_rules_are_never_overwritten(self) -> None:
		module, fake = load_install_module()
		fake.db.existing = {
			("Document Naming Rule", definition["name"]) for definition in module.NAMING_RULES
		}

		module.ensure_naming_rules()

		self.assertEqual(fake.inserted, [])
		self.assertEqual(fake.query_kwargs, [])

	def test_missing_rules_start_after_existing_document_numbers(self) -> None:
		module, fake = load_install_module(
			{
				"CUST-%": ["CUST-0002", "CUST-0014", "unrelated"],
				"INV-%": ["INV-2025-0009", "INV-2026-0042", "INV-invalid"],
				"CN-%": ["CN-2026-0007", "CN-2026-0007-1"],
				"RCPT-%": ["RCPT-2026-0011"],
			}
		)

		module.ensure_naming_rules()

		self.assertEqual([record["counter"] for record in fake.inserted], [14, 42, 7, 11])
		self.assertTrue(all(call["limit_page_length"] == 0 for call in fake.query_kwargs))
		self.assertTrue(all("name_filter" not in record for record in fake.inserted))
		self.assertTrue(all("name_pattern" not in record for record in fake.inserted))


if __name__ == "__main__":
	unittest.main()
