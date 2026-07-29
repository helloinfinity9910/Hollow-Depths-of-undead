"""
entities/enemies.py
Base Enemy class + several subclasses, each overriding `ai_update` to
give a distinct behavior. New enemy types should subclass Enemy and
only implement ai_update() (and optionally attack logic) — physics,
health, hit-flash, and death are handled once in the base class.

Movement itself is composed rather than reimplemented per class — see
systems/movement.py. An enemy holds one or more MovementBehavior
objects and calls their update() to set its own vel.x/vel.y, rather
than hardcoding "walk back and forth" or "move toward the player" logic
directly. This is what lets Brute reuse the same ChaseMovement shape at
two different speeds (walk vs. charge) instead of writing it twice, and
lets Hunter swap between patrolling, chasing, and searching without
needing a different class for each.
"""

import math
import pygame
from constants import RED, WHITE, ORANGE, PURPLE, DARK_RED, CYAN, BOSS_COLOR
from movement import (
    PatrolMovement, StationaryMovement, HoverMovement, ChaseMovement, SeekMovement
)
from sprites import (
    build_recolored_sprite,
    CRAWLER_GRID, CRAWLER_PIXEL_SIZE, FLYER_GRID, FLYER_PIXEL_SIZE,
    SHOOTER_GRID, SHOOTER_PIXEL_SIZE, BRUTE_GRID, BRUTE_PIXEL_SIZE,
    HUNTER_GRID, HUNTER_PIXEL_SIZE, SUNDERED_KING_GRID, SUNDERED_KING_PIXEL_SIZE,
)


class Enemy:
    """Common enemy skeleton: health, gravity snap, hit-flash, death."""

    type_name = "Enemy"

    # Subclasses set these to get a pixel-art look (see entities/sprites.py);
    # left as None, an enemy just draws as a plain colored rect like before.
    sprite_grid = None
    sprite_pixel_size = 4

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

        # Some enemies (bosses, mainly) go briefly invincible during a
        # windup they can't be interrupted out of — e.g. summoning
        # minions or channeling an environmental attack. take_hit()
        # below refuses all damage while this is True; the game loop's
        # projectile-damage check respects it too.
        self.invincible = False

        # Hitstun: after being hit, the enemy can't act (ai_update is
        # skipped) for a few frames and just carries the knockback
        # velocity, which decays on its own. Without this, knockback had
        # no visible effect at all, since every enemy's ai_update() sets
        # vel.x directly every single frame regardless of recently being
        # hit — the knockback would just get overwritten the instant it
        # was applied.
        self.hitstun_timer = 0

        # Pixel-art sprite, recolored using this instance's own color —
        # this is what lets HuskGuardian reuse Brute's exact silhouette
        # but still render in its own distinct color, the same way the
        # plain-rect version did via self.color.
        self.sprite = None
        self.sprite_flipped = None
        self._build_sprite()

    def _build_sprite(self):
        """
        (Re)builds self.sprite from self.sprite_grid using the current
        self.color. Subclasses that change self.color after calling
        super().__init__() (e.g. HuskGuardian recoloring a Brute) need
        to call this again afterward, or the sprite stays baked with
        whatever color was set at construction time.
        """
        if self.sprite_grid is None:
            return
        self.sprite = build_recolored_sprite(self.sprite_grid, self.color, self.sprite_pixel_size)
        self.sprite_flipped = pygame.transform.flip(self.sprite, True, False)

    def take_hit(self, attack):
        if self.invincible:
            return False
        if id(self) in attack.hit_targets:
            return False
        attack.hit_targets.add(id(self))
        self.health -= attack.damage
        self.hit_flash = 10

        kx, ky = attack.knockback_vector()
        self.vel.x = kx * attack.knockback
        if ky != 0:
            self.vel.y = ky * attack.knockback
        self.hitstun_timer = max(8, int(attack.knockback))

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

        if self.hitstun_timer > 0:
            self.hitstun_timer -= 1
            self.vel.x *= 0.85
            if abs(self.vel.x) < 0.5:
                self.vel.x = 0
            self.vel.y *= 0.85
            if abs(self.vel.y) < 0.5:
                self.vel.y = 0
        else:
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
        r = camera.apply(self.rect)

        if self.sprite is not None:
            sprite = self.sprite if self.facing_right else self.sprite_flipped
            dest = sprite.get_rect(center=r.center)
            surf.blit(sprite, dest)
            if self.hit_flash > 0:
                overlay = pygame.Surface(sprite.get_size(), pygame.SRCALPHA)
                overlay.fill((255, 255, 255, 150))
                surf.blit(overlay, dest)
        else:
            color = WHITE if self.hit_flash > 0 else self.color
            pygame.draw.rect(surf, color, r, border_radius=4)

        if self.invincible:
            pygame.draw.rect(surf, WHITE, r.inflate(6, 6), width=2, border_radius=6)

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
    sprite_grid = CRAWLER_GRID
    sprite_pixel_size = CRAWLER_PIXEL_SIZE

    def __init__(self, x, y, patrol_range=100):
        super().__init__(x, y, w=30, h=24, health=2, color=RED, contact_damage=1)
        self.start_x = x
        self.movement = PatrolMovement(speed=2, patrol_range=patrol_range)

    def ai_update(self, platforms, player):
        self.movement.update(self, platforms, player)


