#!/usr/bin/env python3
"""enemies.py [level]: what the objects of a level do with and without "50 pictures a second", Spyro standing where he arrives (11 Stone Hill
when no level is given, 40 Beast Makers). From one save state, the game stepped one VBlank at a time: how far each object goes, and which of
its bytes change more often. A thing that advances with the time does the same in both modes; one that advances with each update goes about
twice as far. Needs the save route.py makes (Load Game). Prints, gives no verdict.
Start: PSX_X_DEBUG_PAUSE=1 SMOOTH=1 tools/heavy_lock.sh spyro-enemies tools/run/run.sh build-release tools/run/enemies.py"""
import math, os, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from spyro import *

dbg.STEPPED = True
LEVEL_ASKED = int(sys.argv[1]) if len(sys.argv) > 1 else 11
SPAN, SIZE = 600, 0x58                 # VBlanks watched (12 seconds); bytes of an object

def records():
    base = u32(0x8007C0FC); d = ram(base, 0x4000) + ram(base + 0x4000, 0x4000); n = 0
    while n < len(d) // SIZE and d[n * SIZE + 0x48] != 0xFF: n += 1
    return d[:n * SIZE]

def watch(mode):
    call('mod_cmd', name='spyro_smooth', args=mode)
    for _ in range(2): state('load', 5); frames(60)        # the first load of a run does not always replay the same
    rows = []
    for i in range(SPAN):
        frames(1); rows.append(records())
        if 100 <= i < 106: shot(f'mode-{mode}-vblank-{i}')   # six in a row: nothing may flicker
    say(f'mode {mode}: watched {SPAN} VBlanks, {len(rows[-1]) // SIZE} objects, state {u32(STATE)}')
    return rows

load_game()
call('mod_cmd', name='spyro_smooth', args='0'); through_portal(LEVEL_ASKED); playing(); frames(100)
note('arrived'); say('level', u32(LEVEL), 'at', pos())
if u32(LEVEL) != LEVEL_ASKED: fail(f'not in level {LEVEL_ASKED}')
state('save', 5); frames(20)
off, on = watch('0'), watch('1')
count = min(min(map(len, off)), min(map(len, on))) // SIZE
kind = [struct.unpack_from('<H', off[0], k * SIZE + 0x36)[0] for k in range(count)]
def path(rows, k):
    at = [struct.unpack_from('<3i', r, k * SIZE + 0x0C) for r in rows]
    return sum(d for a, b in zip(at, at[1:]) for d in [math.dist(a, b)] if d < 2000)      # a jump that large is a new object in the slot
gone = {}
for k in range(count):
    a, b = path(off, k), path(on, k)
    if max(a, b) < 200: continue
    g = gone.setdefault(kind[k], [0, 0.0, 0.0]); g[0] += 1; g[1] += a; g[2] += b
for c, (n, a, b) in sorted(gone.items(), key=lambda x: -x[1][1]):
    say(f'mode 0/1: class {c}: {n} objects moved, together {a:.0f} and {b:.0f}')
def travel(rows, at):
    """How far the byte at this place went in all, the short way round."""
    return sum(min((b[at] - a[at]) & 255, (a[at] - b[at]) & 255) for a, b in zip(rows, rows[1:]))
faster = {}
for k in range(count):
    for byte in range(SIZE):
        a, b = travel(off, k * SIZE + byte), travel(on, k * SIZE + byte)
        if max(a, b) >= 24 and b > 1.6 * a: faster.setdefault((kind[k], byte), []).append((k, a, b))
say(f'mode 0/1: {len(faster)} (class, byte) places change faster with the option')
for (c, byte), hits in sorted(faster.items(), key=lambda x: -len(x[1]))[:60]:
    print(f'  mode faster class {c} +{byte:02x} x{len(hits)}', ' '.join(f'o{o}:{a}>{b}' for o, a, b in hits[:5]))
report()
print('ENEMIES done')
