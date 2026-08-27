from typing import Any

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.api.routes import router
from app.api.schemas import ApiErrorDetail, ApiErrorResponse
from app.core.config import settings

app = FastAPI(title="AI Scaffolded Ideation API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=list(settings.frontend_origins),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok"}


app.include_router(router, prefix="/api")


@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(
    _request: Request,
    exc: StarletteHTTPException,
) -> JSONResponse:
    code, message, details = _extract_http_error(exc)
    return _error_response(
        status_code=exc.status_code,
        code=code,
        message=message,
        details=details,
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    _request: Request,
    exc: RequestValidationError,
) -> JSONResponse:
    return _error_response(
        status_code=422,
        code="REQUEST_VALIDATION_FAILED",
        message="Request validation failed.",
        details={
            "errors": [_serialize_validation_error(error) for error in exc.errors()],
        },
    )


def _extract_http_error(
    exc: StarletteHTTPException,
) -> tuple[str, str, dict[str, Any]]:
    if isinstance(exc.detail, dict):
        return (
            str(exc.detail.get("code") or _default_error_code(exc.status_code)),
            str(exc.detail.get("message") or "Request failed."),
            _safe_error_details(exc.detail.get("details")),
        )

    return (
        _default_error_code(exc.status_code),
        str(exc.detail or "Request failed."),
        {},
    )


def _safe_error_details(value: object) -> dict[str, Any]:
    if isinstance(value, dict):
        return value
    return {}


def _serialize_validation_error(error: dict[str, Any]) -> dict[str, Any]:
    return {
        "loc": list(error.get("loc", [])),
        "msg": str(error.get("msg", "")),
        "type": str(error.get("type", "")),
    }


def _default_error_code(status_code: int) -> str:
    if status_code == 404:
        return "NOT_FOUND"
    if status_code == 400:
        return "BAD_REQUEST"
    return "REQUEST_FAILED"


def _error_response(
    *,
    status_code: int,
    code: str,
    message: str,
    details: dict[str, Any],
) -> JSONResponse:
    payload = ApiErrorResponse(
        error=ApiErrorDetail(
            code=code,
            message=message,
            details=details,
        )
    )
    return JSONResponse(
        status_code=status_code,
        content=payload.model_dump(mode="json", by_alias=True),
    )