class Flyer(Enemy):
    """Hovers in a sine-wave pattern and dives at the player when close."""
    type_name = "Flyer"
    sprite_grid = FLYER_GRID
    sprite_pixel_size = FLYER_PIXEL_SIZE

    def __init__(self, x, y):
        super().__init__(x, y, w=26, h=26, health=2, color=PURPLE, contact_damage=1)
        self.origin_y = y
        self.hover = HoverMovement(amplitude=1.5, speed=0.05)
        self.diving = False
        self.dive_speed = 6

    def apply_gravity_and_collide(self, platforms):
        # Flyer ignores gravity entirely — overridden from base.
        self.rect.y += int(self.vel.y)

    def ai_update(self, platforms, player):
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
            self.hover.update(self, platforms, player)
        self.facing_right = dist_x > 0


class Shooter(Enemy):
    """Stationary turret: fires a projectile at the player periodically."""
    type_name = "Shooter"
    sprite_grid = SHOOTER_GRID
    sprite_pixel_size = SHOOTER_PIXEL_SIZE

    def __init__(self, x, y):
        super().__init__(x, y, w=28, h=32, health=3, color=ORANGE, contact_damage=1)
        self.movement = StationaryMovement()
        self.cooldown = 0
        self.fire_rate = 90
        self.pending_projectile = None  # game loop reads & clears this each frame

    def ai_update(self, platforms, player):
        self.movement.update(self, platforms, player)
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
    sprite_grid = BRUTE_GRID
    sprite_pixel_size = BRUTE_PIXEL_SIZE

    def __init__(self, x, y):
        super().__init__(x, y, w=42, h=44, health=8, color=DARK_RED, contact_damage=2)
        self.charging = False
        self.walk = ChaseMovement(speed=1)
        self.charge = ChaseMovement(speed=4)

    def ai_update(self, platforms, player):
        dist_x = player.rect.centerx - self.rect.centerx
        same_level = abs(player.rect.centery - self.rect.centery) < 60

        if abs(dist_x) < 220 and same_level:
            self.charging = True
        if abs(dist_x) > 320:
            self.charging = False

        active_movement = self.charge if self.charging else self.walk
        active_movement.update(self, platforms, player)


class HunterState:
    PATROL = "patrol"
    SEARCH = "search"
    CHASE = "chase"
    ATTACK = "attack"


