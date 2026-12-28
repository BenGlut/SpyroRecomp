#!/bin/bash
# run.sh <build folder> <script.py> [arguments]: start the game hidden and silent on port 4377 with its own memory cards, run the script, stop the game.
# A game run is heavy: tools/heavy_lock.sh spyro-first tools/run/run.sh build-release tools/run/first_run.py
# Started over SSH the game may get no window: it is then started again with --headless. The pictures come from the game's video memory, and it runs
# as fast as it can: no speed measured there counts. GAME_WINDOW=--headless asks for that at once.
# REAL_SOUND=1: through the sound device (set volume = 0 in the build folder's settings.toml first), to measure sound.
# RENDERER=software|opengl: draw with that renderer instead of the player's setting.
# PSX_VSYNC=0: with the screen of the computer asleep, a picture that waits for the screen never comes and the game stops after a few frames.
# PSX_X_INPUT_INJECT_FULL=1: the script may plug the pads in; without it a computer with no pad gives the game none.
source "$(dirname "$0")/env.sh"; DIR="$1"; SCRIPT="$2"; shift 2; rm -rf logs/shots logs/walk; mkdir -p logs/shots saves-test
if [ -n "${REAL_SOUND:-}" ]; then unset SDL_AUDIO_DRIVER SDL_AUDIODRIVER; else export SDL_AUDIO_DRIVER=dummy SDL_AUDIODRIVER=dummy; fi
export PSX_VSYNC=0 PSX_X_INPUT_INJECT_FULL=1 PSX_DEBUG_SERVER=1
if [ -z "${PLAYER_VIDEO:-}" ]; then                 # PLAYER_VIDEO=1: draw as a new player's settings do (4x, antialiasing)
  export PSX_INTERNAL_RESOLUTION="${IR:-native}" PSX_AA_MODE=off
  [ -n "${IR:-}" ] || export PSX_SUPERSAMPLE=1.0    # IR=4x: draw at four times the console's resolution (films, pictures)
fi
listening() { lsof -nP -iTCP:4377 -sTCP:LISTEN >/dev/null 2>&1; }
listening && { echo "port 4377 is in use"; exit 1; }
CUE="$(ls ISO/*.cue | head -1)"; G=""
# HD_STUDY=1: the option "HD Texture Packs" on with an empty pack, for tex_study.py. HD_PACK=<pack folder made by tools/assets/spyro_hdpack.py>:
# on, with this pack, for hd_look.py. The option file and the pack folder are put back at the end.
MODS="$DIR/mods"; PACK="$MODS/texture-packs/SCES-01438"
hd_off() {
  [ -f "$MODS/state.toml.before" ] && mv -f "$MODS/state.toml.before" "$MODS/state.toml"
  [ -n "${HD_PACK:-}" ] && { rm -f "$PACK/config.yaml" "$PACK/replacements"; }
  return 0
}
if [ -n "${HD_STUDY:-}${HD_PACK:-}" ]; then
  if [ -n "${HD_PACK:-}" ]; then
    HD_PACK="$(cd "$HD_PACK" && pwd)"; rmdir "$PACK/replacements" 2>/dev/null
    [ -d "$HD_PACK/replacements" ] && [ ! -e "$PACK/replacements" ] || { echo "no pack in $HD_PACK, or one is there already"; exit 1; }
    mkdir -p "$PACK"; ln -s "$HD_PACK/replacements" "$PACK/replacements"; ln -sf "$HD_PACK/config.yaml" "$PACK/config.yaml"
  else mkdir -p "$PACK/replacements"; fi
  [ -f "$MODS/state.toml" ] || echo 'format_version = 2' > "$MODS/state.toml"; cp "$MODS/state.toml" "$MODS/state.toml.before"
  printf '\n[[package]]\nid = "psx.enhancement.hd-textures"\n\n[[feature]]\npackage_id = "psx.enhancement.hd-textures"\nid = "hd-textures"\nenabled = true\n' >> "$MODS/state.toml"
fi
# SMOOTH=1: the option "50 pictures a second" on; the debug command "mod_cmd spyro_smooth 0" then compares without it.
if [ -n "${SMOOTH:-}" ]; then
  [ -f "$MODS/state.toml" ] || echo 'format_version = 2' > "$MODS/state.toml"; [ -f "$MODS/state.toml.before" ] || cp "$MODS/state.toml" "$MODS/state.toml.before"
  printf '\n[[package]]\nid = "spyro.smooth-motion"\n\n[[feature]]\npackage_id = "spyro.smooth-motion"\nid = "smooth-motion"\nenabled = true\n' >> "$MODS/state.toml"
fi
trap '[ -n "$G" ] && { kill $G 2>/dev/null; wait $G 2>/dev/null; }; hd_off' EXIT
start() {                                   # 0 = the game runs and its debug server listens
  echo "window: $1"
  ( cd "$DIR" && exec ./Spyro_the_Dragon --no-launcher "$1" --game game.toml --disc "$W/$CUE" --memcard-dir "$W/saves-test" --debug-port 4377 ${RENDERER:+--renderer "$RENDERER"} ) > logs/game.log 2>&1 &
  G=$!
  for _ in $(seq 120); do listening && return 0; kill -0 $G 2>/dev/null || return 1; sleep 0.5; done
  return 1
}
MODE="${GAME_WINDOW:---hidden-window}"
if ! start "$MODE"; then
  echo "the game did not start:"; tail -5 logs/game.log; cp logs/game.log logs/game-first-try.log
  [ "$MODE" = --headless ] && exit 1
  kill $G 2>/dev/null; wait $G 2>/dev/null; start --headless || { tail -20 logs/game.log; exit 1; }
fi
"$PY" "$SCRIPT" "$@"; RC=$?
tail -20 logs/game.log; exit $RC
