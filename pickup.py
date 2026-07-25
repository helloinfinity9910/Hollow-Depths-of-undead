"""
entities/pickup.py
World-placed items the player can walk into to collect. A Pickup is
just a rect + a "kind" + a payload; resolving what the payload actually
does (equip a weapon, add currency, heal) lives in
systems/inventory.py so this file stays a dumb container.
"""

import pygame
from constants import YELLOW, CYAN, GREEN, WHITE


class PickupKind:
    WEAPON = "weapon"
    SPELL = "spell"
    CURRENCY = "currency"
    HEALTH = "health"


class Pickup:
    def __init__(self, x, y, kind, payload, amount=0, w=20, h=20):
        self.rect = pygame.Rect(x, y, w, h)
        self.kind = kind
        self.payload = payload  # Weapon or Spell object, or None for currency/health
        self.amount = amount    # used for currency/health amounts
        self.collected = False
        self.bob_timer = 0

    def color(self):
        return {
            PickupKind.WEAPON: WHITE,
            PickupKind.SPELL: CYAN,
            PickupKind.CURRENCY: YELLOW,
            PickupKind.HEALTH: GREEN,
        }.get(self.kind, WHITE)

    def label(self):
        if self.kind == PickupKind.WEAPON:
            return self.payload.name
        if self.kind == PickupKind.SPELL:
            return self.payload.name
        if self.kind == PickupKind.CURRENCY:
            return f"{self.amount} Geo"
        if self.kind == PickupKind.HEALTH:
            return f"+{self.amount} HP"
        return ""

    def update(self):
        self.bob_timer += 0.1

    def draw(self, surf, camera, small_font):
        if self.collected:
            return
        bob_offset = int(3 * abs((self.bob_timer % 2) - 1) * 2 - 3)
        draw_rect = self.rect.move(0, bob_offset)
        r = camera.apply(draw_rect)
        pygame.draw.rect(surf, self.color(), r, border_radius=4)
        pygame.draw.rect(surf, WHITE, r, 1, border_radius=4)

        label_surf = small_font.render(self.label(), True, WHITE)
        label_rect = label_surf.get_rect(midbottom=(r.centerx, r.top - 4))
        surf.blit(label_surf, label_rect)
