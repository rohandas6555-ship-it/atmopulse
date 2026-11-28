"""Anonymized action-plan audit history endpoint."""

from __future__ import annotations

from typing import Annotated, cast

from fastapi import APIRouter, Depends, Query, Request

from src.domain.responses import HistoryResponse
from src.repositories.plan_repo import PlanRepository

router = APIRouter(prefix="/api", tags=["history"])


def get_plan_repo(request: Request) -> PlanRepository:
    """Resolve the application-scoped PlanRepository."""
    return cast(PlanRepository, request.app.state.repo)


@router.get("/history", response_model=HistoryResponse)
def get_history(
    repo: Annotated[PlanRepository, Depends(get_plan_repo)],
    limit: Annotated[int, Query(ge=1, le=50)] = 10,
) -> HistoryResponse:
    """Return recent anonymized action-plan generation records."""
    items = repo.list_recent(limit=limit)
    return HistoryResponse(count=len(items), items=items)
