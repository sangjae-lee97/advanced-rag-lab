import os
import json
import argparse
import psycopg

from getpass import getpass
from uuid import uuid4
from typing import TypedDict
from psycopg.rows import dict_row

os.environ["LANGSMITH_TRACING"] = "false"
os.environ["LANGSMITH_TRACING_V2"] = "false"
os.environ["LANGCHAIN_TRACING"] = "false"
os.environ["LANGCHAIN_TRACING_V2"] = "false"

from langgraph.graph import StateGraph, START, END
from langgraph.types import interrupt, Command
from langgraph.checkpoint.postgres import PostgresSaver


class State(TypedDict, total=False):
    document: str
    request_id: str
    status: str
    approved: bool
    embedding_calls: int
    writes: int


def prepare(state: State):
    return {
        "request_id": str(uuid4()),
        "status": "WAITING_APPROVAL",
        "embedding_calls": 0,
        "writes": 0
    }


def review(state: State):
    decision = interrupt({
        "request_id": state["request_id"],
        "document": state["document"],
        "message": "Approve document indexing?"
    })

    if type(decision) is not bool:
        raise ValueError("DECISION_INVALID")

    return {
        "approved": decision,
        "status": "APPROVED" if decision else "REJECTED"
    }


def route_review(state: State):
    return "store" if state["approved"] else END


def store(state: State):
    return {
        "embedding_calls": state["embedding_calls"] + 1,
        "writes": state["writes"] + 1,
        "status": "ACTIVE"
    }


def build_graph(saver):
    builder = StateGraph(State)

    builder.add_node("prepare", prepare)
    builder.add_node("review", review)
    builder.add_node("store", store)

    builder.add_edge(START, "prepare")
    builder.add_edge("prepare", "review")

    builder.add_conditional_edges(
        "review",
        route_review,
        ["store", END]
    )

    builder.add_edge("store", END)

    return builder.compile(checkpointer=saver)


def main():
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "action",
        choices=["start", "status", "resume"]
    )
    parser.add_argument("--thread", required=True)
    parser.add_argument("--decision", choices=["approve", "reject"])

    args = parser.parse_args()

    password = getpass("Local PostgreSQL password: ")

    with psycopg.connect(
        host="127.0.0.1",
        port=5432,
        dbname="ch06_checkpoint_lab",
        user="postgres",
        password=password,
        sslmode="disable",
        autocommit=True,
        row_factory=dict_row,
        prepare_threshold=0,
        options="-c search_path=public",
        connect_timeout=10
    ) as conn:

        db = conn.execute(
            "SELECT current_database() AS db"
        ).fetchone()["db"]

        if db != "ch06_checkpoint_lab":
            raise RuntimeError("Wrong database")

        saver = PostgresSaver(conn)
        graph = build_graph(saver)

        config = {
            "configurable": {
                "thread_id": args.thread
            }
        }

        snapshot = graph.get_state(config)

        if args.action == "start":

            if snapshot.values or snapshot.next:
                raise SystemExit("THREAD_ALREADY_EXISTS")

            graph.invoke(
                {"document": "synthetic-safety-guide.pdf"},
                config=config
            )

        elif args.action == "resume":

            if args.decision is None:
                raise SystemExit("DECISION_REQUIRED")

            if (
                snapshot.values.get("status") != "WAITING_APPROVAL"
                or "review" not in snapshot.next
            ):
                raise SystemExit("NO_PENDING_APPROVAL")

            graph.invoke(
                Command(resume=args.decision == "approve"),
                config=config
            )

        elif not snapshot.values:
            raise SystemExit("THREAD_NOT_FOUND")

        snapshot = graph.get_state(config)

        print(json.dumps({
            "process_id": os.getpid(),
            "thread_id": args.thread,
            "state": snapshot.values,
            "next": list(snapshot.next),
            "history_count": len(
                list(graph.get_state_history(config))
            )
        }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
