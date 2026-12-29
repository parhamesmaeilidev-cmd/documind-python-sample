# DocuMind · Invoice validation in Python

An excerpt of the request validation module used by the DocuMind 8 local API. This is not the full product. Built with AI assistance. Includes synthetic test data only.

A scanner can produce a plausible total with a single wrong digit. Drafts must survive while a reviewer corrects them. Approval, however, requires an actual ISO date, an identifier, a supplier, a currency code and amounts that reconcile exactly. The schema checks page and source-line references even for drafts. Monetary inputs stay as strings until Decimal validation to preserve decimal semantics. Empty and uninitialized workspaces have different meanings.

## Run (Python 3.12)

```sh
python -m pip install -r requirements.txt
python -m unittest -v
```

## Boundaries

The allowed currency pattern checks syntax, not membership of a currency registry. The JPEG prefix is a type hint, not image validation. Rules support non-negative invoices with at most two decimal places; credits, separate shipping and discounts need additional modeling. The sample does not include the OCR engine, persistence, access management or user interface.
