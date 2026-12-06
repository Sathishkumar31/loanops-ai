
from typing import Any, Literal
from pydantic import BaseModel, Field

class LoanApplicationRequest(BaseModel):
    customer_id: str = Field(min_length=1)
    requested_amount: float = Field(gt=0)
    loan_type: Literal[
        "personal",
        "home",
        "vehicle",
        "business",
    ]
    currency: Literal["INR"] = "INR"

class LoanApplicationResponse(BaseModel):
    loan_id: str
    customer_id: str
    workflow_status: str
    thread_id: str
    review_required: bool = False
    review_request: dict[str, Any] | None = None

class HumanReviewDecisionRequest(BaseModel):
    decision: Literal[
        "resolve_and_continue",
        "reject",
    ]
    reason: str = Field(min_length=5, max_length=1000)


class HumanReviewDecisionResponse(BaseModel):
    loan_id: str
    workflow_status: str
    review_required: bool = False
    review_request: dict[str, Any] | None = None
    human_review_result: dict[str, Any] | None = None