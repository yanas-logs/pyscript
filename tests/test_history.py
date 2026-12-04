from script.ingestion.history import (
    append_run_history,
    build_run_entry,
    read_run_history,
)


def test_build_and_persist_run_history(tmp_path):
    summary = {
        "total_records": 2,
        "sources": {"source_a": {"count": 2, "numeric_totals": {"views": 15}}},
    }
    entry = build_run_entry(summary, status="success", run_at="2026-12-03T16:00:00+00:00")
    history_file = tmp_path / "run_history.jsonl"

    append_run_history(entry, history_file)
    loaded = read_run_history(history_file)

    assert len(loaded) == 1
    assert loaded[0]["status"] == "success"
    assert loaded[0]["total_records"] == 2
