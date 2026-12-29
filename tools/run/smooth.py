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
    """n VBlanks, one by one: (position, frame time, when the picture now shown was flipped, state)."""
    for _ in range(n):
        frames(1); out.append((pos(), u32(DELTA), u32(FLIP), u32(STATE)))

def play(mode):
    r = call('mod_cmd', name='spyro_smooth', args=mode)
    if not r.get('ok'): fail(f'mod_cmd: {r}')
    for _ in range(2): state('load', 5); frames(60)           # the first load of a run does not always replay the same
    before, start, walk, jump = objects(), pos(), [], []
    put(1, 'CROSS'); watch(10, jump); put(1); watch(90, jump)    # the jump first: walking on meets a dragon's statue
    put(1, 'R2'); watch(30, walk); put(1); watch(20, walk)         # the camera turns: the walk then shows where it looks
    say(f'mode {mode}: before the walk', pos())
    put(1, 'UP'); watch(40, walk); put(1); watch(30, walk)
    say(f'mode {mode}: state after the walk', u32(STATE))
    after = objects()
    shot(f'mode-{mode}')
    z = [p[2] for p, *_ in jump]; ground = z[0]; up = [abs(v - ground) for v in z]
    air = sum(1 for v in up if v > 50)
    moved = {o[0]: math.dist(o[2:], b[2:]) for o, b in zip(after, before) if o[0] == b[0] and o[1] == b[1] and o[2:] != b[2:]}
    seen = walk + jump
    played = [x for x in seen if x[3] == 0]
    say(f'mode {mode}: pictures {len({f for _, _, f, _ in played})} in {len(played)} VBlanks of play, frame times',
        {d: sum(1 for x in played if x[1] == d) for d in sorted({x[1] for x in played})})
    say(f'mode {mode}: walked {math.dist(start[:2], walk[-1][0][:2]):.0f} to {walk[-1][0]}; jump height {max(up)}, {air} VBlanks in the air')
    say(f'mode {mode}: {len(moved)} objects moved, together {sum(moved.values()):.0f}')
    return walk[-1][0], max(up), air, moved

# Spyro's own moves, timed in VBlanks: (keys, VBlanks) one after the other.
MOVES = {'walk': [('UP', 70)], 'charge': [('UP+SQUARE', 70)], 'glide': [('UP+CROSS', 10), ('UP', 8), ('UP+CROSS', 6), ('UP', 86)]}
def stride(mode, name):
    """One move from a standstill: how far Spyro goes in each 10 VBlanks, and how high he is then."""
    call('mod_cmd', name='spyro_smooth', args=mode)
    for _ in range(2): state('load', 5); frames(60)
    at, steps, high, left = pos(), [], [], 0
    ground = at[2]
    for keys, n in MOVES[name]:
        for _ in range(n):
            put(1, keys); frames(1); left += 1
            if left % 10 == 0:
                now = pos(); steps.append(round(math.dist(at[:2], now[:2]))); high.append(now[2] - ground); at = now
    put(1)
    say(f'mode {mode}: {name}, distance in each 10 VBlanks', steps, 'in all', sum(steps), '| height', high)

def turn(mode, run):
    """The pad goes left, from a standstill or while running: where Spyro is every 4 VBlanks, seen from where the pad turned."""
    call('mod_cmd', name='spyro_smooth', args=mode)
    for _ in range(2): state('load', 5); frames(60)
    if run: put(1, 'UP'); frames(run)
    at, path = pos(), []
    put(1, 'LEFT')
    for n in range(1, 41):
        frames(1)
        if n % 4 == 0: now = pos(); path.append((now[0] - at[0], now[1] - at[1]))
    put(1)
    say(f'mode {mode}: left after {run} VBlanks of running, (x, y) every 4 VBlanks', path)

new_game(); level()
playing()
state('save', 5); frames(20)
for name in MOVES:
    stride('0', name); stride('1', name)
for run in (0, 20):
    turn('0', run); turn('1', run)
a, b = play('0'), play('1')
say('walk off/on', a[0], b[0], '| jump', a[1:3], b[1:3])
both = sorted(set(a[3]) | set(b[3]), key=lambda k: -abs(a[3].get(k, 0) - b[3].get(k, 0)))[:8]
say('objects that differ most (number: moved off, on)', {k: (round(a[3].get(k, 0)), round(b[3].get(k, 0))) for k in both})

# What goes faster or slower: the same time, standing still, in both modes. A value that advances with the time changes by the same amount;
# one that advances with each picture goes about twice as far (animations, effects, followers).
GLOBALS = (0x80070000, 0x80081400)          # the program's own variables (gp is 0x8007B74C)
def records():
    base = u32(0x8007C0FC); d = ram(base, 0x4000) + ram(base + 0x4000, 0x4000); n = 0
    while n < len(d) // 0x58 and d[n * 0x58 + 0x48] != 0xFF: n += 1
    return d[:n * 0x58]
def still(mode, vblanks=100):
    call('mod_cmd', name='spyro_smooth', args=mode)
    for _ in range(2): state('load', 5); frames(60)
    rows = []
    for _ in range(vblanks):
        frames(1); rows.append(records() + ram(GLOBALS[0], GLOBALS[1] - GLOBALS[0]))
    kinds = records(); return len(kinds), rows
def travel(rows, at):
    """How far the byte at this place went in all, the short way round."""
    return sum(min((b[at] - a[at]) & 255, (a[at] - b[at]) & 255) for a, b in zip(rows, rows[1:]))
(n0, off), (n1, on) = still('0'), still('1')
size = min(len(off[0]), len(on[0])); faster, slower = {}, {}
for at in range(size):
    a, b = travel(off, at), travel(on, at)
    if max(a, b) < 12: continue
    where = f'obj+{at % 0x58:02x}' if at < min(n0, n1) else f'{GLOBALS[0] + at - n0:08x}'
    into = faster if b > 1.6 * a else slower if b < 0.6 * a else None
    if into is not None: into.setdefault(where, []).append((at // 0x58 if at < n0 else -1, a, b))
moved = sorted({o for found in (faster, slower) for hits in found.values() for o, _, _ in hits if o >= 0})
say('class of the objects named', {o: struct.unpack_from('<H', off[0], o * 0x58 + 0x36)[0] for o in moved})
for name, found in (('faster', faster), ('slower', slower)):
    say(f'{name} with the option: {len(found)} places')
    for where, hits in sorted(found.items(), key=lambda x: -len(x[1]))[:80]:
        print(f'  {name} {where} x{len(hits)}', ' '.join(f'o{o}:{a}>{b}' for o, a, b in hits[:4]))
print('SMOOTH done')
