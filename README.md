<h1 align="center">Spyro the Dragon Recompiled</h1>

<p align="center">
  <img src="docs/logo.svg" width="420" alt="Our logo: a gem with a flame, and the name">
</p>

<p align="center">
  <b>The 1998 PlayStation platform game, running as a native program on your computer.</b><br>
  Full speed, the music of the disc, no BIOS to find. Built from <i>your own</i> disc.
</p>

<p align="center">
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/games/spyro-the-dragon/"><img src="docs/readme/site.svg" width="460" alt="Visit the game page: videos, features and install guide"></a>
</p>

<p align="center">
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/games/spyro-the-dragon/install/macos/"><img src="docs/readme/macos.svg" height="44" alt="Install on macOS"></a>
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/games/spyro-the-dragon/install/windows/"><img src="docs/readme/windows.svg" height="44" alt="Install on Windows"></a>
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/games/spyro-the-dragon/install/linux/"><img src="docs/readme/linux.svg" height="44" alt="Install on Linux"></a>
  <a href="https://discord.gg/Ad9BwSzctP"><img src="docs/readme/discord.svg" height="44" alt="Join the Discord"></a>
</p>

<p align="center">
  <a href="https://github.com/BenGlut/SpyroRecomp/releases/latest"><img src="https://img.shields.io/github/v/release/BenGlut/SpyroRecomp?label=version&color=a874f0" alt="Latest version"></a>
  <a href="https://github.com/BenGlut/SpyroRecomp/releases"><img src="https://img.shields.io/github/downloads/BenGlut/SpyroRecomp/total?color=555" alt="Downloads"></a>
</p>

<p align="center">
  <img src="docs/readme/hero.webp" alt="Spyro in the Artisans home world. A line moves across the picture: the resolution of the console on its left, the recompiled game on its right" width="880">
</p>

<p align="center"><sub>Recorded from this port, 25 pictures a second as on the console. Left of the line: the resolution of the console. Right: the recompiled game, 4x.</sub></p>

<div align="center">

| <img src="docs/readme/start.svg" width="36" height="36" alt=""> | <img src="docs/readme/speed.svg" width="36" height="36" alt=""> | <img src="docs/readme/played.svg" width="36" height="36" alt=""> | <img src="docs/readme/region.svg" width="36" height="36" alt=""> |
|:---:|:---:|:---:|:---:|
| **No BIOS to find** | **Original speed** | **Music from your disc** | **Europe (PAL)** |

**Languages in the game:** 🇬🇧 English · 🇫🇷 French · 🇩🇪 German · 🇪🇸 Spanish · 🇮🇹 Italian

**The disc you need:** `Spyro the Dragon (Europe, Australia) (En,Fr,De,Es,It)`, reference SCES-01438. The reference is printed on the disc and on its box.

</div>

<p align="center">
  The guide in your language:
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/games/spyro-the-dragon/">English</a> ·
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/fr/games/spyro-the-dragon/">Français</a> ·
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/de/games/spyro-the-dragon/">Deutsch</a> ·
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/es/games/spyro-the-dragon/">Español</a> ·
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/it/games/spyro-the-dragon/">Italiano</a> ·
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/pt/games/spyro-the-dragon/">Português</a> ·
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/pl/games/spyro-the-dragon/">Polski</a> ·
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/ru/games/spyro-the-dragon/">Русский</a> ·
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/zh/games/spyro-the-dragon/">中文</a> ·
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/ja/games/spyro-the-dragon/">日本語</a>
</p>

> [!IMPORTANT]
> **You need your own copy of the game.** This project contains no game code or data
> from the disc. The game is built on your computer from your disc image.

## Contents

