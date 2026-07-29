"""
ui/tutorial.py
The "How to Play" screen: a read-only list of controls and basic
mechanics, reached from the main menu. Mirrors AchievementsScreen's
shape (a Back button, mouse-driven) so it fits the same dispatch
pattern in main.py without needing anything new there beyond wiring.
"""

import pygame
from constants import SCREEN_WIDTH, SCREEN_HEIGHT, WHITE, GRAY, YELLOW, BG_COLOR, AppState
from menu import Button


# Each entry: a short key/action label and a one-line explanation.
# Kept as data so adding a new control later is a one-line change.
TUTORIAL_ENTRIES = [
    ("A / D or arrows", "Move left and right."),
    ("SPACE", "Jump. Press again in mid-air to double jump, or off a wall to wall-jump."),
    ("SHIFT", "Dash a short distance. Has a brief cooldown before you can dash again."),
    ("J", "Attack. Hold W/Up or S/Down while attacking to swing up or down instead."),
    ("K", "Cast your equipped spell. Costs mana, shown as the blue bar under your health."),
    ("E", "Interact — talk to an NPC (look for a glowing circle), or open a shop zone."),
    ("ESC", "Pause the game."),
]

TUTORIAL_TIPS = [
    "Walking into an item on the ground picks it up automatically.",
    "Dying costs you some of your currency, so spend it before you push your luck.",
    "Reaching the right edge of a level moves you on to the next one.",
    "Mana regenerates slowly — melee is often the safer choice between casts.",
]


class TutorialScreen:
    def __init__(self):
        back_w, back_h = 140, 44
        self.back_button = Button(
            (30, SCREEN_HEIGHT - back_h - 24, back_w, back_h),
            "Back", AppState.MENU
        )

    def update(self, mouse_pos):
        self.back_button.update_hover(mouse_pos)

    def handle_click(self, mouse_pos, mouse_clicked):
        if self.back_button.is_clicked(mouse_pos, mouse_clicked):
            return AppState.MENU
        return None

    def draw(self, surf, title_font, font, small_font):
        surf.fill(BG_COLOR)

        title_surf = title_font.render("How to play", True, WHITE)
        surf.blit(title_surf, (60, 36))

        y = 90
        for key, description in TUTORIAL_ENTRIES:
            key_surf = font.render(key, True, YELLOW)
            desc_surf = small_font.render(description, True, WHITE)
            surf.blit(key_surf, (60, y))
            surf.blit(desc_surf, (60, y + 18))
            y += 36

        y += 8
        tips_title = font.render("Tips", True, YELLOW)
        surf.blit(tips_title, (60, y))
        y += 22
        for tip in TUTORIAL_TIPS:
            tip_surf = small_font.render(f"- {tip}", True, GRAY)
            surf.blit(tip_surf, (60, y))
            y += 18

        self.back_button.draw(surf, font)
