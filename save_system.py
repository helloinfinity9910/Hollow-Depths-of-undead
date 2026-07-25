"""
systems/save_system.py
Persists progression (Stats) and achievement unlock state to a JSON
file so achievements and currency survive between play sessions.
Deliberately does not save level/enemy state — this is a lightweight
"meta progression" save, not a full checkpoint system.
"""

import json
import os
from constants import SAVE_PATH


def save_game(stats, achievement_tracker):
    data = {
        "stats": stats.to_dict(),
        "achievements": achievement_tracker.to_dict(),
    }
    try:
        with open(SAVE_PATH, "w") as f:
            json.dump(data, f, indent=2)
        return True
    except OSError:
        return False


def load_game():
    """Returns (stats_dict, achievements_dict) or (None, None) if no save exists."""
    if not os.path.exists(SAVE_PATH):
        return None, None
    try:
        with open(SAVE_PATH, "r") as f:
            data = json.load(f)
        return data.get("stats"), data.get("achievements")
    except (OSError, json.JSONDecodeError):
        return None, None
