# Spyro the Dragon (Europe (PAL)): notes

"Read" means read in the code or on the disc; "measured" means seen in the running port. Runs so far: a Mac mini (M4, macOS), OpenBIOS,
the window hidden, sound to a dummy device.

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
  it. Measured: PAL at the title, 49.8 pictures' time (VBlanks) a second in the Artisans home world.
- **Music:** `MUSIC1.STR` to `MUSIC6.STR`, XA sound on the data track (no CD audio tracks). The framework plays XA itself.
- **Frame step:** `VSync` is at 0x80062FF4; the program calls `VSync(0)` to wait and `VSync(-1)` to read the count. How many pictures a second
  it draws is not measured yet.
- **Pads:** one player.

## In the running game

- **State:** the word at 0x8007C0A4 (the switch at 0x80038A00 reads it): 0 playing, 8 a dragon being freed, 11 the fairy who offers to save,
  13 title and menus, 14 story scenes, 2 the pause menu, 3 the status screen (SELECT). Sub-state at 0x8007F708, level at 0x8007C23C
  (10 = Artisans home world, 11 = Stone Hill).
- **Where Spyro stands:** three words at 0x8007D450 (x, y, z); walking forward from the start changes y only.
- **Pause menu:** Continue, Options, Inventory, then "Exit Level" in a level ("Quit game" in the home world). Leaving a level saves nothing.
- **Menus:** START at the title, "Start game", then memory card One or Two. On a card without the game's file it offers "Create File"; then
  three slots, New Game or Load Game.
- **Saving:** after a dragon is freed, the fairy on its pedestal offers "Save Game / Replay Dragon / Continue".

- **Buttons** (looked at on screen): Cross jumps and, pressed again in the air, glides; Square charges; Circle breathes fire; Triangle looks
  around; L1 and R1 roll; L2 and R2 turn the camera; Select shows the count; Start pauses.
- **Language:** at the title, Down to the language line, then Left or Right. `tools/run/languages.py` pictured French, German, Spanish and
  Italian (title, memory card screens, pause menu in the game), 0 unknown code.
- **The pause screen is green on purpose.** The game keeps the last picture of play as a texture and draws it back as four sprites with the
  colour (76, 128, 64), where 128 leaves a channel as it is, then darkens the menu's box with a subtractive grey. Read from the calls that
  reach the software renderer (`tools/run/pause_commands.py`); the software renderer and OpenGL at 1x and 4x show the same green from one
  save state (`tools/run/pause_look.py`, pin fe461d25). Not a drawing fault.
- **Stone Hill** (level 11): the start is at (133146, 121801). The way home is the golden pad "Return Home" behind the last dragon, the
  object of class 9 at (141312, 171622, 20480). Walking onto it gives state 1, the screen "Returning Home", then level 10.

## Measured (2026-12-26; on the Mac mini M4 unless said)

- **GitHub's macOS kit** (run 51920055905, commit fe47803), on the MacBook with `tools/run/kit.sh`. `first`: the setup by clicks ("Generate &
  rebuild", "Confirm BIOS and Disc", PLAY), the game running 14 minutes after opening it; New Game, the fairy saves, quit, start again, load:
  49.7 and 49.9 VBlanks a second, 0 unknown code, 0 underruns. `soak` (real sound device, volume 0): 30.0 minutes, 49.68 VBlanks a second,
  slowest half minute 48.44, 0 unknown code, 14 underruns: 1 at 62 s, 13 between 646 and 770 s, none in the 17 minutes after. Both times the
  game's resident memory fell (628 to 499 MB, 590 to 483 MB): the Mac was probably short of memory, not proven. The script walked into
  level 12, a night level, and stayed there from about 750 s.
- **30 minutes without a stop on the Mac mini** (`tools/run/soak.py 30`, random moves from the save, nearly all of it in Stone Hill): 49.75 VBlanks a second,
  slowest half minute 49.71; 0 sound underruns; 0 calls to code nobody translated. 147,678,174 instructions ran in the interpreter; the speed
  stayed full. Memory 540 to 635 MB.
- **What cost half a core on the M1** (engine edd0ae72): `crc32_update`, hashing level code again after each write beside it, was 37 % of the
  samples of the emulation thread (`sample`, 3-minute runs in the same level). With the ARM CRC32 instructions: 6 %; the thread busy 65 %
  instead of 98; the game process 43 % of a core instead of 83.
