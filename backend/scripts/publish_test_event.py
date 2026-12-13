import asyncio

from backend.app.events.producer import KafkaEventProducer
from backend.app.schemas.events import EventEnvelope


async def main():
    producer = KafkaEventProducer()

    try:
        await producer.start()

        event = EventEnvelope(
            event_type="loan.application.created",
            payload={
                "loan_id": "LOAN-KAFKA-2001",
                "customer_id": "CUST-2001",
                "requested_amount": 500000,
                "currency": "INR",
                "loan_type": "personal",
            },
        )

        result = await producer.publish(
            topic="loan.applications",
            event=event,
        )

        print("Event published successfully:")
        print(result)

    finally:
        await producer.stop()


if __name__ == "__main__":
    asyncio.run(main())