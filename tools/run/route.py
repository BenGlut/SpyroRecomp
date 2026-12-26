#!/usr/bin/env python3
"""route.py [seconds]: from the start of the program to Spyro walking in the first level, by the game's own state in memory.
Presses START and CROSS in turn until the state says "playing", then walks, jumps, flames and charges. A picture at every change of state and
every 15 seconds, in logs/shots; copies of the memory in logs/ram (they stay on this computer). Exit 0 = the level was reached and Spyro moved,
with no call to untranslated code. Start it with tools/run/run.sh build-release tools/run/route.py"""
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from steps import *

STATE, SUB = 0x8007C0A4, 0x8007F708          # the main loop's switch at 0x80038A00.. reads STATE: 0 playing, 13 title menu, 14 story scenes
PLAYING = 0
os.makedirs(f'{W}/logs/ram', exist_ok=True)
def dump(name):
    with open(f'{W}/logs/ram/{name}.bin', 'wb') as f:
        for a in range(0x80000000, 0x80200000, 0x4000): f.write(ram(a, 0x4000))
def note(tag):
    say(tag, 'state', u32(STATE), 'sub', u32(SUB)); shot(tag)

print('video:', call('vblank_rate'))
LIMIT = float(sys.argv[1]) if len(sys.argv) > 1 else 420
t0 = time.time(); last = None; k = 0; shots_at = time.time(); seen = []; playing_since = None; dumped = set()
while time.time() - t0 < LIMIT:
    s = u32(STATE)
    if s != last:
        seen.append(s); note(f'state{s}'); last = s; shots_at = time.time()
        if s not in dumped and frame() > 600: dump(f'state{s}'); dumped.add(s)
    if time.time() - shots_at > 15: note(f'in{s}'); shots_at = time.time()
    # "playing" is state 0, but so is the empty memory of the first seconds: it counts after the title menu or a story scene
    if s == PLAYING and (13 in seen or 14 in seen):
        playing_since = playing_since or frame()
        if frame() - playing_since > 600: break
        frames(30); continue
    playing_since = None
    press(['START', 'CROSS'][k % 2], hold=6, after=60); k += 1
else: fail(f'the first level was not reached in {LIMIT:.0f} s; states seen {seen}')

note('level'); dump('level-still')
# walk, jump, flame, charge, turn the camera: a picture after each, to be looked at
moves = [('UP', 100), ('CROSS', 8), ('UP+CROSS', 30), ('CIRCLE', 8), ('UP+SQUARE', 90), ('LEFT', 60), ('R2', 60), ('RIGHT', 60), ('DOWN', 100)]
for keys, n in moves:
    put(1, keys); frames(n); put(1); frames(40); note(keys.replace('+', '-'))
dump('level-moved')
print('states seen:', seen, 'presses:', k)
print('video:', call('vblank_rate'))
a, t = frame(), time.time(); time.sleep(5); print(f'{(frame() - a) / (time.time() - t):.1f} VBlanks a second in the level')
report()
if u32(STATE) != PLAYING: fail(f'left the level: state {u32(STATE)}')
print('ROUTE OK: now look at logs/shots')
