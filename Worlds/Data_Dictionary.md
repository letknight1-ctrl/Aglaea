# Worlds 2026 Dataset - Data Dictionary

Coverage: League of Legends Worlds 2026, **Play-In Stage and Main Stage combined** into a single record per team / player / champion. The dataset covers 19 teams and 98 games (22 Play-In + 76 Main Stage). All percentage values are expressed as percentages (0-100), not decimals, and numeric values are rounded to 2 decimals.

| File | Rows | Granularity |
|----------|----------|----------|
| w_26_teams_combined.csv | 19 | One row per team |
| w_26_players_combined.csv | 96 | One row per player (team + position) |
| w_26_champions_combined_by_pos.csv | 123 | One row per champion and position |
| w_26_team_logos.csv | 19 | One row per team |

---

## w_26_teams_combined.csv

| Column | Description |
|----------|----------|
| team | Team name |
| games_played | Total number of games played |
| wins | Total wins |
| loses | Total losses |
| kills | Total team kills |
| deaths | Total team deaths |
| winrate | Win percentage (wins / games_played) |
| kd | Kill-to-death ratio (kills / deaths) |
| average_game_duration | Average game duration in minutes |
| combined_kills_per_minute | Combined kills per minute by both teams |
| gold_percent_rating | Average share of the game's total gold, expressed relative to an even 50% split (percentage points; positive = above 50%, negative = below) |
| gold_spent_difference | Average gold spent percentage difference versus opponents (percentage points) |
| early_game_rating | Composite metric measuring early game performance (higher = stronger early game; observed range roughly 29 to 63) |
| mid_late_rating | Composite metric measuring mid and late game performance (higher = stronger; observed range roughly -50 to 18). On a different scale from early_game_rating, so the two are not directly comparable |
| gold_diff_15 | Average gold difference at 15 minutes versus the opposing team |
| first_blood_rate | Percentage of games securing First Blood |
| first_tower_rate | Percentage of games securing the first tower |
| first_to_three_towers_rate | Percentage of games reaching three towers before opponents |
| turret_plates_destroyed | Turret plates destroyed, as published by the source (PPG metric) |
| rift_herald_rate | Percentage of Rift Heralds secured |
| grub_control_rate | Percentage of Void Grubs secured |
| first_dragon_rate | Percentage of games securing the first dragon |
| dragon_control_rate | Percentage of elemental dragons secured (excludes Elder) |
| elder_dragon_rate | Percentage of Elder Dragons secured |
| first_baron_rate | Percentage of games securing the first Baron Nashor |
| baron_control_rate | Percentage of Barons secured |
| lane_control | Average share of the game's total lane CS (50% = even split) |
| jungle_control | Average share of the game's total jungle CS (50% = even split) |
| wards_per_minute | Wards placed per minute |
| control_wards_per_minute | Control wards placed per minute |
| wards_cleared_per_minute | Enemy wards cleared per minute |

---

## w_26_players_combined.csv

| Column | Description |
|----------|----------|
| player | Player name |
| team | Team name |
| position | Role played (Top, Jungle, Middle, ADC, Support) |
| games_played | Total games played |
| kills | Total kills |
| deaths | Total deaths |
| assists | Total assists |
| kda | Kill/Death/Assist ratio ((kills + assists) / deaths) |
| winrate | Match win percentage in the games the player played |
| counter_pickrate | Percentage of games played as a counter-pick |
| neutral_objectives_stolen | Total neutral objectives stolen from the opponent team |
| kill_participation | Percentage of team kills a player participated in (kill or assist) |
| team_kills_share | Player's share of team's kills |
| team_deaths_share | Player's share of team's deaths |
| first_blood_rate | Percentage of games securing First Blood kill or assist |
| gold_diff_10 | Average gold difference at 10 minutes versus the opposing player in the same role |
| xp_diff_10 | Average experience difference at 10 minutes versus the opposing player in the same role |
| cs_diff_10 | Average creep score difference at 10 minutes versus the opposing player in the same role |
| cspm | Creep score per minute |
| cs_post_15_share | Share of team's total CS after 15 minutes |
| damage_per_minute | Average damage dealt to champions per minute |
| damage_share | Share of total team damage to champions |
| team_damage_post_15_share | Share of total team damage to champions after 15 minutes |
| turret_damage_per_game | Turret damage per game |
| average_gold_per_minute | Average gold earned per minute |
| gold_share | Share of team's total gold earned (excluding inherent gold generation) |
| wards_per_minute | Wards placed per minute |
| control_wards_per_minute | Control wards placed per minute |
| wards_cleared_per_minute | Enemy wards cleared per minute |

