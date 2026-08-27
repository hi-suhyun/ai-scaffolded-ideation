from app.api.schemas import AssistantPayload, AutoActionRequest, DebugInfo
from app.services.functions.common import run_function


async def run_blind_spot_check(payload: AutoActionRequest) -> tuple[AssistantPayload, DebugInfo]:
    return await run_function("blind_spot_check.md", payload)
