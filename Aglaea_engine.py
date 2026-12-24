from __future__ import annotations

import csv
import difflib
import re
import statistics
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any 

SCOPE_LABELS = {
    "auto": "Auto-Detect",
    "worlds_combined": "Worlds 2026 (Combined)",
    "worlds_main": "Worlds 2026 (Main Stage)",
    "worlds_play_in": "Worlds 2026 (Play-In)",
    "msi": "MSI 2026",
    "compare": "MSI vs Worlds 2026",
}

SCOPE_SHORT = {
    "worlds_combined": "Worlds 2026",
    "worlds_main": "Worlds 2026 Main Stage",
    "worlds_play_in": "Worlds 2026 Play-In",
    "msi": "MSI 2026",
}

TEAM_FILES = {
    "worlds_combined": "w_26_teams_combined.csv",
    "worlds_main": "w_26_teams_main.csv",
    "worlds_play_in": "w_26_teams_play_in.csv",
    "msi": "msi_26_teams.csv",
}

PLAYER_FILES = {
    "worlds_combined": "w_26_players_combined.csv",
    "worlds_main": "w_26_players_main.csv",
    "worlds_play_in": "w_26_players_play_in.csv",
    "msi": "msi_26_player.csv",
}

CHAMP_FILES = {
    "worlds_combined": "w_26_champions_combined_by_pos_csv",
    "worlds_main": "w_26_champions_main.csv",
    "worlds_play_in": "w_26_champions_play_in.csv",
    "msi": "msi_26_champions.csv",
}

# Columns that store percentages 

TEAM_PCT_COLS = {
    "winrate",
    "gold_spent_difference",
    "first_blood_rate",
    "first_tower_rate",
    "first_to_three_towers_rate",
    "rift_herald_rate",
    "grub_control_rate",
    "first_dragon_rate",
    "dragon_control_rate",
    "elder_dragon_rate",
    "first_baron_rate",
    "baron_control_rate",
    "lane_control",
    "jungle_control",
}

PLAYER_PCT_COLS = {
    "winrate",
    "counter_pickrate",
    "kill_participation",
    "team_kills_share",
    "team_death_share",
    "first_blood_rate",
    "cs_post_15_share",
    "damage_share",
    "team_damage_post_15_share",
    "gold_share"
}

CHAMP_PCT_COLS = {
    "picks_rate",
    "pick_rate_role",
    "ban_rate",
    "pick_ban_rate",
    "winrate",
    "counter_pickrate",
    "kill_participation",
    "death_share",
    "first_blood_rate",
    "cs_post_15_share"
    "damage_share",
    "gold_share"
}

#Formatting Types & Labels

METRIC_META: dict[str, tuple[str,str]] = {

    #General
    "games_played": ("Game Played", "int"),
    "wins": ("Wins", "int"),
    "loses": ("Loses", "int"),
    "winrate": ("Win Rate", "pct"),
    "kills": ("Kills", "int"),
    "deaths": ("Deaths", "int"),
    "assists": ("Assists", "int"),
    "kd": ("K/D Ratio", "f2"),
    "kda": ("KDA", "f2"),
    "first_blood_rate": ("First Blood %", "pct"),
    "wards_per_minute": ("Wards / Min", "f2"),
    "control_wards_per_minute": ("Control Wards / Min", "f2"),
     "wards_cleared_per_minute": ("Wards Cleared / Min", "f2"),

     #Team
     "average_game_duration": ("Avg Game Duration", "min"),
     "combined_kills_per_minute": ("Combined Kills / Min", "f2"),

     
}
