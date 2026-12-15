"""Export: write each mart to JSON (for the dashboard) and Parquet (for analysts)."""
import json
from datetime import date
from pathlib import Path

import duckdb

from .config import EXPORTS

MARTS = ["home_advantage_by_decade", "forecast_quality_by_decade", "scoring_by_season", "biggest_upsets", "team_season"]


def _default(o):
    if isinstance(o, date):
        return o.isoformat()
    raise TypeError(type(o))


def export(con: duckdb.DuckDBPyConnection, out: Path = EXPORTS) -> dict:
    out.mkdir(parents=True, exist_ok=True)
    sizes = {}
    for m in MARTS:
        rel = con.execute(f"SELECT * FROM marts.{m}")
        cols = [d[0] for d in rel.description]
        rows = [dict(zip(cols, r)) for r in rel.fetchall()]
        (out / f"{m}.json").write_text(json.dumps(rows, default=_default, indent=1))
        con.execute(f"COPY marts.{m} TO '{(out / f'{m}.parquet').as_posix()}' (FORMAT parquet)")
        sizes[m] = len(rows)
    return sizes
