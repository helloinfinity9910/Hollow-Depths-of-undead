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

Original designs only.
The player is a small cracked clay figure lit from within (a "hollow"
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
