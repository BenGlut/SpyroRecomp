#!/bin/bash
# launcher_hd.sh look | on | onplay | count | off <set up kit folder>: the switch "DualPass HD" of the launcher's Mods page, pressed as a player does, in
# that folder, with a hidden window. Look first: the pictures give the place of the switch for CLICK=x,y.
#   on      turn it on, wait for the pack, quit. Prints the time, the size and the largest size of mods/ while it was made.
#   onplay  the same, then PLAY at once in the same launcher, then hd_count.py counts the HD pictures (from the save of kit.sh first).
#   count   PLAY with the pack made already, then hd_count.py once for each word of COUNTS (default: "langs 21 31 51").
#   state   HD after a loaded save state: hd_state.py on the state of slot 6 as found (an older version's), then hd_count.py makes a new one in
#           Stone Hill and hd_state.py loads it in a new run of the game.
#   off     press the switch again.
# ESRGAN=<folder>: a Real-ESRGAN that is on this computer already, put where the launcher looks for it (nothing is downloaded then).
# KIT_PATH=<dirs>: where cmake, ninja and python3 are, if a login shell does not find them. Pictures and logs in logs/hd-launcher.
source "$(dirname "$0")/env.sh"; MODE="$1"; K="$(cd "${2:?a set up kit folder}" && pwd)" || exit 2; B="$K/build-release"; L="$W/logs/hd-launcher"
CUE="$W/$(ls ISO/*.cue | head -1)"; PACK="$B/mods/texture-packs/SCES-01438-dualpass"; mkdir -p "$L"
[ -x "$B/Spyro_the_Dragon" ] || { echo "no built game in $B"; exit 1; }
busy() { lsof -nP -iTCP:4377 -sTCP:LISTEN >/dev/null 2>&1; }
busy && { echo "port 4377 is in use: another game of this project runs"; exit 1; }
command -v caffeinate >/dev/null && { caffeinate -u -t 5; caffeinate -d -i -w $$ >/dev/null 2>&1 & }   # a sleeping screen gets no click
R=""; D=""; stop() { [ -n "$D" ] && kill $D 2>/dev/null; [ -n "$R" ] && { kill $R 2>/dev/null; wait $R 2>/dev/null; }; R=""; D=""; }; trap stop EXIT
launch() {                          # launch <name> <launcher script>: the kit's program as a player opens it
  local n=0; while busy && [ $n -lt 300 ]; do sleep 2; n=$((n + 1)); done     # a compile of the last run may still hold the port
  ( cd "$K" && exec env -i HOME="$HOME" USER="$USER" TERM=xterm TMPDIR="$TMPDIR" PSX_VSYNC=0 LNG_TEST_HIDDEN=1 PSX_HIDDEN_WINDOW=1 \
      LNG_FORCE_USABLE_BOUNDS="${LNG_FORCE_USABLE_BOUNDS:-1920x1080}" PSX_DEBUG_SERVER=1 PSX_X_INPUT_INJECT_FULL=1 SDL_AUDIO_DRIVER=dummy SDL_AUDIODRIVER=dummy LNG_SCRIPT="$2" \
      zsh -lc '[ -n "$1" ] && PATH="$1:$PATH"; shift; exec ./Spyro_the_Dragon "$@"' kit "${KIT_PATH:-}" --debug-port 4377 --disc "$CUE" ) > "$L/$1.log" 2>&1 & R=$!
}
sample() {                          # the largest size of mods/ while the pack is made, in KB, into $L/peak
  ( m=0; while :; do s=$(du -sk "$B/mods" 2>/dev/null | cut -f1); [ "${s:-0}" -gt $m ] && { m=$s; echo $m > "$L/peak"; }; sleep 2; done ) & D=$!
}
state() {
  cat "$PACK/status.txt"
  echo "pictures: $(ls "$PACK/replacements" | wc -l | tr -d ' '), pack $(du -sk "$PACK" | cut -f1) KB, mods/ at most $(cat "$L/peak" 2>/dev/null) KB"
}
check() {                           # a click beside the switch, or a launcher that was not shown, both looked like a pass once
  grep -q "\[dbg\] script" "$L/$1.log" || { echo "FAILED: the launcher was not shown"; exit 1; }
  [ -s "$PACK/status.txt" ] || { echo "FAILED: no HD pack"; grep -i "hdpack\|prepar\|spyro" "$L/$1.log" | tail -8 | cut -c1-250; exit 1; }
}
put_ai() {
  [ -n "${ESRGAN:-}" ] || return 0
  local c="$B/mods/cache/spyro-hd/realesrgan-ncnn-vulkan-20220424"; mkdir -p "$c" && cp -R "$ESRGAN/." "$c/"
}
case "$MODE" in
look)
  launch look "wait:120;view:mods;wait:60;shot:$L/look1.png;mod-select:1;wait:60;shot:$L/look2.png;quit"; wait $R; R=""; ls "$L" ;;
