import argparse
import json
import logging
import os
from pathlib import Path
from typing import Any, Dict, List

import psycopg
from dotenv import load_dotenv

from script.ingestion import format_summary_report, generate_run_summary, ingest_all
from script.ingestion.history import append_run_history, build_run_entry

load_dotenv()

HISTORY_FILE = Path("data/run_history.jsonl")
DEFAULT_TASKS: Dict[str, List[str]] = {
    "client_a": ["101", "102"],
    "client_b": ["201", "202"],
}

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger("MainPipeline")


def ensure_table(conn: psycopg.Connection) -> None:
    """Create target ingestion table if it does not exist."""
    query = """
    CREATE TABLE IF NOT EXISTS ingested_records (
        source TEXT NOT NULL,
        item_id TEXT NOT NULL,
        metrics JSONB NOT NULL,
        ingested_at TIMESTAMPTZ DEFAULT NOW(),
        PRIMARY KEY (source, item_id)
    );
    """
    with conn.cursor() as cur:
        cur.execute(query)
    conn.commit()


def save_records(conn: psycopg.Connection, records: List[Dict[str, Any]]) -> None:
    """Upsert normalized records into PostgreSQL."""
    if not records:
        logger.info("No records to save.")
        return

    query = """
    INSERT INTO ingested_records (source, item_id, metrics)
    VALUES (%s, %s, %s::jsonb)
    ON CONFLICT (source, item_id)
    DO UPDATE SET
        metrics = EXCLUDED.metrics,
        ingested_at = NOW();
    """
    rows = [
        (rec["source"], str(rec["item_id"]), json.dumps(rec.get("metrics", {})))
        for rec in records
    ]

    with conn.cursor() as cur:
        cur.executemany(query, rows)
    conn.commit()
    logger.info(f"Saved {len(rows)} records to PostgreSQL.")


def get_db_dsn() -> str:
    """Build PostgreSQL connection string from environment variables."""
    if os.getenv("DATABASE_URL"):
        return os.environ["DATABASE_URL"]

    host = os.getenv("PGHOST", "localhost")
    port = os.getenv("PGPORT", "5432")
    dbname = os.getenv("PGDATABASE", "ingestion_db")
    user = os.getenv("PGUSER", "postgres")
    password = os.getenv("PGPASSWORD", "postgres")
    return f"postgresql://{user}:{password}@{host}:{port}/{dbname}"


def parse_args(argv: List[str] | None = None) -> argparse.Namespace:
    """Parse CLI arguments for the ingestion pipeline."""
    parser = argparse.ArgumentParser(description="Run data ingestion pipeline.")
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Run extraction, summary, and history logging without writing to PostgreSQL.",
    )
    return parser.parse_args(argv)


def run_pipeline(
    dry_run: bool = False,
    history_file: Path | str = HISTORY_FILE,
    tasks: Dict[str, List[str]] | None = None,
) -> Dict[str, Any]:
    """Run ingestion across sources, record history, and optionally persist to DB."""
    active_tasks = tasks if tasks is not None else DEFAULT_TASKS

    records = ingest_all(tasks=active_tasks, ignore_errors=True)
    logger.info(f"Total extracted records: {len(records)}")

    summary = generate_run_summary(records)
    logger.info("\n" + format_summary_report(summary, format_type="text"))

    status = "dry_run" if dry_run else "success"
    entry = build_run_entry(summary, status=status)
    append_run_history(entry, history_file)

    if dry_run:
        logger.info("Dry-run mode enabled: skipping PostgreSQL write.")
        return summary

    with psycopg.connect(get_db_dsn()) as conn:
        ensure_table(conn)
        save_records(conn, records)

    return summary


def main(argv: List[str] | None = None) -> None:
    """CLI entrypoint for the ingestion pipeline."""
    args = parse_args(argv)
    run_pipeline(dry_run=args.dry_run)


if __name__ == "__main__":
    main()
