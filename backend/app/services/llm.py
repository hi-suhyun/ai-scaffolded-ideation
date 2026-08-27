import json

from app.core.config import settings


class LlmGenerationError(Exception):
    def __init__(self, error_type: str, message: str) -> None:
        super().__init__(message)
        self.error_type = error_type


async def _call_openai_messages(
    messages: list[dict[str, str]],
    temperature: float,
) -> tuple[str, dict[str, object]]:
    try:
        from openai import AsyncOpenAI
    except Exception as exc:
        raise LlmGenerationError(exc.__class__.__name__, str(exc)) from exc

    client = AsyncOpenAI(api_key=settings.openai_api_key)
    try:
        response = await client.chat.completions.create(
            model=settings.openai_model,
            messages=messages,
            temperature=temperature,
        )
    except Exception as exc:
        raise LlmGenerationError(exc.__class__.__name__, str(exc)) from exc

    text = (response.choices[0].message.content or "").strip()
    if not text:
        raise LlmGenerationError("EmptyResponse", "OpenAI returned an empty response.")

    return text, {"source": "openai", "model": settings.openai_model}


async def _call_openai(rendered_prompt: str, temperature: float) -> tuple[str, dict[str, object]]:
    return await _call_openai_messages(
        [{"role": "user", "content": rendered_prompt}],
        temperature,
    )


async def generate_chat_reply(
    *,
    rendered_prompt: str,
    mode: str,
    message: str | None,
    attached_node_contents: list[str],
    graph_summary: str,
) -> tuple[str, dict[str, object]]:
    if not settings.openai_api_key:
        text, metadata = _mock_chat_reply(mode, message, attached_node_contents, graph_summary)
        metadata["fallback_reason"] = "missing_openai_api_key"
        return text, metadata
    return await _call_openai(rendered_prompt, temperature=0.7)


async def generate_plain_reply(
    *,
    system_prompt: str,
    history_messages: list[dict[str, str]],
    message: str,
    response_language: str,
) -> tuple[str, dict[str, object]]:
    """Plain conversational reply for the baseline (general chat) condition.

    Sent as a real ChatGPT-style message array: a minimal system prompt, the
    prior turns as user/assistant messages, then the new user message. Returns
    natural-language text directly — no JSON envelope, no node candidates, no
    scaffolding.
    """
    if not settings.openai_api_key:
        text = _mock_plain_reply(message, response_language)
        return text, {
            "source": "mock",
            "model": None,
            "fallback_reason": "missing_openai_api_key",
        }
    messages = [
        {"role": "system", "content": system_prompt},
        *history_messages,
        {"role": "user", "content": message},
    ]
    return await _call_openai_messages(messages, temperature=0.7)


async def generate_judge_reply(
    *,
    rendered_prompt: str,
) -> tuple[str, dict[str, object]]:
    if not settings.openai_api_key:
        return json.dumps({"action": None, "reason": "mock mode"}), {"source": "mock", "model": None}
    return await _call_openai(rendered_prompt, temperature=0.2)


async def generate_action_reply(
    *,
    rendered_prompt: str,
    function_name: str,
) -> tuple[str, dict[str, object]]:
    if not settings.openai_api_key:
        return _mock_action_reply(function_name), {"source": "mock", "model": None}
    return await _call_openai(rendered_prompt, temperature=0.7)


def _mock_action_reply(function_name: str) -> str:
    mock_responses: dict[str, object] = {
        "scamper": {
            "text": "SCAMPER(대체) 렌즈로 보면, 지금 캔버스에서 가장 당연하게 전제된 요소가 보여요. 이 역할을 완전히 다른 방식으로 채운다면 어떤 선택지가 있을까요?",
            "node_candidates": [
                {
                    "clientTempId": "candidate_1",
                    "type": "question",
                    "content": "이 요소가 없다면 무엇으로 대체할 수 있을까?",
                    "suggestedRelations": [],
                    "rationale": "기본 전제를 재검토하기 위한 질문입니다.",
                }
            ],
        },
        "clustering": {
            "text": "캔버스를 보면 2–3개의 묶음이 보여요. 이 그룹이 지금 생각하는 방향과 맞나요? 가장 불확실하게 느껴지는 클러스터는 어디인가요?",
            "node_candidates": [
                {
                    "clientTempId": "candidate_1",
                    "type": "cluster",
                    "content": "핵심 기능 묶음",
                    "suggestedRelations": [],
                    "rationale": "비슷한 방향의 아이디어들을 묶은 클러스터입니다.",
                }
            ],
        },
        "blind_spot_check": {
            "text": "가장 중요한 빈틈은 실패 상황에 대한 대응이에요. 이 서비스가 예상대로 작동하지 않을 때 사용자는 어떻게 되나요?",
            "node_candidates": [
                {
                    "clientTempId": "candidate_1",
                    "type": "question",
                    "content": "서비스가 실패할 때 사용자는 어디로 가나?",
                    "suggestedRelations": [],
                    "rationale": "Failure state 렌즈에서 발견된 빈틈입니다.",
                }
            ],
        },
        "challenger": {
            "text": "지금 캔버스는 하나의 방향으로 빠르게 수렴하고 있어요. 이 설계가 풀지 못하는 문제는 무엇인가요? 그게 괜찮은 이유가 있나요?",
            "node_candidates": [
                {
                    "clientTempId": "candidate_1",
                    "type": "question",
                    "content": "이 방향이 해결하지 못하는 문제는?",
                    "suggestedRelations": [],
                    "rationale": "고착 패턴에 대한 도전 질문입니다.",
                }
            ],
        },
    }
    finish_summary_mock = {
        "title": "아이디에이션 세션 요약",
        "flow": [
            "초기 아이디어로 시작해 다양한 방향을 탐색했어요.",
            "AI 개입을 통해 새로운 관점이 열렸어요.",
            "수렴 단계에서 핵심 방향이 정리됐어요.",
        ],
        "key_nodes": [],
        "open_questions": [
            "아직 탐색하지 못한 관점이 있나요?",
            "이 방향의 핵심 가정은 무엇인가요?",
        ],
        "next_steps": [
            "가장 발전 가능성 있는 노드를 더 구체화해보세요.",
            "열린 질문들을 중심으로 다음 탐색을 시작해보세요.",
        ],
    }
    mock_responses["finish_summary"] = finish_summary_mock  # type: ignore[assignment]
    mock_responses["mode_switch_reflection"] = {  # type: ignore[assignment]
        "text": "지금까지 탐색한 방향들이 충분히 다양하다고 느껴지나요? 아직 열어보지 못한 관점이 있다면, 조금 더 발산해보는 것도 좋아요.",
        "node_candidates": [],
    }

    import json as _json
    return _json.dumps(
        mock_responses.get(function_name, {"text": f"{function_name} 기능이 실행됐어요.", "node_candidates": []}),
        ensure_ascii=False,
    )


