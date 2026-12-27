def test_create_eval_token(client):
    response = client.post(
        "/api/eval/token",
        json={
            "diet": "veg",
            "allergens": [],
            "city": "Delhi",
            "budget": 500,
        },
    )

    assert response.status_code == 200
    assert "token" in response.json()
    assert len(response.json()["token"]) > 20