import json

from aiokafka import AIOKafkaProducer

from backend.app.core.config import settings
from backend.app.events.topics import TOPIC_NAMES
from backend.app.schemas.events import EventEnvelope

class KafkaEventProducer:
    def __init__(self):
        self.producer = AIOKafkaProducer(
            bootstrap_servers=settings.KAFKA_BOOTSTRAP_SERVERS,
            value_serializer=lambda value: json.dumps(value).encode("utf-8"),
        )

    async def start(self):
        await self.producer.start()

    async def stop(self):
        await self.producer.stop()

    async def publish(
        self,
        topic: str,
        event: EventEnvelope,
    ):
        if topic not in TOPIC_NAMES:
            raise ValueError(f"Unknown Kafka topic: {topic}")

        message = event.model_dump(mode="json")

        metadata = await self.producer.send_and_wait(
            topic,
            value=message,
        )

        return {
            "topic": metadata.topic,
            "partition": metadata.partition,
            "offset": metadata.offset,
            "event_id": str(event.event_id),
        }