"""Tests for GET /otp endpoints."""
from __future__ import annotations

import pytest
from fastapi.testclient import TestClient


VALID_PAYLOAD = {
    "sender": "HDFC-Bank",
    "message": "Your OTP is 482910. Valid for 5 minutes. Do not share.",
}

NO_OTP_PAYLOAD = {
    "sender": "SomeService",
    "message": "Welcome to our platform! No code here.",
}


class TestPostOTP:
    def test_success_returns_201(self, client: TestClient):
        resp = client.post("/otp", json=VALID_PAYLOAD)
        assert resp.status_code == 201

    def test_extracted_otp_is_correct(self, client: TestClient):
        resp = client.post("/otp", json=VALID_PAYLOAD)
        data = resp.json()
        assert data["otp"] == "482910"

    def test_sender_is_stored(self, client: TestClient):
        resp = client.post("/otp", json=VALID_PAYLOAD)
        data = resp.json()
        assert data["sender"] == "HDFC-Bank"

    def test_service_detected(self, client: TestClient):
        """HDFC-Bank should resolve to 'Banking' service."""
        resp = client.post("/otp", json=VALID_PAYLOAD)
        data = resp.json()
        assert data["service"] == "Banking"

    def test_no_otp_in_message_returns_none(self, client: TestClient):
        resp = client.post("/otp", json=NO_OTP_PAYLOAD)
        assert resp.status_code == 201
        assert resp.json()["otp"] is None

    def test_missing_sender_returns_422(self, client: TestClient):
        resp = client.post("/otp", json={"message": "OTP 1234"})
        assert resp.status_code == 422

    def test_requires_api_key(self):
        """Requests without X-API-Key should be rejected."""
        from fastapi.testclient import TestClient
        from main import app
        with TestClient(app) as c:
            resp = c.post("/otp", json=VALID_PAYLOAD)
        assert resp.status_code == 403


class TestGetLatestOTP:
    def test_returns_200_after_insert(self, client: TestClient):
        client.post("/otp", json=VALID_PAYLOAD)
        resp = client.get("/otp/latest")
        assert resp.status_code == 200

    def test_response_has_expected_fields(self, client: TestClient):
        client.post("/otp", json=VALID_PAYLOAD)
        data = client.get("/otp/latest").json()
        for field in ("id", "sender", "message", "otp", "service", "timestamp"):
            assert field in data


class TestGetAllOTPs:
    def test_returns_list(self, client: TestClient):
        resp = client.get("/otp/all")
        assert resp.status_code == 200
        assert isinstance(resp.json(), list)

    def test_pagination_limit(self, client: TestClient):
        resp = client.get("/otp/all?limit=1")
        assert resp.status_code == 200
        assert len(resp.json()) <= 1
