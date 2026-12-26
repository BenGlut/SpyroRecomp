"""spyro.py: what the routes of this game share. from spyro import *   (connects to the running game, port 4377).
The way through the menus: title (START) > "Start game" (CROSS) > memory card one (CROSS) > on a card without a save file "Create File" (CROSS,
the cursor then on New Game) > three slots with New Game / Load Game, the cursor on Load Game when the card already had the file."""
import os, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from steps import *

STATE, SUB = 0x8007C0A4, 0x8007F708     # the main loop's switch at 0x80038A00..: 0 playing, 2 pause, 3 status screen, 8 a dragon being freed, 11 the fairy who saves, 13 title, 14 story scenes
LEVEL = 0x8007C23C                      # 10 in the Artisans home world
PLAYING, FREEING, FAIRY, TITLE, STORY = 0, 8, 11, 13, 14
os.makedirs(f'{W}/logs/ram', exist_ok=True)

POS = 0x8007D450                        # where Spyro stands: x, y, z
def pos(): return struct.unpack('<3i', ram(POS, 12))
def dump(name):
    with open(f'{W}/logs/ram/{name}.bin', 'wb') as f:
        for a in range(0x80000000, 0x80200000, 0x4000): f.write(ram(a, 0x4000))
def note(tag):
    say(tag, 'state', u32(STATE), 'sub', u32(SUB), 'level', u32(LEVEL)); shot(tag)
def tap(key, wait=150, tag=None):
    press(key, after=wait); note(tag or key.replace('+', '-'))
def playing(frames_needed=200, limit=150):
    """Wait, without touching the pad, until the game stays in state 0."""
    end = time.time() + limit; since = None
    while time.time() < end:
        if u32(STATE) == PLAYING:
            since = since or frame()
            if frame() - since >= frames_needed: return
        else: since = None
        frames(20)
    fail(f'the game did not come back to playing: state {u32(STATE)}')
def card_has_save():
    """True when memory card one holds the game's save file."""
    try: return b'BESCES-01438' in open(f'{W}/saves-test/card1.mcd', 'rb').read(0x2000)
    except OSError: return False
def title(limit=180):
    """From the start of the program: press START until the title answers, then open the three slots of memory card one.
    Returns True when the card had no save file: the game asked to create one, and the cursor then stands on New Game."""
    end = time.time() + limit
    while time.time() < end and u32(STATE) != TITLE: press('START', after=90)
    if u32(STATE) != TITLE: fail('no title')
    fresh = not card_has_save()
    frames(300); note('title')                 # the flyover and the logos of the makers
    tap('START', 200, 'menu'); tap('CROSS', 450, 'card'); tap('CROSS', 450, 'slots')     # both screens read the cards before they answer
    if fresh: tap('CROSS', 450, 'created')     # "Create File" is under the cursor
    return fresh
def level(limit=240):
    """Press CROSS and START in turn until the game plays (the story scenes can be skipped), then wait until it stays so. No pictures on the
    way: while a level loads the game draws none for more than five seconds."""
    end = time.time() + limit; k = 0
    while time.time() < end:
        if u32(STATE) == PLAYING and u32(LEVEL):
            frames(150)
            if u32(STATE) == PLAYING: note('level'); playing(); return
        press(['CROSS', 'START'][k % 2], after=80); k += 1
        if k % 4 == 0: say(f'to-level-{k}', 'state', u32(STATE), 'level', u32(LEVEL))
    fail(f'no level after {k} presses: state {u32(STATE)}')
def new_game():
    if not title(): tap('LEFT', 60, 'new-game')      # with a save file the cursor stands on Load Game
    tap('CROSS', 200, 'new-chosen'); level()
def load_game():
    if title(): fail('the memory card holds no save to load')
    tap('CROSS', 200, 'load-chosen'); level()     # the next CROSS takes the first slot
