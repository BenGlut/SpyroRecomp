#!/usr/bin/env python3
"""writers.py LEVEL CLASS [CLASS...]: which code writes the objects of these classes, Spyro standing where he arrives in the level. Needs
build-measure/ (tools/run/build.sh measure), whose debug server keeps a trace of writes, and the save route.py makes (Load Game).
Start: tools/heavy_lock.sh spyro-writers tools/run/run.sh build-measure tools/run/writers.py 40 137"""
import collections, os, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from spyro import *

if len(sys.argv) < 3: sys.exit(__doc__)
ASKED, CLASSES, SIZE = int(sys.argv[1]), [int(a) for a in sys.argv[2:]], 0x58
load_game(); through_portal(ASKED); playing(); frames(100)
if u32(LEVEL) != ASKED: fail(f'not in level {ASKED}')
note('arrived'); base = u32(0x8007C0FC)
dump(f'level{ASKED}')                                   # game memory: stays in logs/, to read the level's own code
say('object update', hex(u32(0x8007BF84)), 'level function', hex(u32(0x8007C000)))
call('wtrace_disarm_all'); call('wtrace_reset')
r = call('wtrace_add', lo=hex(0x8007BF8C), hi=hex(0x8007BF90))
if not r.get('ok'): fail(f'wtrace_add: {r}')
start = frame(); frames(10)
r = call('wtrace_dump', count=64, newest=1, addr_lo=hex(0x0007BF8C), addr_hi=hex(0x0007BF90), frame_lo=start)
for key, n in collections.Counter((e['pc'], e['ra'], e['new']) for e in r.get('entries', [])).items(): say('write of the objects\' frame time: pc, ra, value', key, n)
def record(k): return ram(base + k * SIZE, SIZE)
for cls in CLASSES:
    of = [o for o in objects() if o[1] == cls]
    before = {o[0]: record(o[0]) for o in of}; frames(60)
    now = {k: record(k) for k in before}
    moving = [k for k in before if now[k][0x0C:0x18] != before[k][0x0C:0x18]] or [k for k in before if now[k] != before[k]]
    say(f'class {cls}: {len(of)} objects, moving (else changing)', moving, 'Spyro at', pos())
    for k in moving[:2]:
        now = record(k)
        say(f'  object {k} at', struct.unpack_from('<3i', now, 0x0C), 'record', now.hex())
        call('wtrace_disarm_all'); call('wtrace_reset')
        r = call('wtrace_add', lo=hex(base + k * SIZE), hi=hex(base + k * SIZE + SIZE))
        if not r.get('ok'): fail(f'wtrace_add: {r}')
        start = frame(); frames(30)
        lo = (base + k * SIZE) & 0x1FFFFFFF
        r = call('wtrace_dump', count=2048, newest=1, addr_lo=hex(lo), addr_hi=hex(lo + SIZE), frame_lo=start)
        if not r.get('ok'): fail(f'wtrace_dump: {r}')
        places, samples = collections.Counter(), {}
        for e in r['entries']:
            key = (e['func'], e['pc'], int(e['addr'], 16) - lo, e['w'])
            places[key] += 1; samples.setdefault(key, (e['old'], e['new'], e['ra']))
        say(f'  object {k}: {sum(places.values())} writes in 30 VBlanks')
        for (func, pc, off, w), n in sorted(places.items(), key=lambda x: x[0][2])[:60]:
            old, new, ra = samples[(func, pc, off, w)]
            print(f'    write func {func} pc {pc} ra {ra} +{off:#04x} width {w}: {n} times, e.g. {old} -> {new}')
print('WRITERS done')
