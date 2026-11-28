"""Repository interface and thread-safe SQLite persistence for anonymized plan audits."""

from __future__ import annotations

import sqlite3
import threading
from datetime import UTC, datetime
from pathlib import Path
from typing import Protocol

from src.domain.responses import PlanHistoryItem

_INIT_SQL = """
CREATE TABLE IF NOT EXISTS plan_audit (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    city TEXT NOT NULL,
    micro_zone TEXT NOT NULL,
    language TEXT NOT NULL,
    source TEXT NOT NULL,
    guard_flagged INTEGER NOT NULL,
    created_at TEXT NOT NULL
)
"""

_INSERT_SQL = """
INSERT INTO plan_audit (city, micro_zone, language, source, guard_flagged, created_at)
VALUES (?, ?, ?, ?, ?, ?)
"""

_SELECT_SQL = """
SELECT id, city, micro_zone, language, source, guard_flagged, created_at
FROM plan_audit
ORDER BY id DESC
LIMIT ?
"""


class PlanRepository(Protocol):  # pragma: no cover
    """Persistence contract for anonymized action-plan audit entries."""

    def save_audit(
        self,
        *,
        city: str,
        micro_zone: str,
        language: str,
        source: str,
        guard_flagged: bool,
    ) -> int: ...

    def list_recent(self, limit: int = 10) -> list[PlanHistoryItem]: ...

    def close(self) -> None: ...


class SQLitePlanRepository:
    """Thread-safe SQLite repository using strictly parameterized queries."""

    def __init__(self, db_path: str = ":memory:") -> None:
        if db_path != ":memory:":
            Path(db_path).parent.mkdir(parents=True, exist_ok=True)
        self._lock = threading.Lock()
        self._conn = sqlite3.connect(db_path, check_same_thread=False)
        with self._lock, self._conn:
            self._conn.execute(_INIT_SQL)

    def save_audit(
        self,
        *,
        city: str,
        micro_zone: str,
        language: str,
        source: str,
        guard_flagged: bool,
    ) -> int:
        """Persist an anonymized audit record and return its row id."""
        ts = datetime.now(UTC).isoformat(timespec="seconds")
        with self._lock, self._conn:
            cur = self._conn.execute(
                _INSERT_SQL,
                (city, micro_zone, language, source, int(guard_flagged), ts),
            )
            return int(cur.lastrowid or 0)

    def list_recent(self, limit: int = 10) -> list[PlanHistoryItem]:
        """Return the most recent audit entries up to limit."""
        with self._lock:
            rows = self._conn.execute(_SELECT_SQL, (limit,)).fetchall()
        return [
            PlanHistoryItem(
                id=int(r[0]),
                city=str(r[1]),
                micro_zone=str(r[2]),
                language=str(r[3]),
                source=str(r[4]),
                guard_flagged=bool(r[5]),
                created_at=str(r[6]),
            )
            for r in rows
        ]

    def close(self) -> None:
        """Close the underlying SQLite connection safely."""
        with self._lock:
            self._conn.close()
