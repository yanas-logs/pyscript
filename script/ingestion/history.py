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
    
def get_recent_runs(filepath: str | Path, limit: int = 5) -> List[Dict[str, Any]]:
    """Return the most recent run history entries up to `limit`."""
    if limit <= 0:
        return []
    entries = read_run_history(filepath)
    return entries[-limit:]

def summarize_history(entries: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Summarize a list of run history entries."""
    status_counts: Dict[str, int] = {}
    total_records = 0

    for entry in entries:
        status = str(entry.get("status", "unknown"))
        status_counts[status] = status_counts.get(status, 0) + 1
        total_records += int(entry.get("total_records", 0) or 0)

    last_run_at = entries[-1].get("timestamp") if entries else None

    return {
        "total_runs": len(entries),
        "status_counts": status_counts,
        "total_records": total_records,
        "last_run_at": last_run_at,
    }
