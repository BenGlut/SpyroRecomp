#!/usr/bin/env python3
"""film.py <folder> [of=<take>] [pictures=<n>]: film about 30 seconds in the Artisans home world: running, jumping, gliding, flaming, gems, a dragon freed. Every guest picture
(frames/f0000.png and up), the game's sound (sound.wav), inputs.txt, take.txt. From a memory card save with the first dragon freed (route.py new).
Start: IR=4x PSX_X_DEBUG_PAUSE=1 tools/run/run.sh build-release tools/run/film.py <folder>     (IR unset: the console's resolution)
The scene is played once by the pad, then replayed from the same save state picture by picture, and once more at a stretch for the sound.
pictures=<n>  keep only the first n pictures (the sound covers the whole scene).
of=<take>  no new scene: the inputs.txt of that take, from the save state it left (same build, same card folder), so the same pictures at another resolution."""
import math, os, random, sys
from spyro import *
import dbg

OUT = os.path.abspath(sys.argv[1]); FRAMES = f'{OUT}/frames'; os.makedirs(FRAMES, exist_ok=True)
SECONDS = 30; NEED = SECONDS * 50
OF = next((a[3:] for a in sys.argv[2:] if a.startswith('of=')), None)
KEEP = next((int(a[9:]) for a in sys.argv[2:] if a.startswith('pictures=')), None)
random.seed(7)
load_game()
r = call('pause')
if not r.get('ok'): sys.exit(f'FAILED: {r} (PSX_X_DEBUG_PAUSE=1 is missing)')
dbg.STEPPED = True

if OF:
    runs = [[0xFFFF & ~sum(1 << BIT[k] for k in keys.split('+') if k != '-'), int(n)] for n, keys in (l.split() for l in open(f'{OF}/inputs.txt'))]
    total = sum(n for _, n in runs); end_state = None
else:
    def glide(keys='UP'):
        press('CROSS+' + keys, hold=14, after=4); press(keys, hold=4, after=2); press('CROSS+' + keys, hold=8, after=0); press(keys, hold=50, after=10)

    def flame(): press('CIRCLE', hold=10, after=30)

    GOALS = [(124058, 51220), (121836, 82821), (70175, 43766)]          # dragons of the home world still in stone (NOTES.md)
    goal = min(GOALS, key=lambda d: math.dist(d, pos()[:2]))
    frames(100); state('save', 4); state('load', 4); start = pos(); dbg.trace = []      # found from the loaded state, as it is replayed
    say('scene from', start, 'toward the dragon at', goal)
    flame(); glide()
    k = 0
    while sum(n for _, n in dbg.trace) < NEED - 1000 and u32(STATE) == PLAYING:          # 10 s of play, then to the dragon
        if walk_to(*goal, near=2500, limit=3) or u32(STATE) != PLAYING: break
        [flame, glide, lambda: press('UP+SQUARE', hold=60, after=5)][k % 3](); k += 1; camera['yaw'] = None
    walk_to(*goal, near=400, limit=40)
    for n in range(20):                                                  # onto the pedestal, then the dragon speaks
        if u32(STATE) in (FREEING, FAIRY) or sum(n for _, n in dbg.trace) >= NEED: break
        if u32(STATE) == PLAYING: walk_to(*goal, near=300, limit=6); press('CROSS', hold=8, after=60)
    left = NEED - sum(n for _, n in dbg.trace)
    if left > 0: frames(left)
    keys, dbg.trace = dbg.trace, None
    runs = []
    for b, n in keys:
        if runs and runs[-1][0] == b: runs[-1][1] += n
        else: runs.append([b, n])
    total = sum(n for _, n in runs)
    if total != NEED: fail(f'the scene is {total} pictures long, not {NEED}: it would be cut before its end')
    end_state = (u32(STATE), u32(LEVEL), pos()); say('scene found:', total, 'pictures, end', end_state)

def tap(): return call('audio_wav', path=f'{W}/logs/one.wav', tap=0, start=-1, count=1)['tap_total']
def play(picture_each):
    """The scene from its save state. Returns how it ends and the sound samples from its first picture to its last."""
    state('load', 4); at = 0; a = tap()
    for bt, n in runs:
        call('set_input', port=1, buttons=hex(bt), connected=1)
        if picture_each:
            for _ in range(n):
                frames(1)
                if (KEEP is None or at < KEEP) and not call('screenshot_hires', path=f'{FRAMES}/f{at:04d}.png').get('ok'): fail('no picture')
                at += 1
        else: frames(n)
    b = tap(); end = (u32(STATE), u32(LEVEL), pos()); put(1); return end, a, b

state('load', 4); frames(100)      # the first load in a run of the program does not replay the same: seen with of=
seen, _, _ = play(True)
again, a, b = play(False)
say('filmed', seen, 'played again', again, 'the same' if seen == again else 'NOT THE SAME', 'samples', a, b)
r = call('audio_wav', path=f'{OUT}/sound.wav', tap=0, start=str(a), count=str(b - a))
if not r.get('ok'): fail(f'no sound: {r}')
with open(f'{OUT}/inputs.txt', 'w') as f:
    for bt, n in runs: f.write(f"{n} {'+'.join(k for k, i in BIT.items() if not bt >> i & 1) or '-'}\n")
miss = call('dispatch_stats').get('miss_total')
open(f'{OUT}/take.txt', 'w').write(f'''Spyro the Dragon (Europe), build of this project on macOS, take "main": the Artisans home world
pictures: frames/f0000.png to f{min(total, KEEP or total) - 1:04d}.png of a scene of {total}, every guest picture, 50 a second, internal resolution {os.environ.get('IR', 'native')}
sound: sound.wav, 44100 Hz stereo, {b - a} samples, the same inputs played again from the same save state
how it was played: by a script, not a person: from a save state, from a memory card save
played again for the sound: {'the same end' if seen == again else 'NOT the same end'}
scene: state {seen[0]} level {seen[1]} at the last picture (8 = a dragon being freed)
unknown dispatches: {miss}
''')
if miss != 0: fail('code was called that nobody translated')
if seen != again: fail('the sound is not of the same play')
if end_state and seen != end_state: fail(f'the film does not end as the scene was found: {end_state}')
print('FILM OK')