---

## w_26_champions_combined_by_pos.csv

One row per champion **and position**, so a champion played in several roles appears on several rows.

| Column | Description |
|----------|----------|
| champion | Champion name |
| pos | Role the champion was played in (Top, Jungle, Middle, ADC, Support). `-` marks a ban-only row: a champion that was banned but never picked in either stage (see Notes) |
| games_played | Total games played on the champion in this role |
| kills | Total kills recorded on the champion in this role |
| deaths | Total deaths recorded on the champion in this role |
| assists | Total assists recorded on the champion in this role |
| pick_rate | Percentage of all tournament games (98) in which the champion was picked in this role |
| ban_rate | Percentage of all tournament games in which the champion was banned. Champion-level: the same value appears on every role row of the champion |
| pick_ban_rate | Combined pick and ban presence rate: (picks in all roles + bans) / games. Champion-level: the same value appears on every role row of the champion, so do not sum it across rows |
| winrate | Win percentage when picked in this role |
| counter_pickrate | Percentage of games played as a counter-pick |
| kda | Kill/Death/Assist ratio ((kills + assists) / deaths) |
| kill_participation | Weighted average kill participation |
| death_share | Weighted average share of team's deaths |
| first_blood_rate | Weighted average percentage of games securing First Blood kill or assist |
| gold_diff_10 | Weighted average gold difference at 10 minutes |
| xp_diff_10 | Weighted average experience difference at 10 minutes |
| cs_diff_10 | Weighted average creep score difference at 10 minutes |
| cspm | Weighted average creep score per minute |
| cs_share_post_15 | Weighted average share of team's total CS after 15 minutes |
| damage_per_minute | Weighted average champion damage per minute |
| damage_share | Weighted average share of team damage |
| gold_share | Weighted average share of team gold |
| wards_per_minute | Weighted average wards placed per minute |
| wards_cleared_per_minute | Weighted average wards cleared per minute |

---

## w_26_team_logos.csv

Team metadata for visuals. Note that the column headers are capitalised (Team, Region, TeamColor, LogoURL), unlike the snake_case headers of the other tables.

| Column | Description |
|----------|----------|
| team | Team name. Matches `team` in the teams and players tables (join key) |
| region | Team's league / qualifying region (LCK, LPL, LEC, LCS, LCP, CBLOL) |
| teamcolor | Team's primary brand color as a hex code (#RRGGBB) |
| logourl | Direct URL to the team's logo image. External links, mostly hosted on Liquipedia, so they may change or break over time |

---

## Notes

- All statistics originate from Oracle's Elixir tournament data, verified and complemented with Liquipedia (team regions, colors and logos).
- Play-In and Main Stage records were merged into one row per team / player / champion-position:
  - **Summed:** games_played, wins, loses, kills, deaths, assists and neutral_objectives_stolen.
  - **Recomputed from the summed totals:** winrate (teams), kd (teams) and kda (players and champions).
  - **Reconstructed from counts:** player winrate and counter_pickrate (stage percentages are published as whole numbers, so wins and counter-picks are estimated per stage, rounded to whole games, then summed).
  - **Games-played weighted averages:** all other rates, shares, differentials and per-minute / per-game metrics. For rate-type metrics (e.g. kill participation, damage per minute) this is an approximation, since the source does not provide the weights needed for an exact merge.
- Champion pick, ban and pick+ban rates are rebuilt from counts over all 98 games, not averaged across stages.
- Ban-only rows (`pos` = `-`): champions that were banned but never picked in either stage. They have games_played, kills, deaths and assists of 0, and the remaining stat columns are blank (no games, so no stats). Champions that were picked at least once do not get a ban-only row; their bans are included in ban_rate and pick_ban_rate.
- Percentage values are represented as percentages rather than decimals.
- Gold, experience, and creep score differential statistics are measured relative to the opposing player (players) or opposing team (teams) at the stated minute (10 or 15) unless otherwise specified.
- Join keys: `team` (teams, players, logos); `champion` + `pos` identify a champions row.
