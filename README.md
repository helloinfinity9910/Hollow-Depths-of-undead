# Hollow Depths of Undead — Project Structure

## Building a standalone .exe (Windows)

Double-click `build_exe.bat` in this folder (or run it from a terminal).
It installs PyInstaller and builds a single-file executable at
`dist\HollowDepths.exe` — copy just that one file anywhere and it runs
standalone, no Python install needed on the machine you copy it to.

If `py -3.12` isn't the Python you used for pygame, open `build_exe.bat`
in a text editor and change the `PYTHON` line at the top to match.

To build it yourself without the script:
```
py -3.12 -m pip install pyinstaller
py -3.12 -m PyInstaller --onefile --windowed --name HollowDepths main.py
```
`--onefile` bundles everything into one .exe (simplest to share, but a
little slower to start since it unpacks to a temp folder each launch).
`--windowed` stops a console window from popping up behind the game.

## Run it
```
pip install pygame
python main.py
```
(On Windows, if `python` isn't linked to the install that has pygame, use
`py -3.12 main.py` or whichever version you installed pygame into.)

## Folder layout

All files sit in one folder (no subfolders) so imports are simple —
every file just imports its neighbors directly, e.g. `from player import Player`.

```
constants.py      all tunable numbers/colors, plus the AppState enum (menu/playing/paused/etc.)
camera.py         scrolls the world with the player, clamped to level bounds

stats.py          health, mana, currency, level/exp, kill & boss tracking
player.py         movement, physics, state machine; ties into equipped weapon/spell
movement.py       reusable movement behaviors (Patrol, Stationary, Hover, Chase, Seek) enemies compose
enemies.py        Enemy base + Crawler, Flyer, Shooter, Brute, Hunter, HuskGuardian, SunderedKing
sprites.py        small procedural pixel-art poses for the player (original design, not Hollow Knight's)
particles.py      jump/land/walk/dash/death particle effects
weapons.py        4 melee weapons, the Attack hitbox class (forward/up/down), GroundSlamZone hazard
magic.py          5 spells + the Projectile class

pickup.py         world items (weapon/spell/currency/health) the player walks into
npc.py            visible, talkable characters (drawn as a circle) placed via level data
inventory.py      resolves what a pickup or shop purchase actually does
level_loader.py   LEVELS data (platforms/enemies/pickups/npcs/exits) -> build_level() makes real objects
lore.py           level-entry lore, branching NPC/boss dialogue trees, boss death lines
achievements.py   achievement definitions, checked against Stats every frame
save_system.py    persists Stats + achievement unlocks to savegame.json

menu.py           title screen (Play/How to Play/Achievements/Quit), pause overlay
tutorial.py       the "How to Play" screen
hud.py            in-game health/mana/gear display, game-over and victory screens
shop.py           clickable shop screen
dialogue_box.py   renders lore popups and branching dialogue (NPCs and bosses)

main.py           the app-state machine; wires everything above together
```

## Combat

- **Melee** — `J` swings forward, or hold `W`/`Up` or `S`/`Down` while
  pressing `J` for an up/down swing instead (no backward attack). All
  four weapons got a real reach increase, and hits now actually
  knock enemies back *and* briefly stun them (`hitstun_timer` on
  `Enemy` skips their `ai_update()` for a few frames) — knockback used
  to be calculated but never applied, so it had no visible effect.
- **Magic** — mana regen is slower than before on purpose, so melee is
  usually the safer default between casts rather than an afterthought.
- **Directional attacks** use `Attack(direction=...)` in `weapons.py`
  (`"left"/"right"/"up"/"down"`); `knockback_vector()` returns the
  correct push direction for whichever one landed.

## Enemies

| Type | Behavior |
|---|---|
| Crawler | `PatrolMovement` — walks back and forth in a fixed range. Doesn't react to the player. |
| Flyer | `HoverMovement` while idle (sine wave); dives at the player once close (bespoke, not a shared behavior). |
| Shooter | `StationaryMovement` — stands still, fires a projectile at the player periodically. |
| Brute | Two `ChaseMovement` instances (slow walk / fast charge) — swaps between them based on distance and level. Charge speed is deliberately *below* the player's own move speed, so running away in a straight line is a real option, not a mathematical impossibility. |
| Hunter | A real Patrol → Search → Chase → Attack state machine — vision cone, short-range omnidirectional hearing, and a "go check the last known spot" search phase, all gated by a vertical range so jumping over an enemy's head works as real evasion. |
| Husk Guardian | A tougher, named Brute variant — the level 4 mid-boss. |
| **Sundered King** | The level 5 final boss — see below. |

Movement lives in `movement.py` as small composable objects rather than
being hardcoded per enemy class — see that file's docstring for why.

### Sundered King (final boss)

