"""
core/camera.py
Handles world-to-screen offset so the map can be bigger than the window.
"""

import pygame
from constants import SCREEN_WIDTH, SCREEN_HEIGHT


class Camera:
    def __init__(self, level_width, level_height):
        self.rect = pygame.Rect(0, 0, SCREEN_WIDTH, SCREEN_HEIGHT)
        self.level_width = level_width
        self.level_height = level_height

    def apply(self, rect: pygame.Rect) -> pygame.Rect:
        """Convert a world-space rect to screen-space for drawing."""
        return rect.move(-self.rect.x, -self.rect.y)

    def apply_pos(self, x, y):
        return x - self.rect.x, y - self.rect.y

    def update(self, target_rect: pygame.Rect):
        x = target_rect.centerx - SCREEN_WIDTH // 2
        y = target_rect.centery - SCREEN_HEIGHT // 2

        # Clamp so camera doesn't show past the edges of the level
        x = max(0, min(x, self.level_width - SCREEN_WIDTH))
        y = max(0, min(y, self.level_height - SCREEN_HEIGHT))

        self.rect.x = x
        self.rect.y = y
