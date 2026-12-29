#!/bin/bash
# fifty.sh [steps]: the checks of "50 pictures a second" on build-release/ (built first when its sources changed). Heavy.
# Steps, all by default: compare (with and without the mod, one state) route (a new game saved) world (Peace Keepers) languages (the four others).
# anim (not by default): the code that writes an object's animation, on build-measure/ (built when the steps ask for it).
# Each leaves logs/fifty/<step>.log and its pictures; a step that fails does not stop the others. Exit 0 = every step passed.
cd "$(dirname "$0")/../.." || exit 1
# Built again when what goes into the program changed. File times do not tell: a copy keeps them, so a change made while an older
# build was running looks older than its program, and the build tool does not compile it again (2026-12-29: three runs tested the
# version before a fix). So the sources are touched here.
STAMP=build-release/.fifty-built
now="$(cat game.toml framework_pins.txt mods/plugins/*.cpp mods/preloaded/packages/*/*/manifest.toml | shasum | cut -d' ' -f1)"
if [ "$(cat $STAMP 2>/dev/null)" != "$now" ]; then
  rm -f $STAMP
  touch game.toml mods/plugins/*.cpp
  tools/run/generate.sh >/dev/null && tools/run/build.sh | tail -3 || exit 1
  echo "$now" > $STAMP
fi
echo "program built from $(echo "$now" | cut -c1-12)"
OUT=logs/fifty; rm -rf $OUT saves-test/card1.mcd; mkdir -p $OUT; FAIL=0
run() {                                   # run <name> <script> [arguments]
  local name=$1 i; shift
  for i in $(seq 60); do lsof -nP -iTCP:4377 -sTCP:LISTEN >/dev/null 2>&1 || break; [ $i = 1 ] && lsof -nP -iTCP:4377 -sTCP:LISTEN; sleep 5; done
  SMOOTH=1 tools/run/run.sh build-release tools/run/"$@" > $OUT/$name.log 2>&1; local rc=$?
  cp -R logs/shots $OUT/shots-$name 2>/dev/null; cp logs/game.log $OUT/$name-game.log
  echo "== $name (exit $rc)"; grep -E 'mode |walk off|objects|class of|faster with|slower with|VBlanks a second|unknown|OK$|done$|FAILED|timeout' $OUT/$name.log | grep -v '^savestate' | cut -c1-220
  [ $rc = 0 ] || FAIL=1
}
STEPS=" ${*:-compare route world languages} "
if [[ $STEPS == *" anim "* ]]; then
  tools/run/build.sh measure | tail -3 || exit 1
  tools/run/run.sh build-measure tools/run/anim.py > $OUT/anim.log 2>&1; rc=$?; echo "== anim (exit $rc)"; grep -E '^  func|objects|writes|done$|FAILED' $OUT/anim.log | cut -c1-220; [ $rc = 0 ] || FAIL=1
  rm -f saves-test/card1.mcd
fi
[[ $STEPS == *" compare "* ]] && { PSX_X_DEBUG_PAUSE=1 run compare smooth.py; rm -f saves-test/card1.mcd; }
[[ $STEPS == *" route "* ]] && run route route.py new
[[ $STEPS == *" world "* ]] && PLAYER_VIDEO=1 run world world.py new 20
[[ $STEPS == *" languages "* ]] && for n in 1 2 3 4; do run lang-$n languages.py $n; done
echo "vsync timeouts: $(grep -l 'VSync: timeout' $OUT/*-game.log | wc -l | tr -d ' ') runs"
exit $FAIL
