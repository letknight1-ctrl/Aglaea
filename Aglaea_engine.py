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
    "cs_post_15_share",
    "damage_share",
    "gold_share",
}

#Formatting Types & Labels for data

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
     "gold_spent_rating": ("Gold % Rating (vs 50%)", "signed_f2"),
     "gold_spent_difference": ("Gold Spent Diff %", "signed_pct"),
     "early_game_rating": ("Early Game Rating", "f2"),
     "mid_late_rating": ("Mid/Late Rating", "signed_f2"),
     "gold_diff_15": ("Gold Diff @ 15", "signed_int"),
     "first_tower_rate": ("First Tower %", "pct"),
     "first_to_three_towers_rate": ("First to 3 Towers %", "pct"),
     "turret_plates_destroyed": ("Turret Plates / Game", "f1"),
     "rift_herald_rate": ("Rift Herald %", "pct"),
     "grub_control_rate": ("Void Grub Control %", "pct"),
     "first_dragon_rate": ("First Dragon %", "pct"),
     "dragon_control_rate": ("Dragon Control %", "pct"),
     "elder_dragon_rate": ("Elder Dragon %", "pct"),
     "first_baron_rate": ("First Baron %", "pct"),
     "baron_control_rate": ("Baron Control %", "pct"),
     "lane_control": ("Lane CS Control %", "pct"),
     "jungle_control": ("Jungle CS Control %", "pct"),

     #Player
     "counter_pickrate": ("Counter-Pick %", "pct"),
     "kill_participation": ("Kill Participation %", "pct"),
     "team_kills_share": ("Team Kill Share %", "pct"),
     "team_deaths_share": ("Team Death Share %", "pct"),
     "gold_diff_10": ("Gold Diff @ 10", "signed_f1"),
    "xp_diff_10": ("XP Diff @ 10", "signed_f1"),
    "cs_diff_10": ("CS Diff @ 10", "signed_f2"),
    "cspm": ("CS / Min", "f2"),
    "cs_post_15_share": ("CS Share Post-15 %", "pct"),
    "damage_per_minute": ("Damage / Min (DPM)", "f1"),
    "damage_share": ("Damage Share %", "pct"),
    "team_damage_post_15_share": ("Post-15 DMG Share %", "pct"),
    "turret_damage_per_game": ("Turret DMG / Game", "int"),
    "average_gold_per_minute": ("Gold / Min (GPM)", "f1"),
    "gold_share": ("Gold Share %", "pct"),
    "neutral_objectives_stolen": ("Objectives Stolen", "int"),

    #Champion 
    "pick_rate": ("Pick Rate %", "pct"),
    "pick_rate_role": ("Role Pick Rate %", "pct"),
    "ban_rate": ("Ban Rate %", "pct"),
    "pick_ban_rate": ("Presence (P+B) %", "pct"),
    "death_share": ("Death Share %", "pct"),
}

# Common abbreviations
TEAM_ALIASES: dict[str, str] = {
    "blg": "Bilibili Gaming",
    "bilibili": "Bilibili Gaming",
    "hle": "Hanwha Life Esports",
    "hanwha": "Hanwha Life Esports",
    "hanwha life": "Hanwha Life Esports",
    "kc": "Karmine Corp",
    "karmine": "Karmine Corp",
    "karminecorp": "Karmine Corp",
    "geng": "Gen.G",
    "gen g": "Gen.G",
    "gen": "Gen.G",
    "gg": "Gen.G",
    "tl": "Team Liquid",
    "liquid": "Team Liquid",
    "g2": "G2 Esports",
    "tes": "Top Esports",
    "top esports": "Top Esports",
    "ig": "Invictus Gaming",
    "invictus": "Invictus Gaming",
    "dk": "Dplus Kia",
    "dplus": "Dplus Kia",
    "dplus kia": "Dplus Kia",
    "damwon": "Dplus Kia",
    "al": "Anyone's Legend",
    "anyones legend": "Anyone's Legend",
    "cfo": "CTBC Flying Oyster",
    "ctbc": "CTBC Flying Oyster",
    "flying oyster": "CTBC Flying Oyster",
    "tsw": "Team Secret Whales",
    "secret whales": "Team Secret Whales",
    "mkoi": "Movistar KOI",
    "koi": "Movistar KOI",
    "movistar": "Movistar KOI",
    "c9": "Cloud9",
    "cloud 9": "Cloud9",
    "dcg": "Deep Cross Gaming",
    "deep cross": "Deep Cross Gaming",
    "mvk": "MVK Esports",
    "fur": "FURIA",
    "los": "LØS",
    "los grandes": "LØS",
    "t1": "T1",
    "skt": "T1",
    "lyon": "LYON",
}

