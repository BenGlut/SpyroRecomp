#!/usr/bin/env python3
"""exit_level.py: the change of level in both directions, then a save. From the save of "route.py new": into a level (toward Stone Hill's portal, then
random moves until the level changes),
pause menu, Exit Level, back in the Artisans home world, then free the next dragon, whose fairy saves. Then close and check with "route.py load".
Spyro is steered with the pad only; where he stands is read from memory."""
import hashlib, math, random, sys
from spyro import *

HOME = 10
DRAGONS = [(124058, 51220), (121836, 82821), (70175, 43766)]                    # the home world's other dragons (their statues)
def card(): return hashlib.sha1(open(f'{W}/saves-test/card1.mcd', 'rb').read()).hexdigest()[:12]
random.seed(1998)
load_game(); first = card()
enter_level()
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
