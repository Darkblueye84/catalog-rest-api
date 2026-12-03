def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_ready(client):
    r = client.get("/ready")
    assert r.status_code == 200
    assert r.json()["status"] == "ready"


def test_metrics(client):
    client.get("/health")
    r = client.get("/metrics")
    assert r.status_code == 200
    assert "http_requests_total" in r.text


def test_category_crud(client, api_prefix):
    base = f"{api_prefix}/categories"
    r = client.post(base, json={"slug": "widgets", "name": "Widgets"})
    assert r.status_code == 201
    cid = r.json()["id"]

    r = client.get(base)
    assert r.status_code == 200
    body = r.json()
    assert body["total"] == 1
    assert body["categories"][0]["slug"] == "widgets"

    r = client.patch(f"{base}/{cid}", json={"name": "Widgets Pro"})
    assert r.status_code == 200
    assert r.json()["name"] == "Widgets Pro"

    r = client.delete(f"{base}/{cid}")
    assert r.status_code == 204

    r = client.get(f"{base}/{cid}")
    assert r.status_code == 404


def test_item_happy_path(client, api_prefix):
    cat = client.post(
        f"{api_prefix}/categories",
        json={"slug": "gear", "name": "Gear"},
    ).json()
    base = f"{api_prefix}/items"
    r = client.post(
        base,
        json={"sku": "A-100", "name": "Router", "price": 120.5, "category_id": cat["id"]},
    )
    assert r.status_code == 201
    item = r.json()
    assert item["price"] == 120.5

    r = client.get(base, params={"sku": "A-100"})
    assert r.status_code == 200
    assert r.json()["total"] == 1

    r = client.patch(f"{base}/{item['id']}", json={"price": 99.99})
    assert r.status_code == 200
    assert r.json()["price"] == 99.99

    r = client.delete(f"{base}/{item['id']}")
    assert r.status_code == 204


def test_validation_error(client, api_prefix):
    r = client.post(f"{api_prefix}/items", json={"sku": "", "name": "X", "price": -1})
    assert r.status_code == 422


def test_not_found(client, api_prefix):
    r = client.get(f"{api_prefix}/items/99999")
    assert r.status_code == 404


def test_conflict_sku(client, api_prefix):
    base = f"{api_prefix}/items"
    payload = {"sku": "DUP-1", "name": "One", "price": 1.0}
    assert client.post(base, json=payload).status_code == 201
    r = client.post(base, json=payload)
    assert r.status_code == 409


def test_conflict_category_slug(client, api_prefix):
    base = f"{api_prefix}/categories"
    payload = {"slug": "dup", "name": "Dup"}
    assert client.post(base, json=payload).status_code == 201
    r = client.post(base, json=payload)
    assert r.status_code == 409


def test_category_delete_with_items_conflict(client, api_prefix):
    cat = client.post(
        f"{api_prefix}/categories",
        json={"slug": "blocked", "name": "Blocked"},
    ).json()
    client.post(
        f"{api_prefix}/items",
        json={"sku": "B-1", "name": "Item", "price": 10, "category_id": cat["id"]},
    )
    r = client.delete(f"{api_prefix}/categories/{cat['id']}")
    assert r.status_code == 409


def test_pagination(client, api_prefix):
    base = f"{api_prefix}/items"
    for i in range(5):
        client.post(base, json={"sku": f"P-{i}", "name": f"Item {i}", "price": 1.0})
    r = client.get(base, params={"limit": 2, "offset": 2})
    assert r.status_code == 200
    data = r.json()
    assert data["total"] == 5
    assert len(data["items"]) == 2


def test_unauthorized_missing_key(auth_client, api_prefix):
    client, _key = auth_client
    r = client.get(f"{api_prefix}/items")
    assert r.status_code == 401


def test_unauthorized_invalid_key(auth_client, api_prefix):
    client, _key = auth_client
    r = client.get(f"{api_prefix}/items", headers={"X-API-Key": "bad-key"})
    assert r.status_code == 401


def test_authorized_with_key(auth_client, api_prefix):
    client, key = auth_client
    r = client.get(f"{api_prefix}/items", headers={"X-API-Key": key})
    assert r.status_code == 200


def test_filter_by_category_and_q(client, api_prefix):
    c1 = client.post(f"{api_prefix}/categories", json={"slug": "a", "name": "Alpha"}).json()
    c2 = client.post(f"{api_prefix}/categories", json={"slug": "b", "name": "Beta"}).json()
    client.post(
        f"{api_prefix}/items",
        json={"sku": "F-1", "name": "Alpha Widget", "price": 2, "category_id": c1["id"]},
    )
    client.post(
        f"{api_prefix}/items",
        json={"sku": "F-2", "name": "Beta Gadget", "price": 3, "category_id": c2["id"]},
    )
    r = client.get(f"{api_prefix}/items", params={"category_id": c1["id"]})
    assert r.json()["total"] == 1
    r = client.get(f"{api_prefix}/items", params={"q": "widget"})
    assert r.json()["total"] == 1