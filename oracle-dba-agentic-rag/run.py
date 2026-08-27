from __future__ import annotations

import argparse
import json

from dotenv import load_dotenv

from src.oracle_dba_rag.graph import run_question


def main() -> None:
    load_dotenv()
    parser = argparse.ArgumentParser(description="Ask the Oracle DBA Agentic RAG assistant.")
    parser.add_argument("question")
    args = parser.parse_args()
    result = run_question(args.question)
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()

