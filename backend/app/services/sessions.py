import asyncio
from datetime import UTC, datetime
import json
import logging
from uuid import uuid4

from fastapi import HTTPException

logger = logging.getLogger(__name__)

JUDGE_MIN_NODE_COUNT = 3
JUDGE_MIN_MESSAGE_COUNT = 1
AUTO_ACTION_COOLDOWN_SECONDS = 120
# A phase (mode) switch is a bigger move than a single intervention, so it needs
# more accumulated material before the judge is allowed to suggest it.
MODE_SWITCH_MIN_NODES = 6
MODE_SWITCH_MIN_MESSAGES = 3
ACTION_GATE_CONFIG = {
    "scamper": {
        "min_nodes": 4,
        "min_messages": 2,
        "mode": "diverge",
        "cooldown_seconds": 180,
    },
    "clustering": {
        "min_nodes": 6,
        "min_messages": 1,
        "mode": "converge",
        "cooldown_seconds": 180,
    },
    "challenger": {
        "min_nodes": 5,
        "min_messages": 2,
        "mode": None,
        "cooldown_seconds": 240,
    },
    "blind_spot_check": {
        "min_nodes": 5,
        "min_messages": 2,
        "mode": "diverge",
        "cooldown_seconds": 240,
    },
}

from app.api.schemas import (
    ActivityMetrics,
    AssistantPayload,
    AutoActionSuggestion,
    AttachedNode,
    CanvasGraph,
    CreateSessionRequest,
    CreateSessionResponse,
    DebugInfo,
    FinishSessionRequest,
    FinishSessionResponse,
    MessageRequest,
    MessageResponse,
    ModeSwitchReflectionRequest,
    ModeSwitchReflectionResponse,
    SessionEventRequest,
    SessionEventResponse,
    SessionEventsResponse,
)
from app.services import assistant_parser
from app.services import event_logger
from app.services import graph as graph_service
from app.services import llm, prompt_loader
from app.services.functions.finish_summary import run_finish_summary


async def create_session(payload: CreateSessionRequest) -> CreateSessionResponse:
    session_id = str(uuid4())
    created_at = datetime.now(UTC)
    response = CreateSessionResponse(
        session_id=session_id,
        mode=payload.mode,
        created_at=created_at,
        participant_id=payload.participant_id,
        condition=payload.condition,
    )

    await event_logger.append_event(
        session_id,
        "session_started",
        payload={
            "mode": payload.mode,
            "condition": payload.condition,
            "participant_id": payload.participant_id,
            "initial_graph": payload.initial_graph,
        },
        timestamp=created_at,
    )

    return response


async def send_message(
    session_id: str,
    payload: MessageRequest,
) -> MessageResponse:
    _ensure_session_exists(session_id)
    graph_service.validate_graph(payload.graph)
    message_id = f"msg_{uuid4().hex[:12]}"
    if payload.condition == "baseline":
        return await _send_baseline_turn(session_id, payload, message_id)
    graph_context = graph_service.build_display_labeled_graph_context(payload.graph)
    graph_summary = graph_service.summarize_graph(payload.graph)
    recent_chat_history = payload.chat_history[-8:]
    rendered_prompt = prompt_loader.render_prompt(
        "chat_general.md",
        {
            "ideation_system": prompt_loader.load_prompt("ideation_system.md"),
            "mode": payload.mode,
            "response_language_instruction": _response_language_instruction(
                payload.response_language,
            ),
            "message": payload.message or "(no text message)",
            "attached_nodes_json": _dump_prompt_json(payload.attached_nodes),
            "graph_json": graph_context,
            "chat_history": _format_chat_history(recent_chat_history),
        },
    )

    await event_logger.append_event(
        session_id,
        "user_message_sent",
        payload={
            "message_id": message_id,
            "mode": payload.mode,
            "message": payload.message,
            "attached_node_ids": [node.id for node in payload.attached_nodes],
        },
    )
    chat_coro = llm.generate_chat_reply(
        rendered_prompt=rendered_prompt,
        mode=payload.mode,
        message=payload.message,
        attached_node_contents=[node.content for node in payload.attached_nodes],
        graph_summary=graph_summary,
    )
    judge_coro = _run_judge(
        payload.activity_metrics,
        payload.mode,
        payload.response_language,
        payload.graph,
        recent_chat_history,
    )

    try:
        (raw_assistant_text, llm_metadata), auto_action_suggestion = await asyncio.gather(
            chat_coro,
            judge_coro,
        )
    except llm.LlmGenerationError as exc:
        reason = str(exc).strip()
        message = f"OpenAI request failed: {exc.error_type}."
        if reason:
            message = f"{message} {reason}"
        raise HTTPException(
            status_code=502,
            detail={
                "code": "LLM_REQUEST_FAILED",
                "message": message,
                "details": {
                    "error_type": exc.error_type,
                    "reason": reason,
                    "model": llm.settings.openai_model,
                },
            },
        ) from exc

    assistant, parse_metadata = assistant_parser.parse_assistant_payload(
        raw_assistant_text
    )
    assistant = graph_service.sanitize_assistant_visible_node_refs(
        assistant,
        payload.graph,
        payload.response_language,
    )
    debug = DebugInfo(
        prompt_version=prompt_loader.prompt_version("chat_general.md"),
        metadata={
            **llm_metadata,
            **parse_metadata,
            "chat_history_count": len(payload.chat_history),
            "chat_history_sent_count": len(recent_chat_history),
        },
    )
    response = MessageResponse(
        message_id=message_id,
        assistant=assistant,
        auto_action_suggestion=auto_action_suggestion,
        debug=debug,
    )

    await event_logger.append_event(
        session_id,
        "assistant_response_received",
        payload={
            "message_id": message_id,
            "mode": payload.mode,
            "assistant": assistant,
            "source": "messages",
            "debug": debug,
        },
    )

    return response


