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

# Ordered from more specific phrases to shorter ones during matching.
METRIC_PATTERNS: list[tuple[str, str, str]] = [
    # Team-specific
    ("first to three towers", "team", "first_to_three_towers_rate"),
    ("first to 3 towers", "team", "first_to_three_towers_rate"),
    ("first 3 towers", "team", "first_to_three_towers_rate"),
    ("combined kills per minute", "team", "combined_kills_per_minute"),
    ("combined kills", "team", "combined_kills_per_minute"),
    ("kills per minute", "team", "combined_kills_per_minute"),
    ("kpm", "team", "combined_kills_per_minute"),
    ("bloodiest", "team", "combined_kills_per_minute"),
    ("average game duration", "team", "average_game_duration"),
    ("avg game duration", "team", "average_game_duration"),
    ("game duration", "team", "average_game_duration"),
    ("game length", "team", "average_game_duration"),
    ("game time", "team", "average_game_duration"),
    ("duration", "team", "average_game_duration"),
    ("longest game", "team", "average_game_duration"),
    ("shortest game", "team", "average_game_duration"),
    ("fastest game", "team", "average_game_duration"),
    ("slowest game", "team", "average_game_duration"),
    ("early game rating", "team", "early_game_rating"),
    ("early game", "team", "early_game_rating"),
    ("mid late rating", "team", "mid_late_rating"),
    ("mid/late rating", "team", "mid_late_rating"),
    ("mid-late rating", "team", "mid_late_rating"),
    ("late game rating", "team", "mid_late_rating"),
    ("mid late", "team", "mid_late_rating"),
    ("mid-late", "team", "mid_late_rating"),
    ("late game", "team", "mid_late_rating"),
    ("gold percent rating", "team", "gold_percent_rating"),
    ("gold % rating", "team", "gold_percent_rating"),
    ("gold spent difference", "team", "gold_spent_difference"),
    ("gold spent diff", "team", "gold_spent_difference"),
    ("gold spent", "team", "gold_spent_difference"),
    ("gold diff 15", "team", "gold_diff_15"),
    ("gold diff at 15", "team", "gold_diff_15"),
    ("gold diff @15", "team", "gold_diff_15"),
    ("gold diff @ 15", "team", "gold_diff_15"),
    ("gd15", "team", "gold_diff_15"),
    ("gd@15", "team", "gold_diff_15"),
    ("gd 15", "team", "gold_diff_15"),
    ("first tower", "team", "first_tower_rate"),
    ("first turret", "team", "first_tower_rate"),
    ("turret plates", "team", "turret_plates_destroyed"),
    ("tower plates", "team", "turret_plates_destroyed"),
    ("plates destroyed", "team", "turret_plates_destroyed"),
    ("plates", "team", "turret_plates_destroyed"),
    ("rift herald", "team", "rift_herald_rate"),
    ("herald control", "team", "rift_herald_rate"),
    ("herald rate", "team", "rift_herald_rate"),
    ("herald", "team", "rift_herald_rate"),
    ("void grub", "team", "grub_control_rate"),
    ("grub control", "team", "grub_control_rate"),
    ("grubs", "team", "grub_control_rate"),
    ("grub", "team", "grub_control_rate"),
    ("elder dragon", "team", "elder_dragon_rate"),
    ("elder rate", "team", "elder_dragon_rate"),
    ("elder", "team", "elder_dragon_rate"),
    ("first dragon", "team", "first_dragon_rate"),
    ("first drake", "team", "first_dragon_rate"),
    ("dragon control", "team", "dragon_control_rate"),
    ("dragon rate", "team", "dragon_control_rate"),
    ("drake control", "team", "dragon_control_rate"),
    ("dragon", "team", "dragon_control_rate"),
    ("drake", "team", "dragon_control_rate"),
    ("first baron", "team", "first_baron_rate"),
    ("baron control", "team", "baron_control_rate"),
    ("baron rate", "team", "baron_control_rate"),
    ("baron", "team", "baron_control_rate"),
    ("lane control", "team", "lane_control"),
    ("jungle control", "team", "jungle_control"),
    ("kd ratio", "team", "kd"),
    ("k/d ratio", "team", "kd"),
    ("k/d", "team", "kd"),
    ("kd", "team", "kd"),
    ("losses", "team", "loses"),
    ("loses", "team", "loses"),
    ("most wins", "team", "wins"),
    ("wins", "team", "wins"),
    
    # Champion-specific
    ("pick ban rate", "champ", "pick_ban_rate"),
    ("pick/ban rate", "champ", "pick_ban_rate"),
    ("pick ban", "champ", "pick_ban_rate"),
    ("pick/ban", "champ", "pick_ban_rate"),
    ("pick and ban", "champ", "pick_ban_rate"),
    ("p+b", "champ", "pick_ban_rate"),
    ("presence", "champ", "pick_ban_rate"),
    ("ban rate", "champ", "ban_rate"),
    ("banned", "champ", "ban_rate"),
    ("bans", "champ", "ban_rate"),
    ("ban", "champ", "ban_rate"),
    ("pick rate", "champ", "pick_rate"),
    ("most picked", "champ", "games_played"),
    ("picked", "champ", "games_played"),
    ("popular", "champ", "pick_ban_rate"),
    ("death share", "any", "death_share"),
    
    # Player-specific
    ("neutral objectives stolen", "player", "neutral_objectives_stolen"),
    ("objectives stolen", "player", "neutral_objectives_stolen"),
    ("objective steals", "player", "neutral_objectives_stolen"),
    ("steals", "player", "neutral_objectives_stolen"),
    ("stole", "player", "neutral_objectives_stolen"),
    ("stolen", "player", "neutral_objectives_stolen"),
    ("turret damage", "player", "turret_damage_per_game"),
    ("tower damage", "player", "turret_damage_per_game"),
    ("post 15 damage", "player", "team_damage_post_15_share"),
    ("post-15 damage", "player", "team_damage_post_15_share"),
    ("damage post 15", "player", "team_damage_post_15_share"),
    ("gold per minute", "player", "average_gold_per_minute"),
    ("gpm", "player", "average_gold_per_minute"),
    ("team kill share", "player", "team_kills_share"),
    ("kill share", "player", "team_kills_share"),
    ("team death share", "player", "team_deaths_share"),
    ("death share", "player", "team_deaths_share"),
    ("cs post 15", "any", "cs_post_15_share"),
    ("cs share post 15", "any", "cs_post_15_share"),
    ("cs share", "any", "cs_post_15_share"),
    
    # Shared Player/Champion
    ("damage per minute", "any", "damage_per_minute"),
    ("dpm", "any", "damage_per_minute"),
    ("damage share", "any", "damage_share"),
    ("dmg share", "any", "damage_share"),
    ("dmg%", "any", "damage_share"),
    ("damage", "any", "damage_per_minute"),
    ("dmg", "any", "damage_per_minute"),
    ("gold share", "any", "gold_share"),
    ("gold%", "any", "gold_share"),
    ("gold diff 10", "any", "gold_diff_10"),
    ("gold diff at 10", "any", "gold_diff_10"),
    ("gold diff @10", "any", "gold_diff_10"),
    ("gd10", "any", "gold_diff_10"),
    ("gd@10", "any", "gold_diff_10"),
    ("gd 10", "any", "gold_diff_10"),
    ("xp diff 10", "any", "xp_diff_10"),
    ("xp diff at 10", "any", "xp_diff_10"),
    ("xp diff", "any", "xp_diff_10"),
    ("xpd10", "any", "xp_diff_10"),
    ("xpd@10", "any", "xp_diff_10"),
    ("xpd", "any", "xp_diff_10"),
    ("cs diff 10", "any", "cs_diff_10"),
    ("cs diff at 10", "any", "cs_diff_10"),
    ("cs diff", "any", "cs_diff_10"),
    ("csd10", "any", "cs_diff_10"),
    ("csd@10", "any", "cs_diff_10"),
    ("csd", "any", "cs_diff_10"),
    ("cs per minute", "any", "cspm"),
    ("cs/min", "any", "cspm"),
    ("cspm", "any", "cspm"),
    ("cs", "any", "cspm"),
    ("kill participation", "any", "kill_participation"),
    ("kp%", "any", "kill_participation"),
    ("kp", "any", "kill_participation"),
    ("counter pick", "any", "counter_pickrate"),
    ("counter-pick", "any", "counter_pickrate"),
    ("counterpick", "any", "counter_pickrate"),
    ("kda", "any", "kda"),
    ("assists", "any", "assists"),
    ("assist", "any", "assists"),
    
    # Shared All 3
    ("first blood", "any", "first_blood_rate"),
    ("fb rate", "any", "first_blood_rate"),
    ("fb%", "any", "first_blood_rate"),
    ("control wards cleared", "any", "wards_cleared_per_minute"),
    ("wards cleared", "any", "wards_cleared_per_minute"),
    ("ward clear", "any", "wards_cleared_per_minute"),
    ("control wards", "any", "control_wards_per_minute"),
    ("pink wards", "any", "control_wards_per_minute"),
    ("control ward", "any", "control_wards_per_minute"),
    ("wards per minute", "any", "wards_per_minute"),
    ("wards placed", "any", "wards_per_minute"),
    ("wpm", "any", "wards_per_minute"),
    ("vision", "any", "wards_per_minute"),
    ("wards", "any", "wards_per_minute"),
    ("ward", "any", "wards_per_minute"),
    ("win rate", "any", "winrate"),
    ("winrate", "any", "winrate"),
    ("wr", "any", "winrate"),
    ("kills", "any", "kills"),
    ("kill", "any", "kills"),
    ("deaths", "any", "deaths"),
    ("death", "any", "deaths"),
    ("games played", "any", "games_played"),
    ("most games", "any", "games_played"),
    ("games", "any", "games_played"),
]

