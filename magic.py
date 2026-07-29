"""
systems/magic.py
Spell definitions. Spells cost mana (drawn from systems/stats.py's Stats
object) and produce either a projectile, an area heal, or a buff.
Each Spell knows its own cost/cooldown; the player just calls cast().
"""

import pygame
from constants import PURPLE, CYAN, GREEN


class Projectile:
    def __init__(self, x, y, vx, vy, damage, radius=8, color=PURPLE, piercing=False):
        self.rect = pygame.Rect(x - radius, y - radius, radius * 2, radius * 2)
        self.vx = vx
        self.vy = vy
        self.damage = damage
        self.color = color
        self.piercing = piercing
        self.alive = True
        self.hit_targets = set()
        self.lifetime = 120  # frames before it despawns on its own

    def update(self):
        self.rect.x += int(self.vx)
        self.rect.y += int(self.vy)
        self.lifetime -= 1
        if self.lifetime <= 0:
            self.alive = False

    def on_hit(self, target_id):
        self.hit_targets.add(target_id)
        if not self.piercing:
            self.alive = False

    def draw(self, surf, camera):
        pygame.draw.circle(surf, self.color, camera.apply(self.rect).center, self.rect.width // 2)


class NovaEffect:
    """
    A one-shot AOE burst centered on the caster at the moment of casting.
    Carries its own brief fade timer purely for drawing — the actual
    damage is applied once, immediately, by whoever created it.
    """
    def __init__(self, x, y, radius, damage, color=CYAN):
        self.x = x
        self.y = y
        self.radius = radius
        self.damage = damage
        self.color = color
        self.timer = 15  # frames of fade-out visual after the damage is applied
        self.resolved = False  # set True once damage has been applied

    def update(self):
        self.timer -= 1

    def is_expired(self):
        return self.timer <= 0

    def draw(self, surf, camera):
        pct = max(0, self.timer / 15)
        radius = int(self.radius * (1 - pct) + self.radius * 0.3)
        alpha = int(180 * pct)
        s = pygame.Surface((self.radius * 2, self.radius * 2), pygame.SRCALPHA)
        pygame.draw.circle(s, (*self.color, alpha), (self.radius, self.radius), radius, width=4)
        pos = camera.apply_pos(self.x - self.radius, self.y - self.radius)
        surf.blit(s, pos)


class Spell:
    def __init__(self, name, mana_cost, cooldown, kind, **kwargs):
        self.name = name
        self.mana_cost = mana_cost
        self.cooldown = cooldown
        self.kind = kind  # "projectile", "heal", "nova"
        self.kwargs = kwargs

    def cast(self, caster_stats, caster_rect, facing_right):
        """
        Attempts to cast. Returns:
          - a Projectile (kind == 'projectile')
          - an int heal amount already applied (kind == 'heal')
          - a NovaEffect for the caller to apply AOE damage from (kind == 'nova')
          - None if not enough mana
        """
        if not caster_stats.spend_mana(self.mana_cost):
            return None

        if self.kind == "projectile":
            speed = self.kwargs.get("speed", 9)
            vx = speed if facing_right else -speed
            return Projectile(
                caster_rect.centerx, caster_rect.centery,
                vx, 0,
                damage=self.kwargs.get("damage", 2),
                radius=self.kwargs.get("radius", 8),
                color=self.kwargs.get("color", PURPLE),
                piercing=self.kwargs.get("piercing", False),
            )

        if self.kind == "heal":
            amount = self.kwargs.get("amount", 1)
            caster_stats.heal(amount)
            return amount

        if self.kind == "nova":
            return NovaEffect(
                caster_rect.centerx, caster_rect.centery,
                radius=self.kwargs.get("radius", 90),
                damage=self.kwargs.get("damage", 2),
                color=self.kwargs.get("color", CYAN),
            )

        return None


# ---------------- SPELL ROSTER ----------------
FIREBALL = Spell(
    "Fireball", mana_cost=30, cooldown=25, kind="projectile",
    damage=3, speed=10, radius=9, color=(230, 140, 60)
)

SOUL_BOLT = Spell(
    "Soul Bolt", mana_cost=15, cooldown=12, kind="projectile",
    damage=1, speed=13, radius=6, color=CYAN
)

PIERCING_LANCE = Spell(
    "Piercing Lance", mana_cost=45, cooldown=40, kind="projectile",
    damage=2, speed=14, radius=7, color=PURPLE, piercing=True
)

VITAL_BLOOM = Spell(
    "Vital Bloom", mana_cost=40, cooldown=90, kind="heal",
    amount=2, color=GREEN
)

SHOCK_NOVA = Spell(
    "Shock Nova", mana_cost=60, cooldown=80, kind="nova",
    damage=2, radius=90, color=CYAN
)

ALL_SPELLS = [FIREBALL, SOUL_BOLT, PIERCING_LANCE, VITAL_BLOOM, SHOCK_NOVA]


def get_spell_by_name(name):
    for s in ALL_SPELLS:
        if s.name == name:
            return s
    return SOUL_BOLT
