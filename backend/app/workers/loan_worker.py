
import asyncio
import json

from aiokafka import AIOKafkaConsumer
from langgraph.checkpoint.postgres import PostgresSaver

from backend.app.core.config import settings
from backend.app.graph.workflow import build_loan_workflow
from backend.app.schemas.events import EventEnvelope
from backend.app.schemas.loans import LoanApplicationRequest
from backend.app.services.approval_queue import create_pending_approval
from backend.app.services.event_processing import (
    claim_event,
    update_event_status,
)


def process_loan_event(event: EventEnvelope) -> dict:
    """Process one loan application through LangGraph."""

    claim = claim_event(event)

    if claim.status != "claimed":
        return {"event_id": str(event.event_id), "status": claim.status}

    try:
        if event.event_type != "loan.application.created":
            raise ValueError(f"Unsupported event type: {event.event_type}")

        loan_id = event.payload.get("loan_id")
        if not isinstance(loan_id, str) or not loan_id.strip():
            raise ValueError("loan_id is required")

        application = LoanApplicationRequest.model_validate(event.payload)

        application_data = {
            "loan_id": loan_id,
            "customer_id": application.customer_id,
            "requested_amount": application.requested_amount,
            "loan_type": application.loan_type,
            "currency": application.currency,
        }

        config = {"configurable": {"thread_id": loan_id}}

        with PostgresSaver.from_conn_string(
            settings.LANGGRAPH_DATABASE_URL
        ) as checkpointer:
            checkpointer.setup()
            workflow = build_loan_workflow(checkpointer=checkpointer)

            result = workflow.invoke(
                {
                    "loan_id": loan_id,
                    "customer_id": application.customer_id,
                    "application_data": application_data,
                    "workflow_status": "started",
                },
                config=config,
            )

        interrupts = result.get("__interrupt__", [])
        review_request = interrupts[0].value if interrupts else None

        if review_request:
            create_pending_approval(
                loan_id=loan_id,
                customer_id=application.customer_id,
                thread_id=loan_id,
                review_stage=review_request["review_required_at"],
                review_payload=review_request,
            )

        final_status = "awaiting_review" if review_request else "completed"

        update_event_status(
            event.event_id,
            claim.processing_token,
            final_status,
        )

        return {
            "event_id": str(event.event_id),
            "loan_id": loan_id,
            "status": final_status,
        }

    except Exception as exc:
        update_event_status(
            event.event_id,
            claim.processing_token,
            "failed",
            str(exc)[:2000],
        )
        raise


async def run_worker():
    consumer = AIOKafkaConsumer(
        "loan.applications",
        bootstrap_servers=settings.KAFKA_BOOTSTRAP_SERVERS,
        group_id="loanops-loan-worker",
        auto_offset_reset="earliest",
        enable_auto_commit=False,
        max_poll_interval_ms=900000,
    )

    await consumer.start()
    print("LoanOps Kafka worker started.")

    try:
        async for message in consumer:
            event = EventEnvelope.model_validate_json(message.value)

            while True:
                result = await asyncio.to_thread(process_loan_event, event)

                if result["status"] == "busy":
                    await asyncio.sleep(2)
                    continue

                break

            await consumer.commit()
            print(json.dumps(result))

    finally:
        await consumer.stop()


if __name__ == "__main__":
    asyncio.run(run_worker())
