"""Generate the LangGraph Mermaid diagram."""

from __future__ import annotations

from pathlib import Path

from src.oracle_dba_rag.graph import export_graph_mermaid


def main() -> None:
    root_graph = Path("graph.mmd")
    report_graph = Path("reports/graph.mmd")
    export_graph_mermaid(root_graph)
    report_graph.parent.mkdir(exist_ok=True)
    report_graph.write_text(root_graph.read_text(encoding="utf-8"), encoding="utf-8")
    print(f"Graphe genere : {root_graph}")
    print(f"Copie rapport : {report_graph}")


if __name__ == "__main__":
    main()

