from fastapi import APIRouter

from app.api.schemas import (
    AutoActionRequest,
    AutoActionResponse,
    CreateSessionRequest,
    CreateSessionResponse,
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
from app.services import sessions as session_service
from app.services.function_dispatcher import dispatch_auto_action

router = APIRouter()


@router.post("/sessions", response_model=CreateSessionResponse)
async def start_session(payload: CreateSessionRequest) -> CreateSessionResponse:
    return await session_service.create_session(payload)


@router.post("/sessions/{session_id}/messages", response_model=MessageResponse)
async def send_session_message(
    session_id: str,
    payload: MessageRequest,
) -> MessageResponse:
    return await session_service.send_message(session_id, payload)


@router.post("/sessions/{session_id}/auto-actions", response_model=AutoActionResponse)
async def run_session_auto_action(
    session_id: str,
    payload: AutoActionRequest,
) -> AutoActionResponse:
    return await dispatch_auto_action(session_id, payload)


@router.post(
    "/sessions/{session_id}/mode-switch-reflection",
    response_model=ModeSwitchReflectionResponse,
)
async def create_mode_switch_reflection(
    session_id: str,
    payload: ModeSwitchReflectionRequest,
) -> ModeSwitchReflectionResponse:
    return await session_service.create_mode_switch_reflection(session_id, payload)


@router.post("/sessions/{session_id}/finish", response_model=FinishSessionResponse)
async def finish_session(
    session_id: str,
    payload: FinishSessionRequest,
) -> FinishSessionResponse:
    return await session_service.finish_session(session_id, payload)


@router.post("/sessions/{session_id}/events", response_model=SessionEventResponse)
async def log_session_event(
    session_id: str,
    payload: SessionEventRequest,
) -> SessionEventResponse:
    return await session_service.log_client_event(session_id, payload)


@router.get("/sessions/{session_id}/events", response_model=SessionEventsResponse)
async def get_session_events(session_id: str) -> SessionEventsResponse:
    return await session_service.get_events(session_id)
