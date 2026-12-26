#!/usr/bin/env python3
"""exit_level.py: the change of level in both directions, then a save. From the save of "route.py new": into a level (toward Stone Hill's portal, then
random moves until the level changes),
pause menu, Exit Level, back in the Artisans home world, then free the next dragon, whose fairy saves. Then close and check with "route.py load".
Spyro is steered with the pad only; where he stands is read from memory."""
import hashlib, math, random, sys
from spyro import *

HOME = 10
PORTAL = [(86000, 48800), (92000, 50700), (101000, 53000), (106000, 54500)]     # the way from the start into Stone Hill
DRAGONS = [(124058, 51220), (121836, 82821), (70175, 43766)]                    # the home world's other dragons (their statues)
MOVES = [('UP', 80, 6), ('UP+CROSS', 30, 5), ('LEFT', 30, 3), ('RIGHT', 30, 3), ('UP+SQUARE', 80, 3), ('CIRCLE', 10, 2), ('DOWN', 50, 3),
         ('UP+LEFT', 40, 2), ('UP+RIGHT', 40, 2), ('L2', 40, 1), ('R2', 40, 1), ('CROSS', 10, 1), ('', 100, 1)]
def card(): return hashlib.sha1(open(f'{W}/saves-test/card1.mcd', 'rb').read()).hexdigest()[:12]
DIRS = ['UP', 'UP+LEFT', 'LEFT', 'DOWN+LEFT', 'DOWN', 'DOWN+RIGHT', 'RIGHT', 'UP+RIGHT']      # 45 degrees apart, as seen by the camera
camera = {'yaw': None, 'sign': 1}
def wrap(a): return (a + math.pi) % (2 * math.pi) - math.pi
def step(keys, n):
    """Hold the direction, give the heading Spyro ran (None when he did not move)."""
    x, y, _ = pos(); put(1, keys); frames(n); put(1); x1, y1, _ = pos()
    return math.atan2(y1 - y, x1 - x) if math.hypot(x1 - x, y1 - y) > 60 else None
def walk_to(tx, ty, near=900, limit=90):
    """Run toward (tx, ty) until near it, the level changes or a dragon is freed. The pad's directions are the camera's: its heading is taken
    again from every step. A jump when stuck, then another way round."""
    end = time.time() + limit; level_now = u32(LEVEL); stuck = k = 0
    while time.time() < end:
        if u32(STATE) in (FREEING, FAIRY) or u32(LEVEL) != level_now: return True
        if u32(STATE) != PLAYING: frames(50); continue
        x, y, _ = pos()
        if math.hypot(tx - x, ty - y) < near: return True
        if camera['yaw'] is None:
            up = step('UP', 14); left = step('LEFT', 14)
            if up is None: press(random.choice(['DOWN', 'LEFT', 'RIGHT']), hold=30, after=20); continue
            camera['yaw'] = up
            if left is not None: camera['sign'] = 1 if wrap(left - up) > 0 else -1; camera['yaw'] = wrap(left - camera['sign'] * math.pi / 2)
            continue
        i = round(wrap(math.atan2(ty - y, tx - x) - camera['yaw']) * camera['sign'] / (math.pi / 4)) % 8
        heading = step(DIRS[i], 12); k += 1
        if k % 25 == 0: say('walking', pos(), 'to', (tx, ty))
        if heading is None:
            stuck += 1
            if stuck % 3: press('CROSS+' + DIRS[i], hold=25, after=10)
            else: press(DIRS[(i + random.choice([2, 6])) % 8], hold=60, after=10); camera['yaw'] = None
        else: stuck = 0; camera['yaw'] = wrap(heading - camera['sign'] * i * math.pi / 4)
    return False

random.seed(1998)
load_game(); first = card()
for x, y in PORTAL:
    if u32(LEVEL) != HOME: break
    camera['yaw'] = None
    say('toward', (x, y), 'reached', walk_to(x, y), 'at', pos())
end = time.time() + 480
while time.time() < end and u32(LEVEL) == HOME:
    if u32(STATE) == FAIRY: frames(100); press('DOWN', after=20); press('DOWN', after=20); press('CROSS', after=150); continue
    if u32(STATE) != PLAYING: frames(100); continue
    keys, long, _ = random.choices(MOVES, [m[2] for m in MOVES])[0]; put(1, keys); frames(int(long * random.uniform(.6, 1.6))); put(1); frames(5)
playing(); note('stone-hill')
entered = u32(LEVEL); say('entered level', entered)       # 11 Stone Hill, or whichever portal the way led through
if entered == HOME: fail(f'no level entered, standing at {pos()}')
tap('START', 150, 'pause')                                  # Continue, Options, Inventory, Exit Level
for i in range(3): tap('DOWN', 40, f'menu-{i}')
tap('CROSS', 100, 'exit-chosen')
end = time.time() + 120
while time.time() < end and not (u32(LEVEL) == HOME and u32(STATE) == PLAYING): frames(100)
if u32(LEVEL) != HOME: fail(f'Exit Level did not lead home: level {u32(LEVEL)} state {u32(STATE)}')
playing(); note('home-again'); say('card', first, '->', card())
tap('SELECT', 200, 'status'); tap('SELECT', 100, 'status-closed')
for x, y in sorted(DRAGONS, key=lambda d: math.dist(d, pos()[:2])):     # a dragon still in stone: walking onto it frees it, then the fairy comes
    say('toward the dragon at', (x, y), walk_to(x, y, near=500), 'at', pos()); note('at-dragon')
    if u32(STATE) in (FREEING, FAIRY): break
for n in range(14):                                         # back onto its pedestal until the fairy shows
    end = time.time() + 40
    while time.time() < end and u32(STATE) not in (PLAYING, FAIRY): frames(50)      # the dragon speaks: touch nothing
    if u32(STATE) == FAIRY: break
    walk_to(x, y, near=400, limit=12)                          # short steps: the pedestal stands above lower ground
    if u32(STATE) == PLAYING: press('CROSS', hold=8, after=90)
    if u32(STATE) == PLAYING and n % 3 == 2: walk_to(x + 1500, y, near=300, limit=8)    # step off and come back on
if u32(STATE) != FAIRY: fail(f'no fairy, standing at {pos()}')
frames(150); note('fairy'); before = card(); tap('CROSS', 300, 'save-game')
for i in range(8):
    if u32(STATE) == PLAYING: break
    tap('CROSS', 250, f'save-{i}')
playing(); note('saved'); say('card before the fairy', before, 'after', card())
if card() == before: print('NOTE: the card did not change at this save')
report(); print('EXIT ROUTE OK: now look at logs/shots, then run route.py load')
