# AQARMESH | وصلة عقار

Arabic-first open-source property and client matching for independent real-estate professionals.

**Status:** Alpha v0.1.0. Local-first MVP; not yet hardened for public hosting or multi-user production use.

See [Arabic documentation](README.ar.md), [architecture](ARCHITECTURE.md), [roadmap](ROADMAP.md), [contributing guide](CONTRIBUTING.md), [security policy](SECURITY.md), and [license](LICENSE).

The application includes a property inventory, client search requests, explainable weighted matching, private-data-aware share catalogs, CSV import/export, a FastAPI backend, and an Arabic RTL dashboard.

## Quick start

Requires Python 3.11+.

```bash
python -m venv .venv
.venv\\Scripts\\Activate.ps1  # Windows PowerShell
python -m pip install -e ".[dev]"
aqarmesh
```

Open http://127.0.0.1:8000. Do not expose this alpha release to the public internet: authentication, authorization, CSRF protection, and production deployment hardening are not yet implemented.

## Tests

```bash
pytest
ruff check .
```

MIT License. Contributions are welcome; see CONTRIBUTING.md.