
from uuid import uuid4

from fastapi import APIRouter, HTTPException
from langgraph.checkpoint.postgres import PostgresSaver
from backend.app.services.loan_query import get_review_history
from backend.app.core.config import settings
from backend.app.graph.workflow import build_loan_workflow
from backend.app.schemas.loans import (
    LoanApplicationRequest,
    LoanApplicationResponse,
)

from langgraph.types import Command
from backend.app.services.loan_query import get_loan_workflow_state

from backend.app.schemas.loans import (
    HumanReviewDecisionRequest,
    HumanReviewDecisionResponse,
)
from backend.app.services.approval_queue import (
    create_pending_approval,
    resolve_pending_approval,
)
from backend.app.services.approval_queue import (
    create_pending_approval,
    resolve_pending_approval,
    get_pending_approvals,
)

router = APIRouter(
    prefix="/api/v1/loans",
    tags=["Loans"],
)


@router.post(
    "",
    response_model=LoanApplicationResponse,
    status_code=201,
)
def submit_loan(
    application: LoanApplicationRequest,
):
    loan_id = f"LOAN-{uuid4().hex[:8].upper()}"
    thread_id = loan_id

    application_data = {
        "loan_id": loan_id,
        "customer_id": application.customer_id,
        "requested_amount": application.requested_amount,
        "loan_type": application.loan_type,
        "currency": application.currency,
    }

    config = {
        "configurable": {
            "thread_id": thread_id,
        }
    }

    try:
        with PostgresSaver.from_conn_string(
            settings.LANGGRAPH_DATABASE_URL
        ) as checkpointer:

            checkpointer.setup()

            workflow = build_loan_workflow(
                checkpointer=checkpointer
            )

            result = workflow.invoke(
                {
                    "loan_id": loan_id,
                    "customer_id": application.customer_id,
                    "application_data": application_data,
                    "workflow_status": "started",
                },
                config=config,
            )

        interrupts = result.get("__interrupt__", [])
        review_request = (
            interrupts[0].value if interrupts else None
        )

        if review_request:
            create_pending_approval(
                loan_id=loan_id,
                customer_id=application.customer_id,
                thread_id=thread_id,
                review_stage=review_request["review_required_at"],
                review_payload=review_request,
            )

        return LoanApplicationResponse(
            loan_id=loan_id,
            customer_id=application.customer_id,
            workflow_status=(
                "waiting_for_human_review"
                if review_request
                else result.get("workflow_status", "unknown")
            ),
            thread_id=thread_id,
            review_required=review_request is not None,
            review_request=review_request,
        )

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Loan workflow execution failed: {str(exc)}",
        ) from exc


@router.post(
    "/{loan_id}/review",
    response_model=HumanReviewDecisionResponse,
)
def submit_human_review(
    loan_id: str,
    review: HumanReviewDecisionRequest,
):
    thread_id = loan_id

    config = {
        "configurable": {
            "thread_id": thread_id,
        }
    }

    try:
        with PostgresSaver.from_conn_string(
            settings.LANGGRAPH_DATABASE_URL
        ) as checkpointer:

            workflow = build_loan_workflow(
                checkpointer=checkpointer
            )

            # Confirm that this workflow exists.
            snapshot = workflow.get_state(config)

            if not snapshot.values:
                raise HTTPException(
                    status_code=404,
                    detail="Loan workflow not found",
                )

            # Only allow decisions when human review is pending.
            if "human_review" not in snapshot.next:
                raise HTTPException(
                    status_code=409,
                    detail="This loan is not waiting for human review",
                )

            result = workflow.invoke(
                Command(
                    resume={
                        "decision": review.decision,
                        "reason": review.reason,
                    }
                ),
                config=config,
            )

        interrupts = result.get("__interrupt__", [])
        review_request = (
            interrupts[0].value if interrupts else None
        )
        human_result = result.get("human_review_result")

        if human_result:
            resolve_pending_approval(
                thread_id=thread_id,
                review_stage=human_result["reviewed_at_step"],
            )
        return HumanReviewDecisionResponse(
            loan_id=loan_id,
            workflow_status=result.get(
                "workflow_status", "unknown"
            ),
            review_required=review_request is not None,
            review_request=review_request,
            human_review_result=result.get(
                "human_review_result"
            ),
        )

    except HTTPException:
        raise

    except Exception as exc:
        # Do not expose internal exception details to API clients.
        raise HTTPException(
            status_code=500,
            detail="Unable to process human review decision",
        ) from exc


@router.get("/{loan_id}/audit")
def get_loan_audit(loan_id: str):
    records = get_review_history(loan_id)

    if not records:
        raise HTTPException(
            status_code=404,
            detail="No audit records found for this loan",
        )

    return {
        "loan_id": loan_id,
        "total_records": len(records),
        "audit_history": records,
    }

@router.get("/approvals")
def list_pending_approvals():
    records = get_pending_approvals()

    return {
        "total_pending": len(records),
        "approvals": records,
    }

@router.get("/{loan_id}")
def get_loan(loan_id: str):
    result = get_loan_workflow_state(loan_id)

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Loan workflow not found",
        )

    return result
