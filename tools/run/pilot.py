#!/usr/bin/env python3
"""pilot.py look | go x,y,z: look for Stone Hill's way out, then walk into it, by trial with save states. From the save of "route.py new".
look     drive toward one object of every rare class and take pictures there (which one is the whirlwind home?).
go x,y,z drive to that place; it ends when the level is left.
It drives with the pad; a save state is kept at the nearest place reached, and loaded again when nothing gets nearer. This shows that the build
runs the level to its end. It is not a person playing: say so wherever the result is quoted. Pictures and log: logs/shots, standard output."""
import collections, math, random, sys
from spyro import *

ENTRY, ARRIVAL, BEST = 1, 2, 3          # save state slots: before the portal, at the level's start, the nearest point so far
STONE_HILL = 11
if len(sys.argv) < 2 or sys.argv[1] not in ('look', 'go'): sys.exit(__doc__)
random.seed(1998)

def around_here():
    """Each class of object in the level: how many, and the three nearest."""
    here = pos(); by = collections.defaultdict(list)
    for k, c, x, y, z in objects(): by[c].append((int(math.dist((x, y, z), here)), k, x, y, z))
    say('spyro at', here, 'level', u32(LEVEL))
    for c in sorted(by): say('  class', c, 'count', len(by[c]), 'nearest', sorted(by[c])[:3])

def buttons():
    """What each button does in the game: its picture while held (README's controls)."""
    state('save', ENTRY)
    for b in ('TRIANGLE', 'L1', 'R1', 'L2', 'R2', 'CIRCLE', 'SQUARE', 'CROSS'):
        put(1, b); frames(40); note(f'held-{b}'); say(b, 'held, spyro at', pos()); put(1); frames(60); state('load', ENTRY); frames(20)

def arrive():
    load_game(); around_here()
    if sys.argv[1] == 'look': buttons()
    state('save', ENTRY)
    for n in range(4):
        enter_level(); playing()
        if u32(LEVEL) == STONE_HILL: break
        say('entered level', u32(LEVEL), 'instead: again'); state('load', ENTRY); camera['yaw'] = None
    else: fail('never reached Stone Hill')
    frames(100); state('save', ARRIVAL); note('arrived')

def far(q):
    x, y, z = pos(); return math.hypot(q[0] - x, q[1] - y) + 2 * abs(q[2] - z)

def burst():
    """Something else: jump, glide, turn, back off."""
    what = random.choice(['glide', 'glide', 'jump', 'turn', 'side', 'back'])
    d = random.choice(['UP', 'UP', 'UP+LEFT', 'UP+RIGHT', 'LEFT', 'RIGHT'])
    if what == 'glide': press('CROSS+' + d, hold=random.randint(8, 20), after=2); press(d, hold=8, after=2); press('CROSS+' + d, hold=30, after=2); press(d, hold=60, after=30)
    elif what == 'jump': press('CROSS+' + d, hold=20, after=2); press(d, hold=30, after=10)
    elif what == 'turn': press(random.choice(['LEFT', 'RIGHT']), hold=random.randint(20, 60), after=10)
    elif what == 'side': press(random.choice(['LEFT', 'RIGHT', 'UP+LEFT', 'UP+RIGHT']), hold=random.randint(40, 100), after=10)
    else: press('DOWN', hold=random.randint(30, 80), after=10)
    camera['yaw'] = None

def drive(goal, minutes, near=900):
    """Toward goal = (x, y, z). True when there, or when the level was left."""
    state('load', ARRIVAL); state('save', BEST); camera['yaw'] = None
    best = far(goal); none = k = 0; end = time.time() + minutes * 60
    while time.time() < end:
        if u32(LEVEL) != STONE_HILL: return True
        if best < near: return True
        if none % 3 == 2: burst()
        else: walk_to(goal[0], goal[1], near=500, limit=5)
        if u32(LEVEL) != STONE_HILL: return True
        if u32(STATE) != PLAYING: frames(100); continue
        now = far(goal); k += 1
        if now < best - 400: best = now; state('save', BEST); none = 0
        else:
            none += 1
            if none % 6 == 0: state('load', BEST); camera['yaw'] = None
        if k % 15 == 0: say('at', pos(), 'best', int(best), 'tries', k)
    say('not there: best', int(best)); state('load', BEST); return False

def around(tag):
    for i in range(4): shot(f'{tag}-{i}'); press('R2', hold=30, after=50)

arrive(); around_here()
if sys.argv[1] == 'look':
    obj = objects(); count = collections.Counter(c for _, c, *_ in obj)
    rare = {}
    for k, c, x, y, z in obj:
        if count[c] <= 4 and c not in (250, 331, 110, 120, 323) and 0 < x < 250000 and 0 < y < 250000 and c not in rare: rare[c] = (x, y, z)
    print('classes', sorted(count.items())); print('to look at', rare)
    for c, where in sorted(rare.items(), key=lambda it: far(it[1]))[:8]:
        there = drive(where, 1.5)
        say('class', c, 'at', where, 'reached' if there else 'not reached', 'level', u32(LEVEL), 'standing', pos())
        if u32(LEVEL) != STONE_HILL: note(f'left-by-{c}'); break
        around(f'class-{c}')
else:
    goal = tuple(int(v) for v in sys.argv[2].split(','))
    if not drive(goal, 25): fail('the goal was never reached')
    end = time.time() + 120
    while u32(LEVEL) == STONE_HILL and time.time() < end:
        walk_to(goal[0], goal[1], near=100, limit=4); press('CROSS', hold=20, after=40)
if u32(LEVEL) != STONE_HILL:
    note('level-left')
    for i in range(6): frames(150); note(f'after-{i}')
    say('LEVEL ENDED: level', u32(LEVEL))
report(); print('PILOT OK')
