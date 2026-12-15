"""Transparent, deterministic property-to-request scoring."""

from __future__ import annotations

from typing import Any

WEIGHTS = {
    "property_type": 28,
    "transaction_type": 18,
    "location": 20,
    "price": 18,
    "area": 10,
    "bedrooms": 6,
}


def _range_score(value: float | int | None, minimum: float | int | None, maximum: float | int | None) -> float | None:
    """Score a numeric value against optional bounds; 100 means fully in range."""
    if minimum is None and maximum is None:
        return None
    if value is None:
        return 0.0
    number = float(value)
    if minimum is not None and number < minimum:
        return max(0.0, 100.0 * number / max(float(minimum), 1.0))
    if maximum is not None and number > maximum:
        overrun = number - float(maximum)
        return max(0.0, 100.0 * (1.0 - overrun / max(float(maximum), 1.0)))
    return 100.0


def score_match(request: dict[str, Any], property_record: dict[str, Any]) -> dict[str, Any]:
    """Return a normalized 0–100 score and criterion-level explanation."""
    scores: dict[str, float] = {}
    details: list[dict[str, Any]] = []

    def add(key: str, score: float, label: str) -> None:
        scores[key] = score
        details.append({"criterion": key, "label": label, "score": round(score)})

    if request.get("property_type"):
        add("property_type", 100.0 if request["property_type"] == property_record.get("property_type") else 0.0, "نوع العقار")
    if request.get("transaction_type"):
        add("transaction_type", 100.0 if request["transaction_type"] == property_record.get("transaction_type") else 0.0, "نوع المعاملة")

    wanted_wilaya = (request.get("wilaya") or "").strip().casefold()
    wanted_city = (request.get("city") or "").strip().casefold()
    if wanted_wilaya or wanted_city:
        actual_wilaya = (property_record.get("wilaya") or "").strip().casefold()
        actual_city = (property_record.get("city") or "").strip().casefold()
        checks = []
        if wanted_wilaya:
            checks.append(100.0 if wanted_wilaya == actual_wilaya else 0.0)
        if wanted_city:
            checks.append(100.0 if wanted_city == actual_city else 0.0)
        add("location", sum(checks) / len(checks), "الموقع")

    price_score = _range_score(property_record.get("price"), request.get("min_price"), request.get("max_price"))
    if price_score is not None:
        requested_currency = request.get("currency", "DZD")
        property_currency = property_record.get("currency", "DZD")
        if requested_currency != property_currency:
            price_score = 0.0
        add("price", price_score, "السعر والعملة")
    area_score = _range_score(property_record.get("area_m2"), request.get("min_area_m2"), request.get("max_area_m2"))
    if area_score is not None:
        add("area", area_score, "المساحة")
    if request.get("min_bedrooms") is not None:
        actual = property_record.get("bedrooms")
        wanted = int(request["min_bedrooms"])
        bedroom_score = 0.0 if actual is None else (100.0 if int(actual) >= wanted else 100.0 * int(actual) / max(wanted, 1))
        add("bedrooms", bedroom_score, "غرف النوم")

    total_weight = sum(WEIGHTS[key] for key in scores)
    score = 0.0 if not total_weight else sum(scores[key] * WEIGHTS[key] for key in scores) / total_weight
    return {"score": round(score, 1), "details": details}


def rank_matches(request: dict[str, Any], properties: list[dict[str, Any]], limit: int = 50) -> list[dict[str, Any]]:
    """Score, annotate, and rank available properties for one client request."""
    ranked = []
    for record in properties:
        result = score_match(request, record)
        ranked.append({**record, **result})
    ranked.sort(key=lambda item: (-item["score"], item.get("created_at", ""), item.get("id", "")))
    return ranked[:limit]