on)
  : "${CLICK:?the place of the switch, from 'look'}"; put_ai; rm -f "$L/peak"; sample; t=$(date +%s)
  launch on "wait:120;view:mods;wait:60;click:$CLICK;wait:900;shot:$L/on1.png;wait-ready;wait:60;shot:$L/on2.png;quit"; wait $R; R=""
  echo "the launcher ran $(( $(date +%s) - t )) s"; check on; state ;;
onplay)
  : "${CLICK:?the place of the switch, from 'look'}"; put_ai; rm -f "$L/peak"; sample; t=$(date +%s)
  launch onplay "wait:120;view:mods;wait:60;click:$CLICK;wait:900;shot:$L/on1.png;wait-ready;wait:60;shot:$L/on2.png;play"
  for _ in $(seq 3600); do busy && break; kill -0 $R 2>/dev/null || break; sleep 1; done
  busy || { echo "FAILED: the game did not start after PLAY"; grep -i "changed after loading\|refused\|hdpack\|prepar" "$L/onplay.log" | tail -8 | cut -c1-250; exit 1; }
  echo "the game runs $(( $(date +%s) - t )) s after opening; files under mods/: $(find "$B/mods" | wc -l | tr -d ' ')"
  kill $D 2>/dev/null; D=""; check onplay; state
  rm -rf logs/shots; mkdir -p logs/shots; PSX_PORT=4377 "$PY" tools/run/hd_count.py > "$L/count.log" 2>&1; rc=$?
  rm -rf "$L/shots"; cp -R logs/shots "$L/shots"; cp logs/hd_count-11.json "$L/" 2>/dev/null; grep -v -E "^savestate|replay" "$L/count.log" | cut -c1-200 | tail -20
  grep -i "preloaded\|hd textures\|texture pack" "$L/onplay.log" | tail -4 | cut -c1-200; exit $rc ;;
count)
  [ -s "$PACK/status.txt" ] || { echo "FAILED: no HD pack: run onplay first"; exit 1; }
  for c in ${COUNTS:-langs 21 31 51}; do
    launch "count-$c" "wait:120;play"
    for _ in $(seq 120); do busy && break; kill -0 $R 2>/dev/null || break; sleep 1; done
    busy || { echo "FAILED: the game did not start"; tail -5 "$L/count-$c.log" | cut -c1-200; exit 1; }
    rm -rf logs/shots; mkdir -p logs/shots; PSX_PORT=4377 "$PY" tools/run/hd_count.py "$c" > "$L/count-$c.txt" 2>&1; rc=$?
    rm -rf "$L/shots-$c"; cp -R logs/shots "$L/shots-$c"; cp logs/hd_count-"$c".json "$L/" 2>/dev/null
    grep -E '"place"|FAILED|OK$' "$L/count-$c.txt" | cut -c1-200; stop; [ $rc = 0 ] || exit $rc
  done ;;
state)
  [ -s "$PACK/status.txt" ] || { echo "FAILED: no HD pack: run onplay first"; exit 1; }
  n=0
  for s in hd_state hd_count hd_state; do
    n=$((n + 1)); launch "state-$n" "wait:120;wait-ready;wait:30;play"
    for _ in $(seq 600); do busy && break; kill -0 $R 2>/dev/null || break; sleep 1; done
    busy || { echo "FAILED: the game did not start"; tail -5 "$L/state-$n.log" | cut -c1-200; exit 1; }
    rm -rf logs/shots; mkdir -p logs/shots; PSX_PORT=4377 "$PY" tools/run/$s.py > "$L/state-$n.txt" 2>&1; rc=$?
    rm -rf "$L/shots-state-$n"; cp -R logs/shots "$L/shots-state-$n"; stop
    echo "== $n $s (exit $rc)"; grep -E '"place"|FAILED|OK$' "$L/state-$n.txt" | cut -c1-200
    [ $n = 1 ] || [ $rc = 0 ] || exit $rc        # the first state is the older version's: what it shows is only written down
  done ;;
off)
  : "${CLICK:?the place of the switch, from 'look'}"
  launch off "wait:120;view:mods;wait:60;click:$CLICK;wait:120;shot:$L/off1.png;quit"; wait $R; R=""; grep -A4 'spyro.hd-textures' "$B/mods/state.toml" ;;
*) sed -n 2,10p "$0"; exit 2 ;;
esac
