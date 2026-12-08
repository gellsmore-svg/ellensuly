"""Opt-in verification against a disposable real MongoDB database."""

import os
from uuid import uuid4

import pytest
from httpx import ASGITransport, AsyncClient
from pymongo import AsyncMongoClient

from app.main import create_app
from app.persistence.store import MongoStore
from test_balancing_fixture import GROUNDS, SPEED_RATIONALE, _auth, _balance, _landscape

URI = os.environ.get("ELLENSULY_TEST_MONGO_URI")
pytestmark = pytest.mark.skipif(not URI, reason="set ELLENSULY_TEST_MONGO_URI for the real persistence test")


def client_for(store):
    app = create_app()
    app.state.store = store
    app.state.store_kind = "mongo"
    app.state.mongo_client = None
    app.state.skip_seed = True
    return AsyncClient(transport=ASGITransport(app=app), base_url="http://test")


async def test_balancing_history_and_candidate_grounds_survive_a_fresh_mongo_client():
    database = f"ellensuly_pytest_{uuid4().hex}"
    async with AsyncMongoClient(URI, serverSelectionTimeoutMS=3000) as mongo:
        try:
            store = MongoStore(mongo[database])
            await store.ensure_indexes()
            async with client_for(store) as client:
                graph = await _landscape(client)
                root = f"/api/v1/scoped/graphs/{graph['graph_id']}"
                base = f"{root}/exposures/{graph['subject']['id']}"
                before = await client.post(f"{base}/completeness", headers=_auth())
                assert before.status_code == 201
                assert before.json()["current"]["result"] == "incomplete"
                added = await client.post(
                    f"{base}/balances", headers=_auth(),
                    json=_balance(graph["speed_effect"]["id"], graph["defect"]["id"], SPEED_RATIONALE),
                )
                assert added.status_code == 201, added.text
                candidates = f"{root}/candidates"
                payload = {"idempotency_key": "persistent", "contextual_exposure_id": graph["subject"]["id"],
                           "grounds": GROUNDS, "rationale": "Grounds are subject to independent review."}
                original = await client.post(candidates, headers=_auth(), json=payload)
                assert original.status_code == 201, original.text

            async with AsyncMongoClient(URI, serverSelectionTimeoutMS=3000) as reopened:
                async with client_for(MongoStore(reopened[database])) as client:
                    current = await client.get(f"{base}/completeness", headers=_auth())
                    assert current.json()["current"]["result"] == "minimum_met"
                    assert [row["result"] for row in current.json()["history"]] == ["incomplete", "minimum_met"]
                    replay = await client.post(candidates, headers=_auth(), json=payload)
                    assert replay.json()["id"] == original.json()["id"]
                    revision = await client.post(candidates, headers=_auth(), json={**payload, "grounds": "RN-15"})
                    assert revision.json()["id"] == original.json()["id"]
                    assert len(revision.json()["grounds_history"]) == 2
                    denied = await client.get(f"{base}/completeness", headers=_auth(principal="other"))
                    absent = await client.get(
                        "/api/v1/scoped/graphs/absent/exposures/absent/completeness",
                        headers=_auth(principal="other"),
                    )
                    assert (denied.status_code, denied.json()) == (absent.status_code, absent.json())
        finally:
            await mongo.drop_database(database)
