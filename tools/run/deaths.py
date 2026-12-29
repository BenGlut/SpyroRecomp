#!/usr/bin/env python3
"""deaths.py [level] [walks]: how often Spyro dies on world.py's walk through a world (40, Beast Makers), with and without "50 pictures a second",
the game stepped, from one save state taken at the arrival. Walk number k seeds the pilot with k and ends each of its waits 0 to 3 VBlanks late,
the same draws in both modes. Prints every change of the game's state away from play (4 and 5 are a lost life and "Game over") with the place.
Needs route.py's save (Load Game). Prints, gives no verdict.
Start: PSX_X_DEBUG_PAUSE=1 SMOOTH=1 tools/heavy_lock.sh spyro-deaths tools/run/run.sh build-release tools/run/deaths.py"""
import math, os, random, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import spyro, steps
from spyro import *

dbg.STEPPED = True
LEVEL_ASKED = int(sys.argv[1]) if len(sys.argv) > 1 else 40
WALKS = int(sys.argv[2]) if len(sys.argv) > 2 else 6
SPYRO, OVER, DRAGON = 0x8007F3E8, 5, 250

class Stop(Exception): pass
real = steps.frames
spent, limit, late, was, events = 0, 0, random.Random(), PLAYING, []
def watched(n):
    """The same steps, 8 VBlanks at most at a time, looking at the game's state after each."""
    global spent, was
    n += late.randrange(4)
    while n > 0:
        k = min(n, 8); real(k); n -= k; spent += k
        now = u32(STATE)
        if now != was:
            events.append((spent, was, now, struct.unpack('<3i', ram(SPYRO, 12)))); was = now
        if now == OVER or spent > limit: raise Stop()

def walked(do, budget):
    """Run one part of the walk until it ends, its VBlanks run out or the game is over."""
    global limit
    limit = spent + budget; spyro.frames = steps.frames = watched
    try: do()
    except Stop: pass
    finally: spyro.frames = steps.frames = real

def moves():
    for keys, n in [('CROSS', 8), ('UP+CROSS', 30), ('CIRCLE', 8), ('UP+SQUARE', 80), ('LEFT', 60), ('R2', 60), ('RIGHT', 60), ('DOWN', 100), ('UP', 100)]:
        put(1, keys); watched(n); put(1); watched(40)

load_game()
call('mod_cmd', name='spyro_smooth', args='0'); through_portal(LEVEL_ASKED); playing(); frames(100)
note('arrived'); home = pos()[:2]
if u32(LEVEL) != LEVEL_ASKED: fail(f'not in level {LEVEL_ASKED}')
dragons = sorted(((o[2], o[3]) for o in objects() if o[1] == DRAGON), key=lambda d: math.dist(d, home))[:2]
say('level', u32(LEVEL), 'at', pos(), 'walking to', dragons)
state('save', 5); frames(20)
total = {'0': [0, 0], '1': [0, 0]}                     # lives lost, games over
for k in range(WALKS):
    for mode in '01':
        call('mod_cmd', name='spyro_smooth', args=mode)
        for _ in range(2): state('load', 5); frames(60)        # the first load of a run does not always replay the same
        frames(1 + 3 * k)
        random.seed(k); late.seed(1000 + k); camera['yaw'], camera['sign'] = None, 1; spent, was = 0, PLAYING; events.clear()
        for x, y in dragons:
            walked(lambda: walk_to(x, y, near=500, limit=120), 2500)
            if was == OVER or was in (FREEING, FAIRY): break
        if was == PLAYING: walked(moves, 2000)
        lost = sum(1 for e in events if e[2] == 4); total[mode][0] += lost; total[mode][1] += was == OVER
        say(f'mode {mode}: walk {k}: {spent} VBlanks, lives lost {lost}, game over {was == OVER}, (VBlank, from, to, place)', events[:30])
say(f'mode 0/1: lives lost {total["0"][0]} and {total["1"][0]}, games over {total["0"][1]} and {total["1"][1]}, in {WALKS} walks each')
report()
print('DEATHS done')
