#!/usr/bin/env python3
"""hd_state.py: does the HD pack show at once after a save state is loaded in a new run of the game? hd_count.py saves the state (slot 6) in
Stone Hill; this script starts the game again, loads it from the title screen and counts before the game has loaded anything new, then walks.
Start: HD_PACK=<pack> IR=4x tools/run/run.sh build-release tools/run/hd_state.py"""
import json
from spyro import *

rows = []
def hd(**k): return call('hd_textures', **k)
def count(name):
    a = hd(); frames(100); b = hd()
    q, m = b['draw_queries'] - a['draw_queries'], b['applied_draws'] - a['applied_draws']     # the draws really made in HD
    r = dict(place=name, textured=q, in_hd=m, share=round(100 * m / q, 1) if q else None); rows.append(r); say(json.dumps(r)); shot(name)
    return r['share'] or 0

title(); frames(200)
state('load', 6); frames(30); say('level', u32(LEVEL), 'state', u32(STATE))
if u32(LEVEL) != 11 or u32(STATE) != PLAYING: fail('the state is not the one of Stone Hill')
shares = [count('loaded')]
for k in range(3): press(['UP', 'UP+LEFT', 'UP'][k], hold=60, after=10); playing()
shares.append(count('loaded-walked'))
json.dump(rows, open(f'{W}/logs/hd_state.json', 'w'), indent=1); report()
if min(shares) < 90: fail(f'the pack does not show after the load: {shares}')
print('HD STATE OK')
