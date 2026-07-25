"""
systems/weapons.py
Melee weapon definitions and the hitbox they spawn on attack.
Weapons are data + a factory method for their Attack hitbox — they don't
know about the player's state machine, just their own numbers.
"""

import pygame


class Attack:
    """A temporary hitbox spawned by a weapon or spell."""

    def __init__(self, owner_rect, facing_right, reach, height, duration, damage, knockback=6):
        self.timer = duration
        self.damage = damage
        self.knockback = knockback
        self.hit_targets = set()
        self.owner_rect = owner_rect
        self.facing_right = facing_right
        self.reach = reach
        self.height = height
        self.update_rect()

    def update_rect(self):
        if self.facing_right:
            x = self.owner_rect.right
        else:
            x = self.owner_rect.left - self.reach
        y = self.owner_rect.centery - self.height // 2
        self.rect = pygame.Rect(x, y, self.reach, self.height)

    def update(self):
        self.timer -= 1
        self.update_rect()

    def is_expired(self):
        return self.timer <= 0

    def draw(self, surf, camera):
        s = pygame.Surface((self.rect.width, self.rect.height), pygame.SRCALPHA)
        pygame.draw.rect(s, (255, 255, 255, 120), s.get_rect())
        surf.blit(s, camera.apply(self.rect))


class Weapon:
    def __init__(self, name, damage, reach, height, duration, cooldown, knockback=6, color=(255, 255, 255)):
        self.name = name
        self.damage = damage
        self.reach = reach
        self.height = height
        self.duration = duration
        self.cooldown = cooldown
        self.knockback = knockback
        self.color = color

    def spawn_attack(self, owner_rect, facing_right):
        return Attack(
            owner_rect, facing_right,
            reach=self.reach, height=self.height,
            duration=self.duration, damage=self.damage,
            knockback=self.knockback
        )


# ---------------- WEAPON ROSTER ----------------
# Balanced roughly around: nail (baseline) -> faster/weaker rapier -> slow/strong hammer
NAIL = Weapon(
    name="Old Nail", damage=1, reach=40, height=30,
    duration=10, cooldown=20, knockback=6, color=(220, 220, 230)
)

QUICK_RAPIER = Weapon(
    name="Quick Rapier", damage=1, reach=50, height=18,
    duration=6, cooldown=10, knockback=3, color=(90, 220, 210)
)

HEAVY_HAMMER = Weapon(
    name="Heavy Hammer", damage=3, reach=44, height=44,
    duration=16, cooldown=36, knockback=12, color=(230, 140, 60)
)

DUAL_FANGS = Weapon(
    name="Dual Fangs", damage=1, reach=34, height=26,
    duration=8, cooldown=14, knockback=4, color=(160, 90, 220)
)

ALL_WEAPONS = [NAIL, QUICK_RAPIER, HEAVY_HAMMER, DUAL_FANGS]


def get_weapon_by_name(name):
    for w in ALL_WEAPONS:
        if w.name == name:
            return w
    return NAIL
