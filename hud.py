"""
ui/hud.py
On-screen display during gameplay: health pips, mana bar, equipped
weapon/spell names, currency, and an achievement-unlock popup banner.
Reads from player.stats / player.weapon / player.spell but never
mutates them — HUD is display-only.
"""

import pygame
from constants import WHITE, RED, GRAY, GREEN, YELLOW, CYAN, BLACK


def draw_hud(surf, player, font, small_font):
    stats = player.stats

    # Health pips
    for i in range(stats.max_health):
        x = 24 + i * 26
        color = RED if i < stats.health else GRAY
        pygame.draw.circle(surf, color, (x, 24), 10)
        pygame.draw.circle(surf, WHITE, (x, 24), 10, 1)

    # Mana bar
    mana_bar_rect = pygame.Rect(24, 44, 140, 10)
    pygame.draw.rect(surf, (30, 30, 40), mana_bar_rect)
    pct = stats.mana / stats.max_mana if stats.max_mana else 0
    fill_rect = pygame.Rect(mana_bar_rect.x, mana_bar_rect.y, int(mana_bar_rect.width * pct), mana_bar_rect.height)
    pygame.draw.rect(surf, CYAN, fill_rect)
    pygame.draw.rect(surf, WHITE, mana_bar_rect, 1)

    # Dash readiness indicator
    dash_ready = player.dash_cooldown_timer <= 0
    dash_color = GREEN if dash_ready else GRAY
    pygame.draw.rect(surf, dash_color, (24, 60, 60, 6))
    pygame.draw.rect(surf, WHITE, (24, 60, 60, 6), 1)

    # Equipped gear + currency + level, right side of screen
    gear_text = small_font.render(f"Weapon: {player.weapon.name}", True, WHITE)
    spell_text = small_font.render(f"Spell: {player.spell.name}", True, WHITE)
    currency_text = small_font.render(f"Geo: {stats.currency}", True, YELLOW)
    level_text = small_font.render(f"Lv.{stats.level}  Kills: {stats.kills_total}", True, WHITE)

    surf.blit(gear_text, (surf.get_width() - gear_text.get_width() - 20, 16))
    surf.blit(spell_text, (surf.get_width() - spell_text.get_width() - 20, 36))
    surf.blit(currency_text, (surf.get_width() - currency_text.get_width() - 20, 56))
    surf.blit(level_text, (surf.get_width() - level_text.get_width() - 20, 76))

    controls = small_font.render(
        "A/D move | SPACE jump | SHIFT dash | J attack | K spell | ESC pause",
        True, GRAY
    )
    surf.blit(controls, (24, surf.get_height() - 26))


def draw_achievement_popup(surf, achievement, font, small_font, alpha=255):
    """Small banner in the top-center announcing a newly unlocked achievement."""
    if achievement is None:
        return

    box_w, box_h = 320, 60
    box_rect = pygame.Rect((surf.get_width() - box_w) // 2, 20, box_w, box_h)

    popup_surf = pygame.Surface((box_w, box_h), pygame.SRCALPHA)
    pygame.draw.rect(popup_surf, (20, 18, 30, min(alpha, 230)), popup_surf.get_rect(), border_radius=8)
    pygame.draw.rect(popup_surf, (*YELLOW, min(alpha, 255)), popup_surf.get_rect(), 2, border_radius=8)

    title_surf = font.render("Achievement Unlocked", True, YELLOW)
    name_surf = small_font.render(achievement.name, True, WHITE)

    popup_surf.blit(title_surf, (14, 8))
    popup_surf.blit(name_surf, (14, 32))

    surf.blit(popup_surf, box_rect.topleft)


def draw_game_over(surf, stats, font, title_font):
    overlay = pygame.Surface(surf.get_size(), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 180))
    surf.blit(overlay, (0, 0))

    title_surf = title_font.render("You Died", True, RED)
    title_rect = title_surf.get_rect(center=(surf.get_width() // 2, surf.get_height() // 2 - 40))
    surf.blit(title_surf, title_rect)

    info_surf = font.render(
        f"Kills: {stats.kills_total}   Geo lost   Press ENTER to respawn",
        True, WHITE
    )
    info_rect = info_surf.get_rect(center=(surf.get_width() // 2, surf.get_height() // 2 + 20))
    surf.blit(info_surf, info_rect)


def draw_victory(surf, stats, font, title_font):
    """Shown after the player defeats the final level's boss."""
    overlay = pygame.Surface(surf.get_size(), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 180))
    surf.blit(overlay, (0, 0))

    title_surf = title_font.render("The hollow is quiet", True, YELLOW)
    title_rect = title_surf.get_rect(center=(surf.get_width() // 2, surf.get_height() // 2 - 60))
    surf.blit(title_surf, title_rect)

    stats_surf = font.render(
        f"Kills: {stats.kills_total}   Level: {stats.level}   Geo: {stats.currency}",
        True, WHITE
    )
    stats_rect = stats_surf.get_rect(center=(surf.get_width() // 2, surf.get_height() // 2 - 10))
    surf.blit(stats_surf, stats_rect)

    prompt_surf = font.render("Press ENTER to return to the menu", True, GRAY)
    prompt_rect = prompt_surf.get_rect(center=(surf.get_width() // 2, surf.get_height() // 2 + 30))
    surf.blit(prompt_surf, prompt_rect)
