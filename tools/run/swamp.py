#!/usr/bin/env python3
"""swamp.py: Beast Makers' swamp (the low green ground that takes Spyro's health), with and without "50 pictures a second", the game stepped.
Without the option: walk from the arrival into the swamp, keeping a save state from shortly before he touches it (slot 6) and one at the first
health lost (slot 7). Then from those states, in both modes and for four starts one VBlank apart, the same pad: "in" (from 6, keep going for 40
VBlanks, then let go), "still" (from 7, let go), "back" (from 7, jump the way he came, again and again). Prints each change of health and
lives with the VBlank and Spyro's place. Needs route.py's save (Load Game). Prints, gives no verdict.
Start: PSX_X_DEBUG_PAUSE=1 SMOOTH=1 tools/heavy_lock.sh spyro-swamp tools/run/run.sh build-release tools/run/swamp.py"""
import os, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import spyro, steps
from spyro import *

dbg.STEPPED = True
SPYRO, LIVES, HEALTH = 0x8007F3E8, 0x8007C100, 0x8007F54C
PLACES = [(89500, 108700), (118600, 95000), (90700, 115100)]      # where walks lost health on the low ground
def signed(a): return struct.unpack('<i', ram(a, 4))[0]
def body(): return struct.unpack('<3i', ram(SPYRO, 12))

class Stop(Exception): pass
real = steps.frames
spent, kept, keys_before, keys_hit = 0, 0, 0xFFFF, 0xFFFF
def until_hit(n):
    """The same steps, 4 VBlanks at most at a time: a state kept every 24 while Spyro is whole, and one at the first health lost."""
    global spent, kept, keys_before, keys_hit
    while n > 0:
        k = min(n, 4); real(k); n -= k; spent += k
        if signed(HEALTH) < 3:
            keys_hit = dbg.held; state('save', 7); raise Stop('hit')
        if spent > 2500 or u32(STATE) != PLAYING: raise Stop('no hit')
        if spent - kept >= 24: kept, keys_before = spent, dbg.held; state('save', 6)

def pad(mask): call('set_input', port=1, buttons=hex(mask), connected=1)
def direction(mask): return '+'.join(k for k in ('UP', 'DOWN', 'LEFT', 'RIGHT') if not mask & (1 << BIT[k]))
OPPOSITE = dict(UP='DOWN', DOWN='UP', LEFT='RIGHT', RIGHT='LEFT')

load_game()
call('mod_cmd', name='spyro_smooth', args='0'); through_portal(40); playing(); frames(100)
note('arrived'); say('level', u32(LEVEL), 'at', body(), 'health', signed(HEALTH), 'lives', signed(LIVES))
if u32(LEVEL) != 40: fail('not in Beast Makers')
state('save', 5); frames(20)
for tx, ty in PLACES:
    for _ in range(2): state('load', 5); frames(60)        # the first load of a run does not always replay the same
    camera['yaw'], camera['sign'], spent, kept = None, 1, 0, 0; state('save', 6); why = 'arrived without a hit'
    spyro.frames = steps.frames = until_hit
    try: walk_to(tx, ty, near=400, limit=120)
    except Stop as e: why = str(e)
    finally: spyro.frames = steps.frames = real
    say('walk to', (tx, ty), why, 'at', body(), 'health', signed(HEALTH), 'after', spent, 'VBlanks')
    if why == 'hit' and body()[2] < 15700: break
else: fail('the swamp was not reached')
note('hit')
ahead = direction(keys_before) or direction(keys_hit) or 'UP'
back = '+'.join(OPPOSITE[k] for k in ahead.split('+'))
say('keys before', ahead, 'back', back)

def watched(n, seen, t):
    for _ in range(0, n, 4):
        frames(4); t[0] += 4; now = (signed(HEALTH), signed(LIVES))
        if now != seen[-1][1]: seen.append((t[0], now, body()))
def plan_in(seen, t): pad(keys_before); watched(40, seen, t); put(1); watched(360, seen, t)
def plan_still(seen, t): put(1); watched(400, seen, t)
def plan_back(seen, t):
    for _ in range(8):
        put(1, 'CROSS+' + back); watched(28, seen, t); put(1, back); watched(20, seen, t)
    put(1); watched(16, seen, t)

for name, slot, plan in [('in', 6, plan_in), ('still', 7, plan_still), ('back', 7, plan_back)]:
    total = {'0': [0, 0], '1': [0, 0]}                     # health points lost, lives lost
    for offset in range(4):
        for mode in '01':
            call('mod_cmd', name='spyro_smooth', args=mode)
            put(1)
            for _ in range(2): state('load', slot); frames(8)
            frames(offset)
            first = (signed(HEALTH), signed(LIVES)); seen, t = [(0, first, body())], [0]
            plan(seen, t); put(1)
            health = sum(max(0, a[1][0] - b[1][0]) for a, b in zip(seen, seen[1:]) if a[1][1] == b[1][1])
            lives = sum(max(0, a[1][1] - b[1][1]) for a, b in zip(seen, seen[1:]))
            total[mode][0] += health; total[mode][1] += lives
            say(f'mode {mode}: {name} start {offset}: health lost {health}, lives lost {lives}, ends at {body()}; (VBlank, (health, lives), place)', seen)
    say(f'mode 0/1: {name}: health lost {total["0"][0]} and {total["1"][0]}, lives lost {total["0"][1]} and {total["1"][1]}')
report()
print('SWAMP done')
