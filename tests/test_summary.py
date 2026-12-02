import json

from script.ingestion.summary import format_summary_report, generate_run_summary


def test_generate_run_summary_aggregates_counts_and_numeric_metrics():
    records = [
        {"source": "source_a", "item_id": "101", "metrics": {"views": 10, "flag": True}},
        {"source": "source_a", "item_id": "102", "metrics": {"views": 25.5}},
        {"source": "source_b", "item_id": "201", "metrics": {"clicks": 4}},
    ]

    summary = generate_run_summary(records)

    assert summary["total_records"] == 3
    assert summary["sources"]["source_a"]["count"] == 2
    assert summary["sources"]["source_a"]["numeric_totals"] == {"views": 35.5}
    assert summary["sources"]["source_b"]["count"] == 1
    assert summary["sources"]["source_b"]["numeric_totals"] == {"clicks": 4}


def test_format_summary_report_text_and_json():
    summary = {
        "total_records": 2,
        "sources": {
            "source_a": {"count": 2, "numeric_totals": {"views": 30}},
        },
    }

    text_out = format_summary_report(summary, format_type="text")
    assert "Total records: 2" in text_out
    assert "source_a: 2 records (views=30)" in text_out

    json_out = format_summary_report(summary, format_type="json")
    assert json.loads(json_out) == summary
