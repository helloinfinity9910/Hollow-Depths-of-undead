"""
core/constants.py
Global constants: screen size, colors, physics tuning, game states.
Nothing in here should import from other project modules — this sits
at the bottom of the dependency graph so everything else can import it.
"""

# ---------------- SCREEN ----------------
SCREEN_WIDTH = 960
SCREEN_HEIGHT = 540
FPS = 60
TITLE = "Hollow Depths of undead"

# ---------------- PHYSICS ----------------
GRAVITY = 0.6
MAX_FALL_SPEED = 14
MOVE_SPEED = 5
JUMP_FORCE = -13
DOUBLE_JUMP_FORCE = -11
DASH_SPEED = 14
DASH_DURATION = 12
DASH_COOLDOWN = 30
WALL_SLIDE_SPEED = 2
WALL_JUMP_FORCE_X = 8
WALL_JUMP_FORCE_Y = -12

# ---------------- COLORS ----------------
WHITE = (255, 255, 255)
BLACK = (10, 10, 15)
GRAY = (60, 60, 70)
LIGHT_GRAY = (140, 140, 150)
RED = (200, 50, 50)
DARK_RED = (120, 20, 20)
BLUE = (80, 150, 220)
YELLOW = (240, 220, 80)
GREEN = (80, 200, 100)
PURPLE = (160, 90, 220)
ORANGE = (230, 140, 60)
CYAN = (90, 220, 210)
BOSS_COLOR = (90, 30, 130)
BG_COLOR = (18, 16, 28)

# ---------------- GAME STATES (top-level app states) ----------------
class AppState:
    MENU = "MENU"
    TUTORIAL = "TUTORIAL"
    PLAYING = "PLAYING"
    PAUSED = "PAUSED"
    DIALOGUE = "DIALOGUE"
    SHOP = "SHOP"
    ACHIEVEMENTS = "ACHIEVEMENTS"
    GAME_OVER = "GAME_OVER"
    VICTORY = "VICTORY"
    QUIT = "QUIT"

# ---------------- SAVE FILE ----------------
SAVE_PATH = "savegame.json"
