"""Quick document-base check for the PDF knowledge base."""

from __future__ import annotations

from pathlib import Path

from src.oracle_dba_rag.documents import chunk_documents, load_pdf_documents


def main() -> None:
    data_dir = Path("data/documents")
    docs = load_pdf_documents(data_dir)
    chunks = chunk_documents(docs)
    print("Base documentaire Oracle DBA")
    print(f"- fichiers PDF      : {len(list(data_dir.glob('*.pdf')))}")
    print(f"- pages chargees    : {len(docs)}")
    print(f"- chunks construits : {len(chunks)}")
    print("\nDocuments sources :")
    for path in sorted(data_dir.glob("*.pdf")):
        print(f"- {path.name}")


if __name__ == "__main__":
    main()