class Hunter(Enemy):
    """
    Ground enemy with a real Patrol -> Search -> Chase -> Attack state
    machine, rather than just distance checks:

    - Vision: a facing-direction cone out to vision_range. Won't notice
      a player behind it just because they're close by, the way a
      hearing-only check would.
    - Hearing: a much shorter *omnidirectional* radius — footsteps/
      proximity close enough to notice even if not looking that way.
    - Search: after losing track of a player it was chasing, it doesn't
      instantly forget them. It moves toward their last known position
      for search_duration frames before giving up and returning to
      patrol, which reads as "looking around for you" rather than a
      switch flipping off.
    - Attack: the lunge, unchanged mechanically from before — a
      committed dash with a real telegraphed hitbox.

    Detection and lunging both require the player to be within
    vertical_range of the Hunter's own height, so a player well above
    or below it (e.g. having jumped over its head) isn't noticed at
    all — a ground enemy with no jump of its own shouldn't be able to
    reach someone that far off its own level.
    """
    type_name = "Hunter"
    sprite_grid = HUNTER_GRID
    sprite_pixel_size = HUNTER_PIXEL_SIZE

    def __init__(self, x, y, patrol_range=60):
        super().__init__(x, y, w=28, h=30, health=3, color=CYAN, contact_damage=1)
        self.start_x = x
        self.state = HunterState.PATROL

        self.patrol = PatrolMovement(speed=1.5, patrol_range=patrol_range)
        self.chase = ChaseMovement(speed=3)
        self.search = SeekMovement(speed=3, target_x=x)

        self.vision_range = 220
        self.hearing_range = 70
        self.vertical_range = 90  # roughly less than a single jump's apex height

        self.search_duration = 90  # ~1.5 seconds at 60fps before giving up
        self.search_timer = 0

        self.lunge_speed = 8
        self.attack_range = 45
        self.lunge_duration = 14
        self.lunge_timer = 0
        self.lunge_dir = 1
        self.lunge_cooldown = 50
        self.cooldown_timer = 0

    def _sense_player(self, player):
        """Returns (can_sense, dx, distance) — vision cone OR hearing radius, both gated by vertical_range."""
        dx = player.rect.centerx - self.rect.centerx
        dy = player.rect.centery - self.rect.centery
        distance = abs(dx)

        if abs(dy) > self.vertical_range:
            return False, dx, distance

        facing_toward_player = (dx > 0) == self.facing_right
        in_vision = facing_toward_player and distance < self.vision_range
        in_hearing = distance < self.hearing_range
        return (in_vision or in_hearing), dx, distance

    def ai_update(self, platforms, player):
        if self.cooldown_timer > 0:
            self.cooldown_timer -= 1

        # 1. Mid-lunge: fully committed, ignore everything else until it ends.
        if self.lunge_timer > 0:
            self.lunge_timer -= 1
            self.vel.x = self.lunge_dir * self.lunge_speed
            if self.lunge_timer <= 0:
                self.active_attack = None
            return

        sensed, dx, distance = self._sense_player(player)

        # 2. Sensed, close enough, off cooldown: lunge.
        if sensed and distance < self.attack_range and self.cooldown_timer <= 0:
            from weapons import Attack
            self.state = HunterState.ATTACK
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

        # 3. Sensed, but not close enough to lunge: chase, and remember where.
        if sensed:
            self.state = HunterState.CHASE
            self.search.target_x = player.rect.centerx
            self.search_timer = self.search_duration
            self.chase.update(self, platforms, player)
            return

        # 4. Lost track: go check their last known position for a while.
        if self.search_timer > 0:
            self.state = HunterState.SEARCH
            self.search_timer -= 1
            self.search.update(self, platforms, player)
            return

        # 5. Gave up searching: back to patrol.
        self.state = HunterState.PATROL
        self.patrol.update(self, platforms, player)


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
        self.charge = ChaseMovement(speed=7)
        self.is_boss = True
        self.boss_name = "Husk Guardian"
        self._build_sprite()  # re-bake with BOSS_COLOR — super().__init__() used Brute's default color


