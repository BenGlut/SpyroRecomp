# Changelog

Newest first. Versions follow `0.MINOR.PATCH`: MINOR for something new for the player, PATCH for corrections only.

## 0.1.0 - 2026-12-26

### Added

- The European disc (SCES-01438) built into a native program from your own disc, with the free OpenBIOS. The level code on the disc is
  translated ahead, not while you play.
- The game's memory card saves.

### Known issues

- No person has played it yet. The one level finished, Stone Hill, was finished by a script that tried again from save states. Windows and
  Linux are not tested.
- Short sound gaps can happen on an Apple M1: in the last run on an M1 MacBook Pro, one gap of 0.12 s at 13 minutes, with other programs
  busy. None in 30 minutes on a Mac mini (M4). The cause of that gap is not known, and no setting is known to avoid it.
- The Crash Bandicoot: Warped demo that the same disc holds is not in this port.
