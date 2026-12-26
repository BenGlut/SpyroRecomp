#!/usr/bin/env python3
"""pause_look.py make|<tag>: is the green of the pause screen the game's own, or a drawing fault? "make" loads the save and leaves a save state in
the Artisans home world (logs/states/pause.pst). "<tag>" loads that state and pictures the game before and after Start. Run it once per renderer
(pause_commands.py then reads what the game draws):
  RENDERER=software tools/run/run.sh build-release tools/run/pause_look.py soft
  RENDERER=opengl IR=4x tools/run/run.sh build-release tools/run/pause_look.py gl4x"""
import glob, shutil, sys
from spyro import *

SLOT, KEEP = 6, f'{W}/logs/states/pause.pst'
os.makedirs(f'{W}/logs/states', exist_ok=True)
def slot_file(): return (glob.glob(f'{W}/saves-test/*/state_*_slot{SLOT:02d}.pst') or [None])[0]
tag_name = sys.argv[1]
if tag_name == 'make':
    load_game(); frames(200); state('save', SLOT); shutil.copy(slot_file(), KEEP); print('PAUSE STATE OK'); sys.exit(0)
end = time.time() + 120
while time.time() < end and u32(STATE) != TITLE: press('START', after=90)
state('save', SLOT); shutil.copy(KEEP, slot_file()); state('load', SLOT); frames(100)
if u32(STATE) != PLAYING: fail(f'the state is not in play: {u32(STATE)}')
print('renderer:', call('video_info'))
shot(f'{tag_name}-play')
press('START', after=200)
if u32(STATE) != 2: fail(f'not paused: {u32(STATE)}')
shot(f'{tag_name}-pause')
report(); print('PAUSE LOOK OK')
