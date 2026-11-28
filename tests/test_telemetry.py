"""Tests for lifespan, telemetry DI, streaming body guard, retry, and static hygiene."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path

import pytest
from fastapi import FastAPI, Request
from fastapi.testclient import TestClient

from src.app import create_app
from src.lib.retry import retry_sync
from src.middleware.body_limit import BodySizeLimitMiddleware
from src.middleware.request_context import TelemetryStore

ROOT = Path(__file__).resolve().parent.parent


def test_lifespan_request_id_metrics_and_strict_headers(tmp_path: Path) -> None:
    with TestClient(create_app(db_path=str(tmp_path / "metrics.db"))) as client:
        res = client.get("/api/health", headers={"X-Request-ID": "trace-abc-123"})
        assert res.status_code == 200
        assert res.headers["X-Request-ID"] == "trace-abc-123"
        assert "app;dur=" in res.headers["Server-Timing"]
        assert "max-age=63072000" in res.headers["Strict-Transport-Security"]
        assert "geolocation=()" in res.headers["Permissions-Policy"]

        m = client.get("/api/metrics")
        assert m.status_code == 200
        body = m.json()
        assert body["total_requests"] >= 1
        assert body["total_errors"] == 0


def test_telemetry_store_records_server_errors() -> None:
    store = TelemetryStore()
    assert store.snapshot().avg_latency_ms == 0.0
    store.record(500, 12.5)
    snap = store.snapshot()
    assert snap.total_requests == 1
    assert snap.total_errors == 1
    assert snap.avg_latency_ms == 12.5


def test_streaming_body_limit_blocks_without_content_length() -> None:
    mini = FastAPI()

    @mini.post("/echo")
    async def echo(request: Request) -> dict[str, int]:
        return {"size": len(await request.body())}

    mini.add_middleware(BodySizeLimitMiddleware, max_bytes=16)

    def chunks() -> Iterator[bytes]:
        yield b"0123456789"
        yield b"0123456789"

    with TestClient(mini) as client:
        res = client.post("/echo", content=chunks())
        assert res.status_code == 413


def test_retry_sync_recovers_and_exhausts() -> None:
    calls = {"n": 0}
    sleeps: list[float] = []

    def flaky() -> str:
        calls["n"] += 1
        if calls["n"] < 2:
            raise TimeoutError("transient")
        return "ok"

    assert retry_sync(flaky, attempts=3, base_delay=0.1, sleep_fn=sleeps.append) == "ok"
    assert sleeps == [0.1]

    def always_fail() -> str:
        raise ValueError("bad")

    with pytest.raises(RuntimeError, match="Retry exhausted"):
        retry_sync(always_fail, attempts=2, sleep_fn=sleeps.append)


def test_static_security_and_a11y_hygiene() -> None:
    for js_file in (ROOT / "static" / "js").glob("*.js"):
        code = js_file.read_text(encoding="utf-8")
        assert "eval(" not in code
        assert "innerHTML" not in code
    dockerfile = (ROOT / "Dockerfile").read_text(encoding="utf-8")
    assert "USER appuser" in dockerfile
    html = (ROOT / "static" / "index.html").read_text(encoding="utf-8")
    assert 'role="img"' in html
