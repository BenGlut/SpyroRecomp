#!/usr/bin/env python3
"""world.py new|load [level]: play another home world than the Artisans (20, Peace Keepers, when none is given).
new   From the save of "route.py new": into it through Stone Hill's arch (the level's number is written where the game keeps the destination while it
      loads, a working trick: a player takes the balloonist there). There, only the pad: walk to a dragon's statue, free it, let its fairy save the
      game, then jump, flame, charge and turn about.
load  Load Game: the game must come back in that world, with the save the fairy made there.
A picture at every step in logs/shots. When no dragon can be walked to, the moves are still played, without a save.
Exit 0 = played, saved (if a dragon was reached) and, with "load", loaded again, with no call to untranslated code.
Start it with tools/run/run.sh <build folder> tools/run/world.py new"""
import hashlib, math, os, random, sys, time
from spyro import *

if len(sys.argv) < 2 or sys.argv[1] not in ('new', 'load'): sys.exit(__doc__)
WORLD = int(sys.argv[2]) if len(sys.argv) > 2 else 20
OVER = 5                                       # the state of the "Game over" screen: the walk fell too often
DRAGON = 250                                   # the object class of a dragon's statue (four of them in the Artisans and in Stone Hill)
def card(): return hashlib.sha1(open(CARD, 'rb').read()).hexdigest()[:12]
def dragons(): return [(o[2], o[3]) for o in objects() if o[1] == DRAGON]
def speed(name):
    a, t = frame(), time.time(); time.sleep(5); say(name, f'{(frame() - a) / (time.time() - t):.1f} VBlanks a second')

random.seed(1998); load_game()
if sys.argv[1] == 'load':
    playing(); note('loaded'); say('level', u32(LEVEL), 'at', pos()); speed('after the load')
    if u32(LEVEL) != WORLD: fail(f'the save does not lead back to level {WORLD}: level {u32(LEVEL)}')
    for keys, n in [('UP', 60), ('LEFT', 40), ('UP+CROSS', 30), ('R2', 60)]:
        put(1, keys); frames(n); put(1); frames(40); note('loaded-' + keys.replace('+', '-'))
    report(); print('WORLD LOAD OK'); sys.exit(0)

smooth = lambda on: os.environ.get('SMOOTH') and call('mod_cmd', name='spyro_smooth', args=on)
smooth('0'); through_portal(WORLD); smooth('1'); playing()     # the walk into the arch is timed for 25 pictures a second
frames(100); note('arrived'); speed('arrived')
home = pos()[:2]; found = dragons(); say('level', u32(LEVEL), 'at', pos(), 'dragons', found)
if not found: fail('no dragon statue in this world')
freed = False
for x, y in sorted(found, key=lambda d: math.dist(d, home)):
    camera['yaw'] = None; say('toward the dragon at', (x, y), walk_to(x, y, near=500, limit=60), 'at', pos()); note('at-dragon')
    woke = u32(STATE) in (FREEING, FAIRY)                 # touched: he speaks, then the game puts Spyro a few steps away
    for n in range(14 if woke else 3):                    # back onto its pedestal until the fairy shows
        end = time.time() + 40
        while time.time() < end and u32(STATE) not in (PLAYING, FAIRY): frames(50)      # the dragon speaks: touch nothing
        if u32(STATE) == FAIRY: break
        if u32(STATE) == OVER: fail('game over: the walk fell too often in this world')
        camera['yaw'] = None; walk_to(x, y, near=400, limit=12)
        woke = woke or u32(STATE) == FREEING
        if u32(STATE) == PLAYING: press('CROSS', hold=8, after=90)
        if u32(STATE) == PLAYING and n % 3 == 2: walk_to(x + 1500, y, near=300, limit=8)    # step off and come back on
    if u32(STATE) == FAIRY: freed = True; break
    say('no fairy at this dragon, freed', woke, 'standing at', pos())
    if woke: break                                        # one dragon freed is enough to go on; the others are far
    if u32(LEVEL) != WORLD: fail(f'the walk left the world: level {u32(LEVEL)}')
if freed:
    frames(150); note('fairy'); before = card(); tap('CROSS', 300, 'save-game')
    for i in range(8):
        if u32(STATE) == PLAYING: break
        tap('CROSS', 250, f'save-{i}')
    playing(); note('saved'); say('card before the fairy', before, 'after', card())
    if card() == before: fail('the card did not change at the save')
else:                               # the walk goes straight: a world with water or gaps keeps its dragons out of reach
    say('no dragon reached: the moves without a save'); playing()
for keys, n in [('CROSS', 8), ('UP+CROSS', 30), ('CIRCLE', 8), ('UP+SQUARE', 80), ('LEFT', 60), ('R2', 60), ('RIGHT', 60), ('DOWN', 100), ('UP', 100)]:
    put(1, keys); frames(n); put(1); frames(40); note(keys.replace('+', '-'))
    if u32(STATE) == FAIRY: tap('DOWN', 30); tap('DOWN', 30); tap('CROSS', 200, 'fairy-left')
    playing(60)
if u32(LEVEL) != WORLD: fail(f'the walk left the world: level {u32(LEVEL)}')
tap('SELECT', 200, 'status'); tap('SELECT', 100, 'status-closed'); tap('START', 100, 'pause'); tap('START', 100, 'resumed')
playing(); speed('at the end'); report(); print('WORLD OK' if freed else 'WORLD OK, no dragon freed')
