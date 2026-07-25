"""
entities/enemies.py
Base Enemy class + several subclasses, each overriding `ai_update` to
give a distinct behavior. New enemy types should subclass Enemy and
only implement ai_update() (and optionally attack logic) — physics,
health, hit-flash, and death are handled once in the base class.
"""

import math
import pygame
from constants import RED, WHITE, ORANGE, PURPLE, DARK_RED, CYAN, BOSS_COLOR


class Enemy:
    """Common enemy skeleton: health, gravity snap, hit-flash, death."""

    type_name = "Enemy"

    def __init__(self, x, y, w=30, h=30, health=3, color=RED, contact_damage=1):
        self.rect = pygame.Rect(x, y, w, h)
        self.health = health
        self.max_health = health
        self.color = color
        self.contact_damage = contact_damage
        self.alive = True
        self.hit_flash = 0
        self.vel = pygame.Vector2(0, 0)
        self.facing_right = True

        # Most enemies only ever deal contact damage (touching the player
        # hurts them). An enemy that swings its own attack — like Hunter's
        # lunge — sets active_attack to a weapons.Attack instance while the
        # swing is active; the game loop checks it against the player the
        # same way it checks the player's attack against enemies.
        self.active_attack = None

        # Set True (with a boss_name) on a boss-tier enemy so the game loop
        # can register a proper boss kill instead of a regular one.
        self.is_boss = False
        self.boss_name = None

    def take_hit(self, attack):
        if id(self) in attack.hit_targets:
            return False
        attack.hit_targets.add(id(self))
        self.health -= attack.damage
        self.hit_flash = 10
        if self.health <= 0:
            self.alive = False
        return True

    def apply_gravity_and_collide(self, platforms):
        self.vel.y += 0.5
        self.rect.y += int(self.vel.y)
        for p in platforms:
            if self.rect.colliderect(p.rect) and self.vel.y >= 0:
                self.rect.bottom = p.rect.top
                self.vel.y = 0

    def ai_update(self, platforms, player):
        """Override in subclasses. Should set self.vel.x / self.vel.y as desired."""
        pass

    def update(self, platforms, player, incoming_attacks):
        if not self.alive:
            return

        self.ai_update(platforms, player)
        self.rect.x += int(self.vel.x)
        self.apply_gravity_and_collide(platforms)

        if self.hit_flash > 0:
            self.hit_flash -= 1

        if self.active_attack:
            self.active_attack.update()
            if self.active_attack.is_expired():
                self.active_attack = None

        for attack in incoming_attacks:
            if attack is not None and self.rect.colliderect(attack.rect):
                self.take_hit(attack)

    def draw(self, surf, camera):
        if not self.alive:
            return
        color = WHITE if self.hit_flash > 0 else self.color
        r = camera.apply(self.rect)
        pygame.draw.rect(surf, color, r, border_radius=4)

        if self.active_attack:
            self.active_attack.draw(surf, camera)

        # health pip above enemy
        if self.health < self.max_health:
            pct = max(0, self.health / self.max_health)
            bar_w = r.width
            pygame.draw.rect(surf, (40, 40, 40), (r.x, r.y - 8, bar_w, 4))
            pygame.draw.rect(surf, RED, (r.x, r.y - 8, int(bar_w * pct), 4))


class Crawler(Enemy):
    """Ground patroller: walks back and forth, turns at patrol edges or walls."""
    type_name = "Crawler"

    def __init__(self, x, y, patrol_range=100):
        super().__init__(x, y, w=30, h=24, health=2, color=RED, contact_damage=1)
        self.start_x = x
        self.patrol_range = patrol_range
        self.speed = 2
        self.dir = 1

    def ai_update(self, platforms, player):
        self.vel.x = self.speed * self.dir
        if self.rect.x > self.start_x + self.patrol_range or self.rect.x < self.start_x - self.patrol_range:
            self.dir *= -1
        self.facing_right = self.dir > 0


class Flyer(Enemy):
    """Hovers in a sine-wave pattern and dives at the player when close."""
    type_name = "Flyer"

    def __init__(self, x, y):
        super().__init__(x, y, w=26, h=26, health=2, color=PURPLE, contact_damage=1)
        self.origin_y = y
        self.t = 0
        self.diving = False
        self.dive_speed = 6

    def apply_gravity_and_collide(self, platforms):
        # Flyer ignores gravity entirely — overridden from base.
        self.rect.y += int(self.vel.y)

    def ai_update(self, platforms, player):
        self.t += 0.05
        dist_x = player.rect.centerx - self.rect.centerx
        dist_y = player.rect.centery - self.rect.centery
        distance = math.hypot(dist_x, dist_y)

        if distance < 160:
            self.diving = True

        if self.diving:
            length = max(distance, 1)
            self.vel.x = (dist_x / length) * self.dive_speed
            self.vel.y = (dist_y / length) * self.dive_speed
            if distance < 20:
                self.diving = False
        else:
            self.vel.x = 0
            self.vel.y = math.sin(self.t) * 1.5
        self.facing_right = dist_x > 0


