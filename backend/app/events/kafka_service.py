from aiokafka.admin import AIOKafkaAdminClient

from backend.app.core.config import settings

async def check_kafka() -> list[str]:
    admin = AIOKafkaAdminClient(
        bootstrap_servers=settings.KAFKA_BOOTSTRAP_SERVERS
    )

    try:
        await admin.start()
        topics = await admin.list_topics()
        return sorted(topics)
    finally:
        await admin.close()