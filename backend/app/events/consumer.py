import json

from aiokafka import AIOKafkaConsumer
from sqlalchemy.orm import Session

from backend.app.core.config import settings
from backend.app.schemas.events import EventEnvelope
from backend.app.services.idempotency import register_event


class KafkaEventConsumer:
    def __init__(
        self,
        topic: str,
        group_id: str = "loanops-consumer",
    ):
        self.consumer = AIOKafkaConsumer(
            topic,
            bootstrap_servers=settings.KAFKA_BOOTSTRAP_SERVERS,
            group_id=group_id,
            auto_offset_reset="earliest",
            enable_auto_commit=False,
        )

    async def start(self):
        await self.consumer.start()

    async def stop(self):
        await self.consumer.stop()

    async def consume_one(self, db: Session):
        message = await self.consumer.getone()

        event = EventEnvelope.model_validate_json(message.value)

        # Register the event before acknowledging it to Kafka.
        is_new_event = register_event(db, event)

        # Commit Kafka offset only after the database commit succeeds.
        await self.consumer.commit()

        return {
            "topic": message.topic,
            "partition": message.partition,
            "offset": message.offset,
            "event_id": str(event.event_id),
            "loan_id": event.payload.get("loan_id"),
            "is_new_event": is_new_event,
            "status": "processed" if is_new_event else "duplicate",
        }