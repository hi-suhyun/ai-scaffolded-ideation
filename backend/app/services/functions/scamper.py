from app.api.schemas import AssistantPayload, AutoActionRequest, DebugInfo
from app.services import graph as graph_service
from app.services.functions.common import run_function


async def run_scamper(payload: AutoActionRequest) -> tuple[AssistantPayload, DebugInfo]:
    return await run_function(
        "scamper.md",
        payload,
        extra_context={
            "graph_json": graph_service.build_display_labeled_graph_context(payload.graph),
        },
    )
