def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["ok"] is True


def test_catalog_and_admin_order_flow(client):
    catalog = client.get("/api/v1/catalog/products")
    assert catalog.status_code == 200
    assert catalog.json()["items"][0]["slug"] == "calcetin-ski-mujer"

    denied = client.get("/api/v1/admin/orders")
    assert denied.status_code == 401

    login = client.post(
        "/api/v1/auth/login",
        json={"email": "admin@moletto.cl", "password": "moletto123"},
    )
    assert login.status_code == 200
    token = login.json()["token"]
    headers = {"Authorization": f"Bearer {token}"}

    placed = client.post(
        "/api/v1/orders",
        json={
            "name": "Ana",
            "email": "ana@moletto.cl",
            "items": [
                {
                    "productId": "mu-16",
                    "name": "Calcetín ski",
                    "size": "35-41",
                    "color": "Rosa",
                    "qty": 1,
                    "price": 8990,
                }
            ],
        },
    )
    assert placed.status_code == 200
    assert placed.json()["total"] == 8990

    orders = client.get("/api/v1/admin/orders", headers=headers)
    assert orders.status_code == 200
    assert len(orders.json()["items"]) == 1
