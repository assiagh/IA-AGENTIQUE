from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, TypedDict


@dataclass
class Document:
    doc_id: str
    title: str
    source: str
    text: str
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class RetrievedDocument:
    doc: Document
    score: float


class AgentState(TypedDict, total=False):
    question: str
    query: str
    plan: str
    retrieved_docs: list[dict[str, Any]]
    tool_notes: list[str]
    relevance_score: float
    needs_rewrite: bool
    rewrite_count: int
    answer: str
    memory: list[dict[str, str]]
    timings: dict[str, float]
    trace: list[str]
