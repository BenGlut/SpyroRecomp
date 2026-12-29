#!/usr/bin/env python3
"""bridge.py [walks]: world.py's walk over the first bridge of Peace Keepers, the game stepped, from one save state taken at the arrival, with and
without "50 pictures a second". world.py walks in real time, so its falls are not the same twice; a stepped walk is. Walk number k seeds the
pilot with k and ends each of its waits 0 to 3 VBlanks late, as a real-time pilot does, the same draws in both modes: without that, the walks
are all alike. A walk stops at the first fall. Needs the save route.py makes (Load Game).
Start: PSX_X_DEBUG_PAUSE=1 SMOOTH=1 tools/heavy_lock.sh spyro-bridge tools/run/run.sh build-release tools/run/bridge.py"""
import os, random, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import spyro, steps
from spyro import *

dbg.STEPPED = True
WALKS = int(sys.argv[1]) if len(sys.argv) > 1 else 12
DRAGON = (107612, 101970)
SPYRO, OVER = 0x8007F3E8, 5            # his own place (POS is the floor under him); the "Game over" screen
LOW, LONGEST = 52000, 3000             # the bridge is near 55000 and water lies under it; VBlanks a walk may take

class Stop(Exception): pass
real = steps.frames
path, spent, late = [], 0, random.Random()
def watched(n):
    """The same steps, 4 VBlanks at most at a time, looking at Spyro after each."""
    global spent
    n += late.randrange(4)
    while n > 0:
        k = min(n, 4); real(k); n -= k; spent += k
        at = struct.unpack('<3i', ram(SPYRO, 12)); path.append((spent, at))
        if at[2] < LOW or u32(STATE) == OVER: raise Stop('fell')
        if spent > LONGEST: raise Stop('too long')

load_game()
call('mod_cmd', name='spyro_smooth', args='0'); through_portal(20); playing(); frames(100)
note('arrived'); say('level', u32(LEVEL), 'at', struct.unpack('<3i', ram(SPYRO, 12)))
if u32(LEVEL) != 20: fail('not in Peace Keepers')
state('save', 5); frames(20)
reached = {'0': 0, '1': 0}
for k in range(WALKS):
    for mode in '01':
        call('mod_cmd', name='spyro_smooth', args=mode)
        for _ in range(2): state('load', 5); frames(60)        # the first load of a run does not always replay the same
        frames(1 + 3 * k)
        random.seed(k); late.seed(1000 + k); camera['yaw'], camera['sign'] = None, 1; path.clear(); spent = 0
        spyro.frames = steps.frames = watched
        try: end = 'reached' if walk_to(*DRAGON, near=500, limit=120) else 'gave up'
        except Stop as e: end = str(e)
        finally: spyro.frames = steps.frames = real
        reached[mode] += end == 'reached'
        say(f'mode {mode}: walk {k} {end} after {spent} VBlanks, (VBlank, x, y, z) every 40', [(v, *at) for v, at in path if v % 40 < 4])
        if end != 'reached': shot(f'walk-{k}-mode-{mode}')
say(f'mode 0/1: walks that reached the dragon: {reached["0"]} and {reached["1"]} of {WALKS}')
report()
if reached['1'] < reached['0'] - 2: sys.exit('FAILED: the walk falls more often with the option')
print('BRIDGE done')
