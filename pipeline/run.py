"""Entry point: python -m pipeline.run [--force-download]"""
import argparse
import json
import time
from pathlib import Path

import duckdb

from .config import DATA, EXPORTS, WAREHOUSE
from .export import export
from .extract import extract
from .load import load_raw
from .quality import enforce, run_checks
from .transform import run_models


def run(csv: Path | None = None, db: Path = WAREHOUSE, out: Path = EXPORTS, force: bool = False) -> dict:
    t0 = time.perf_counter()
    csv = csv or extract(force=force)
    db.parent.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect(str(db))
    raw_rows = load_raw(con, csv)
    checks = run_checks(con)
    enforce(checks)
    models = run_models(con)
    marts = export(con, out)
    fact = con.execute("SELECT count(*), min(game_date), max(game_date), count(DISTINCT home_franchise) FROM core.fct_game").fetchone()
    franchises = con.execute("SELECT count(*) FROM core.dim_franchise").fetchone()[0]
    summary = {
        "raw_rows": raw_rows,
        "games": fact[0],
        "first_game": fact[1].isoformat(),
        "last_game": fact[2].isoformat(),
        "franchises": franchises,
        "quality_checks": {c.name: c.failures for c in checks},
        "models": models,
        "mart_rows": marts,
        "seconds": round(time.perf_counter() - t0, 2),
    }
    (out / "run_summary.json").write_text(json.dumps(summary, indent=2))
    con.close()
    return summary


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--force-download", action="store_true")
    a = p.parse_args()
    print(json.dumps(run(force=a.force_download), indent=2))


if __name__ == "__main__":
    main()
