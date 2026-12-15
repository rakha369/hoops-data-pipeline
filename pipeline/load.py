"""Load: land the raw CSV into DuckDB with an explicit schema (no type guessing)."""
from pathlib import Path

import duckdb

from .config import RAW_SCHEMA


def load_raw(con: duckdb.DuckDBPyConnection, csv_path: Path) -> int:
    cols = ", ".join(f"'{k}': '{v}'" for k, v in RAW_SCHEMA.items())
    con.execute("CREATE SCHEMA IF NOT EXISTS raw")
    con.execute(f"""
        CREATE OR REPLACE TABLE raw.games AS
        SELECT * FROM read_csv('{csv_path.as_posix()}', header=true, delim=',', quote='"', escape='"', columns={{{cols}}})
    """)
    return con.execute("SELECT count(*) FROM raw.games").fetchone()[0]
