#!/usr/bin/env python3
"""glide.py: the jump and the glide with and without "50 pictures a second", from one save state, one VBlank at a time.
Start: PSX_X_DEBUG_PAUSE=1 SMOOTH=1 tools/heavy_lock.sh spyro-glide-route tools/run/run.sh build-release tools/run/glide.py
The position at 0x8007D450 only follows Spyro on the ground (in the air it keeps the take-off point with z = 0), so the live one is found
in what was recorded: every move is played with and without the mod and the game's variables are kept for every VBlank in logs/glide/
(game memory: it stays on the machine and in this project's ignored folders). analyse() can be run again on those files: glide.py --read."""
import array, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
BASE, SIZE = 0x8007C000, 0x10000                   # the window read at every VBlank
WIDE, WSIZE = 0x80060000, 0xA0000                   # read every 8 VBlanks, in case the position is outside the window
# (keys, VBlanks): 30 of running on the ground, then the jump; "glide" presses the button again near the top of the jump, "early"
# while Spyro still rises.
MOVES = {'jump': [('UP', 30), ('UP+CROSS', 10), ('UP', 100)], 'glide': [('UP', 30), ('UP+CROSS', 10), ('UP', 12), ('UP+CROSS', 8), ('UP', 120)],
         'early': [('UP', 30), ('UP+CROSS', 8), ('UP', 2), ('UP+CROSS', 8), ('UP', 120)]}
RUN_UP = 30
VS_GLIDE = (56, 66)                                 # after the glide's press and its first frames, before the wall
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'logs', 'glide')

def record():
    from spyro import ram, state, new_game, level, playing, frames, put, call, say, pos, dbg
    dbg.STEPPED = True
    block = lambda at, size: b''.join(ram(a, 0x4000) for a in range(at, at + size, 0x4000))
    os.makedirs(OUT, exist_ok=True)
    new_game(); level(); playing()
    state('save', 5); frames(20)
    for name in MOVES:
        for mode in ('0', '1'):
            call('mod_cmd', name='spyro_smooth', args=mode)
            for _ in range(2): state('load', 5); frames(60)      # the first load of a run does not always replay the same
            v = 0
            with open(f'{OUT}/{name}-{mode}.bin', 'wb') as f, open(f'{OUT}/{name}-{mode}.pos', 'w') as g, open(f'{OUT}/{name}-{mode}.wide', 'wb') as h:
                for keys, n in MOVES[name]:
                    for _ in range(n):
                        put(1, keys); frames(1); f.write(block(BASE, SIZE)); print(*pos(), file=g)
                        if v % 8 == 0: h.write(block(WIDE, WSIZE))
                        v += 1
            put(1)
            say(f'recorded {name}, mode {mode}: {v} VBlanks')

def load(name, mode):
    w = array.array('i'); w.frombytes(open(f'{OUT}/{name}-{mode}.bin', 'rb').read())
    return w, [tuple(map(int, l.split())) for l in open(f'{OUT}/{name}-{mode}.pos')]

def analyse():
    n = SIZE // 4
    words, at = load('jump', '0')
    rows = len(at)
    g = at[RUN_UP - 1]                                          # the last place known on the ground
    found = []
    for k in range(n - 2):
        x, y, z = words[(RUN_UP - 1) * n + k: (RUN_UP - 1) * n + k + 3]
        if abs(x - g[0]) > 3000 or abs(y - g[1]) > 3000 or abs(z - g[2]) > 3000 or BASE + 4 * k == 0x8007D450: continue
        t = [tuple(words[v * n + k: v * n + k + 3]) for v in range(rows)]
        if math.dist(t[10][:2], t[RUN_UP - 1][:2]) < 100: continue          # it ran
        air = t[RUN_UP:RUN_UP + 60]
        zs = [p[2] for p in air]
        if not 300 < max(zs) - t[RUN_UP - 1][2] < 4000 or min(zs) < g[2] - 3000: continue
        moving = sum(1 for p, q in zip(air, air[1:]) if p[:2] != q[:2])
        off = round(math.dist(t[RUN_UP - 1], g))                # Spyro is where the ground point is; the camera is behind
        found.append((moving >= 20, -off, BASE + 4 * k, moving, off))     # 25 pictures a second move it every other VBlank
    found.sort(reverse=True)
    print('candidates (address, VBlanks of the first 60 in the air where x or y changed, distance from the ground point):',
          [(hex(f[2]), f[3], f[4]) for f in found[:8]])
    if not found or not found[0][0]: sys.exit('FAILED: no live position in the window')
    live = found[0][2]; k = (live - BASE) // 4
    for name in MOVES:
        for mode in ('0', '1'):
            words, at = load(name, mode)
            t = [tuple(words[v * n + k: v * n + k + 3]) for v in range(len(at))]
            x0, y0, z0 = t[RUN_UP - 1]
            high = [p[2] - z0 for p in t]
            up = [i for i in range(RUN_UP, len(t)) if high[i] > 60]
            land = up[-1] if up else RUN_UP
            far = [round(math.dist((x0, y0), p[:2])) for p in t]
            print(f'mode {mode}: {name} at {hex(live)}: up from VBlank {up[0] if up else None} to {land}, highest {max(high[RUN_UP:])}, '
                  f'distance from take-off there {far[land]}, run-up {round(math.dist(t[0][:2], t[RUN_UP - 1][:2]))}')
            print(f'mode {mode}: {name}: height every 6', high[::6])
            print(f'mode {mode}: {name}: distance every 6', far[::6])

    # The verdict: the fall while gliding, before the wall the scene ends on (second press at VBlank 52).
    fell = {}
    for mode in ('0', '1'):
        words, _ = load('glide', mode)
        z = [words[v * n + k + 2] for v in range(VS_GLIDE[0], VS_GLIDE[1] + 1, 2)]
        fell[mode] = z[0] - z[-1]
        print(f'mode {mode}: fall while gliding, height every 2 VBlanks from {VS_GLIDE[0]}', [h - z[0] for h in z])
    print(f'mode 0/1: fall while gliding, VBlanks {VS_GLIDE[0]} to {VS_GLIDE[1]}: {fell["0"]} and {fell["1"]}')
    top = {}
    for mode in ('0', '1'):
        words, _ = load('early', mode)
        z = [words[v * n + k + 2] for v in range(RUN_UP - 1, len(words) // n)]
        top[mode] = max(z) - z[0]
    print(f'mode 0/1: highest point when the glide is pressed while rising: {top["0"]} and {top["1"]}')
    if not 0.85 * top['0'] <= top['1'] <= 1.15 * top['0']: sys.exit('FAILED: the early glide does not rise as high with the option')
    if not 0.75 * fell['0'] <= fell['1'] <= 1.25 * fell['0']: sys.exit('FAILED: the glide does not fall as fast with the option')

if __name__ == '__main__':
    if '--read' not in sys.argv: record()
    analyse()
    print('GLIDE done')
