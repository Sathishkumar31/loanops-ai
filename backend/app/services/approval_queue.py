
from sqlalchemy import select, update, func
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy import select

from backend.app.database.models import PendingApproval
from backend.app.database.session import SessionLocal


def create_pending_approval(
    loan_id: str,
    customer_id: str,
    thread_id: str,
    review_stage: str,
    review_payload: dict,
) -> dict:
    db = SessionLocal()

    try:
        statement = (
            insert(PendingApproval)
            .values(
                loan_id=loan_id,
                customer_id=customer_id,
                thread_id=thread_id,
                review_stage=review_stage,
                review_payload=review_payload,
                status="pending",
            )
            .on_conflict_do_nothing(
                constraint="uq_pending_approval_thread_stage"
            )
            .returning(PendingApproval.approval_id)
        )

        approval_id = db.execute(statement).scalar_one_or_none()

        if approval_id is None:
            existing = db.execute(
                select(PendingApproval).where(
                    PendingApproval.thread_id == thread_id,
                    PendingApproval.review_stage == review_stage,
                )
            ).scalar_one()

            if existing.status != "pending":
                raise ValueError(
                    "This review stage already has a resolved approval"
                )

            db.commit()

            return {
                "approval_id": str(existing.approval_id),
                "status": "already_pending",
            }

        db.commit()

        return {
            "approval_id": str(approval_id),
            "status": "pending",
        }

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


def resolve_pending_approval(
    thread_id: str,
    review_stage: str,
) -> dict:
    db = SessionLocal()

    try:
        statement = (
            update(PendingApproval)
            .where(
                PendingApproval.thread_id == thread_id,
                PendingApproval.review_stage == review_stage,
                PendingApproval.status == "pending",
            )
            .values(
                status="resolved",
                resolved_at=func.now(),
            )
            .returning(PendingApproval.approval_id)
        )

        approval_id = db.execute(statement).scalar_one_or_none()

        if approval_id is not None:
            db.commit()
            return {
                "approval_id": str(approval_id),
                "status": "resolved",
            }

        existing = db.execute(
            select(PendingApproval).where(
                PendingApproval.thread_id == thread_id,
                PendingApproval.review_stage == review_stage,
            )
        ).scalar_one_or_none()

        if existing is None:
            raise ValueError("Pending approval record not found")

        if existing.status == "resolved":
            db.commit()
            return {
                "approval_id": str(existing.approval_id),
                "status": "already_resolved",
            }

        raise ValueError("Unable to resolve approval")

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


def get_pending_approvals() -> list[dict]:
    db = SessionLocal()

    try:
        records = db.execute(
            select(PendingApproval)
            .where(PendingApproval.status == "pending")
            .order_by(PendingApproval.created_at.desc())
        ).scalars().all()

        return [
            {
                "approval_id": str(record.approval_id),
                "loan_id": record.loan_id,
                "customer_id": record.customer_id,
                "thread_id": record.thread_id,
                "review_stage": record.review_stage,
                "review_payload": record.review_payload,
                "status": record.status,
                "created_at": record.created_at.isoformat(),
            }
            for record in records
        ]

    finally:
        db.close()
