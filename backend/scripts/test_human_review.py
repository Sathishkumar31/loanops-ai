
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

def run_policy_review_test(checkpointer):
    graph = build_loan_workflow(checkpointer=checkpointer)

    thread_id = f"LOANOPS-POLICY-{uuid4()}"
    config = {"configurable": {"thread_id": thread_id}}

    application = {
        "loan_id": f"LOAN-{uuid4().hex[:8]}",
        "customer_id": "CUST-2005",
        "requested_amount": 500000,
        "loan_type": "personal",
        "currency": "INR",
    }

    result = graph.invoke(
        {
            "loan_id": application["loan_id"],
            "customer_id": application["customer_id"],
            "application_data": application,
            "workflow_status": "started",
        },
        config=config,
    )

    assert result.get("__interrupt__"), "Expected policy review interrupt"

    review_payload = result["__interrupt__"][0].value

    assert review_payload["review_required_at"] == "policy"
    assert review_payload["risk_result"]["credit_score"] == 620
    assert review_payload["policy_result"]["policy_status"] == "review"

    print("\nPolicy review interrupt verified:")
    print(review_payload)

    resumed = graph.invoke(
        Command(
            resume={
                "decision": "resolve_and_continue",
                "reason": "Integration test: reviewer examined the policy exception.",
            }
        ),
        config=config,
    )

    assert resumed["workflow_status"] == "human_review_resolved"
    assert resumed["policy_result"]["final_credit_decision"] is None
    assert resumed["next_action"] == "stop"

    print("\nPolicy exception reviewed successfully.")
    print("No automatic loan sanction or approval occurred.")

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
            "policy_passed",
        )

        # Income discrepancy: human rejects further processing.
        run_review_test(
            checkpointer,
            "CUST-2004",
            "reject",
            "human_review_rejected",
        )

        run_policy_review_test(checkpointer)

    print("\nHUMAN REVIEW INTEGRATION TESTS PASSED")



if __name__ == "__main__":
    main()
