#!/usr/bin/env python3
"""hd_count.py [level]: how much of what the game draws comes from the HD pack, screen by screen: the start, the title, the menus, the Artisans
home world, then one level (Stone Hill when none is given). From the memory card save of route.py new. Levels of other worlds are reached
through the Stone Hill portal: while it loads, the script writes their number where the game keeps the destination (a working trick, not
something a player does). One level a run: after a save state is loaded, the engine shows the original textures until the game loads new ones.
"langs": the title menu in the other four languages instead, then the memory card screen in the last one. Counted: applied_draws, the draws
really made in HD (matched_draws, beside it, only says that the pack has a picture).
The pack needs the levels' data members (--levels 3,22,24 and 36 for level 21, 48 for 31, 72 for 51).
Start: HD_PACK=<pack> IR=4x tools/run/run.sh build-release tools/run/hd_count.py [21]"""
import json, subprocess
from spyro import *

NAMES = {21: 'peace-keepers-level-1', 31: 'magic-crafters-level-1', 51: 'dream-weavers-level-1'}
langs = sys.argv[1:] == ['langs']
target = int(sys.argv[1]) if len(sys.argv) > 1 and not langs else None
name = NAMES.get(target, 'stone-hill')
rows = []
def hd(**k): return call('hd_textures', **k)
def memory():
    pid = subprocess.run(['lsof', '-nP', '-tiTCP:4377', '-sTCP:LISTEN'], capture_output=True, text=True).stdout.split()
    return int(subprocess.run(['ps', '-o', 'rss=', '-p', pid[0]], capture_output=True, text=True).stdout or 0) // 1024 if pid else 0
def row(name, a, b):
    q, m, d = (b[k] - a[k] for k in ('draw_queries', 'matched_draws', 'applied_draws'))
    r = dict(place=name, textured=q, from_pack=m, in_hd=d, share=round(100 * d / q, 1) if q else None, rss_mb=memory()); rows.append(r); say(json.dumps(r))
def look(name):
    frames(60); a = hd(); frames(100); row(name, a, hd()); shot(name)

r = hd()
if not r.get('replacements') or not r.get('replacement_count'): fail('the pack is not on')
start = dict(draw_queries=0, matched_draws=0, applied_draws=0)
end = time.time() + 180
while time.time() < end and u32(STATE) != TITLE: press('START', after=90)
row('start: from power on to the title', start, hd())
frames(300); look('title')
tap('START', 200, 'menu'); look('menu')
if langs:
    press('DOWN', after=60)                               # onto the language line: left and right change it
    for code in ('fr', 'de', 'es', 'it'):
        press('RIGHT', after=120); look(f'menu {code}')
    press('UP', after=60); tap('CROSS', 450, 'card'); look('memory-card it')
    json.dump(rows, open(f'{W}/logs/hd_count-langs.json', 'w'), indent=1); report(); print('HD COUNT OK'); sys.exit(0)
tap('CROSS', 450, 'card'); look('memory-card')
tap('CROSS', 450, 'slots'); look('save-slots')
a = hd(); tap('CROSS', 200, 'load-chosen'); level(); row('loading the Artisans world', a, hd()); look('artisans')

a = hd(); through_portal(target)
row(f'loading {name}', a, hd()); look(name)
for k in range(3): press(['UP', 'UP+LEFT', 'UP'][k], hold=60, after=10); playing()
look(name + '-walked')
if not target: state('save', 6)              # for hd_state.py: the same place, after quitting
say('diagnostic', hd().get('diagnostic'))
json.dump(rows, open(f'{W}/logs/hd_count-{target or 11}.json', 'w'), indent=1); report(); print('HD COUNT OK')
