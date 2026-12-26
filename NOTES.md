# Spyro the Dragon (Europe (PAL)): notes

"Read" means read in the code or on the disc; nothing here was seen in a running game yet, unless it says so.

## Disc

- 1 track, no CD audio.
- Track 1: 732,391,632 bytes, MD5 8802a4466be7e522db3f6fc3da4830f8, SHA-1 52bba2f6a7eec6ac7dc4d08de13a01b0bbce30b6, CRC-32 adb35999.
- Serial SCES-01438, volume SPYRO. Program SCES_014.38: load 0x80010000, entry 0x80060D10, size 0x6C000.

## Code (read on the disc, 2026-12-26)

- **Two programs.** `SCES_014.38` is the game. `S0/CRASH.EXE` (with `S0/WARP.BIN` and `S0/*.NS?`) is the Crash Bandicoot: Warped demo: the game
  starts it with LoadExec (code at 0x80030B20, "Launching Crash Demo"). It is not compiled and the port has not tried it.
- **Code loaded during play** is in `WAD.WAD`: 37 whole members. Members 21, 23, ... 89 (one a level) load at 0x800813DC; members 2 and 93 load at
  0x80081428, where the program's zeroed memory ends. `tools/study/overlays.py` writes them into `aot/overlays.json` (positions and hashes only),
  so `generate` translates them ahead. The reasons for the two addresses are at the top of that script.
- **Copy protection:** none found. The program and the 37 members never touch the debug registers that LibCrypt code uses (the same count finds
  18 such instructions in the program of Crash Bash, which is protected), and psxrecomp's list of protected discs does not name SCES-01438.
- **Video standard:** neither the program nor the members read the BIOS region letter (no address in 0xBFC7xxxx), so OpenBIOS cannot change
  it. To confirm at the title with `vblank_rate`.
- **Music:** `MUSIC1.STR` to `MUSIC6.STR`, XA sound on the data track (no CD audio tracks). The framework plays XA itself.
- **Frame step:** `VSync` is at 0x80062FF4; the program calls `VSync(0)` to wait and `VSync(-1)` to read the count. How many pictures a second
  it draws is to be measured in the running game.
- **Pads:** one player.

## Other ports of this game (read 2026-12-26; nothing copied from either)

- [leoncon99/Spyro-Recomp-Trilogy](https://github.com/leoncon99/Spyro-Recomp-Trilogy): the three games on psxrecomp, PAL and NTSC, Windows and
  Linux, with widescreen, draw distance, save states and rewind. Licence PolyForm Noncommercial: ideas and facts only.
- [celophi/spyro-decompilation](https://github.com/celophi/spyro-decompilation): a study of the USA program in C. No licence: facts only.

What this port is meant to bring that theirs does not:
1. macOS (Apple silicon).
2. No BIOS to find: OpenBIOS is in the kit (to be proven on this game).
3. The level code translated ahead of time, so a level is not interpreted on its first visit.
4. Every release played by a script and checked: title, level, save and load, sound.
5. To come, off until played: 50 new pictures a second and HD textures made from the player's own disc.

## Commands

Heavy jobs go one at a time through `tools/heavy_lock.sh`. Debug port 4377. The disc is read from `ISO/`, which git ignores.
Start one only if the one before ended with 0.

```bash
tools/heavy_lock.sh spyro-gen tools/run/generate.sh
tools/heavy_lock.sh spyro-build tools/run/build.sh
tools/heavy_lock.sh spyro-first tools/run/run.sh build-release tools/run/first_run.py
```
