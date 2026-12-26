#!/usr/bin/env python3
"""objects.py: every object and the whole memory, in the Artisans home world and at the start of Stone Hill (logs/objects-<level>.json,
logs/ram/level<level>.bin). Keeps the state at Stone Hill's start in logs/states/arrival.pst for exit_search.py. From the save of "route.py new"."""
import glob, json, random, shutil, sys
from spyro import *

random.seed(1998); os.makedirs(f'{W}/logs/states', exist_ok=True)
def keep():
    d = ram(u32(0x8007C0FC), 0x4000) + ram(u32(0x8007C0FC) + 0x4000, 0x4000); out = []
    for k in range(len(d) // 0x58):
        o = d[k * 0x58:(k + 1) * 0x58]
        if o[0x48] == 0xFF: break
        out.append(dict(k=k, cls=struct.unpack_from('<H', o, 0x36)[0], pos=struct.unpack_from('<3i', o, 0x0C), raw=o.hex()))
    level = u32(LEVEL); json.dump(dict(spyro=pos(), objects=out), open(f'{W}/logs/objects-{level}.json', 'w')); dump(f'level{level}'); note(f'objects-{level}')
load_game(); state('save', 1); keep()
for n in range(4):
    enter_level(); playing()
    if u32(LEVEL) == 11: break
    say('entered level', u32(LEVEL), 'instead: again'); state('load', 1); camera['yaw'] = None
else: fail('never reached Stone Hill')
frames(100); state('save', 2); keep()
shutil.copy(glob.glob(f'{W}/saves-test/*/state_*_slot02.pst')[0], f'{W}/logs/states/arrival.pst')
report(); print('OBJECTS OK')