- **30 minutes on edd0ae72.** Mac mini M4, built by `tools/run/build.sh`, console resolution, window hidden: 30.0 minutes, 49.75 VBlanks a
  second, slowest half minute 49.74, 0 underruns, 0 unknown code. M1 MacBook Pro, the kit's folder rebuilt with this engine, a new player's
  settings (4x): stopped at the first underrun, 13 min 9 s in, 117 ms, load 13, the game at 40 % of a core. Cause not known.
- **GitHub's macOS kit, final program** (run 51976548304, commit eb9d78c), Mac mini M4, a new player's settings (4x), window shown, with
  `tools/run/kit.sh` of commit a1456a5. `first`: the game running 514 s after opening it (other jobs on the machine); New Game, the fairy
  saves, quit, start again, load: 49.8 and 49.9 VBlanks a second, 0 unknown code, 0 underruns (dummy audio). The folder: 1796 MB after the
  runs. `soak` (real sound device, volume 0, the build queue, other games running beside): 30.0 minutes, 49.75 VBlanks a second, slowest half minute 49.73, 0 underruns, 0 unknown code, the sound
  buffer never under 145 of 180 ms; load 6 to 21, the game 443 to 647 MB.
- **The other runs, all on the engine before**, beside the kit's full run above: on the mini, the kit's program at 4x, 1 underrun at 28.6
  minutes while a 5 GB job of another project ran; on the MacBook, 335 underruns (48.03 VBlanks a second) with a compiler running outside the
  queue, and a run on a calm Mac stopped at its first underrun after 6.5 minutes.
- **Save and load:** the fairy's "Save Game" answers "Save successful"; after a restart the slot shows 1 dragon, and the loaded game shows
  1 of 4 dragons in the Artisans home world.
- **Out of a level** (`tools/run/exit_level.py`, on pin 1513ecec, then `route.py load`): into Stone Hill, "Exit Level", home, the second dragon
  freed, the fairy saves; after a restart the slot shows 2 dragons. The script's way to the portal can miss: run it again from the same card.
  On pin fe461d25, `route.py new` and `load` passed again (49.8 VBlanks a second, 0 unknown code, 0 underruns). The 30 minutes were measured
  on the pin before (7ed77fc5).
