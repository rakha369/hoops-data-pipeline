-- Star schema: one fact row per game, home side first (neutral-site games keep the original row).
CREATE OR REPLACE TABLE core.fct_game AS
SELECT
    g.game_id, g.game_date, g.season, g.league, g.is_playoffs,
    g.game_location = 'N'            AS is_neutral,
    g.team_id  AS home_team, g.franchise     AS home_franchise,
    g.opp_id   AS away_team, g.opp_franchise AS away_franchise,
    g.pts      AS home_pts,  g.opp_pts       AS away_pts,
    g.elo_pre  AS home_elo_pre, g.opp_elo_pre AS away_elo_pre,
    g.win_prob AS home_win_prob,
    g.won      AS home_won
FROM staging.stg_team_games g
WHERE g.game_location = 'H' OR (g.game_location = 'N' AND NOT g.is_mirror);

CREATE OR REPLACE TABLE core.dim_franchise AS
SELECT franchise,
       min(season) AS first_season, max(season) AS last_season,
       count(*)    AS games,
       string_agg(DISTINCT team_id, ', ' ORDER BY team_id) AS team_codes
FROM staging.stg_team_games GROUP BY franchise;

CREATE OR REPLACE TABLE core.dim_season AS
SELECT season, league,
       count(*) FILTER (WHERE NOT is_playoffs) AS regular_games,
       count(*) FILTER (WHERE is_playoffs)     AS playoff_games,
       min(game_date) AS first_game, max(game_date) AS last_game
FROM core.fct_game GROUP BY season, league;
