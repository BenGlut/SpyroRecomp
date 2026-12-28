#!/bin/bash
# kit.sh first <kit.zip> <new folder>   GitHub's macOS kit as a new player gets it, by clicks in its windows: unzip, open, "Generate & rebuild",
#                                       "Confirm BIOS and Disc", PLAY; New Game, the first dragon, the fairy saves; quit, open again, PLAY, load.
# kit.sh update <newer kit.zip> <folder of 'first'>   unzip over that folder and open it: the setup says why, "Generate & rebuild" builds the newer
#                                       version, the next opening goes to the game with no setup; the save, a changed setting and a file under mods stay,
#                                       and a save state made just before with the older version loads.
#                                     It then sets up the same zip in <folder>-fresh and compares the two programs: an update that compiled nothing
#                                     says it succeeded too (rule C53).
# kit.sh compare <newer kit.zip> <updated folder>   only the end of 'update', when that stopped after the build: the old state, then the two programs.
# kit.sh soak <built kit folder> <min>  open it, PLAY, load that save and play at normal speed on the real sound device, the volume at 0.
#                                     CONFIRM=1: the folder was copied from another machine, the launcher asks to confirm BIOS and disc once.
# The disc is given with --disc at the first opening: the system's file window cannot be scripted. Windows hidden (SHOW=1: shown, as a player
# sees them). KIT_PATH=<dirs>: where cmake, ninja and python3 are, if a login shell does not find them. Pictures in logs/kit.
# Heavy: first through tools/heavy_lock.sh, soak through shared/alone.sh (it measures speed and sound).
source "$(dirname "$0")/env.sh"; MODE="$1"; L="$W/logs/kit"; CUE="$W/$(ls ISO/*.cue | head -1)"; mkdir -p "$L" logs/shots logs/ram
busy() { lsof -nP -iTCP:4377 -sTCP:LISTEN >/dev/null 2>&1; }
free_port() {                       # a compile that the game started can outlive it and keeps the debug port open (macOS, Linux): wait for it
  local n=0
  while busy && [ $n -lt 300 ]; do sleep 2; n=$((n + 1)); done
  [ $n -gt 0 ] && echo "waited $((n * 2)) s for port 4377"
  busy && { echo "FAILED: port 4377 stays taken:"; lsof -nP -iTCP:4377 -sTCP:LISTEN | cut -c1-200; exit 1; }; return 0
}
R=""; stop() { [ -n "$R" ] && { kill $R 2>/dev/null; wait $R 2>/dev/null; }; R=""; }; trap stop EXIT
HIDE="LNG_TEST_HIDDEN=1 PSX_HIDDEN_WINDOW=1"; [ -n "${SHOW:-}" ] && HIDE=""
open_kit() {                       # open_kit <name> <seconds to wait> <launcher script> [arguments]: what a player's double click does
  local name="$1" limit="$2" script="$3" t; shift 3; free_port; t=$(date +%s); rm -f "$L/$name"-*.png
  ( cd "$K" && exec env -i HOME="$HOME" USER="$USER" TERM=xterm TMPDIR="$TMPDIR" PSX_VSYNC=0 $HIDE ${LNG_FORCE_USABLE_BOUNDS:+LNG_FORCE_USABLE_BOUNDS=$LNG_FORCE_USABLE_BOUNDS} \
      PSX_DEBUG_SERVER=1 PSX_X_INPUT_INJECT_FULL=1 ${SILENT:+SDL_AUDIO_DRIVER=dummy SDL_AUDIODRIVER=dummy} LNG_SCRIPT="$script" \
      zsh -lc '[ -n "$1" ] && PATH="$1:$PATH"; shift; exec ./Spyro_the_Dragon "$@"' kit "${KIT_PATH:-}" "$@" ) > "$L/$name.log" 2>&1 & R=$!
  PSX_PORT=""
  while [ $(( $(date +%s) - t )) -lt "$limit" ]; do
    sleep 2
    [ -f "$L/$name-1.png" ] && [ ! -f "$L/$name-0-first-window.png" ] && { sleep 1; cp "$L/$name-1.png" "$L/$name-0-first-window.png"; }
    PSX_PORT=$(lsof -nP -a -p $R -iTCP -sTCP:LISTEN 2>/dev/null | sed -n 's/.*:\([0-9]*\) (LISTEN)/\1/p' | head -1)
    [ -n "$PSX_PORT" ] && { export PSX_PORT; echo "$name: the game runs $(( $(date +%s) - t )) s after opening (debug port $PSX_PORT)"; return 0; }
    kill -0 $R 2>/dev/null || break
  done
  echo "FAILED: $name: the game did not start"; grep -v audiodiag "$L/$name.log" | tail -15 | cut -c1-200; exit 1
}
play() { echo "wait:120;wait-ready;wait:60;shot:$L/$1-1.png;click:969,820;wait:54000"; }   # the PLAY button of the launcher, once it has
                                   # checked the player's content (with an HD pack on a loaded machine that takes a while)
