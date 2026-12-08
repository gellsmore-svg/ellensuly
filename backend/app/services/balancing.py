"""Per-exposure balancing completeness.

A genuine balance is a grounded adverse consequence of a response, an
alternative, or inaction. Where an action already makes that exposure
relevant, the cited relationship is that action-mediated path. Where no such
path exists, an explicit adverse relationship may carry the rationale.
Sharing a node, or sitting in a cycle, does not record a balance.
"""

from __future__ import annotations

import re

from app.ids import new_id
from app.models.completeness import (
    BalanceCreate,
    BalanceMark,
    Candidate,
    CandidateCreate,
    CandidateGrounds,
    CompletenessSnapshot,
    CompletenessView,
    EpistemicCreate,
    GroundRevision,
)
from app.models.entities import (
    Relationship,
    RiskCreate,
    RiskExposure,
    RiskExposureCreate,
    utcnow,
)
from app.persistence.store import Store

# Adverse consequence verbs already in the taxonomy. Reductions and structural
# links are not balances. correlated_with is co-movement, not a consequence.
ADVERSE_EFFECT = frozenset(
    {
        "creates",
        "increases",
        "transfers",
        "exposes",
        "triggers",
        "accelerates",
        "causes",
        "contributes_to",
        "amplifies",
    }
)

_MANUFACTURED = tuple(
    re.compile(pattern, re.IGNORECASE)
    for pattern in (
        r"adjacen",
        r"equal[\s-]+and[\s-]+opposite",
        r"\bcancel",
        r"severity comparison",
        r"more severe",
        r"higher severity",
        r"higher impact",
        r"shares? (a |the )?(node|cycle)",
        r"\bin a cycle\b",
        r"self-?link",
        r"\bdummy\b",
        r"\bplaceholder\b",
        r"^\s*\d+\s*(vs\.?|versus)\s*\d+\s*$",
    )
)


class BalanceRejected(Exception):
    def __init__(self, code: str, message: str) -> None:
        self.code = code
        self.message = message
        super().__init__(message)


def completeness_view(balance_ids: list[str]) -> CompletenessView:
    count = len(balance_ids)
    if count == 0:
        return CompletenessView(
            result="incomplete",
            mark="red",
            genuine_balance_count=0,
            balance_ids=[],
        )
    return CompletenessView(
        result="minimum_met",
        mark="none",
        genuine_balance_count=count,
        balance_ids=list(balance_ids),
    )


def _manufactured(grounds: str, rationale: str) -> bool:
    text = f"{grounds}\n{rationale}"
    return any(pattern.search(text) for pattern in _MANUFACTURED)


def _response_actions(subject_id: str, relationships: list[Relationship]) -> set[str]:
    return {
        rel.target_id
        for rel in relationships
        if rel.semantics == "has_response"
        and rel.source_kind == "exposure"
        and rel.source_id == subject_id
        and rel.target_kind == "action"
    }


def _effect_to(
    action_ids: set[str], adverse_id: str, relationships: list[Relationship]
) -> Relationship | None:
    for rel in relationships:
        if (
            rel.source_kind == "action"
            and rel.source_id in action_ids
            and rel.target_kind == "exposure"
            and rel.target_id == adverse_id
            and rel.semantics in ADVERSE_EFFECT
            and rel.directed
        ):
            return rel
    return None


def action_mediated_path(
    subject_id: str, adverse_id: str, relationships: list[Relationship]
) -> bool:
    return _effect_to(_response_actions(subject_id, relationships), adverse_id, relationships) is not None


def path_ok(
    subject_id: str,
    adverse_id: str,
    cited: Relationship,
    relationships: list[Relationship],
) -> bool:
    """The cited relationship is the adverse consequence, or the response edge on that path."""
    if subject_id == adverse_id:
        return False
    mediated = action_mediated_path(subject_id, adverse_id, relationships)
    actions = _response_actions(subject_id, relationships)
    if (
        cited.source_kind == "action"
        and cited.target_kind == "exposure"
        and cited.target_id == adverse_id
        and cited.source_id in actions
        and cited.semantics in ADVERSE_EFFECT
        and cited.directed
    ):
        return True
    if (
        cited.semantics == "has_response"
        and cited.source_kind == "exposure"
        and cited.source_id == subject_id
        and cited.target_kind == "action"
        and _effect_to({cited.target_id}, adverse_id, relationships) is not None
    ):
        return True
    if mediated:
        return False
    return (
        cited.source_kind == "exposure"
        and cited.source_id == subject_id
        and cited.target_kind == "exposure"
        and cited.target_id == adverse_id
        and cited.semantics in ADVERSE_EFFECT
        and cited.directed
    )


