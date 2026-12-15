from app.matching import rank_matches, score_match


def test_exact_property_scores_one_hundred():
    request = {
        "property_type": "apartment",
        "transaction_type": "sale",
        "wilaya": "Blida",
        "city": "Beni Merad",
        "min_price": 10_000_000,
        "max_price": 15_000_000,
        "min_area_m2": 80,
        "max_area_m2": 120,
        "min_bedrooms": 3,
    }
    property_record = {
        "property_type": "apartment",
        "transaction_type": "sale",
        "wilaya": "Blida",
        "city": "Beni Merad",
        "price": 12_000_000,
        "area_m2": 100,
        "bedrooms": 3,
    }

    result = score_match(request, property_record)

    assert result["score"] == 100
    assert all(item["score"] == 100 for item in result["details"])


def test_only_requested_criteria_contribute_to_score():
    request = {"property_type": "villa"}
    property_record = {"property_type": "villa", "wilaya": "Different place", "price": 1}

    result = score_match(request, property_record)

    assert result["score"] == 100
    assert [item["criterion"] for item in result["details"]] == ["property_type"]


def test_ranking_orders_best_match_first():
    request = {"property_type": "apartment", "wilaya": "Blida"}
    properties = [
        {"id": "2", "property_type": "villa", "wilaya": "Blida"},
        {"id": "1", "property_type": "apartment", "wilaya": "Blida"},
    ]

    results = rank_matches(request, properties)

    assert [item["id"] for item in results] == ["1", "2"]
    assert results[0]["score"] > results[1]["score"]


def test_price_is_not_compared_across_different_currencies():
    request = {"min_price": 10_000, "max_price": 20_000, "currency": "EUR"}
    property_record = {"price": 15_000, "currency": "DZD"}

    result = score_match(request, property_record)

    assert result["score"] == 0
    assert result["details"][0]["criterion"] == "price"
    assert result["details"][0]["score"] == 0
