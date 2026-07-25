"""
ui/shop.py
A clickable shop screen: lists ShopItem entries with cost, highlights
what the player can afford, and buys on click via
systems/inventory.try_purchase. Mouse-driven like ui/menu.py.
"""

import pygame
from constants import (
    SCREEN_WIDTH, SCREEN_HEIGHT, WHITE, GRAY, LIGHT_GRAY, YELLOW, GREEN, BG_COLOR
)
from inventory import try_purchase


class ShopScreen:
    def __init__(self, items):
        self.items = items
        self.row_h = 56
        self.top = 110
        self.feedback = ""
        self.feedback_timer = 0

        back_w, back_h = 140, 44
        self.back_rect = pygame.Rect(30, SCREEN_HEIGHT - back_h - 24, back_w, back_h)
        self.hover_index = -1
        self.back_hovered = False

    def _row_rect(self, i):
        return pygame.Rect(60, self.top + i * self.row_h, SCREEN_WIDTH - 120, self.row_h - 8)

    def update_hover(self, mouse_pos):
        self.hover_index = -1
        for i in range(len(self.items)):
            if self._row_rect(i).collidepoint(mouse_pos):
                self.hover_index = i
                break
        self.back_hovered = self.back_rect.collidepoint(mouse_pos)

    def handle_click(self, mouse_pos, mouse_clicked, player):
        """Returns True if the 'Back' button was clicked (caller should close the shop)."""
        if not mouse_clicked:
            return False

        if self.back_rect.collidepoint(mouse_pos):
            return True

        for i, item in enumerate(self.items):
            if self._row_rect(i).collidepoint(mouse_pos):
                success = try_purchase(player, item)
                if success:
                    self.feedback = f"Bought {item.name}!"
                else:
                    self.feedback = f"Not enough Geo for {item.name}."
                self.feedback_timer = 120
                return False

        return False

    def update(self):
        if self.feedback_timer > 0:
            self.feedback_timer -= 1
        else:
            self.feedback = ""

    def draw(self, surf, player, title_font, font, small_font):
        surf.fill(BG_COLOR)

        title_surf = title_font.render("Shop", True, WHITE)
        surf.blit(title_surf, (60, 40))

        currency_surf = font.render(f"Geo: {player.stats.currency}", True, YELLOW)
        surf.blit(currency_surf, (SCREEN_WIDTH - currency_surf.get_width() - 60, 50))

        for i, item in enumerate(self.items):
            row_rect = self._row_rect(i)
            affordable = player.stats.currency >= item.cost
            hovered = i == self.hover_index

            bg_color = LIGHT_GRAY if hovered and affordable else GRAY
            pygame.draw.rect(surf, bg_color, row_rect, border_radius=6)
            pygame.draw.rect(surf, WHITE, row_rect, 1, border_radius=6)

            name_color = (20, 20, 25) if hovered and affordable else WHITE
            cost_color = GREEN if affordable else (200, 90, 90)

            name_surf = font.render(item.name, True, name_color)
            desc_surf = small_font.render(item.description(), True, (60, 60, 70) if hovered and affordable else GRAY)
            cost_surf = font.render(f"{item.cost} Geo", True, cost_color)

            surf.blit(name_surf, (row_rect.x + 16, row_rect.y + 6))
            surf.blit(desc_surf, (row_rect.x + 16, row_rect.y + 28))
            surf.blit(cost_surf, (row_rect.right - cost_surf.get_width() - 16, row_rect.y + 14))

        if self.feedback:
            fb_surf = small_font.render(self.feedback, True, YELLOW)
            surf.blit(fb_surf, (60, self.top + len(self.items) * self.row_h + 10))

        back_color = LIGHT_GRAY if self.back_hovered else GRAY
        pygame.draw.rect(surf, back_color, self.back_rect, border_radius=6)
        pygame.draw.rect(surf, WHITE, self.back_rect, 2, border_radius=6)
        back_text = font.render("Back", True, (20, 20, 25) if self.back_hovered else WHITE)
        surf.blit(back_text, back_text.get_rect(center=self.back_rect.center))
