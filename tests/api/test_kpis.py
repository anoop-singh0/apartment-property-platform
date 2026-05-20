"""KPIs router — analytics roll-up tests."""

import pytest


@pytest.fixture
def seeded_property(client):
    """One property with 4 units (2 occupied, 2 vacant) for the summary tests."""
    prop = client.post(
        "/properties/",
        json={
            "name": "Summary Prop",
            "address": "1 Summary Way",
            "city": "San Diego",
            "state": "CA",
            "zip_code": "92122",
            "year_built": 2020,
            "contact_email": "sum@example.com",
            "contact_phone": "(555) 000-0001",
        },
    ).json()
    base = {
        "property_id": prop["id"],
        "bedrooms": 2,
        "bathrooms": 1,
        "sqft": 900,
        "features": [],
    }
    units = [
        {"name": "U101", "rent": "2000.00", "is_vacant": False, **base},
        {"name": "U102", "rent": "2200.00", "is_vacant": False, **base},
        {"name": "U103", "rent": "2300.00", "is_vacant": True, **base},
        {"name": "U104", "rent": "2400.00", "is_vacant": True, **base},
    ]
    for u in units:
        assert client.post("/units/", json=u).status_code == 201
    return prop


def test_portfolio_summary(client, seeded_property):
    response = client.get("/kpis/summary")
    assert response.status_code == 200
    body = response.json()
    assert body["properties"] == 1
    assert body["total_units"] == 4
    assert body["occupied_units"] == 2
    # 2 / 4 = 0.5
    assert body["occupancy_rate"] == 0.5
    # only occupied units contribute revenue: 2000 + 2200 = 4200
    assert float(body["monthly_revenue"]) == 4200.0
    assert body["open_tickets"] == 0
    assert body["pending_applications"] == 0
