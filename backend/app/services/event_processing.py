
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from uuid import UUID, uuid4

from sqlalchemy import select, update
from sqlalchemy.dialects.postgresql import insert

from backend.app.database.models import ProcessedEvent
from backend.app.database.session import SessionLocal
from backend.app.schemas.events import EventEnvelope


PROCESSING_TIMEOUT_MINUTES = 10


@dataclass
class EventClaim:
    status: str
    processing_token: UUID | None = None


def claim_event(event: EventEnvelope) -> EventClaim:
    """Claim an event, or report why it cannot currently be claimed."""
    db = SessionLocal()
    token = uuid4()
    now = datetime.now(timezone.utc)

    try:
        statement = (
            insert(ProcessedEvent)
            .values(
                event_id=event.event_id,
                event_type=event.event_type,
                loan_id=event.payload.get("loan_id"),
                status="processing",
                processing_token=token,
                updated_at=now,
            )
            .on_conflict_do_nothing(
                index_elements=["event_id"]
            )
            .returning(ProcessedEvent.event_id)
        )

        inserted_id = db.execute(statement).scalar_one_or_none()

        if inserted_id is not None:
            db.commit()
            return EventClaim("claimed", token)

        record = db.execute(
            select(ProcessedEvent)
            .where(ProcessedEvent.event_id == event.event_id)
            .with_for_update()
        ).scalar_one()

        if record.status in {"completed", "awaiting_review"}:
            status = record.status
            db.commit()
            return EventClaim(status)

        if record.status == "processing":
            stale_before = now - timedelta(
                minutes=PROCESSING_TIMEOUT_MINUTES
            )
            if record.updated_at > stale_before:
                db.commit()
                return EventClaim("busy")

        elif record.status not in {"failed", "received"}:
            raise ValueError(
                f"Unsupported event status: {record.status}"
            )

        record.status = "processing"
        record.processing_token = token
        record.error_message = None
        record.loan_id = event.payload.get("loan_id")
        record.updated_at = now

        db.commit()
        return EventClaim("claimed", token)

    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


def update_event_status(
    event_id: UUID,
    processing_token: UUID,
    status: str,
    error_message: str | None = None,
) -> None:
    """Update an event only if this worker still owns its claim."""
    allowed_statuses = {
        "awaiting_review",
        "completed",
        "failed",
    }

    if status not in allowed_statuses:
        raise ValueError(f"Invalid terminal status: {status}")

    db = SessionLocal()

    try:
        statement = (
            update(ProcessedEvent)
            .where(
                ProcessedEvent.event_id == event_id,
                ProcessedEvent.processing_token == processing_token,
                ProcessedEvent.status == "processing",
            )
            .values(
                status=status,
                error_message=error_message,
                processing_token=None,
                updated_at=datetime.now(timezone.utc),
            )
        )

        result = db.execute(statement)

        if result.rowcount != 1:
            db.rollback()
            raise RuntimeError(
                "Event ownership lost: status was not updated."
            )

        db.commit()

    except Exception:
        db.rollback()
        raise
    finally:
        db.close()
