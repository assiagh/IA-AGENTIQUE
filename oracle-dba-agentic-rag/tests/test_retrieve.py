from pathlib import Path

from src.oracle_dba_rag.tools import OracleDBARetrievalTool


def test_retrieval_returns_oracle_architecture_for_instance_question():
    tool = OracleDBARetrievalTool(Path("data/documents"))
    results = tool("oracle instance sga background process architecture", k=3)
    assert results
    assert any("oracle_architecture_and_administration" in result.doc.metadata["filename"] for result in results)
