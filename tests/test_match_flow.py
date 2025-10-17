"""End-to-end test for the match lifecycle."""

from __future__ import annotations

from fastapi.testclient import TestClient


def register_user(client: TestClient, email: str, password: str, first: str, last: str) -> int:
    response = client.post(
        "/api/auth/register",
        json={
            "email": email,
            "password": password,
            "first_name": first,
            "last_name": last,
            "city": "Udine",
            "playing_hand": "right",
            "initial_rating": 1200,
        },
    )
    assert response.status_code == 200
    return response.json()["id"]


def login(client: TestClient, email: str, password: str) -> str:
    response = client.post(
        "/api/auth/token",
        data={"username": email, "password": password},
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    assert response.status_code == 200
    return response.json()["access_token"]


def test_full_match_confirmation_flow(client: TestClient) -> None:
    user1_id = register_user(client, "challenger@example.com", "StrongPass1", "Challenger", "One")
    user2_id = register_user(client, "opponent@example.com", "StrongPass2", "Opponent", "Two")

    token_user1 = login(client, "challenger@example.com", "StrongPass1")
    token_user2 = login(client, "opponent@example.com", "StrongPass2")

    create_response = client.post(
        "/api/matches/",
        json={
            "opponent_id": user2_id,
            "city": "Udine",
            "surface": "clay",
            "notes": "Evening friendly",
        },
        headers={"Authorization": f"Bearer {token_user1}"},
    )
    assert create_response.status_code == 201
    match = create_response.json()
    match_id = match["id"]
    assert match["status"] == "pending"

    accept_response = client.post(
        f"/api/matches/{match_id}/accept",
        headers={"Authorization": f"Bearer {token_user2}"},
    )
    assert accept_response.status_code == 200
    assert accept_response.json()["status"] == "accepted"

    report_response = client.post(
        f"/api/matches/{match_id}/report",
        json={"winner_id": user1_id, "score": "6-3 6-4"},
        headers={"Authorization": f"Bearer {token_user1}"},
    )
    assert report_response.status_code == 200
    assert report_response.json()["status"] == "reported"

    confirm_response = client.post(
        f"/api/matches/{match_id}/confirm",
        headers={"Authorization": f"Bearer {token_user2}"},
    )
    assert confirm_response.status_code == 200
    assert confirm_response.json()["status"] == "completed"

    final_state = client.get(
        f"/api/matches/{match_id}",
        headers={"Authorization": f"Bearer {token_user1}"},
    )
    assert final_state.status_code == 200
    body = final_state.json()
    assert body["status"] == "completed"
    assert body["reported_score"] == "6-3 6-4"
