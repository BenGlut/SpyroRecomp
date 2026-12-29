#!/bin/bash
# fifty.sh [steps]: the checks of "50 pictures a second" on build-release/ (built first when its sources changed). Heavy.
# Steps, all by default: compare (with and without the mod, one state) route (a new game saved) world (Peace Keepers) languages (the four others).
# world25 (not by default): the world step without the mod, to tell the mod's faults from the script's own falls.
# world40 (not by default): the world step in Beast Makers. Every world step starts from the save route made, not from the one the
# world step before left in that world. The script's walk is not the same twice: WORLD_RUNS=3 plays world and world25 3 times each.
# glide (not by default): the jump's and the glide's height, length and time, with and without the mod.
# bridge (not by default, after route): stepped walks over Peace Keepers' first bridge, with and without the mod.
# enemies (not by default, after route): what the objects of Stone Hill and Beast Makers do, with and without the mod.
# writers (not by default, after route): the code that writes Beast Makers' moving objects, on build-measure/.
# assault (not by default, after route): Stone Hill's nearest objects flamed and charged, with and without the mod.
# deaths (not by default, after route): lives lost on stepped walks through Beast Makers, with and without the mod.
# hits (not by default, after route): the same attacks in Stone Hill from the same spots, with and without the mod.
# walk40 (not by default, after route): the real-time walk of Beast Makers without and with the mod, WALKS="1 2 3" times each.
# swamp (not by default, after route): Beast Makers' swamp with the same pad from the same states, with and without the mod.
# anim (not by default): the code that writes an object's animation, on build-measure/ (built when the steps ask for it).
# Each leaves logs/fifty/<step>.log and its pictures; a step that fails does not stop the others. Exit 0 = every step passed.
cd "$(dirname "$0")/../.." || exit 1
# Built again when what goes into the program, or this script, changed. File times do not tell: a copy keeps them, so a change made
# while an older build was running looks older than what that build compiled, and the build tool leaves it (2026-12-29: four runs
# tested the mod from before a fix). So the mod's compiled files are removed, and the run stops if they are not made again.
STAMP=build-release/.fifty-built
now="$(cat tools/run/fifty.sh tools/run/build.sh game.toml framework_pins.txt mods/plugins/*.cpp mods/preloaded/packages/*/*/manifest.toml | shasum | cut -d' ' -f1)"
if [ "$(cat $STAMP 2>/dev/null)" != "$now" ]; then
  rm -f $STAMP
  find build-release/CMakeFiles -path '*/mods/plugins/*.o' -delete 2>/dev/null
  tools/run/generate.sh >/dev/null && tools/run/build.sh | tail -3 || exit 1
  for f in mods/plugins/*.cpp; do
    [ -n "$(find build-release/CMakeFiles -name "$(basename "$f").o" 2>/dev/null)" ] || { echo "FAILED: $f was not compiled again"; exit 1; }
  done
  echo "$now" > $STAMP
fi
echo "program built from $(echo "$now" | cut -c1-12)"
find build-release/CMakeFiles -name 'spyro_smooth.cpp.o' -exec stat -f 'mod compiled %Sm' {} \;
OUT=logs/fifty; rm -rf $OUT saves-test/card1.mcd; mkdir -p $OUT; FAIL=0
free_port() {                             # the run before may still hold the debug port
  local i
  for i in $(seq 60); do lsof -nP -iTCP:4377 -sTCP:LISTEN >/dev/null 2>&1 || break; [ $i = 1 ] && lsof -nP -iTCP:4377 -sTCP:LISTEN; sleep 5; done
}
run() {                                   # run <name> <script> [arguments]
  local name=$1; shift; free_port
  SMOOTH=1 tools/run/run.sh build-release tools/run/"$@" > $OUT/$name.log 2>&1; local rc=$?
  cp -R logs/shots $OUT/shots-$name 2>/dev/null; cp logs/game.log $OUT/$name-game.log
  echo "== $name (exit $rc)"; grep -E 'mode |candidates|recorded|walk off|objects|class of|faster with|slower with|VBlanks a second|unknown|OK$|done$|FAILED|timeout' $OUT/$name.log | grep -v '^savestate' | cut -c1-220
  [ $rc = 0 ] || FAIL=1
}
STEPS=" ${*:-compare route world languages} "
if [[ $STEPS == *" anim "* ]]; then
  tools/run/build.sh measure | tail -3 || exit 1
  tools/run/run.sh build-measure tools/run/anim.py > $OUT/anim.log 2>&1; rc=$?; echo "== anim (exit $rc)"; grep -E '^  func|objects|writes|done$|FAILED' $OUT/anim.log | cut -c1-220; [ $rc = 0 ] || FAIL=1
  rm -f saves-test/card1.mcd
fi
[[ $STEPS == *" compare "* ]] && { PSX_X_DEBUG_PAUSE=1 run compare smooth.py; rm -f saves-test/card1.mcd; }
[[ $STEPS == *" glide "* ]] && { PSX_X_DEBUG_PAUSE=1 run glide glide.py; rm -f saves-test/card1.mcd; }
[[ $STEPS == *" route "* ]] && { run route route.py new; cp saves-test/card1.mcd saves-test/route-card.mcd; }
from_route() { cp saves-test/route-card.mcd saves-test/card1.mcd; }
for i in $(seq ${WORLD_RUNS:-1}); do
  [[ $STEPS == *" world "* ]] && { from_route; PLAYER_VIDEO=1 run world-$i world.py new 20; }
  if [[ $STEPS == *" world25 "* ]]; then
    from_route; free_port; PLAYER_VIDEO=1 tools/run/run.sh build-release tools/run/world.py new 20 > $OUT/world25-$i.log 2>&1; rc=$?
    echo "== world25-$i (exit $rc)"; grep -E 'VBlanks a second|level [0-9]+ at|toward the dragon|OK|FAILED' $OUT/world25-$i.log | cut -c1-220
  fi
done
[[ $STEPS == *" bridge "* ]] && { from_route; PSX_X_DEBUG_PAUSE=1 run bridge bridge.py; }
[[ $STEPS == *" assault "* ]] && { from_route; PSX_X_DEBUG_PAUSE=1 run assault assault.py; }
[[ $STEPS == *" deaths "* ]] && { from_route; PSX_X_DEBUG_PAUSE=1 run deaths deaths.py; }
[[ $STEPS == *" swamp "* ]] && { from_route; PSX_X_DEBUG_PAUSE=1 run swamp swamp.py; }
[[ $STEPS == *" hits "* ]] && { from_route; PSX_X_DEBUG_PAUSE=1 run hits hits.py; }
[[ $STEPS == *" enemies "* ]] && for l in 11 40; do from_route; PSX_X_DEBUG_PAUSE=1 run enemies-$l enemies.py $l; done
if [[ $STEPS == *" writers "* ]]; then
  tools/run/build.sh measure | tail -3 || exit 1
  from_route; free_port; tools/run/run.sh build-measure tools/run/writers.py 40 137 > $OUT/writers.log 2>&1; rc=$?
  echo "== writers (exit $rc)"; grep -E 'class|object|write func|done$|FAILED' $OUT/writers.log | cut -c1-220; [ $rc = 0 ] || FAIL=1
fi
[[ $STEPS == *" world40 "* ]] && { from_route; PLAYER_VIDEO=1 run world40 world.py new 40; }
if [[ $STEPS == *" walk40 "* ]]; then
  for i in ${WALKS:-1 2 3}; do for p in 25 50; do
    d=$OUT/walk40-$p-$i; mkdir -p $d; from_route; free_port
    SMOOTH=1 PLAYER_VIDEO=1 tools/run/run.sh build-release tools/run/walk40.py $p > $d/walk.log 2>&1; rc=$?
    cp -R logs/shots $d/shots; cp logs/game.log $d/game.log
    echo "== walk40-$p-$i (exit $rc, VSync timeouts $(grep -c 'VSync: timeout' $d/game.log))"
    grep -E '^option|^LOSS|^SUMMARY|arrived|at-dragon|no fairy|FAILED|OK$|OK,' $d/walk.log | cut -c1-220
  done; done
fi
[[ $STEPS == *" languages "* ]] && for n in 1 2 3 4; do run lang-$n languages.py $n; done
echo "vsync timeouts: $(grep -l 'VSync: timeout' $OUT/*-game.log | wc -l | tr -d ' ') runs"
exit $FAIL
