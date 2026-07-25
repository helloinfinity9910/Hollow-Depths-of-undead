# Hollow Depths of undead — Project Structure

## Run it
```
pip install pygame
python main.py
(If it says no file then: 
dir
(cd hollow_game_flat
dir) paste both at once                                             )
```
(On Windows, if `python` isn't linked to the install that has pygame, use
`py -3.12 main.py` or whichever version you installed pygame into.)
(If it says no file then: 
dir
(cd hollow_game_flat
dir) paste both at once                                             )

## Folder layout

All files sit in one folder (no subfolders) so imports are simple —
every file just imports its neighbors directly, e.g. `from player import Player`.

```
constants.py      all tunable numbers/colors, plus the AppState enum (menu/playing/paused/etc.)
camera.py         scrolls the world with the player, clamped to level bounds

stats.py          health, mana, currency, level/exp, kill & boss tracking
player.py         movement, physics, state machine; ties into equipped weapon/spell
enemies.py        Enemy base class + Crawler, Flyer, Shooter, Brute, Hunter, HuskGuardian
weapons.py        4 melee weapons + the Attack hitbox class
magic.py          5 spells + the Projectile class

pickup.py         world items (weapon/spell/currency/health) the player walks into
inventory.py      resolves what a pickup or shop purchase actually does
level_loader.py   LEVELS data (platforms/enemies/pickups/exits) -> build_level() makes real objects
lore.py           level-entry lore text + a branching NPC dialogue tree
achievements.py   achievement definitions, checked against Stats every frame
save_system.py    persists Stats + achievement unlocks to savegame.json

menu.py           title screen (Play/How to Play/Achievements/Quit), pause overlay
tutorial.py       the "How to Play" screen
hud.py            in-game health/mana/gear display, game-over and victory screens
shop.py           clickable shop screen
dialogue_box.py   renders lore popups and NPC conversations

main.py           the app-state machine; wires everything above together
```

## Enemies

| Type | Behavior |
|---|---|
| Crawler | Walks back and forth in a fixed patrol range. Doesn't react to the player. |
| Flyer | Hovers in a sine wave; dives at the player once they're close. |
| Shooter | Stands still, fires a projectile at the player periodically. |
| Brute | Slow, tanky; charges in a straight line once the player is close and roughly level with it. |
| **Hunter** | Patrols until the player enters a wide detection radius, then actively chases them, then lunges with a real telegraphed attack hitbox (not just contact damage) once close enough. |
| **Husk Guardian** | A much tougher, named Brute variant used as the level 4 boss. Defeating it triggers the victory screen and the "Boss Slayer" achievement. |

## Levels

Four rooms, chained by exit zones at the right edge of each (walking into
one loads the next): `forgotten_hollow` → `brute_hall` → `sunken_archive`
→ `throne_of_husks` (final boss, no exit — beating the Husk Guardian here
triggers the victory screen).

## Controls
- `A` / `D` or arrows — move
- `SPACE` / `W` — jump (double jump + wall jump supported)
- `M` — dash
- `J` — melee attack (uses equipped weapon)
- `K` — cast spell (uses equipped spell, costs mana)
- `E` — interact (talk to NPC / open a shop when standing in its zone)
- `ESC` — pause

All of this is also in-game now under **How to Play** on the main menu.

## Extending it
- **New weapon/spell:** add an entry to `ALL_WEAPONS` / `ALL_SPELLS` in
  `weapons.py` / `magic.py`, then equip it via a pickup or the shop.
- **New enemy:** subclass `Enemy` in `enemies.py`, register it in
  `ENEMY_CLASSES`, reference its key in a level's `"enemies"` list. If
  it should have its own attack (not just contact damage), set
  `self.active_attack` to a `weapons.Attack` instance the way `Hunter`
  does — the base class handles the timer and drawing it for you.
- **New level:** add an entry to `LEVELS` in `level_loader.py`, including
  an `"exit_zone"` + `"next_level"` if it should connect onward (or
  `None` for a dead end / finale).
- **New achievement:** add an `Achievement(...)` to `achievements.py`
  with a `condition_fn` that reads from `Stats`.
- **New dialogue/lore:** add entries to `LORE_ENTRIES` / `DIALOGUE_TREES`
  in `lore.py`.
- **Boss fights:** tag any enemy with `self.is_boss = True` and
  `self.boss_name = "..."` (see `HuskGuardian`) and the game loop will
  register a proper boss kill; if it's also the last level in the chain
  (`next_level` is `None`), defeating it triggers the victory screen.

## Note on scope
Still a mechanics scaffold, not a finished game — no sprite art
(everything draws as colored rectangles) and no sound. The architecture
is built so you can drop in art/audio and keep expanding content without
restructuring the code.