saved() {                          # C: the memory card of the kit that holds the game's save file
  local f; C=""
  for f in $(find "$K" -name card1.mcd); do head -c 8192 "$f" | grep -q BESCES-01438 && { C="$f"; return 0; }; done
  return 1
}
route() {                          # route <name> <script> [arguments]: drive the running game; its pictures go to logs/kit/<name>
  local name="$1" rc; shift; rm -rf logs/shots; mkdir -p logs/shots
  "$PY" "$@" > "$L/route-$name.log" 2>&1; rc=$?; rm -rf "$L/$name"; cp -R logs/shots "$L/$name"
  grep -E -v "^savestate|replay" "$L/route-$name.log" | cut -c1-200 | tail -${TAIL:-14}; [ $rc = 0 ] || exit $rc
}
sig() {                             # what a program is made of, whatever its folder: the size of its code and its symbols' names
  echo "__text $(size -m "$1" | awk '/Section __text:/{print $3; exit}') symbols $(nm -j "$1" | sort | shasum | cut -d' ' -f1)"
}
setup_script() { echo "wait:120;shot:$L/$1-1.png;click:374,783;wait:600;shot:$L/$1-2.png;click:483,759;wait:600;shot:$L/$1-3.png;click:969,820;wait:54000"; }
own_port() {                        # the setup starts the game again without our arguments, on the engine's port 4370, that another game of the machine
  local f                           # may hold (C71): the tested copy's game.toml names the project's port
  for f in "$K/game.toml" "$K/build-release/game.toml"; do [ -f "$f" ] && "$PY" - "$f" <<'PY'
import re, sys
p = sys.argv[1]; s = open(p).read()
if not re.search(r'(?m)^debug_port\s*=', s):
    s, n = re.subn(r'(?m)^\[runtime\][ \t]*$', '[runtime]\ndebug_port = 4377', s, count=1)
    if not n: sys.exit('no [runtime] in ' + p)
    open(p, 'w').write(s)
PY
  done; return 0
}
new_setup() {                       # new_setup <zip>: the same zip set up as a new player in $K-fresh; the program must be the one of $K
  local Z="$1" U="$K" now new_one
  now="$(sig "$U/build-release/Spyro_the_Dragon")"; K="$U-fresh"; rm -rf "$K" "$L"/fresh*
  mkdir -p "$K" && unzip -q "$Z" -d "$K" && own_port || exit 1
  SILENT=1 open_kit fresh 1800 "$(setup_script fresh)" --disc "$CUE"; stop
  new_one="$(sig "$K/build-release/Spyro_the_Dragon")"; K="$U"
  printf 'before the update: %s\nafter the update:  %s\nset up anew:       %s\n' "${was:-not kept}" "$now" "$new_one"
  [ "$now" = "$new_one" ] || { echo "FAILED: the updated program is not the one that a new player gets"; exit 1; }
  [ "$now" != "${was:-}" ] || { echo "FAILED: the program did not change"; exit 1; }
}
case "$MODE" in
first)
  Z="$2"; K="$3"; [ -e "$K" ] && { echo "$K exists"; exit 2; }; rm -rf "$L"/open* "$L"/again*
  mkdir -p "$K" && unzip -q "$Z" -d "$K" && own_port || exit 1
  SILENT=1 open_kit open 1500 "$(setup_script open)" --disc "$CUE"
  CARD="$K/saves/card1.mcd" route new tools/run/route.py new; stop; sleep 3
  saved || { echo "FAILED: no save on the card"; exit 1; }
  echo "the save is in ${C#$K/}"
  SILENT=1 open_kit again 120 "$(play again)"                # no --disc: the choice must have been kept
  CARD="$C" route load tools/run/route.py load; stop
  echo "KIT FIRST OK" ;;
update)
  Z="$2"; K="$3"; saved || { echo "FAILED: this folder holds no save: run 'first' before"; exit 1; }
  old="$(cat "$K/build-release/psx_game_version.txt" 2>/dev/null)"; new="$(unzip -p "$Z" VERSION | awk '{print $1; exit}')"
  echo "the folder holds ${old:-no version stamp}, the newer kit is $new"
  S="$K/build-release/settings.toml"; [ -f "$S" ] || : > "$S"; "$PY" - "$S" <<'PY'