class SunderedKing(Enemy):
    """
    Final boss: a two-phase fight combining a melee lunge, summoned
    minions, and telegraphed ground-slam hazards.

    Phase 1 (above 50% health): chase + a melee lunge when close.

    Phase transition (crossing 50% health): a brief invincibility
    window — the fight can't be interrupted mid-transition — during
    which the boss holds still. This is the "special attacks below 50%
    health" trigger.

    Phase 2 (at or below 50% health): the same lunge, now faster and
    harder, plus two attacks phase 1 never uses:
      - Summon: calls in up to summon_max_alive Crawlers as minions.
      - Ground slam: an environmental attack — telegraphed hazard
        zones (see systems.weapons.GroundSlamZone) appear on the
        ground near the player and warn briefly before they're
        actually dangerous.

    Minions and slam zones are spawned via pending_summons /
    pending_slam_zones, which the game loop consumes each frame (the
    same pattern Shooter already uses for its projectiles) — the boss
    doesn't track their lifetime itself once they're handed off.
    """
    type_name = "Sundered King"
    sprite_grid = SUNDERED_KING_GRID
    sprite_pixel_size = SUNDERED_KING_PIXEL_SIZE

    def __init__(self, x, y):
        super().__init__(x, y, w=64, h=70, health=40, color=BOSS_COLOR, contact_damage=1)
        self.is_boss = True
        self.boss_name = "Sundered King"

        self.phase = 1
        self.phase_transition_duration = 60  # ~1 second, fully invincible

        self.chase = ChaseMovement(speed=2.5)

        self.attack_range = 55
        self.lunge_timer = 0
        self.lunge_dir = 1
        self.lunge_cooldown_timer = 40  # small initial delay before its first action

        # Phase-2-only attacks
        self.summon_cooldown_timer = 999999  # effectively disabled until phase 2 unlocks it
        self.summon_max_alive = 2
        self.active_minions = []

        self.slam_cooldown_timer = 999999

        self.pending_summons = []
        self.pending_slam_zones = []

    def _enter_phase_2(self):
        self.phase = 2
        self.invincible = True
        self.hitstun_timer = self.phase_transition_duration
        # Staggered so summon/slam don't both fire the instant it unlocks.
        self.summon_cooldown_timer = 70
        self.slam_cooldown_timer = 120

    def ai_update(self, platforms, player):
        if self.phase == 1 and self.health <= self.max_health * 0.5:
            self._enter_phase_2()
            return  # hitstun_timer (set above) holds it still for the transition window

        # hitstun_timer counting down to 0 is what ends the phase-transition
        # invincibility; base Enemy.update() already decrements it and
        # holds movement during it, so there's nothing to do here but wait.
        if self.invincible and self.hitstun_timer <= 0:
            self.invincible = False

        self.active_minions = [m for m in self.active_minions if m.alive]

        if self.lunge_cooldown_timer > 0:
            self.lunge_cooldown_timer -= 1
        if self.summon_cooldown_timer > 0:
            self.summon_cooldown_timer -= 1
        if self.slam_cooldown_timer > 0:
            self.slam_cooldown_timer -= 1

        # Mid-lunge: committed, ignore everything else.
        if self.lunge_timer > 0:
            self.lunge_timer -= 1
            self.vel.x = self.lunge_dir * (10 if self.phase == 2 else 7)
            if self.lunge_timer <= 0:
                self.active_attack = None
            return

        dx = player.rect.centerx - self.rect.centerx
        distance = abs(dx)

        # Melee lunge takes priority when in range.
        if distance < self.attack_range and self.lunge_cooldown_timer <= 0:
            from weapons import Attack
            self.lunge_dir = 1 if dx > 0 else -1
            self.facing_right = dx > 0
            self.lunge_timer = 16
            self.lunge_cooldown_timer = 55 if self.phase == 1 else 45
            damage = 2 if self.phase == 1 else 2
            self.vel.x = self.lunge_dir * (7 if self.phase == 1 else 10)
            self.active_attack = Attack(
                self.rect, self.facing_right,
                reach=50, height=44, duration=16,
                damage=damage, knockback=10
            )
            return

        # Phase 2 specials.
        if self.phase == 2 and self.summon_cooldown_timer <= 0 and len(self.active_minions) < self.summon_max_alive:
            self._summon_minions()
            self.summon_cooldown_timer = 220
            return

        if self.phase == 2 and self.slam_cooldown_timer <= 0:
            self._ground_slam(player)
            self.slam_cooldown_timer = 170
            return

        # Otherwise, chase.
        self.facing_right = dx > 0
        self.chase.update(self, platforms, player)

    def _summon_minions(self):
        for offset in (-70, 70):
            x = self.rect.centerx + offset
            minion = Crawler(x, self.rect.bottom - 24, patrol_range=50)
            self.active_minions.append(minion)
            self.pending_summons.append(minion)

    def _ground_slam(self, player):
        from weapons import GroundSlamZone
        zone_w, zone_h = 70, 30
        ground_y = self.rect.bottom - zone_h
        for offset in (-90, 0, 90):
            x = player.rect.centerx + offset - zone_w // 2
            zone = GroundSlamZone(x, ground_y, zone_w, zone_h, damage=2, warn_duration=32, active_duration=14, knockback=8)
            self.pending_slam_zones.append(zone)

    def consume_summons(self):
        summons = self.pending_summons
        self.pending_summons = []
        return summons

    def consume_slam_zones(self):
        zones = self.pending_slam_zones
        self.pending_slam_zones = []
        return zones

    def draw(self, surf, camera):
        if not self.alive:
            return

        r = camera.apply(self.rect)
        sprite = self.sprite if self.facing_right else self.sprite_flipped
        dest = sprite.get_rect(center=r.center)
        surf.blit(sprite, dest)

        overlay_color = None
        if self.invincible:
            flashing = (self.hitstun_timer // 4) % 2 == 0
            overlay_color = (255, 215, 90, 150) if flashing else None
        elif self.hit_flash > 0:
            overlay_color = (255, 255, 255, 150)

        if overlay_color:
            overlay = pygame.Surface(sprite.get_size(), pygame.SRCALPHA)
            overlay.fill(overlay_color)
            surf.blit(overlay, dest)

        if self.invincible:
            pygame.draw.rect(surf, WHITE, r.inflate(6, 6), width=2, border_radius=8)

        if self.active_attack:
            self.active_attack.draw(surf, camera)

        if self.health < self.max_health:
            pct = max(0, self.health / self.max_health)
            bar_w = r.width
            pygame.draw.rect(surf, (40, 40, 40), (r.x, r.y - 10, bar_w, 6))
            pygame.draw.rect(surf, RED, (r.x, r.y - 10, int(bar_w * pct), 6))


# Registry used by map loading / spawners (systems/level_loader.py)
ENEMY_CLASSES = {
    "crawler": Crawler,
    "flyer": Flyer,
    "shooter": Shooter,
    "brute": Brute,
    "hunter": Hunter,
    "husk_guardian": HuskGuardian,
    "sundered_king": SunderedKing,
}