async def _send_baseline_turn(
    session_id: str,
    payload: MessageRequest,
    message_id: str,
) -> MessageResponse:
    """Plain chat turn for the baseline condition.

    The canvas is still available, but the chat is a plain assistant: a minimal
    system prompt, no scaffolding context, no judge, no node candidates, no
    auto-action suggestion. Attached node text is passed as lightweight context
    so the canvas stays usable. Events are still logged so baseline sessions
    stay comparable to experimental ones in the study data.
    """
    recent_chat_history = payload.chat_history[-12:]
    system_prompt = prompt_loader.render_prompt(
        "chat_baseline.md",
        {
            "response_language_instruction": _response_language_instruction(
                payload.response_language,
            ),
        },
    )
    attached_context = _format_attached_context(payload.attached_nodes)
    if attached_context:
        system_prompt = f"{system_prompt}\n\n{attached_context}"
    history_messages = [
        {"role": item.role, "content": item.text}
        for item in recent_chat_history
        if item.role in ("user", "assistant")
    ]

    await event_logger.append_event(
        session_id,
        "user_message_sent",
        payload={
            "message_id": message_id,
            "mode": payload.mode,
            "message": payload.message,
            "attached_node_ids": [node.id for node in payload.attached_nodes],
            "condition": "baseline",
        },
    )

    try:
        assistant_text, llm_metadata = await llm.generate_plain_reply(
            system_prompt=system_prompt,
            history_messages=history_messages,
            message=payload.message or "",
            response_language=payload.response_language,
        )
    except llm.LlmGenerationError as exc:
        reason = str(exc).strip()
        message = f"OpenAI request failed: {exc.error_type}."
        if reason:
            message = f"{message} {reason}"
        raise HTTPException(
            status_code=502,
            detail={
                "code": "LLM_REQUEST_FAILED",
                "message": message,
                "details": {
                    "error_type": exc.error_type,
                    "reason": reason,
                    "model": llm.settings.openai_model,
                },
            },
        ) from exc

    assistant = AssistantPayload(text=assistant_text, node_candidates=[])
    debug = DebugInfo(
        prompt_version=prompt_loader.prompt_version("chat_baseline.md"),
        metadata={
            **llm_metadata,
            "condition": "baseline",
            "chat_history_count": len(payload.chat_history),
            "chat_history_sent_count": len(recent_chat_history),
        },
    )
    response = MessageResponse(
        message_id=message_id,
        assistant=assistant,
        auto_action_suggestion=None,
        debug=debug,
    )

    await event_logger.append_event(
        session_id,
        "assistant_response_received",
        payload={
            "message_id": message_id,
            "mode": payload.mode,
            "assistant": assistant,
            "source": "baseline_messages",
            "debug": debug,
        },
    )

    return response


def _format_attached_context(attached_nodes: list[AttachedNode]) -> str:
    if not attached_nodes:
        return ""
    lines = [f"- {node.content}" for node in attached_nodes if node.content.strip()]
    if not lines:
        return ""
    return "The user attached these notes from their canvas as context:\n" + "\n".join(lines)


