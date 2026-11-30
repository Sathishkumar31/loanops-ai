from backend.app.database.session import SessionLocal
from backend.app.schemas.events import EventEnvelope
from backend.app.services.idempotency import register_event


def main():
    db = SessionLocal()

    try:
        event = EventEnvelope(
            event_type="loan.application.created",
            payload={"loan_id": "LOAN-IDEMPOTENCY-001"},
        )

        first_attempt = register_event(db, event)
        second_attempt = register_event(db, event)

        print("First attempt:", first_attempt)
        print("Second attempt:", second_attempt)

        assert first_attempt is True
        assert second_attempt is False

        print("IDEMPOTENCY TEST PASSED")

    finally:
        db.close()


if __name__ == "__main__":
    main()