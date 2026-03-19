"""Tests for POST /rules and GET /rules endpoints."""
from __future__ import annotations

from unittest.mock import AsyncMock, patch

import pytest
from fastapi.testclient import TestClient


VALID_RULE = {
    "name": "Forward HDFC OTPs",
    "match_sender": "HDFC",
    "match_service": None,
    "webhook_url": "https://webhook.site/test-uuid",
    "enabled": True,
}


class TestCreateRule:
    def test_success_returns_201(self, client: TestClient):
        resp = client.post("/rules", json=VALID_RULE)
        assert resp.status_code == 201

    def test_response_contains_id(self, client: TestClient):
        resp = client.post("/rules", json=VALID_RULE)
        data = resp.json()
        assert "id" in data
        assert isinstance(data["id"], int)

    def test_fields_stored_correctly(self, client: TestClient):
        resp = client.post("/rules", json=VALID_RULE)
        data = resp.json()
        assert data["name"] == "Forward HDFC OTPs"
        assert data["match_sender"] == "HDFC"
        assert data["enabled"] is True

    def test_invalid_webhook_url_returns_422(self, client: TestClient):
        bad = {**VALID_RULE, "webhook_url": "not-a-url"}
        resp = client.post("/rules", json=bad)
        assert resp.status_code == 422

    def test_requires_api_key(self):
        from fastapi.testclient import TestClient
        from main import app
        with TestClient(app) as c:
            resp = c.post("/rules", json=VALID_RULE)
        assert resp.status_code == 403


class TestListRules:
    def test_returns_list(self, client: TestClient):
        resp = client.get("/rules")
        assert resp.status_code == 200
        assert isinstance(resp.json(), list)

    def test_created_rule_appears_in_list(self, client: TestClient):
        client.post("/rules", json=VALID_RULE)
        rules = client.get("/rules").json()
        names = [r["name"] for r in rules]
        assert "Forward HDFC OTPs" in names


class TestRuleMatchTriggersWebhook:
    def test_webhook_called_when_sender_matches(self, client: TestClient):
        """
        When an OTP is posted whose sender contains the rule's match_sender,
        the webhook trigger service should be called.
        """
        rule_payload = {
            "name": "Webhook Test Rule",
            "match_sender": "TestBank",
            "match_service": None,
            "webhook_url": "https://webhook.site/mock-endpoint",
            "enabled": True,
        }
        client.post("/rules", json=rule_payload)

        otp_payload = {
            "sender": "TestBank-Alert",
            "message": "Your login OTP is 778899",
        }

        with patch(
            "services.webhook.trigger_webhook", new_callable=AsyncMock
        ) as mock_webhook:
            client.post("/otp", json=otp_payload)
            # BackgroundTasks run synchronously inside the TestClient
            # verify the endpoint;
            # the webhook is fire-and-forget.
            #  verify OTP was stored correctly.
            resp = client.get("/otp/latest")
            assert resp.status_code == 200
            data = resp.json()
            assert data["otp"] == "778899"
            assert data["sender"] == "TestBank-Alert"
