"""Data-quality gate: every check is a SQL query that must return zero offending rows."""
from dataclasses import dataclass

import duckdb

CHECKS = {
    "no_null_keys": "SELECT * FROM raw.games WHERE game_id IS NULL OR team_id IS NULL OR opp_id IS NULL OR date_game IS NULL",
    "two_rows_per_game": "SELECT game_id FROM raw.games GROUP BY game_id HAVING count(*) <> 2",
    "one_original_per_game": "SELECT game_id FROM raw.games GROUP BY game_id HAVING sum(CASE WHEN _iscopy = 0 THEN 1 ELSE 0 END) <> 1",
    "mirror_rows_agree": """
        SELECT a.game_id FROM raw.games a JOIN raw.games b
          ON a.game_id = b.game_id AND a._iscopy = 0 AND b._iscopy = 1
        WHERE a.pts <> b.opp_pts OR a.opp_pts <> b.pts OR a.team_id <> b.opp_id""",
    "points_non_negative": "SELECT * FROM raw.games WHERE pts < 0 OR opp_pts < 0",
    "result_matches_score": """
        SELECT * FROM raw.games
        WHERE (game_result = 'W' AND pts <= opp_pts) OR (game_result = 'L' AND pts >= opp_pts)""",
    "forecast_is_probability": "SELECT * FROM raw.games WHERE forecast < 0 OR forecast > 1",
    "elo_in_sane_range": "SELECT * FROM raw.games WHERE elo_i NOT BETWEEN 800 AND 2000 OR elo_n NOT BETWEEN 800 AND 2000",
    "location_is_known": "SELECT * FROM raw.games WHERE game_location NOT IN ('H', 'A', 'N')",
    "date_parses": "SELECT * FROM raw.games WHERE try_strptime(date_game, '%m/%d/%Y') IS NULL",
}


@dataclass
class CheckResult:
    name: str
    failures: int

    @property
    def passed(self) -> bool:
        return self.failures == 0


def run_checks(con: duckdb.DuckDBPyConnection) -> list[CheckResult]:
    return [CheckResult(n, con.execute(f"SELECT count(*) FROM ({q})").fetchone()[0]) for n, q in CHECKS.items()]


class QualityGateError(RuntimeError):
    pass


def enforce(results: list[CheckResult]) -> None:
    bad = [r for r in results if not r.passed]
    if bad:
        raise QualityGateError("; ".join(f"{r.name}: {r.failures} rows" for r in bad))
