"""
systems/level_loader.py
Map/level design. Levels are defined as plain data (dicts/lists) in
LEVELS below, then `build_level()` turns that data into real Platform
and Enemy objects. Keeping level layout as data (rather than code that
directly instantiates objects) makes it easy to add new rooms without
touching game logic, and would let you load levels from JSON later
with no change to the rest of the game.
"""

import pygame
from constants import GRAY
from enemies import ENEMY_CLASSES
from pickup import Pickup, PickupKind
from weapons import get_weapon_by_name
from magic import get_spell_by_name


class Platform:
    def __init__(self, x, y, w, h, color=GRAY):
        self.rect = pygame.Rect(x, y, w, h)
        self.color = color

    def draw(self, surf, camera):
        pygame.draw.rect(surf, self.color, camera.apply(self.rect))


# Each level: platforms as (x, y, w, h) tuples, enemies as
# (type_key, x, y, extra_kwargs_dict), player spawn point, and level size
# (used by the camera to clamp scrolling).
LEVELS = {
    "forgotten_hollow": {
        "size": (1400, 540),
        "player_spawn": (100, 400),
        "platforms": [
            (0, 500, 1400, 40),
            (200, 400, 150, 20),
            (450, 320, 150, 20),
            (700, 240, 150, 20),
            (950, 460, 200, 20),
            (1200, 380, 150, 20),
            (-50, 0, 20, 540),
            (1400, 0, 20, 540),
        ],
        "enemies": [
            ("crawler", 300, 470, {"patrol_range": 80}),
            ("crawler", 1000, 430, {"patrol_range": 60}),
            ("flyer", 760, 150, {}),
            ("shooter", 1230, 350, {}),
        ],
        "pickups": [
            {"kind": "currency", "x": 500, "y": 380, "amount": 20},
            {"kind": "health", "x": 780, "y": 200, "amount": 1},
            {"kind": "weapon", "x": 260, "y": 470, "name": "Dual Fangs"},
        ],
        "shop_zone": (140, 460, 60, 40),
        "exit_zone": (1350, 380, 30, 120),
        "next_level": "brute_hall",
        "lore_id": "forgotten_hollow_intro",
    },
    "brute_hall": {
        "size": (1600, 540),
        "player_spawn": (80, 420),
        "platforms": [
            (0, 500, 1600, 40),
            (500, 400, 200, 20),
            (900, 400, 200, 20),
            (-50, 0, 20, 540),
            (1600, 0, 20, 540),
        ],
        "enemies": [
            ("brute", 600, 456, {}),
            ("brute", 1100, 456, {}),
            ("shooter", 1400, 460, {}),
        ],
        "pickups": [
            {"kind": "currency", "x": 950, "y": 380, "amount": 30},
            {"kind": "spell", "x": 550, "y": 380, "name": "Fireball"},
        ],
        "shop_zone": None,
        "exit_zone": (1550, 380, 30, 120),
        "next_level": "sunken_archive",
        "lore_id": "brute_hall_intro",
    },
    "sunken_archive": {
        "size": (1500, 540),
        "player_spawn": (100, 420),
        "platforms": [
            (0, 500, 1500, 40),
            (250, 400, 160, 20),
            (500, 320, 160, 20),
            (800, 400, 160, 20),
            (1100, 320, 160, 20),
            (-50, 0, 20, 540),
            (1500, 0, 20, 540),
        ],
        "enemies": [
            ("hunter", 350, 470, {"patrol_range": 70}),
            ("hunter", 900, 470, {"patrol_range": 90}),
            ("flyer", 650, 200, {}),
            ("shooter", 1200, 460, {}),
        ],
        "pickups": [
            {"kind": "currency", "x": 550, "y": 280, "amount": 25},
            {"kind": "health", "x": 850, "y": 360, "amount": 1},
            {"kind": "spell", "x": 1150, "y": 280, "name": "Piercing Lance"},
        ],
        "shop_zone": (140, 460, 60, 40),
        "exit_zone": (1450, 380, 30, 120),
        "next_level": "throne_of_husks",
        "lore_id": "sunken_archive_intro",
    },
    "throne_of_husks": {
        "size": (1400, 540),
        "player_spawn": (100, 420),
        "platforms": [
            (0, 500, 1400, 40),
            (200, 380, 140, 20),
            (1060, 380, 140, 20),
            (-50, 0, 20, 540),
            (1400, 0, 20, 540),
        ],
        "enemies": [
            ("hunter", 200, 470, {"patrol_range": 50}),
            ("husk_guardian", 650, 436, {}),
        ],
        "pickups": [
            {"kind": "health", "x": 150, "y": 460, "amount": 2},
        ],
        "shop_zone": None,
        "exit_zone": None,
        "next_level": None,
        "lore_id": "throne_of_husks_intro",
    },
}


def _build_pickup(entry):
    kind = entry["kind"]
    x, y = entry["x"], entry["y"]

    if kind == "weapon":
        return Pickup(x, y, PickupKind.WEAPON, get_weapon_by_name(entry["name"]))
    if kind == "spell":
        return Pickup(x, y, PickupKind.SPELL, get_spell_by_name(entry["name"]))
    if kind == "currency":
        return Pickup(x, y, PickupKind.CURRENCY, None, amount=entry.get("amount", 10))
    if kind == "health":
        return Pickup(x, y, PickupKind.HEALTH, None, amount=entry.get("amount", 1))
    return None


def build_level(level_key):
    """
    Returns a dict describing the fully-built level:
      platforms, enemies, pickups: lists of real objects
      spawn: (x, y) player spawn point
      size: (width, height) used by the camera to clamp scrolling
      lore_id: key into data/lore.py, or None
      shop_zone: pygame.Rect, or None
      exit_zone: pygame.Rect, or None
      next_level: level_key to load when the player touches exit_zone, or None
    """
    data = LEVELS[level_key]

    platforms = [Platform(*p) for p in data["platforms"]]

    enemies = []
    for type_key, x, y, kwargs in data["enemies"]:
        enemy_cls = ENEMY_CLASSES.get(type_key)
        if enemy_cls is None:
            continue
        enemies.append(enemy_cls(x, y, **kwargs))

    pickups = []
    for entry in data.get("pickups", []):
        pickup = _build_pickup(entry)
        if pickup:
            pickups.append(pickup)

    shop_zone_data = data.get("shop_zone")
    shop_zone = pygame.Rect(*shop_zone_data) if shop_zone_data else None

    exit_zone_data = data.get("exit_zone")
    exit_zone = pygame.Rect(*exit_zone_data) if exit_zone_data else None

    return {
        "platforms": platforms,
        "enemies": enemies,
        "pickups": pickups,
        "spawn": data["player_spawn"],
        "size": data["size"],
        "lore_id": data.get("lore_id"),
        "shop_zone": shop_zone,
        "exit_zone": exit_zone,
        "next_level": data.get("next_level"),
    }
