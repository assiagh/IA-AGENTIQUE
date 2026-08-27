from __future__ import annotations

import time
from pathlib import Path
from typing import Literal

from langgraph.graph import END, StateGraph

from .llm import BaseLLM, load_llm
from .schema import AgentState
from .tools import OracleDBARetrievalTool, build_dba_checklist, serialize_results


ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT / "data" / "documents"


def _trace(state: AgentState, item: str) -> list[str]:
    return [*state.get("trace", []), item]


def expand_oracle_query(query: str) -> str:
    lowered = query.lower()
    additions: list[str] = []
    if any(term in lowered for term in ["backup", "recover", "recovery", "rman"]):
        additions.append("rman backup set level 0 level 1 restore recover recovery redo archive logs hot backup")
    if any(term in lowered for term in ["asm", "disk", "diskgroup", "disk group", "redundancy", "failure group"]):
        additions.append("asm disk group redundancy external normal high failure groups storage protection")
    if any(term in lowered for term in ["tablespace", "datafile", "autoextend", "undo"]):
        additions.append("logical tablespace physical datafile autoextend undo read consistency transaction isolation")
    if any(term in lowered for term in ["instance", "sga", "pga", "memory", "background", "process", "lgwr", "dbwn", "ckpt", "checkpoint"]):
        additions.append("instance sga pga background processes dbwn lgwr ckpt checkpoint nomount mount open")
    if any(term in lowered for term in ["startup", "nomount", "mount", "open", "shutdown"]):
        additions.append("startup nomount mount open shutdown immediate abort database state")
    return " ".join([query, *additions]).strip()


def build_graph(data_dir: Path = DATA_DIR, llm: BaseLLM | None = None):
    retrieval_tool = OracleDBARetrievalTool(data_dir)
    model = llm or load_llm()

    def planner(state: AgentState) -> AgentState:
        start = time.perf_counter()
        prompt = f"Create a DBA retrieval plan for this question:\n{state['question']}"
        plan = model.generate(prompt).text
        tool_notes = build_dba_checklist(state["question"])
        return {
            **state,
            "query": state.get("query") or state["question"],
            "plan": plan,
            "tool_notes": tool_notes,
            "rewrite_count": state.get("rewrite_count", 0),
            "timings": {**state.get("timings", {}), "planner": time.perf_counter() - start},
            "trace": _trace(state, "planner+diagnostic_tools"),
        }

    def retrieve(state: AgentState) -> AgentState:
        start = time.perf_counter()
        expanded_query = expand_oracle_query(state["query"])
        results = retrieval_tool(expanded_query, k=5)
        return {
            **state,
            "retrieved_docs": serialize_results(results),
            "timings": {**state.get("timings", {}), "retrieve": time.perf_counter() - start},
            "trace": _trace(state, f"retrieve:{expanded_query}"),
        }

    def grade_relevance(state: AgentState) -> AgentState:
        docs = state.get("retrieved_docs", [])
        top_scores = [float(doc["score"]) for doc in docs[:3]]
        score = sum(top_scores) / max(1, len(top_scores))
        needs_rewrite = score < 0.09 and state.get("rewrite_count", 0) < 1
        return {
            **state,
            "relevance_score": round(score, 4),
            "needs_rewrite": needs_rewrite,
            "trace": _trace(state, f"grade:{score:.3f}"),
        }

    def rewrite_query(state: AgentState) -> AgentState:
        prompt = f"Rewrite the Oracle DBA search query with technical terms.\nQuestion: {state['question']}"
        query = model.generate(prompt).text.strip() or state["question"]
        return {
            **state,
            "query": query,
            "rewrite_count": state.get("rewrite_count", 0) + 1,
            "trace": _trace(state, "rewrite_query"),
        }

    def answer(state: AgentState) -> AgentState:
        start = time.perf_counter()
        context = "\n".join(
            f"[{index}] {doc['title']} | source={doc['source']} | page={doc['page']} | score={doc['score']}\n{doc['text']}"
            for index, doc in enumerate(state.get("retrieved_docs", []), 1)
        )
        prompt = (
            "Answer the Oracle DBA question using only the context. Keep it exact and short. "
            "For command questions, show only the needed command, one caution, and the source.\n"
            f"Question: {state['question']}\n\nOperational tool notes:\n"
            + "\n".join(state.get("tool_notes", []))
            + f"\n\nContext:\n{context}"
        )
        response = model.generate(prompt).text
        return {
            **state,
            "answer": response,
            "timings": {**state.get("timings", {}), "answer": time.perf_counter() - start},
            "trace": _trace(state, "answer"),
        }

    def update_memory(state: AgentState) -> AgentState:
        memory = [
            *state.get("memory", []),
            {"question": state["question"], "answer": state.get("answer", "")[:600]},
        ]
        return {**state, "memory": memory, "trace": _trace(state, "memory_update")}

    def route_after_grade(state: AgentState) -> Literal["rewrite_query", "answer"]:
        return "rewrite_query" if state.get("needs_rewrite") else "answer"

    graph = StateGraph(AgentState)
    graph.add_node("planner", planner)
    graph.add_node("retrieve", retrieve)
    graph.add_node("grade_relevance", grade_relevance)
    graph.add_node("rewrite_query", rewrite_query)
    graph.add_node("answer", answer)
    graph.add_node("memory_update", update_memory)
    graph.set_entry_point("planner")
    graph.add_edge("planner", "retrieve")
    graph.add_edge("retrieve", "grade_relevance")
    graph.add_conditional_edges("grade_relevance", route_after_grade)
    graph.add_edge("rewrite_query", "retrieve")
    graph.add_edge("answer", "memory_update")
    graph.add_edge("memory_update", END)
    return graph.compile()


def run_question(question: str, data_dir: Path = DATA_DIR) -> AgentState:
    app = build_graph(data_dir=data_dir)
    return app.invoke({"question": question, "memory": [], "timings": {}, "trace": [], "tool_notes": []})


def export_graph_mermaid(path: Path) -> None:
    app = build_graph()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(app.get_graph().draw_mermaid(), encoding="utf-8")
