"""HTTP API and local web application for AQARMESH."""

from __future__ import annotations

import csv
import io
import secrets
import sqlite3
import uuid
from contextlib import asynccontextmanager
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from fastapi import Depends, FastAPI, HTTPException, Query, Request, status
from fastapi.responses import FileResponse, HTMLResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles

from app.database import get_db, init_db
from app.matching import rank_matches
from app.schemas import ClientCreate, PropertyCreate, RequestCreate, ShareCreate

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"


def now_iso() -> str:
    return datetime.now(UTC).isoformat(timespec="seconds")


def insert_record(connection: sqlite3.Connection, table: str, payload: dict[str, Any]) -> dict[str, Any]:
    record = {"id": str(uuid.uuid4()), **payload, "created_at": now_iso()}
    columns = ", ".join(record)
    placeholders = ", ".join("?" for _ in record)
    connection.execute(
        f"INSERT INTO {table} ({columns}) VALUES ({placeholders})", tuple(record.values())
    )
    connection.commit()
    return record


@asynccontextmanager
async def lifespan(_: FastAPI):
    init_db()
    yield


app = FastAPI(
    title="AQARMESH",
    description="Arabic-first open-source property and client matching platform.",
    version="0.1.0",
    lifespan=lifespan,
)
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.middleware("http")
async def add_security_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Cache-Control"] = "no-store"
    return response


@app.get("/", include_in_schema=False)
def home() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "aqarmesh", "version": app.version}


@app.get("/api/stats")
def get_stats(connection: sqlite3.Connection = Depends(get_db)) -> dict[str, int]:
    return {
        "properties": connection.execute("SELECT COUNT(*) FROM properties").fetchone()[0],
        "available_properties": connection.execute("SELECT COUNT(*) FROM properties WHERE status='available'").fetchone()[0],
        "clients": connection.execute("SELECT COUNT(*) FROM clients").fetchone()[0],
        "requests": connection.execute("SELECT COUNT(*) FROM requests WHERE status='active'").fetchone()[0],
    }


@app.get("/api/properties")
def list_properties(
    q: str = Query(default="", max_length=120),
    status_filter: str = Query(default="", alias="status", max_length=20),
    limit: int = Query(default=200, ge=1, le=500),
    connection: sqlite3.Connection = Depends(get_db),
) -> list[dict[str, Any]]:
    clauses: list[str] = []
    params: list[Any] = []
    if q.strip():
        pattern = f"%{q.strip()}%"
        clauses.append("(title LIKE ? OR wilaya LIKE ? OR city LIKE ? OR description LIKE ?)")
        params.extend([pattern] * 4)
    if status_filter:
        clauses.append("status = ?")
        params.append(status_filter)
    where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
    rows = connection.execute(
        f"SELECT * FROM properties {where} ORDER BY created_at DESC LIMIT ?", (*params, limit)
    ).fetchall()
    return [dict(row) for row in rows]


@app.post("/api/properties", status_code=status.HTTP_201_CREATED)
def create_property(
    payload: PropertyCreate, connection: sqlite3.Connection = Depends(get_db)
) -> dict[str, Any]:
    return insert_record(connection, "properties", payload.model_dump())


@app.get("/api/properties/export.csv", include_in_schema=False)
def export_properties(connection: sqlite3.Connection = Depends(get_db)) -> StreamingResponse:
    rows = connection.execute("SELECT * FROM properties ORDER BY created_at DESC").fetchall()
    output = io.StringIO(newline="")
    fields = ["id", "title", "property_type", "transaction_type", "wilaya", "city", "area_m2", "price", "currency", "bedrooms", "bathrooms", "description", "status", "created_at"]
    writer = csv.DictWriter(output, fieldnames=fields)
    writer.writeheader()
    writer.writerows([dict(row) for row in rows])
    content = "\ufeff" + output.getvalue()
    return StreamingResponse(
        iter([content.encode("utf-8")]),
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": "attachment; filename=aqarmesh-properties.csv"},
    )


@app.post("/api/properties/import.csv")
async def import_properties_csv(
    request: Request, connection: sqlite3.Connection = Depends(get_db)
) -> dict[str, Any]:
    """Import rows from CSV; invalid rows are reported and not inserted."""
    raw = await request.body()
    if len(raw) > 2_000_000:
        raise HTTPException(status_code=413, detail="CSV file exceeds the 2 MB limit")
    try:
        text = raw.decode("utf-8-sig")
        reader = csv.DictReader(io.StringIO(text))
    except UnicodeDecodeError as exc:
        raise HTTPException(status_code=400, detail="CSV must be UTF-8 encoded") from exc
    if not reader.fieldnames:
        raise HTTPException(status_code=400, detail="CSV header row is missing")
    imported = 0
    errors: list[dict[str, Any]] = []
    for line_number, row in enumerate(reader, start=2):
        allowed_fields = set(PropertyCreate.model_fields)
        normalized = {key: (value or "").strip() for key, value in row.items() if key in allowed_fields}
        for numeric in ("area_m2", "price", "bedrooms", "bathrooms"):
            if normalized.get(numeric) == "":
                normalized[numeric] = None
            elif numeric in normalized:
                try:
                    normalized[numeric] = float(normalized[numeric]) if numeric in ("area_m2", "price") else int(normalized[numeric])
                except ValueError:
                    errors.append({"line": line_number, "error": f"Invalid {numeric}"})
                    normalized = {}
                    break
        if not normalized:
            continue
        try:
            payload = PropertyCreate.model_validate(normalized).model_dump()
            insert_record(connection, "properties", payload)
            imported += 1
        except Exception as exc:  # validation errors are isolated per row
            errors.append({"line": line_number, "error": str(exc).splitlines()[0][:240]})
    return {"imported": imported, "errors": errors, "error_count": len(errors)}


