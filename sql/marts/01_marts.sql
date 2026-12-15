-- Analytics marts consumed by the dashboard.
CREATE OR REPLACE TABLE marts.team_season AS
SELECT franchise, season, league,
       count(*)                          AS games,
       count(*) FILTER (WHERE won)       AS wins,
       round(avg(won::INT), 3)           AS win_pct,
       round(avg(pts), 1)                AS ppg,
       round(avg(opp_pts), 1)            AS opp_ppg,
       round(arg_max(elo_post, game_date), 0) AS elo_end
FROM staging.stg_team_games
WHERE NOT is_playoffs
GROUP BY franchise, season, league;

CREATE OR REPLACE TABLE marts.home_advantage_by_decade AS
SELECT (season // 10) * 10              AS decade,
       count(*)                          AS games,
       round(avg(home_won::INT), 3)      AS home_win_pct,
       round(avg(home_pts - away_pts), 2) AS avg_home_margin
FROM core.fct_game
WHERE NOT is_neutral AND league = 'NBA'
GROUP BY decade ORDER BY decade;

CREATE OR REPLACE TABLE marts.forecast_quality_by_decade AS
SELECT (season // 10) * 10 AS decade,
       count(*)            AS games,
       round(avg(((home_win_prob >= 0.5) = home_won)::INT), 3)        AS favourite_win_rate,
       round(avg(power(home_win_prob - home_won::INT, 2)), 4)         AS brier_score
FROM core.fct_game
WHERE league = 'NBA'
GROUP BY decade ORDER BY decade;

CREATE OR REPLACE TABLE marts.scoring_by_season AS
SELECT season, round(avg(home_pts + away_pts), 1) AS avg_total_points, count(*) AS games
FROM core.fct_game
WHERE league = 'NBA' AND NOT is_playoffs
GROUP BY season ORDER BY season;

CREATE OR REPLACE TABLE marts.biggest_upsets AS
SELECT game_date, season, is_playoffs,
       CASE WHEN home_won THEN home_team ELSE away_team END           AS winner_code,
       CASE WHEN home_won THEN away_team ELSE home_team END           AS loser_code,
       CASE WHEN home_won THEN home_franchise ELSE away_franchise END AS winner,
       CASE WHEN home_won THEN away_franchise ELSE home_franchise END AS loser,
       CASE WHEN home_won THEN home_pts ELSE away_pts END             AS winner_pts,
       CASE WHEN home_won THEN away_pts ELSE home_pts END             AS loser_pts,
       round(CASE WHEN home_won THEN home_win_prob ELSE 1 - home_win_prob END, 3) AS winner_prob
FROM core.fct_game
WHERE league = 'NBA'
ORDER BY winner_prob ASC, game_date
LIMIT 10;
