"""Web UI backend: a thin HTTP layer over the same graph that run.py uses.

Two endpoints, mirroring the CLI loop in run.py:
  POST /api/start   {"text"}                 -> starts a conversation (new thread_id)
  POST /api/resume  {"thread_id", "resume"}  -> answers the current interrupt
Both return {"thread_id", "interrupt", "saved"}: the interrupt payload to show next
(its "kind" tells the page what to render), or interrupt=null when the conversation ended.

Run: .venv\\Scripts\\python.exe -m uvicorn server:app --port 8000
"""

import uuid
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()  # LangSmith settings, if present in .env

from fastapi import FastAPI  # noqa: E402
from fastapi.responses import FileResponse  # noqa: E402
from fastapi.staticfiles import StaticFiles  # noqa: E402
from langgraph.types import Command  # noqa: E402
from pydantic import BaseModel  # noqa: E402

from graph import MAX_STEPS, Context, build_graph, initial_state  # noqa: E402
from memory import DATA_DIR, open_sqlite  # noqa: E402

STATIC = Path(__file__).parent / "static"


class StartRequest(BaseModel):
    text: str


class ResumeRequest(BaseModel):
    thread_id: str
    resume: dict  # the structured answer; its exact shape is checked by the node's own Pydantic model


def create_app(graph, context):
    """The graph is a parameter, so the offline check can pass a small stub graph instead of the agent."""
    app = FastAPI()

    def config(thread_id):
        return {"configurable": {"thread_id": thread_id}, "recursion_limit": MAX_STEPS + 1}

    def respond(result, thread_id):
        interrupts = result.get("__interrupt__")
        return {
            "thread_id": thread_id,
            "interrupt": interrupts[0].value if interrupts else None,
            "saved": None if interrupts else result.get("saved"),
        }

    # Plain `def`, not `async def`: graph.invoke blocks for seconds, so FastAPI runs these in a thread pool.
    @app.post("/api/start")
    def start(request: StartRequest):
        thread_id = str(uuid.uuid4())
        result = graph.invoke(initial_state(request.text), config(thread_id), context=context)
        return respond(result, thread_id)

    @app.post("/api/resume")
    def resume(request: ResumeRequest):
        result = graph.invoke(Command(resume=request.resume), config(request.thread_id), context=context)
        return respond(result, request.thread_id)

    @app.get("/")
    def index():
        return FileResponse(STATIC / "index.html")

    app.mount("/static", StaticFiles(directory=STATIC), name="static")
    return app


store, checkpointer = open_sqlite(DATA_DIR / "memory.sqlite")
app = create_app(build_graph(checkpointer, store), Context(user_id="demo"))
