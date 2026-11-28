"""Tests for SQLitePlanRepository persistence, /api/history route, and bounds validation."""

from __future__ import annotations

from pathlib import Path

from fastapi.testclient import TestClient

from src.app import create_app
from src.repositories.plan_repo import SQLitePlanRepository


def test_sqlite_repo_in_memory_and_file_persistence(tmp_path: Path) -> None:
    mem_repo = SQLitePlanRepository(":memory:")
    row_id = mem_repo.save_audit(
        city="delhi",
        micro_zone="traffic_corridor",
        language="en",
        source="offline_fallback",
        guard_flagged=False,
    )
    assert row_id == 1
    assert len(mem_repo.list_recent(limit=5)) == 1
    mem_repo.close()

    db_file = tmp_path / "nested" / "audit.db"
    file_repo = SQLitePlanRepository(str(db_file))
    file_repo.save_audit(
        city="kolkata",
        micro_zone="residential",
        language="hi",
        source="offline_fallback",
        guard_flagged=True,
    )
    items = file_repo.list_recent(limit=5)
    assert len(items) == 1
    assert items[0].city == "kolkata"
    assert items[0].guard_flagged is True
    file_repo.close()
    assert db_file.exists()


def test_action_plan_persists_to_history_and_validates_limit(tmp_path: Path) -> None:
    app = create_app(db_path=str(tmp_path / "app.db"))
    with TestClient(app) as client:
        plan_res = client.post(
            "/api/action-plan",
            json={"city": "mumbai", "language": "en", "custom_note": "morning walk"},
        )
        assert plan_res.status_code == 200

        hist_res = client.get("/api/history?limit=5")
        assert hist_res.status_code == 200
        body = hist_res.json()
        assert body["count"] == 1
        assert body["items"][0]["city"] == "mumbai"

        assert client.get("/api/history?limit=999").status_code == 422
        assert client.get("/api/history?limit=0").status_code == 422
