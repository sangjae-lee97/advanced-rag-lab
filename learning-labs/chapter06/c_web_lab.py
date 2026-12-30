import os
import re
import psycopg
import uvicorn

from pathlib import Path
from uuid import uuid4
from getpass import getpass
from threading import Lock
from contextlib import contextmanager
from typing import Literal

from psycopg.rows import dict_row
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, StrictBool

from b1_persistent_lab import build_graph
from langgraph.types import Command
from langgraph.checkpoint.postgres import PostgresSaver

app = FastAPI(title="Chapter 06 Workflow Lab")

PASSWORD = None
LOCK = Lock()


class StartRequest(BaseModel):
    material: Literal["synthetic"]


class DecisionRequest(BaseModel):
    approved: StrictBool


@contextmanager
def database():
    with psycopg.connect(
        host="127.0.0.1",
        port=5432,
        dbname="ch06_checkpoint_lab",
        user="postgres",
        password=PASSWORD,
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

        yield conn


def make_config(thread_id):
    if not re.fullmatch(r"c-[0-9a-f]{32}", thread_id):
        raise HTTPException(400, "INVALID_THREAD_ID")

    return {
        "configurable": {
            "thread_id": thread_id
        }
    }


def response(graph, config):
    snapshot = graph.get_state(config)

    return {
        "thread_id": config["configurable"]["thread_id"],
        "process_id": os.getpid(),
        "state": snapshot.values,
        "next": list(snapshot.next),
        "history_count": len(
            list(graph.get_state_history(config))
        )
    }


@app.get("/")
def index():
    page = Path(__file__).with_name("c_index.html")

    if not page.exists():
        return {"status": "Frontend not installed yet"}

    return FileResponse(page)


@app.get("/api/health")
def health():
    with database():
        return {
            "status": "ready",
            "database": "ch06_checkpoint_lab",
            "checkpointer": "PostgresSaver",
            "mode": "FIXTURE",
            "process_id": os.getpid()
        }


@app.post("/api/jobs")
def start_job(request: StartRequest):
    thread_id = "c-" + uuid4().hex
    config = make_config(thread_id)

    with LOCK, database() as conn:

        graph = build_graph(PostgresSaver(conn))

        graph.invoke(
            {"document": "synthetic-safety-guide.pdf"},
            config=config
        )

        return response(graph, config)


@app.get("/api/jobs/{thread_id}")
def get_job(thread_id: str):
    config = make_config(thread_id)

    with database() as conn:

        graph = build_graph(PostgresSaver(conn))
        snapshot = graph.get_state(config)

        if not snapshot.values:
            raise HTTPException(404, "THREAD_NOT_FOUND")

        return response(graph, config)


@app.post("/api/jobs/{thread_id}/decision")
def decide(thread_id: str, request: DecisionRequest):
    config = make_config(thread_id)

    with LOCK, database() as conn:

        graph = build_graph(PostgresSaver(conn))
        snapshot = graph.get_state(config)

        if not snapshot.values:
            raise HTTPException(404, "THREAD_NOT_FOUND")

        if (
            snapshot.values.get("status") != "WAITING_APPROVAL"
            or "review" not in snapshot.next
        ):
            raise HTTPException(409, "NO_PENDING_APPROVAL")

        graph.invoke(
            Command(resume=request.approved),
            config=config
        )

        return response(graph, config)


if __name__ == "__main__":
    PASSWORD = getpass("Local PostgreSQL password: ")

    uvicorn.run(
        app,
        host="127.0.0.1",
        port=8016
    )
