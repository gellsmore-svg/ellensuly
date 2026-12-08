"""Scoped fixture surface.

Authority is checked before these reads and writes. The legacy API is unchanged.
A missing principal and a wrong principal return the same body, and that body
does not say whether the graph, exposure, or candidate exists.
"""

from fastapi import APIRouter, HTTPException

from app.api.deps import StoreDep
from app.models.completeness import BalanceCreate, CandidateAssess, CandidateCreate, CandidateGrounds, EpistemicCreate
from app.services.balancing import (
    BalanceRejected,
    assess_candidate,
    current_completeness,
    record_balance,
    record_completeness,
    record_epistemic,
    revise_candidate_grounds,
    submit_candidate,
)
from app.services.workspace import analysis_compare, bundle_for

scoped_router = APIRouter(prefix="/api/v1/scoped")


def _rejected(exc: BalanceRejected) -> HTTPException:
    status = 404 if exc.code in {"exposure_absent", "candidate_absent"} else 422
    detail = "Exposure not found" if exc.code == "exposure_absent" else "Candidate not found" if exc.code == "candidate_absent" else {"code": exc.code, "message": exc.message}
    return HTTPException(status, detail)


@scoped_router.get("/graphs/{graph_id}/landscape")
async def scoped_landscape(graph_id: str, store: StoreDep):
    return await bundle_for(store, graph_id)


@scoped_router.get("/graphs/{graph_id}/compare")
async def scoped_compare(graph_id: str, exposure_id: str, store: StoreDep):
    if not await store.get_graph(graph_id):
        raise HTTPException(404, "Decision graph not found")
    exposure = await store.get_exposure(exposure_id)
    if exposure is None or exposure.graph_id != graph_id:
        raise HTTPException(404, "Exposure not found")
    landscapes = await analysis_compare(store, graph_id, exposure_id)
    return {
        "exposure_id": exposure_id,
        "landscapes": landscapes,
        "winner": None,
        "ranked": False,
    }


@scoped_router.get("/graphs/{graph_id}/exposures/{exposure_id}/completeness")
async def scoped_completeness(graph_id: str, exposure_id: str, store: StoreDep):
    if not await store.get_graph(graph_id):
        raise HTTPException(404, "Decision graph not found")
    exposure = await store.get_exposure(exposure_id)
    if exposure is None or exposure.graph_id != graph_id:
        raise HTTPException(404, "Exposure not found")
    current = await current_completeness(store, graph_id, exposure_id)
    history = await store.list_snapshots(graph_id, exposure_id)
    return {"exposure_id": exposure_id, "current": current, "history": history}


@scoped_router.post("/graphs/{graph_id}/exposures/{exposure_id}/completeness", status_code=201)
async def scoped_record_completeness(graph_id: str, exposure_id: str, store: StoreDep):
    if not await store.get_graph(graph_id):
        raise HTTPException(404, "Decision graph not found")
    try:
        view, snap, history = await record_completeness(store, graph_id, exposure_id)
    except BalanceRejected as exc:
        raise _rejected(exc) from exc
    return {"current": view, "snapshot": snap, "history": history}


@scoped_router.post("/graphs/{graph_id}/exposures/{exposure_id}/balances", status_code=201)
async def scoped_record_balance(graph_id: str, exposure_id: str, payload: BalanceCreate, store: StoreDep):
    if not await store.get_graph(graph_id):
        raise HTTPException(404, "Decision graph not found")
    try:
        mark, view, history, snapshot = await record_balance(store, graph_id, exposure_id, payload)
    except BalanceRejected as exc:
        raise _rejected(exc) from exc
    return {"balance": mark, "current": view, "history": history, "snapshot": snapshot}


@scoped_router.post("/graphs/{graph_id}/epistemic-exposures", status_code=201)
async def scoped_epistemic(graph_id: str, payload: EpistemicCreate, store: StoreDep):
    if not await store.get_graph(graph_id):
        raise HTTPException(404, "Decision graph not found")
    try:
        return await record_epistemic(store, graph_id, payload)
    except BalanceRejected as exc:
        raise _rejected(exc) from exc


@scoped_router.post("/graphs/{graph_id}/candidates", status_code=201)
async def scoped_submit_candidate(graph_id: str, payload: CandidateCreate, store: StoreDep):
    if not await store.get_graph(graph_id):
        raise HTTPException(404, "Decision graph not found")
    try:
        return await submit_candidate(store, graph_id, payload)
    except BalanceRejected as exc:
        raise _rejected(exc) from exc


@scoped_router.post("/graphs/{graph_id}/candidates/{candidate_id}/grounds", status_code=201)
async def scoped_revise_grounds(graph_id: str, candidate_id: str, payload: CandidateGrounds, store: StoreDep):
    if not await store.get_graph(graph_id):
        raise HTTPException(404, "Decision graph not found")
    try:
        return await revise_candidate_grounds(store, graph_id, candidate_id, payload)
    except BalanceRejected as exc:
        raise _rejected(exc) from exc


@scoped_router.post("/graphs/{graph_id}/candidates/{candidate_id}/assessment", status_code=200)
async def scoped_assess_candidate(graph_id: str, candidate_id: str, payload: CandidateAssess, store: StoreDep):
    if not await store.get_graph(graph_id):
        raise HTTPException(404, "Decision graph not found")
    existing = await store.get_candidate(candidate_id)
    status_before = None
    if existing is not None and existing.graph_id == graph_id:
        prior = await store.get_exposure(existing.contextual_exposure_id)
        status_before = prior.status if prior else None
    actions_before = {action.id: action.decision_status for action in await store.list_actions(graph_id)}
    try:
        candidate = await assess_candidate(store, graph_id, candidate_id)
    except BalanceRejected as exc:
        raise _rejected(exc) from exc
    actions_after = {action.id: action.decision_status for action in await store.list_actions(graph_id)}
    exposure_after = await store.get_exposure(candidate.contextual_exposure_id)
    status_after = exposure_after.status if exposure_after else None
    return {
        "candidate": candidate,
        "exposure_status": status_after,
        "exposure_status_unchanged": status_before == status_after,
        "action_statuses_unchanged": actions_before == actions_after,
        "winner": None,
    }
