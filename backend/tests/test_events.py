from backend.app.schemas.events import EventEnvelope


def test_event_envelope_creation():
    event = EventEnvelope(
        event_type="loan.application.created",
        payload={"loan_id": "LOAN-001"},
    )

    assert event.event_type == "loan.application.created"
    assert event.event_version == 1
    assert event.event_id is not None
    assert event.correlation_id is not None
    assert event.payload["loan_id"] == "LOAN-001"


def test_each_event_gets_unique_ids():
    event_one = EventEnvelope(
        event_type="loan.application.created",
        payload={},
    )
    event_two = EventEnvelope(
        event_type="loan.application.created",
        payload={},
    )

    assert event_one.event_id != event_two.event_id
    assert event_one.correlation_id != event_two.correlation_id