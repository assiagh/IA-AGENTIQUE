"""Assistant Agentic RAG - Oracle DBA.

Run with:
    python main.py
"""

from __future__ import annotations

from dotenv import load_dotenv

from src.oracle_dba_rag.graph import run_question


def main() -> None:
    load_dotenv()
    print("=== Assistant Oracle DBA - Agentic RAG ===")
    print("Questions possibles: RMAN, architecture Oracle, ASM, SQL, migration PostgreSQL.")
    print("Tapez 'exit' pour quitter.\n")

    while True:
        try:
            question = input("Vous : ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if question.lower() in {"exit", "quit"}:
            break
        if not question:
            continue

        result = run_question(question)
        print("\nAssistant :")
        print(result.get("answer", "Pas de reponse generee."))
        print("\nSources principales :")
        for doc in result.get("retrieved_docs", [])[:3]:
            print(f"- {doc['source']} page {doc['page']} - score {doc['score']}")
        print()


if __name__ == "__main__":
    main()

