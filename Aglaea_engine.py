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


