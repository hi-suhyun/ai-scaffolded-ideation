from fastapi import HTTPException

from app.api.schemas import AssistantPayload, AttachedNode, CanvasGraph, CanvasNode


MAX_NODE_COUNT = 120
MAX_EDGE_COUNT = 240
MAX_NODE_CONTENT_CHARS = 2000
MAX_GRAPH_CONTEXT_CHARS = 8000

NODE_TYPE_DISPLAY_EN = {
    "idea": "Idea",
    "question": "Question",
    "assumption": "Assumption",
    "constraint": "Constraint",
    "cluster": "Cluster",
}
NODE_TYPE_DISPLAY_KO = {
    "idea": "\uc544\uc774\ub514\uc5b4",
    "question": "\uc9c8\ubb38",
    "assumption": "\uac00\uc815",
    "constraint": "\uc81c\uc57d",
    "cluster": "\ud074\ub7ec\uc2a4\ud130",
}


def validate_graph(graph: CanvasGraph) -> None:
    if len(graph.nodes) > MAX_NODE_COUNT:
        _raise_graph_error(
            "GRAPH_TOO_LARGE",
            f"Graph has more than {MAX_NODE_COUNT} nodes.",
            {"node_count": len(graph.nodes), "max_node_count": MAX_NODE_COUNT},
        )
    if len(graph.edges) > MAX_EDGE_COUNT:
        _raise_graph_error(
            "GRAPH_TOO_LARGE",
            f"Graph has more than {MAX_EDGE_COUNT} edges.",
            {"edge_count": len(graph.edges), "max_edge_count": MAX_EDGE_COUNT},
        )

    node_ids = [node.id for node in graph.nodes]
    duplicate_node_ids = _duplicates(node_ids)
    if duplicate_node_ids:
        _raise_graph_error(
            "DUPLICATE_NODE_ID",
            "Graph contains duplicate node ids.",
            {"node_ids": duplicate_node_ids},
        )

    edge_ids = [edge.id for edge in graph.edges]
    duplicate_edge_ids = _duplicates(edge_ids)
    if duplicate_edge_ids:
        _raise_graph_error(
            "DUPLICATE_EDGE_ID",
            "Graph contains duplicate edge ids.",
            {"edge_ids": duplicate_edge_ids},
        )

    node_id_set = set(node_ids)
    for edge in graph.edges:
        missing_refs = [
            node_id
            for node_id in (edge.source, edge.target)
            if node_id not in node_id_set
        ]
        if missing_refs:
            _raise_graph_error(
                "INVALID_EDGE_REFERENCE",
                "Graph edge references a missing node.",
                {"edge_id": edge.id, "missing_node_ids": missing_refs},
            )
        if edge.source == edge.target:
            _raise_graph_error(
                "SELF_LOOP_NOT_ALLOWED",
                "Graph edge cannot connect a node to itself.",
                {"edge_id": edge.id, "node_id": edge.source},
            )

    for node in graph.nodes:
        if len(node.content) > MAX_NODE_CONTENT_CHARS:
            _raise_graph_error(
                "NODE_CONTENT_TOO_LONG",
                f"Node content is longer than {MAX_NODE_CONTENT_CHARS} characters.",
                {"node_id": node.id, "max_node_content_chars": MAX_NODE_CONTENT_CHARS},
            )


def extract_attached_nodes(
    graph: CanvasGraph,
    node_ids: list[str],
) -> list[AttachedNode]:
    validate_graph(graph)
    nodes_by_id = {node.id: node for node in graph.nodes}
    attached_nodes: list[AttachedNode] = []

    for node_id in node_ids:
        node = nodes_by_id.get(node_id)
        if not node:
            continue
        attached_nodes.append(
            AttachedNode(
                id=node.id,
                content=node.content,
                type=node.type,
                score=node.score,
                connected_node_ids=_connected_node_ids(graph, node.id),
            )
        )

    return attached_nodes


def summarize_graph(graph: CanvasGraph) -> str:
    validate_graph(graph)
    if not graph.nodes:
        return "Canvas is empty."

    node_type_counts: dict[str, int] = {}
    for node in graph.nodes:
        node_type_counts[node.type] = node_type_counts.get(node.type, 0) + 1

    type_summary = ", ".join(
        f"{node_type}: {count}" for node_type, count in sorted(node_type_counts.items())
    )
    return (
        f"Canvas has {len(graph.nodes)} nodes and {len(graph.edges)} edges. "
        f"Node types: {type_summary}."
    )


