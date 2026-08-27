from uuid import uuid4

from fastapi import HTTPException

from app.api.schemas import (
    AutoActionRequest,
    AutoActionResponse,
    DebugInfo,
)
from app.services import event_logger
from app.services.functions.scamper import run_scamper
from app.services.functions.clustering import run_clustering
from app.services.functions.blind_spot_check import run_blind_spot_check
from app.services.functions.challenger import run_challenger


_FUNCTION_RUNNERS = {
    "scamper": run_scamper,
    "clustering": run_clustering,
    "blind_spot_check": run_blind_spot_check,
    "challenger": run_challenger,
}


async def dispatch_auto_action(
    session_id: str,
    payload: AutoActionRequest,
) -> AutoActionResponse:
    if not event_logger.session_exists(session_id):
        raise HTTPException(
            status_code=404,
            detail={
                "code": "SESSION_NOT_FOUND",
                "message": "Session log does not exist.",
                "details": {"session_id": session_id},
            },
        )

    message_id = f"msg_{uuid4().hex[:12]}"
    await event_logger.append_event(
        session_id,
        "auto_action_triggered",
        payload={
            "message_id": message_id,
            "mode": payload.mode,
            "function": payload.function,
            "trigger": payload.trigger,
        },
    )

    runner = _FUNCTION_RUNNERS[payload.function]
    assistant, debug = await runner(payload)

    response = AutoActionResponse(
        message_id=message_id,
        assistant=assistant,
        used_function=payload.function,
        trigger_handled=True,
        debug=debug,
    )

    await event_logger.append_event(
        session_id,
        "assistant_response_received",
        payload={
            "message_id": message_id,
            "mode": payload.mode,
            "assistant": assistant,
            "source": "auto_actions",
            "used_function": payload.function,
        },
    )

    return response
