# Spyro the Dragon (Europe (PAL)): notes

"Read" means read in the code or on the disc; nothing here was seen in a running game yet, unless it says so.

## Disc

- 1 track, no CD audio.
- Track 1: 732,391,632 bytes, MD5 8802a4466be7e522db3f6fc3da4830f8, SHA-1 52bba2f6a7eec6ac7dc4d08de13a01b0bbce30b6, CRC-32 adb35999.
- Serial SCES-01438, volume SPYRO. Program SCES_014.38: load 0x80010000, entry 0x80060D10, size 0x6C000.

## Code

To be studied: other code files (`tools/study/scan_code.py`), overlays and their load addresses, frame step, pads.

- Overlays known ahead go in `aot/overlays.json` (psxrecomp docs/AOT_SHARDING.md); the build takes it when it is there.
- When one loads below 0x8007C000, the end of the program, `[runtime] overlay_region_floor` in `game.toml` has to be lowered to its address.

## Commands

Heavy jobs go one at a time through `tools/heavy_lock.sh`. Debug port 4377. The disc is read from `ISO/`, which git ignores.
Start one only if the one before ended with 0.

```bash
tools/heavy_lock.sh spyro-gen tools/run/generate.sh
tools/heavy_lock.sh spyro-build tools/run/build.sh
tools/heavy_lock.sh spyro-first tools/run/run.sh build-release tools/run/first_run.py
```
