"""
main.py
Entry point. Owns the top-level AppState machine (menu / playing /
paused / dialogue / achievements / game over) and the per-frame
update/draw dispatch. Game logic itself lives in the entities/ and
systems/ modules — this file mostly wires them together.

Run with: python main.py
"""

import pygame
import sys

from constants import (
    SCREEN_WIDTH, SCREEN_HEIGHT, FPS, TITLE, BG_COLOR, AppState, WHITE
)  # WHITE used for the shop-zone interact prompt
from camera import Camera
from player import Player, PlayerState
from level_loader import build_level
from stats import Stats
from achievements import AchievementTracker
from save_system import save_game, load_game
import weapons as weapon_lib
import magic as magic_lib
from lore import get_lore, get_dialogue_tree, get_boss_death_lines
from menu import MainMenu, AchievementsScreen, PauseOverlay
from tutorial import TutorialScreen
from hud import draw_hud, draw_achievement_popup, draw_game_over, draw_victory
from dialogue_box import LorePopup, DialogueBox
from shop import ShopScreen
from inventory import check_and_collect_pickups, build_default_shop


class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption(TITLE)
        self.clock = pygame.time.Clock()

        self.title_font = pygame.font.SysFont(None, 48)
        self.font = pygame.font.SysFont(None, 26)
        self.small_font = pygame.font.SysFont(None, 20)

        self.app_state = AppState.MENU
        self.main_menu = MainMenu()
        self.tutorial_screen = TutorialScreen()
        self.achievements_screen = AchievementsScreen()
        self.pause_overlay = PauseOverlay()

        self.achievement_tracker = AchievementTracker()
        self.achievement_popup = None
        self.achievement_popup_timer = 0

        self.current_level_key = "forgotten_hollow"
        self.player = None
        self.camera = None
        self.platforms = []
        self.enemies = []
        self.pickups = []
        self.npcs = []
        self.shop_zone = None
        self.exit_zone = None
        self.next_level_key = None
        self._enemy_projectiles = []
        self._environmental_hazards = []
        self.shop_screen = ShopScreen(build_default_shop())

        self.lore_popup = None
        self.dialogue_box = None
        self.death_scene_popup = None
        self._pending_victory = False

        self._load_saved_progress()
        self._start_level(self.current_level_key)

    # ---------------- SETUP HELPERS ----------------
    def _load_saved_progress(self):
        stats_dict, achievements_dict = load_game()
        self._loaded_stats_dict = stats_dict
        if achievements_dict:
            self.achievement_tracker.load_dict(achievements_dict)

    def _start_level(self, level_key):
        level = build_level(level_key)
        self.platforms = level["platforms"]
        self.enemies = level["enemies"]
        self.pickups = level["pickups"]
        self.npcs = level["npcs"]
        self.shop_zone = level["shop_zone"]
        self.exit_zone = level["exit_zone"]
        self.next_level_key = level["next_level"]
        self.camera = Camera(*level["size"])
        self._enemy_projectiles = []  # don't let a shooter's bolt from the old level carry over
        self._environmental_hazards = []
        self.death_scene_popup = None
        self._pending_victory = False

        if self.player is None:
            self.player = Player(*level["spawn"])
            if self._loaded_stats_dict:
                self.player.stats = Stats.from_dict(self._loaded_stats_dict)
            # Starter loadout
            self.player.equip_weapon(weapon_lib.NAIL)
            self.player.equip_spell(magic_lib.SOUL_BOLT)
        else:
            self.player.rect.topleft = level["spawn"]
            self.player.vel.update(0, 0)

        self.current_level_key = level_key

        boss_intro_key = level.get("boss_intro_dialogue")
        if boss_intro_key:
            tree = get_dialogue_tree(boss_intro_key)
            self.lore_popup = None
            if tree:
                self.dialogue_box = DialogueBox(tree)
                self.app_state = AppState.DIALOGUE
        else:
            lore_entry = get_lore(level["lore_id"]) if level["lore_id"] else None
            self.lore_popup = LorePopup(lore_entry) if lore_entry else None

    # ---------------- MAIN LOOP ----------------
    def run(self):
        while self.app_state != AppState.QUIT:
            events = pygame.event.get()
            for e in events:
                if e.type == pygame.QUIT:
                    self.app_state = AppState.QUIT

            mouse_pos = pygame.mouse.get_pos()
            mouse_clicked = any(e.type == pygame.MOUSEBUTTONDOWN and e.button == 1 for e in events)
            keys = pygame.key.get_pressed()

            if self.app_state == AppState.MENU:
                self._update_menu(events, mouse_pos, mouse_clicked)
            elif self.app_state == AppState.TUTORIAL:
                self._update_tutorial(events, mouse_pos, mouse_clicked)
            elif self.app_state == AppState.PLAYING:
                self._update_playing(events, keys)
            elif self.app_state == AppState.PAUSED:
                self._update_paused(events, mouse_pos, mouse_clicked)
            elif self.app_state == AppState.DIALOGUE:
                self._update_dialogue(events)
            elif self.app_state == AppState.SHOP:
                self._update_shop(events, mouse_pos, mouse_clicked)
            elif self.app_state == AppState.ACHIEVEMENTS:
                self._update_achievements(events, mouse_pos, mouse_clicked)
            elif self.app_state == AppState.GAME_OVER:
                self._update_game_over(events)
            elif self.app_state == AppState.VICTORY:
                self._update_victory(events)

            self._draw()
            pygame.display.flip()
            self.clock.tick(FPS)

        save_game(self.player.stats, self.achievement_tracker)
        pygame.quit()
        sys.exit()

    # ---------------- STATE UPDATES ----------------
    def _update_menu(self, events, mouse_pos, mouse_clicked):
        self.main_menu.update(mouse_pos)
        new_state = self.main_menu.handle_click(mouse_pos, mouse_clicked)
        if new_state:
            self.app_state = new_state

    def _update_paused(self, events, mouse_pos, mouse_clicked):
        for e in events:
            if e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE:
                self.app_state = AppState.PLAYING
                return
        self.pause_overlay.update(mouse_pos)
        new_state = self.pause_overlay.handle_click(mouse_pos, mouse_clicked)
        if new_state:
            self.app_state = new_state

    def _update_achievements(self, events, mouse_pos, mouse_clicked):
        self.achievements_screen.update(mouse_pos)
        new_state = self.achievements_screen.handle_click(mouse_pos, mouse_clicked)
        if new_state:
            self.app_state = new_state

    def _update_tutorial(self, events, mouse_pos, mouse_clicked):
        self.tutorial_screen.update(mouse_pos)
        new_state = self.tutorial_screen.handle_click(mouse_pos, mouse_clicked)
        if new_state:
            self.app_state = new_state

    def _update_dialogue(self, events):
        self.dialogue_box.handle_input(events)
        if self.dialogue_box.finished:
            self.dialogue_box = None
            self.app_state = AppState.PLAYING

    def _update_shop(self, events, mouse_pos, mouse_clicked):
        for e in events:
            if e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE:
                self.app_state = AppState.PLAYING
                return
        self.shop_screen.update()
        self.shop_screen.update_hover(mouse_pos)
        should_close = self.shop_screen.handle_click(mouse_pos, mouse_clicked, self.player)
        if should_close:
            self.app_state = AppState.PLAYING

    def _update_game_over(self, events):
        for e in events:
            if e.type == pygame.KEYDOWN and e.key == pygame.K_RETURN:
                self.player.respawn(*self._current_spawn())
                self.app_state = AppState.PLAYING

    def _update_victory(self, events):
        for e in events:
            if e.type == pygame.KEYDOWN and e.key == pygame.K_RETURN:
                self._start_level("forgotten_hollow")
                self.app_state = AppState.MENU

    def _current_spawn(self):
        from level_loader import LEVELS
        return LEVELS[self.current_level_key]["player_spawn"]

    def _update_playing(self, events, keys):
        for e in events:
            if e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE:
                self.app_state = AppState.PAUSED
                return
            if e.type == pygame.KEYDOWN and e.key == pygame.K_e:
                if self.shop_zone and self.player.rect.colliderect(self.shop_zone):
                    self.app_state = AppState.SHOP
                    return
                self._try_start_dialogue()
                if self.app_state == AppState.DIALOGUE:
                    return

        if self.exit_zone and self.next_level_key and self.player.rect.colliderect(self.exit_zone):
            self._start_level(self.next_level_key)
            return

        if self.death_scene_popup:
            self.death_scene_popup.update(events)
            if self.death_scene_popup.is_finished():
                self.death_scene_popup = None
                if self._pending_victory:
                    self._pending_victory = False
                    self.app_state = AppState.VICTORY
            return

        if self.lore_popup:
            self.lore_popup.update(events)
            if self.lore_popup.is_finished():
                self.lore_popup = None
            return  # freeze gameplay while lore popup is showing

        self.player.update(keys, events, self.platforms)

        for pickup in self.pickups:
            pickup.update()
        check_and_collect_pickups(self.player, self.pickups)
        self.pickups = [p for p in self.pickups if not p.collected]

        for npc in self.npcs:
            npc.update()

        # Gather all attacks that can hit enemies this frame
        active_hitboxes = []
        if self.player.current_attack:
            active_hitboxes.append(self.player.current_attack)

        self._boss_defeated_this_frame = False
        pending_enemy_projectiles = []
        for enemy in self.enemies:
            enemy.update(self.platforms, self.player, active_hitboxes)

            # Shooters queue up projectiles the game loop needs to spawn
            if hasattr(enemy, "consume_projectile"):
                proj = enemy.consume_projectile()
                if proj:
                    pending_enemy_projectiles.append(proj)

            # Bosses can queue up summoned minions and environmental hazards
            if hasattr(enemy, "consume_summons"):
                new_minions = enemy.consume_summons()
                if new_minions:
                    self.enemies.extend(new_minions)

            if hasattr(enemy, "consume_slam_zones"):
                new_zones = enemy.consume_slam_zones()
                if new_zones:
                    self._environmental_hazards.extend(new_zones)

            if enemy.alive and self.player.invincible_timer <= 0 and enemy.rect.colliderect(self.player.rect):
                self.player.take_damage(enemy.contact_damage, enemy.rect)

            if (enemy.alive and enemy.active_attack and self.player.invincible_timer <= 0
                    and enemy.active_attack.rect.colliderect(self.player.rect)):
                self.player.take_damage(enemy.active_attack.damage, enemy.rect)

            if not enemy.alive and enemy.health <= 0 and not getattr(enemy, "_counted", False):
                enemy._counted = True
                self.player.stats.register_kill(enemy.type_name)
                if getattr(enemy, "is_boss", False):
                    self.player.stats.register_boss_kill(enemy.boss_name)
                    self.player.stats.add_currency(100)
                    self.player.stats.add_exp(200)
                    if self.next_level_key is None:
                        death_lines = get_boss_death_lines(enemy.boss_name)
                        if death_lines:
                            self.death_scene_popup = LorePopup(death_lines)
                            self._pending_victory = True
                        else:
                            self._boss_defeated_this_frame = True
                else:
                    self.player.stats.add_currency(10)
                    self.player.stats.add_exp(15)

        # Player projectiles hitting enemies
        for proj in self.player.active_projectiles:
            for enemy in self.enemies:
                if enemy.alive and proj.alive and proj.rect.colliderect(enemy.rect) and id(enemy) not in proj.hit_targets:
                    proj.on_hit(id(enemy))
                    enemy.health -= proj.damage
                    enemy.hit_flash = 10
                    self.player.stats.register_damage_dealt(proj.damage)
                    if enemy.health <= 0:
                        enemy.alive = False

        # Enemy projectiles hitting player (shooters)
        self._enemy_projectiles.extend(pending_enemy_projectiles)
        for proj in self._enemy_projectiles:
            proj.update()
            if proj.alive and proj.rect.colliderect(self.player.rect):
                self.player.take_damage(proj.damage, proj.rect)
                proj.alive = False
        self._enemy_projectiles = [p for p in self._enemy_projectiles if p.alive]

        for zone in self._environmental_hazards:
            zone.update()
            if (zone.is_active() and self.player.invincible_timer <= 0
                    and id(self.player) not in zone.hit_targets and zone.rect.colliderect(self.player.rect)):
                zone.hit_targets.add(id(self.player))
                self.player.take_damage(zone.damage, zone.rect)
        self._environmental_hazards = [z for z in self._environmental_hazards if not z.is_expired()]

        if self.player.current_attack:
            for enemy in self.enemies:
                if enemy.alive and self.player.current_attack.rect.colliderect(enemy.rect):
                    if enemy.take_hit(self.player.current_attack):
                        self.player.stats.register_damage_dealt(self.player.current_attack.damage)

        self.camera.update(self.player.rect)
        self.achievement_tracker.update(self.player.stats)

        popup = self.achievement_tracker.pop_notification()
        if popup:
            self.achievement_popup = popup
            self.achievement_popup_timer = 180
        if self.achievement_popup_timer > 0:
            self.achievement_popup_timer -= 1
        else:
            self.achievement_popup = None

        if self._boss_defeated_this_frame:
            self.app_state = AppState.VICTORY
        elif self.player.state == PlayerState.DEAD:
            self.app_state = AppState.GAME_OVER

    def _try_start_dialogue(self):
        for npc in self.npcs:
            if self.player.rect.colliderect(npc.interact_rect):
                tree = get_dialogue_tree(npc.dialogue_key)
                if tree:
                    self.dialogue_box = DialogueBox(tree)
                    self.app_state = AppState.DIALOGUE
                return

    # ---------------- DRAW ----------------
    def _draw(self):
        if self.app_state == AppState.MENU:
            self.main_menu.draw(self.screen, self.title_font, self.font)
            return

        if self.app_state == AppState.ACHIEVEMENTS:
            self.achievements_screen.draw(
                self.screen, self.achievement_tracker, self.title_font, self.font, self.small_font
            )
            return

        if self.app_state == AppState.TUTORIAL:
            self.tutorial_screen.draw(self.screen, self.title_font, self.font, self.small_font)
            return

        # Everything below draws the game world first (playing, paused,
        # dialogue, and game-over all show the world underneath an overlay)
        if self.app_state == AppState.SHOP:
            self.shop_screen.draw(self.screen, self.player, self.title_font, self.font, self.small_font)
            return

        self.screen.fill(BG_COLOR)
        for p in self.platforms:
            p.draw(self.screen, self.camera)
        for pickup in self.pickups:
            pickup.draw(self.screen, self.camera, self.small_font)
        for npc in self.npcs:
            npc.draw(self.screen, self.camera, self.small_font)
        for enemy in self.enemies:
            enemy.draw(self.screen, self.camera)
        for proj in self._enemy_projectiles:
            proj.draw(self.screen, self.camera)
        for zone in self._environmental_hazards:
            zone.draw(self.screen, self.camera)
        self.player.draw(self.screen, self.camera)
        draw_hud(self.screen, self.player, self.font, self.small_font)
        draw_achievement_popup(self.screen, self.achievement_popup, self.font, self.small_font)

        if self.shop_zone and self.app_state == AppState.PLAYING and self.player.rect.colliderect(self.shop_zone):
            prompt_surf = self.small_font.render("Press E to shop", True, WHITE)
            prompt_rect = prompt_surf.get_rect(center=(self.shop_zone.centerx, self.shop_zone.top - 12))
            self.screen.blit(prompt_surf, self.camera.apply(prompt_rect))

        if self.app_state == AppState.PLAYING:
            for npc in self.npcs:
                if self.player.rect.colliderect(npc.interact_rect):
                    prompt_surf = self.small_font.render("Press E to talk", True, WHITE)
                    prompt_rect = prompt_surf.get_rect(center=(npc.x, npc.y - npc.radius - 30))
                    self.screen.blit(prompt_surf, self.camera.apply(prompt_rect))
                    break

        if self.lore_popup:
            self.lore_popup.draw(self.screen, self.font, self.small_font)
        elif self.death_scene_popup:
            self.death_scene_popup.draw(self.screen, self.font, self.small_font)

        if self.app_state == AppState.PAUSED:
            self.pause_overlay.draw(self.screen, self.title_font, self.font)
        elif self.app_state == AppState.DIALOGUE and self.dialogue_box:
            self.dialogue_box.draw(self.screen, self.font, self.small_font)
        elif self.app_state == AppState.GAME_OVER:
            draw_game_over(self.screen, self.player.stats, self.font, self.title_font)
        elif self.app_state == AppState.VICTORY:
            draw_victory(self.screen, self.player.stats, self.font, self.title_font)


if __name__ == "__main__":
    Game().run()
