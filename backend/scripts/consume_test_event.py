import asyncio

from backend.app.events.consumer import KafkaEventConsumer

async def main():
    consumer = KafkaEventConsumer(
        topic="loan.applications",
        group_id="loanops-verification-consumer",
    )

    try:
        await consumer.start()

        print("Waiting for a Kafka event...")

        result = await asyncio.wait_for(
            consumer.consume_one(),
            timeout=30,
        )

        print("\nEvent received successfully:")
        print(result)

    except asyncio.TimeoutError:
        print("No event received within 30 seconds.")

    finally:
        await consumer.stop()

if __name__ == "__main__":
    asyncio.run(main())