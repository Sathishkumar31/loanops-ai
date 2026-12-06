
from typing import TypedDict

from langgraph.checkpoint.postgres import PostgresSaver
from langgraph.graph import StateGraph, START, END

from backend.app.core.config import settings


class TestState(TypedDict):
    message: str
    checkpoint_test: str


def save_node(state: TestState) -> dict:
    return {
        "checkpoint_test": "persisted_successfully"
    }


def main():
    with PostgresSaver.from_conn_string(
        settings.LANGGRAPH_DATABASE_URL
    ) as checkpointer:

        checkpointer.setup()

        # Build a small test workflow.
        builder = StateGraph(TestState)
        builder.add_node("save", save_node)
        builder.add_edge(START, "save")
        builder.add_edge("save", END)

        graph = builder.compile(checkpointer=checkpointer)

        # Every workflow gets its own thread ID.
        config = {
            "configurable": {
                "thread_id": "LOANOPS-CHECKPOINT-TEST-002"
            }
        }

        # Execute and save the workflow state.
        result = graph.invoke(
            {"message": "Testing LoanOps AI checkpoint persistence"},
            config=config,
        )

        print("Workflow executed:", result)

        # Read the saved state back from PostgreSQL.
        saved_state = graph.get_state(config)

        print("Restored checkpoint:", saved_state.values)

        assert (
            saved_state.values["checkpoint_test"]
            == "persisted_successfully"
        )

        print("CHECKPOINT PERSISTENCE TEST PASSED")


if __name__ == "__main__":
    main()
