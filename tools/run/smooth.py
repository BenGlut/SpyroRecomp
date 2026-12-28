#!/usr/bin/env python3
"""smooth.py: the same play with and without "50 pictures a second", from one save state, one VBlank at a time.
Start: PSX_X_DEBUG_PAUSE=1 SMOOTH=1 tools/heavy_lock.sh spyro-smooth-route tools/run/run.sh build-release tools/run/smooth.py
Prints for each mode: pictures shown, the frame time the game used, where Spyro stands after walking, the jump's height and length,
and how far every object that moved went. The same game in both modes means: same places at the same VBlank, only more pictures."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from spyro import *

dbg.STEPPED = True
DELTA, FLIP = 0x8007BF94, 0x8007C220

def watch(n, out):
    """n VBlanks, one by one: (position, frame time, when the picture now shown was flipped)."""
    for _ in range(n):
        frames(1); out.append((pos(), u32(DELTA), u32(FLIP)))

def play(mode):
    r = call('mod_cmd', name='spyro_smooth', args=mode)
    if not r.get('ok'): fail(f'mod_cmd: {r}')
    for _ in range(2): state('load', 5); frames(60)           # the first load of a run does not always replay the same
    before, start, walk, jump = objects(), pos(), [], []
    put(1, 'CROSS'); watch(10, jump); put(1); watch(90, jump)    # the jump first: walking on meets a dragon's statue
    put(1, 'UP'); watch(70, walk); put(1); watch(30, walk)
    say(f'mode {mode}: state after the walk', u32(STATE))
    after = objects()
    shot(f'mode-{mode}')
    z = [p[2] for p, _, _ in jump]; ground = z[0]; up = [abs(v - ground) for v in z]
    air = sum(1 for v in up if v > 50)
    moved = {o[0]: math.dist(o[2:], b[2:]) for o, b in zip(after, before) if o[0] == b[0] and o[1] == b[1] and o[2:] != b[2:]}
    seen = walk + jump
    say(f'mode {mode}: pictures {len({f for _, _, f in seen})} in {len(seen)} VBlanks, frame times',
        {d: sum(1 for _, v, _ in seen if v == d) for d in sorted({v for _, v, _ in seen})})
    say(f'mode {mode}: walked {math.dist(start[:2], walk[-1][0][:2]):.0f} to {walk[-1][0]}; jump height {max(up)}, {air} VBlanks in the air')
    say(f'mode {mode}: {len(moved)} objects moved, together {sum(moved.values()):.0f}')
    return walk[-1][0], max(up), air, moved

new_game(); level()
playing()
state('save', 5); frames(20)
a, b = play('0'), play('1')
say('walk off/on', a[0], b[0], '| jump', a[1:3], b[1:3])
both = sorted(set(a[3]) | set(b[3]), key=lambda k: -abs(a[3].get(k, 0) - b[3].get(k, 0)))[:8]
say('objects that differ most (number: moved off, on)', {k: (round(a[3].get(k, 0)), round(b[3].get(k, 0))) for k in both})
print('SMOOTH done')
