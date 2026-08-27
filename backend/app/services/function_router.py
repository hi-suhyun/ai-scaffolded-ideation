from app.api.schemas import AutoActionRequest, AutoActionResponse
from app.services.function_dispatcher import dispatch_auto_action


async def run_auto_action(
    session_id: str,
    payload: AutoActionRequest,
) -> AutoActionResponse:
    return await dispatch_auto_action(session_id, payload)
