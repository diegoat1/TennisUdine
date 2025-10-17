"""Authentication endpoint tests."""

from __future__ import annotations

from fastapi.testclient import TestClient


def test_register_and_login_flow(client: TestClient) -> None:
    payload = {
        "email": "player1@example.com",
        "password": "StrongPass1",
        "first_name": "Player",
        "last_name": "One",
        "city": "Udine",
        "playing_hand": "right",
        "initial_rating": 1200,
        "preferred_surfaces": "clay,hard",
        "available_time_slots": "weekday_evenings",
    }

    response = client.post("/api/auth/register", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["email"] == payload["email"]
    assert data["profile"]["preferred_surfaces"] == "clay,hard"
    assert data["profile"]["available_time_slots"] == "weekday_evenings"

    login_response = client.post(
        "/api/auth/token",
        data={"username": payload["email"], "password": payload["password"]},
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    assert login_response.status_code == 200
    tokens = login_response.json()
    assert "access_token" in tokens
    assert tokens["token_type"] == "bearer"

    refresh_payload = {"refresh_token": tokens["refresh_token"]}
    refreshed = client.post("/api/auth/refresh", json=refresh_payload)
    assert refreshed.status_code == 200
    assert "access_token" in refreshed.json()
