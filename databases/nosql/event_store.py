"""
NoSQL event store abstraction for CRM interaction events.

Routes to the appropriate cloud NoSQL backend:
  - AWS:   DynamoDB
  - Azure: Cosmos DB
  - GCP:   Firestore

All backends share the same interface: write_event(), get_events(), get_event_count().
"""

import os
import json
import logging
from datetime import datetime, timezone
from typing import Any

logger = logging.getLogger(__name__)


class CRMEvent:
    """Represents a single CRM interaction event."""

    def __init__(self, user_id: str, event_type: str, metadata: dict | None = None):
        self.user_id = user_id
        self.event_type = event_type
        self.metadata = metadata or {}
        self.timestamp = datetime.now(timezone.utc).isoformat()

    def to_dict(self) -> dict:
        return {
            "user_id": self.user_id,
            "event_type": self.event_type,
            "metadata": self.metadata,
            "event_timestamp": self.timestamp,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "CRMEvent":
        event = cls(
            user_id=data["user_id"],
            event_type=data["event_type"],
            metadata=data.get("metadata", {}),
        )
        event.timestamp = data.get("event_timestamp", event.timestamp)
        return event


class DynamoDBEventStore:
    """AWS DynamoDB backend for CRM events."""

    def __init__(self, table_name: str, region: str = "eu-west-2"):
        import boto3
        self.table = boto3.resource("dynamodb", region_name=region).Table(table_name)

    def write_event(self, event: CRMEvent) -> bool:
        try:
            self.table.put_item(Item=event.to_dict())
            return True
        except Exception as exc:
            logger.error(f"DynamoDB write failed: {exc}")
            return False

    def get_events(self, user_id: str) -> list[dict]:
        from boto3.dynamodb.conditions import Key
        response = self.table.query(
            KeyConditionExpression=Key("user_id").eq(user_id)
        )
        return response.get("Items", [])

    def get_event_count(self, user_id: str) -> int:
        return len(self.get_events(user_id))


class CosmosDBEventStore:
    """Azure Cosmos DB backend for CRM events."""

    def __init__(self, endpoint: str, key: str, database: str, container: str):
        from azure.cosmos import CosmosClient
        self.container = (
            CosmosClient(endpoint, credential=key)
            .get_database_client(database)
            .get_container_client(container)
        )

    def write_event(self, event: CRMEvent) -> bool:
        try:
            item = event.to_dict()
            item["id"] = f"{event.user_id}_{event.timestamp}"
            self.container.upsert_item(item)
            return True
        except Exception as exc:
            logger.error(f"Cosmos DB write failed: {exc}")
            return False

    def get_events(self, user_id: str) -> list[dict]:
        query = "SELECT * FROM c WHERE c.user_id = @user_id"
        params = [{"name": "@user_id", "value": user_id}]
        return list(self.container.query_items(query=query, parameters=params, enable_cross_partition_query=True))

    def get_event_count(self, user_id: str) -> int:
        return len(self.get_events(user_id))


class FirestoreEventStore:
    """GCP Firestore backend for CRM events."""

    def __init__(self, project_id: str, collection: str = "crm_events"):
        from google.cloud import firestore
        self.db = firestore.Client(project=project_id)
        self.collection = collection

    def write_event(self, event: CRMEvent) -> bool:
        try:
            doc_id = f"{event.user_id}_{event.timestamp}"
            self.db.collection(self.collection).document(doc_id).set(event.to_dict())
            return True
        except Exception as exc:
            logger.error(f"Firestore write failed: {exc}")
            return False

    def get_events(self, user_id: str) -> list[dict]:
        docs = self.db.collection(self.collection).where("user_id", "==", user_id).stream()
        return [doc.to_dict() for doc in docs]

    def get_event_count(self, user_id: str) -> int:
        return len(self.get_events(user_id))


def get_event_store(provider: str) -> Any:
    """
    Factory: return the appropriate event store for the given cloud provider.
    Reads configuration from environment variables.
    """
    if provider == "aws":
        return DynamoDBEventStore(
            table_name=os.environ.get("DYNAMODB_TABLE_NAME", "dev-crm-events"),
            region=os.environ.get("AWS_REGION", "eu-west-2"),
        )
    elif provider == "azure":
        return CosmosDBEventStore(
            endpoint=os.environ["COSMOS_ENDPOINT"],
            key=os.environ["COSMOS_KEY"],
            database=os.environ.get("COSMOS_DATABASE", "crm_events"),
            container=os.environ.get("COSMOS_CONTAINER", "events"),
        )
    elif provider == "gcp":
        return FirestoreEventStore(
            project_id=os.environ["GCP_PROJECT_ID"],
            collection=os.environ.get("FIRESTORE_COLLECTION", "crm_events"),
        )
    else:
        raise ValueError(f"Unknown cloud provider: {provider}. Must be aws, azure, or gcp.")
