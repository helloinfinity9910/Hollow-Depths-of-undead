"""
entities/sprites.py
Small procedural pixel-art sprites, defined as plain text grids so
they're easy to read and edit without needing external image files or
an art pipeline. '.' is transparent; every other character maps to a
color in a palette. build_sprite() renders a grid to a real
pygame.Surface once — callers should build each sprite a single time
(e.g. cached on first use) rather than rebuilding it every frame.

This does NOT replace the collision rects anywhere — every entity
still moves and collides exactly as before. This only changes what
gets drawn on top of that rect.

Original designs only — deliberately not a Hollow Knight look. The
player is a small cracked clay figure lit from within (a "hollow"
shell with glowing seams, rather than an insect-knight silhouette).
"""

import pygame


def build_sprite(grid, palette, pixel_size):
    """Renders a text grid to a pygame.Surface. '.' stays transparent."""
    rows = len(grid)
    cols = len(grid[0])
    surf = pygame.Surface((cols * pixel_size, rows * pixel_size), pygame.SRCALPHA)
    for y, row in enumerate(grid):
        for x, ch in enumerate(row):
            color = palette.get(ch)
            if color is None:
                continue
            rect = pygame.Rect(x * pixel_size, y * pixel_size, pixel_size, pixel_size)
            pygame.draw.rect(surf, color, rect)
    return surf


def flipped(surface):
    return pygame.transform.flip(surface, True, False)


def _darken(color, factor=0.6):
    return tuple(max(0, int(c * factor)) for c in color)


def _lighten(color, factor=0.5):
    return tuple(min(255, int(c + (255 - c) * factor)) for c in color)


# Fixed accents shared across the whole cast, so everything reads as
# part of the same world: a warm glow for "something lit from within,"
# and a cool muted tone for membrane/wing-like parts.
GLOW_ACCENT = (255, 175, 70)
WING_ACCENT = (95, 85, 115)


def build_recolored_sprite(grid, primary_color, pixel_size):
    """
    Renders a grid where 'P' = the enemy's own primary_color, 'S' = a
    darkened shade of it, 'G' = the shared glow accent, 'W' = the
    shared wing accent, '.' = transparent. This is what lets Brute and
    HuskGuardian reuse the exact same silhouette while still rendering
    in their own distinct colors, the same way the plain-rect version
    already did via self.color.
    """
    palette = {
        "P": primary_color,
        "S": _darken(primary_color),
        "G": GLOW_ACCENT,
        "W": WING_ACCENT,
    }
    return build_sprite(grid, palette, pixel_size)


# ---------------- PLAYER: "Clay Warden" ----------------
# A small figure of cracked clay, lit from within by a warm glow —
# original design, not modeled on any existing character.
_PLAYER_PALETTE = {
    "C": (150, 125, 100),   # clay body
    "D": (95, 78, 62),      # shaded clay / outline
    "G": (255, 175, 70),    # glowing crack
}

PLAYER_IDLE = [
    "..DCD..",
    ".DCGCD.",
    "..DCD..",
    ".DCCCD.",
    ".CGCGC.",
    ".DCCCD.",
    "..DCD..",
    ".DD.DD.",
    ".DD.DD.",
    "DD...DD",
]

PLAYER_WALK_A = [
    "..DCD..",
    ".DCGCD.",
    "..DCD..",
    ".DCCCD.",
    ".CGCGC.",
    ".DCCCD.",
    "..DCD..",
    ".DD.DD.",
    ".DD.DD.",
    "..D.DD.",
]

PLAYER_WALK_B = [
    "..DCD..",
    ".DCGCD.",
    "..DCD..",
    ".DCCCD.",
    ".CGCGC.",
    ".DCCCD.",
    "..DCD..",
    ".DD.DD.",
    ".DD.DD.",
    ".DD.D..",
]

PLAYER_JUMP = [
    "..DCD..",
    ".DCGCD.",
    "..DCD..",
    ".DCCCD.",
    ".CGCGC.",
    ".DCCCD.",
    "..DCD..",
    ".DDDDD.",
    "..DDD..",
    "..D.D..",
]

