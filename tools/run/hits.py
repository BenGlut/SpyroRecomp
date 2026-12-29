#!/usr/bin/env python3
"""hits.py [level] [targets]: the same attack on the same object, from the same spot, with and without "50 pictures a second". For each of the
objects nearest to where Spyro arrives (11 Stone Hill): walk near it without the option and take a save state there, then from that state, for four
starts one VBlank apart and in both modes, go to it, flame, charge and flame, and see whether its class or state changed. The game is stepped.
A hit lost on a turn the objects skip shows as fewer hits with the option. Needs route.py's save (Load Game).
Start: PSX_X_DEBUG_PAUSE=1 SMOOTH=1 tools/heavy_lock.sh spyro-hits tools/run/run.sh build-release tools/run/hits.py"""
import math, os, random, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import spyro, steps
from spyro import *

dbg.STEPPED = True
LEVEL_ASKED = int(sys.argv[1]) if len(sys.argv) > 1 else 11
TARGETS = int(sys.argv[2]) if len(sys.argv) > 2 else 12
SIZE, OVER = 0x58, 5

def records():
    base = u32(0x8007C0FC); d = ram(base, 0x4000) + ram(base + 0x4000, 0x4000); n = 0
    while n < len(d) // SIZE and d[n * SIZE + 0x48] != 0xFF: n += 1
    return [d[k * SIZE:(k + 1) * SIZE] for k in range(n)]
def kind(r): return struct.unpack_from('<H', r, 0x36)[0]
def place(r): return struct.unpack_from('<3i', r, 0x0C)
def changed(k): r = records()[k]; return kind(r) != kind(first[k]) or r[0x48] != first[k][0x48]

class Stop(Exception): pass
real = steps.frames
spent = 0
def counted(n):
    global spent
    while n > 0:
        k = min(n, 8); real(k); n -= k; spent += k
        if spent > 900 or u32(STATE) == OVER: raise Stop()

def go(x, y, near):
    """walk_to with a budget of VBlanks; True when there."""
    global spent
    spent = 0; spyro.frames = steps.frames = counted
    try: return walk_to(x, y, near=near, limit=120)
    except Stop: return False
    finally: spyro.frames = steps.frames = real

load_game()
call('mod_cmd', name='spyro_smooth', args='0'); through_portal(LEVEL_ASKED); playing(); frames(100)
note('arrived'); say('level', u32(LEVEL), 'at', pos())
if u32(LEVEL) != LEVEL_ASKED: fail(f'not in level {LEVEL_ASKED}')
state('save', 5); frames(20)
home, first = pos(), records()
near = sorted((k for k, r in enumerate(first) if kind(r) not in (83, 120, 250)), key=lambda k: math.dist(place(first[k])[:2], home[:2]))[:TARGETS]
total = {'0': 0, '1': 0}; tried = 0
for k in near:
    call('mod_cmd', name='spyro_smooth', args='0')
    for _ in range(2): state('load', 5); frames(60)        # the first load of a run does not always replay the same
    random.seed(1998); camera['yaw'], camera['sign'] = None, 1
    if not go(*place(records()[k])[:2], 1800) or changed(k):
        say(f'object {k} (class {kind(first[k])}): not reached untouched, left out'); continue
    state('save', 6); frames(20); tried += 1
    got = {'0': '', '1': ''}
    for offset in range(4):
        for mode in '01':
            call('mod_cmd', name='spyro_smooth', args=mode)
            for _ in range(2): state('load', 6); frames(60)
            frames(offset); random.seed(offset); camera['yaw'], camera['sign'] = None, 1
            go(*place(records()[k])[:2], 700)
            press('CIRCLE', hold=10, after=20); press('UP+SQUARE', hold=40, after=10); press('CIRCLE', hold=10, after=20); frames(60)
            got[mode] += 'x' if changed(k) else '.'
    for mode in '01': total[mode] += got[mode].count('x')
    say(f'object {k} (class {kind(first[k])}): mode 0/1: changed in the 4 starts', got['0'], got['1'])
say(f'mode 0/1: hits {total["0"]} and {total["1"]} of {4 * tried} attacks each')
report()
print('HITS done')