def build_compact_graph_context(graph: CanvasGraph) -> str:
    validate_graph(graph)
    lines = [summarize_graph(graph)]

    if graph.nodes:
        lines.append("")
        lines.append("Nodes:")
        for node in graph.nodes:
            lines.append(f"- {node.id} ({node.type}): {node.content}")

    if graph.edges:
        lines.append("")
        lines.append("Edges:")
        for edge in graph.edges:
            label = f" ({edge.label})" if edge.label else ""
            lines.append(
                f"- {edge.id}: {edge.source} --{edge.relation}{label}-> {edge.target}"
            )

    context = "\n".join(lines)
    if len(context) <= MAX_GRAPH_CONTEXT_CHARS:
        return context
    return context[: MAX_GRAPH_CONTEXT_CHARS - 15].rstrip() + "\n...[truncated]"


def build_display_labeled_graph_context(graph: CanvasGraph) -> str:
    validate_graph(graph)
    lines = [summarize_graph(graph)]
    node_labels = build_prompt_node_labels(graph)

    if graph.nodes:
        lines.append("")
        lines.append("Nodes:")
        for node in graph.nodes:
            label = node_labels[node.id]
            lines.append(f"- {label} ({node.type}): {node.content}")

        lines.append("")
        lines.append("Node ids for suggestedRelations only:")
        for node in graph.nodes:
            lines.append(f"- {node_labels[node.id]} targetNodeId: {node.id}")

    if graph.edges:
        lines.append("")
        lines.append("Edges:")
        for edge in graph.edges:
            label = f" ({edge.label})" if edge.label else ""
            source = node_labels.get(edge.source, edge.source)
            target = node_labels.get(edge.target, edge.target)
            lines.append(f"- {source} --{edge.relation}{label}-> {target}")

    context = "\n".join(lines)
    if len(context) <= MAX_GRAPH_CONTEXT_CHARS:
        return context
    return context[: MAX_GRAPH_CONTEXT_CHARS - 15].rstrip() + "\n...[truncated]"


def build_prompt_node_labels(graph: CanvasGraph) -> dict[str, str]:
    return {
        node.id: _prompt_node_label(_node_display_number(index, node), node)
        for index, node in enumerate(graph.nodes, start=1)
    }


def build_chat_node_labels(
    graph: CanvasGraph,
    language: str = "ko",
) -> dict[str, str]:
    return {
        node.id: _chat_node_label(_node_display_number(index, node), node, language)
        for index, node in enumerate(graph.nodes, start=1)
    }


def sanitize_assistant_visible_node_refs(
    assistant: AssistantPayload,
    graph: CanvasGraph,
    language: str = "ko",
) -> AssistantPayload:
    node_labels = build_chat_node_labels(graph, language)
    assistant.text = sanitize_visible_node_refs(assistant.text, node_labels)
    for candidate in assistant.node_candidates:
        candidate.content = sanitize_visible_node_refs(candidate.content, node_labels)
        if candidate.rationale:
            candidate.rationale = sanitize_visible_node_refs(candidate.rationale, node_labels)
    return assistant


def sanitize_visible_node_refs(text: str, node_labels: dict[str, str]) -> str:
    sanitized = text
    sorted_labels = sorted(
        node_labels.items(),
        key=lambda item: len(item[0]),
        reverse=True,
    )
    for node_id, label in sorted_labels:
        sanitized = sanitized.replace(node_id, label)
    return sanitized


def _prompt_node_label(index: int, node: CanvasNode) -> str:
    node_type = NODE_TYPE_DISPLAY_EN.get(node.type, node.type.title())
    return f"{node_type} {index}"


def _chat_node_label(index: int, node: CanvasNode, language: str) -> str:
    if language == "en":
        return _prompt_node_label(index, node)
    node_type = NODE_TYPE_DISPLAY_KO.get(node.type, node.type)
    return f"{index}\ubc88 {node_type}"


def _node_display_number(fallback_index: int, node: CanvasNode) -> int:
    return node.display_number or fallback_index


def _connected_node_ids(graph: CanvasGraph, node_id: str) -> list[str]:
    connected: set[str] = set()
    for edge in graph.edges:
        if edge.source == node_id:
            connected.add(edge.target)
        if edge.target == node_id:
            connected.add(edge.source)
    return sorted(connected)


def _duplicates(values: list[str]) -> list[str]:
    seen: set[str] = set()
    duplicates: set[str] = set()
    for value in values:
        if value in seen:
            duplicates.add(value)
        seen.add(value)
    return sorted(duplicates)


def _raise_graph_error(
    code: str,
    message: str,
    details: dict[str, object],
) -> None:
    raise HTTPException(
        status_code=400,
        detail={
            "code": code,
            "message": message,
            "details": details,
        },
    )
