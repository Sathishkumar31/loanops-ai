
from langgraph.graph import StateGraph, START, END

from backend.app.graph.state import LoanWorkflowState
from backend.app.graph.nodes import (
    intake_node,
    kyc_node,
    income_node,
    risk_node,
    investigation_node,
    policy_node,
)
from backend.app.agents.human_review_agent import run_human_review


def route_after_intake(state: LoanWorkflowState) -> str:
    return "kyc" if state.get("next_action") == "continue" else "stop"


def route_after_kyc(state: LoanWorkflowState) -> str:
    return "income" if state.get("next_action") == "continue" else "human_review"


def route_after_income(state: LoanWorkflowState) -> str:
    return "risk" if state.get("next_action") == "continue" else "human_review"


def route_after_risk(state: LoanWorkflowState) -> str:
    return (
        "investigation"
        if state.get("next_action") == "continue"
        else "human_review"
    )


def route_after_policy(state: LoanWorkflowState) -> str:
    return "completed" if state.get("next_action") == "continue" else "human_review"


def route_after_human_review(state: LoanWorkflowState) -> str:
    if state.get("next_action") != "continue":
        return "stop"

    reviewed_stage = state.get("human_review_result", {}).get(
        "reviewed_at_step"
    )

    if reviewed_stage == "kyc":
        return "income"

    if reviewed_stage == "income":
        return "risk"

    # Risk and policy exceptions require further authorization
    # outside this automated workflow.
    return "stop"

def route_after_investigation(state: LoanWorkflowState) -> str:
    return "policy"

def build_loan_workflow(checkpointer=None):
    graph = StateGraph(LoanWorkflowState)

    graph.add_node("intake", intake_node)
    graph.add_node("kyc", kyc_node)
    graph.add_node("income", income_node)
    graph.add_node("risk", risk_node)
    graph.add_node("policy", policy_node)
    graph.add_node("human_review", run_human_review)
    graph.add_node("investigation", investigation_node)

    graph.add_edge(START, "intake")

    graph.add_conditional_edges(
        "intake",
        route_after_intake,
        {"kyc": "kyc", "stop": END},
    )

    graph.add_conditional_edges(
        "risk",
        route_after_risk,
        {"investigation": "investigation", "human_review": "human_review"},
    )

    graph.add_conditional_edges(
        "investigation",
        route_after_investigation,
        {"policy": "policy"},
    )

    graph.add_conditional_edges(
        "kyc",
        route_after_kyc,
        {"income": "income", "human_review": "human_review"},
    )

    graph.add_conditional_edges(
        "income",
        route_after_income,
        {"risk": "risk", "human_review": "human_review"},
    )

    graph.add_conditional_edges(
        "policy",
        route_after_policy,
        {"completed": END, "human_review": "human_review"},
    )

    graph.add_conditional_edges(
        "human_review",
        route_after_human_review,
        {
            "income": "income",
            "risk": "risk",
            "stop": END,
        },
    )

    return graph.compile(checkpointer=checkpointer)
