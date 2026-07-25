"""
ui/menu.py
The title-screen interface: clickable Play / Achievements / Quit
buttons, plus a read-only achievements list screen. Mouse-driven,
separate from the in-game HUD (ui/hud.py) since it has its own
input model (clicks, not keys) and its own AppState values.
"""

import pygame
from constants import (
    SCREEN_WIDTH, SCREEN_HEIGHT, WHITE, BLACK, GRAY, LIGHT_GRAY,
    YELLOW, GREEN, BG_COLOR, AppState, TITLE
)


class Button:
    def __init__(self, rect, text, action_state):
        self.rect = pygame.Rect(rect)
        self.text = text
        self.action_state = action_state
        self.hovered = False

    def update_hover(self, mouse_pos):
        self.hovered = self.rect.collidepoint(mouse_pos)

    def is_clicked(self, mouse_pos, mouse_clicked):
        return mouse_clicked and self.rect.collidepoint(mouse_pos)

    def draw(self, surf, font):
        color = LIGHT_GRAY if self.hovered else GRAY
        pygame.draw.rect(surf, color, self.rect, border_radius=6)
        pygame.draw.rect(surf, WHITE, self.rect, 2, border_radius=6)
        text_surf = font.render(self.text, True, BLACK if self.hovered else WHITE)
        text_rect = text_surf.get_rect(center=self.rect.center)
        surf.blit(text_surf, text_rect)


class MainMenu:
    def __init__(self):
        cx = SCREEN_WIDTH // 2
        btn_w, btn_h = 220, 48
        gap = 16
        start_y = 225
        step = btn_h + gap

        self.buttons = [
            Button((cx - btn_w // 2, start_y, btn_w, btn_h), "Play", AppState.PLAYING),
            Button((cx - btn_w // 2, start_y + step, btn_w, btn_h), "How to Play", AppState.TUTORIAL),
            Button((cx - btn_w // 2, start_y + 2 * step, btn_w, btn_h), "Achievements", AppState.ACHIEVEMENTS),
            Button((cx - btn_w // 2, start_y + 3 * step, btn_w, btn_h), "Quit", AppState.QUIT),
        ]

    def update(self, mouse_pos):
        for b in self.buttons:
            b.update_hover(mouse_pos)

    def handle_click(self, mouse_pos, mouse_clicked):
        """Returns the new AppState if a button was clicked, else None."""
        if not mouse_clicked:
            return None
        for b in self.buttons:
            if b.is_clicked(mouse_pos, mouse_clicked):
                return b.action_state
        return None

    def draw(self, surf, title_font, font):
        surf.fill(BG_COLOR)

        title_surf = title_font.render(TITLE, True, WHITE)
        title_rect = title_surf.get_rect(center=(SCREEN_WIDTH // 2, 140))
        surf.blit(title_surf, title_rect)

        subtitle = font.render("Hello.__.9910", True, GRAY)
        subtitle_rect = subtitle.get_rect(center=(SCREEN_WIDTH // 2, 185))
        surf.blit(subtitle, subtitle_rect)

        for b in self.buttons:
            b.draw(surf, font)


class AchievementsScreen:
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

    def draw(self, surf, tracker, title_font, font, small_font):
        surf.fill(BG_COLOR)

        title_surf = title_font.render("Achievements", True, WHITE)
        surf.blit(title_surf, (60, 40))

        unlocked = tracker.unlocked_list()
        locked = tracker.locked_list()

        y = 110
        for a in unlocked:
            name_surf = font.render(f"[X] {a.name}", True, YELLOW)
            desc_surf = small_font.render(a.description, True, GRAY)
            surf.blit(name_surf, (60, y))
            surf.blit(desc_surf, (60, y + 26))
            y += 56

        for a in locked:
            name_surf = font.render(f"[ ] {a.name}", True, LIGHT_GRAY)
            desc_surf = small_font.render(a.description, True, GRAY)
            surf.blit(name_surf, (60, y))
            surf.blit(desc_surf, (60, y + 26))
            y += 56

        self.back_button.draw(surf, font)


class PauseOverlay:
    """Drawn on top of the game world when paused."""

    def __init__(self):
        cx = SCREEN_WIDTH // 2
        btn_w, btn_h = 220, 50
        self.resume_button = Button((cx - btn_w // 2, 220, btn_w, btn_h), "Resume", AppState.PLAYING)
        self.menu_button = Button((cx - btn_w // 2, 220 + btn_h + 20, btn_w, btn_h), "Main Menu", AppState.MENU)

    def update(self, mouse_pos):
        self.resume_button.update_hover(mouse_pos)
        self.menu_button.update_hover(mouse_pos)

    def handle_click(self, mouse_pos, mouse_clicked):
        if self.resume_button.is_clicked(mouse_pos, mouse_clicked):
            return AppState.PLAYING
        if self.menu_button.is_clicked(mouse_pos, mouse_clicked):
            return AppState.MENU
        return None

    def draw(self, surf, title_font, font):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 160))
        surf.blit(overlay, (0, 0))

        title_surf = title_font.render("Paused", True, WHITE)
        title_rect = title_surf.get_rect(center=(SCREEN_WIDTH // 2, 160))
        surf.blit(title_surf, title_rect)

        self.resume_button.draw(surf, font)
        self.menu_button.draw(surf, font)
