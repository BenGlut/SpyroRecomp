"""spyro.py: what the routes of this game share. from spyro import *   (connects to the running game, port 4377).
The way through the menus: title (START) > "Start game" (CROSS) > memory card one (CROSS) > on a card without a save file "Create File" (CROSS,
the cursor then on New Game) > three slots with New Game / Load Game, the cursor on Load Game when the card already had the file."""
import math, os, random, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from steps import *
import dbg

STATE, SUB = 0x8007C0A4, 0x8007F708     # the main loop's switch at 0x80038A00..: 0 playing, 2 pause, 3 status screen, 8 a dragon being freed, 11 the fairy who saves, 13 title, 14 story scenes
LEVEL = 0x8007C23C                      # 10 in the Artisans home world
PLAYING, FREEING, FAIRY, TITLE, STORY = 0, 8, 11, 13, 14
os.makedirs(f'{W}/logs/ram', exist_ok=True)

POS = 0x8007D450                        # where Spyro stands: x, y, z
def pos(): return struct.unpack('<3i', ram(POS, 12))
def objects():
    """The level's objects: (number, class, x, y, z). The list starts at the pointer at 0x8007C0FC, 0x58 bytes each, 0xFF ends it."""
    base = u32(0x8007C0FC); out = []
    d = ram(base, 0x4000) + ram(base + 0x4000, 0x4000)
    for k in range(len(d) // 0x58):
        o = k * 0x58
        if d[o + 0x48] == 0xFF: break
        out.append((k, struct.unpack_from('<H', d, o + 0x36)[0], *struct.unpack_from('<3i', d, o + 0x0C)))
    return out
def state(op, slot):
    """Save or load a save state (a working tool of the pilot, not something a player does)."""
    r = call('savestate', slot=slot, op=op)
    if not r.get('ok'): fail(f'state {op} {slot}: {r}')
    if dbg.STEPPED: call('step', frames=2, wait=True)      # a state is written or read at a VBlank; not part of a trace
    end = time.time() + 20
    while call('savestate_status').get('pending'):
        if time.time() > end: fail(f'state {op} {slot} never happened')
        time.sleep(0.02)
    if not call('savestate_status').get('last_ok'): fail(f'state {op} {slot} failed')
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
CARD = os.environ.get('CARD') or f'{W}/saves-test/card1.mcd'     # memory card one of the running game
def card_has_save():
    """True when memory card one holds the game's save file."""
    try: return b'BESCES-01438' in open(CARD, 'rb').read(0x2000)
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
MOVES = [('UP', 80, 6), ('UP+CROSS', 30, 5), ('LEFT', 30, 3), ('RIGHT', 30, 3), ('UP+SQUARE', 80, 3), ('CIRCLE', 10, 2), ('DOWN', 50, 3),
         ('UP+LEFT', 40, 2), ('UP+RIGHT', 40, 2), ('L2', 40, 1), ('R2', 40, 1), ('CROSS', 10, 1), ('', 100, 1)]
PORTAL = [(86000, 48800), (92000, 50700), (101000, 53000), (106000, 54500)]     # the way from the start into Stone Hill
NEXT = 0x8007C188                       # the level number that the loading copies to LEVEL (0x8001921c)
def through_portal(target=None):
    """From the start of the Artisans home world, through Stone Hill's arch, until Spyro plays in the level. With [target], that level's number is
    written where the game keeps the destination while it loads (a working trick, not something a player does)."""
    global frames
    real = frames; want = target; home = u32(LEVEL)                  # both now: the arch can take him before the walk ends
    def poked(n):
        """the same steps, a few at a time, writing the destination while the game is not playing"""
        while n > 0:
            real(min(n, 4)); n -= 4
            if want and u32(STATE) != PLAYING and u32(LEVEL) != want: call('write_ram', addr=hex(NEXT), val=hex(want))
    frames = poked
    try:
        for x, y in PORTAL[:3]:
            if u32(LEVEL) != home: break
            camera['yaw'] = None; say('toward', (x, y), 'reached', walk_to(x, y), 'at', pos())
        for turn in range(8):            # into the arch: walk past it (a stuck walk jumps), back off and again
            if u32(LEVEL) != home or u32(STATE) != PLAYING: break
            for x, y, near in ((112000, 56300, 300), (*PORTAL[2], 900)):
                camera['yaw'] = None; say('toward', (x, y), 'reached', walk_to(x, y, near=near, limit=25), 'at', pos(), 'state', u32(STATE))
                if u32(LEVEL) != home or u32(STATE) != PLAYING: break
        end = time.time() + 120
        while time.time() < end and u32(LEVEL) == home: frames(20)
        if u32(LEVEL) == home: fail(f'the portal was not entered: state {u32(STATE)} at {pos()}')
        want = None; level(); say('asked for', target or 11, 'in level', u32(LEVEL))
        if target and u32(LEVEL) != target: fail('another level than the one asked for')
    finally: frames = real
DIRS = ['UP', 'UP+LEFT', 'LEFT', 'DOWN+LEFT', 'DOWN', 'DOWN+RIGHT', 'RIGHT', 'UP+RIGHT']      # 45 degrees apart, as seen by the camera
camera = {'yaw': None, 'sign': 1}
def wrap(a): return (a + math.pi) % (2 * math.pi) - math.pi
def step(keys, n):
    """Hold the direction, give the heading Spyro ran (None when he did not move)."""
    x, y, _ = pos(); put(1, keys); frames(n); put(1); x1, y1, _ = pos()
    return math.atan2(y1 - y, x1 - x) if math.hypot(x1 - x, y1 - y) > 60 else None
def walk_to(tx, ty, near=900, limit=90):
    """Run toward (tx, ty) until near it, the level changes or a dragon is freed. The pad's directions are the camera's: its heading is taken
    again from every step. A jump when stuck, then another way round."""
    end = time.time() + limit; level_now = u32(LEVEL); stuck = k = 0
    while time.time() < end:
        if u32(STATE) in (FREEING, FAIRY) or u32(LEVEL) != level_now: return True
        if u32(STATE) != PLAYING: frames(50); continue
        x, y, _ = pos()
        if math.hypot(tx - x, ty - y) < near: return True
        if camera['yaw'] is None:
            up = step('UP', 14); left = step('LEFT', 14)
            if up is None: press(random.choice(['DOWN', 'LEFT', 'RIGHT']), hold=30, after=20); continue
            camera['yaw'] = up
            if left is not None: camera['sign'] = 1 if wrap(left - up) > 0 else -1; camera['yaw'] = wrap(left - camera['sign'] * math.pi / 2)
            continue
        i = round(wrap(math.atan2(ty - y, tx - x) - camera['yaw']) * camera['sign'] / (math.pi / 4)) % 8
        heading = step(DIRS[i], 12); k += 1
        if k % 25 == 0: say('walking', pos(), 'to', (tx, ty))
        if heading is None:
            stuck += 1
            if stuck % 3: press('CROSS+' + DIRS[i], hold=25, after=10)
            else: press(DIRS[(i + random.choice([2, 6])) % 8], hold=60, after=10); camera['yaw'] = None
        else: stuck = 0; camera['yaw'] = wrap(heading - camera['sign'] * i * math.pi / 4)
    return False

def enter_level(limit=480):
    """From the home world into a level: toward Stone Hill's portal, then random moves until the level changes (another portal is possible)."""
    home = u32(LEVEL)
    for x, y in PORTAL:
        if u32(LEVEL) != home: break
        camera['yaw'] = None; say('toward', (x, y), 'reached', walk_to(x, y), 'at', pos())
    end = time.time() + limit
    while time.time() < end and u32(LEVEL) == home:
        if u32(STATE) == FAIRY: frames(100); press('DOWN', after=20); press('DOWN', after=20); press('CROSS', after=150); continue
        if u32(STATE) != PLAYING: frames(100); continue
        keys, long, _ = random.choices(MOVES, [m[2] for m in MOVES])[0]; put(1, keys); frames(int(long * random.uniform(.6, 1.6))); put(1); frames(5)
