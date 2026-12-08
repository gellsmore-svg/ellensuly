"""Synthetic delivery-speed versus verification fixture.

The legacy API builds the graph. Completeness, epistemic records, comparison,
and candidate submission go through the scoped surface. Zero genuine balances
remain a readable red record. One or more genuine balances meet the minimum
and do not select a winner.
"""

import pytest

PRINCIPAL = "local-synthetic-principal"
SCOPE = "synthetic-delivery-verification"
SPEED_RATIONALE = "Shipping before the extra check leaves a defect that can reach the customer."
INACTION_RATIONALE = "Leaving the check unrun keeps that same customer-facing defect in place."
INVESTIGATION_RATIONALE = "The investigation spends the release window the shipment was meant to protect."
EPISTEMIC_RATIONALE = "The team cannot yet say which defects the skipped check would have caught."
GROUNDS = "release note RN-14"


def _auth(principal=PRINCIPAL, scope=SCOPE):
    return {"x-ellensuly-principal": principal, "x-ellensuly-scope": scope}


async def _exposure(client, graph_id, title, impact, likelihood=3):
    response = await client.post(
        f"/api/v1/graphs/{graph_id}/exposures",
        json={
            "new_risk": {"title": title},
            "contextual_description": title,
            "likelihood": likelihood,
            "impact": {"overall": impact},
        },
    )
    assert response.status_code == 201, response.text
    return response.json()


async def _action(client, graph_id, title, category, exposure_id):
    response = await client.post(
        f"/api/v1/graphs/{graph_id}/actions",
        json={
            "title": title,
            "treatment_category": category,
            "decision_status": "proposed",
            "in_response_to": exposure_id,
        },
    )
    assert response.status_code == 201, response.text
    return response.json()


async def _relationship(client, graph_id, **payload):
    response = await client.post(f"/api/v1/graphs/{graph_id}/relationships", json=payload)
    assert response.status_code == 201, response.text
    return response.json()


async def _landscape(client):
    graph = await client.post(
        "/api/v1/graphs",
        json={"title": "Delivery speed versus verification", "objective": "Decide whether to ship before the extra check."},
    )
    assert graph.status_code == 201, graph.text
    graph_id = graph.json()["id"]
    subject = await _exposure(client, graph_id, "Ship before the extra verification pass", impact=4)
    defect = await _exposure(client, graph_id, "A defect reaches the customer", impact=5)
    schedule = await _exposure(client, graph_id, "Schedule pressure returns", impact=3)
    staffing = await _exposure(client, graph_id, "Staffing follows the schedule", impact=2)
    inquiry_cost = await _exposure(client, graph_id, "Investigation consumes the release window", impact=3)
    speed = await _action(client, graph_id, "Ship now", "accept", subject["id"])
    inaction = await _action(client, graph_id, "Leave the check unrun", "defer", subject["id"])
    investigate = await _action(client, graph_id, "Investigate the skipped check", "other", subject["id"])
    speed_effect = await _relationship(
        client, graph_id,
        source_kind="action", source_id=speed["id"], target_kind="exposure", target_id=defect["id"], semantics="creates",
    )
    inaction_effect = await _relationship(
        client, graph_id,
        source_kind="action", source_id=inaction["id"], target_kind="exposure", target_id=defect["id"], semantics="exposes",
    )
    inquiry_effect = await _relationship(
        client, graph_id,
        source_kind="action", source_id=investigate["id"], target_kind="exposure", target_id=inquiry_cost["id"], semantics="creates",
    )
    await _relationship(
        client, graph_id,
        source_kind="action", source_id=speed["id"], target_kind="exposure", target_id=schedule["id"], semantics="increases",
    )
    cycle_out = await _relationship(
        client, graph_id,
        source_kind="exposure", source_id=schedule["id"], target_kind="exposure", target_id=staffing["id"], semantics="causes",
    )
    await _relationship(
        client, graph_id,
        source_kind="exposure", source_id=staffing["id"], target_kind="exposure", target_id=schedule["id"], semantics="causes",
    )
    adjacent = await _relationship(
        client, graph_id,
        source_kind="exposure", source_id=subject["id"], target_kind="exposure", target_id=schedule["id"], semantics="correlated_with",
    )
    return {
        "graph_id": graph_id,
        "subject": subject,
        "defect": defect,
        "schedule": schedule,
        "speed": speed,
        "inaction": inaction,
        "investigate": investigate,
        "speed_effect": speed_effect,
        "inaction_effect": inaction_effect,
        "inquiry_effect": inquiry_effect,
        "cycle_out": cycle_out,
        "adjacent": adjacent,
    }


