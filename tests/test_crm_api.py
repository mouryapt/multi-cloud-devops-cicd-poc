"""
Tests for the CRM API Flask application.
Covers CRUD operations, validation, health checks, and cloud info endpoints.
"""

import json
import pytest


# ── Health & Readiness ────────────────────────────────────────────────────────

class TestHealthEndpoints:

    def test_health_returns_200(self, client):
        resp = client.get("/health")
        assert resp.status_code == 200

    def test_health_returns_ok_status(self, client):
        data = resp = client.get("/health").get_json()
        assert data["status"] == "ok"

    def test_health_includes_timestamp(self, client):
        data = client.get("/health").get_json()
        assert "timestamp" in data

    def test_health_includes_cloud_provider(self, client):
        data = client.get("/health").get_json()
        assert "cloud_provider" in data

    def test_readiness_returns_200(self, client):
        resp = client.get("/ready")
        assert resp.status_code == 200

    def test_readiness_returns_ready_true(self, client):
        data = client.get("/ready").get_json()
        assert data["ready"] is True

    def test_cloud_info_returns_200(self, client):
        resp = client.get("/cloud-info")
        assert resp.status_code == 200

    def test_cloud_info_has_expected_keys(self, client):
        data = client.get("/cloud-info").get_json()
        assert "cloud_provider" in data
        assert "environment" in data
        assert "db_backend" in data


# ── Contact CRUD ──────────────────────────────────────────────────────────────

class TestContactCRUD:

    def test_list_contacts_empty(self, client):
        resp = client.get("/contacts")
        assert resp.status_code == 200
        data = resp.get_json()
        assert data["contacts"] == []
        assert data["total"] == 0

    def test_create_contact_returns_201(self, client, sample_contact):
        resp = client.post("/contacts", json=sample_contact)
        assert resp.status_code == 201

    def test_create_contact_returns_id(self, client, sample_contact):
        data = client.post("/contacts", json=sample_contact).get_json()
        assert "id" in data

    def test_create_contact_sets_active_status(self, client, sample_contact):
        data = client.post("/contacts", json=sample_contact).get_json()
        assert data["status"] == "active"

    def test_create_contact_sets_zero_score(self, client, sample_contact):
        data = client.post("/contacts", json=sample_contact).get_json()
        assert data["score"] == 0

    def test_create_contact_preserves_email(self, client, sample_contact):
        data = client.post("/contacts", json=sample_contact).get_json()
        assert data["email"] == sample_contact["email"]

    def test_create_contact_duplicate_email_returns_409(self, client, sample_contact):
        client.post("/contacts", json=sample_contact)
        resp = client.post("/contacts", json=sample_contact)
        assert resp.status_code == 409

    def test_create_contact_missing_email_returns_400(self, client):
        resp = client.post("/contacts", json={"first_name": "X", "last_name": "Y"})
        assert resp.status_code == 400

    def test_create_contact_missing_first_name_returns_400(self, client):
        resp = client.post("/contacts", json={"email": "a@b.com", "last_name": "Y"})
        assert resp.status_code == 400

    def test_get_contact_returns_200(self, client, sample_contact):
        created = client.post("/contacts", json=sample_contact).get_json()
        resp = client.get(f"/contacts/{created['id']}")
        assert resp.status_code == 200

    def test_get_contact_returns_correct_email(self, client, sample_contact):
        created = client.post("/contacts", json=sample_contact).get_json()
        data = client.get(f"/contacts/{created['id']}").get_json()
        assert data["email"] == sample_contact["email"]

    def test_get_nonexistent_contact_returns_404(self, client):
        resp = client.get("/contacts/nonexistent-id")
        assert resp.status_code == 404

    def test_update_contact_score(self, client, sample_contact):
        created = client.post("/contacts", json=sample_contact).get_json()
        resp = client.patch(f"/contacts/{created['id']}", json={"score": 75})
        assert resp.status_code == 200
        assert resp.get_json()["score"] == 75

    def test_update_contact_status(self, client, sample_contact):
        created = client.post("/contacts", json=sample_contact).get_json()
        resp = client.patch(f"/contacts/{created['id']}", json={"status": "unsubscribed"})
        assert resp.status_code == 200
        assert resp.get_json()["status"] == "unsubscribed"

    def test_update_nonexistent_contact_returns_404(self, client):
        resp = client.patch("/contacts/bad-id", json={"score": 10})
        assert resp.status_code == 404

    def test_delete_contact_returns_200(self, client, sample_contact):
        created = client.post("/contacts", json=sample_contact).get_json()
        resp = client.delete(f"/contacts/{created['id']}")
        assert resp.status_code == 200

    def test_delete_contact_removes_from_list(self, client, sample_contact):
        created = client.post("/contacts", json=sample_contact).get_json()
        client.delete(f"/contacts/{created['id']}")
        resp = client.get("/contacts")
        assert resp.get_json()["total"] == 0

    def test_delete_nonexistent_contact_returns_404(self, client):
        resp = client.delete("/contacts/bad-id")
        assert resp.status_code == 404

    def test_list_contacts_after_creation(self, client, sample_contact):
        client.post("/contacts", json=sample_contact)
        data = client.get("/contacts").get_json()
        assert data["total"] == 1


# ── Campaign CRUD ─────────────────────────────────────────────────────────────

class TestCampaignCRUD:

    def test_list_campaigns_empty(self, client):
        resp = client.get("/campaigns")
        assert resp.status_code == 200
        assert resp.get_json()["campaigns"] == []

    def test_create_campaign_returns_201(self, client, sample_campaign):
        resp = client.post("/campaigns", json=sample_campaign)
        assert resp.status_code == 201

    def test_create_campaign_returns_id(self, client, sample_campaign):
        data = client.post("/campaigns", json=sample_campaign).get_json()
        assert "id" in data

    def test_create_campaign_sets_draft_status(self, client, sample_campaign):
        data = client.post("/campaigns", json=sample_campaign).get_json()
        assert data["status"] == "draft"

    def test_create_campaign_invalid_type_returns_400(self, client):
        resp = client.post("/campaigns", json={"name": "X", "type": "invalid"})
        assert resp.status_code == 400

    def test_create_campaign_missing_name_returns_400(self, client):
        resp = client.post("/campaigns", json={"type": "email"})
        assert resp.status_code == 400

    def test_get_campaign_returns_200(self, client, sample_campaign):
        created = client.post("/campaigns", json=sample_campaign).get_json()
        resp = client.get(f"/campaigns/{created['id']}")
        assert resp.status_code == 200

    def test_get_nonexistent_campaign_returns_404(self, client):
        resp = client.get("/campaigns/bad-id")
        assert resp.status_code == 404

    def test_list_campaigns_after_creation(self, client, sample_campaign):
        client.post("/campaigns", json=sample_campaign)
        data = client.get("/campaigns").get_json()
        assert len(data["campaigns"]) == 1