class Shooter(Enemy):
    """Stationary turret: fires a projectile at the player periodically."""
    type_name = "Shooter"

    def __init__(self, x, y):
        super().__init__(x, y, w=28, h=32, health=3, color=ORANGE, contact_damage=1)
        self.cooldown = 0
        self.fire_rate = 90
        self.pending_projectile = None  # game loop reads & clears this each frame

    def ai_update(self, platforms, player):
        self.vel.x = 0
        self.facing_right = player.rect.centerx > self.rect.centerx

        if self.cooldown > 0:
            self.cooldown -= 1
        else:
            self.cooldown = self.fire_rate
            self.pending_projectile = self._make_projectile(player)

    def _make_projectile(self, player):
        from magic import Projectile
        dx = player.rect.centerx - self.rect.centerx
        dy = player.rect.centery - self.rect.centery
        length = max((dx ** 2 + dy ** 2) ** 0.5, 1)
        speed = 6
        vx = (dx / length) * speed
        vy = (dy / length) * speed
        return Projectile(
            self.rect.centerx, self.rect.centery, vx, vy,
            damage=1, radius=6, color=ORANGE
        )

    def consume_projectile(self):
        p = self.pending_projectile
        self.pending_projectile = None
        return p


class Brute(Enemy):
    """Slow, tanky melee enemy that charges when the player is in range."""
    type_name = "Brute"

    def __init__(self, x, y):
        super().__init__(x, y, w=42, h=44, health=8, color=DARK_RED, contact_damage=2)
        self.charging = False
        self.charge_speed = 6
        self.walk_speed = 1

    def ai_update(self, platforms, player):
        dist_x = player.rect.centerx - self.rect.centerx
        same_level = abs(player.rect.centery - self.rect.centery) < 60

        if abs(dist_x) < 220 and same_level:
            self.charging = True
        if abs(dist_x) > 320:
            self.charging = False

        speed = self.charge_speed if self.charging else self.walk_speed
        self.vel.x = speed if dist_x > 0 else -speed
        self.facing_right = dist_x > 0


class Hunter(Enemy):
    """
    Ground enemy that notices the player from far away, actively chases
    them (not just a straight-line charge like Brute), and periodically
    lunges with a real attack hitbox rather than only contact damage.

    Three behaviors, checked in this order each frame:
      1. Mid-lunge — keep moving in the locked-in lunge direction until
         the lunge finishes, then go on cooldown.
      2. Player within attack_range and off cooldown — start a lunge.
      3. Player within detect_radius — chase them directly.
      4. Otherwise — patrol back and forth like a Crawler.
    """
    type_name = "Hunter"

    def __init__(self, x, y, patrol_range=60):
        super().__init__(x, y, w=28, h=30, health=3, color=CYAN, contact_damage=1)
        self.start_x = x
        self.patrol_range = patrol_range
        self.patrol_speed = 1.5
        self.patrol_dir = 1

        self.chase_speed = 3
        self.detect_radius = 220

        self.lunge_speed = 8
        self.attack_range = 45
        self.lunge_duration = 14
        self.lunge_timer = 0
        self.lunge_dir = 1
        self.lunge_cooldown = 50
        self.cooldown_timer = 0

    def ai_update(self, platforms, player):
        if self.cooldown_timer > 0:
            self.cooldown_timer -= 1

        dx = player.rect.centerx - self.rect.centerx
        distance = abs(dx)

        # 1. Currently mid-lunge: keep moving, ignore everything else.
        if self.lunge_timer > 0:
            self.lunge_timer -= 1
            self.vel.x = self.lunge_dir * self.lunge_speed
            if self.lunge_timer <= 0:
                self.active_attack = None
            return

        # 2. Close enough and off cooldown: start a new lunge.
        if distance < self.attack_range and self.cooldown_timer <= 0:
            from weapons import Attack
            self.lunge_dir = 1 if dx > 0 else -1
            self.facing_right = dx > 0
            self.lunge_timer = self.lunge_duration
            self.cooldown_timer = self.lunge_cooldown
            self.vel.x = self.lunge_dir * self.lunge_speed
            self.active_attack = Attack(
                self.rect, self.facing_right,
                reach=34, height=28, duration=self.lunge_duration,
                damage=1, knockback=6
            )
            return

        # 3. Player noticed from a distance: chase directly.
        if distance < self.detect_radius:
            self.facing_right = dx > 0
            self.vel.x = self.chase_speed if dx > 0 else -self.chase_speed
            return

        # 4. Nothing noticed: patrol like a Crawler.
        self.vel.x = self.patrol_speed * self.patrol_dir
        if self.rect.x > self.start_x + self.patrol_range or self.rect.x < self.start_x - self.patrol_range:
            self.patrol_dir *= -1
        self.facing_right = self.patrol_dir > 0


class HuskGuardian(Brute):
    """
    A tougher, named Brute variant used as a level-ending boss encounter.
    Reuses all of Brute's charge logic, just bigger, stronger, and tagged
    as a boss so the game loop registers a proper boss kill (and the
    'Boss Slayer' achievement) instead of a regular one.
    """
    type_name = "Husk Guardian"

    def __init__(self, x, y):
        super().__init__(x, y)
        self.rect = pygame.Rect(x, y, 60, 64)
        self.health = 20
        self.max_health = 20
        self.color = BOSS_COLOR
        self.contact_damage = 3
        self.charge_speed = 7
        self.is_boss = True
        self.boss_name = "Husk Guardian"


# Registry used by map loading / spawners (systems/level_loader.py)
ENEMY_CLASSES = {
    "crawler": Crawler,
    "flyer": Flyer,
    "shooter": Shooter,
    "brute": Brute,
    "hunter": Hunter,
    "husk_guardian": HuskGuardian,
}
