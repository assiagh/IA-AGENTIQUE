"""Run the 20-question evaluation from the evaluation package."""

from __future__ import annotations

import csv
import json
import time
from pathlib import Path

from dotenv import load_dotenv

from evaluation.questions import COMPLEX_QUESTIONS, SIMPLE_QUESTIONS
from src.oracle_dba_rag.graph import export_graph_mermaid, run_question


REPORTS = Path("reports")


def main() -> None:
    load_dotenv()
    REPORTS.mkdir(exist_ok=True)
    questions = [
        *({"id": f"S{i:02d}", "type": "simple", "question": question} for i, question in enumerate(SIMPLE_QUESTIONS, 1)),
        *({"id": f"C{i:02d}", "type": "complex", "question": question} for i, question in enumerate(COMPLEX_QUESTIONS, 1)),
    ]
    rows = []

    for item in questions:
        start = time.perf_counter()
        state = run_question(item["question"])
        elapsed = time.perf_counter() - start
        docs = state.get("retrieved_docs", [])
        rows.append(
            {
                "id": item["id"],
                "type": item["type"],
                "question": item["question"],
                "answer": state.get("answer", ""),
                "response_time_seconds": round(elapsed, 3),
                "relevance_score": state.get("relevance_score", 0),
                "top_documents": "; ".join(f"{doc['source']} p.{doc['page']} ({doc['score']})" for doc in docs[:3]),
                "tool_notes": " | ".join(state.get("tool_notes", [])),
                "trace": " -> ".join(state.get("trace", [])),
            }
        )

    (REPORTS / "evaluation_results.json").write_text(json.dumps(rows, indent=2, ensure_ascii=False), encoding="utf-8")
    with (REPORTS / "evaluation_results.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
    export_graph_mermaid(REPORTS / "graph.mmd")
    print(f"Evaluation terminee : {len(rows)} questions")
    print(f"Resultats : {REPORTS / 'evaluation_results.csv'}")


if __name__ == "__main__":
    main()

