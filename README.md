# Hoops Data Pipeline

An end-to-end batch data pipeline that turns 69 seasons of professional basketball results
(**126,314 raw rows → 63,157 games, 1946–2015**) into a validated DuckDB warehouse and
analytics marts, with a data-quality gate that blocks bad data before it reaches anyone.

Built by **Ammar Yasser Rakha**, Data Engineer, as the data backbone behind RakTech Sports' basketball analysis. Live write-up and charts:
<https://rakha369.github.io/projects/raktech-sports/#data>

## Architecture

```mermaid
flowchart LR
    A[Source CSV<br/>FiveThirtyEight NBA Elo] -->|extract + SHA-256 manifest| B[(raw layer<br/>immutable)]
    B -->|typed load, explicit schema| C[(DuckDB raw.games)]
    C --> Q{10 data-quality checks}
    Q -->|any failure| X[Stop the run]
    Q -->|all pass| S[staging.stg_team_games]
    S --> F[core.fct_game<br/>one row per game]
    S --> D1[core.dim_franchise]
    F --> D2[core.dim_season]
    F --> M[marts.*]
    S --> M
    M --> J[JSON for the dashboard]
    M --> P[Parquet for analysts]
```

| Layer | What happens |
|---|---|
| **Extract** (`pipeline/extract.py`) | Downloads the source once, writes it atomically, records size and SHA-256 in `manifest.json`. |
| **Load** (`pipeline/load.py`) | Loads into DuckDB with an explicit 23-column schema, so types never depend on guessing. |
| **Quality gate** (`pipeline/quality.py`) | Ten SQL checks, each must return zero rows: null keys, exactly two mirrored rows per game, mirrors agree on score, result matches score, probabilities in [0, 1], Elo in range, known venue, parseable dates. One failure stops the run. |
| **Transform** (`sql/`) | Staging (typed team-game view) → core star schema (`fct_game`, `dim_franchise`, `dim_season`) → marts. |
| **Export** (`pipeline/export.py`) | Every mart to JSON and Parquet, plus `run_summary.json` with row counts and check results. |

## Marts

| Mart | Rows | Question it answers |
|---|---|---|
| `team_season` | 1,487 | How did each franchise do each regular season (wins, points, end-of-season Elo)? |
| `home_advantage_by_decade` | 8 | How much is home court worth, and is it shrinking? |
| `forecast_quality_by_decade` | 8 | How often does the Elo favourite win, and how calibrated is it (Brier score)? |
| `scoring_by_season` | 69 | How has scoring changed season by season? |
| `biggest_upsets` | 10 | Which wins had the lowest pre-game win probability? |

## What the data says

- Home teams won **64.8%** of games in the 1980s, falling to **59.5%** in the 2010s; the average home margin fell from 4.51 to 2.88 points.
- The Elo favourite won **67–70%** of games in every decade (Brier score 0.194–0.211).
- Scoring peaked at **237.5 total points per game in 1962** and was **200.0 in 2015**.
- Biggest upset: Dallas beat Houston on 24 April 1993 with a **2.7%** pre-game win probability.

## Engineering notes

- **A real data bug, caught on the first run:** 530 rows carry a quoted comma in `notes`
  (`"at Hartford, CT"`), which breaks naive CSV parsing. The loader sets quoting explicitly,
  and a regression test keeps it fixed.
- **Mirrored rows:** the source stores every game twice (once per team). The fact table keeps
  one row per game (home side first; neutral-site games keep the original row), and a quality
  check proves the two copies agree before they are collapsed.
- **Idempotent:** every model is `CREATE OR REPLACE`; re-running gives the same warehouse.
- **Fast:** a full run, including the 18 MB download, takes about 2–3 seconds on a laptop.
- **CI:** GitHub Actions runs the tests and the full pipeline on every push and weekly, and uploads the marts as an artifact.

## Run it

```bash
pip install -r requirements.txt
python -m pytest -q          # 7 tests: loader, quality gate (good + 4 kinds of bad data), end to end
python -m pipeline.run       # extract → load → validate → transform → export
```

Outputs land in `data/exports/`. The warehouse is `data/warehouse.duckdb`
(query it with `duckdb data/warehouse.duckdb`).

## Data and licence

Data: [FiveThirtyEight NBA Elo](https://github.com/fivethirtyeight/data/tree/master/nba-elo),
licensed CC BY 4.0. Franchise names follow the source's franchise IDs (for example, the
1993 Seattle SuperSonics appear under the Thunder franchise). Code: MIT.
