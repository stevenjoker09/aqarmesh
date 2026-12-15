from fastapi.testclient import TestClient

from app import database
from app.main import app


def test_property_request_matching_and_private_catalog(monkeypatch, tmp_path):
    monkeypatch.setattr(database, "DB_PATH", tmp_path / "test.sqlite3")
    with TestClient(app) as client:
        property_response = client.post("/api/properties", json={
            "title": "شقة تجريبية",
            "property_type": "apartment",
            "transaction_type": "sale",
            "wilaya": "Blida",
            "city": "Beni Merad",
            "price": 12_000_000,
            "currency": "DZD",
            "area_m2": 100,
            "bedrooms": 3,
            "description": "بيانات خيالية للاختبار",
        })
        assert property_response.status_code == 201

        client_response = client.post("/api/clients", json={
            "name": "عميل تجريبي",
            "phone": "0000000000",
            "email": "test@example.invalid",
            "notes": "ملاحظة داخلية سرية للاختبار",
        })
        assert client_response.status_code == 201
        client_id = client_response.json()["id"]

        request_response = client.post("/api/requests", json={
            "client_id": client_id,
            "title": "شقة للبيع في البليدة",
            "property_type": "apartment",
            "transaction_type": "sale",
            "wilaya": "Blida",
            "city": "Beni Merad",
            "max_price": 15_000_000,
        })
        assert request_response.status_code == 201
        request_id = request_response.json()["id"]

        matches_response = client.get(f"/api/requests/{request_id}/matches")
        assert matches_response.status_code == 200
        assert matches_response.json()["total"] == 1
        assert matches_response.json()["matches"][0]["score"] == 100

        share_response = client.post(
            f"/api/clients/{client_id}/shares", json={"request_id": request_id}
        )
        assert share_response.status_code == 201
        token = share_response.json()["token"]
        public_response = client.get(f"/api/public/{token}")
        assert public_response.status_code == 200
        public_text = public_response.text
        assert "شقة تجريبية" in public_text
        assert "0000000000" not in public_text
        assert "ملاحظة داخلية سرية" not in public_text


def test_csv_import_accepts_export_columns(monkeypatch, tmp_path):
    monkeypatch.setattr(database, "DB_PATH", tmp_path / "csv.sqlite3")
    csv_text = (
        "id,title,property_type,transaction_type,wilaya,city,area_m2,price,currency,"
        "bedrooms,bathrooms,description,status,created_at\n"
        "old-id,CSV apartment,apartment,sale,Blida,Beni Merad,90,10000000,DZD,3,1,Example,available,2026-01-01\n"
    )
    with TestClient(app) as client:
        result = client.post(
            "/api/properties/import.csv",
            content=csv_text,
            headers={"Content-Type": "text/csv"},
        )
        assert result.status_code == 200
        assert result.json()["imported"] == 1
        assert result.json()["error_count"] == 0
        assert len(client.get("/api/properties").json()) == 1


def test_request_requires_at_least_one_real_criterion(monkeypatch, tmp_path):
    monkeypatch.setattr(database, "DB_PATH", tmp_path / "empty-request.sqlite3")
    with TestClient(app) as client:
        created = client.post("/api/clients", json={"name": "عميل تجريبي"})
        response = client.post("/api/requests", json={
            "client_id": created.json()["id"],
            "title": "طلب فارغ",
            "wilaya": "   ",
            "city": "",
        })
        assert response.status_code == 422


def test_bundled_demo_csv_imports_all_synthetic_rows(monkeypatch, tmp_path):
    from pathlib import Path

    monkeypatch.setattr(database, "DB_PATH", tmp_path / "demo.sqlite3")
    sample = Path(__file__).parents[1] / "examples" / "demo-properties.csv"
    with TestClient(app) as client:
        result = client.post(
            "/api/properties/import.csv",
            content=sample.read_text(encoding="utf-8"),
            headers={"Content-Type": "text/csv; charset=utf-8"},
        )
        assert result.status_code == 200
        assert result.json()["imported"] == 6
        assert result.json()["error_count"] == 0
