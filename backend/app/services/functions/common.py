import json
import re

from app.api.schemas import AssistantPayload, AutoActionRequest, DebugInfo
from app.services import assistant_parser
from app.services import graph as graph_service
from app.services import llm, prompt_loader


# Safety net: strip leading "I selected the X technique/lens" style meta
# announcements so the internal function/lens choice never leaks into the chat
# UI. Each pattern matches only a leading sentence that names a technique AND a
# selection/apply verb, so ordinary intervention content is left untouched.
# Deliberately specific: technique names + "렌즈/기법", NOT generic words like
# "기능" (= the product feature users are designing) to avoid false strips.
_TECHNIQUE = (
    r"(?:렌즈|기법|스캠퍼|챌린저|"
    r"블라인드\s*스팟|클러스터링?|"
    r"scamper|challenger|blind\s*spot|clustering|lens)"
)
_SELECT_KO = (
    r"(?:선택|적용|사용|실행|골라|골랐|"
    r"택했|진행)"
)
_META_PATTERNS = [
    # Korean, technique then verb: "... 렌즈를 선택했습니다."
    re.compile(
        rf"^[^.?!\n]*{_TECHNIQUE}[^.?!\n]*{_SELECT_KO}[^.?!\n]*[.?!]\s*",
        re.IGNORECASE,
    ),
    # Korean, verb then technique: "선택한 렌즈는 ...입니다."
    re.compile(
        rf"^[^.?!\n]*{_SELECT_KO}[^.?!\n]*{_TECHNIQUE}[^.?!\n]*[.?!]\s*",
        re.IGNORECASE,
    ),
    # English: "I selected/am using the X lens/technique ..."
    re.compile(
        r"^\s*(?:I\s+(?:have\s+)?(?:selected|chose|chosen|applied|will\s+apply|"
        r"am\s+applying|am\s+using|using|use|picked|invoked)|Using|Applying|"
        r"Let'?s\s+apply|I'?ll\s+(?:apply|use))\b[^.?!\n]*?"
        r"(?:lens|technique|method|check|approach|scamper|challenger|"
        r"blind\s*spot|clustering)\b[^.?!\n]*[.?!]\s*",
        re.IGNORECASE,
    ),
]


def strip_meta_announcement(text: str) -> str:
    if not text:
        return text
    original = text.strip()
    current = original
    changed = True
    while changed:
        changed = False
        for pattern in _META_PATTERNS:
            stripped = pattern.sub("", current, count=1).strip()
            if stripped != current:
                current = stripped
                changed = True
    # Never blank the message out entirely if it was only an announcement.
    return current if current else original


async def run_function(
    prompt_name: str,
    payload: AutoActionRequest,
    extra_context: dict[str, object] | None = None,
) -> tuple[AssistantPayload, DebugInfo]:
    graph_service.validate_graph(payload.graph)
    graph_json = graph_service.build_display_labeled_graph_context(payload.graph)

    context: dict[str, object] = {
        "mode": payload.mode,
        "response_language_instruction": _response_language_instruction(
            payload.response_language,
        ),
        "trigger_reason": payload.trigger.reason or "",
        "graph_json": graph_json,
        "related_nodes_json": _related_nodes_json(payload),
        "score_snapshot_json": json.dumps(
            payload.trigger.score_snapshot, ensure_ascii=False, indent=2
        ),
    }
    if extra_context:
        context.update(extra_context)

    rendered_prompt = prompt_loader.render_prompt(prompt_name, context)
    raw_text, llm_metadata = await llm.generate_action_reply(
        rendered_prompt=rendered_prompt,
        function_name=payload.function,
    )

    assistant, parse_metadata = assistant_parser.parse_assistant_payload(raw_text)
    assistant = graph_service.sanitize_assistant_visible_node_refs(
        assistant,
        payload.graph,
        payload.response_language,
    )
    # Strip any leaked "I selected the X technique" meta from the visible text.
    assistant.text = strip_meta_announcement(assistant.text)
    for candidate in assistant.node_candidates:
        if candidate.rationale:
            candidate.rationale = strip_meta_announcement(candidate.rationale)
    debug = DebugInfo(
        prompt_version=prompt_loader.prompt_version(prompt_name),
        metadata={**llm_metadata, **parse_metadata},
    )

    return assistant, debug


def _related_nodes_json(payload: AutoActionRequest) -> str:
    nodes_by_id = {n.id: n for n in payload.graph.nodes}
    node_labels = graph_service.build_prompt_node_labels(payload.graph)
    related = [
        nodes_by_id[nid]
        for nid in payload.trigger.related_node_ids
        if nid in nodes_by_id
    ]
    if not related:
        return "[]"
    return json.dumps(
        [
            {
                "label": node_labels[n.id],
                "targetNodeIdForRelationsOnly": n.id,
                "type": n.type,
                "content": n.content,
            }
            for n in related
        ],
        ensure_ascii=False,
        indent=2,
    )


def _response_language_instruction(language: str) -> str:
    if language == "en":
        return "Respond in English."
    return "\ud55c\uad6d\uc5b4\ub85c \ub2f5\ud558\uc138\uc694."