- [What it looks like](#what-it-looks-like)
- [What works](#what-works)
- [Play in four steps](#play-in-four-steps)
- [Controls](#controls)
- [HD textures](#hd-textures) and [updating](#updating)
- [Troubleshooting](#troubleshooting)
- For developers: [build from source](#build-from-source), [framework](#framework), [repository layout](#repository-layout)
- [Credits](#credits), [license](#license) and [legal](#legal)

## What it looks like

| | | |
|:---:|:---:|:---:|
| <img src="docs/screenshots/title.jpg" alt="The title menu"> | <img src="docs/screenshots/artisans.jpg" alt="Spyro in the Artisans home world"> | <img src="docs/screenshots/dragon.jpg" alt="A dragon freed from stone"> |
| <img src="docs/screenshots/fairy.jpg" alt="The fairy who saves the game"> | <img src="docs/screenshots/stone-hill.jpg" alt="Spyro in Stone Hill, the first level"> | <img src="docs/screenshots/flame.jpg" alt="Spyro breathes fire"> |

<p align="center"><sub>Pictures from this port, drawn at four times the console's resolution.</sub></p>

## What works

| | | |
|---|---|---|
| <img src="docs/readme/i-played.svg" width="24" height="24" alt=""> | **Levels** | The home world was played and its first dragons freed. In Stone Hill, the first level, a script reached the exit and returned home, trying again from save states: not in one run. In Peace Keepers, the second home world, a script freed a dragon, saved and loaded again (it got there by a test shortcut, not by the balloonist). The other levels are not tested |
| <img src="docs/readme/i-speed.svg" width="24" height="24" alt=""> | **Speed** | The original speed of the European disc, measured during 30 minutes without a stop |
| <img src="docs/readme/i-start.svg" width="24" height="24" alt=""> | **Sound** | Music from the disc, at the disc's level. 30 minutes with HD textures on, on a Mac mini (M6), had no gap; an M1 MacBook Pro, busy with other programs, had one short gap after 13 minutes |
| <img src="docs/readme/i-adds.svg" width="24" height="24" alt=""> | **Memory card** | The fairy saved the game, and it was loaded again after a restart |
| <img src="docs/readme/i-region.svg" width="24" height="24" alt=""> | **Languages** | English was played. In French, German, Spanish and Italian the title, the memory card screens and the pause menu were looked at |
| <img src="docs/readme/i-disc.svg" width="24" height="24" alt=""> | **BIOS** | None to find: the free OpenBIOS is built in |
| <img src="docs/readme/i-adds.svg" width="24" height="24" alt=""> | **50 pictures a second** | New in 0.4.0, off until you turn it on (Mods page): in levels, twice the pictures of the console at the same game speed. Measured by script on a Mac mini (M4); no person has played with it |
| <img src="docs/readme/i-adds.svg" width="24" height="24" alt=""> | **HD textures** | New in 0.2.0, off until you turn them on: [made on your computer from your own disc](#hd-textures) |

This is an **early version**. A script played it on macOS (Apple Silicon); **no person has played it yet**, and a real controller
is not tested. Windows and Linux are not tested. The Crash Bandicoot: Warped demo on the same disc is not in this port. No widescreen yet. [ROADMAP.md](ROADMAP.md) lists every check and what comes next. Tell us how far you get:
[open an issue](https://github.com/BenGlut/SpyroRecomp/issues) with your system and the place in the game.

## Play in four steps

### 1. Download the game for your system

| <img src="https://img.shields.io/badge/-macOS-000000?style=flat-square&logo=apple&logoColor=white" alt="macOS"> | <img src="https://img.shields.io/badge/-Windows-0078D6?style=flat-square&logo=windows&logoColor=white" alt="Windows"> | <img src="https://img.shields.io/badge/-Linux-FCC624?style=flat-square&logo=linux&logoColor=black" alt="Linux"> |
|:---:|:---:|:---:|
| Apple Silicon (M1 or newer) | Windows 10 / 11, 64-bit | x64 |
| `…-macos-arm64.zip` | `…-windows-x64.zip` | `…-linux-x64.zip` |
| **Played by a script** | Built and checked automatically, not yet played | Built automatically, not yet played |

All three are on the **[latest release page](https://github.com/BenGlut/SpyroRecomp/releases/latest)**. Unzip yours into a
folder of its own, for example `Documents/Spyro`.

### 2. Have your disc image ready

You need the **European (PAL) disc, SCES-01438**, as a `.cue` file with its `.bin` file beside it. To make an image from your own
disc, use [redumper](https://github.com/superg/redumper) with a CD drive.

### 3. Install the build tools (once)

The game is compiled on your computer, so it needs a C compiler and a few tools.

| System | What to do |
|---|---|
| **macOS** | Open **Terminal** and run the two lines below. The first one opens an Apple installer: click *Install*. The second needs [Homebrew](https://brew.sh). |
| **Windows** | Nothing: the kit fetches its own tools. |
| **Linux** | A compiler, CMake, Ninja, Python 3.11 or newer and some libraries: the Ubuntu 24.04 command below installs them. On another system, install the same packages under the names they have there. |

```bash
xcode-select --install
```

```bash
brew install cmake ninja python
```

**Ubuntu 24.04** (tried on a fresh one with the kit of Micro Machines V3: installed, built and started):

```bash
sudo apt install build-essential cmake ninja-build pkg-config python3 zlib1g-dev \
  libgl1-mesa-dev libopengl0 libx11-dev libxext-dev libxrandr-dev libxcursor-dev \
  libxfixes-dev libxi-dev libxss-dev libxtst-dev libxkbcommon-dev libwayland-dev \
  wayland-protocols libdecor-0-dev libasound2-dev libpulse-dev libudev-dev
```

### 4. Start the game and let it build itself

1. In the folder you unzipped, open **`Spyro_the_Dragon`** (`Spyro_the_Dragon.exe` on Windows).
2. In the setup window, click **Browse Disc** and choose your `.cue` file. Leave the BIOS as it is.
3. Click **Generate & rebuild** and wait: **about 9 minutes** on a Mac mini (M4). The folder grows to about 1.8 GB.
4. The launcher opens by itself. Click **Confirm BIOS and Disc**, then **▶ PLAY**.

At the title, press **Start** (`Enter`), then **Cross** (`X`) on *Start game*.

Your saves are the memory card files in the folder you unzipped: in **`saves`**, or in **`build-release/saves`** if you changed
settings in the setup window. Keep a copy of them before you change version. The game itself saves only after a dragon is freed:
the fairy on the pedestal offers *Save Game*. *Exit Level* saves nothing.

> [!TIP]
> **macOS says the app "cannot be opened" or "is damaged"?** The download is not signed by Apple. In Terminal, run this once
> on the folder you unzipped (adjust the path), then open the game again:
> ```bash
> xattr -dr com.apple.quarantine ~/Documents/Spyro
> ```

## Controls

The buttons of the original pad, on the keyboard:

| Pad | Key | In the game |
|:---:|:---:|---|
| D-pad | Arrow keys | Run and turn; move in the menus |
| Cross | `X` | Jump, and in the air a second press to glide; choose in the menus |
| Square | `Z` | Charge |
| Circle | `S` | Breathe fire |
| Triangle | `A` | Look around |
| L1 / R1 | `Q` / `W` | Roll to the side |
| L2 / R2 | `E` / `R` | Turn the camera |
| Select | Right `Shift` | Your count of dragons and gems |
| Start | `Enter` | Pause: Continue, Options, Inventory, Exit Level |

Every key can be changed in the launcher's **Controller** page.

## HD textures

**DualPass HD (textures from your disc)** makes the textures of the levels and of the title screen's flight 4 times larger, on your
computer, from your own disc. No artwork is downloaded or included. In the launcher, open **Mods**, turn the switch on, press
**▶ PLAY** and wait for the progress bar. The pack is made once.

| | |
|---|---|
| **Time, once** | Under 4 minutes on a Mac mini (M6), not counting the 50 MB download |
| **Disk** | 1.5 GB; 2.3 GB at the most while the pack is made |
| **Memory while you play** | About 1.3 GB |
| **Speed with HD at 4x** | Full speed on a Mac mini (M6): 30 minutes in the Artisans world, Stone Hill and Peace Keepers, no sound gap |
| **Needs** | The OpenGL renderer. For the second pass (AI), a graphics card with Vulkan or Metal; without one you get the first pass alone |

The first pass cleans up and rounds the outlines, the second is an AI (Real-ESRGAN, about 50 MB downloaded once). 76,946 of the
81,363 pictures get both; 4,417 faded or lit ones get the first pass alone, where the second cannot follow or did harm. Some things stay as on the disc:
water, some see-through textures and some menu pictures. After you load a **save state** made with 0.2.0, the original textures show
until the game loads new ones (the next level); states made with 0.3.0 load in HD. Counts: [docs/hd-coverage.json](docs/hd-coverage.json). Measured on macOS only.

## Updating

1. **Save on the memory card** in your old version (the fairy), and keep a copy of your `saves` folder. Do not count on a save state.
2. Download the new kit and unzip it **over** your game folder, replacing the files.
3. Open the game: the setup window says that the folder holds an older version. Click **Generate & rebuild**. Saves and mods stay.

## Troubleshooting

<details>
<summary><b>The build does not accept my disc</b></summary>

Only the European version, SCES-01438, is supported (another pressing of it with the same game program is accepted). Choose the `.cue` file, not the `.bin`, and keep both in the same folder,
with their names unchanged.
</details>

<details>
<summary><b>"No module named 'tomllib'", or the setup stops at once</b></summary>

Python is too old: it must be 3.11 or newer, and the one that comes with macOS is not. Install a newer one with
`brew install python`, then open the game from a new Terminal window. `python3 --version` shows which one is used.
</details>

<details>
<summary><b>My game was not saved</b></summary>

The game saves only when you choose *Save Game* with the fairy, after freeing a dragon (or by going back onto the pedestal of a
freed one). Leaving a level or quitting saves nothing.
</details>

<details>
<summary><b>Still stuck?</b></summary>

[Open an issue](https://github.com/BenGlut/SpyroRecomp/issues) with your system, the step where it stops and the last lines
shown in the terminal.
</details>

## Build from source

The kit is the simple way to play. To work on the project, with the tools of step 3:

```bash
git clone --recursive https://github.com/BenGlut/SpyroRecomp
```

```bash
cd SpyroRecomp
```

```bash
python3 psxrecomp/psxrecomp_cli.py generate --config game.toml --project-root . --disc "path/to/your disc.cue"
```

```bash
python3 psxrecomp/psxrecomp_cli.py rebuild --config game.toml --project-root . --build-dir build-release --exe-basename Spyro_the_Dragon
```

## Framework

The game's MIPS code is translated to C ahead of time by [psxrecomp](https://github.com/RetroPortingToolKit/psxrecomp), then
compiled for your computer. The launcher is [recomp-ui](https://github.com/RetroPortingToolKit/recomp-ui).
[NOTES.md](NOTES.md) explains how the game is made and how it was tested.

## Repository layout

| Path | Contents |
|---|---|
| `game.toml`, `seeds/`, `aot/` | Configuration of the game, list of its functions and of the level code |
| `tools/` | Checks, the scripts that play the game, measures |
| `packaging/`, `scripts/` | How the kits are made |
| `docs/`, `site/` | The pictures of this page, the facts for the players' site |
| `psxrecomp/`, `recomp-ui/` | Framework submodules |
| [`NOTES.md`](NOTES.md), [`ROADMAP.md`](ROADMAP.md) | How the game works; what was tested and what comes next |

## Other ports of the same game

[Spyro-Recomp-Trilogy](https://github.com/leoncon99/Spyro-Recomp-Trilogy) by leoncon99 was there first, is made with psxrecomp
too and has the three games, with widescreen, on Windows and Linux. Nothing was copied from it. The difference today: this one has
a kit for macOS and starts with the OpenBIOS of the kit.

## Credits

- **[psxrecomp and recomp-ui](https://github.com/RetroPortingToolKit)**: the recompiler, the runtime and the launcher.
- **[OpenBIOS](https://github.com/grumpycoders/pcsx-redux/tree/main/src/mips/openbios)** of the PCSX-Redux project (MIT): the free PlayStation BIOS.
- **[spyro-decompilation](https://github.com/celophi/spyro-decompilation)** by celophi (no licence): a study of the USA program, read for facts only.

## License

[PolyForm Noncommercial 1.0.0](LICENSE) for this project's own work. Required Notice: Copyright BenGlut
(https://github.com/BenGlut/SpyroRecomp). The submodules keep their own licenses.

## Legal

This is an unofficial fan project, not affiliated with or endorsed by the owners of Spyro the Dragon. Names and pictures belong to
their owners. No game data is distributed here: use a disc you own, and keep the built game for yourself.

<!-- retcomm-readme-raid -->
---

<p align="center">
  <sub><b>R.A.I.D. — Retro AI Development</b> · a Discord for AI-assisted retro reverse-engineering, decomp &amp; recomp</sub>
</p>

<p align="center">
  <a href="https://discord.gg/Ad9BwSzctP"><img src=".github/raid-discord.png" alt="Join the Retro AI Development (R.A.I.D.) Discord" width="200"></a>
</p>
<!-- /retcomm-readme-raid -->
