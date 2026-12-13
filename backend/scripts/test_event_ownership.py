
from datetime import datetime, timedelta, timezone

from backend.app.database.models import ProcessedEvent
from backend.app.database.session import SessionLocal
from backend.app.schemas.events import EventEnvelope
from backend.app.services.event_processing import (
    claim_event,
    update_event_status,
)


event = EventEnvelope(
    event_type="loan.application.created",
    payload={"loan_id": "LOAN-OWNERSHIP-TEST-001"},
)

first_claim = claim_event(event)
assert first_claim.status == "claimed"

# Simulate the first worker's lease expiring.
db = SessionLocal()
try:
    record = db.get(ProcessedEvent, event.event_id)
    record.updated_at = datetime.now(timezone.utc) - timedelta(minutes=11)
    db.commit()
finally:
    db.close()

# A second worker should now reclaim the event.
second_claim = claim_event(event)
assert second_claim.status == "claimed"
assert second_claim.processing_token != first_claim.processing_token

# The first worker must no longer be able to update it.
try:
    update_event_status(
        event.event_id,
        first_claim.processing_token,
        "completed",
    )
    raise AssertionError("Stale worker was incorrectly allowed to update.")
except RuntimeError as exc:
    assert "ownership lost" in str(exc).lower()
    print("Stale worker rejected: PASS")

# The current owner should still be able to complete it.
update_event_status(
    event.event_id,
    second_claim.processing_token,
    "completed",
)

print("Current worker update: PASS")
print("Ownership fencing: PASS")
