import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List


def build_run_entry(
    summary: Dict[str, Any],
    status: str = "success",
    run_at: str | None = None,
) -> Dict[str, Any]:
    """Build a structured history record from a run summary."""
    timestamp = run_at or datetime.now(timezone.utc).isoformat()
    return {
        "timestamp": timestamp,
        "status": status,
        "total_records": summary.get("total_records", 0),
        "sources": summary.get("sources", {}),
    }


def append_run_history(entry: Dict[str, Any], filepath: str | Path) -> Path:
    """Append a single run entry as a JSON line (JSONL) file."""
    target = Path(filepath)
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(entry, sort_keys=True) + "\n")
    return target


def read_run_history(filepath: str | Path) -> List[Dict[str, Any]]:
    """Read all stored run entries from a JSONL file."""
    target = Path(filepath)
    if not target.exists():
        return []

    entries: List[Dict[str, Any]] = []
    with target.open("r", encoding="utf-8") as fh:
        for line in fh:
            cleaned = line.strip()
            if cleaned:
                entries.append(json.loads(cleaned))
    return entries
