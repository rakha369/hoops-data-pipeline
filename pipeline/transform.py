"""Transform: run the SQL models in dependency order (staging -> core -> marts)."""
from pathlib import Path

import duckdb

from .config import SQL

LAYERS = ["staging", "marts"]


def run_models(con: duckdb.DuckDBPyConnection, sql_dir: Path = SQL) -> list[str]:
    for schema in ("staging", "core", "marts"):
        con.execute(f"CREATE SCHEMA IF NOT EXISTS {schema}")
    ran = []
    for layer in LAYERS:
        for f in sorted((sql_dir / layer).glob("*.sql")):
            con.execute(f.read_text())
            ran.append(f"{layer}/{f.name}")
    return ran
