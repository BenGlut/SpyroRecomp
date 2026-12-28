#!/usr/bin/env python3
"""soak.py <minutes>: play at normal speed without a pause and without help, for <minutes>. From power-on: the save of "route.py new" (or a new game
when the card has none), the Artisans home world, then random moves. A dragon being freed is watched, the fairy is answered "Continue".
Every 30 seconds: game pictures a second, sound gaps, unknown code, code run by the interpreter, memory. Fails on a stop, a slow half minute, a new
sound gap or unknown code. STAY=1: Spyro stays where the save puts it (Artisans) and only the camera turns, to compare two builds.
PLACES=10,11,12: the minutes are shared between these levels (10 the Artisans first; 11 Stone Hill; another one by the way of spyro.through_portal).
GAMEOVER=1: after the figures, lose every life in a level with cliffs (31) and leave the Game Over screen with START.
Between two places a save state of the Artisans is loaded and the way walked: that half minute is not in the speed, its sound gaps are told apart.
The last lines say what the sound device read (C46: the host's frames against the clock) and, with HD_PACK=1, the share of HD draws in each place.
Start it with tools/run/run.sh build-release tools/run/soak.py 30"""
import math, os, random, subprocess, sys, time
from spyro import *

if len(sys.argv) < 2: sys.exit(__doc__)
MINUTES = float(sys.argv[1]); random.seed(1998); GAME_OVER = 5
print('video:', call('vblank_rate'))
load_game() if card_has_save() else new_game()
if os.environ.get('HD_PACK') and not call('hd_textures').get('replacement_count'): fail('the HD pack is not on')
TAP = int(os.environ.get('SOUND_TAP', 2))        # 2: what goes to the sound device; 0: what the game makes, before the player's volume
def sound():
    a = call('audio_stats'); o = a.get('out', {})
    return o.get('underruns', 0), o.get('overflow_drops', 0), a['taps'][TAP]['audible']
GAME = subprocess.check_output(['lsof', '-t', f'-iTCP:{os.environ.get("PSX_PORT") or 4377}', '-sTCP:LISTEN'], text=True).split()[0]
def of_game(field):                          # the pid of the start: later a compile of the game's can hold the port too
    pid = GAME
    return subprocess.check_output(['ps', '-o', field + '=', '-p', pid], text=True).strip()
def memory(): return int(of_game('rss')) // 1024
def cpu():                               # processor seconds the game has used so far
    return sum(float(v) * 60 ** i for i, v in enumerate(reversed(of_game('time').split(':'))))

# (buttons, frames, weight): mostly running about, with jumps, flames, charges and camera turns
MOVES = [('UP', 80, 6), ('UP+CROSS', 30, 5), ('LEFT', 30, 3), ('RIGHT', 30, 3), ('UP+SQUARE', 80, 3), ('CIRCLE', 10, 2), ('DOWN', 50, 3),
         ('UP+LEFT', 40, 2), ('UP+RIGHT', 40, 2), ('L2', 40, 1), ('R2', 40, 1), ('CROSS', 10, 1), ('', 100, 1)]
if os.environ.get('STAY'):                       # turn the camera only: two builds are then compared in the same place
    MOVES = [('L2', 40, 1), ('R2', 40, 1), ('', 100, 2)]
PLACES = [int(p) for p in os.environ.get('PLACES', '').split(',') if p]
if PLACES:
    if PLACES[0] != 10 or u32(LEVEL) != 10: fail(f'the first place is the Artisans, where the save puts Spyro: level {u32(LEVEL)}')
    state('save', 7)
home = pos()[:2]                                 # in the Artisans, a few random moves lead into Stone Hill: he is walked back
def host():                                  # what the sound device has read so far
    a = call('audio_stats'); h = a['taps'][2]
    return a['out']['active'], a['out']['mode'], h['frames'] / h['rate']
def hd():
    if not os.environ.get('HD_PACK'): return (0, 0)
    h = call('hd_textures'); return h['draw_queries'], h['applied_draws']
places = []
def travel(target):
    """From the saved state of the Artisans into a level. The walk can go wrong (a dragon freed on the way): the state is loaded again."""
    for attempt in range(4):
        state('load', 7); frames(150); playing(); camera['yaw'] = None
        try: through_portal(target); return True
        except SystemExit as e: print('the walk failed:', e, flush=True)
    state('load', 7); frames(150)
    return False
def arrive():
    say('place', u32(LEVEL)); shot(f'place-{u32(LEVEL)}')
    places.append(dict(asked=PLACES[len(places)] if PLACES else u32(LEVEL), looks=0, there=0, seconds=0.0, frames=0, hd0=hd(), hd1=(0, 0)))
