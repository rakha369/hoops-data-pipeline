import csv
import json
import shutil
from pathlib import Path

import duckdb
import pytest

from pipeline.load import load_raw
from pipeline.quality import QualityGateError, enforce, run_checks
from pipeline.run import run

FIXTURE = Path(__file__).parent / "fixtures" / "sample.csv"


@pytest.fixture
def con():
    c = duckdb.connect()
    yield c
    c.close()


def test_load_keeps_quoted_commas(con):
    assert load_raw(con, FIXTURE) == 8
    notes = con.execute("SELECT notes FROM raw.games WHERE notes IS NOT NULL").fetchall()
    assert notes and all("," in n[0] for n in notes)  # "at Hartford, CT" stays one field


def test_clean_sample_passes_every_check(con):
    load_raw(con, FIXTURE)
    results = run_checks(con)
    assert all(r.passed for r in results), [r for r in results if not r.passed]


def _broken_copy(tmp_path, mutate):
    rows = list(csv.reader(FIXTURE.open()))
    mutate(rows)
    out = tmp_path / "broken.csv"
    with out.open("w", newline="") as f:
        csv.writer(f).writerows(rows)
    return out


@pytest.mark.parametrize("mutate,check", [
    (lambda r: r.pop(2), "two_rows_per_game"),                               # drop a mirror row
    (lambda r: r[1].__setitem__(10, "999"), "mirror_rows_agree"),             # score disagrees with mirror
    (lambda r: r[1].__setitem__(21, "1.7"), "forecast_is_probability"),       # impossible probability
    (lambda r: r[1].__setitem__(20, "W"), "result_matches_score"),            # result contradicts score
])
def test_gate_catches_bad_data(con, tmp_path, mutate, check):
    load_raw(con, _broken_copy(tmp_path, mutate))
    results = {r.name: r for r in run_checks(con)}
    assert not results[check].passed
    with pytest.raises(QualityGateError):
        enforce(list(results.values()))


def test_end_to_end_on_sample(tmp_path):
    summary = run(csv=FIXTURE, db=tmp_path / "w.duckdb", out=tmp_path / "out")
    assert summary["raw_rows"] == 8
    assert summary["games"] == 4                      # mirrors collapse to one fact row per game
    assert all(v == 0 for v in summary["quality_checks"].values())
    upsets = json.loads((tmp_path / "out" / "biggest_upsets.json").read_text())
    assert upsets == sorted(upsets, key=lambda r: r["winner_prob"])
    assert (tmp_path / "out" / "team_season.parquet").exists()
