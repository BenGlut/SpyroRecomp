#!/usr/bin/env python3
"""glide.py: the jump and the glide with and without "50 pictures a second", from one save state, one VBlank at a time.
Start: PSX_X_DEBUG_PAUSE=1 SMOOTH=1 tools/heavy_lock.sh spyro-glide-route tools/run/run.sh build-release tools/run/glide.py
The position at 0x8007D450 only follows Spyro on the ground, so the live one is looked for first: the three words that stay next to it
while he walks and still move while he is in the air. Then, for each mode: how long he is up, how high, and how far."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from spyro import *

dbg.STEPPED = True
LOW, HIGH = 0x80060000, 0x80100000
# (keys, VBlanks): a run, then the jump; "glide" presses the button again near the top of the jump.
MOVES = {'jump': [('UP', 20), ('UP+CROSS', 10), ('UP', 100)], 'glide': [('UP', 20), ('UP+CROSS', 10), ('UP', 12), ('UP+CROSS', 8), ('UP', 120)]}

def memory(): return b''.join(ram(a, 0x4000) for a in range(LOW, HIGH, 0x4000))
def start(mode):
    call('mod_cmd', name='spyro_smooth', args=mode)
    for _ in range(2): state('load', 5); frames(60)           # the first load of a run does not always replay the same

new_game(); level(); playing()
state('save', 5); frames(20)

start('0'); found = None; moved = []
for _ in range(5):
    put(1, 'UP'); frames(10)
    x, y, z = pos(); d = memory(); words = struct.unpack(f'<{len(d) // 4}i', d)
    near = {k for k in (range(len(words) - 2) if found is None else found)
            if abs(words[k] - x) < 200 and abs(words[k + 1] - y) < 200 and abs(words[k + 2] - z) < 2000}
    found = near; moved.append((words, (x, y, z)))
put(1)
found = [k for k in sorted(found) if LOW + 4 * k != POS and len({(w[k], w[k + 1]) for w, _ in moved}) == len(moved)]
say('words that follow Spyro on the ground:', [hex(LOW + 4 * k) for k in found][:40])
if not found: fail('no live position found')

def read(at): return struct.unpack('<3i', ram(at, 12))
def run(mode, name, ats):
    """Every VBlank of one move: for each candidate address, its (x, y, z)."""
    start(mode)
    first = {a: read(a) for a in ats}; rows = []
    for keys, n in MOVES[name]:
        for _ in range(n):
            put(1, keys); frames(1); rows.append({a: read(a) for a in ats})
    put(1)
    return first, rows

# The one to keep: it changes in the most VBlanks of a jump.
ats = [LOW + 4 * k for k in found][:24]
first, rows = run('0', 'jump', ats)
changes = {a: sum(1 for p, q in zip(rows, rows[1:]) if p[a] != q[a]) for a in ats}
live = max(ats, key=lambda a: (changes[a], -abs(first[a][2] - first[ats[0]][2])))
say('live position at', hex(live), 'changed in', changes[live], 'of', len(rows), 'VBlanks; at the start', first[live])

for name in MOVES:
    for mode in ('0', '1'):
        first, rows = run(mode, name, [live])
        x0, y0, z0 = first[live]
        high = [r[live][2] - z0 for r in rows]
        up = [i for i, h in enumerate(high) if h > 60]
        land = (up[-1] if up else 0)
        far = [round(math.dist((x0, y0), r[live][:2])) for r in rows]
        say(f'mode {mode}: {name}: up from VBlank {up[0] if up else None} to {land}, highest {max(high)}, '
            f'distance there {far[land]}, at the end {far[-1]}')
        say(f'mode {mode}: {name}: height every 6', high[::6])
        say(f'mode {mode}: {name}: distance every 6', far[::6])
print('GLIDE done')
