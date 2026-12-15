# Contributing to AQARMESH

Thank you for considering a contribution. AQARMESH is an early-stage open-source project; practical feedback, bug reports, documentation improvements, tests, and code contributions are welcome.

## Before opening an issue

1. Search existing issues to avoid duplicates.
2. Use synthetic data only. Do not post real names, phone numbers, addresses, contracts, or other client information.
3. Include the AQARMESH version, Python version, operating system, and reproducible steps.

## Development setup

```bash
python -m venv .venv
python -m pip install -e ".[dev]"
pytest
ruff check .
```

## Pull requests

- Keep changes focused and explain the user-facing problem being solved.
- Add or update tests for behavior changes.
- Update both `README.md` and `README.ar.md` when user-facing behavior or setup changes.
- Do not add API keys, personal information, customer datasets, database files, or proprietary assets.
- Preserve the local-first default and avoid adding external services without a clear opt-in and documentation.
- Describe any security, privacy, data migration, or compatibility implications.

## Commit messages

Use clear imperative messages, for example `Add CSV validation tests` or `Document client catalog privacy`.

By submitting a contribution, you agree that it may be distributed under the project's MIT license. You retain ownership of your contribution.
