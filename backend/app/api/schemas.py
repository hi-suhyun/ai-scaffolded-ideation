from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field


IdeationMode = Literal["diverge", "converge"]
AutoActionFunction = Literal[
    "scamper",
    "clustering",
    "blind_spot_check",
    "challenger",
]
# What the LLM judge may decide on each message: a concrete intervention, a
# phase (mode) switch suggestion, or nothing.
JudgeAction = Literal[
    "scamper",
    "clustering",
    "blind_spot_check",
    "challenger",
    "mode_switch",
]
IdeationFunction = Literal[
    "scamper",
    "clustering",
    "blind_spot_check",
    "challenger",
    "mode_switch_reflection",
]
SessionCondition = Literal["experimental", "baseline"]
ResponseLanguage = Literal["ko", "en"]
NodeType = Literal[
    "idea",
    "question",
    "assumption",
    "constraint",
    "cluster",
]
LlmNodeCandidateType = Literal[
    "question",
    "assumption",
    "constraint",
    "cluster",
]
EdgeRelation = Literal[
    "supports",
    "conflicts",
    "expands",
    "answers",
    "reframes",
    "belongs_to",
]


class ApiSchema(BaseModel):
    model_config = ConfigDict(populate_by_name=True)


class NodeScore(ApiSchema):
    novelty: float | None = Field(default=None, ge=0, le=1)
    feasibility: float | None = Field(default=None, ge=0, le=1)
    clarity: float | None = Field(default=None, ge=0, le=1)
    risk: float | None = Field(default=None, ge=0, le=1)
    connectedness: float | None = Field(default=None, ge=0, le=1)
    custom: dict[str, float] = Field(default_factory=dict)


class NodePosition(ApiSchema):
    x: float
    y: float


class CanvasNode(ApiSchema):
    id: str = Field(min_length=1)
    type: NodeType
    content: str = Field(min_length=1, max_length=2000)
    display_number: int | None = Field(default=None, ge=1, alias="displayNumber")
    position: NodePosition | None = None
    score: NodeScore | None = None


class CanvasEdge(ApiSchema):
    id: str = Field(min_length=1)
    source: str = Field(min_length=1)
    target: str = Field(min_length=1)
    relation: EdgeRelation
    label: str | None = Field(default=None, max_length=200)


class CanvasGraph(ApiSchema):
    nodes: list[CanvasNode] = Field(default_factory=list)
    edges: list[CanvasEdge] = Field(default_factory=list)


class AttachedNode(ApiSchema):
    id: str = Field(min_length=1)
    content: str = Field(min_length=1, max_length=2000)
    type: NodeType | None = None
    score: NodeScore | None = None
    connected_node_ids: list[str] = Field(default_factory=list, alias="connectedNodeIds")


class SuggestedRelation(ApiSchema):
    target_node_id: str = Field(min_length=1, alias="targetNodeId")
    relation: EdgeRelation
    label: str | None = Field(default=None, max_length=200)


class LlmNodeCandidate(ApiSchema):
    client_temp_id: str = Field(min_length=1, alias="clientTempId")
    type: LlmNodeCandidateType
    content: str = Field(min_length=1, max_length=2000)
    suggested_relations: list[SuggestedRelation] = Field(
        default_factory=list,
        alias="suggestedRelations",
    )
    rationale: str | None = Field(default=None, max_length=1000)


class AssistantPayload(ApiSchema):
    text: str
    node_candidates: list[LlmNodeCandidate] = Field(default_factory=list)


class ChatHistoryItem(ApiSchema):
    role: Literal["user", "assistant", "system"]
    text: str


class DebugInfo(ApiSchema):
    prompt_version: str | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)


RecentEventType = Literal[
    "node_created",
    "node_updated",
    "node_deleted",
    "node_candidate_accepted",
    "node_candidate_dismissed",
    "message_sent",
    "auto_action_triggered",
]


class RecentEvent(ApiSchema):
    event_type: RecentEventType
    elapsed_seconds: int = Field(ge=0)
    # For auto_action_triggered events: which function ran (scamper, challenger,
    # …). Lets the judge see recent intervention history and avoid repeating the
    # same kind of intervention back-to-back.
    function: str | None = None


class ActivityMetrics(ApiSchema):
    total_nodes: int = Field(ge=0)
    total_edges: int = Field(ge=0)
    elapsed_seconds: int = Field(ge=0)
    message_count: int = Field(ge=0)
    node_type_counts: dict[str, int] = Field(default_factory=dict)
    recent_events: list[RecentEvent] = Field(default_factory=list)


