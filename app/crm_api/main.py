"""
CRM API — Flask application for digital marketing CRM.
Demonstrates multi-cloud integration patterns.
"""

import os
import uuid
import logging
from datetime import datetime, timezone
from flask import Flask, jsonify, request, abort

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)

# In-memory store for testing (replaced by real DB in deployed environments)
_contacts: dict = {}
_campaigns: dict = {}


# ── Health ────────────────────────────────────────────────────────────────────

@app.route("/health", methods=["GET"])
def health():
    """Health check endpoint for Kubernetes liveness/readiness probes."""
    return jsonify({
        "status": "ok",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "cloud_provider": os.environ.get("CLOUD_PROVIDER", "unknown"),
    }), 200


@app.route("/ready", methods=["GET"])
def readiness():
    """Readiness probe — verifies app is ready to serve traffic."""
    return jsonify({"ready": True}), 200


# ── Contacts ──────────────────────────────────────────────────────────────────

@app.route("/contacts", methods=["GET"])
def list_contacts():
    """List all contacts."""
    contacts = list(_contacts.values())
    return jsonify({"contacts": contacts, "total": len(contacts)}), 200


@app.route("/contacts", methods=["POST"])
def create_contact():
    """Create a new contact."""
    data = request.get_json()
    if not data:
        abort(400, "Request body must be JSON")

    required = ["email", "first_name", "last_name"]
    missing = [f for f in required if f not in data]
    if missing:
        abort(400, f"Missing required fields: {missing}")

    if data["email"] in {c["email"] for c in _contacts.values()}:
        abort(409, f"Contact with email {data['email']} already exists")

    contact_id = str(uuid.uuid4())
    contact = {
        "id": contact_id,
        "email": data["email"],
        "first_name": data["first_name"],
        "last_name": data["last_name"],
        "company": data.get("company"),
        "phone": data.get("phone"),
        "status": "active",
        "source": data.get("source", "manual"),
        "score": 0,
        "tags": data.get("tags", []),
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    _contacts[contact_id] = contact
    logger.info(f"Created contact: {contact_id}")
    return jsonify(contact), 201


@app.route("/contacts/<contact_id>", methods=["GET"])
def get_contact(contact_id: str):
    """Get a single contact by ID."""
    contact = _contacts.get(contact_id)
    if not contact:
        abort(404, f"Contact {contact_id} not found")
    return jsonify(contact), 200


@app.route("/contacts/<contact_id>", methods=["PATCH"])
def update_contact(contact_id: str):
    """Update a contact's fields."""
    contact = _contacts.get(contact_id)
    if not contact:
        abort(404, f"Contact {contact_id} not found")
    data = request.get_json()
    if not data:
        abort(400, "Request body must be JSON")
    # Allowed fields to update
    updatable = ["first_name", "last_name", "company", "phone", "status", "score", "tags"]
    for field in updatable:
        if field in data:
            contact[field] = data[field]
    contact["updated_at"] = datetime.now(timezone.utc).isoformat()
    return jsonify(contact), 200


@app.route("/contacts/<contact_id>", methods=["DELETE"])
def delete_contact(contact_id: str):
    """Delete a contact."""
    if contact_id not in _contacts:
        abort(404, f"Contact {contact_id} not found")
    del _contacts[contact_id]
    return jsonify({"deleted": contact_id}), 200


# ── Campaigns ─────────────────────────────────────────────────────────────────

@app.route("/campaigns", methods=["GET"])
def list_campaigns():
    """List all campaigns."""
    return jsonify({"campaigns": list(_campaigns.values())}), 200


@app.route("/campaigns", methods=["POST"])
def create_campaign():
    """Create a new campaign."""
    data = request.get_json()
    if not data:
        abort(400, "Request body must be JSON")
    if "name" not in data or "type" not in data:
        abort(400, "Missing required fields: name, type")
    valid_types = ["email", "sms", "social", "paid"]
    if data["type"] not in valid_types:
        abort(400, f"type must be one of {valid_types}")
    campaign_id = str(uuid.uuid4())
    campaign = {
        "id": campaign_id,
        "name": data["name"],
        "type": data["type"],
        "status": "draft",
        "budget": data.get("budget"),
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    _campaigns[campaign_id] = campaign
    return jsonify(campaign), 201


@app.route("/campaigns/<campaign_id>", methods=["GET"])
def get_campaign(campaign_id: str):
    """Get a single campaign by ID."""
    campaign = _campaigns.get(campaign_id)
    if not campaign:
        abort(404, f"Campaign {campaign_id} not found")
    return jsonify(campaign), 200


# ── Cloud Info ────────────────────────────────────────────────────────────────

@app.route("/cloud-info", methods=["GET"])
def cloud_info():
    """Return the cloud environment this instance is running on."""
    return jsonify({
        "cloud_provider": os.environ.get("CLOUD_PROVIDER", "unknown"),
        "region": os.environ.get("CLOUD_REGION", "unknown"),
        "environment": os.environ.get("ENVIRONMENT", "dev"),
        "db_backend": os.environ.get("DB_BACKEND", "in-memory"),
    }), 200


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=os.environ.get("FLASK_DEBUG", "false").lower() == "true")
