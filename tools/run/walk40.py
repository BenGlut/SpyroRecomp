#!/usr/bin/env python3
"""walk40.py 25|50: world.py's real-time walk of Beast Makers ("world.py new 40"), as it is, with "50 pictures a second" off (25) or on (50)
from the arrival. The same program and mods in both: only the option's switch differs. Beside the walk, a thread reads the game's state,
Spyro's lives, health and place about 30 times a second and prints each loss: before and after, and where.
Start: SMOOTH=1 PLAYER_VIDEO=1 tools/run/run.sh build-release tools/run/walk40.py 50"""
import os, runpy, struct, sys, threading, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import dbg

if len(sys.argv) != 2 or sys.argv[1] not in ('25', '50'): sys.exit(__doc__)
PICTURES = sys.argv[1]
STATE, LEVEL, LIVES, HEALTH, POS = 0x8007C0A4, 0x8007C23C, 0x8007C100, 0x8007F54C, 0x8007D450
DYING, OVER = 4, 5

real = dbg.call
def call(cmd, **kw):
    if cmd != 'mod_cmd': return real(cmd, **kw)
    if PICTURES == '25': kw['args'] = '0'
    r = real(cmd, **kw); print('option', kw.get('args'), r, flush=True); return r
dbg.call = call                                      # before world.py imports it

def read(a, n): return bytes.fromhex(real('read_ram', addr=hex(a), len=n)['hex'])
def word(a): return struct.unpack('<i', read(a, 4))[0]
seen = dict(samples=0, losses=0, over=False, last=None)
def watch():
    while True:
        try:
            if word(LEVEL) == 40:
                state, lives, health = word(STATE), word(LIVES), word(HEALTH)
                place = struct.unpack('<3i', read(POS, 12)); last = seen['last']; seen['samples'] += 1
                if last:
                    s, l, h, p = last
                    if lives < l or health < h or (state != s and state in (DYING, OVER)):
                        seen['losses'] += 1
                        print(f"LOSS frame {real('frame')['frame']}: state {s}->{state}, lives {l}->{lives}, health {h}->{health}, "
                              f"place {p}->{place}", flush=True)
                seen['over'] = seen['over'] or state == OVER
                seen['last'] = (state, lives, health, place)
        except Exception:                            # the game is stopping, or an answer was cut: the next sample
            pass
        time.sleep(0.03)

threading.Thread(target=watch, daemon=True).start()
sys.argv = ['world.py', 'new', '40']
try: runpy.run_path(os.path.join(HERE, 'world.py'), run_name='__main__')
finally:
    last = seen['last'] or (None, None, None, None)
    print(f"SUMMARY {PICTURES} pictures: game over {'YES' if seen['over'] else 'no'}, lines of loss {seen['losses']}, "
          f"lives at the end {last[1]}, health {last[2]}, samples {seen['samples']}", flush=True)
