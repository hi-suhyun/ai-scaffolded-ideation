from app.api.schemas import AssistantPayload, AutoActionRequest, DebugInfo
from app.services.functions.common import run_function


async def run_challenger(payload: AutoActionRequest) -> tuple[AssistantPayload, DebugInfo]:
    return await run_function("challenger.md", payload)
