"""
entities/particles.py
Small, short-lived visual effects: dust puffs (jump, landing, walking),
a dash streak, and a death burst. Every particle is just a fading dot
or line — no images needed. A Player (or Game) owns a plain list of
these, ticks/draws them each frame, and drops any that have expired,
the same pattern already used for projectiles and hazards elsewhere in
this project.
"""

import random
import pygame


class Particle:
    def __init__(self, x, y, vx, vy, life, color, radius=3, gravity=0.15, fade=True):
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.life = life
        self.max_life = life
        self.color = color
        self.radius = radius
        self.gravity = gravity
        self.fade = fade

    def update(self):
        self.vy += self.gravity
        self.x += self.vx
        self.y += self.vy
        self.life -= 1

    def is_expired(self):
        return self.life <= 0

    def draw(self, surf, camera):
        screen_x, screen_y = camera.apply_pos(self.x, self.y)
        if self.fade:
            pct = max(0.0, self.life / self.max_life)
            alpha = int(255 * pct)
            size = max(1, int(self.radius * pct))
        else:
            alpha = 255
            size = self.radius
        if size <= 0 or alpha <= 0:
            return
        s = pygame.Surface((size * 2, size * 2), pygame.SRCALPHA)
        pygame.draw.circle(s, (*self.color, alpha), (size, size), size)
        surf.blit(s, (screen_x - size, screen_y - size))


def spawn_dust_puff(particles_list, x, y, count=5, color=(200, 190, 170)):
    """A small burst of dust — used for jump takeoff, landing, and footsteps."""
    for _ in range(count):
        vx = random.uniform(-1.2, 1.2)
        vy = random.uniform(-1.6, -0.3)
        life = random.randint(12, 20)
        radius = random.randint(2, 3)
        particles_list.append(Particle(x, y, vx, vy, life, color, radius=radius, gravity=0.1))


def spawn_dash_streak(particles_list, x, y, direction, color=(255, 225, 120)):
    """A couple of quick horizontal streak particles behind a dashing player."""
    for i in range(2):
        vx = -direction * random.uniform(1.5, 2.5)
        vy = random.uniform(-0.3, 0.3)
        life = random.randint(8, 14)
        particles_list.append(Particle(x, y, vx, vy, life, color, radius=3, gravity=0.0))


def spawn_death_burst(particles_list, x, y, count=14, color=(255, 175, 70)):
    """A radiating burst used when something dies — a small 'shatter' of light."""
    for _ in range(count):
        angle = random.uniform(0, 6.283)
        speed = random.uniform(1.5, 4.0)
        vx = speed * pygame.math.Vector2(1, 0).rotate_rad(angle).x
        vy = speed * pygame.math.Vector2(1, 0).rotate_rad(angle).y
        life = random.randint(18, 32)
        radius = random.randint(2, 4)
        particles_list.append(Particle(x, y, vx, vy, life, color, radius=radius, gravity=0.05))


def update_and_draw_particles(particles_list, surf, camera):
    """Convenience: ticks every particle, draws it, and returns the still-alive subset."""
    for p in particles_list:
        p.update()
        p.draw(surf, camera)
    return [p for p in particles_list if not p.is_expired()]
