from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
RAW = DATA / "raw"
WAREHOUSE = DATA / "warehouse.duckdb"
EXPORTS = DATA / "exports"
SQL = ROOT / "sql"

SOURCE_URL = "https://raw.githubusercontent.com/fivethirtyeight/data/master/nba-elo/nbaallelo.csv"
SOURCE_NAME = "nbaallelo.csv"

# Expected raw schema: column -> DuckDB type
RAW_SCHEMA = {
    "gameorder": "INTEGER", "game_id": "VARCHAR", "lg_id": "VARCHAR", "_iscopy": "INTEGER",
    "year_id": "INTEGER", "date_game": "VARCHAR", "seasongame": "INTEGER", "is_playoffs": "INTEGER",
    "team_id": "VARCHAR", "fran_id": "VARCHAR", "pts": "INTEGER", "elo_i": "DOUBLE", "elo_n": "DOUBLE",
    "win_equiv": "DOUBLE", "opp_id": "VARCHAR", "opp_fran": "VARCHAR", "opp_pts": "INTEGER",
    "opp_elo_i": "DOUBLE", "opp_elo_n": "DOUBLE", "game_location": "VARCHAR", "game_result": "VARCHAR",
    "forecast": "DOUBLE", "notes": "VARCHAR",
}
