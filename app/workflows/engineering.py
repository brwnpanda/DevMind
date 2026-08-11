from __future__ import annotations

from typing import Literal, TypedDict
from langgraph.graph import END, START, StateGraph

from app.services.rag import RAGService


class EngineeringState(TypedDict, total=False):
    repo_id: str
    message: str
    task: str
    answer: str
    sources: list


def classify_task(state: EngineeringState) -> Literal["explain", "document", "debug", "duplicates"]:
    if state.get("task") and state["task"] != "auto":
        return state["task"]  # type: ignore[return-value]
    message = state["message"].lower()
    if any(word in message for word in ("bug", "error", "traceback", "fail", "debug")):
        return "debug"
    if any(word in message for word in ("duplicate", "repeated", "similar logic")):
        return "duplicates"
    if any(word in message for word in ("document", "docstring", "readme")):
        return "document"
    return "explain"


def build_workflow(rag: RAGService | None = None):
    service = rag or RAGService()

    task_instructions = {
        "explain": "explain code",
        "document": "write concise documentation",
        "debug": "diagnose likely causes and suggest a fix",
        "duplicates": "identify potentially duplicated logic and compare it",
    }

    def run_task(task: str):
        def node(state: EngineeringState):
            answer, sources = service.answer(state["repo_id"], state["message"], task_instructions[task])
            return {"task": task, "answer": answer, "sources": [source.model_dump() for source in sources]}
        return node

    graph = StateGraph(EngineeringState)
    graph.add_node("explain", run_task("explain"))
    graph.add_node("document", run_task("document"))
    graph.add_node("debug", run_task("debug"))
    graph.add_node("duplicates", run_task("duplicates"))
    graph.add_conditional_edges(START, classify_task, {name: name for name in ("explain", "document", "debug", "duplicates")})
    for node in ("explain", "document", "debug", "duplicates"):
        graph.add_edge(node, END)
    return graph.compile()
