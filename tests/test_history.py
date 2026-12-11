from script.ingestion.history import (
    append_run_history,
    build_run_entry,
    get_recent_runs,
    read_run_history,
    summarize_history,
)


def test_build_and_persist_run_history(tmp_path):
    summary = {
        "total_records": 2,
        "sources": {"source_a": {"count": 2, "numeric_totals": {"views": 15}}},
    }
    entry = build_run_entry(summary, status="success")
    history_file = tmp_path / "run_history.jsonl"

    append_run_history(entry, history_file)
    loaded = read_run_history(history_file)

    assert len(loaded) == 1
    assert loaded[0]["status"] == "success"
    assert loaded[0]["total_records"] == 2
    assert isinstance(loaded[0]["timestamp"], str)
    assert len(loaded[0]["timestamp"]) > 0


def test_get_recent_runs_and_summarize_history(tmp_path):
    history_file = tmp_path / "run_history.jsonl"

    entries = [
        build_run_entry({"total_records": 2}, status="success"),
        build_run_entry({"total_records": 0}, status="failed"),
        build_run_entry({"total_records": 5}, status="success"),
    ]
    for item in entries:
        append_run_history(item, history_file)

    recent = get_recent_runs(history_file, limit=2)
    assert len(recent) == 2
    assert recent[0]["status"] == "failed"
    assert recent[1]["status"] == "success"
    assert recent[1]["total_records"] == 5
    assert get_recent_runs(history_file, limit=0) == []

    summary = summarize_history(read_run_history(history_file))
    assert summary["total_runs"] == 3
    assert summary["status_counts"] == {"success": 2, "failed": 1}
    assert summary["total_records"] == 7
    assert isinstance(summary["last_run_at"], str)
    assert len(summary["last_run_at"]) > 0
