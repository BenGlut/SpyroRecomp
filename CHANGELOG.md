# Changelog

Newest first. Versions follow `0.MINOR.PATCH`: MINOR for something new for the player, PATCH for corrections only.

## 0.4.0 - 2026-12-29

### Added

- **50 pictures a second**: while a level is played, a new picture 50 times a second in place of 25, at the game's own speed. Off by
  default, on the Mods page of the launcher. Menus, pause, dragons, the fairy and film scenes keep 25.
  Spyro and the camera move 50 times a second; a level's creatures and objects keep the console's 25 moves a second.

### Known issues

- With 50 pictures on, some effects that belong to one level (sparkles, for example) may appear twice as often.
- No person has played with it: test scripts only.

### Changed

- The engine is up to date.

## 0.3.0 - 2026-12-28

### Fixed

- With **DualPass HD**, the picture stays in HD after a save state is loaded. A state made with 0.2.0 shows the original textures until the
  game loads new ones (the next level).

### Changed

- The engine is up to date.
- Another pressing of the European disc with the same game program is accepted at set-up (not tried: we have one pressing).

## 0.2.0 - 2026-12-28

### Added

- DualPass HD: textures of the levels and of the title screen's flight made 4 times larger from your own disc, on your computer. Off by default,
  on the Mods page of the launcher. OpenGL only.

### Known issues

- With HD on, the original textures show after a save state is loaded, until the game loads new ones.
- Water, some see-through textures and some menu pictures keep the pictures of the disc.

### Changed

- "Playable Replays" is off by default (it stays on the Mods page). Files that 0.1.0 wrote in `saves/replays` may be deleted.
- Save on the memory card before you update: do not count on a save state made with 0.1.0.
- The program is built without the engine's diagnostic recorders: it needs less memory (333 MB against 483 MB at the end of the same
  8 minutes on an M1 MacBook Pro, at the same speed).
- A newer engine.

### Fixed

- A newer kit unpacked over an older folder now updates the game: the setup window opens and says why, "Generate & rebuild" builds the new
  version, and saves and mods stay. 0.1.0 had no such check.
- On macOS, a Python from python.org without its certificates no longer leaves out one of the tools that the setup downloads.
- A game folder that was moved after its setup can be updated.
- On macOS, a very short gap in the sound that could come the first time a part of the game was played: the engine's cause is repaired (not
  measured in this game yet).

## 0.1.0 - 2026-12-26

### Added

- The European disc (SCES-01438) built into a native program from your own disc, with the free OpenBIOS. The level code on the disc is
  translated ahead, not while you play.
- The game's memory card saves.

### Known issues

- No person has played it yet. The one level finished, Stone Hill, was finished by a script that tried again from save states. Windows and
  Linux are not tested.
- One short sound gap (0.12 s) was measured after 13 minutes on an M1 MacBook Pro that was busy with other programs; the cause is not
  known.
- The Crash Bandicoot: Warped demo that the same disc holds is not in this port.
