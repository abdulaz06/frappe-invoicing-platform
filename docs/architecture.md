# Architecture

## System boundary

This repository is a Frappe application that configures ERPNext's standard invoicing objects. It is
fixture-driven: most behavior is represented as exported metadata rather than custom controllers or a
separate API service.

```mermaid
flowchart LR
    User[Desk user] --> Forms[Frappe Desk forms]
    Config[Invoicing Platform fixtures] --> Forms
    Forms --> Customer[ERPNext Customer]
    Forms --> Service[ERPNext Item as Service]
    Forms --> Invoice[ERPNext Sales Invoice]
    Invoice --> Return[ERPNext return / credit note]
    Invoice --> Payment[ERPNext Payment Entry]
    Invoice --> Ledger[ERPNext receivables and GL]
    Return --> Ledger
    Payment --> Ledger
    Invoice --> InvoicePrint[Custom Tax Invoice Jinja]
    Return --> CreditPrint[Custom Tax Credit Note Jinja]
    Payment --> ReceiptPrint[Custom Receipt Jinja]
    InvoicePrint --> PDF[Frappe print/PDF pipeline]
    CreditPrint --> PDF
    ReceiptPrint --> PDF
```

## Extended standard documents

| ERPNext DocType | Custom fields | Purpose |
| --- | --- | --- |
| Customer | `trn`, `client_category`, `account_owner` | Tax identity, service segmentation, and relationship ownership |
| Sales Invoice | `date_of_supply`, `place_of_supply`, `reverse_charge_flag` | Supply metadata and reverse-charge presentation |
| Payment Entry | `payment_received_by`, `notes_for_receipt` | Receipt attribution and optional printed notes |

No custom DocTypes are introduced.

## Configuration layers

### Property Setters

Property Setters keep ERPNext core untouched while adapting Items for service work. They relabel Item,
Item Code, Item Name, and Item Group; default records to non-stock behavior; hide stock, purchasing,
quality, and manufacturing controls; set naming-series choices; and select default print formats.

### Accounts and taxes

The demo fixtures add bank/cash accounts, currency-specific receivables, a VAT-output account, grouped
service revenue, and standard-rated, zero-rated, and out-of-scope tax templates. They assume a synthetic
UAE/AED company already exists because ERPNext creates the parent chart during its setup wizard.

### Reverse-charge assistance

A Client Script responds to `reverse_charge_flag`, selects the out-of-scope tax template, clears the tax
table, and warns the user. This improves the form workflow but is intentionally described as UI
assistance: it can be bypassed outside the browser and does not restore taxes when unchecked.

### Naming

Customer, invoice, return, and receipt rules are installed by lifecycle hooks, not fixtures. Frappe stores
a mutable counter on each Document Naming Rule, so overwriting those documents during every fixture sync
could reset production state. The installer creates only missing rules, derives a safe starting counter
from existing document names, and leaves existing rule documents untouched on migration.

### Print formats

The three Jinja formats operate on standard ERPNext documents:

- Tax Invoice: customer/address lookup, supply metadata, line discounts, invoice totals, tax rows,
  foreign-currency conversion, and reverse-charge notice.
- Tax Credit Note: ERPNext return linkage, original-invoice reference, absolute display of negative return
  values, tax rows, and credit totals.
- Payment Receipt: payment metadata, full/partial and multi-invoice allocations, cross-currency values,
  user attribution, and receipt notes.

The letter head reads Company fields dynamically and uses neutral synthetic fallback text. No bank
instructions, legal identifiers, signatures, logos, customer records, or transactional data are stored
in this repository.

## Deliberate non-features

Frappe supplies users and roles, while ERPNext supplies the standard submit/cancel lifecycle. This app
does not add custom role profiles, approval workflows, dashboards, reports, exports, background jobs,
notifications, whitelisted APIs, or integrations.
