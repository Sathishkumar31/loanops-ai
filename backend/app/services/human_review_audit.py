
from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert

from backend.app.database.models import HumanReviewRecord
from backend.app.database.session import SessionLocal


def record_human_review(
    loan_id: str,
    thread_id: str,
    review_stage: str,
    decision: str,
    reason: str,
) -> dict:
    """
    Persist one human decision per workflow thread and review stage.

    Repeated identical submissions are idempotent.
    Conflicting decisions for the same stage are rejected.
    """

    db = SessionLocal()

    try:
        statement = (
            insert(HumanReviewRecord)
            .values(
                loan_id=loan_id,
                thread_id=thread_id,
                review_stage=review_stage,
                decision=decision,
                reason=reason,
            )
            .on_conflict_do_nothing(
                constraint="uq_human_review_thread_stage"
            )
            .returning(HumanReviewRecord.review_id)
        )

        review_id = db.execute(statement).scalar_one_or_none()

        if review_id is not None:
            db.commit()
            return {
                "review_id": str(review_id),
                "status": "recorded",
                "decision": decision,
            }

        # A record already exists for this workflow stage.
        existing = db.execute(
            select(HumanReviewRecord).where(
                HumanReviewRecord.thread_id == thread_id,
                HumanReviewRecord.review_stage == review_stage,
            )
        ).scalar_one()

        if (
            existing.decision != decision
            or existing.reason != reason
            or existing.loan_id != loan_id
        ):
            raise ValueError(
                "A conflicting human review already exists "
                "for this workflow stage"
            )

        db.commit()

        return {
            "review_id": str(existing.review_id),
            "status": "already_recorded",
            "decision": existing.decision,
        }

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()
