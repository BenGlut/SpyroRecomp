# Spyro the Dragon Recompiled

![Our logo: a gem with a flame, and the name](docs/logo.svg)

Spyro the Dragon for the PlayStation (Europe (PAL), disc SCES-01438), translated to native code for macOS, Windows and Linux with
[psxrecomp](https://github.com/RetroPortingToolKit/psxrecomp). The game is built on your computer from your own disc.

![The title menu, from the running port](docs/title.png)

> [!IMPORTANT]
> You need your own copy of the game. No code, picture or sound from the disc is stored here or in the downloads.

> [!NOTE]
> First version. **No level was finished, and no person has played it yet.** A test script played it on macOS (Apple Silicon): the title, New
> Game, the Artisans home world and its first dragon, saving and loading, into Stone Hill and out by the pause menu, 30 minutes without a stop. Windows and
> Linux are not tested. See [Status](#status).

## Contents

- [Play in four steps](#play-in-four-steps)
- [Once it is installed](#once-it-is-installed)
- [Status](#status)
- [Build from source](#build-from-source)
- [Credits](#contributors-and-credits)
- [License](#license)

## Play in four steps

1. Download the kit for your system from the releases of this repository and unpack it.
2. Have an image of your disc: a `.cue` file with its `.bin` file.
3. Install the build tools. macOS: `xcode-select --install`, then `brew install cmake ninja python`. Linux: CMake, Ninja, Python 3.11 or
   newer, GCC or Clang. Windows: nothing to install.
4. Start `Spyro_the_Dragon`, click "Browse Disc", choose your `.cue`, then "Generate & rebuild".

The free OpenBIOS comes with the kit: no PlayStation BIOS is needed.

## Once it is installed

- **Saves** are on the game's memory cards, in `saves` beside the program, or in `build-release/saves` when the setup window saved your
  settings. Keep that folder when you unpack a new version.
- **Saving in the game:** free a dragon; the fairy on the pedestal offers "Save Game".
- **Controls:** a gamepad, or the keyboard as shown in the setup window.

## Status

| Area | State |
|---|---|
| Title menu, New Game, intro | Reached on macOS by script |
| Artisans home world, first dragon | Played on macOS by script |
| Stone Hill | Entered, then left with "Exit Level", on macOS by script; **not finished** |
| Save and load | Saved by the fairy, quit, loaded the saved game on macOS by script |
| 30 minutes without a stop | Passed on macOS by script, at full speed |
| Other levels, bosses, the end of the game | Not tested |
| Crash Bandicoot: Warped demo (on the same disc) | Not in this port |
| Languages other than English | Not tested |
| Controllers, sound on a speaker | Not tested by a person |
| Windows, Linux | Not tested |

No widescreen, no higher frame rate and no HD textures in this version: the game runs as on the console.

## Build from source

```bash
git clone --recursive https://github.com/BenGlut/SpyroRecomp
cd SpyroRecomp
python3 psxrecomp/psxrecomp_cli.py generate --config game.toml --project-root . --disc "path/to/your disc.cue"
python3 psxrecomp/psxrecomp_cli.py rebuild --config game.toml --project-root . --build-dir build-release --exe-basename Spyro_the_Dragon
```

It needs a C and C++ compiler, CMake, Ninja and Python 3.11 or newer. [NOTES.md](NOTES.md) explains how the game is made and how it was
tested.

## Contributors and credits

- [psxrecomp](https://github.com/RetroPortingToolKit/psxrecomp), the translator and runtime (PolyForm Noncommercial), and its launcher
  [recomp-ui](https://github.com/RetroPortingToolKit/recomp-ui) (MIT, Matthew Stanley).
- [OpenBIOS](https://github.com/grumpycoders/pcsx-redux) by the PCSX-Redux authors (MIT).
- Others who worked on this game before; looked at for facts and ideas, no code or data taken:
  [Spyro-Recomp-Trilogy](https://github.com/leoncon99/Spyro-Recomp-Trilogy) by leoncon99 (PolyForm Noncommercial) and
  [spyro-decompilation](https://github.com/celophi/spyro-decompilation) by celophi (no licence).

## License

[PolyForm Noncommercial](LICENSE) for this repository's own work. Required Notice: Copyright BenGlut
(https://github.com/BenGlut/SpyroRecomp)

## Legal

Unofficial fan project. Spyro the Dragon belongs to its owners; this project is not affiliated with them.
