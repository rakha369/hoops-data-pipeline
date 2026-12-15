-- One row per team per game, typed and renamed. Both perspectives kept (team view).
CREATE OR REPLACE TABLE staging.stg_team_games AS
SELECT
    game_id,
    CAST(strptime(date_game, '%m/%d/%Y') AS DATE) AS game_date,
    year_id                                       AS season,
    lg_id                                         AS league,
    is_playoffs = 1                               AS is_playoffs,
    _iscopy = 1                                   AS is_mirror,
    team_id, fran_id AS franchise,
    opp_id,  opp_fran AS opp_franchise,
    pts, opp_pts,
    elo_i AS elo_pre, elo_n AS elo_post,
    opp_elo_i AS opp_elo_pre,
    game_location,
    game_result = 'W'                             AS won,
    forecast                                      AS win_prob
FROM raw.games;
