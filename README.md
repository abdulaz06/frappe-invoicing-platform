# Frappe Invoicing Platform

A service-invoicing customization for ERPNext, packaged as a standalone Frappe v15 app.

This is a sanitized portfolio edition of an internal business application. Organization-specific
branding, identifiers, operational notes, configuration, and history have been removed or replaced
with synthetic values.

## What it adds

- Eight custom fields across Customer, Sales Invoice, and Payment Entry for tax, service-category,
  supply-date, reverse-charge, relationship-owner, and receipt metadata.
- A service-oriented ERPNext Item experience using Property Setters to relabel the UI, apply non-stock
  defaults, and hide inventory/manufacturing controls that are irrelevant to service billing.
- A synthetic chart-of-accounts extension with AED, USD, and INR receivables plus configurable VAT and
  service-revenue accounts.
- Standard-rated, zero-rated, and out-of-scope tax templates, plus a client-side reverse-charge helper.
- Separate numbering for customers, invoices, credit notes, and receipts. Rules are created
  idempotently so migrations do not reset live counters.
- Custom Jinja/CSS print formats for a tax invoice, tax credit note, and payment receipt, including
  discounts, multi-currency display, invoice allocations, dynamic address/tax fields, and PDF-safe
  header/footer handling.

## Framework attribution

| Layer | Responsibility |
| --- | --- |
| Frappe | App lifecycle, fixtures, Desk forms, metadata customization, client scripts, Jinja rendering, print/PDF pipeline, and document naming rules |
| ERPNext | Customer and service masters, Sales Invoice and return behavior, Payment Entry allocations, tax/accounting records, multi-currency calculations, receivables, and the draft/submit/cancel lifecycle |
| This app | Portable field/property configuration, demo account and tax mappings, reverse-charge UI assistance, migration-safe naming setup, and the three custom print layouts |

The app extends standard ERPNext documents; it does not reimplement the accounting or invoicing engine.
See [architecture.md](docs/architecture.md) for the data flow and customization map.

## Project structure

```text
invoicing_platform/
├── hooks.py                 # App metadata, dependency, lifecycle, and fixture filters
├── install.py               # Prerequisite checks and counter-safe naming-rule setup
├── fixtures/                # Sanitized Frappe/ERPNext configuration records
└── templates/               # Frappe app template package
docs/architecture.md         # Technical attribution and data flow
tests/
├── test_fixture_integrity.py # JSON, fixture links, hooks, and Jinja structure
└── test_install_logic.py     # Counter-preserving naming-rule behavior
```

## Local setup

The fixtures target Frappe and ERPNext v15. Use a disposable development site—never a production site.

1. Create a Frappe v15 bench and install ERPNext v15.
2. Complete the ERPNext setup wizard with these synthetic values:
   - Company: `Demo Company`
   - Abbreviation: `DEMO`
   - Country: United Arab Emirates
   - Currency: AED
3. Confirm the standard UAE chart contains the parent accounts listed in
   `invoicing_platform/install.py` and the `Main - DEMO` cost center.
4. From the bench directory, add this repository and install the app:

   ```bash
   bench get-app https://github.com/abdulaz06/frappe-invoicing-platform.git
   bench --site demo.localhost install-app invoicing_platform
   bench --site demo.localhost migrate
   ```

5. Create only synthetic customers, services, invoices, returns, and payments for local evaluation.

The installer validates the demo company and required parent accounts before importing dependent
fixtures. Account names can vary with the chart template, so adapt the synthetic fixtures for a
different country or chart before installation.

## Validation

The repository includes dependency-free tests for JSON parsing, cross-fixture references, template
structure, hook whitelists, and counter-preserving naming-rule behavior:

```bash
python -B -m unittest discover -s tests
```

For this release, Python syntax was parsed without importing Frappe, the embedded Client Script was
parsed with Node.js, and the exact public tree received separate repository-hygiene and confidentiality
scans. Full rendering and accounting behavior still require a disposable Frappe/ERPNext v15 site.

## Scope and limitations

- Reverse-charge behavior is a form helper, not a server-side enforcement rule; imports and API writes
  must be validated separately.
- The VAT column assumes a single invoice-level tax treatment and is not suitable for mixed-rate lines.
- Credit-note print-format selection remains manual.
- Historical print output can reflect later changes to linked Company, Customer, Address, or User data.
- No custom roles, approval workflow, dashboards, reports, exports, email automation, or external
  integrations are implemented in this edition.
- No transactional sample records or screenshots are included.
