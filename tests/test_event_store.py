"""
Tests for the multi-cloud NoSQL event store abstraction.
Tests the CRMEvent model and provider factory without live cloud connections.
"""

import pytest
from datetime import datetime
from databases.nosql.event_store import CRMEvent, get_event_store


class TestCRMEvent:

    def test_event_creation(self):
        event = CRMEvent(user_id="user-123", event_type="email_open")
        assert event.user_id == "user-123"
        assert event.event_type == "email_open"

    def test_event_default_empty_metadata(self):
        event = CRMEvent(user_id="u1", event_type="page_view")
        assert event.metadata == {}

    def test_event_with_metadata(self):
        event = CRMEvent(user_id="u1", event_type="click", metadata={"url": "https://example.com"})
        assert event.metadata["url"] == "https://example.com"

    def test_event_timestamp_is_set(self):
        event = CRMEvent(user_id="u1", event_type="open")
        assert event.timestamp is not None
        assert "T" in event.timestamp  # ISO format

    def test_event_to_dict_has_required_keys(self):
        event = CRMEvent(user_id="u1", event_type="click")
        d = event.to_dict()
        assert "user_id" in d
        assert "event_type" in d
        assert "metadata" in d
        assert "event_timestamp" in d

    def test_event_to_dict_values_match(self):
        event = CRMEvent(user_id="u2", event_type="form_submit", metadata={"form": "signup"})
        d = event.to_dict()
        assert d["user_id"] == "u2"
        assert d["event_type"] == "form_submit"
        assert d["metadata"]["form"] == "signup"

    def test_event_from_dict_roundtrip(self):
        original = CRMEvent(user_id="u3", event_type="page_view", metadata={"page": "/home"})
        restored = CRMEvent.from_dict(original.to_dict())
        assert restored.user_id == original.user_id
        assert restored.event_type == original.event_type
        assert restored.metadata == original.metadata
        assert restored.timestamp == original.timestamp


class TestGetEventStoreFactory:

    def test_invalid_provider_raises_value_error(self):
        with pytest.raises(ValueError, match="Unknown cloud provider"):
            get_event_store("oracle")

    def test_aws_provider_returns_dynamodb_store(self):
        import os
        os.environ.setdefault("DYNAMODB_TABLE_NAME", "test-table")
        os.environ.setdefault("AWS_REGION", "eu-west-2")
        # Should not raise — just instantiates the store object
        from databases.nosql.event_store import DynamoDBEventStore
        store = get_event_store("aws")
        assert isinstance(store, DynamoDBEventStore)

    def test_event_type_values(self):
        """Event types used in digital marketing CRM are well-formed."""
        valid_types = ["email_open", "email_click", "page_view", "form_submit", "purchase", "unsubscribe"]
        for event_type in valid_types:
            event = CRMEvent(user_id="u1", event_type=event_type)
            assert event.event_type == event_type

    def test_event_metadata_serialisable(self):
        import json
        event = CRMEvent(
            user_id="u1",
            event_type="page_view",
            metadata={"url": "/products", "session_id": "abc-123", "referrer": "google"}
        )
        d = event.to_dict()
        # Should be JSON-serialisable
        serialised = json.dumps(d)
        assert serialised is not None
