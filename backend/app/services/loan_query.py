
from sqlalchemy import select

from backend.app.database.models import HumanReviewRecord
from backend.app.database.session import SessionLocal
from langgraph.checkpoint.postgres import PostgresSaver

from backend.app.core.config import settings
from backend.app.graph.workflow import build_loan_workflow

def get_loan_workflow_state(loan_id: str) -> dict:
    config = {
        "configurable": {
            "thread_id": loan_id,
        }
    }

    with PostgresSaver.from_conn_string(
        settings.LANGGRAPH_DATABASE_URL
    ) as checkpointer:

        workflow = build_loan_workflow(
            checkpointer=checkpointer
        )

        snapshot = workflow.get_state(config)

        if not snapshot.values:
            return None

        state = snapshot.values

        return {
            "loan_id": loan_id,
            "customer_id": state.get("customer_id"),
            "workflow_status": state.get("workflow_status"),
            "current_step": state.get("current_step"),
            "next_action": state.get("next_action"),
            "kyc_result": state.get("kyc_result"),
            "income_result": state.get("income_result"),
            "human_review_result": state.get("human_review_result"),
            "waiting_for_review": "human_review" in snapshot.next,
        }

def get_review_history(loan_id: str) -> list[dict]:
    db = SessionLocal()

    try:
        records = db.execute(
            select(HumanReviewRecord)
            .where(HumanReviewRecord.loan_id == loan_id)
            .order_by(HumanReviewRecord.reviewed_at.desc())
        ).scalars().all()

        return [
            {
                "review_id": str(record.review_id),
                "loan_id": record.loan_id,
                "thread_id": record.thread_id,
                "review_stage": record.review_stage,
                "decision": record.decision,
                "reason": record.reason,
                "reviewed_at": record.reviewed_at.isoformat(),
            }
            for record in records
        ]

    finally:
        db.close()