@app.get("/api/clients")
def list_clients(connection: sqlite3.Connection = Depends(get_db)) -> list[dict[str, Any]]:
    rows = connection.execute(
        "SELECT c.*, (SELECT COUNT(*) FROM requests r WHERE r.client_id=c.id) AS request_count "
        "FROM clients c ORDER BY c.created_at DESC"
    ).fetchall()
    return [dict(row) for row in rows]


@app.post("/api/clients", status_code=status.HTTP_201_CREATED)
def create_client(
    payload: ClientCreate, connection: sqlite3.Connection = Depends(get_db)
) -> dict[str, Any]:
    return insert_record(connection, "clients", payload.model_dump())


@app.get("/api/requests")
def list_requests(
    client_id: str | None = None,
    connection: sqlite3.Connection = Depends(get_db),
) -> list[dict[str, Any]]:
    if client_id:
        rows = connection.execute(
            "SELECT r.*, c.name AS client_name FROM requests r JOIN clients c ON c.id=r.client_id "
            "WHERE r.client_id=? ORDER BY r.created_at DESC", (client_id,)
        ).fetchall()
    else:
        rows = connection.execute(
            "SELECT r.*, c.name AS client_name FROM requests r JOIN clients c ON c.id=r.client_id "
            "ORDER BY r.created_at DESC"
        ).fetchall()
    return [dict(row) for row in rows]


@app.post("/api/requests", status_code=status.HTTP_201_CREATED)
def create_request(
    payload: RequestCreate, connection: sqlite3.Connection = Depends(get_db)
) -> dict[str, Any]:
    client = connection.execute("SELECT id FROM clients WHERE id=?", (payload.client_id,)).fetchone()
    if client is None:
        raise HTTPException(status_code=404, detail="Client not found")
    return insert_record(connection, "requests", payload.model_dump())


@app.get("/api/requests/{request_id}/matches")
def get_matches(
    request_id: str,
    limit: int = Query(default=50, ge=1, le=200),
    connection: sqlite3.Connection = Depends(get_db),
) -> dict[str, Any]:
    request_row = connection.execute("SELECT * FROM requests WHERE id=?", (request_id,)).fetchone()
    if request_row is None:
        raise HTTPException(status_code=404, detail="Request not found")
    properties = [dict(row) for row in connection.execute(
        "SELECT * FROM properties WHERE status='available'"
    ).fetchall()]
    matches = rank_matches(dict(request_row), properties, limit=limit)
    return {"request": dict(request_row), "total": len(matches), "matches": matches}


@app.post("/api/clients/{client_id}/shares", status_code=status.HTTP_201_CREATED)
def create_share(
    client_id: str,
    payload: ShareCreate,
    request: Request,
    connection: sqlite3.Connection = Depends(get_db),
) -> dict[str, str]:
    client = connection.execute("SELECT id FROM clients WHERE id=?", (client_id,)).fetchone()
    requested = connection.execute(
        "SELECT id, client_id, status FROM requests WHERE id=?", (payload.request_id,)
    ).fetchone()
    if client is None or requested is None or requested["client_id"] != client_id:
        raise HTTPException(status_code=404, detail="Client or matching request not found")
    token = secrets.token_urlsafe(32)
    insert_record(connection, "shares", {
        "token": token, "client_id": client_id, "request_id": payload.request_id, "expires_at": None
    })
    base = str(request.base_url).rstrip("/")
    return {"url": f"{base}/catalog/{token}", "token": token}


@app.get("/api/public/{token}")
def get_public_catalog(
    token: str, connection: sqlite3.Connection = Depends(get_db)
) -> dict[str, Any]:
    share = connection.execute(
        "SELECT s.*, r.* FROM shares s JOIN requests r ON r.id=s.request_id WHERE s.token=?",
        (token,),
    ).fetchone()
    if share is None:
        raise HTTPException(status_code=404, detail="Catalog not found")
    share_data = dict(share)
    properties = [dict(row) for row in connection.execute(
        "SELECT * FROM properties WHERE status='available'"
    ).fetchall()]
    matches = rank_matches(share_data, properties, limit=100)
    safe_fields = ("id", "title", "property_type", "transaction_type", "wilaya", "city", "area_m2", "price", "currency", "bedrooms", "bathrooms", "description")
    safe_matches = [{key: item.get(key) for key in safe_fields} | {"score": item["score"]} for item in matches]
    return {"catalog_title": share_data["title"], "matches": safe_matches}


@app.get("/catalog/{token}", response_class=HTMLResponse, include_in_schema=False)
def public_catalog(token: str) -> FileResponse:
    # The public page fetches only the deliberately restricted /api/public payload.
    return FileResponse(STATIC_DIR / "catalog.html")
