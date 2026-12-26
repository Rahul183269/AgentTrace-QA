
def test_async_orders_requires_authentication(client):
    response = client.get("/async/my-orders")

    assert response.status_code == 401


def test_async_orders_with_valid_token(client, auth_headers):
    response = client.get(
        "/async/my-orders",
        headers=auth_headers,
    )

    assert response.status_code == 200
    assert isinstance(response.json(), list)

    for order in response.json():
        assert "order_id" in order
        assert "status" in order
        assert "tracking_number" in order