def _check_text(grounds: str, rationale: str) -> None:
    if not grounds.strip():
        raise BalanceRejected("missing_grounds", "A genuine balance needs an identifiable source.")
    if len(rationale.strip()) < 20:
        raise BalanceRejected(
            "missing_rationale",
            "A genuine balance needs a rationale for why the adverse exposure applies.",
        )
    if _manufactured(grounds, rationale):
        raise BalanceRejected(
            "manufactured_balance",
            "Adjacency, an equal-and-opposite pair, a severity comparison, a self-link, or a dummy pair is not a balance.",
        )


def _require_exposure(exposures: list[RiskExposure], exposure_id: str, graph_id: str) -> RiskExposure:
    for exposure in exposures:
        if exposure.id == exposure_id and exposure.graph_id == graph_id:
            return exposure
    raise BalanceRejected("exposure_absent", "Exposure not found")


async def live_balance_ids(store: Store, graph_id: str, exposure_id: str) -> list[str]:
    marks = await store.list_balance_marks(graph_id, exposure_id)
    relationships = await store.list_relationships(graph_id)
    kept: list[str] = []
    for mark in marks:
        cited = next((rel for rel in relationships if rel.id == mark.relationship_id), None)
        if cited and path_ok(mark.subject_exposure_id, mark.adverse_exposure_id, cited, relationships):
            kept.append(mark.id)
    return kept


async def current_completeness(store: Store, graph_id: str, exposure_id: str) -> CompletenessView:
    return completeness_view(await live_balance_ids(store, graph_id, exposure_id))


async def _snapshot(store: Store, graph_id: str, exposure_id: str, view: CompletenessView) -> CompletenessSnapshot:
    snap = CompletenessSnapshot(
        id=new_id(),
        graph_id=graph_id,
        exposure_id=exposure_id,
        result=view.result,
        mark=view.mark,
        genuine_balance_count=view.genuine_balance_count,
        balance_ids=list(view.balance_ids),
        exhaustive=False,
    )
    await store.add_snapshot(snap)
    return snap


async def record_completeness(store: Store, graph_id: str, exposure_id: str):
    exposures = await store.list_exposures(graph_id)
    _require_exposure(exposures, exposure_id, graph_id)
    view = await current_completeness(store, graph_id, exposure_id)
    snap = await _snapshot(store, graph_id, exposure_id, view)
    history = await store.list_snapshots(graph_id, exposure_id)
    return view, snap, history


async def record_balance(store: Store, graph_id: str, subject_id: str, payload: BalanceCreate):
    if payload.adverse_exposure_id == subject_id:
        raise BalanceRejected("self_link", "An exposure cannot balance itself.")
    _check_text(payload.grounds, payload.rationale)
    exposures = await store.list_exposures(graph_id)
    _require_exposure(exposures, subject_id, graph_id)
    _require_exposure(exposures, payload.adverse_exposure_id, graph_id)
    relationships = await store.list_relationships(graph_id)
    cited = next((rel for rel in relationships if rel.id == payload.relationship_id), None)
    if cited is None or cited.graph_id != graph_id:
        raise BalanceRejected("not_a_genuine_balance", "The cited relationship does not carry this adverse consequence.")
    if not path_ok(subject_id, payload.adverse_exposure_id, cited, relationships):
        if action_mediated_path(subject_id, payload.adverse_exposure_id, relationships):
            raise BalanceRejected(
                "action_path_required",
                "An action already makes this exposure relevant. Cite that action-mediated consequence.",
            )
        raise BalanceRejected(
            "not_a_genuine_balance",
            "The cited relationship is not an adverse consequence of a response, alternative, or inaction.",
        )
    existing = await store.list_balance_marks(graph_id, subject_id)
    for mark in existing:
        if (
            mark.relationship_id == payload.relationship_id
            and mark.adverse_exposure_id == payload.adverse_exposure_id
        ):
            if mark.grounds == payload.grounds.strip() and mark.rationale == payload.rationale.strip():
                view = await current_completeness(store, graph_id, subject_id)
                history = await store.list_snapshots(graph_id, subject_id)
                return mark, view, history, None
            mark.grounds = payload.grounds.strip()
            mark.rationale = payload.rationale.strip()
            mark.recorded_at = utcnow()
            await store.save_balance_mark(mark)
            view = await current_completeness(store, graph_id, subject_id)
            snap = await _snapshot(store, graph_id, subject_id, view)
            history = await store.list_snapshots(graph_id, subject_id)
            return mark, view, history, snap
    mark = BalanceMark(
        id=new_id(),
        graph_id=graph_id,
        subject_exposure_id=subject_id,
        adverse_exposure_id=payload.adverse_exposure_id,
        relationship_id=payload.relationship_id,
        grounds=payload.grounds.strip(),
        rationale=payload.rationale.strip(),
    )
    await store.save_balance_mark(mark)
    view = await current_completeness(store, graph_id, subject_id)
    snap = await _snapshot(store, graph_id, subject_id, view)
    history = await store.list_snapshots(graph_id, subject_id)
    return mark, view, history, snap


