from __future__ import annotations

from pathlib import Path

from .documents import chunk_documents, load_pdf_documents
from .schema import RetrievedDocument
from .vector_store import TfidfVectorStore


class OracleDBARetrievalTool:
    name = "oracle_dba_pdf_retriever"
    description = "Retrieves Oracle DBA evidence from architecture, backup/recovery, tablespace, datafile, and ASM PDF documents."

    def __init__(self, data_dir: Path):
        documents = chunk_documents(load_pdf_documents(data_dir))
        self.store = TfidfVectorStore(documents)

    def __call__(self, query: str, k: int = 5) -> list[RetrievedDocument]:
        return self.store.search(query, k=k)


def build_dba_checklist(question: str) -> list[str]:
    """Return small operational notes that complement retrieval."""
    lowered = question.lower()
    notes: list[str] = []
    if any(term in lowered for term in ["instance", "sga", "pga", "background", "lgwr", "dbwn", "ckpt", "checkpoint"]):
        notes.append("Diagnostic tool: focus on instance memory structures, background processes, and checkpoint coordination.")
    if any(term in lowered for term in ["backup", "rman", "restore", "recover", "recovery", "pitr", "redo"]):
        notes.append("Diagnostic tool: check RMAN backup type, restore source, redo/archive logs, and recovery target time.")
    if any(term in lowered for term in ["tablespace", "datafile", "autoextend", "undo", "read consistency"]):
        notes.append("Diagnostic tool: verify logical tablespace role, physical datafiles, AUTOEXTEND, and UNDO behavior.")
    if any(term in lowered for term in ["asm", "disk", "diskgroup", "disk group", "redundancy", "failure group"]):
        notes.append("Diagnostic tool: check ASM disk groups, redundancy level, failure groups, and rebalance/storage protection.")
    return notes or ["Diagnostic outil: question traitee principalement par recherche documentaire."]


def serialize_results(results: list[RetrievedDocument]) -> list[dict[str, object]]:
    return [
        {
            "id": result.doc.doc_id,
            "title": result.doc.title,
            "source": result.doc.metadata.get("filename", result.doc.source),
            "page": result.doc.metadata.get("page"),
            "score": round(result.score, 4),
            "text": result.doc.text,
        }
        for result in results
    ]
