#!/usr/bin/env python3
"""tex_study.py: what the game puts in video memory, for HD textures. From the memory card save with the first dragon freed (route.py new), with the
option "HD Texture Packs" on and an empty pack (HD_STUDY=1 in run.sh): the title, the Artisans home world, Stone Hill. In each place the whole video
memory goes to logs/ram/vram-<place>.bin and the uploads the engine follows to logs/ram/uploads-<place>.json; the engine also writes every texture it
draws as a picture (game data: stays in the build folder, never committed).
Start: HD_STUDY=1 tools/run/run.sh build-release tools/run/tex_study.py"""
import json
from spyro import *

def vram(name):
    rows = [bytearray() for _ in range(512)]
    for y in range(0, 512, 128):
        for x in range(0, 1024, 128):
            r = call('vram_peek', x=x, y=y, w=128, h=128)
            if not r.get('ok'): fail(f'vram_peek: {r}')
            v = [int(r['hex'][i:i + 4], 16) for i in range(0, len(r['hex']), 4)]
            for j in range(128): rows[y + j] += struct.pack('<128H', *v[j * 128:(j + 1) * 128])
    with open(f'{W}/logs/ram/vram-{name}.bin', 'wb') as f: f.write(b''.join(rows))

def uploads(name):
    seen = {}
    for x in range(0, 1024, 32):
        for y in range(0, 512, 16):
            for u in call('hd_uploads', x=x, y=y).get('uploads', []): seen[(u['serial'], tuple(u['rect']))] = u
    json.dump(sorted(seen.values(), key=lambda u: u['serial']), open(f'{W}/logs/ram/uploads-{name}.json', 'w'))
    return len(seen)

def hd(**k):
    r = call('hd_textures', **k)
    return {a: r.get(a) for a in ('ok', 'active', 'dump', 'draw_queries', 'dumped_textures', 'pending_dump_sources', 'diagnostic', 'error')}

def look(name):
    vram(name); say(name, 'uploads followed:', uploads(name), hd())

r = hd(dump=1)
if not r['active']: fail(f'the option is not on: {r}')
say('start', r)
if title(): fail('the memory card holds no save: run route.py new first')
look('title-slots')
tap('CROSS', 200, 'load-chosen'); level(); look('artisans')
for k, keys in enumerate(('L2', 'L2', 'R2', 'R2', 'R2', 'R2')):      # turn the camera: more of the place is drawn
    press(keys, hold=40, after=30)
look('artisans-turned')
enter_level(); playing(); note('stone-hill'); say('level', u32(LEVEL)); look('stone-hill')
for k in range(12):
    press(['UP', 'UP+LEFT', 'UP', 'UP+RIGHT'][k % 4], hold=60, after=10)
    if k % 3 == 2: press('R2', hold=40, after=10)
    if u32(STATE) != PLAYING: playing()
look('stone-hill-walked')
say('end', hd(dump=0))
report(); print('TEXTURE STUDY OK')