def _mock_plain_reply(message: str | None, response_language: str) -> str:
    snippet = (message or "").strip()
    if response_language == "en":
        if snippet:
            return (
                f'You said: "{snippet}". '
                "I'm a general chat assistant running in mock mode (no API key set), "
                "so I can't generate a real answer right now, but in normal operation "
                "I'd respond directly to your message here."
            )
        return (
            "I'm a general chat assistant running in mock mode (no API key set). "
            "Ask me anything once the API key is configured."
        )
    if snippet:
        return (
            f'"{snippet}" 라고 하셨네요. '
            "지금은 API 키가 없어 mock 모드로 동작 중이라 실제 답변을 생성하지는 못하지만, "
            "정상 동작 시에는 여기서 메시지에 바로 답해드려요."
        )
    return (
        "저는 일반 채팅 어시스턴트예요. 지금은 API 키가 없어 mock 모드로 동작 중입니다. "
        "API 키를 설정하면 무엇이든 물어보세요."
    )


def _mock_chat_reply(
    mode: str,
    message: str | None,
    attached_node_contents: list[str],
    graph_summary: str,
) -> tuple[str, dict[str, object]]:
    attached_text = ""
    if attached_node_contents:
        attached_text = f" 첨부한 노드({', '.join(attached_node_contents[:3])})를 기준으로 보면,"

    if mode == "converge":
        if message:
            text = (
                f"{attached_text} 지금은 아이디어를 조금 좁혀볼 수 있어요. "
                "가장 중요한 판단 기준 하나를 먼저 정하면, 비슷한 노드끼리 묶거나 "
                "보류할 방향을 가르기 쉬워집니다. 어떤 기준으로 비교해볼까요?"
            )
            node_type = "question"
            candidate = "이 아이디어들을 비교할 핵심 기준"
        else:
            text = (
                f"{graph_summary} 먼저 가장 강한 공통점 하나와 가장 큰 충돌 지점 "
                "하나를 골라보면 수렴 방향이 더 선명해질 것 같아요."
            )
            node_type = "cluster"
            candidate = "가장 강한 공통점"
    elif message:
        text = (
            f"{attached_text} 아직 한 방향으로 고정하지 않고 넓혀볼 수 있어요. "
            "이 아이디어가 전혀 다른 사용자나 제약 조건에서도 작동해야 한다면 "
            "어떤 부분이 가장 먼저 흔들릴까요?"
        )
        node_type = "question"
        candidate = "다른 사용자나 제약 조건에서 먼저 흔들리는 부분"
    else:
        text = (
            f"{graph_summary} 지금은 캔버스의 빈틈을 찾기 좋은 시점이에요. "
            "아직 등장하지 않은 사용자, 실패 상황, 반대 관점 중 하나를 골라 "
            "새 노드로 확장해볼까요?"
        )
        node_type = "idea"
        candidate = "아직 등장하지 않은 사용자 관점"

    raw_payload = json.dumps(
        {
            "text": text,
            "node_candidates": [
                {
                    "clientTempId": "candidate_mock_1",
                    "type": node_type,
                    "content": candidate,
                    "suggestedRelations": [],
                    "rationale": "현재 채팅과 캔버스 맥락에서 바로 추가해볼 수 있는 가벼운 후보입니다.",
                }
            ],
        },
        ensure_ascii=False,
    )

    return raw_payload, {
        "source": "mock",
        "model": None,
    }
