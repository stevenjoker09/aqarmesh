# Architecture notes

## Runtime shape

```text
Browser (Arabic RTL)
      |
      | HTTP / JSON
      v
FastAPI application
  |-- REST endpoints and input validation (Pydantic)
  |-- deterministic matching engine (pure Python)
  |-- read-only token catalog endpoint
      |
      v
SQLite database (local file)
```

The first release intentionally has no external AI, analytics, map, messaging, or cloud dependency. This keeps the application inexpensive to run and makes the core matching behavior testable offline.

## Main records

- `properties`: inventory, price, location, size, status, and optional attributes.
- `clients`: contact record and private internal notes.
- `requests`: one client's search criteria; multiple requests may belong to one client.
- `shares`: random bearer token mapping to one client request.

## Privacy boundary

The public catalog endpoint selects a fixed allowlist of property fields. It does not return client phone, email, client notes, request notes, or database identifiers for the share itself. The catalog token is a capability: possession grants read access to the corresponding catalog. A future release must add expiry and revocation before recommending broad use.

## Matching engine

`app/matching.py` is deliberately independent of FastAPI and SQLite. It accepts dictionaries, normalizes scores for criteria that are present, and returns the score plus a per-criterion explanation. This separation allows future CLI, batch, import, or integration clients to reuse the engine without importing the web layer.

## Testing strategy

- Unit tests cover score correctness and ranking.
- API tests use an isolated SQLite file per test and verify create → request → match → share flows.
- Public catalog tests assert that private client contact fields and notes are excluded.
- CI runs tests on Python 3.11, 3.12, and 3.13.
