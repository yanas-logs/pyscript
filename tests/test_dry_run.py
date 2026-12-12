from unittest.mock import MagicMock, patch

import main

def test_dry_run(tmp_path):
    history_file = tmp_path / "run_history.jsonl"
    sample_records = [
        {"source": "client_a", "item_id": "101", "metrics": {"views": 10}},
    ]

    with (
        patch("main.ingest_all", return_value=sample_records),
        patch("main.psycopg.connect") as mock_connect,
        patch("main.save_records") as mock_save,
    ):
        summary = main.run_pipeline(
            dry_run=True,
            history_file=history_file,
            tasks={"client_a": ["101"]},
        )

    assert summary["total_records"] == 1
    mock_connect.assert_not_called()
    mock_save.assert_not_called()

    content = history_file.read_text(encoding="utf-8").strip()
    assert '"status": "dry_run"' in content