#Helpers
def _norm(text: str) -> str: 
    s = text.lower().strip()
    s = s.replace("ø", "o").replace("Ø", "o")
    s = re.sub(r"[^a-z0-9\s]", "", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s

def _norm_tight(text: str) -> str:
    return _norm(text).replace(" ", "")

def _parse_float(raw: str | None) -> float | None:
    if raw is None:
        return None
    s = str(raw).strip()
    if s == "" or s.lower() in {"nan", "null", "none", "-"}:
        return None
    if s.endswith("%"):
        s = s[:-1].strip()
    try:
        return float(s)
    except ValueError:
        return None
    
def fmt_val(val: float | int | None, kind: str = "f2") -> str: 
    if val is None:
        return "N/A"
    if kind == "int":
        return f"{int(round(val)):,}"
    if kind == "signed_int":
        return f"{int(round(val)):+,}"
    if kind == "pct":
        return f"{val:.1f}%"
    if kind == "signed_pct":
        return f"{val:+.1f}%"
    if kind == "f1":
        return f"{val:.1f}"
    if kind == "signed_f1":
        return f"{val:+.1f}"
    if kind == "f2":
        return f"{val:.2f}"
    if kind == "signed_f2":
        return f"{val:+.2f}"
    if kind == "min":
        return f"{val:.1f} min"
    return str(val)
    
def fmt_metric(key: str, val: float | int | None) -> str:
    _, kind = METRIC_META.get(key, (key, "f2"))
    return fmt_val(val, kind)


def metric_label(key: str) -> str:
    return METRIC_META.get(key, (key.replace("_", " ").title(), "f2"))[0]


def _make_table(headers: list[str], rows: list[list[str]], alignments: list[str] | None = None) -> str:
    if not rows:
        return "(no data)"

    cols = len(headers)
    if alignments is None:
        alignments = ["<"] + [">"] * (cols - 1)

    widths = [len(h) for h in headers]
    for r in rows:
        for i, cell in enumerate(r):
            if i < len(widths):
                widths[i] = max(widths[i], len(cell))

    def fmt_row(cells: list[str]) -> str:
        parts = []
        for i, c in enumerate(cells):
            al = alignments[i] if i < len(alignments) else "<"
            parts.append(f"{c:{al}{widths[i]}}")
        return "  ".join(parts)

    sep = "  ".join("-" * w for w in widths)
    out = [fmt_row(headers), sep]
    for r in rows:
        out.append(fmt_row(r))
    return "\n".join(out)

def _extract_word_tokens(text: str) -> list[str]:
    cleaned = text.lower().replace("ø", "o")   
    cleaned = re.sub(r"[^a-z0-9'.\-\s]", " ", cleaned)
    return [t for t in cleaned.split() if t] 

# Response & Context Types
@dataclass
class ChatResponse:
    text: str
    title: str = "Aglaea Stats Answer"
    source: list[str] = field(default_factory = list)
    scope_used: str = ""
    intent: str = "general"
    accent: str = "teal"

@dataclass
class ConversationContext:
    last_scope: str | None = None
    last_entity_type: str | None = None  # "team" | "player" | "champ" | "region"
    last_entity_name: str | None = None
    last_compare_names: list[str] = field(default_factory=list)

#Database Loader & Normalizer
    class AglaeaDatabase:
        def __init__(self, data_dir: Path) -> None:
            self.data_dir = Path(data_dir)
            self.msi_dir = self.data_dir / "MSI"
            self.worlds_dir = self.data_dir / "Worlds"
            
            self.teams: dict[str, list[dict[str, Any]]] = {}
            self.players: dict[str, list[dict[str, Any]]] = {}
            self.champs: dict[str, list[dict[str, Any]]] = {}  
            self.team_meta: dict[str, dict [str, str]] = {}
            self.total_games: dict[str, int] = {}
            self.loaded_files: list[str] = {}
            
             # Lookup indexes
            self.all_team_names: list[str] = []
            self.all_player_names: list[str] = []
            self.all_champ_names: list[str] = []
            self.team_norm_map: dict[str, str] = {}
            self.player_norm_map: dict[str, str] = {}
            self.champ_norm_map: dict[str, str] = {}
            
            self._load_all()
            self._build_indexes()
            
        def _read_csv(self, path: Path) -> list[dict[str, str]]:
            if not path.is_file():
                raise FileNotFoundError(f"Required dataset file not found: {path}")
            self.loaded_files.append(path.name)
            with open(path, encoding="utf-8-sig", newline="") as fh:
                return list(csv.DictReader(fh))
            
        def _load_teams(self, path: Path, scale_decimals: bool) -> list [dict[str, Any]]:
            raw_rows = self._read_csv(path)
            rows: list[dict[str, Any]] = []
            for r in raw_rows:
                d: dict[str, Any] = {"team": r["team"].strip()}
                for col, val in r.items():
                    if col == "team":
                        continue
                    col_clean = col.strip()
                    has_pct = str(val).strip().endswith("&")
                    num = _parse_float(val)
                    if num is not None and col_clean in TEAM_PCT_COLS and scale_decimals and not has_pct:
                        num = round(num * 100.0, 2)
                    d[col_clean] = num
                    
            # Compute winrate if missing (MSI, Worlds Main, Worlds Play-In)
                if d.get("winrate") is None and d.get("get_played"):
                    gp = d["game_played"]
                    wins = d.get("win") or 0
                    d["winrate"] = round((win / gp) * 100.0, 2) if gp > 0 else 0.0
                rows.append(d)
            return rows

        def _load_players(self, path: Path, scale_decimals: bool) -> list[dict[str, Any]]:
            raw_rows = self._read_csv(path)
            rename = {"team_kill_share": "team_kills_share"}
            rows: list[dict[str, Any]] = []
            for r in raw_rows:
                d: dict[str, Any] = {
                    "player": r["player"].strip(),
                    "team": r["team"].strip(),
                    "position": r["position"].strip(),
                }
                for col, val in r.items():
                    if col in ("player", "team", "position"):
                        continue
                    col_clean = rename.get(col.strip(), col.strip())
                    has_pct = str(val).strip().endswith("%")
                    num = _parse_float(val)
                    if num is not None and col_clean in PLAYER_PCT_COLS and scale_decimals and not has_pct:
                        num = round(num * 100.0, 2)
                    d[col_clean] = num 
                rows.append
            return rows 
        
        def _load_champ(self, path: Path, scale_decimals: bool, has_pos: bool) -> list[dict[str, Any]]:
            raw_rows = self._read_csv(path)
            rename = {
                "pick_rate_global": "pick_rate",
                "cs_share_post_15": "cs_post_15_share",
                "cs_percentage_post_15": "cs_post_15_share",
            }
            rows: list[dict[str, Any]] = []
            for r in raw_rows:
                pos = r.get("pos", "ALL").strip() if has_pos else "ALL"
                d: dict[str, Any] = {
                    "champion": r["champion"].strip(),
                    "pos": pos,
                    "ban_only": pos == "-",
                }
                for col, val in r.items():
                    if col in ("champion", "pos"):
                        continue
                    col_clean = rename.get(col.strip(), col.strip())
                    has_pct = str(val).strip().endswith("%")
                    num = _parse_float(val)
                    if num is not None and col_clean in CHAMP_PCT_COLS and scale_decimals and not has_pct:
                        num = round(num * 100.0, 2)
                    d[col_clean] = num
                rows.append(d)
            return rows

        def _load_all(self) -> None:
            self.teams["worlds_combined"] = self._load_teams(self.worlds_dir / TEAM_FILES["worlds_combined"], scale_decimals=False)
            self.teams["worlds_main"] = self._load_teams(self.worlds_dir / TEAM_FILES["worlds_main"], scale_decimals=True)
            self.teams["worlds_play_in"] = self._load_teams(self.worlds_dir / TEAM_FILES["worlds_play_in"], scale_decimals=True)
            self.teams["msi"] = self._load_teams(self.msi_dir / TEAM_FILES["msi"], scale_decimals=False)
            
            self.players["worlds_combined"] = self._load_players(self.worlds_dir / PLAYER_FILES["worlds_combined"], scale_decimals=False)
            self.players["worlds_main"] = self._load_players(self.worlds_dir / PLAYER_FILES["worlds_main"], scale_decimals=True)
            self.players["worlds_play_in"] = self._load_players(self.worlds_dir / PLAYER_FILES["worlds_play_in"], scale_decimals=True)
            self.players["msi"] = self._load_players(self.msi_dir / PLAYER_FILES["msi"], scale_decimals=False)
            
            self.champs["worlds_combined"] = self._load_champs(self.worlds_dir / CHAMP_FILES["worlds_combined"], scale_decimals=False, has_pos=True)
            self.champs["worlds_main"] = self._load_champs(self.worlds_dir / CHAMP_FILES["worlds_main"], scale_decimals=True, has_pos=True)
            self.champs["worlds_play_in"] = self._load_champs(self.worlds_dir / CHAMP_FILES["worlds_play_in"], scale_decimals=True, has_pos=True)
            self.champs["msi"] = self._load_champs(self.msi_dir / CHAMP_FILES["msi"], scale_decimals=False, has_pos=False)
            
            self.team_meta = self._load_logos(self.worlds_dir / "w_26_team_logos.csv")
            
            for sc, rows in self.teams.items():
                self.total_games[sc] = int(round(sum((r.get("games_played") or 0) for r in rows) / 2.0))
                
        def _build_indexes(self) -> None:
            t_set: set[str] = set ()
            p_set: set[str] = set ()
            c_set: set[str] = set ()
            for r in self.teams:
                t_set.add(r["team"])
            for r in self.players[sc]:
                p_set.add(r["player"])
            for r in self.champs[sc]:
                c_set.add(r["champion"])
                
            self.all_team_names = sorted(t_set)
            self.all_player_names = sorted(p_set)
            self.all_champ_names = sorted(c_set)
            
            for name in self.all_team_names:
                self.team_norm_map[_norm(name)] = name
                self.team_norm_map[_norm_tight(name)] = name
            for alias, canon in TEAM_ALIASES.items():
                if canon in t_set:
                    self.team_norm_map[_norm(alias)] = canon
                    self.team_norm_map[_norm_tight(alias)] = canon
                    
            for name in self.all_player_names:
                self.player_norm_map[_norm(name)] = name
                self.player_norm_map[_norm_tight(name)] = name

            for name in self.all_champ_names:
                self.champ_norm_map[_norm(name)] = name
                self.champ_norm_map[_norm_tight(name)] = name
            for alias, canon in CHAMP_ALIASES.items():
                if canon in c_set:
                    self.champ_norm_map[_norm(alias)] = canon
                    self.champ_norm_map[_norm_tight(alias)] = canon
                    
            def get_region(self, team: str) -> str:
                return self.team_meta.get(team, {}).get("region", "")
            
            def get_team(self, name: str, scope: str) -> dict[str, Any] | None:
                for r in self.teams.get(scope, []):
                    if r["team"] == name:
                        return r
                return None
            
            def get_player_rows(self, name: str, scope: str, role: str | None = None) -> list[dict[str, Any]]:
                rows = [r for r in self.champs.get(scope, []) if r["champion"] == name]
                if role and scope != "msi":
                    filtered = [r for r in rows if r["pos"] == role]
                    if filtered:
                        return filtered
                return rows
            
            def get_roster(self, team: str, scope: str) -> list[dict[str, Any]]:
                role_order = {"Top": 0, "Jungle": 1,  "Middle": 2, "ADC": 3, "Support": 4}
                rows = [r for r in self.players.get(scope, []) if r ["team"] == team]
                return sorted(rows, key=lambda r:(role_order.get(r["position"], 99), -(r.get("games_played") or 0)))
            
            def find_team_scopes(self, name: str) -> list[str]:
                return [sc for sc in ("worlds_combined", "worlds_main", "worlds_play_in", "msi") if self.get_team(name,sc)]
            
            def find_player_scopes(self, name: str) -> list[str]:
                return [sc for sc in ("worlds_combined", "worlds_main", "worlds_play_in", "msi") if self.get_player_rows(name, sc)]

            def find_champ_scopes(self, name: str) -> list[str]:
                return [sc for sc in ("worlds_combined", "worlds_main", "worlds_play_in", "msi") if self.get_champ_rows(name, sc)]
            
            def dataset_stats(self) -> dict[str, int]:
                return {
                    "files_loaded": len(self.loaded_files),
                    "worlds_games": self.total_games["worlds_combined"],
                    "worlds_main_games": self.total_games["worlds_main"],
                    "worlds_play_in_games": self.total_games["worlds_play_in"],
                    "msi_games": self.total_games["msi"],
                    "worlds_teams": len(self.teams["worlds_combined"]),
                    "msi_teams": len(self.teams["msi"]),
                    "worlds_players": len(self.players["worlds_combined"]),
                    "msi_players": len(self.players["msi"]),
                    "worlds_champ_rows": len(self.champs["worlds_combined"]),
                    "msi_champs": len(self.champs["msi"]),
        }
                
#Chatbot Engine

class AglaeaChatbot:
    def __init__(self, db: AglaeaDatabase) -> None:
        self.db = db
        self.ctx = ConversationContext()
        
    def reset_context(self) -> None:
        self.ctx = ConversationContext()
        
    def _detect_scope(self, q_low: str, ui_scope: str) -> tuple[str, bool]:
        has_msi = bool(re.search(r"\bmsi\b", q_low))
        has_worlds = bool(re.search(r"\bworlds?\b", q_low))
        has_play_in = bool(re.search(r"\bplay[\s\-]?ins?\b", q_low))
        has_main = bool(re.search(r"\b(main stage|main event|swiss|knockouts?|playoffs?|elimination)\b", q_low))
        
        if has_msi and has_worlds:
            return "compare", True
        if has_msi:
            return "msi", True
        if has_play_in:
            return "worlds_play_in", True
        if has_main:
            return "worlds_main", True
        if has_worlds:
            return "worlds_combined", True
        
        if ui_scope and ui_scope != "auto":
            return ui_scope, False
        return "worlds_combined", False
    
    def _detect_role(self, q_low: str) -> str | None:
        for alias in sorted(ROLE_ALIASES.keys(), key=len, reverse=True):
            if re.search(rf"(?<![a-z0-9]){re.escape(alias)}(?![a-z0-9])", q_low):
                return ROLE_ALIASES[alias]
        return None
    
    def _detect_region(self, q_low: str) -> str | None:
        for reg in REGIONS:
            if re.search(rf"(?<![a-z0-9]){reg.lower()}(?![a-z0-9])", q_low):
                return reg
        return None
    
    def _detect_limit(self, q_low: str, default: int = 5) -> int:
        m = re.search(r"\b(?:top|bottom|best|worst|first|last)\s+(\d{1,2})\b", q_low)
        if m:
            return max(1, min(25, int(m.group(1))))
        m2 = re.search(r"\b(\d{1,2})\s+(?:teams|players|champions|champs)\b", q_low)
        if m2:
            return max(1, min(25, int(m2.group(1))))
        return default
    
    def _detect_min_games(self, q_low: str) -> int | None:
        m = re.search(r"\b(?:min|minimum|at least)\s+(\d{1,2})\s*games?\b", q_low)
        if m:
            return int(m.group(1))
        m2 = re.search(r"\b(\d{1,2})\+\s*games?\b", q_low)
        if m2:
            return int(m2.group(1))
        return None
    
    def _detect_direction(self, q_low: str) -> bool:
        asc_words = r"\b(lowest|worst|fewest|shortest|fastest|least|bottom|smallest|weakest|died the least|lowest deaths)\b"
        if re.search(asc_words, q_low):
            return False
        return True
    
    def _detect_metric(self, q_low: str) -> tuple[str | None, str | None]:
        for phrase in sorted((p[0] for p in METRIC_PATTERNS), key=len, reverse=True):
            if re.search(rf"(?<![a-z0-9]){re.escape(phrase)}(?![a-z0-9])", q_low):
                for p, dom, key in METRIC_PATTERNS:
                    if p == phrase:
                        return dom, key
        return None, None
    
    def _extract_entities(self, q_raw: str) -> tuple[list[str], list[str], list[str]]:
        q_norm = _norm(q_raw)
        padded = f" {q_norm} "
        
        risky_short = {"on", "all", "top", "mid", "low", "min", "max", "win", "ban", "gg", "al", "los", "c9", "t1", "ig", "dk", "tl", "g2", "kc"}
        found_teams: list[tuple[int, str]] = []
        found_players: list[tuple[int, str]] = []
        found_champs: list[tuple[int, str]] = []
        
    def scan_map(norm_map: dict[str, str], target_lists: list[tuple[int, str]], is_player: bool = False) -> None:
        seen_canon: set[str] = set()
        
        for key in sorted(norm_map.keys(), key=len reverse=True):
            if len(key) < 2:
                continue
            canon = norm_map[key]
            if canon in seen_canon:
                continue
            if key == "on" and is_player:
                 if re.search(r"(?<![A-Za-z0-9])ON(?![A-Za-z0-9])", q_raw):
                     idx = q_raw.find9("ON")
                     target_lists.append((idx, canon))
                     seen_canon.add(canon)
                 continue
            if key == "al" and canon == "Anyone's Legend":
                if not re.search(r"(?<![A-Za-z0-9])AL(?![A-Za-z0-9])", q_raw):
                    continue
            if key == "los" and canon == "LØS":
                if not re.search(r"(?<![A-Za-z0-9])L[ØøOo]S(?![A-Za-z0-9])", q_raw):
                    continue
                if key == "top" and not is_player:
                    continue
                if key == "mid":
                    continue
                pattern = f" {key} "
                pos = padded.find(pattern)
                if pos != -1:
            
            
            
            
             
            
                        
                        
            
        
            