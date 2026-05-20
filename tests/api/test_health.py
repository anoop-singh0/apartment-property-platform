"""Healthcheck tests."""


def test_health_returns_ok(client):
    response = client.get("/health")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["database"] == "ok"


def test_root_returns_docs_pointer(client):
    response = client.get("/")
    assert response.status_code == 200
    body = response.json()
    assert "docs" in body
    assert body["docs"] == "/docs"


def test_openapi_schema_renders(client):
    response = client.get("/openapi.json")
    assert response.status_code == 200
    schema = response.json()
    # Confirm every router is registered.
    paths = schema["paths"]
    for expected in [
        "/properties/",
        "/units/",
        "/applicants/",
        "/applications/",
        "/tours/",
        "/kpis/",
    ]:
        assert expected in paths, f"missing path: {expected}"
