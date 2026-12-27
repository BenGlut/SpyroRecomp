#!/usr/bin/env python3
"""soak.py <minutes>: play at normal speed without a pause and without help, for <minutes>. From power-on: the save of "route.py new" (or a new game
when the card has none), the Artisans home world, then random moves. A dragon being freed is watched, the fairy is answered "Continue".
Every 30 seconds: game pictures a second, sound gaps, unknown code, code run by the interpreter, memory. Fails on a stop, a slow half minute, a new
sound gap or unknown code. STAY=1: Spyro stays where the save puts it (Artisans) and only the camera turns, to compare two builds.
Start it with tools/run/run.sh build-release tools/run/soak.py 30"""
import os, random, subprocess, sys, time
from spyro import *

if len(sys.argv) < 2: sys.exit(__doc__)
MINUTES = float(sys.argv[1]); random.seed(1998)
print('video:', call('vblank_rate'))
load_game() if card_has_save() else new_game()
TAP = int(os.environ.get('SOUND_TAP', 2))        # 2: what goes to the sound device; 0: what the game makes, before the player's volume
def sound():
    a = call('audio_stats'); o = a.get('out', {})
    return o.get('underruns', 0), o.get('overflow_drops', 0), a['taps'][TAP]['audible']
def of_game(field):
    pid = subprocess.check_output(['lsof', '-t', f'-iTCP:{os.environ.get("PSX_PORT") or 4377}', '-sTCP:LISTEN'], text=True).split()[0]
    return subprocess.check_output(['ps', '-o', field + '=', '-p', pid], text=True).strip()
def memory(): return int(of_game('rss')) // 1024
def cpu():                               # processor seconds the game has used so far
    return sum(float(v) * 60 ** i for i, v in enumerate(reversed(of_game('time').split(':'))))

# (buttons, frames, weight): mostly running about, with jumps, flames, charges and camera turns
MOVES = [('UP', 80, 6), ('UP+CROSS', 30, 5), ('LEFT', 30, 3), ('RIGHT', 30, 3), ('UP+SQUARE', 80, 3), ('CIRCLE', 10, 2), ('DOWN', 50, 3),
         ('UP+LEFT', 40, 2), ('UP+RIGHT', 40, 2), ('L2', 40, 1), ('R2', 40, 1), ('CROSS', 10, 1), ('', 100, 1)]
if os.environ.get('STAY'):                       # turn the camera only: two builds are then compared in the same place
    MOVES = [('L2', 40, 1), ('R2', 40, 1), ('', 100, 2)]
c0 = cpu(); t0 = last = time.time(); f0 = f1 = frame(); s0 = s1 = sound(); bad = []; n = 0; slowest = 99; states = {}; levels = {}
while time.time() - t0 < MINUTES * 60:
    s = u32(STATE); states[s] = states.get(s, 0) + 1; l = u32(LEVEL); levels[l] = levels.get(l, 0) + 1
    if s == PLAYING:
        keys, long, _ = random.choices(MOVES, [m[2] for m in MOVES])[0]
        put(1, keys); frames(int(long * random.uniform(.6, 1.6))); put(1); frames(5)
    elif s == FAIRY:
        frames(100); press('DOWN', after=20); press('DOWN', after=20); press('CROSS', after=150)
    elif s == TITLE:
        load_game()
    elif s == 2:                                  # paused
        press('START', after=100)
    else:
        frames(100); press('CROSS', after=50)
    now = time.time()
    if now - last < 30: continue
    f, snd, d = frame(), sound(), call('dispatch_stats'); v = (f - f1) / (now - last); slowest = min(slowest, v); n += 1
    print(f'{now - t0:6.0f} s  {v:5.2f} a second  underruns {snd[0] - s1[0]}  dropped {snd[1] - s1[1]}  heard {(snd[2] - s1[2]) / 44100:5.1f} s  unknown {d["miss_total"]}  '
          f'interpreted {call("dirty_ram_stats").get("insns_run")}  {memory()} MB  state {u32(STATE)} level {u32(LEVEL)}', flush=True)
    if v < 49: bad.append(f'{v:.1f} game pictures a second at {now - t0:.0f} s')
    if snd[0] != s1[0]: bad.append(f'{snd[0] - s1[0]} sound underruns before {now - t0:.0f} s')
    if snd[2] == s1[2]: bad.append(f'silence before {now - t0:.0f} s')
    if d['miss_total']: bad.append('unknown code')
    if n % 4 == 0: shot(f'soak-{n // 4:02d}')
    last, f1, s1 = now, f, snd
d = time.time() - t0
print(f'{d / 60:.1f} minutes, {(frame() - f0) / d:.2f} game pictures a second, slowest half minute {slowest:.2f}, {100 * (cpu() - c0) / d:.0f} % of a core, {memory()} MB at the end')
print('states seen (looks):', states, ' levels:', levels)
if os.environ.get('HD_PACK'): print('HD pack:', {k: v for k, v in call('hd_textures').items() if isinstance(v, (bool, int))})
report()
sys.exit('FAILED: ' + '; '.join(bad[:10]) if bad else 0)