- **Music** (`tools/run/music.py`, then `tools/study/music_level.py`; Artisans, XA file 1 channel 0): what the port hands to the mixer from the
  disc is -16.5 dB RMS, the same track decoded straight from the disc -17.1 dB (pin fe461d25; -16.9 dB before). The whole output is -20.5 dB
  (the game's own volume). Not compared with a console.

- **Stone Hill finished** (`tools/run/objects.py`, then `tools/run/exit_search.py 40 141312,171622,20480`, headless, pin fe461d25): the
  exit was reached after 29 tries from save states (82 seconds of running), one dragon freed on the way, "Returning Home", back in Artisans
  with 2 dragons; 0 unknown code. The pad only, memory only read. Not one unbroken run, and headless: no speed measured.

## Measured for 0.2.0 (2026-12-27)

- **The engine's diagnostic recorders, off since 0.2.0** (`CMakeLists.txt`: release build mode). Everything measured above, 0.1.0 included, ran
  with them on. M1 MacBook Pro, the same 8 minutes from the same memory card, standing at the Artisans start with the camera turning
  (`STAY=1 tools/run/soak.py 8`), a new player's settings (4x), an HD pack of two worlds (pass 1), real sound device at volume 0, window
  hidden, one build of the 0.2.0 branch without the two lines and one with them: 49.72 VBlanks a second and 49.75; slowest half minute 49.35
  and 49.74; 1 underrun and 0; 63 % of a core and 57 %; memory at the end 483 MB and 333 MB (387 to 504 MB and 131 to 311 MB along the run).
  0 unknown code in both. The first run started on a busier Mac (load 15, then 5), so its one underrun is not proof against the recorders.
  `tools/run/dbg.py` pictures need the other mode for `present_shot` (`-DPSX_BUILD_MODE=quick`); without it they use `screenshot_file`.

## The 0.2.0 kit, on a Mac mini (M6), 2026-12-28

Kit built from 99a0a65 (engine a10dd7b4); what changed since is test scripts, documents and the mod's description.

- **Update over the public 0.1.0** (`tools/run/kit.sh`): first setup of 0.1.0, the game running 568 s after opening; a save and a save state
  made; the new kit unzipped over the folder; "Generate & rebuild", the game running 835 s after opening, built version 0.2.0; then PLAY from
  the launcher, 5 s. Kept: the save (only block 63 of the card changed, the card's write test), a volume setting, a file under `mods`, and the
  0.1.0 save state, which loaded at its place. On a busy machine: the two build times are not a measure.
- **HD by the launcher's switch** (`tools/run/launcher_hd.sh onplay`, Real-ESRGAN already in place): 81,363 pictures, both passes, the game
  running 226 s after the launcher opened; pack 1,511 MB on disk; `mods` at most 2,282 MB (sampled every 2 s). Share of textured draws in
  HD: `docs/hd-coverage.json`. Memory 933 to 1,278 MB along that route.
- **5 minutes with HD on** (`tools/run/kit.sh soak`, real sound device at volume 0, hidden window): 49.74 pictures a second, slowest half
  minute 49.72, 41 % of a core, 1,279 MB at the end (1,289 MB at most), 0 sound gaps, 0 unknown code.
- **30 minutes with HD on** (`PLACES=10,11,12 GAMEOVER=1 kit.sh soak <kit> 30`, the same installed kit, random moves of a script): ten
  minutes each in the Artisans home world (level 10), Stone Hill (11) and Dark Hollow (12). 49.75 pictures a second, slowest half minute
  49.72, 0 sound gaps, 0 unknown code, no stop. Sound read by the Mac mini's own speakers (the default output) at volume 0: 1,801 s in
  1,801 s. Memory 1,262 MB at most, 36 % of a core on average (`monitor.log`). HD share of the textured draws: 95.2, 95.7 and 93.5 %. Other
  games' tests ran on the machine (load 3 to 44). After the 30 minutes, every life was lost in Alpine Ridge (31) and the Game Over screen
  was left with START.
- Earlier tries of that half hour ended on the script's own faults, not on the game's. In two of them a gap was counted while the machine's
  load was 36 to 50: three in the first 30 s of one, one on the Game Over screen of another.
- **Not done:** HD in the other languages' menus, the other levels with this kit, HD with a real window.

## The 0.3.0 kit, on a Mac mini (M6), 2026-12-28

Kit built from 918f116 on our own Mac (engine 3d98cfdd: cd28d4b4 and the repair below).

- **HD after a loaded save state.** 0.2.0 showed the original textures: the engine kept a state's HD uploads only for packs in the other layout
  (`.hdres`); this pack has one picture a texture. Repaired in the engine (the same change as Crash Bandicoot 3 Recompiled 0.4.0).
  `tools/run/launcher_hd.sh state`, Stone Hill, the game started again before each load: a state made by 0.2.0 loads with 0.0 % of the textured
  draws in HD, still 0.0 % after walking; a state made by 0.3.0 loads with 98.4 %, 97.9 % after walking.
- **Update over a 0.2.0 folder** (`tools/run/kit.sh`, the 0.2.0 folder with its HD pack): "Generate & rebuild" gave the same program as a new
  setup; the save, the volume setting and a file under `mods` stayed; an old save state loaded.
- **Peace Keepers** (level 20, `tools/run/world.py`, the same folder, 4x, HD on): entered from the Artisans world by writing the destination
  while it loads (a player takes the balloonist). A script walked to a dragon's statue (object class 250), freed it, the fairy saved the
  game, and after a restart "Load Game" came back to level 20. 49.8 pictures a second, 0 unknown code.
- **30 minutes with HD on** (`PLACES=10,11,20 GAMEOVER=1 kit.sh soak`, the updated folder, random moves of a script): ten minutes each in
  the Artisans world, Stone Hill and Peace Keepers. 49.75 pictures a second, slowest half minute 49.73, 0 sound gaps, 0 unknown code, no
  stop. Sound read by the Mac mini's own speakers at volume 0: 1,801 s in 1,801 s. Memory 1,311 MB at most, 37 % of a core. HD share of the
  textured draws: 95.0, 95.6 and 96.2 %. Then Game Over in Alpine Ridge, left with START.

## 50 pictures a second: held back from 0.4.0 (2026-12-29)

Kept on the branch `smooth-50` (the mod `spyro.smooth-motion` and its checks, `tools/run/fifty.sh`). All by script, on a Mac mini (M4); no
person has played it.

- **The walk through Beast Makers, in real time** (`world.py`), the same program, only the option's switch differing, three runs each
  (`walk40.py`): "Game over" 0 of 3 at 25 pictures, 2 of 3 at 50. Lives lost after the arrival: 1, 0, 1 at 25; 4, 3, 4 at 50. Every run also
  loses one life right after the arrival, before the option is switched on. Lives are lost in the swamp, the low green ground.
- **The swamp itself is the same** (`swamp.py`): from the same save states, with the same pad, both modes lose 12 health points and 4 lives
  in four starts, for each of three ways to play. The game stepped by the same walking script (`deaths.py`, six walks each) lost 2 lives at
  25 and none at 50.
- **Not known:** why the walking script goes into the swamp so much more often at 50 pictures in real time. The option waits until this is
  explained. Also seen: the wait after a death is about half as long at 50.

## Textures (read on the disc and in video memory, 2026-12-26)

- **A level carries its video memory.** In `WAD.WAD`, each of the 35 level data members (22, 24, ... 90) is split into parts; part 0 begins with
  512 KB that go to video memory at x 512..1023, in two uploads of 512 x 256 words. Their XXH3 hashes are those the engine reports.
- **The ground's texture table** begins part 1: its size, the number of textures, then 23 records of 8 bytes for each (square of 16 or 32
  texels, its palette, its page). Bit 7 of the page says 8 bits (256 colours: most records, the ground near the player), else 4 bits.
  All 35 levels fit: 2070 textures.
- **A palette of 16 colours is 16 rows**: the same square as it fades with distance, towards the fog colour. In the Artisans world the 15 faded
  palettes are within 0.6 of a 5 bit step of "a x colour + b". A palette of 256 colours is one row, at column 512: every one of the 43 such
  textures the engine wrote on the two levels matched its record's own row.
- Other faces (the second kind of record) are the console's usual four corners, anywhere in the member.
- `tools/assets/spyro_hdpack.py` makes a pack from this; `tools/run/tex_study.py` and `tools/run/vram_find.py` are how it was found. It only reads
  the disc: the two passes and the pack are `tools/assets/dualpass.py`, the common tool of the ports, copied from its commit `6838abb` (correct it
  there, never here).
- **Pack, measured on this Mac** (levels 22 and 24, pass 1): 4244 pictures (2354 of 16 colours, 1890 of 256), 9 seconds with 2 processes, 17 MB.
  All 35 levels: 80420 pictures (44175 and 36245) on 41471 drawings; 5326 of them (853 drawings) are in a palette that no straight line per
  colour channel joins to the drawing's first one within 10 levels. (A first reading took the 8 bit
  records for 4 bit ones: it made 5474 pictures for the two levels, 3120 of them never drawn.)