CHAMP_ALIASES: dict[str, str] = {
    
    "j4": "Jarvan IV",
    "jarvan": "Jarvan IV",
    "jarvan 4": "Jarvan IV",
    "asol": "Aurelion Sol",
    "tf": "Twisted Fate",
    "mf": "Miss Fortune",
    "mundo": "Dr. Mundo",
    "dr mundo": "Dr. Mundo",
    "tk": "Tahm Kench",
    "tahm": "Tahm Kench",
    "lee": "Lee Sin",
    "xin": "Xin Zhao",
    "renata": "Renata Glasc",
    "cass": "Cassiopeia",
    "cassio": "Cassiopeia",
    "kaisa": "Kai'Sa",
    "khazix": "Kha'Zix",
    "ksante": "K'Sante",
    "reksai": "Rek'Sai",
    "belveth": "Bel'Veth",
    "chogath": "Cho'Gath",
    "kogmaw": "Kog'Maw",
    "lb": "LeBlanc",
    "gp": "Gangplank",
    "ez": "Ezreal",
    "noc": "Nocturne",
    "sej": "Sejuani",
    "ww": "Warwick",
    "ali": "Alistar",
    "naut": "Nautilus",
    "leo": "Leona",
    "rakan": "Rakan",
    "panth": "Pantheon",
    "wk": "Wukong",
    "wu": "Wukong",
    "ori": "Orianna",
    "az": "Azir",
    "cait": "Caitlyn",
    "varus": "Varus",
    "jinx": "Jinx",
    "luc": "Lucian",
    "xayah": "Xayah",
    "aph": "Aphelios",
    "cam": "Camille",
    "renek": "Renekton",
    "aatrox": "Aatrox",
    "gnar": "Gnar",
    "rumble": "Rumble",
    "ambi": "Ambessa",
    "yunara": "Yunara",
}


ROLE_ALIASES: dict[str, str] = {
    "top": "Top",
    "toplane": "Top",
    "toplaner": "Top",
    "top laner": "Top",
    "top lane": "Top",
    "jungle": "Jungle",
    "jg": "Jungle",
    "jng": "Jungle",
    "jungler": "Jungle",
    "mid": "Middle",
    "middle": "Middle",
    "midlane": "Middle",
    "midlaner": "Middle",
    "mid laner": "Middle",
    "mid lane": "Middle",
    "adc": "ADC",
    "ad carry": "ADC",
    "bot": "ADC",
    "botlane": "ADC",
    "botlaner": "ADC",
    "bot laner": "ADC",
    "bot lane": "ADC",
    "bottom": "ADC",
    "marksman": "ADC",
    "support": "Support",
    "supp": "Support",
    "sup": "Support",
    "supporter": "Support",
}


REGIONS = ["LCK", "LPL", "LEC", "LCS", "LCP", "CBLOL"]

STOPWORDS = {
    "a", "an", "the", "is", "are", "was", "were", "be", "been", "being",
    "what", "who", "which", "where", "when", "why", "how", "many", "much",
    "did", "do", "does", "has", "have", "had", "can", "could", "would",
    "should", "tell", "me", "about", "show", "give", "list", "find", "get",
    "stats", "stat", "statistics", "data", "info", "information", "profile",
    "for", "of", "in", "at", "on", "to", "with", "by", "from", "and", "or",
    "vs", "versus", "compare", "comparison", "between", "than", "more",
    "most", "least", "top", "best", "worst", "highest", "lowest", "longest",
    "shortest", "biggest", "largest", "smallest", "fewest", "leading",
    "worlds", "world", "msi", "2026", "lol", "league", "legends", "stage",
    "main", "play", "playin", "play-in", "combined", "tournament", "event",
    "team", "teams", "player", "players", "champion", "champions", "champ",
    "champs", "role", "position", "all", "their", "them", "they", "its",
    "his", "her", "this", "that", "it", "played", "have", "average", "avg",
    "rate", "share", "diff", "difference", "total", "overall", "per",
    "minute", "game", "games", "number", "score", "record", "won", "win",
    "loss", "losses", "lose", "loses", "only", "never", "ever", "both",
    "region", "regions", "roster", "lineup", "please", "rank", "ranking",
    "rankings", "leaderboard", "number", "one", "two", "three", "five", "ten",
    "good", "bad", "better", "strong", "strongest", "weak", "weakest", "up",
    "out", "also", "any", "some", "over", "under", "minimum", "min", "least",
}