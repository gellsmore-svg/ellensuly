"""Completeness, balance marks, and candidate submissions.

These records sit beside the risk graph. A balance mark points at an existing
relationship. It does not add an edge type. A snapshot is append-only.
"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class CompletenessView(BaseModel):
    result: Literal["incomplete", "minimum_met"]
    mark: Literal["red", "none"]
    mark_meaning: Literal["completeness"] = "completeness"
    genuine_balance_count: int = 0
    balance_ids: list[str] = Field(default_factory=list)
    exhaustive: bool = False
    distinct_from: list[str] = Field(
        default_factory=lambda: ["likelihood", "impact", "confidence", "severity", "approval"]
    )


class BalanceMark(BaseModel):
    id: str
    graph_id: str
    subject_exposure_id: str
    adverse_exposure_id: str
    relationship_id: str
    grounds: str
    rationale: str
    recorded_at: datetime = Field(default_factory=utcnow)


class BalanceCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    relationship_id: str
    adverse_exposure_id: str
    grounds: str
    rationale: str


class CompletenessSnapshot(BaseModel):
    id: str
    graph_id: str
    exposure_id: str
    result: Literal["incomplete", "minimum_met"]
    mark: Literal["red", "none"]
    mark_meaning: Literal["completeness"] = "completeness"
    genuine_balance_count: int
    balance_ids: list[str] = Field(default_factory=list)
    exhaustive: bool = False
    recorded_at: datetime = Field(default_factory=utcnow)


class GroundRevision(BaseModel):
    grounds: str
    rationale: str
    recorded_at: datetime = Field(default_factory=utcnow)


class Candidate(BaseModel):
    id: str
    graph_id: str
    contextual_exposure_id: str
    idempotency_key: str
    state: Literal["tentative", "assessed"] = "tentative"
    grounds_history: list[GroundRevision] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=utcnow)
    modified_at: datetime = Field(default_factory=utcnow)


class CandidateCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    idempotency_key: str
    contextual_exposure_id: str
    grounds: str
    rationale: str


class CandidateGrounds(BaseModel):
    model_config = ConfigDict(extra="forbid")

    grounds: str
    rationale: str


class CandidateAssess(BaseModel):
    model_config = ConfigDict(extra="forbid")

    state: Literal["assessed"]


class EpistemicCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: str
    contextual_description: str = ""
    subject_exposure_id: str | None = None
    grounds: str
    rationale: str
