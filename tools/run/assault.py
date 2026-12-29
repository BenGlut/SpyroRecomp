#!/usr/bin/env python3
"""assault.py [level] [targets]: Spyro goes to the objects nearest to where he arrives (11 Stone Hill when no level is given), flames and charges
each, the game stepped, from one save state, with and without "50 pictures a second". A hit, a chest broken or a gem taken changes an object's
class or state: both modes should change about as many. The two walks are not the same step for step. Needs route.py's save (Load Game).
Start: PSX_X_DEBUG_PAUSE=1 SMOOTH=1 tools/heavy_lock.sh spyro-assault tools/run/run.sh build-release tools/run/assault.py"""
import math, os, random, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import spyro, steps
from spyro import *

dbg.STEPPED = True
LEVEL_ASKED = int(sys.argv[1]) if len(sys.argv) > 1 else 11
TARGETS = int(sys.argv[2]) if len(sys.argv) > 2 else 16
SIZE, OVER = 0x58, 5

def records():
    base = u32(0x8007C0FC); d = ram(base, 0x4000) + ram(base + 0x4000, 0x4000); n = 0
    while n < len(d) // SIZE and d[n * SIZE + 0x48] != 0xFF: n += 1
    return [d[k * SIZE:(k + 1) * SIZE] for k in range(n)]
def kind(r): return struct.unpack_from('<H', r, 0x36)[0]
def place(r): return struct.unpack_from('<3i', r, 0x0C)

load_game()
call('mod_cmd', name='spyro_smooth', args='0'); through_portal(LEVEL_ASKED); playing(); frames(100)
note('arrived'); say('level', u32(LEVEL), 'at', pos())
if u32(LEVEL) != LEVEL_ASKED: fail(f'not in level {LEVEL_ASKED}')
state('save', 5); frames(20)
home, first = pos(), records()
near = sorted((k for k, r in enumerate(first) if kind(r) not in (120, 250)), key=lambda k: math.dist(place(first[k])[:2], home[:2]))[:TARGETS]
say('targets (object, class, distance)', [(k, kind(first[k]), round(math.dist(place(first[k])[:2], home[:2]))) for k in near])

class Stop(Exception): pass
real = steps.frames
spent = 0
def counted(n):
    global spent
    while n > 0:
        k = min(n, 8); real(k); n -= k; spent += k
        if spent > 600 or u32(STATE) == OVER: raise Stop()     # 12 seconds for one target

for mode in '01':
    call('mod_cmd', name='spyro_smooth', args=mode)
    for _ in range(2): state('load', 5); frames(60)        # the first load of a run does not always replay the same
    random.seed(1998); camera['yaw'], camera['sign'] = None, 1
    reached = 0
    for k in near:
        if u32(STATE) == OVER or u32(LEVEL) != LEVEL_ASKED: break
        spent = 0; spyro.frames = steps.frames = counted
        try:
            if walk_to(*place(records()[k])[:2], near=700, limit=120):
                reached += 1
                press('CIRCLE', hold=10, after=20); press('UP+SQUARE', hold=30, after=10); press('CIRCLE', hold=10, after=20)
        except Stop: pass
        finally: spyro.frames = steps.frames = real
        frames(20)
    now = records()
    changed = [(k, kind(a)) for k, (a, b) in enumerate(zip(first, now)) if kind(a) != kind(b) or a[0x48] != b[0x48]]
    say(f'mode {mode}: reached {reached} of {len(near)} targets, state {u32(STATE)}, objects whose class or state changed: {len(changed)}',
        changed[:40])
    note(f'mode-{mode}-end')
    if u32(STATE) == PLAYING: press('SELECT', hold=6, after=150); shot(f'mode-{mode}-status')
report()
print('ASSAULT done')
