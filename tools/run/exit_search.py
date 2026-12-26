#!/usr/bin/env python3
"""exit_search.py <minutes> <x,y,z>: look for a way from Stone Hill's start to the place x,y,z (the way home), by trial with save states, and
stop when the level is left. It keeps one state for each new cell of ground reached (logs/states/), goes back to a promising one, plays a few
random moves and keeps what is new. From logs/states/arrival.pst (objects.py); run again, it goes on from what it has. Start the game headless
(GAME_WINDOW=--headless): it then runs as fast as it can. Spyro is moved by the pad only; memory is only read. This shows that the build runs a
level to its end, if it does: it is not a person playing."""
import glob, json, math, random, shutil, sys
from spyro import *

MINUTES = float(sys.argv[1]); GOAL = tuple(int(v) for v in sys.argv[2].split(','))
LEVEL_HERE, SLOT, DIR = 11, 3, f'{W}/logs/states'
def slot_file(): return (glob.glob(f'{W}/saves-test/*/state_*_slot{SLOT:02d}.pst') or [None])[0]
def far(p): return math.hypot(GOAL[0] - p[0], GOAL[1] - p[1]) + 1.5 * abs(GOAL[2] - p[2])
def cell(p): return f'{p[0] // 1800}_{p[1] // 1800}_{p[2] // 900}'

end = time.time() + 120
while time.time() < end and u32(STATE) != TITLE: press('START', after=90)
state('save', SLOT); path = slot_file()                  # any state, to learn the file's name
def load(name): shutil.copy(f'{DIR}/{name}.pst', path); state('load', SLOT); frames(10)
load('arrival')
if u32(LEVEL) != LEVEL_HERE: fail(f'arrival.pst is not in Stone Hill: level {u32(LEVEL)}')
try: index = json.load(open(f'{DIR}/index.json'))
except OSError: index = {}
def keep(p):
    name = cell(p); state('save', SLOT); shutil.copy(path, f'{DIR}/{name}.pst'); index[name] = dict(pos=p, visits=0)
if not index: keep(pos())
random.seed(len(index))

def pick():
    names = list(index)
    if random.random() < 0.6: names = sorted(names, key=lambda n: far(index[n]['pos']) * (1 + index[n]['visits'] / 6))[:6]
    return random.choices(names, [1 / (1 + index[n]['visits']) ** 2 for n in names])[0]

def move():
    d = random.choice(DIRS); kind = random.choices(['run', 'jump', 'glide', 'charge', 'turn', 'aim'], [30, 15, 25, 10, 5, 15])[0]
    if kind == 'run': press(d, hold=random.randint(25, 80), after=4)
    elif kind == 'jump': press('CROSS+' + d, hold=random.randint(10, 24), after=0); press(d, hold=random.randint(15, 40), after=4)
    elif kind == 'glide':
        press('CROSS+' + d, hold=random.randint(10, 20), after=3); press(d, hold=4, after=2); press('CROSS+' + d, hold=8, after=0)
        press(d, hold=random.randint(40, 140), after=20)
    elif kind == 'charge': press('SQUARE+' + d, hold=random.randint(30, 90), after=6)
    elif kind == 'turn': press(random.choice(['L2', 'R2']), hold=random.randint(10, 40), after=6)
    else: camera['yaw'] = None; walk_to(GOAL[0], GOAL[1], near=150, limit=1.5)

def left():
    """Something else than play, a dragon or the fairy: is the level being left?"""
    s = u32(STATE)
    if u32(LEVEL) != LEVEL_HERE: return True
    if s == PLAYING: return False
    if s == FAIRY: frames(100); press('DOWN', after=20); press('DOWN', after=20); press('CROSS', after=100); return False
    for _ in range(40):
        frames(100)
        if u32(LEVEL) != LEVEL_HERE: return True
        if u32(STATE) == PLAYING: return False
    say('state', s, 'stays', u32(STATE)); note(f'state-{s}'); return False

start = time.time(); best = min(far(i['pos']) for i in index.values()); bursts = 0; done = False; seen = set()
say(f'search starts: {len(index)} cells, nearest {int(best)}')
while time.time() - start < MINUTES * 60 and not done:
    name = pick(); load(name); index[name]['visits'] += 1; bursts += 1; camera['yaw'] = None
    for _ in range(4):
        move()
        s = u32(STATE)
        if s not in seen: seen.add(s); say('state seen', s, 'at', pos())
        if left(): done = True; break
        p = pos()
        if u32(STATE) != PLAYING or p[2] <= 0: continue
        if cell(p) not in index:
            keep(p)
            if far(p) < best - 1500: best = far(p); say(f'nearest {int(best)} at {p}, {len(index)} cells, {bursts} tries'); shot(f'near-{int(best)}')
    if bursts % 100 == 0: say(f'{bursts} tries, {len(index)} cells, nearest {int(best)}'); json.dump(index, open(f'{DIR}/index.json', 'w'))
json.dump(index, open(f'{DIR}/index.json', 'w'))
if done:
    for i in range(8): frames(200); note(f'after-{i}')
    say('LEVEL LEFT: level', u32(LEVEL), 'state', u32(STATE), 'after', bursts, 'tries')
else: say(f'NOT FINISHED: {len(index)} cells, nearest {int(best)}, {bursts} tries, at', min(index.values(), key=lambda i: far(i['pos']))['pos'])
report(); print('SEARCH OK')