class AutoActionSuggestion(ApiSchema):
    action: JudgeAction | None = None
    # Only set when action == "mode_switch": the mode to suggest moving toward.
    suggested_mode: IdeationMode | None = None
    reason: str = ""


class CreateSessionRequest(ApiSchema):
    mode: IdeationMode = "diverge"
    initial_graph: CanvasGraph = Field(default_factory=CanvasGraph)
    participant_id: str | None = Field(default=None, max_length=100)
    condition: SessionCondition = "experimental"


class CreateSessionResponse(ApiSchema):
    session_id: str
    mode: IdeationMode
    created_at: datetime
    participant_id: str | None = None
    condition: SessionCondition


class MessageRequest(ApiSchema):
    mode: IdeationMode
    message: str | None = Field(default=None, max_length=4000)
    response_language: ResponseLanguage = Field(default="ko", alias="responseLanguage")
    # In the baseline condition the canvas is still available, but the chat is a
    # plain assistant: no scaffolding prompt, no node candidates, no auto-action
    # judge, no mode-switch reflection.
    condition: SessionCondition = "experimental"
    attached_nodes: list[AttachedNode] = Field(default_factory=list)
    graph: CanvasGraph
    chat_history: list[ChatHistoryItem] = Field(default_factory=list)
    activity_metrics: ActivityMetrics | None = None


class MessageResponse(ApiSchema):
    message_id: str
    assistant: AssistantPayload
    auto_action_suggestion: AutoActionSuggestion | None = None
    debug: DebugInfo | None = None


class AutoActionTrigger(ApiSchema):
    id: str | None = Field(default=None, min_length=1)
    condition: str = Field(min_length=1, max_length=200)
    reason: str | None = Field(default=None, max_length=1000)
    score_snapshot: dict[str, Any] = Field(default_factory=dict)
    related_node_ids: list[str] = Field(default_factory=list)


class AutoActionRequest(ApiSchema):
    mode: IdeationMode
    function: AutoActionFunction
    response_language: ResponseLanguage = Field(default="ko", alias="responseLanguage")
    trigger: AutoActionTrigger
    graph: CanvasGraph


class AutoActionResponse(ApiSchema):
    message_id: str
    assistant: AssistantPayload
    used_function: AutoActionFunction
    trigger_handled: bool = True
    debug: DebugInfo | None = None


class ModeSwitchReflectionRequest(ApiSchema):
    mode: IdeationMode
    suggested_mode: IdeationMode
    response_language: ResponseLanguage = Field(default="ko", alias="responseLanguage")
    trigger: AutoActionTrigger
    graph: CanvasGraph
    chat_history: list[ChatHistoryItem] = Field(default_factory=list)


class ModeSwitchReflectionResponse(ApiSchema):
    message_id: str
    assistant: AssistantPayload
    suggested_mode: IdeationMode
    requires_user_confirmation: bool = True
    debug: DebugInfo | None = None


class FinishSessionRequest(ApiSchema):
    response_language: ResponseLanguage = Field(default="ko", alias="responseLanguage")
    graph: CanvasGraph
    chat_history: list[ChatHistoryItem] = Field(default_factory=list)
    session_duration_seconds: int | None = Field(default=None, ge=0)


class FinishSummary(ApiSchema):
    title: str
    flow: list[str] = Field(default_factory=list)
    key_nodes: list[str] = Field(default_factory=list)
    open_questions: list[str] = Field(default_factory=list)
    next_steps: list[str] = Field(default_factory=list)


class FinishSessionResponse(ApiSchema):
    summary: FinishSummary


class SessionEventRequest(ApiSchema):
    event_type: str = Field(min_length=1, max_length=120)
    timestamp: datetime | None = None
    elapsed_seconds: int | None = None
    mode: IdeationMode | None = None
    graph: CanvasGraph | None = None
    payload: dict[str, Any] = Field(default_factory=dict)


class SessionEventResponse(ApiSchema):
    session_id: str
    event_id: str
    event_type: str
    logged_at: datetime


class SessionEventsResponse(ApiSchema):
    session_id: str
    event_count: int
    events: list[dict[str, Any]]


class ApiErrorDetail(ApiSchema):
    code: str
    message: str
    details: dict[str, Any] = Field(default_factory=dict)


class ApiErrorResponse(ApiSchema):
    error: ApiErrorDetail
