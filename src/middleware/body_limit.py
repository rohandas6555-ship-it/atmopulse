"""Pure ASGI middleware rejecting oversized HTTP payloads (header & chunked)."""

from __future__ import annotations

from starlette.responses import JSONResponse
from starlette.types import ASGIApp, Message, Receive, Scope, Send

from src.config.limits import MAX_BODY_BYTES


class _PayloadTooLargeError(Exception):
    """Raised when streamed request body exceeds MAX_BODY_BYTES."""


class BodySizeLimitMiddleware:
    """Enforce strict request body cap for Content-Length and chunked streams."""

    def __init__(self, app: ASGIApp, max_bytes: int = MAX_BODY_BYTES) -> None:
        self._app = app
        self._max_bytes = max_bytes

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self._app(scope, receive, send)
            return

        if self._header_exceeds_limit(scope):
            await self._reject(scope, receive, send)
            return

        received = 0

        async def bounded_receive() -> Message:
            nonlocal received
            message = await receive()
            if message["type"] == "http.request":
                received += len(message.get("body", b""))
                if received > self._max_bytes:
                    raise _PayloadTooLargeError
            return message

        try:
            await self._app(scope, bounded_receive, send)
        except _PayloadTooLargeError:
            await self._reject(scope, receive, send)

    def _header_exceeds_limit(self, scope: Scope) -> bool:
        for key, value in scope.get("headers", []):
            if key.lower() == b"content-length":
                raw = value.decode("latin-1").strip()
                return raw.isdigit() and int(raw) > self._max_bytes
        return False

    @staticmethod
    async def _reject(scope: Scope, receive: Receive, send: Send) -> None:
        response = JSONResponse(
            status_code=413,
            content={"detail": "Payload too large."},
        )
        await response(scope, receive, send)
