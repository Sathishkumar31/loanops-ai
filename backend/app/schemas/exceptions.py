
from typing import Literal

from pydantic import BaseModel, Field


class ExceptionResolveRequest(BaseModel):
    resolution: str = Field(
        min_length=5,
        max_length=1000,
    )


class ExceptionResponse(BaseModel):
    exception_id: str
    loan_id: str
    case_id: str | None
    exception_type: str
    severity: str
    status: Literal["open", "investigating", "resolved"]
    description: str
    resolution: str | None = None


class ExceptionListResponse(BaseModel):
    total: int
    exceptions: list[ExceptionResponse]