async def create_mode_switch_reflection(
    session_id: str,
    payload: ModeSwitchReflectionRequest,
) -> ModeSwitchReflectionResponse:
    _ensure_session_exists(session_id)
    message_id = f"msg_{uuid4().hex[:12]}"

    await event_logger.append_event(
        session_id,
        "mode_switch_reflection_requested",
        payload={
            "message_id": message_id,
            "mode": payload.mode,
            "suggested_mode": payload.suggested_mode,
            "trigger": payload.trigger,
        },
    )

    graph_context = graph_service.build_display_labeled_graph_context(payload.graph)
    recent_chat = _format_chat_history(payload.chat_history[-6:])
    rendered_prompt = prompt_loader.render_prompt(
        "mode_switch_reflection.md",
        {
            "current_mode": payload.mode,
            "suggested_mode": payload.suggested_mode,
            "response_language_instruction": _response_language_instruction(
                payload.response_language,
            ),
            "trigger_reason": payload.trigger.reason or "",
            "graph_json": graph_context,
            "chat_history": recent_chat,
        },
    )

    raw_text, llm_metadata = await llm.generate_action_reply(
        rendered_prompt=rendered_prompt,
        function_name="mode_switch_reflection",
    )
    assistant, parse_metadata = assistant_parser.parse_assistant_payload(raw_text)
    assistant = graph_service.sanitize_assistant_visible_node_refs(
        assistant,
        payload.graph,
        payload.response_language,
    )
    debug = DebugInfo(
        prompt_version=prompt_loader.prompt_version("mode_switch_reflection.md"),
        metadata={**llm_metadata, **parse_metadata},
    )

    response = ModeSwitchReflectionResponse(
        message_id=message_id,
        assistant=assistant,
        suggested_mode=payload.suggested_mode,
        requires_user_confirmation=True,
        debug=debug,
    )

    await event_logger.append_event(
        session_id,
        "mode_switch_suggested",
        payload={
            "message_id": message_id,
            "from_mode": payload.mode,
            "suggested_mode": payload.suggested_mode,
            "assistant": assistant,
            "requires_user_confirmation": True,
        },
    )

    return response


async def finish_session(
    session_id: str,
    payload: FinishSessionRequest,
) -> FinishSessionResponse:
    _ensure_session_exists(session_id)
    response = await run_finish_summary(session_id, payload)

    await event_logger.append_event(
        session_id,
        "session_finished",
        payload={
            "graph": payload.graph,
            "session_duration_seconds": payload.session_duration_seconds,
            "summary": response.summary,
        },
    )

    return response


async def log_client_event(
    session_id: str,
    payload: SessionEventRequest,
) -> SessionEventResponse:
    _ensure_session_exists(session_id)
    event = await event_logger.append_event(
        session_id,
        payload.event_type,
        payload={
            "mode": payload.mode,
            **payload.payload,
        },
        timestamp=payload.timestamp,
        elapsed_seconds=payload.elapsed_seconds,
    )

    return SessionEventResponse(
        session_id=session_id,
        event_id=event["event_id"],
        event_type=event["event_type"],
        logged_at=datetime.fromisoformat(event["logged_at"].replace("Z", "+00:00")),
    )


async def get_events(session_id: str) -> SessionEventsResponse:
    _ensure_session_exists(session_id)
    events = await event_logger.read_events(session_id)
    return SessionEventsResponse(
        session_id=session_id,
        event_count=len(events),
        events=events,
    )


def _ensure_session_exists(session_id: str) -> None:
    if not event_logger.session_exists(session_id):
        raise HTTPException(
            status_code=404,
            detail={
                "code": "SESSION_NOT_FOUND",
                "message": "Session log does not exist.",
                "details": {"session_id": session_id},
            },
        )


def _dump_prompt_json(value: object) -> str:
    if isinstance(value, list):
        dumped_value = [
            item.model_dump(mode="json", by_alias=True, exclude_none=True)
            if hasattr(item, "model_dump")
            else item
            for item in value
        ]
    elif hasattr(value, "model_dump"):
        dumped_value = value.model_dump(mode="json", by_alias=True, exclude_none=True)
    else:
        dumped_value = value

    return json.dumps(dumped_value, ensure_ascii=False, indent=2)


def _response_language_instruction(language: str) -> str:
    if language == "en":
        return "Respond in English."
    return "\ud55c\uad6d\uc5b4\ub85c \ub2f5\ud558\uc138\uc694."


