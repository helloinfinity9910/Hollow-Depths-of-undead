"""
systems/weapons.py
Melee weapon definitions and the hitbox they spawn on attack.
Weapons are data + a factory method for their Attack hitbox — they don't
know about the player's state machine, just their own numbers.
"""

import pygame


class Attack:
    """
    A temporary hitbox spawned by a weapon or spell.
    direction is one of 'left', 'right', 'up', 'down'. Forward attacks
    (left/right) use facing_right to decide which side; up/down attacks
    ignore facing_right and are centered on the owner instead.
    """

    def __init__(self, owner_rect, facing_right, reach, height, duration, damage, knockback=6, direction=None):
        self.timer = duration
        self.damage = damage
        self.knockback = knockback
        self.hit_targets = set()
        self.owner_rect = owner_rect
        self.facing_right = facing_right
        self.reach = reach
        self.height = height
        # None means "use facing_right" (existing horizontal behavior).
        # Explicit 'up' / 'down' overrides that for vertical swings.
        self.direction = direction if direction is not None else ("right" if facing_right else "left")
        self.update_rect()

    def update_rect(self):
        if self.direction == "up":
            w, h = self.height, self.reach
            x = self.owner_rect.centerx - w // 2
            y = self.owner_rect.top - h
        elif self.direction == "down":
            w, h = self.height, self.reach
            x = self.owner_rect.centerx - w // 2
            y = self.owner_rect.bottom
        elif self.direction == "right":
            w, h = self.reach, self.height
            x = self.owner_rect.right
            y = self.owner_rect.centery - h // 2
        else:  # "left"
            w, h = self.reach, self.height
            x = self.owner_rect.left - self.reach
            y = self.owner_rect.centery - h // 2
        self.rect = pygame.Rect(x, y, w, h)

    def knockback_vector(self):
        """(dx, dy) unit-ish direction to push a hit target, matching this attack's orientation."""
        if self.direction == "up":
            return 0, -1
        if self.direction == "down":
            return 0, 1
        return (1, 0) if self.direction == "right" else (-1, 0)

    def update(self):
        self.timer -= 1
        self.update_rect()

    def is_expired(self):
        return self.timer <= 0

    def draw(self, surf, camera):
        s = pygame.Surface((self.rect.width, self.rect.height), pygame.SRCALPHA)
        pygame.draw.rect(s, (255, 255, 255, 120), s.get_rect())
        surf.blit(s, camera.apply(self.rect))


class GroundSlamZone:
    """
    A telegraphed AOE hazard, used for environmental boss attacks: shows
    a warning outline for warn_duration frames, then becomes an actual
    damaging hitbox for active_duration frames, then disappears. The
    warning phase is what makes it fair — the player has time to see it
    and move before it actually hurts them.
    """

    def __init__(self, x, y, w, h, damage, warn_duration=32, active_duration=14, knockback=8):
        self.rect = pygame.Rect(x, y, w, h)
        self.damage = damage
        self.knockback = knockback
        self.warn_timer = warn_duration
        self.active_timer = active_duration
        self.hit_targets = set()

    def update(self):
        if self.warn_timer > 0:
            self.warn_timer -= 1
        else:
            self.active_timer -= 1

    def is_active(self):
        return self.warn_timer <= 0 and self.active_timer > 0

    def is_expired(self):
        return self.warn_timer <= 0 and self.active_timer <= 0

    def draw(self, surf, camera):
        r = camera.apply(self.rect)
        s = pygame.Surface((r.width, r.height), pygame.SRCALPHA)
        if self.warn_timer > 0:
            pygame.draw.rect(s, (255, 60, 60, 90), s.get_rect())
            pygame.draw.rect(s, (255, 60, 60, 210), s.get_rect(), 3)
        else:
            pygame.draw.rect(s, (255, 140, 40, 170), s.get_rect())
        surf.blit(s, r.topleft)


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

    def spawn_attack(self, owner_rect, facing_right, direction=None):
        return Attack(
            owner_rect, facing_right,
            reach=self.reach, height=self.height,
            duration=self.duration, damage=self.damage,
            knockback=self.knockback, direction=direction
        )


# ---------------- WEAPON ROSTER ----------------
# Balanced roughly around: nail (baseline) -> faster/weaker rapier -> slow/strong hammer
# Reach bumped up across the board so melee actually out-ranges an
# enemy's own hitbox instead of requiring you to stand right on top of
# them; knockback now actually staggers enemies (see entities/enemies.py).
NAIL = Weapon(
    name="Old Nail", damage=1, reach=58, height=32,
    duration=10, cooldown=20, knockback=7, color=(220, 220, 230)
)

QUICK_RAPIER = Weapon(
    name="Quick Rapier", damage=1, reach=68, height=20,
    duration=6, cooldown=10, knockback=4, color=(90, 220, 210)
)

HEAVY_HAMMER = Weapon(
    name="Heavy Hammer", damage=3, reach=62, height=46,
    duration=16, cooldown=36, knockback=14, color=(230, 140, 60)
)

DUAL_FANGS = Weapon(
    name="Dual Fangs", damage=1, reach=50, height=28,
    duration=8, cooldown=14, knockback=5, color=(160, 90, 220)
)

ALL_WEAPONS = [NAIL, QUICK_RAPIER, HEAVY_HAMMER, DUAL_FANGS]


def get_weapon_by_name(name):
    for w in ALL_WEAPONS:
        if w.name == name:
            return w
    return NAIL
