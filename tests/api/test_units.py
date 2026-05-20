"""Units router — CRUD + the rich filter set."""

import pytest


@pytest.fixture
def property_id(client):
    response = client.post(
        "/properties/",
        json={
            "name": "Fixture Prop",
            "address": "1 Fixture Way",
            "city": "San Diego",
            "state": "CA",
            "zip_code": "92122",
            "year_built": 2020,
            "contact_email": "fix@example.com",
            "contact_phone": "(555) 000-0000",
        },
    )
    assert response.status_code == 201
    return response.json()["id"]


def _make_unit(client, property_id, **overrides):
    payload = {
        "property_id": property_id,
        "name": "Unit 101",
        "bedrooms": 2,
        "bathrooms": 1.5,
        "sqft": 900,
        "rent": "2400.00",
        "is_vacant": True,
        "features": ["Balcony"],
        **overrides,
    }
    return client.post("/units/", json=payload)


def test_create_unit_201(client, property_id):
    response = _make_unit(client, property_id)
    assert response.status_code == 201, response.json()
    body = response.json()
    assert body["bedrooms"] == 2
    assert body["property_id"] == property_id


def test_list_units_filters_by_property(client, property_id):
    _make_unit(client, property_id, name="A")
    _make_unit(client, property_id, name="B")
    response = client.get(f"/units/?property_id={property_id}")
    assert response.status_code == 200
    assert response.json()["total"] == 2


def test_list_units_vacant_filter(client, property_id):
    _make_unit(client, property_id, name="A", is_vacant=True)
    _make_unit(client, property_id, name="B", is_vacant=False)
    response = client.get("/units/?is_vacant=true")
    assert response.status_code == 200
    body = response.json()
    assert body["total"] == 1
    assert body["items"][0]["is_vacant"] is True


def test_list_units_bedroom_range(client, property_id):
    _make_unit(client, property_id, name="Studio", bedrooms=0)
    _make_unit(client, property_id, name="1BR", bedrooms=1)
    _make_unit(client, property_id, name="2BR", bedrooms=2)
    _make_unit(client, property_id, name="3BR", bedrooms=3)
    response = client.get("/units/?min_bedrooms=1&max_bedrooms=2")
    body = response.json()
    assert body["total"] == 2
    names = {item["name"] for item in body["items"]}
    assert names == {"1BR", "2BR"}


def test_list_units_rent_range(client, property_id):
    _make_unit(client, property_id, name="Cheap", rent="1500")
    _make_unit(client, property_id, name="Mid", rent="2500")
    _make_unit(client, property_id, name="Expensive", rent="4000")
    response = client.get("/units/?min_rent=2000&max_rent=3000")
    body = response.json()
    assert body["total"] == 1
    assert body["items"][0]["name"] == "Mid"


def test_patch_unit(client, property_id):
    unit = _make_unit(client, property_id).json()
    response = client.patch(f"/units/{unit['id']}", json={"is_vacant": False, "rent": "2600"})
    assert response.status_code == 200
    body = response.json()
    assert body["is_vacant"] is False
    assert body["rent"] == "2600.00"