def _balance(rel_id, adverse_id, rationale, grounds=GROUNDS):
    return {
        "relationship_id": rel_id,
        "adverse_exposure_id": adverse_id,
        "grounds": grounds,
        "rationale": rationale,
    }


@pytest.mark.asyncio
async def test_delivery_speed_versus_verification_fixture(client):
    built = await _landscape(client)
    graph_id = built["graph_id"]
    subject_id = built["subject"]["id"]
    auth = _auth()
    base = f"/api/v1/scoped/graphs/{graph_id}/exposures/{subject_id}"

    recorded = await client.post(f"{base}/completeness", headers=auth)
    assert recorded.status_code == 201, recorded.text
    body = recorded.json()
    assert body["current"]["result"] == "incomplete"
    assert body["current"]["mark"] == "red"
    assert body["current"]["mark_meaning"] == "completeness"
    assert body["current"]["genuine_balance_count"] == 0
    assert body["current"]["exhaustive"] is False
    assert "impact" in body["current"]["distinct_from"]
    assert body["current"]["mark"] != built["subject"]["exposure"]["band"]
    first_snapshot = body["snapshot"]["id"]

    shared = await client.get(f"/api/v1/graphs/{graph_id}/bundle")
    assert shared.status_code == 200
    bundled = next(item for item in shared.json()["exposures"] if item["id"] == subject_id)
    assert bundled["exposure"]["band"] == "elevated"
    assert bundled["completeness"]["mark"] == "red"
    assert bundled["completeness"]["mark_meaning"] == "completeness"

    manufactured = await client.post(
        f"{base}/balances",
        headers=auth,
        json=_balance(built["cycle_out"]["id"], built["schedule"]["id"], "They share a cycle so the landscape is already complete."),
    )
    assert manufactured.status_code == 422
    assert manufactured.json()["detail"]["code"] == "manufactured_balance"
    adjacent = await client.post(
        f"{base}/balances",
        headers=auth,
        json=_balance(built["adjacent"]["id"], built["schedule"]["id"], "These two exposures are adjacent in the graph and therefore balance."),
    )
    assert adjacent.status_code == 422
    assert adjacent.json()["detail"]["code"] in {"manufactured_balance", "not_a_genuine_balance"}
    cancelled = await client.post(
        f"{base}/balances",
        headers=auth,
        json=_balance(built["speed_effect"]["id"], built["defect"]["id"], "Impact 5 cancels impact 5 and the pair sums to zero."),
    )
    assert cancelled.status_code == 422
    assert cancelled.json()["detail"]["code"] == "manufactured_balance"
    self_link = await client.post(
        f"{base}/balances",
        headers=auth,
        json=_balance(built["speed_effect"]["id"], subject_id, SPEED_RATIONALE),
    )
    assert self_link.status_code == 422
    assert self_link.json()["detail"]["code"] == "self_link"

    still = await client.get(f"{base}/completeness", headers=auth)
    assert still.json()["current"]["result"] == "incomplete"
    assert still.json()["history"][0]["id"] == first_snapshot

    risks_before = await client.get("/api/v1/risks")
    epistemic = await client.post(
        f"/api/v1/scoped/graphs/{graph_id}/epistemic-exposures",
        headers=auth,
        json={
            "title": "Uncertain which defects the skipped check would catch",
            "contextual_description": "The consequence of not knowing is separate from the defect itself.",
            "subject_exposure_id": subject_id,
            "grounds": GROUNDS,
            "rationale": EPISTEMIC_RATIONALE,
        },
    )
    assert epistemic.status_code == 201, epistemic.text
    epistemic_body = epistemic.json()
    assert epistemic_body["epistemic"] is True
    assert epistemic_body["risks_added"] == 1
    assert epistemic_body["balances_added"] == 0
    assert epistemic_body["subject_completeness"]["result"] == "incomplete"
    assert epistemic_body["own_completeness"]["result"] == "incomplete"
    assert epistemic_body["own_completeness"]["mark"] == "red"
    risks_after = await client.get("/api/v1/risks")
    assert len(risks_after.json()) == len(risks_before.json()) + 1
    again = await client.get(f"{base}/completeness", headers=auth)
    assert again.json()["current"]["genuine_balance_count"] == 0

    one = await client.post(
        f"{base}/balances",
        headers=auth,
        json=_balance(built["speed_effect"]["id"], built["defect"]["id"], SPEED_RATIONALE),
    )
    assert one.status_code == 201, one.text
    assert one.json()["current"]["result"] == "minimum_met"
    assert one.json()["current"]["mark"] == "none"
    assert one.json()["current"]["genuine_balance_count"] == 1
    assert one.json()["current"]["exhaustive"] is False
    assert one.json()["history"][0]["id"] == first_snapshot
    assert one.json()["history"][0]["result"] == "incomplete"
    assert one.json()["history"][-1]["result"] == "minimum_met"

    direct = await _relationship(
        client, graph_id,
        source_kind="exposure", source_id=subject_id, target_kind="exposure", target_id=built["defect"]["id"], semantics="causes",
    )
    rejected_direct = await client.post(
        f"{base}/balances",
        headers=auth,
        json=_balance(direct["id"], built["defect"]["id"], SPEED_RATIONALE, grounds="design note DN-2"),
    )
    assert rejected_direct.status_code == 422
    assert rejected_direct.json()["detail"]["code"] == "action_path_required"

    two = await client.post(
        f"{base}/balances",
        headers=auth,
        json=_balance(built["inaction_effect"]["id"], built["defect"]["id"], INACTION_RATIONALE, grounds="decision log DL-3"),
    )
    assert two.status_code == 201, two.text
    assert two.json()["current"]["genuine_balance_count"] == 2
    assert "winner" not in two.json()["current"]

    inquiry = await client.post(
        f"{base}/balances",
        headers=auth,
        json=_balance(built["inquiry_effect"]["id"], built["inquiry_effect"]["target_id"], INVESTIGATION_RATIONALE, grounds="sprint note SN-9"),
    )
    assert inquiry.status_code == 201, inquiry.text
    assert inquiry.json()["current"]["genuine_balance_count"] == 3
    epistemic_still = await client.get(
        f"/api/v1/scoped/graphs/{graph_id}/exposures/{epistemic_body['exposure_id']}/completeness",
        headers=auth,
    )
    assert epistemic_still.json()["current"]["result"] == "incomplete"

    compared = await client.get(
        f"/api/v1/scoped/graphs/{graph_id}/compare",
        headers=auth,
        params={"exposure_id": subject_id},
    )
    assert compared.status_code == 200, compared.text
    comparison = compared.json()
    assert comparison["winner"] is None
    assert comparison["ranked"] is False
    assert len(comparison["landscapes"]) >= 2
    statuses = {item["decision_status"] for item in comparison["landscapes"]}
    assert statuses == {"proposed"}

    patched = await client.patch(
        f"/api/v1/exposures/{subject_id}",
        json={"impact": {"overall": 1}, "likelihood": 1},
    )
    assert patched.status_code == 200, patched.text
    assert patched.json()["exposure"]["band"] == "low"
    after_severity = await client.get(f"{base}/completeness", headers=auth)
    assert after_severity.json()["current"]["result"] == "minimum_met"
    assert after_severity.json()["current"]["mark"] == "none"
    assert after_severity.json()["history"][0]["result"] == "incomplete"

    candidate_body = {
        "idempotency_key": "candidate-speed-1",
        "contextual_exposure_id": subject_id,
        "grounds": GROUNDS,
        "rationale": "The shipment candidate is still tentative and carries no probability.",
    }
    first = await client.post(f"/api/v1/scoped/graphs/{graph_id}/candidates", headers=auth, json=candidate_body)
    assert first.status_code == 201, first.text
    assert first.json()["state"] == "tentative"
    assert "likelihood" not in first.json()
    repeat = await client.post(f"/api/v1/scoped/graphs/{graph_id}/candidates", headers=auth, json=candidate_body)
    assert repeat.json()["id"] == first.json()["id"]
    assert len(repeat.json()["grounds_history"]) == 1
    revised = await client.post(
        f"/api/v1/scoped/graphs/{graph_id}/candidates",
        headers=auth,
        json={**candidate_body, "grounds": "release note RN-15", "rationale": "The same candidate now cites the revised release note."},
    )
    assert revised.json()["id"] == first.json()["id"]
    assert len(revised.json()["grounds_history"]) == 2
    assert revised.json()["state"] == "tentative"
    invented = await client.post(
        f"/api/v1/scoped/graphs/{graph_id}/candidates",
        headers=auth,
        json={**candidate_body, "likelihood": 4},
    )
    assert invented.status_code == 422
    assessed = await client.post(
        f"/api/v1/scoped/graphs/{graph_id}/candidates/{first.json()['id']}/assessment",
        headers=auth,
        json={"state": "assessed"},
    )
    assert assessed.status_code == 200, assessed.text
    assert assessed.json()["candidate"]["state"] == "assessed"
    assert assessed.json()["candidate"]["id"] == first.json()["id"]
    assert assessed.json()["exposure_status"] == "open"
    assert assessed.json()["exposure_status_unchanged"] is True
    assert assessed.json()["action_statuses_unchanged"] is True
    assert assessed.json()["winner"] is None