def _format_chat_history(chat_history: list[object]) -> str:
    if not chat_history:
        return "(no prior chat history)"

    lines: list[str] = []
    for item in chat_history:
        if hasattr(item, "role") and hasattr(item, "text"):
            lines.append(f"{item.role}: {item.text}")
    return "\n".join(lines)


def _format_mm_ss(seconds: int) -> str:
    return f"{seconds // 60:02d}:{seconds % 60:02d}"


def _format_recent_events(events: list) -> str:
    if not events:
        return "(no events recorded)"
    lines: list[str] = []
    for ev in events:
        label = ev.event_type
        function = getattr(ev, "function", None)
        if function:
            label = f"{label} ({function})"
        lines.append(f"[{_format_mm_ss(ev.elapsed_seconds)}] {label}")
    return "\n".join(lines)


def _build_design_assessment_signals(
    metrics: ActivityMetrics,
    graph: CanvasGraph,
) -> str:
    nodes = graph.nodes
    total_nodes = len(nodes)
    if total_nodes == 0:
        return "Canvas is empty."

    type_counts: dict[str, int] = {}
    for node in nodes:
        type_counts[node.type] = type_counts.get(node.type, 0) + 1

    dominant_type, dominant_count = max(
        type_counts.items(),
        key=lambda item: item[1],
    )
    dominant_ratio = dominant_count / total_nodes
    question_ratio = type_counts.get("question", 0) / total_nodes
    assumption_constraint_count = (
        type_counts.get("assumption", 0) + type_counts.get("constraint", 0)
    )
    graph_density = (
        metrics.total_edges / (total_nodes * (total_nodes - 1))
        if total_nodes > 1
        else 0
    )
    connected_node_ids = {
        node_id
        for edge in graph.edges
        for node_id in (edge.source, edge.target)
    }
    isolated_count = sum(1 for node in nodes if node.id not in connected_node_ids)
    unique_openings = {
        node.content.strip().split()[0].lower()
        for node in nodes
        if node.content.strip()
    }
    opening_variety = len(unique_openings) / total_nodes

    signals = [
        f"Dominant node type: {dominant_type} ({dominant_ratio:.0%} of nodes).",
        f"Question ratio: {question_ratio:.0%}.",
        f"Assumption/constraint coverage: {assumption_constraint_count} nodes.",
        f"Graph density: {graph_density:.2f}; isolated nodes: {isolated_count}.",
        f"Opening phrase variety proxy: {opening_variety:.0%}.",
    ]

    if dominant_ratio >= 0.8:
        signals.append("Fixation risk signal: one node type dominates the canvas.")
    if question_ratio < 0.2 and total_nodes >= 4:
        signals.append("Inquiry gap signal: few explicit questions are represented.")
    if assumption_constraint_count == 0 and total_nodes >= 4:
        signals.append("Blind spot signal: no assumptions or constraints are explicit.")
    if opening_variety <= 0.5 and total_nodes >= 4:
        signals.append("Novelty signal: node phrasing appears repetitive.")
    if isolated_count >= max(2, total_nodes // 2):
        signals.append("Structure signal: many ideas are still unconnected.")

    return "\n".join(f"- {signal}" for signal in signals)


async def _run_judge(
    metrics: ActivityMetrics | None,
    mode: str,
    response_language: str,
    graph: CanvasGraph,
    chat_history: list[object],
) -> AutoActionSuggestion | None:
    if metrics is None:
        return None
    skip_reason = _judge_skip_reason(metrics)
    if skip_reason:
        return AutoActionSuggestion(action=None, reason=skip_reason)

    node_type_str = ", ".join(
        f"{k}:{v}" for k, v in metrics.node_type_counts.items() if v > 0
    ) or "none"
    graph_context = graph_service.build_display_labeled_graph_context(graph)
    recent_chat = _format_chat_history(chat_history[-6:])

    rendered = prompt_loader.render_prompt(
        "auto_action_judge.md",
        {
            "mode": mode,
            "response_language_instruction": _response_language_instruction(
                response_language,
            ),
            "total_nodes": metrics.total_nodes,
            "total_edges": metrics.total_edges,
            "elapsed_time": f"{metrics.elapsed_seconds // 60}m {metrics.elapsed_seconds % 60}s",
            "message_count": metrics.message_count,
            "node_type_counts": node_type_str,
            "recent_events_text": _format_recent_events(metrics.recent_events),
            "graph_json": graph_context,
            "chat_history": recent_chat,
            "design_assessment_signals": _build_design_assessment_signals(
                metrics,
                graph,
            ),
        },
    )
    try:
        raw, _ = await llm.generate_judge_reply(rendered_prompt=rendered)
        suggestion = assistant_parser.parse_judge_suggestion(raw)
        return _apply_auto_action_gate(suggestion, metrics, mode)
    except Exception as exc:
        logger.warning("auto-action judge failed: %s", exc)
        return None


def _judge_skip_reason(metrics: ActivityMetrics) -> str | None:
    if metrics.total_nodes < JUDGE_MIN_NODE_COUNT:
        return f"judge skipped: fewer than {JUDGE_MIN_NODE_COUNT} nodes"
    if metrics.message_count < JUDGE_MIN_MESSAGE_COUNT:
        return f"judge skipped: fewer than {JUDGE_MIN_MESSAGE_COUNT} user messages"

    recent_auto_action = _seconds_since_recent_event(metrics, "auto_action_triggered")
    if (
        recent_auto_action is not None
        and recent_auto_action < AUTO_ACTION_COOLDOWN_SECONDS
    ):
        return "judge skipped: auto action cooldown"

    return None


def _apply_mode_switch_gate(
    suggestion: AutoActionSuggestion,
    metrics: ActivityMetrics,
    mode: str,
) -> AutoActionSuggestion:
    target = suggestion.suggested_mode
    if target is None or target == mode:
        return AutoActionSuggestion(
            action=None,
            reason="mode_switch skipped: no valid target mode",
        )
    if metrics.total_nodes < MODE_SWITCH_MIN_NODES:
        return AutoActionSuggestion(
            action=None,
            reason=f"mode_switch skipped: fewer than {MODE_SWITCH_MIN_NODES} nodes",
        )
    if metrics.message_count < MODE_SWITCH_MIN_MESSAGES:
        return AutoActionSuggestion(
            action=None,
            reason=(
                f"mode_switch skipped: "
                f"fewer than {MODE_SWITCH_MIN_MESSAGES} user messages"
            ),
        )
    return suggestion


def _apply_auto_action_gate(
    suggestion: AutoActionSuggestion,
    metrics: ActivityMetrics,
    mode: str,
) -> AutoActionSuggestion:
    if suggestion.action is None:
        return suggestion

    if suggestion.action == "mode_switch":
        return _apply_mode_switch_gate(suggestion, metrics, mode)

    config = ACTION_GATE_CONFIG.get(suggestion.action)
    if config is None:
        return AutoActionSuggestion(
            action=None,
            reason=f"{suggestion.action} skipped: unknown action",
        )

    required_mode = config["mode"]
    if required_mode is not None and mode != required_mode:
        return AutoActionSuggestion(
            action=None,
            reason=f"{suggestion.action} skipped: only runs in {required_mode} mode",
        )

    min_nodes = int(config["min_nodes"])
    if metrics.total_nodes < min_nodes:
        return AutoActionSuggestion(
            action=None,
            reason=f"{suggestion.action} skipped: fewer than {min_nodes} nodes",
        )

    min_messages = int(config["min_messages"])
    if metrics.message_count < min_messages:
        return AutoActionSuggestion(
            action=None,
            reason=(
                f"{suggestion.action} skipped: "
                f"fewer than {min_messages} user messages"
            ),
        )

    cooldown_seconds = int(config["cooldown_seconds"])
    recent_auto_action = _seconds_since_recent_auto_action(
        metrics,
        suggestion.action,
    )
    if (
        recent_auto_action is not None
        and recent_auto_action < cooldown_seconds
    ):
        return AutoActionSuggestion(
            action=None,
            reason=f"{suggestion.action} skipped: cooldown",
        )

    return suggestion


def _seconds_since_recent_event(
    metrics: ActivityMetrics,
    event_type: str,
) -> int | None:
    matching_events = [
        event
        for event in metrics.recent_events
        if event.event_type == event_type
    ]
    if not matching_events:
        return None
    latest = max(event.elapsed_seconds for event in matching_events)
    return max(metrics.elapsed_seconds - latest, 0)


def _seconds_since_recent_auto_action(
    metrics: ActivityMetrics,
    function_name: str,
) -> int | None:
    matching_events = [
        event
        for event in metrics.recent_events
        if event.event_type == "auto_action_triggered"
        and event.function == function_name
    ]
    if not matching_events:
        return None
    latest = max(event.elapsed_seconds for event in matching_events)
    return max(metrics.elapsed_seconds - latest, 0)


