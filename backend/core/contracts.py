from __future__ import annotations

from enum import StrEnum
from typing import Any, Literal

from pydantic import BaseModel, Field


class Message(BaseModel):
    role: Literal["user", "assistant", "system"]
    content: str


class RequestMetadata(BaseModel):
    language: str = "en"
    user_id: str | None = None
    roles: list[str] = Field(default_factory=list)
    permitted_scopes: list[str] = Field(default_factory=list)
    conversation_state: dict[str, Any] | None = None


class ChatRequest(BaseModel):
    session_id: str | None = None
    messages: list[Message]
    metadata: RequestMetadata = Field(default_factory=RequestMetadata)


class Route(StrEnum):
    CHITCHAT = "chitchat"
    STRUCTURED = "structured"
    SEMANTIC = "semantic"
    MIXED = "mixed"
    UNSUPPORTED = "unsupported"
    OUT_OF_SCOPE = "out_of_scope"


class UIAction(BaseModel):
    type: str
    label: str
    result_count: int = 0
    result_ids: list[str] = Field(default_factory=list)
    metadata: dict[str, Any] = Field(default_factory=dict)


class Citation(BaseModel):
    id: str
    title: str | None = None
    date: str | None = None
    source: str | None = None
    url: str | None = None
    route: str | None = None


class ConversationState(BaseModel):
    session_id: str = ""
    turn_count: int = 0
    last_route: str | None = None
    last_question_type: str | None = None
    last_filters: dict[str, Any] = Field(default_factory=dict)
    last_result_count: int = 0
    last_result_scope: dict[str, Any] = Field(default_factory=dict)
    pending_action: UIAction | None = None


class QueryUnderstanding(BaseModel):
    original_query: str
    normalized_query: str
    resolved_query: str | None = None
    language: str = "en"
    scope: str = ""
    intent: str = "unknown"
    question_type: str = "unknown"
    filters: dict[str, Any] = Field(default_factory=dict)
    unsupported_reason: str | None = None
    unsupported_data_fields: list[str] = Field(default_factory=list)
    needs_translation_back: bool = False
    context_resolved: bool = False
    context_source: str | None = None


class PlannedAction(BaseModel):
    type: str
    route: Route
    question_type: str = "unknown"
    requires_structured: bool = False
    requires_semantic: bool = False
    tool_names: list[str] = Field(default_factory=list)
    analytics_plan: dict[str, Any] = Field(default_factory=dict)
    unsupported_reason: str | None = None


class ToolCall(BaseModel):
    tool_name: str
    route: Route
    input: dict[str, Any] = Field(default_factory=dict)
    output: dict[str, Any] = Field(default_factory=dict)
    elapsed_ms: float | None = None
    error: str | None = None


class EvidenceBundle(BaseModel):
    route: Route
    question_type: str
    facts: dict[str, Any] = Field(default_factory=dict)
    structured_rows: list[dict[str, Any]] = Field(default_factory=list)
    semantic_rows: list[dict[str, Any]] = Field(default_factory=list)
    citations: list[Citation] = Field(default_factory=list)
    result_count: int = 0
    filters: dict[str, Any] = Field(default_factory=dict)
    sql_query: str | None = None
    data_as_of: str | None = None
    map_result_ids: list[str] = Field(default_factory=list)
    map_followup: dict[str, Any] = Field(default_factory=dict)


class VerificationResult(BaseModel):
    passed: bool = True
    checks: list[str] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)


class RuntimeTrace(BaseModel):
    trace_id: str
    route: Route | None = None
    resolved_query: str = ""
    planned_action: PlannedAction | None = None
    tool_calls: list[ToolCall] = Field(default_factory=list)
    evidence_summary: dict[str, Any] = Field(default_factory=dict)
    verification: VerificationResult | None = None


class ChatResponseMetadata(BaseModel):
    route_used: Route | None = None
    citations: list[Citation] = Field(default_factory=list)
    sql_query: str | None = None
    result_count: int = 0
    data_as_of: str | None = None
    ui_actions: list[UIAction] = Field(default_factory=list)
    conversation_state: ConversationState | None = None
    trace: RuntimeTrace | None = None
    tool_calls: list[ToolCall] = Field(default_factory=list)
    map_result_ids: list[str] = Field(default_factory=list)
    map_followup: dict[str, Any] = Field(default_factory=dict)
    error: str | None = None


class ChatResponse(BaseModel):
    session_id: str
    answer: str
    evidence: EvidenceBundle | None = None
    metadata: ChatResponseMetadata = Field(default_factory=ChatResponseMetadata)