@pytest.mark.asyncio
async def test_explicit_relationship_when_no_action_path_exists(client):
    graph = await client.post("/api/v1/graphs", json={"title": "Inaction without a response edge"})
    graph_id = graph.json()["id"]
    subject = await _exposure(client, graph_id, "Unstaffed on-call window", impact=4)
    adverse = await _exposure(client, graph_id, "An incident pages nobody", impact=4)
    cited = await _relationship(
        client, graph_id,
        source_kind="exposure", source_id=subject["id"], target_kind="exposure", target_id=adverse["id"], semantics="causes",
    )
    auth = _auth()
    recorded = await client.post(
        f"/api/v1/scoped/graphs/{graph_id}/exposures/{subject['id']}/balances",
        headers=auth,
        json=_balance(cited["id"], adverse["id"], "With nobody on call, an incident during that window goes unanswered."),
    )
    assert recorded.status_code == 201, recorded.text
    assert recorded.json()["current"]["result"] == "minimum_met"
    assert recorded.json()["current"]["genuine_balance_count"] == 1


@pytest.mark.asyncio
async def test_denial_does_not_disclose_presence(client):
    built = await _landscape(client)
    graph_id = built["graph_id"]
    subject_id = built["subject"]["id"]
    present = f"/api/v1/scoped/graphs/{graph_id}/exposures/{subject_id}/completeness"
    missing = "/api/v1/scoped/graphs/missing-graph/exposures/missing-exposure/completeness"
    candidate_present = f"/api/v1/scoped/graphs/{graph_id}/candidates"
    bodies = []
    for url in (present, missing):
        for headers in ({}, _auth(principal="other-person"), _auth(scope="other-scope")):
            response = await client.get(url, headers=headers)
            bodies.append((response.status_code, response.json()))
    refused_submit = await client.post(
        candidate_present,
        headers={},
        json={
            "idempotency_key": "should-not-store",
            "contextual_exposure_id": subject_id,
            "grounds": GROUNDS,
            "rationale": "This refusal must not store a candidate or reveal the graph.",
        },
    )
    bodies.append((refused_submit.status_code, refused_submit.json()))
    assert bodies
    assert all(status == 404 and body == {"detail": "not_available"} for status, body in bodies)
    serialized = refused_submit.text
    assert built["graph_id"] not in serialized
    assert "Delivery speed" not in serialized
    stored = await client.post(
        candidate_present,
        headers=_auth(),
        json={
            "idempotency_key": "should-not-store",
            "contextual_exposure_id": subject_id,
            "grounds": GROUNDS,
            "rationale": "The earlier refusal did not create this candidate.",
        },
    )
    assert stored.status_code == 201
    assert len(stored.json()["grounds_history"]) == 1
    legacy = await client.get("/api/v1/graphs")
    assert legacy.status_code == 200
    assert any(item["id"] == graph_id for item in legacy.json())