- **The faded palettes that follow no line** (5375 pictures of 81363 with the title): the common tool can draw the AI's picture back to the
  colour numbers and colour it with such a palette (`redraw`). Compared with the AI on samples, original / pass 1 / redraw, enlarged: better on
  drawings with shapes (eyes, frames, teeth), worse or no better on grain, where it makes blotches. The pack asks for it when two
  neighbouring texels have the same colour number at least 45 times in 100: 958 pictures (157 of the 763 of the Artisans world), the others
  stay at pass 1. Thin light rims appear around some shapes.
- **In the game** (Mac mini M4, OpenGL, 4x, hidden window, pass 1, levels 22 and 24, `tools/run/hd_look.py`): of the textured shapes drawn
  over two seconds, 98 %, 97 % and 97 % came from the pack at three views of the Artisans world, 96 % and 98 % in Stone Hill (level 11); 49.6
  to 49.8 pictures a second of 50; the program held 627 to 802 MB; the engine loaded the 4244 pictures before play (22.5 MiB, 89 ms). Before
  the 256 colour textures were made, the same views gave 68, 74, 73, 85 and 79 %. No speed with a real window, and no whole game, measured.
- **Both passes, two worlds** (M1, `--ai`): levels 22 to 32, 144 s for 13,520 pictures, 218 MB (246 MB on disk), 564 MB on disk at the peak
  with the pack; levels 58 to 68, the most different drawings, 154 s for 14,952 pictures, 247 MB (278 MB on disk), 625 MB at the peak. The
  whole disc holds 81,363 pictures by name (counted, not built), so the whole pack is estimated, not run, at 14 to 14 min 30, 1.31 to 1.35 GB
  (1.48 to 1.51 GB on disk) and 3.4 GB on disk at the peak. The limits are 15 min on an M1 and 1.5 GB: the top of the disk range is at that
  limit. The setup page must say the disk needed at the peak, not only the final size.
