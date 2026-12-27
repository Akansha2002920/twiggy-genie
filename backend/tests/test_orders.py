def test_view_empty_order_history(client):
    token_response = client.post(
        "/api/eval/token",
        json={
            "diet": "veg",
            "allergens": [],
            "city": "Delhi",
            "budget": 500,
        },
    )

    token = token_response.json()["token"]

    response = client.get(
        "/api/orders/",
        headers={
            "Authorization": f"Bearer {token}"
        },
    )

    assert response.status_code == 200
    assert isinstance(response.json(), (list, dict))