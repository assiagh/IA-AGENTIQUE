from src.oracle_dba_rag.tools import build_dba_checklist


def test_backup_question_gets_rman_note():
    notes = build_dba_checklist("How should I prepare an RMAN backup?")
    assert any("RMAN" in note or "rman" in note.lower() for note in notes)


def test_instance_question_gets_memory_process_note():
    notes = build_dba_checklist("How do DBWn LGWR and CKPT coordinate during checkpoint?")
    assert any("background processes" in note.lower() or "checkpoint" in note.lower() for note in notes)


def test_tablespace_question_gets_storage_note():
    notes = build_dba_checklist("How does AUTOEXTEND help manage tablespace growth?")
    assert any("autoextend" in note.lower() for note in notes)
