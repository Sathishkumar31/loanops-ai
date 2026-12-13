
from typing import Literal
from uuid import UUID

from fastapi import APIRouter, HTTPException, Query

from backend.app.schemas.exceptions import (
    ExceptionResolveRequest,
    ExceptionListResponse,
)
from backend.app.services.exception_service import (
    list_exceptions,
    resolve_exception,
)
from backend.app.services.investigation_persistence import (
    get_investigations_by_loan,
)

router = APIRouter(
    prefix="/api/v1",
    tags=["Investigations & Exceptions"],
)


@router.get("/loans/{loan_id}/investigations")
def get_loan_investigations(loan_id: str):
    records = get_investigations_by_loan(loan_id)

    if not records:
        raise HTTPException(
            status_code=404,
            detail="No investigation records found for this loan",
        )

    return {
        "loan_id": loan_id,
        "total_cases": len(records),
        "investigations": records,
    }


@router.get(
    "/exceptions",
    response_model=ExceptionListResponse,
)
def get_exceptions(
    status: Literal["open", "investigating", "resolved"] | None = Query(
        default=None
    ),
    severity: Literal["low", "medium", "high", "critical"] | None = Query(
        default=None
    ),
):
    records = list_exceptions(
        status=status,
        severity=severity,
    )

    return {
        "total": len(records),
        "exceptions": records,
    }


@router.post("/exceptions/{exception_id}/resolve")
def resolve_exception_endpoint(
    exception_id: UUID,
    request: ExceptionResolveRequest,
):
    try:
        result = resolve_exception(
            exception_id=exception_id,
            resolution=request.resolution,
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=422,
            detail=str(exc),
        ) from exc

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Exception not found",
        )

    return result