PLAYER_WALL_SLIDE = [
    "..DCD..",
    ".DCGCD.",
    "..DCD..",
    ".DCCCD.",
    ".CGCGC.",
    ".DCCCD.",
    "..DCD..",
    ".DDD.D.",
    ".DDD.D.",
    ".DDD.D.",
]


class PlayerSpriteSet:
    """Builds and caches every player sprite pose once, at pixel_size scale."""

    def __init__(self, pixel_size=4):
        self.pixel_size = pixel_size
        self.idle = build_sprite(PLAYER_IDLE, _PLAYER_PALETTE, pixel_size)
        self.walk_a = build_sprite(PLAYER_WALK_A, _PLAYER_PALETTE, pixel_size)
        self.walk_b = build_sprite(PLAYER_WALK_B, _PLAYER_PALETTE, pixel_size)
        self.jump = build_sprite(PLAYER_JUMP, _PLAYER_PALETTE, pixel_size)
        self.wall_slide = build_sprite(PLAYER_WALL_SLIDE, _PLAYER_PALETTE, pixel_size)

        self.idle_flipped = flipped(self.idle)
        self.walk_a_flipped = flipped(self.walk_a)
        self.walk_b_flipped = flipped(self.walk_b)
        self.jump_flipped = flipped(self.jump)
        self.wall_slide_flipped = flipped(self.wall_slide)

    def get(self, pose, facing_right):
        surf = getattr(self, pose)
        if facing_right:
            return surf
        return getattr(self, pose + "_flipped")


# ---------------- ENEMIES ----------------
# One static pose each — no walk-cycle needed at this scale. Grid size
# and pixel_size are chosen per type to land close to that enemy's own
# rect, though none of this has to match exactly (draw() centers the
# sprite on the rect rather than assuming identical dimensions).

# Crawler (rect 30x24) — a squat beetle-like shell on short legs.
CRAWLER_GRID = [
    "..SPPPPS..",
    ".SPPGGPPS.",
    "SPPPPPPPPS",
    "SPPPPPPPPS",
    "SPPPPPPPPS",
    ".SPPPPPPS.",
    "SS......SS",
    "S........S",
]
CRAWLER_PIXEL_SIZE = 3

# Flyer (rect 26x26) — a round hovering body with swept wings.
FLYER_GRID = [
    ".....PPP.....",
    "....PPPPP....",
    "W..PPGPGPP..W",
    "WW.PPPPPPP.WW",
    ".W.PPPPPPP.W.",
    "...PPPPPPP...",
    "....PPPPP....",
    ".....PPP.....",
    "......P......",
    ".............",
]
FLYER_PIXEL_SIZE = 2

# Shooter (rect 28x32) — a stationary crystal turret, no legs.
SHOOTER_GRID = [
    "..SPS..",
    ".SPPPS.",
    "SPPGPPS",
    "SPPGPPS",
    "SPPPPPS",
    ".SPPPS.",
    "..SPS..",
    "...S...",
]
SHOOTER_PIXEL_SIZE = 4

# Brute (rect 42x44) — bulky, wide-shouldered.
BRUTE_GRID = [
    ".SPPPS.",
    "SPPPPPS",
    "SPPGPPS",
    "SPPPPPS",
    "SPPPPPS",
    ".SPPPS.",
    ".SS.SS.",
    ".SS.SS.",
    "SS...SS",
]
BRUTE_PIXEL_SIZE = 5

# Hunter (rect 28x30) — leaner, alert, low stance.
HUNTER_GRID = [
    "..SPS..",
    ".SPGPS.",
    "..SPS..",
    ".SPPPS.",
    ".SPGPS.",
    "..SPS..",
    ".S...S.",
    "S.....S",
]
HUNTER_PIXEL_SIZE = 4

# Sundered King (rect 64x70) — tall, ornate, a jagged broken-crown motif.
SUNDERED_KING_GRID = [
    ".S.PSP.S.",
    ".SPPPPPS.",
    "..SPGPS..",
    "..SPPPS..",
    ".SPPPPPS.",
    "SPPPGPPPS",
    "SPPPPPPPS",
    "SPPPGPPPS",
    "SPPPPPPPS",
    ".SPPPPPS.",
    "..SP.PS..",
    "..SP.PS..",
    "..SP.PS..",
    ".SS...SS.",
]
SUNDERED_KING_PIXEL_SIZE = 5