- **Two phases** — phase 2 kicks in at 50% health.
- **Temporary invincibility** on the phase-1→2 transition (~1 second):
  damage is refused entirely (`self.invincible`) while it "powers up,"
  reusing the same `hitstun_timer` mechanism that holds any hit enemy
  still, just self-triggered instead of caused by the player.
  visible as a flashing gold outline.
- **Summons minions** — phase 2 periodically calls in up to 2 Crawlers,
  handed off via `pending_summons` / `consume_summons()` (same pattern
  Shooter already uses for its projectiles).
- **Environmental attack** — a ground slam spawns `GroundSlamZone`
  hazards (`weapons.py`) that show a red warning outline for about half
  a second *before* they actually deal damage, so it punishes standing
  still rather than being an unavoidable hit.
- **Dialogue** — entering the level triggers a branching intro
  (`sundered_king_intro` in `lore.py`) with several reply options
  instead of the usual lore popup; defeating it plays a short,
  non-branching death scene (`BOSS_DEATH_LINES`) before the victory
  screen.

Tested end-to-end with an actual scripted playthrough (not just each
mechanic in isolation): a player with roughly the level/gear you'd have
from playing through the earlier levels normally wins in well under a
minute, taking real but non-lethal damage along the way, and both the
summon and the ground slam get a chance to fire naturally.

## Levels

Five rooms, chained by exit zones at the right edge of each: `forgotten_hollow`
→ `brute_hall` → `sunken_archive` → `throne_of_husks` (Husk Guardian, mid-boss)
→ `sundered_throne` (Sundered King, final boss — no exit; beating it
triggers the victory screen). All levels are noticeably bigger than the
originals, with more platforms and enemies to match.

There's currently no way to travel backward through the chain — if
you want to grind more levels/currency before a fight, do it before
walking through that level's exit zone.

## NPCs

Placed via a level's `"npcs"` list in `level_loader.py`, drawn as a
glowing circle with a small floating marker (`entities/npc.py`) so
they're actually visible in the world — the very first version of this
had a working interaction zone with nothing drawn there at all, which
is why it was impossible to find. Walk up and press `E`.

## Controls
- `A` / `D` or arrows — move
- `SPACE` / `W` — jump (double jump + wall jump supported)
- `SHIFT` — dash
- `J` — attack (hold `W`/`S` for an up/down swing)
- `K` — cast spell (uses equipped spell, costs mana)
- `E` — interact (talk to an NPC / open a shop when standing in its zone)
- `ESC` — pause

All of this is also in-game under **How to Play** on the main menu.

## Extending it
- **New weapon/spell:** add an entry to `ALL_WEAPONS` / `ALL_SPELLS` in
  `weapons.py` / `magic.py`, then equip it via a pickup or the shop.
- **New enemy:** subclass `Enemy` in `enemies.py`, register it in
  `ENEMY_CLASSES`, reference its key in a level's `"enemies"` list. If
  it should have its own attack (not just contact damage), set
  `self.active_attack` to a `weapons.Attack` instance the way `Hunter`
  does. For movement, reach for an existing behavior in `movement.py`
  first before writing new movement logic by hand.
- **New level:** add an entry to `LEVELS` in `level_loader.py`,
  including an `"exit_zone"` + `"next_level"` if it should connect
  onward (or `None` for a dead end / finale), and an `"npcs"` list if
  it should have any.
- **New achievement:** add an `Achievement(...)` to `achievements.py`
  with a `condition_fn` that reads from `Stats`.
- **New dialogue/lore:** add entries to `LORE_ENTRIES` / `DIALOGUE_TREES`
  / `BOSS_DEATH_LINES` in `lore.py`.
- **Boss fights:** tag any enemy with `self.is_boss = True` and
  `self.boss_name = "..."`; if it's also the last level in the chain,
  defeating it triggers the victory screen (with a death scene first,
  if one's defined in `BOSS_DEATH_LINES`).
- **New sprite pose:** add a text grid + palette in `sprites.py` and a
  `build_sprite(...)` call — no image files or art tools needed.
- **New particle effect:** `entities/particles.py` has generic
  `Particle` plus a few spawn helpers; add another spawn function
  there for anything beyond dust/streak/burst.

## Note on scope
The whole cast has small procedural pixel-art sprites now (player poses
for idle/walk/jump/wall-slide, plus one static silhouette per enemy
type) — all original designs, not modeled on any existing character.
Jump, landing, walking, dash, and death all have particle effects too.
Recoloring is derived from each enemy's own `self.color` rather than
baked into the sprite, which is what lets HuskGuardian reuse Brute's
exact silhouette while still rendering in its own distinct color — see
`build_recolored_sprite()` in `sprites.py`. No sound yet. The
architecture is built so both are easy to keep expanding without
restructuring the code.
