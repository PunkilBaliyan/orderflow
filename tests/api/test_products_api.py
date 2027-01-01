def test_get_product_returns_the_product(client):
    response = client.get("/api/v1/products/1")
    assert response.status_code == 200
    assert response.json() == {
        "id": 1,
        "sku": "SKU00001",
        "name": "Wireless Mouse",
        "price": "799.00",
        "category": "electronics",
        "stock": 40,
    }


def test_get_unknown_product_is_404(client):
    response = client.get("/api/v1/products/999")
    assert response.status_code == 404
    assert response.json() == {"detail": "Product not found"}


def test_get_product_with_id_zero_is_422(client):
    assert client.get("/api/v1/products/0").status_code == 422


def test_get_product_with_text_id_is_422(client):
    assert client.get("/api/v1/products/abc").status_code == 422


def test_list_products_returns_all_products(client):
    response = client.get("/api/v1/products")
    assert response.status_code == 200
    assert [p["name"] for p in response.json()] == [
        "Wireless Mouse",
        "Python Crash Course",
    ]
