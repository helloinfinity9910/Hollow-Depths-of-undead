"""
ui/dialogue_box.py
Renders an NPC dialogue tree (from data/lore.py) as a text box with
selectable choices, and renders one-off lore popups on level entry.
"""

import pygame
from constants import SCREEN_WIDTH, SCREEN_HEIGHT, WHITE, BLACK, GRAY, YELLOW


class DialogueBox:
    def __init__(self, tree, start_node="start"):
        self.tree = tree
        self.node_key = start_node
        self.selected_index = 0
        self.finished = False

    def current_node(self):
        return self.tree.get(self.node_key)

    def handle_input(self, events):
        node = self.current_node()
        if node is None:
            self.finished = True
            return

        choices = node["choices"]
        for e in events:
            if e.type != pygame.KEYDOWN:
                continue
            if e.key in (pygame.K_w, pygame.K_UP):
                self.selected_index = (self.selected_index - 1) % len(choices)
            elif e.key in (pygame.K_s, pygame.K_DOWN):
                self.selected_index = (self.selected_index + 1) % len(choices)
            elif e.key in (pygame.K_RETURN, pygame.K_j, pygame.K_SPACE):
                chosen = choices[self.selected_index]
                if chosen["next"] is None:
                    self.finished = True
                else:
                    self.node_key = chosen["next"]
                    self.selected_index = 0

    def draw(self, surf, font, small_font):
        node = self.current_node()
        if node is None:
            return

        box_h = 160
        box_rect = pygame.Rect(40, SCREEN_HEIGHT - box_h - 20, SCREEN_WIDTH - 80, box_h)
        pygame.draw.rect(surf, (20, 18, 30), box_rect, border_radius=8)
        pygame.draw.rect(surf, GRAY, box_rect, 2, border_radius=8)

        speaker_surf = font.render(node["speaker"], True, YELLOW)
        surf.blit(speaker_surf, (box_rect.x + 20, box_rect.y + 14))

        text_surf = small_font.render(node["text"], True, WHITE)
        surf.blit(text_surf, (box_rect.x + 20, box_rect.y + 44))

        for i, choice in enumerate(node["choices"]):
            color = YELLOW if i == self.selected_index else WHITE
            prefix = "> " if i == self.selected_index else "  "
            choice_surf = small_font.render(prefix + choice["text"], True, color)
            surf.blit(choice_surf, (box_rect.x + 30, box_rect.y + 80 + i * 22))


class LorePopup:
    """A simpler, non-interactive popup shown once when entering a level."""

    def __init__(self, lore_entry, duration=360):
        self.title = lore_entry["title"]
        self.lines = lore_entry["lines"]
        self.timer = duration
        self.line_index = 0
        self.reveal_timer = 0

    def update(self, events):
        self.timer -= 1
        self.reveal_timer += 1

        for e in events:
            if e.type == pygame.KEYDOWN and e.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_j):
                if self.line_index < len(self.lines) - 1:
                    self.line_index += 1
                    self.reveal_timer = 0
                else:
                    self.timer = 0  # dismiss

    def is_finished(self):
        return self.timer <= 0

    def draw(self, surf, font, small_font):
        box_rect = pygame.Rect(60, 60, SCREEN_WIDTH - 120, 120)
        pygame.draw.rect(surf, (15, 13, 24), box_rect, border_radius=8)
        pygame.draw.rect(surf, GRAY, box_rect, 2, border_radius=8)

        title_surf = font.render(self.title, True, YELLOW)
        surf.blit(title_surf, (box_rect.x + 20, box_rect.y + 14))

        line = self.lines[self.line_index]
        line_surf = small_font.render(line, True, WHITE)
        surf.blit(line_surf, (box_rect.x + 20, box_rect.y + 50))

        hint = small_font.render("Press Enter to continue...", True, GRAY)
        surf.blit(hint, (box_rect.x + 20, box_rect.y + 90))
