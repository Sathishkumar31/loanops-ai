from aiokafka.admin import AIOKafkaAdminClient, NewTopic

from backend.app.core.config import settings
from backend.app.events.topics import TOPIC_NAMES


async def create_topics() -> list[str]:
    admin = AIOKafkaAdminClient(
        bootstrap_servers=settings.KAFKA_BOOTSTRAP_SERVERS
    )

    try:
        await admin.start()

        existing_topics = await admin.list_topics()

        new_topics = [
            NewTopic(
                name=topic,
                num_partitions=3,
                replication_factor=1,
            )
            for topic in TOPIC_NAMES
            if topic not in existing_topics
        ]

        if new_topics:
            await admin.create_topics(new_topics)

        return sorted(await admin.list_topics())

    finally:
        await admin.close()