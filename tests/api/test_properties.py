"""Properties router — CRUD + filtering."""


def _make_property(client, **overrides):
    payload = {
        "name": "Test Tower",
        "address": "123 Test St",
        "city": "San Diego",
        "state": "CA",
        "zip_code": "92122",
        "year_built": 2020,
        "contact_email": "test@example.com",
        "contact_phone": "(555) 555-1234",
        "amenities": ["Pool", "Gym"],
        **overrides,
    }
    return client.post("/properties/", json=payload)


def test_create_property_201(client):
    response = _make_property(client)
    assert response.status_code == 201, response.json()
    body = response.json()
    assert body["name"] == "Test Tower"
    assert "id" in body
    assert "created_at" in body


def test_list_properties_paginated(client):
    _make_property(client, name="Prop A")
    _make_property(client, name="Prop B", contact_email="b@example.com")
    response = client.get("/properties/?limit=10")
    assert response.status_code == 200
    body = response.json()
    assert body["total"] == 2
    assert len(body["items"]) == 2
    assert body["limit"] == 10
    assert body["offset"] == 0


def test_list_properties_city_filter(client):
    _make_property(client, name="SD Prop", city="San Diego", contact_email="sd@x.com")
    _make_property(client, name="LA Prop", city="Los Angeles", contact_email="la@x.com")
    response = client.get("/properties/?city=San Diego")
    assert response.status_code == 200
    body = response.json()
    assert body["total"] == 1
    assert body["items"][0]["city"] == "San Diego"


def test_get_property_404(client):
    response = client.get("/properties/00000000-0000-0000-0000-000000000000")
    assert response.status_code == 404


def test_patch_property(client):
    created = _make_property(client).json()
    response = client.patch(f"/properties/{created['id']}", json={"year_built": 2024})
    assert response.status_code == 200
    assert response.json()["year_built"] == 2024


def test_delete_property(client):
    created = _make_property(client).json()
    response = client.delete(f"/properties/{created['id']}")
    assert response.status_code == 204
    assert client.get(f"/properties/{created['id']}").status_code == 404
