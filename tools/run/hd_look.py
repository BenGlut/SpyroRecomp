#!/usr/bin/env python3
"""hd_look.py: how much of what the game draws comes from the HD pack. From the memory card save of route.py new: the Artisans home world, the
camera turned, Stone Hill, a walk in it. In each place: the engine's count of textured shapes and of those drawn with a picture of the pack over
two seconds, the memory the program holds, and a picture. At the end the same spot without the pack.
Start: HD_PACK=<pack> IR=4x tools/run/run.sh build-release tools/run/hd_look.py"""
import json, subprocess
from spyro import *

def hd(**k): return call('hd_textures', **k)
def memory():
    pid = subprocess.run(['lsof', '-nP', '-tiTCP:4377', '-sTCP:LISTEN'], capture_output=True, text=True).stdout.split()
    return int(subprocess.run(['ps', '-o', 'rss=', '-p', pid[0]], capture_output=True, text=True).stdout or 0) // 1024 if pid else 0
rows = []
def look(name):
    frames(60); a = hd(); f = frame(); t = time.time(); frames(100); b = hd(); fps = (frame() - f) / (time.time() - t)
    q, m, ap = (b[k] - a[k] for k in ('draw_queries', 'matched_draws', 'applied_draws'))
    row = dict(place=name, textured=q, from_pack=m, applied=ap, share=round(100 * m / q, 1) if q else None, rss_mb=memory(), pictures_per_s=round(fps, 1),
               decoded_mb=b['decoded_bytes'] >> 20, decoded=b['decoded_images'], evicted=b['decode_evictions'])
    rows.append(row); say(json.dumps(row)); shot(name)

r = hd()
say('pack', {k: r.get(k) for k in ('active', 'replacements', 'replacement_count', 'format', 'backend', 'replacement_backend_supported', 'diagnostic')})
if not r.get('replacements') or not r.get('replacement_count'): fail('the pack is not on')
if title(): fail('the memory card holds no save: run route.py new first')
tap('CROSS', 200, 'load-chosen'); level(); look('artisans')
for keys in ('L2', 'L2'): press(keys, hold=40, after=30)
look('artisans-left')
for keys in ('R2', 'R2', 'R2', 'R2'): press(keys, hold=40, after=30)
look('artisans-right')
enter_level(); playing(); say('level', u32(LEVEL)); look('level')
for k in range(4): press(['UP', 'UP+LEFT', 'UP', 'UP+RIGHT'][k], hold=60, after=10); playing()
look('level-walked')
say('diagnostic', hd().get('diagnostic'))
hd(replacements=0); frames(30); shot('level-without')
json.dump(rows, open(f'{W}/logs/hd_look.json', 'w'), indent=1); report(); print('HD LOOK OK')
