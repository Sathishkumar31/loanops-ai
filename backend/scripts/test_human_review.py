
from uuid import uuid4

from langgraph.checkpoint.postgres import PostgresSaver
from langgraph.types import Command

from backend.app.core.config import settings
from backend.app.graph.workflow import build_loan_workflow


def run_review_test(checkpointer, customer_id, decision, expected_status):
    graph = build_loan_workflow(checkpointer=checkpointer)

    thread_id = f"LOANOPS-REVIEW-{uuid4()}"
    config = {"configurable": {"thread_id": thread_id}}

    application = {
        "loan_id": f"LOAN-{uuid4().hex[:8]}",
        "customer_id": customer_id,
        "requested_amount": 500000,
        "loan_type": "personal",
        "currency": "INR",
    }

    # Start the workflow. It should pause for human review.
    result = graph.invoke(
        {
            "loan_id": application["loan_id"],
            "customer_id": customer_id,
            "application_data": application,
            "workflow_status": "started",
        },
        config=config,
    )

    assert result.get("__interrupt__"), (
        f"Expected human-review interrupt for {customer_id}"
    )

    interrupt_payload = result["__interrupt__"][0].value
    print(f"\nPaused for {customer_id}:")
    print(interrupt_payload)

    # Resume using the same thread ID.
    resumed = graph.invoke(
        Command(
            resume={
                "decision": decision,
                "reason": "Integration test reviewer decision",
            }
        ),
        config=config,
    )

    print("\nResumed workflow status:", resumed["workflow_status"])

    assert resumed["workflow_status"] == expected_status

    print(f"PASS: {customer_id} - {expected_status}")


def main():
    with PostgresSaver.from_conn_string(
        settings.LANGGRAPH_DATABASE_URL
    ) as checkpointer:

        checkpointer.setup()

        # Pending KYC: human resolves, workflow proceeds to income.
        run_review_test(
            checkpointer,
            "CUST-2003",
            "resolve_and_continue",
            "income_completed",
        )

        # Income discrepancy: human rejects further processing.
        run_review_test(
            checkpointer,
            "CUST-2004",
            "reject",
            "human_review_rejected",
        )

    print("\nHUMAN REVIEW INTEGRATION TESTS PASSED")


if __name__ == "__main__":
    main()