- **The title screen's flight** (member 3) is built like a level with one upload only, the upper one: the pack reads it too (943 pictures).
  Screen by screen in the game (mini, pass 1, `tools/run/hd_count.py`): from power on to the title 87 % of the textured shapes from the pack,
  title 90 %, menu 98 %, memory card 97 %, save slots 96 %, Artisans 98 %, Stone Hill 98 %, level 21 (Peace Keepers) 94 % and 91 %,
  level 31 (Magic Crafters) 94 % and 98 %, level 51 (Dream Weavers) 97 % and 94 %. Memory on that route: 1,032 MB at most.
- **After a save state is loaded** (engine with the fix below) the HD pictures show at once. The engine this project pins (a10dd7b4) does not
  have the fix: there the original textures show until the game loads new ones, because `.hdres`, the file beside a state that restores them,
  was written only for packs with a `Hashes.ini`. Fix: branch `hdres-hashed` of the framework (0b0046d5 on ce5a9dee, 696dca5a on 64014b5e),
  local, not yet in the common engine. Measured on the Mac mini M4 (release build, OpenGL, 4x, hidden window, pass 1): save in Stone Hill,
  quit, start, load from the title screen: 0 % of the textured shapes from the pack without the fix, 98.4 % and 97.6 % with it (97.8 % and
  98.6 % before the save). The `.hdres` of that place is 88 bytes; writing it took 2.2 ms of a save, reading it 2.0 ms of a load (one run
  each). A state saved without it loads as before, and a build without the fix loads a state that has it, with the original textures. Check:
  `tools/run/hd_count.py`, then `tools/run/hd_state.py`.
- **What the tool does not make:** see-through 16 colour textures, menu pictures outside the level data members, squares that the
  disc reading does not name and squares whose position scrolls (water). `tools/run/tint.py` makes a copy of a pack that shows on screen which
  surfaces it serves.

## Other ports of this game (read 2026-12-26; nothing copied from either)

- [leoncon99/Spyro-Recomp-Trilogy](https://github.com/leoncon99/Spyro-Recomp-Trilogy): the three games on psxrecomp, PAL and NTSC, Windows and
  Linux, with widescreen, draw distance, save states and rewind. Licence PolyForm Noncommercial: ideas and facts only.
- [celophi/spyro-decompilation](https://github.com/celophi/spyro-decompilation): a study of the USA program in C. No licence: facts only.

What this port is meant to bring that theirs does not:
1. macOS (Apple silicon).
2. No BIOS to find: OpenBIOS is in the kit, and it starts this game.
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
tools/heavy_lock.sh spyro-route-new tools/run/run.sh build-release tools/run/route.py new     # new game, first dragon, the fairy saves
tools/heavy_lock.sh spyro-route-load tools/run/run.sh build-release tools/run/route.py load   # quit, start again, load that save
tools/heavy_lock.sh spyro-route-exit tools/run/run.sh build-release tools/run/exit_level.py   # Stone Hill, Exit Level, home, save
tools/heavy_lock.sh spyro-soak tools/run/run.sh build-release tools/run/soak.py 30            # 30 minutes of play
tools/heavy_lock.sh spyro-route-music tools/run/run.sh build-release tools/run/music.py       # then tools/study/music_level.py
tools/heavy_lock.sh spyro-route-objects tools/run/run.sh build-release tools/run/objects.py          # objects and memory; state at Stone Hill
GAME_WINDOW=--headless tools/heavy_lock.sh spyro-route-search tools/run/run.sh build-release tools/run/exit_search.py 40 141312,171622,20480
IR=4x PSX_X_DEBUG_PAUSE=1 tools/heavy_lock.sh spyro-route-film tools/run/run.sh build-release tools/run/film.py hero/main-4x
PSX_X_DEBUG_PAUSE=1 tools/heavy_lock.sh spyro-route-film tools/run/run.sh build-release tools/run/film.py hero/main of=hero/main-4x
```

`IR=4x` draws at four times the console's resolution (screen 512 x 256, so pictures of 2048 x 1024, to be shown 4:3).
`exit_search.py` and `film.py` use save states as working tools. The film is 30 seconds in the Artisans home world, played by the script.
