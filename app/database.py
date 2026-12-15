"""SQLite persistence layer for AQARMESH."""

from __future__ import annotations

import os
import sqlite3
from collections.abc import Generator
from pathlib import Path

DEFAULT_DB_PATH = Path(__file__).resolve().parent.parent / "data" / "aqarmesh.sqlite3"
DB_PATH = Path(os.getenv("AQARMESH_DB_PATH", str(DEFAULT_DB_PATH)))

SCHEMA = """
PRAGMA foreign_keys = ON;
CREATE TABLE IF NOT EXISTS properties (
    id TEXT PRIMARY KEY,
    title TEXT NOT NULL,
    property_type TEXT NOT NULL,
    transaction_type TEXT NOT NULL,
    wilaya TEXT NOT NULL,
    city TEXT NOT NULL DEFAULT '',
    area_m2 REAL,
    price REAL,
    currency TEXT NOT NULL DEFAULT 'DZD',
    bedrooms INTEGER,
    bathrooms INTEGER,
    description TEXT NOT NULL DEFAULT '',
    status TEXT NOT NULL DEFAULT 'available',
    created_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_properties_search
    ON properties(status, property_type, transaction_type, wilaya);

CREATE TABLE IF NOT EXISTS clients (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    phone TEXT NOT NULL DEFAULT '',
    email TEXT NOT NULL DEFAULT '',
    notes TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS requests (
    id TEXT PRIMARY KEY,
    client_id TEXT NOT NULL REFERENCES clients(id) ON DELETE CASCADE,
    title TEXT NOT NULL,
    property_type TEXT,
    transaction_type TEXT,
    wilaya TEXT,
    city TEXT,
    min_price REAL,
    max_price REAL,
    currency TEXT NOT NULL DEFAULT 'DZD',
    min_area_m2 REAL,
    max_area_m2 REAL,
    min_bedrooms INTEGER,
    notes TEXT NOT NULL DEFAULT '',
    status TEXT NOT NULL DEFAULT 'active',
    created_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_requests_client ON requests(client_id, status);

CREATE TABLE IF NOT EXISTS shares (
    id TEXT PRIMARY KEY,
    token TEXT NOT NULL UNIQUE,
    client_id TEXT NOT NULL REFERENCES clients(id) ON DELETE CASCADE,
    request_id TEXT NOT NULL REFERENCES requests(id) ON DELETE CASCADE,
    created_at TEXT NOT NULL,
    expires_at TEXT
);
"""


def connect() -> sqlite3.Connection:
    """Open a configured SQLite connection."""
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(DB_PATH, timeout=10, check_same_thread=False)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    connection.execute("PRAGMA journal_mode = WAL")
    return connection


def init_db() -> None:
    """Create tables and indexes if they do not exist."""
    with connect() as connection:
        connection.executescript(SCHEMA)


def get_db() -> Generator[sqlite3.Connection, None, None]:
    """FastAPI dependency yielding one database connection per request."""
    connection = connect()
    try:
        yield connection
    finally:
        connection.close()