async def record_epistemic(store: Store, graph_id: str, payload: EpistemicCreate):
    if not payload.grounds.strip():
        raise BalanceRejected("missing_grounds", "An epistemic exposure needs an identifiable source.")
    if len(payload.rationale.strip()) < 20:
        raise BalanceRejected("missing_rationale", "An epistemic exposure needs a rationale for why the gap matters.")
    exposures = await store.list_exposures(graph_id)
    subject_view = None
    if payload.subject_exposure_id:
        _require_exposure(exposures, payload.subject_exposure_id, graph_id)
        subject_view = await current_completeness(store, graph_id, payload.subject_exposure_id)
    before = len(await store.list_risks())
    risk = await store.create_risk(
        RiskCreate(
            title=payload.title.strip(),
            description=payload.rationale.strip(),
            notes=payload.grounds.strip(),
        )
    )
    created = await store.create_exposure(
        graph_id,
        RiskExposureCreate(
            risk_id=risk.id,
            contextual_description=payload.contextual_description.strip() or payload.title.strip(),
            evidence=payload.grounds.strip(),
            assumptions=payload.rationale.strip(),
            epistemic=True,
        ),
        risk,
    )
    after = len(await store.list_risks())
    own = await current_completeness(store, graph_id, created.id)
    if payload.subject_exposure_id:
        subject_after = await current_completeness(store, graph_id, payload.subject_exposure_id)
    else:
        subject_after = None
    return {
        "exposure_id": created.id,
        "risk_id": risk.id,
        "epistemic": True,
        "risks_added": after - before,
        "balances_added": 0,
        "own_completeness": own,
        "subject_completeness_before": subject_view,
        "subject_completeness": subject_after,
    }


def _check_candidate_text(grounds: str, rationale: str) -> None:
    if not grounds.strip():
        raise BalanceRejected("missing_grounds", "A candidate needs an identifiable source.")
    if len(rationale.strip()) < 20:
        raise BalanceRejected("missing_rationale", "A candidate needs a rationale. It does not invent a probability.")


async def submit_candidate(store: Store, graph_id: str, payload: CandidateCreate) -> Candidate:
    if not payload.idempotency_key.strip():
        raise BalanceRejected("missing_identity", "A candidate needs a stable idempotency key.")
    _check_candidate_text(payload.grounds, payload.rationale)
    exposures = await store.list_exposures(graph_id)
    _require_exposure(exposures, payload.contextual_exposure_id, graph_id)
    existing = await store.find_candidate(graph_id, payload.contextual_exposure_id, payload.idempotency_key.strip())
    revision = GroundRevision(grounds=payload.grounds.strip(), rationale=payload.rationale.strip())
    if existing is None:
        candidate = Candidate(
            id=new_id(),
            graph_id=graph_id,
            contextual_exposure_id=payload.contextual_exposure_id,
            idempotency_key=payload.idempotency_key.strip(),
            state="tentative",
            grounds_history=[revision],
        )
        await store.save_candidate(candidate)
        return candidate
    latest = existing.grounds_history[-1]
    if latest.grounds == revision.grounds and latest.rationale == revision.rationale:
        return existing
    existing.grounds_history.append(revision)
    existing.modified_at = utcnow()
    await store.save_candidate(existing)
    return existing


async def revise_candidate_grounds(store: Store, graph_id: str, candidate_id: str, payload: CandidateGrounds) -> Candidate:
    _check_candidate_text(payload.grounds, payload.rationale)
    candidate = await store.get_candidate(candidate_id)
    if candidate is None or candidate.graph_id != graph_id:
        raise BalanceRejected("candidate_absent", "Candidate not found")
    candidate.grounds_history.append(
        GroundRevision(grounds=payload.grounds.strip(), rationale=payload.rationale.strip())
    )
    candidate.modified_at = utcnow()
    await store.save_candidate(candidate)
    return candidate


async def assess_candidate(store: Store, graph_id: str, candidate_id: str) -> Candidate:
    candidate = await store.get_candidate(candidate_id)
    if candidate is None or candidate.graph_id != graph_id:
        raise BalanceRejected("candidate_absent", "Candidate not found")
    if candidate.state == "assessed":
        return candidate
    candidate.state = "assessed"
    candidate.modified_at = utcnow()
    await store.save_candidate(candidate)
    return candidate