import re, sys
p = sys.argv[1]; s = open(p).read()
if re.search(r'(?m)^volume\s*=', s): s = re.sub(r'(?m)^volume\s*=.*$', 'volume = 37', s)
elif '[audio]' in s: s = s.replace('[audio]', '[audio]\nvolume = 37')
else: s += '\n[audio]\nvolume = 37\n'
open(p, 'w').write(s)
PY
  mkdir -p "$K/build-release/mods"; echo "the player's own file" > "$K/build-release/mods/player-note.txt"
  rm -f "$L"/before* "$L"/update* "$L"/after*
  SILENT=1 open_kit before 120 "$(play before)"; CARD="$C" route state-save tools/run/old_state.py save; stop; sleep 3
  cp "$C" "$L/card-before.mcd"
  was="$(sig "$K/build-release/Spyro_the_Dragon")"
  unzip -o -q "$Z" -d "$K" && own_port || exit 1
  SILENT=1 open_kit update 1800 "$(setup_script update)"
  stop; sleep 3
  grep -m1 '^codegen_setup:' "$L/update.log" || { echo "FAILED: the setup did not say why it opened"; exit 1; }
  got="$(cat "$K/build-release/psx_game_version.txt" 2>/dev/null)"; [ "$got" = "$new" ] || { echo "FAILED: built version is '${got}', not $new"; exit 1; }
  echo "built version: $got"
  "$PY" - "$L/card-before.mcd" "$C" <<'PY' || exit 1
import sys
a, b = (open(p, 'rb').read() for p in sys.argv[1:3])                     # 1024 frames of 128 bytes; frame 1 to 15: the directory; 64 a block
changed = [f for f in range(1024) if a[f * 128:f * 128 + 128] != b[f * 128:f * 128 + 128]]
kept = set(range(1, 16)) | {f for i in range(1, 16) if a[i * 128] in (0x51, 0x52, 0x53) for f in range(64 * i, 64 * i + 64)}
print('memory card: frames changed by the newer version:', changed or 'none')     # frame 63 is the card's own test frame
if len(a) != len(b) or kept & set(changed): sys.exit('FAILED: the save on the card changed, frames %s' % sorted(kept & set(changed)))
PY
  grep -q '^volume = 37' "$S" || { echo "FAILED: the setting did not stay"; grep -n volume "$S"; exit 1; }
  [ -f "$K/build-release/mods/player-note.txt" ] || { echo "FAILED: the file under mods is gone"; exit 1; }
  SILENT=1 open_kit after 120 "$(play after)"                  # the second start: the launcher and PLAY, no setup
  grep -q '^codegen_setup:' "$L/after.log" && { echo "FAILED: the setup opened again"; exit 1; }
  CARD="$C" route load tools/run/route.py load; CARD="$C" route state-load tools/run/old_state.py load; stop
  new_setup "$Z"
  echo "KIT UPDATE OK: same program as a new setup; the save, the volume setting and the file under mods stayed; the second start went to the game; the old save state loaded" ;;
compare)
  Z="$2"; K="$3"; saved || { echo "FAILED: this folder holds no save"; exit 1; }
  SILENT=1 open_kit after 120 "$(play after)"
  grep -q '^codegen_setup:' "$L/after.log" && { echo "FAILED: the setup opened again"; exit 1; }
  CARD="$C" route load tools/run/route.py load; CARD="$C" route state-load tools/run/old_state.py load; stop
  new_setup "$Z"
  echo "KIT COMPARE OK: same program as a new setup; the old save state loaded" ;;
soak)
  K="$2"; MIN="$3"; saved || { echo "FAILED: this kit holds no save: run 'first' before"; exit 1; }
  [ -f "$K/build-release/settings.toml" ] || : > "$K/build-release/settings.toml"          # no sound out of this computer
  for f in $(find "$K" -name settings.toml); do "$PY" - "$f" <<'PY'
import re, sys
p = sys.argv[1]; s = open(p).read()
if re.search(r'(?m)^volume\s*=', s): s = re.sub(r'(?m)^volume\s*=.*$', 'volume = 0', s)
elif '[audio]' in s: s = s.replace('[audio]', '[audio]\nvolume = 0')
else: s += '\n[audio]\nvolume = 0\n'
open(p, 'w').write(s)
PY
  echo "volume 0 in ${f#$K/}"; done
  P="$(play soak)"; [ -n "${CONFIRM:-}" ] && P="wait:120;wait-ready;wait:60;click:483,759;wait:600;$P"
  open_kit soak 600 "$P" --debug-port 4377     # not the default: other games of this Mac use it
  STOP_ON_GAP="${STOP_ON_GAP-1}" "$PY" tools/run/monitor.py "$L/monitor.log" "$K/build-release" & M=$!   # ends with the game; the first gap ends both
  CARD="$C" SOUND_TAP=0 TAIL=80 route soak tools/run/soak.py "$MIN"; stop; wait $M
  echo "KIT SOAK OK" ;;
*) sed -n 2,13p "$0"; exit 2 ;;
esac
