
from langgraph.graph import StateGraph, START, END

from backend.app.graph.state import LoanWorkflowState
from backend.app.graph.nodes import (
    intake_node,
    kyc_node,
    income_node,
)
from backend.app.agents.human_review_agent import run_human_review


def route_after_intake(state: LoanWorkflowState) -> str:
    if state.get("next_action") == "continue":
        return "kyc"

    # Invalid application data must not be bypassed.
    return "stop"


def route_after_kyc(state: LoanWorkflowState) -> str:
    if state.get("next_action") == "continue":
        return "income"

    return "human_review"


def route_after_income(state: LoanWorkflowState) -> str:
    if state.get("next_action") == "continue":
        return "completed"

    return "human_review"


def route_after_human_review(state: LoanWorkflowState) -> str:
    if state.get("next_action") != "continue":
        return "stop"

    # A resolved KYC exception can proceed to income verification.
    if state.get("human_review_result", {}).get("reviewed_at_step") == "kyc":
        return "income"

    # Income review is the last implemented processing stage for now.
    return "stop"


def build_loan_workflow(checkpointer=None):
    graph = StateGraph(LoanWorkflowState)

    graph.add_node("intake", intake_node)
    graph.add_node("kyc", kyc_node)
    graph.add_node("income", income_node)
    graph.add_node("human_review", run_human_review)

    graph.add_edge(START, "intake")

    graph.add_conditional_edges(
        "intake",
        route_after_intake,
        {
            "kyc": "kyc",
            "stop": END,
        },
    )

    graph.add_conditional_edges(
        "kyc",
        route_after_kyc,
        {
            "income": "income",
            "human_review": "human_review",
        },
    )

    graph.add_conditional_edges(
        "income",
        route_after_income,
        {
            "completed": END,
            "human_review": "human_review",
        },
    )

    graph.add_conditional_edges(
        "human_review",
        route_after_human_review,
        {
            "income": "income",
            "stop": END,
        },
    )

    return graph.compile(checkpointer=checkpointer)
