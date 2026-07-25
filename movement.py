"""
systems/movement.py
Reusable movement behaviors that enemies compose instead of each
reimplementing their own version of "walk back and forth" or "move
toward the player." Each behavior is a small object with one job:
given an enemy (and, when relevant, the player), decide the enemy's
vel.x / vel.y for this frame.

The payoff: an enemy can hold two behavior objects (say, a slow
Chase for walking and a fast Chase for charging) and just switch
which one it calls per frame, rather than needing a whole separate
class for every speed/flavor combination.

Not every enemy needs this — Hunter's lunge and Flyer's dive are
distinctive enough (tangled up with attack-triggering, not just
movement) that they're left as bespoke code in their own ai_update.
This module covers the movement *shapes* that genuinely repeat.
"""

import math


class MovementBehavior:
    """Base interface. update() should set enemy.vel.x / enemy.vel.y."""
    def update(self, enemy, platforms, player):
        raise NotImplementedError


class PatrolMovement(MovementBehavior):
    """Walks back and forth around the enemy's own start_x, turning at patrol_range."""

    def __init__(self, speed=1.5, patrol_range=60):
        self.speed = speed
        self.patrol_range = patrol_range
        self.direction = 1

    def update(self, enemy, platforms, player):
        enemy.vel.x = self.speed * self.direction
        # Only flip if we're past the edge we're currently heading toward —
        # not just "past some edge" — otherwise a one-frame lag between
        # deciding to flip and actually moving the other way causes the
        # enemy to re-trigger the flip every frame it's still past the
        # edge, vibrating in place there instead of turning around once.
        past_right_edge = enemy.rect.x >= enemy.start_x + self.patrol_range and self.direction > 0
        past_left_edge = enemy.rect.x <= enemy.start_x - self.patrol_range and self.direction < 0
        if past_right_edge or past_left_edge:
            self.direction *= -1
        enemy.facing_right = self.direction > 0


class StationaryMovement(MovementBehavior):
    """Doesn't move horizontally at all — e.g. a turret."""

    def update(self, enemy, platforms, player):
        enemy.vel.x = 0


class HoverMovement(MovementBehavior):
    """Bobs vertically in a sine wave with no horizontal movement, ignoring gravity."""

    def __init__(self, amplitude=1.5, speed=0.05):
        self.amplitude = amplitude
        self.speed = speed
        self.t = 0

    def update(self, enemy, platforms, player):
        self.t += self.speed
        enemy.vel.x = 0
        enemy.vel.y = math.sin(self.t) * self.amplitude


class ChaseMovement(MovementBehavior):
    """Moves directly toward the player's current x position at a constant speed."""

    def __init__(self, speed=3):
        self.speed = speed

    def update(self, enemy, platforms, player):
        dx = player.rect.centerx - enemy.rect.centerx
        enemy.vel.x = self.speed if dx > 0 else -self.speed
        enemy.facing_right = dx > 0


class SeekMovement(MovementBehavior):
    """
    Moves toward a fixed x-coordinate (target_x) rather than the player's
    live position. Used for 'go check where I last saw them' behavior —
    set target_x whenever you want to retarget it, then call update().
    """

    def __init__(self, speed=3, target_x=0):
        self.speed = speed
        self.target_x = target_x

    def update(self, enemy, platforms, player):
        dx = self.target_x - enemy.rect.centerx
        if abs(dx) < 4:
            enemy.vel.x = 0
        else:
            enemy.vel.x = self.speed if dx > 0 else -self.speed
            enemy.facing_right = dx > 0