h0 = host(); c0 = cpu(); t0 = last = time.time(); f1 = frame(); s0 = s1 = sound(); bad = []; n = 0; slowest = 99; states = {}; levels = {}
played = 0.0; pictures = 0; travel_gaps = 0; arrive()
while time.time() - t0 < MINUTES * 60:
    if PLACES and len(places) < len(PLACES) and time.time() - t0 >= len(places) * MINUTES * 60 / len(PLACES):
        want = PLACES[len(places)]; before = sound()[0]; places[-1]['hd1'] = hd()
        travel(None if want == 11 else want)
        travel_gaps += sound()[0] - before; arrive(); last, f1, s1 = time.time(), frame(), sound()
    s = u32(STATE); states[s] = states.get(s, 0) + 1; l = u32(LEVEL); levels[l] = levels.get(l, 0) + 1
    if s == PLAYING:
        keys, long, _ = random.choices(MOVES, [m[2] for m in MOVES])[0]
        near = PLACES and places[-1]['asked'] == 10           # short steps there, or he ends up in Stone Hill
        put(1, keys); frames(min(int(long * random.uniform(.6, 1.6)), 30 if near else 999)); put(1); frames(5)
        if PLACES and places[-1]['asked'] == 10 and u32(LEVEL) == 10 and math.dist(pos()[:2], home) > 4000:
            camera['yaw'] = None; walk_to(*home, near=1500, limit=15)
    elif s == FAIRY:
        frames(100); press('DOWN', after=20); press('DOWN', after=20); press('CROSS', after=150)
    elif s == TITLE:
        load_game()
    elif s == GAME_OVER:
        press('START', after=200)
    elif s == 2:                                  # paused
        press('START', after=100)
    else:
        frames(100); press('CROSS', after=50)
    now = time.time()
    if now - last < 30: continue
    f, snd, d = frame(), sound(), call('dispatch_stats'); v = (f - f1) / (now - last); slowest = min(slowest, v); n += 1
    p = places[-1]; p['looks'] += 1; p['there'] += u32(LEVEL) == p['asked']; p['seconds'] += now - last; p['frames'] += f - f1; p['hd1'] = hd()
    played += now - last; pictures += f - f1
    print(f'{now - t0:6.0f} s  {v:5.2f} a second  underruns {snd[0] - s1[0]}  dropped {snd[1] - s1[1]}  heard {(snd[2] - s1[2]) / 44100:5.1f} s  unknown {d["miss_total"]}  '
          f'interpreted {call("dirty_ram_stats").get("insns_run")}  {memory()} MB  state {u32(STATE)} level {u32(LEVEL)}', flush=True)
    if v < 49: bad.append(f'{v:.1f} game pictures a second at {now - t0:.0f} s')
    if snd[0] != s1[0]: bad.append(f'{snd[0] - s1[0]} sound underruns before {now - t0:.0f} s')
    if snd[2] == s1[2]: bad.append(f'silence before {now - t0:.0f} s')
    if d['miss_total']: bad.append('unknown code')
    if n % 4 == 0: shot(f'soak-{n // 4:02d}')
    last, f1, s1 = now, f, snd
d = time.time() - t0; h1 = host()
print(f'{d / 60:.1f} minutes, {pictures / played:.2f} game pictures a second, slowest half minute {slowest:.2f}, {100 * (cpu() - c0) / d:.0f} % of a core, {memory()} MB at the end')
for p in places:
    q, a = (p['hd1'][k] - p['hd0'][k] for k in (0, 1))
    print(f'place {p["asked"]}: {p["there"]} of {p["looks"]} looks there, {p["frames"] / max(p["seconds"], 1):.2f} a second' + (f', {100 * a / q:.1f} % of the textured draws in HD' if q else ''))
    if p['there'] * 2 < p['looks'] or not p['looks']: bad.append(f'place {p["asked"]} was not played')
if PLACES and len(places) < len(PLACES): bad.append('not every place was reached')
read = h1[2] - h0[2]
print(f'host: active {h1[0]}, mode {h1[1]}, {read:.0f} s of sound read in {d:.0f} s ({read / d:.3f}), sound gaps {sound()[0] - s0[0]} of them {travel_gaps} while a state was loaded and the way walked')
if sound()[0] - s0[0] > travel_gaps: bad.append(f'{sound()[0] - s0[0] - travel_gaps} sound gaps while playing')
if h1[0] != 1 or h1[1] != 'bridge-pull' or read / d < 0.95: bad.append('the sound device did not read the sound: the gap count says nothing')
print('states seen (looks):', states, ' levels:', levels)
if os.environ.get('HD_PACK'): print('HD pack:', {k: v for k, v in call('hd_textures').items() if isinstance(v, (bool, int))})
if os.environ.get('GAMEOVER'):
    travel(31)
    end = time.time() + 420
    while time.time() < end and u32(STATE) != GAME_OVER:
        if u32(STATE) == PLAYING:
            keys, long, _ = random.choices(MOVES, [m[2] for m in MOVES])[0]; put(1, keys); frames(int(long * random.uniform(.6, 1.6))); put(1); frames(5)
        else: frames(50)
    if u32(STATE) != GAME_OVER: print('Game Over: not reached, so leaving it was not tried')
    else:
        frames(500); shot('game-over'); end = time.time() + 90
        while time.time() < end and u32(STATE) not in (TITLE, PLAYING):
            if u32(STATE) == GAME_OVER: press('START', after=200)
            else: frames(100)
        frames(200); shot('after-game-over')
        print(f'Game Over left with START: state {u32(STATE)} level {u32(LEVEL)}')
        if u32(STATE) not in (TITLE, PLAYING): bad.append('the Game Over screen was not left')
report()
sys.exit('FAILED: ' + '; '.join(bad[:10]) if bad else 0)
