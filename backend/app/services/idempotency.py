from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from backend.app.database.models import ProcessedEvent
from backend.app.schemas.events import EventEnvelope


def register_event(
    db: Session,
    event: EventEnvelope,
) -> bool:
    statement = (
        insert(ProcessedEvent)
        .values(
            event_id=event.event_id,
            event_type=event.event_type,
        )
        .on_conflict_do_nothing(
            index_elements=["event_id"]
        )
        .returning(ProcessedEvent.event_id)
    )

    try:
        result = db.execute(statement)
        inserted_id = result.scalar_one_or_none()
        db.commit()

        return inserted_id is not None

    except Exception:
        db.rollback()
        raise