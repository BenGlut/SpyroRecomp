#!/usr/bin/env python3
"""old_state.py save|load: does a save state of an older version load in the newer one? "save" runs in the older game: the memory card save, the
Artisans home world, a state in slot 5 and the place where Spyro stands. "load" runs in the newer game, already playing: the state of slot 5.
kit.sh update does both."""
import json
from spyro import *

if len(sys.argv) < 2 or sys.argv[1] not in ('save', 'load'): sys.exit(__doc__)
F = f'{W}/logs/old_state.json'
if sys.argv[1] == 'save':
    load_game(); playing()
    state('save', 5); json.dump(dict(pos=pos(), level=u32(LEVEL)), open(F, 'w')); say('saved at', pos()); shot('saved')
else:
    want = json.load(open(F))
    press('UP', hold=90, after=30); playing()            # away from the saved place first
    say('before the load', pos())
    state('load', 5); frames(10); got = pos(); shot('loaded')
    say('loaded', got, 'saved', want['pos'], 'level', u32(LEVEL), 'state', u32(STATE))
    if u32(LEVEL) != want['level'] or u32(STATE) != PLAYING or max(abs(a - b) for a, b in zip(got, want['pos'])) > 200:
        fail('the old state did not bring Spyro back to its place')
    playing()                                            # and the game goes on from there (no walk: the fairy stands ahead)
print('OLD STATE OK')
