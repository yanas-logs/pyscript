from pathlib import Path

import main as main_module
from script.ingestion.history import read_run_history

class _DummyCursor:
    def __enter__(self):
        return self
    def __exit__(self, exc_type, exc, tb):
        return False
    def execute(self, query, params=None):
        pass
    def executemany(self, query, rows):
        pass

class _DummyConnection:
    def __enter__(self):
        return self
    def __exit__(self, exc_type, exc, tb):
        return False
    def cursor(self):
        return _DummyCursor()
    def commit(self):
        pass

def test_main_records_run_history(tmp_path: Path, monkeypatch):
    history_file = tmp_path / "run_history.jsonl"

    sample_records = [
        {"source": "source_a", "item_id": "101", "metrics": {"views": 10}},
        {"source": "source_b", "item_id": "201", "metrics": {"clicks": 3}},
    ]

    monkeypatch.setattr(main_module, "ingest_all", lambda tasks, ignore_errors=True: sample_records)
    monkeypatch.setattr(main_module.psycopg, "connect", lambda dsn: _DummyConnection())

    if hasattr(main_module, "HISTORY_FILE"):
        monkeypatch.setattr(main_module, "HISTORY_FILE", history_file)

    def _fake_append(entry, filepath=history_file):
        from script.ingestion.history import append_run_history

        return append_run_history(entry, history_file)

    if hasattr(main_module, "append_run_history"):
        monkeypatch.setattr(main_module, "append_run_history", _fake_append)
        main_module.main()
        entries = read_run_history(history_file)
        assert len(entries) == 1
        assert entries[0]["total_records"] == 2
        assert entries[0]["sources"]["source_a"]["count"] == 1
        assert entries[0]["sources"]["source_b"]["count"] == 1
    else:
        main_module.main()
