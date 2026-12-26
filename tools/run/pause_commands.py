#!/usr/bin/env python3
"""pause_commands.py: record what reaches the software renderer for a few pictures of the pause screen (logs/pause.grr), from the state that
"pause_look.py make" left. Then, anywhere: pause_commands.py read <file.grr> lists the large shapes, their colours and blend modes.
  RENDERER=software tools/run/run.sh build-release tools/run/pause_commands.py"""
import collections, struct, sys
N = dict(zip('SCALE FILTER SEMI MASK TEXWIN MOD PRECISE PERSPECTIVE FILL COPY FLAT_TRI GOURAUD_TRI TEX_TRI SHADED_TEX_TRI FLAT_RECT TEX_RECT '
             'TEX_RECT_SCALED LINE SHADED_LINE RENDER RENDER_HIRES VRAM_WRITE VRAM_READ IN OUT SET_AREA GET_AREA OFFSET UNSUPPORTED WIDE_CFG '
             'WIDE_VIEW WIDE_TARGET WIDE_OFF'.split(),
             [1, 1, 2, 2, 1, 4, 7, 4, 5, 6, 7, 9, 15, 19, 5, 9, 11, 5, 6, 6, 6, 3, 3, 4, 4, 4, 4, 2, 0, 2, 4, 1, 0]))
def read(path):
    d = open(path, 'rb').read(); size = struct.unpack_from('<I', d, 12)[0]; i = 16 + size; names = list(N); semi = (0, 0); mod = None; out = []
    while i < len(d):
        code = d[i]; i += 1
        if code == 0: break
        name = names[code - 1]; v = list(struct.unpack_from(f'<{N[name]}i', d, i)); i += 4 * N[name]
        if name in ('IN', 'OUT'): i += 2 * max(v[2], 0) * max(v[3], 0)
        if name == 'SEMI': semi = tuple(v)
        if name == 'MOD': mod = tuple(v)
        out.append((name, v, semi, mod))
    return out
def big(path):
    seen = collections.Counter()
    for name, v, semi, mod in read(path):
        if name in ('FLAT_TRI', 'GOURAUD_TRI'):
            pts = [v[0:2], v[2:4], v[4:6]] if name == 'FLAT_TRI' else [v[0:2], v[3:5], v[6:8]]
            colours = [v[6]] if name == 'FLAT_TRI' else [v[2], v[5], v[8]]
        elif name in ('FLAT_RECT', 'FILL'):
            pts = [v[0:2], [v[0] + v[2], v[1]], [v[0], v[1] + v[3]]]; colours = [v[4]]
        else: continue
        w = max(p[0] for p in pts) - min(p[0] for p in pts); h = max(p[1] for p in pts) - min(p[1] for p in pts)
        if w * h < 512 * 100: continue
        seen[(name, tuple(map(tuple, pts)), tuple(hex(c & 0xFFFFFF) for c in colours), semi if name != 'FILL' else None)] += 1
    for k, n in seen.most_common(20): print(f'{n} x', k[0], k[1], 'colour', k[2], '(semi on, mode)', k[3])
    print('ops:', dict(collections.Counter(o[0] for o in read(path))))
if len(sys.argv) > 2 and sys.argv[1] == 'read': big(sys.argv[2]); sys.exit(0)
import shutil
from spyro import *
KEEP, SLOT, OUT_FILE = f'{W}/logs/states/pause.pst', 6, f'{W}/logs/pause.grr'
end = time.time() + 120
while time.time() < end and u32(STATE) != TITLE: press('START', after=90)
import glob
state('save', SLOT); shutil.copy(KEEP, glob.glob(f'{W}/saves-test/*/state_*_slot{SLOT:02d}.pst')[0]); state('load', SLOT); frames(100)
press('START', after=200)
if u32(STATE) != 2: fail(f'not paused: {u32(STATE)}')
if os.path.exists(OUT_FILE): os.remove(OUT_FILE)
r = call('gr_record_start', path=OUT_FILE)
if not r.get('ok'): fail(f'no recording: {r}')
frames(6); r = call('gr_record_stop'); print('recorded:', r); shot('paused'); report(); print('PAUSE COMMANDS OK')
