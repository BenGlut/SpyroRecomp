#!/usr/bin/env python3
"""anim.py: which code advances the animation of an object. Needs build-measure/ (tools/run/build.sh measure): its debug server
keeps a trace of writes. Start: tools/run/run.sh build-measure tools/run/anim.py
Prints, for a few objects whose animation moves: every place in the code that wrote bytes 0x3c..0x43, how often in 30 VBlanks."""
import collections, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from spyro import *

new_game(); level(); playing(); frames(100)
def records():
    base = u32(0x8007C0FC); d = ram(base, 0x4000) + ram(base + 0x4000, 0x4000); n = 0
    while n < len(d) // 0x58 and d[n * 0x58 + 0x48] != 0xFF: n += 1
    return base, [d[k * 0x58:(k + 1) * 0x58] for k in range(n)]
base, a = records(); frames(37); b = records()[1]
moving = [k for k in range(min(len(a), len(b))) if a[k][0x3c:0x44] != b[k][0x3c:0x44]]
kinds = collections.OrderedDict()
for k in moving: kinds.setdefault(struct.unpack_from('<H', b[k], 0x36)[0], k)      # one object of each kind
chosen = list(kinds.values())[:8]
say('objects', len(a), 'animated', len(moving), 'kinds', {c: k for c, k in kinds.items()})
for k in chosen:
    r = call('wtrace_add', lo=hex(base + k * 0x58 + 0x3c), hi=hex(base + k * 0x58 + 0x44))
    if not r.get('ok'): fail(f'wtrace_add: {r}')
say('list', hex(base), 'ranges', call('wtrace_ranges'))
start = frame(); frames(30)
places = collections.Counter(); samples = {}; total = 0
for k in chosen:
    lo = (base + k * 0x58 + 0x3c) & 0x1FFFFFFF
    r = call('wtrace_dump', count=2048, newest=1, addr_lo=hex(lo), addr_hi=hex(lo + 8), frame_lo=start)
    if not r.get('ok'): fail(f'wtrace_dump: {r}')
    for e in r['entries']:
        key = (e['func'], e['pc'], int(e['addr'], 16) - lo + 0x3c, e['w'])
        places[key] += 1; total += 1; samples.setdefault(key, (k, e['old'], e['new'], e['ra'], e['dma_ch']))
say('writes traced', total, 'in the trace', r['total'])
for (func, pc, off, w), n in places.most_common(60):
    k, old, new, ra, dma = samples[(func, pc, off, w)]
    print(f'  func {func} pc {pc} ra {ra} +{off:#x} width {w} dma {dma}: {n} times, e.g. object {k} {old} -> {new}')
print('ANIM done')
