"""
entities/npc.py
A stationary, talkable character in the world. Drawn as a circle so
it's immediately visually distinct from enemies (rectangles) and
pickups (small squares) — the previous NPC had no visual at all, just
an invisible interaction zone, which is why it was impossible to find.
"""

import pygame
from constants import WHITE, YELLOW


class NPC:
    def __init__(self, x, y, name, dialogue_key, radius=18, color=YELLOW):
        self.x = x
        self.y = y
        self.radius = radius
        self.name = name
        self.dialogue_key = dialogue_key
        self.color = color
        self.bob_timer = 0

    @property
    def interact_rect(self):
        """A generous square zone centered on the NPC — bigger than the visual circle so it's easy to trigger."""
        size = int(self.radius * 3.2)
        return pygame.Rect(self.x - size // 2, self.y - size // 2, size, size)

    def update(self):
        self.bob_timer += 0.06

    def draw(self, surf, camera, small_font=None):
        import math
        bob_offset = int(math.sin(self.bob_timer) * 3)
        screen_x, screen_y = camera.apply_pos(self.x, self.y + bob_offset)

        pygame.draw.circle(surf, self.color, (screen_x, screen_y), self.radius)
        pygame.draw.circle(surf, WHITE, (screen_x, screen_y), self.radius, 2)

        # a small floating marker above their head, hinting "talk to me"
        marker_y = screen_y - self.radius - 16
        pygame.draw.circle(surf, WHITE, (screen_x, marker_y), 3)
        pygame.draw.circle(surf, self.color, (screen_x, marker_y), 3, 1)

        if small_font:
            label = small_font.render(self.name, True, WHITE)
            label_rect = label.get_rect(midtop=(screen_x, screen_y + self.radius + 4))
            surf.blit(label, label_rect)
