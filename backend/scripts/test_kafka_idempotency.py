import asyncio

from backend.app.database.session import SessionLocal
from backend.app.events.consumer import KafkaEventConsumer


async def consume_with_group(group_id: str):
    consumer = KafkaEventConsumer(
        topic="loan.applications",
        group_id=group_id,
    )

    db = SessionLocal()

    try:
        await consumer.start()

        result = await asyncio.wait_for(
            consumer.consume_one(db),
            timeout=30,
        )

        print(f"\nConsumer group: {group_id}")
        print(result)

        return result

    finally:
        await consumer.stop()
        db.close()


async def main():
    first = await consume_with_group(
        "loanops-idempotency-check-1"
    )

    second = await consume_with_group(
        "loanops-idempotency-check-2"
    )

    assert first["event_id"] == second["event_id"]
    assert first["is_new_event"] is True
    assert second["is_new_event"] is False

    print("\nKAFKA IDEMPOTENCY INTEGRATION TEST PASSED")


if __name__ == "__main__":
    asyncio.run(main())