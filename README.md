# AQARMESH | وصلة عقار

**Arabic-first, open-source property and client matching for independent real-estate professionals.**

AQARMESH helps a broker or small agency keep property inventory and buyer/renter requirements in one place, rank available properties against a request with an explainable score, and share a read-only catalog for that request.

> Current status: **alpha / v0.1.0**. This is an early, local-first MVP. It is not yet a secure multi-user or production-hosted CRM.

## Why AQARMESH exists

Independent brokers often keep listings in spreadsheets, client requirements in chat messages, and matching work in their heads. AQARMESH is intended to make those workflows portable and auditable without locking the data into one vendor.

The project starts with real-estate workflows, while keeping the matching engine and data model small enough to adapt to other listing-and-demand markets later.

## Features in v0.1

- Arabic right-to-left dashboard.
- Property inventory for apartments, villas, land, shops, offices, warehouses, and other property types.
- Client records and multiple search requests per client.
- Explainable 0–100 matching score across property type, transaction type, location, price, area, and bedrooms.
- Read-only, unlisted client catalog links that do not expose client contact details or internal notes.
- CSV import and export for property inventory.
- SQLite storage; data stays on the machine running the app by default.
- JSON API and interactive API documentation at `/docs`.

## Quick start

Requirements: Python 3.11 or newer.

```bash
# 1) Create and activate a virtual environment
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# macOS / Linux:
# source .venv/bin/activate

# 2) Install the project
python -m pip install -e ".[dev]"

# 3) Run on your own computer only
aqarmesh
# or: python -m app.cli
```

Open <http://127.0.0.1:8000>. API docs: <http://127.0.0.1:8000/docs>.

To use a separate database file:

```bash
# Windows PowerShell
$env:AQARMESH_DB_PATH = "D:\\AQARMESH\\aqarmesh.sqlite3"
# macOS / Linux
# export AQARMESH_DB_PATH="$HOME/.local/share/aqarmesh/aqarmesh.sqlite3"
```

The application binds to `127.0.0.1` by default. **Do not bind it to `0.0.0.0` or expose it to the internet in this alpha release.** There is no administrator login, role system, CSRF protection, or deployment hardening yet. Add authentication, authorization, HTTPS, backups, rate limits, and a deployment review before any shared or public deployment.

## How matching works

The score is a weighted average of the criteria actually specified in a search request. The default weights are:

| Criterion | Weight |
| --- | ---: |
| Property type | 28 |
| Transaction type | 18 |
| Location | 20 |
| Price | 18 |
| Area | 10 |
| Minimum bedrooms | 6 |

Weights are normalized across the selected criteria, so a missing budget does not count as a mismatch. Numeric ranges score 100 when in range and gradually decrease outside the requested boundary. Price scores are set to zero when the listing and request use different currencies; AQARMESH does not guess exchange rates. Every match response includes criterion-level scores. The algorithm is intentionally deterministic and explainable; it does not use an external AI service.

## Demo data

A small, entirely fictional inventory is included at `examples/demo-properties.csv`. Import it to try the app; it is not a real listing feed and must not be represented as agency inventory.

## CSV format

Export a property CSV from **العقارات → تصدير CSV**. The importer accepts the same header names. Required columns are `title`, `property_type`, `transaction_type`, and `wilaya`. Supported property types: `apartment`, `villa`, `land`, `shop`, `office`, `warehouse`, `other`. Transaction types: `sale`, `rent`. Status values: `available`, `reserved`, `sold`, `rented`.

## Privacy notes

- Client phone numbers, email addresses, and internal notes are not included in public catalogs.
- Public catalogs use long random, unlisted tokens. Anyone holding a catalog URL can view that catalog; treat the URL as a bearer link. In the default localhost setup, the generated URL is only a local preview and cannot be opened by a customer on another device.
- The alpha release does not yet have share expiration or a full share-revocation UI. Do not expose the app to let customers open those links until admin authentication and production protections are implemented.
- Do not import real customer information into a public demo or test environment.
- The default database is created locally under `data/` and is excluded from Git.

## Development

```bash
python -m pip install -e ".[dev]"
pytest
ruff check .
```

See [CONTRIBUTING.md](CONTRIBUTING.md), [SECURITY.md](SECURITY.md), and [ROADMAP.md](ROADMAP.md).

## Roadmap

The next milestones are authentication and role-based access; share expiry/revocation; robust CSV mapping and Excel support; listing images and documents; audit history; localization; automated deployment; and contribution-driven integrations.

## License

MIT. See [LICENSE](LICENSE).
