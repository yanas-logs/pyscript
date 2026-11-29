import json
from typing import Any, Dict, List


def generate_run_summary(records: List[Dict[str, Any]]) -> Dict[str, Any]:
    sources: Dict[str, Dict[str, Any]] = {}

    for rec in records:
        source = str(rec.get("source", "unknown"))
        metrics = rec.get("metrics") or {}

        if source not in sources:
            sources[source] = {
                "count": 0,
                "numeric_totals": {},
            }

        sources[source]["count"] += 1

        if isinstance(metrics, dict):
            for key, value in metrics.items():
                if isinstance(value, (int, float)) and not isinstance(value, bool):
                    current = sources[source]["numeric_totals"].get(key, 0)
                    sources[source]["numeric_totals"][key] = current + value

    return {
        "total_records": len(records),
        "sources": sources,
    }


def format_summary_report(summary: Dict[str, Any], format_type: str = "text") -> str:
    if format_type == "json":
        return json.dumps(summary, indent=2, sort_keys=True)

    lines = [f"Run Summary | Total records: {summary.get('total_records', 0)}"]
    sources = summary.get("sources", {})

    for source, info in sorted(sources.items()):
        count = info.get("count", 0)
        totals = info.get("numeric_totals", {})
        if totals:
            totals_str = ", ".join(f"{k}={v}" for k, v in sorted(totals.items()))
            lines.append(f"  - {source}: {count} records ({totals_str})")
        else:
            lines.append(f"  - {source}: {count} records")

    return "\n".join(lines)
