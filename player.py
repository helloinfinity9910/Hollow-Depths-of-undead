"""
entities/player.py
The player entity: position/velocity/state machine + movement physics.
Delegates numeric progression to systems/stats.py, equipped gear to
systems/weapons.py and systems/magic.py. This file should stay focused
on "how the player moves and what state they're in" — not on balance
numbers, which live in the systems modules so they're easy to tune.
"""

import pygame
from enum import Enum

from constants import (
    GRAVITY, MAX_FALL_SPEED, MOVE_SPEED, JUMP_FORCE, DOUBLE_JUMP_FORCE,
    DASH_SPEED, DASH_DURATION, DASH_COOLDOWN, WALL_SLIDE_SPEED,
    WALL_JUMP_FORCE_X, WALL_JUMP_FORCE_Y,
    BLUE, RED, YELLOW, GREEN, WHITE
)
from stats import Stats
from weapons import NAIL
from magic import get_spell_by_name, SOUL_BOLT


class PlayerState(Enum):
    IDLE = 0
    RUN = 1
    JUMP = 2
    FALL = 3
    DASH = 4
    WALL_SLIDE = 5
    ATTACK = 6
    HURT = 7
    CASTING = 8
    DEAD = 9


class Player:
    def __init__(self, x, y):
        self.rect = pygame.Rect(x, y, 28, 40)
        self.vel = pygame.Vector2(0, 0)
        self.on_ground = False
        self.facing_right = True
        self.state = PlayerState.IDLE

        # Progression (separate module — see systems/stats.py)
        self.stats = Stats()

        # Abilities unlocked via progression/pickups
        self.can_double_jump = False
        self.can_dash = True
        self.used_double_jump = False

        # Equipped gear
        self.weapon = NAIL
        self.spell = SOUL_BOLT

        # Combat timers
        self.attack_cooldown = 0
        self.spell_cooldown = 0
        self.current_attack = None       # weapons.Attack instance or None
        self.active_projectiles = []     # list[magic.Projectile]

        # Movement timers
        self.is_dashing = False
        self.dash_timer = 0
        self.dash_cooldown_timer = 0
        self.dash_dir = 1

        self.on_wall = False
        self.wall_side = 0

        self.coyote_timer = 0
        self.jump_buffer = 0

        self.invincible_timer = 0

    # ---------------- INPUT ----------------
    def handle_input(self, keys, events):
        if self.state == PlayerState.DEAD:
            return

        move_x = 0
        if keys[pygame.K_a] or keys[pygame.K_LEFT]:
            move_x -= 1
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
            move_x += 1

        if not self.is_dashing and self.state != PlayerState.HURT:
            self.vel.x = move_x * MOVE_SPEED
            if move_x != 0:
                self.facing_right = move_x > 0

        for e in events:
            if e.type != pygame.KEYDOWN:
                continue
            if e.key in (pygame.K_SPACE, pygame.K_w, pygame.K_UP):
                self.jump_buffer = 8
            if e.key == pygame.K_m:
                self.try_dash()
            if e.key == pygame.K_j:
                self.try_attack()
            if e.key == pygame.K_k:
                self.try_cast()

    # ---------------- ACTIONS ----------------
    def try_jump(self):
        if self.on_ground or self.coyote_timer > 0:
            self.vel.y = JUMP_FORCE
            self.on_ground = False
            self.coyote_timer = 0
            self.used_double_jump = False
        elif self.on_wall and not self.on_ground:
            self.vel.y = WALL_JUMP_FORCE_Y
            self.vel.x = -self.wall_side * WALL_JUMP_FORCE_X
            self.on_wall = False
            self.used_double_jump = False
        elif self.can_double_jump and not self.used_double_jump:
            self.vel.y = DOUBLE_JUMP_FORCE
            self.used_double_jump = True

    def try_dash(self):
        if self.can_dash and self.dash_cooldown_timer <= 0 and not self.is_dashing:
            self.is_dashing = True
            self.dash_timer = DASH_DURATION
            self.dash_cooldown_timer = DASH_COOLDOWN
            self.dash_dir = 1 if self.facing_right else -1
            self.vel.y = 0  # cancel vertical velocity during dash

    def try_attack(self):
        if self.attack_cooldown <= 0 and self.state != PlayerState.DEAD:
            self.attack_cooldown = self.weapon.cooldown
            self.current_attack = self.weapon.spawn_attack(self.rect, self.facing_right)

    def try_cast(self):
        if self.spell_cooldown <= 0 and self.state != PlayerState.DEAD:
            result = self.spell.cast(self.stats, self.rect, self.facing_right)
            if result is not None:
                self.spell_cooldown = self.spell.cooldown
                if hasattr(result, "rect"):  # it's a Projectile
                    self.active_projectiles.append(result)
                # heal / nova results are resolved inside cast() or by caller

    def equip_weapon(self, weapon):
        self.weapon = weapon

    def equip_spell(self, spell):
        self.spell = spell

    def take_damage(self, amount, source_rect=None):
        if self.invincible_timer > 0 or self.state == PlayerState.DEAD:
            return
        died = self.stats.damage(amount)
        self.invincible_timer = 90
        self.state = PlayerState.HURT
        if source_rect:
            direction = 1 if self.rect.centerx > source_rect.centerx else -1
            self.vel.x = direction * 8
            self.vel.y = -6
        if died:
            self.state = PlayerState.DEAD
            self.stats.register_death()

    def respawn(self, x, y):
        self.rect.topleft = (x, y)
        self.vel = pygame.Vector2(0, 0)
        self.stats.heal(self.stats.max_health)
        self.stats.lose_currency_on_death()
        self.state = PlayerState.IDLE
        self.invincible_timer = 60

    # ---------------- PHYSICS ----------------
    def apply_physics(self, platforms):
        if self.state == PlayerState.DEAD:
            return

        if self.is_dashing:
            self.vel.x = self.dash_dir * DASH_SPEED
            self.vel.y = 0
            self.dash_timer -= 1
            if self.dash_timer <= 0:
                self.is_dashing = False
        else:
            self.vel.y += GRAVITY
            if self.vel.y > MAX_FALL_SPEED:
                self.vel.y = MAX_FALL_SPEED
            if self.on_wall and self.vel.y > WALL_SLIDE_SPEED and not self.on_ground:
                self.vel.y = WALL_SLIDE_SPEED

            # Knockback is meant as a one-time impulse, not a sustained
            # push: decay the horizontal component while HURT so the
            # player doesn't keep sliding for the entire i-frame window.
            if self.state == PlayerState.HURT:
                self.vel.x *= 0.85
                if abs(self.vel.x) < 0.5:
                    self.vel.x = 0

        self.rect.x += int(self.vel.x)
        self.on_wall = False
        for p in platforms:
            if self.rect.colliderect(p.rect):
                if self.vel.x > 0:
                    self.rect.right = p.rect.left
                    self.on_wall = True
                    self.wall_side = 1
                elif self.vel.x < 0:
                    self.rect.left = p.rect.right
                    self.on_wall = True
                    self.wall_side = -1

        self.rect.y += int(self.vel.y)
        self.on_ground = False
        for p in platforms:
            if self.rect.colliderect(p.rect):
                if self.vel.y > 0:
                    self.rect.bottom = p.rect.top
                    self.on_ground = True
                    self.vel.y = 0
                    self.used_double_jump = False
                elif self.vel.y < 0:
                    self.rect.top = p.rect.bottom
                    self.vel.y = 0

        if self.on_ground:
            self.coyote_timer = 6
        elif self.coyote_timer > 0:
            self.coyote_timer -= 1

        if self.jump_buffer > 0:
            self.jump_buffer -= 1
            can_act = (
                self.on_ground or self.coyote_timer > 0 or self.on_wall
                or (self.can_double_jump and not self.used_double_jump)
            )
            if can_act:
                self.try_jump()
                self.jump_buffer = 0

    def update_state(self):
        if self.state == PlayerState.DEAD:
            return
        if self.state == PlayerState.HURT:
            if self.invincible_timer < 60:
                self.state = PlayerState.IDLE
        elif self.is_dashing:
            self.state = PlayerState.DASH
        elif self.on_wall and not self.on_ground:
            self.state = PlayerState.WALL_SLIDE
        elif not self.on_ground and self.vel.y < 0:
            self.state = PlayerState.JUMP
        elif not self.on_ground and self.vel.y >= 0:
            self.state = PlayerState.FALL
        elif abs(self.vel.x) > 0.5:
            self.state = PlayerState.RUN
        else:
            self.state = PlayerState.IDLE

    # ---------------- MAIN UPDATE ----------------
    def update(self, keys, events, platforms):
        self.handle_input(keys, events)
        self.apply_physics(platforms)
        self.update_state()
        self.stats.regen_mana()

        if self.invincible_timer > 0:
            self.invincible_timer -= 1
        if self.dash_cooldown_timer > 0:
            self.dash_cooldown_timer -= 1
        if self.attack_cooldown > 0:
            self.attack_cooldown -= 1
        if self.spell_cooldown > 0:
            self.spell_cooldown -= 1

        if self.current_attack:
            self.current_attack.update()
            if self.current_attack.is_expired():
                self.current_attack = None

        for proj in self.active_projectiles:
            proj.update()
        self.active_projectiles = [p for p in self.active_projectiles if p.alive]

    # ---------------- DRAW ----------------
    def draw(self, surf, camera):
        color = BLUE
        if self.state == PlayerState.DEAD:
            color = (80, 80, 90)
        elif self.state == PlayerState.HURT and (self.invincible_timer // 5) % 2 == 0:
            color = RED
        elif self.state == PlayerState.DASH:
            color = YELLOW
        elif self.state == PlayerState.WALL_SLIDE:
            color = GREEN

        r = camera.apply(self.rect)
        pygame.draw.rect(surf, color, r, border_radius=4)

        eye_x = r.right - 8 if self.facing_right else r.left + 8
        pygame.draw.circle(surf, WHITE, (eye_x, r.top + 12), 3)

        if self.current_attack:
            self.current_attack.draw(surf, camera)
        for proj in self.active_projectiles:
            proj.draw(surf, camera)
