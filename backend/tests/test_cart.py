def test_view_empty_cart(client):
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
        "/api/cart/",
        headers={
            "Authorization": f"Bearer {token}"
        },
    )

    assert response.status_code == 200
    assert isinstance(response.json(), dict)