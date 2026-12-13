
from uuid import UUID

from sqlalchemy import select, update, func

from backend.app.database.models import (
    ExceptionRecord,
    InvestigationCase,
)
from backend.app.database.session import SessionLocal


def list_exceptions(
    status: str | None = None,
    severity: str | None = None,
) -> list[dict]:
    db = SessionLocal()

    try:
        query = select(ExceptionRecord).order_by(
            ExceptionRecord.created_at.desc()
        )

        if status:
            query = query.where(ExceptionRecord.status == status)

        if severity:
            query = query.where(ExceptionRecord.severity == severity)

        records = db.execute(query).scalars().all()

        return [
            {
                "exception_id": str(record.exception_id),
                "loan_id": record.loan_id,
                "case_id": (
                    str(record.case_id)
                    if record.case_id else None
                ),
                "exception_type": record.exception_type,
                "severity": record.severity,
                "status": record.status,
                "description": record.description,
                "resolution": record.resolution,
            }
            for record in records
        ]

    finally:
        db.close()


def resolve_exception(
    exception_id: UUID,
    resolution: str,
) -> dict | None:
    if not resolution or len(resolution.strip()) < 5:
        raise ValueError("A resolution of at least 5 characters is required")

    db = SessionLocal()

    try:
        record = db.execute(
            select(ExceptionRecord)
            .where(ExceptionRecord.exception_id == exception_id)
            .with_for_update()
        ).scalar_one_or_none()

        if record is None:
            return None

        if record.status == "resolved":
            return {
                "exception_id": str(record.exception_id),
                "loan_id": record.loan_id,
                "case_id": (
                    str(record.case_id)
                    if record.case_id else None
                ),
                "status": record.status,
                "resolution": record.resolution,
                "already_resolved": True,
            }

        record.status = "resolved"
        record.resolution = resolution.strip()
        record.resolved_at = func.now()

        # Flush the exception update before checking unresolved exceptions.
        db.flush()

        if record.case_id:
            remaining = db.execute(
                select(func.count())
                .select_from(ExceptionRecord)
                .where(
                    ExceptionRecord.case_id == record.case_id,
                    ExceptionRecord.status != "resolved",
                )
            ).scalar_one()

            if remaining == 0:
                db.execute(
                    update(InvestigationCase)
                    .where(
                        InvestigationCase.case_id == record.case_id
                    )
                    .values(
                        status="resolved",
                        updated_at=func.now(),
                    )
                )

        db.commit()

        return {
            "exception_id": str(record.exception_id),
            "loan_id": record.loan_id,
            "case_id": (
                str(record.case_id)
                if record.case_id else None
            ),
            "status": record.status,
            "resolution": record.resolution,
            "already_resolved": False,
        }

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()
