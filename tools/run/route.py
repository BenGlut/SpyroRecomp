#!/usr/bin/env python3
"""route.py new|load: from the start of the program to Spyro walking in the Artisans home world, by the game's own state in memory.
new   New Game in the first slot, the story, the home world; frees the first dragon (the game saves), walks, jumps, flames, charges, pauses.
load  Load Game: the save that "new" left on the memory card, the home world, the game's own status screens.
A picture at every step in logs/shots; copies of the memory in logs/ram (they stay on this computer).
Exit 0 = the level was reached, played, and left no call to untranslated code. Start it with tools/run/run.sh build-release tools/run/route.py new"""
import sys, time
from spyro import *

if len(sys.argv) < 2 or sys.argv[1] not in ('new', 'load'): sys.exit(__doc__)
def move(keys, n, name=None):
    put(1, keys); frames(n); put(1); frames(40); note(name or keys.replace('+', '-'))

print('video:', call('vblank_rate'))
if sys.argv[1] == 'new':
    new_game()
    dump('a-still'); frames(50); dump('b-still')
    move('UP', 100, 'walk'); playing(); dump('c-walked'); frames(50); dump('d-walked')     # the first dragon stands ahead
    for i in range(12):                                             # his pedestal calls the fairy, who saves the game
        if u32(STATE) == FAIRY: break
        move(['UP', 'UP+CROSS', 'UP', 'DOWN'][i % 4], 30, f'to-fairy-{i}')
    else: fail('the fairy never came')
    frames(150); note('fairy'); tap('CROSS', 300, 'save-game')
    for i in range(8):
        if u32(STATE) == PLAYING: break
        tap('CROSS', 250, f'save-{i}')
    playing()
    for keys, n in [('CROSS', 8), ('UP+CROSS', 30), ('CIRCLE', 8), ('UP+SQUARE', 90), ('LEFT', 60), ('R2', 60), ('RIGHT', 60), ('DOWN', 100)]:
        move(keys, n)
        if u32(STATE) == FAIRY: tap('DOWN', 30); tap('DOWN', 30); tap('CROSS', 200, 'fairy-left')     # "Continue"
        playing(60)
else:
    load_game()
tap('SELECT', 200, 'status'); tap('SELECT', 100, 'status-closed'); tap('START', 100, 'pause'); tap('START', 100, 'resumed')
playing()
a, t = frame(), time.time(); time.sleep(5); print(f'{(frame() - a) / (time.time() - t):.1f} VBlanks a second in the level')
report()
try: print('save on card 1:', b'BESCES-01438' in open(f'{W}/saves-test/card1.mcd', 'rb').read(0x2000))
except OSError as e: print('no memory card:', e)
print('ROUTE OK: now look at logs/shots')
