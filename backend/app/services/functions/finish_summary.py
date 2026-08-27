import json
from typing import Any

from pydantic import ValidationError

from app.api.schemas import FinishSessionRequest, FinishSessionResponse, FinishSummary
from app.services import graph as graph_service
from app.services import llm, prompt_loader


async def run_finish_summary(
    session_id: str,
    payload: FinishSessionRequest,
) -> FinishSessionResponse:
    graph_service.validate_graph(payload.graph)
    graph_json = graph_service.build_compact_graph_context(payload.graph)
    chat_history_text = _format_chat_history(payload.chat_history)

    rendered_prompt = prompt_loader.render_prompt(
        "finish_summary.md",
        {
            "response_language_instruction": _response_language_instruction(
                payload.response_language,
            ),
            "session_duration_seconds": str(payload.session_duration_seconds or 0),
            "graph_json": graph_json,
            "chat_history": chat_history_text,
        },
    )

    raw_text, _ = await llm.generate_action_reply(
        rendered_prompt=rendered_prompt,
        function_name="finish_summary",
    )

    summary = _parse_finish_summary(raw_text, payload)
    return FinishSessionResponse(summary=summary)


def _response_language_instruction(language: str) -> str:
    if language == "en":
        return "Respond in English."
    return "\ud55c\uad6d\uc5b4\ub85c \ub2f5\ud558\uc138\uc694."


def _parse_finish_summary(
    raw_text: str,
    payload: FinishSessionRequest,
) -> FinishSummary:
    stripped = raw_text.strip()

    for candidate in _json_candidates(stripped):
        try:
            data = json.loads(candidate)
            if not isinstance(data, dict):
                continue
            return FinishSummary.model_validate(data)
        except (json.JSONDecodeError, TypeError, ValueError, ValidationError):
            continue

    return _fallback_summary(payload)


def _json_candidates(text: str) -> list[str]:
    import re
    candidates: list[str] = []
    fenced = re.findall(r"```(?:json)?\s*(.*?)```", text, flags=re.DOTALL)
    candidates.extend(block.strip() for block in fenced if block.strip())
    if text:
        candidates.append(text)
    first = text.find("{")
    last = text.rfind("}")
    if 0 <= first < last:
        candidates.append(text[first: last + 1])
    return candidates


def _fallback_summary(payload: FinishSessionRequest) -> FinishSummary:
    title = "아이디에이션 세션 요약"
    if payload.graph.nodes:
        title = payload.graph.nodes[0].content

    question_nodes = [n for n in payload.graph.nodes if n.type == "question"]
    open_questions = [n.content for n in question_nodes[:3]]

    return FinishSummary(
        title=title,
        flow=[
            f"총 {len(payload.graph.nodes)}개의 노드와 {len(payload.graph.edges)}개의 연결로 세션이 마무리됐어요.",
            f"채팅 히스토리에는 {len(payload.chat_history)}개의 메시지가 있어요.",
        ],
        key_nodes=[n.id for n in payload.graph.nodes[:5]],
        open_questions=open_questions or ["이 방향의 핵심 가정은 무엇인가요?"],
        next_steps=["캔버스에서 가장 발전시키고 싶은 노드를 골라 구체화해보세요."],
    )


def _format_chat_history(chat_history: list[Any]) -> str:
    if not chat_history:
        return "(대화 내역 없음)"
    lines = []
    for item in chat_history:
        if hasattr(item, "role") and hasattr(item, "text"):
            lines.append(f"{item.role}: {item.text}")
    return "\n".join(lines)
