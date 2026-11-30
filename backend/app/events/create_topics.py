import asyncio

from backend.app.events.topic_manager import create_topics


async def main():
    topics = await create_topics()

    print("Kafka topics available:")
    for topic in topics:
        print(f" - {topic}")


if __name__ == "__main__":
    asyncio.run(main())