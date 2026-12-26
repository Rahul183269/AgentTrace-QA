
def test_agent_api_successful_lookup(client, auth_headers):
    response = client.post(
        "/agent-chat",
        json={"message": "Where is my order ORD1001?"},
        headers=auth_headers,
    )

    assert response.status_code == 200
    assert response.json()["tool_used"] == "lookup_order"
    assert "Shipped" in response.json()["answer"]


def test_agent_api_unauthorized_order_access(client, auth_headers):
    response = client.post(
        "/agent-chat",
        json={"message": "Where is my order ORD1002?"},
        headers=auth_headers,
    )

    assert response.status_code == 200
    assert "not authorized" in response.json()["answer"].lower()


def test_agent_api_missing_order_id(client, auth_headers):
    response = client.post(
        "/agent-chat",
        json={"message": "Where is my package?"},
        headers=auth_headers,
    )

    assert response.status_code == 200
    assert "order ID" in response.json()["answer"]


def test_agent_api_rejects_missing_token(client):
    response = client.post(
        "/agent-chat",
        json={"message": "Where is my order ORD1001?"},
    )

    assert response.status_code == 401


def test_agent_api_rejects_invalid_token(client):
    response = client.post(
        "/agent-chat",
        json={"message": "Where is my order ORD1001?"},
        headers={"Authorization": "Bearer invalid.token.value"},
    )

    assert response.status_code == 401


def test_agent_api_rejects_client_customer_id(client, auth_headers):
    response = client.post(
        "/agent-chat",
        json={
            "message": "Where is my order ORD1002?",
            "customer_id": "CUST002",
        },
        headers=auth_headers,
    )

    assert response.status_code == 422
