from src.oracle_dba_rag.graph import run_question


def test_graph_returns_answer_and_trace():
    state = run_question("What is the role of the Oracle Listener?")
    assert state.get("answer")
    assert state.get("trace")
    assert state.get("retrieved_docs")
