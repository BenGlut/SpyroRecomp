#!/usr/bin/env python3
"""selftest_dualpass.py: dualpass.py on made-up drawings, without a disc, without the AI. Some seconds. Contains no game data."""
import argparse, multiprocessing, os, struct, subprocess, sys, tempfile, zlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dualpass as d

PAL = tuple([0, 0x001f, 0x03e0, 0x7c00, 0x7fff] + [0x0421 * i for i in range(1, 12)])
BIG = tuple([0] + [(i * 37) & 0x7fff or 1 for i in range(1, 256)])
def ball(n, r, v): return tuple(v if (2 * x + 1 - n) ** 2 + (2 * y + 1 - n) ** 2 < 4 * r * r else 0 for y in range(n) for x in range(n))
def read(source, only, say):
    if not os.path.exists(source): raise ValueError('no such disc')
    a = ball(16, 6, 1); b = tuple((x * 3 + y) % 255 + 1 for y in range(16) for x in range(16)); nib = bytes(a[i] | a[i + 1] << 4 for i in range(0, 256, 2))
    left = [[BIG[7]] * 16] * d.REACH
    arts = [d.Art(16, 16, a, PAL), d.Art(16, 16, b, BIG, [left, None, None, None]), d.Art(16, 16, a, PAL[::-1][:15] + (5,)), d.Art(8, 8, ball(8, 2, 3), BIG, small=True)]
    small = bytes(ball(8, 2, 3)); at = (0, 0, 16, 16)
    return arts, {zlib.crc32(nib): dict(w=4, h=16, data=nib, put={(0, PAL): {at: 0}, (0, arts[2].pal): {at: 2}}, index=(0, {at: 0})),
                  zlib.crc32(bytes(b)): dict(w=8, h=16, data=bytes(b), put={(1, BIG): {at: 1}}, index=None, away={1: b'\1' * 8 + b'\0' * 248}),
                  zlib.crc32(small): dict(w=4, h=8, data=small, put={}, index=(1, {(0, 0, 8, 8): 3}))}
TOOL = d.Tool('Self test', 'selftest_dualpass.py', 3, 'self-texture-replacements', read, few=4)

def test(tmp):
    out = os.path.join(tmp, 'pack'); pics = os.path.join(out, TOOL.images); me = [sys.executable, os.path.abspath(__file__)]
    go = lambda *a: subprocess.run(me + list(a) + ['--jobs', '2'], capture_output=True, text=True); r = go(__file__, '--out', out); assert r.returncode == 0, r.stderr
    _, sheets = read(__file__, None, None); (c4, _), (c8, _), (cs, _) = sheets.items(); names = sorted(os.listdir(pics))
    assert names == sorted(['%08x-index.png' % c4, '%08x-%08x.png' % (c8, d.crc_words(BIG)), '%08x-index.png' % cs]), names
    w, h, c, p = d.read_png(os.path.join(pics, '%08x-index.png' % c4)); assert (w, h, c) == (64, 64, 4)
    red = [p[y * 256:(y + 1) * 256:4] for y in range(64)]; assert set(b''.join(red)) == {0, 1}
    runs = [r.count(1) for r in red if 1 in r]; assert max(abs(a - b) for a, b in zip(runs, runs[1:])) < 9, 'the ball is not round: %s' % runs
    w, h, c, p = d.read_png(os.path.join(pics, '%08x-%08x.png' % (c8, d.crc_words(BIG)))); assert p[3::4] == b'\xff' * 4096, 'a drawing covers the places in away'
    assert d.info(TOOL, out) == (3, 1) and d.is_ours(TOOL, out) and d.untouched(TOOL, out)
    first = {n: open(os.path.join(pics, n), 'rb').read() for n in names}; os.makedirs(os.path.join(out, 'selftest-hd-old')); assert go(__file__, '--out', out).returncode == 0
    assert first == {n: open(os.path.join(pics, n), 'rb').read() for n in names} and sorted(os.listdir(out)) == ['Hashes.ini', TOOL.images, 'status.txt'], os.listdir(out)
    open(os.path.join(pics, 'mine.png'), 'w').close(); assert go(__file__, '--out', out).returncode == 0
    assert any(n.startswith('your-pictures-') for n in os.listdir(out)), 'the player keeps their pictures'
    before = {n: os.stat(os.path.join(pics, n)).st_mtime_ns for n in os.listdir(pics)}; r = go('/no/disc', '--out', out); assert r.returncode and 'no such disc' in r.stderr
    assert before == {n: os.stat(os.path.join(pics, n)).st_mtime_ns for n in os.listdir(pics)}, 'a failed run leaves the pack whole'
    other = os.path.join(tmp, 'other'); os.makedirs(os.path.join(other, TOOL.images)); open(os.path.join(other, TOOL.images, 'x.png'), 'w').close()
    r = go(__file__, '--out', other); assert r.returncode and 'did not make' in r.stderr and os.listdir(os.path.join(other, TOOL.images)) == ['x.png']
    # the AI's half, with a stand-in for its picture: the same picture twice as large must pass, noise must not
    arts, _ = read(__file__, None, None); page = d.pages(arts); assert [n for p in page for n, _, _ in p].count(3) == 0
    src, dst = os.path.join(tmp, 's.png'), os.path.join(tmp, 'd.png'); d.write_page((src, [(arts[n], x, y) for n, x, y in page[0]])); w, h, c, b = d.read_png(src)
    big = bytearray()
    for y in range(h): q = b''.join(b[i:i + 4] * 2 for i in range(y * w * 4, (y + 1) * w * 4, 4)); big += q + q
    d.png(dst, w * 2, h * 2, bytes(big)); got = dict(d.read_page((src, dst, [(n, arts[n], x, y) for n, x, y in page[0]]))); assert set(got) == {0, 1, 2} and all(len(v) == 64 and len(v[0]) == 256 for v in got.values())
    seen = [r[3::4].count(255) for r in got[0]]; assert seen[0] == 0 and seen[32] == max(seen) > 40
    n = os.urandom(1 << 16) * (len(big) >> 16); d.png(dst, w * 2, h * 2, n + bytes(len(big) - len(n))); assert not any(v for _, v in d.read_page((src, dst, [(n, arts[n], x, y) for n, x, y in page[0]])))

def test_textures(tmp):
    """one picture a texture: a drawing with holes in two palettes, each must be what the tool makes of that palette alone"""
    px = ball(16, 6, 1); px = bytes((v and 1 + (n % 16 > 8)) for n, v in enumerate(px)); one, two = (0, 0x1F, 0x3FF), (0, 0x7C00, 0x7FE0); assert d.holes(px, one) == d.holes(px, two) == (0,) and d.holes(px, (1, 2, 3)) == ()
    a = d.texture(16, 16, px, one); b = d.texture(16, 16, px, two); assert a.more == (False, False); view = lambda n: d.read_png(os.path.join(tmp, n))
    alphas = d.texture_1((a, tmp, [('1.png', None, False), ('2.png', two, False)])); d.texture_1((b, tmp, [('3.png', None, False)])); assert view('2.png') == view('3.png') != view('1.png')
    w, h, c, p = view('1.png'); assert (w, h, c) == (64, 64, 4) and set(p[3::4]) == {0, 255} and not any(any(p[i:i + 3]) for i in range(0, len(p), 4) if not p[i + 3])
    assert d.follow(a, two) and d.follow(d.texture(16, 16, bytes(range(16)) * 16, tuple(v * 0x421 for v in range(1, 17))), tuple(v % 5 * 0x842 + 1 for v in range(16))) is None, 'a palette that turns the drawing into another one keeps pass 1'
    rows = [bytes(p[y * 256:(y + 1) * 256]) for y in range(64)]; names = [('4.png', None, False), ('5.png', one, False)]; assert d.texture_2((a, tmp, names, [alphas[0]] * 2, rows, None)) == 2 and view('4.png') == view('5.png') == view('1.png')
    # a palette that no straight line follows: pass 1 stays, unless the art asks for redraw; then each dot has its entry's colour in that palette
    four = tuple(v * 0x421 for v in (4, 12, 20, 28)); odd = (0x1F, 0x7C00, 0x3E0, 0x7FFF); q = bytes(n % 16 // 4 for n in range(256)); c = d.texture(16, 16, q, four); names = [('6.png', None, False), ('7.png', odd, False)]; assert d.follow(c, odd) is None
    al = d.texture_1((c, tmp, names)); _, _, _, p = view('6.png'); rows = [bytes(p[y * 256:(y + 1) * 256]) for y in range(64)]; pass_1 = view('7.png'); os.remove(os.path.join(tmp, '7.png')); assert d.texture_2((c, tmp, names, al, rows, None)) == 1 and not os.path.exists(os.path.join(tmp, '7.png'))
    c = d.texture(16, 16, q, four, redraw=True); near = [bytes(min(v + 5, 255) if k % 4 < 3 else v for k, v in enumerate(r)) for r in rows]; assert d.texture_2((c, tmp, names, al, near, None)) == 2 and view('7.png') == pass_1, 'drawn back to its entries, then coloured'
    same = (four[0], four[1], four[1], four[3]); assert d.told_apart(c, odd) and not d.told_apart(d.texture(16, 16, q, same), odd), 'two entries of one colour cannot be told apart'
    wave = bytes(1 + n % 16 // 4 % 2 for n in range(256)); assert d.texture(16, 16, wave, one).more[1], 'a texture that repeats is wrapped'
    kit = os.path.join(tmp, 'kit'); t = d.Tool('Self test', 'selftest_dualpass.py', 1, 'replacements', None, config='X: 1\n'); os.makedirs(os.path.join(kit, 'replacements')); open(os.path.join(kit, 'replacements', 'texupload-1.png'), 'w').close()
    d.write_ini(t, kit, 2); assert sorted(os.listdir(kit)) == ['config.yaml', 'made.txt', 'replacements'] and d.info(t, kit) == (1, 2) and d.untouched(t, kit)

def test_kinds(tmp):
    """a dot beside a lamp (entry 2, no colour by day) does not take the dark entry 3 that has a colour by day too"""
    px = bytes(2 if n % 8 >= 4 else 1 for n in range(56)) + bytes([3] * 8); pal = (0, 0x7FFF, 0x001F, 0x0421)
    a = d.Art(8, 8, px, pal, follow=1); dots = [bytes((8, 8, 8, 255)) * 32] * 8 + [bytes(d.c16(pal[px[y // 4 * 8 + x // 4]])[:3]) + b'\xff' for y in range(0)]
    rows = dots + [b''.join(bytes((*d.c16(pal[px[y // 4 * 8 + x // 4]])[:3], 255)) for x in range(32)) for y in range(8, 32)]
    assert 3 in d.back(a, rows)[0], 'without kinds the nearest colour wins'
    a.kinds = (0, 1, 2, 3); assert 3 not in d.back(a, rows)[0] + d.back(a, rows)[7], 'a dot took an entry of another kind'
    a.kinds = (0, 1, 2, 1); assert 3 in d.back(a, rows)[0][:12] and 3 not in d.back(a, rows)[0][24:], 'an entry of the same kind may be taken'
    px = bytes(1 if x < 2 else 2 if x < 4 else 3 for y in range(8) for x in range(8)); pal = (0, 0x7FFF, 0x001F, 0) + (0,) * 12; a = d.Art(8, 8, px, pal, follow=16); a.kinds = (0, 1, 2, 0) + (0,) * 12
    rows = [bytes((255, 8, 8, 255)) * 32] * 32; assert {v for r in d.back(a, rows) for v in r[20:]} == {3}, 'a lamp that spreads over texels that are empty for every skin gives them a colour'

def test_follow(tmp):
    """one index picture for every palette: two parts, left and right, each with its own palette"""
    disc = ball(16, 6, 1); px = tuple((16 if n % 16 > 7 else 0) + (v and 1 + (n // 16 > 7)) for n, v in enumerate(disc)); pal = (0, 0x1F, 0x3E0, 0x7FFF) + (0,) * 12 + (0, 0x7C00, 0x3FF, 0x421) + (0,) * 12
    a = d.Art(16, 16, px, pal, follow=16); rows = d.plain(a); assert isinstance(rows, d.Kept)
    own = lambda rows: all(v >> 4 == px[(y // 4) * 16 + x // 4] >> 4 for y, r in enumerate(rows) for x, v in enumerate(r)); assert own(rows.rows()) and {v for r in rows.rows() for v in r} == {0, 1, 2, 16, 17, 18}
    big = d.dyed(rows.rows(), pal); near = [bytes(min(v + 5, 255) if k % 4 < 3 else v for k, v in enumerate(r)) for r in big]; assert d.back(a, near) == rows.rows(), 'a small change of colour keeps the entry'
    data = bytes((px[i] & 15) | (px[i + 1] & 15) << 4 for i in range(0, 256, 2)); f = os.path.join(tmp, 'car.png'); assert d.write_sheet((f, 4, 16, data, 0, None, [((0, 0, 16, 16), rows)], None)) == 1
    w, h, c, p = d.read_png(f); assert (w, h) == (64, 64) and p[::4] == b''.join(bytes(v & 15 for v in r) for r in rows.rows())
    over = d.plain(d.Art(4, 4, (3,) * 16, pal, follow=16)); index = 0, {(0, 0, 16, 16): 0}, {(8, 4, 4, 4): 1}
    for i, want in (index[:2], 0), (index, 3): d.write_sheet(d.sheet_job(tmp, 2, dict(w=4, h=16, data=data), 0, None, d.laid(i, [rows, over]))); assert d.read_png(os.path.join(tmp, '00000002-index.png'))[3][(18 * 64 + 34) * 4] == (want or p[(18 * 64 + 34) * 4]), 'a drawing laid over the large one shows'
    d.write_sheet(d.sheet_job(tmp, 2, dict(w=4, h=16, data=data), 0, None, d.laid((0, {**index[1], **index[2]}), [rows, over]))); assert d.read_png(os.path.join(tmp, '00000002-index.png'))[3] == p, 'without it the large one covers'
    one = d.Art(8, 8, ball(8, 3, 1), (0, 0x1F, 0x1F), follow=1); assert {v for r in d.plain(one).rows() for v in r} == {0, 1}, 'an entry that the drawing does not use is not taken'
    # the whole second half, with a stand-in for the AI: the index picture is written again from its picture
    keep = d.cards, d.try_card, d.ask_ai; new = os.path.join(tmp, 'new'); work = os.path.join(tmp, 'work'); os.makedirs(new); os.makedirs(work)
    def ai(exe, card, src, dst, say, state):
        for n in os.listdir(src): w, h, c, b = d.read_png(os.path.join(src, n)); d.png(os.path.join(dst, n), w * 2, h * 2, b''.join(q * 2 for q in (b''.join(b[i:i + 4] * 2 for i in range(y * w * 4, (y + 1) * w * 4, 4)) for y in range(h))))
        return 0, ''
    d.cards, d.try_card, d.ask_ai = lambda *_: [(0, 'none')], lambda *_: None, ai
    try:
        crc = zlib.crc32(data); sheets = {crc: dict(w=4, h=16, data=data, put={}, index=(0, {(0, 0, 16, 16): 0}))}; say = d.Report(False)
        with multiprocessing.Pool(1) as pool: rows = d.pack_1([a], sheets, new, say, pool, 0, .1); f = os.path.join(new, '%08x-index.png' % crc); os.remove(f); n, bad, err, _ = d.pack_2(TOOL, None, [a], sheets, rows, new, say, work, pool, .1, .2, .3)
        assert (n, bad, err, os.listdir(new)) == (1, 0, None, [os.path.basename(f)]) and set(d.read_png(f)[3][::4]) == {0, 1, 2}
    finally: d.cards, d.try_card, d.ask_ai = keep

def test_direct(tmp):
    """a picture of 16 bits a dot: cut into drawings of 256 colours at most, and no joint shows"""
    w, h = 100, 70; few = [0x8000 | 0x7FFF * ((x - 50) ** 2 + (y - 35) ** 2 < 900) for y in range(h) for x in range(w)]; arts = []; put = d.direct(w, h, few, arts)
    assert sorted(put) == [(0, 0, 64, 64), (0, 64, 64, 6), (64, 0, 36, 64), (64, 64, 36, 6)]
    data = struct.pack('<%dH' % len(few), *few); f = os.path.join(tmp, 'direct.png'); d.write_sheet(d.sheet_job(tmp, 1, dict(w=w, h=h, data=data), 2, None, [(k, d.dyed(d.plain(arts[n]), arts[n].pal)) for k, n in put.items()]))
    pal = tuple(sorted(set(few))); one = d.Art(w, h, bytes(pal.index(c) for c in few), pal); W, H, c, b = d.read_png(os.path.join(tmp, '00000001-00000000.png'))
    assert (W, H, c) == (w * 4, h * 4, 4) and b == b''.join(d.dyed(d.plain(one), pal)), 'a joint shows'
    many = [(x * 31 // w) | (y * 31 // h) << 5 | (x * y % 32) << 10 or 0x8000 for y in range(h) for x in range(w)]; arts = []; put = d.direct(w, h, many, arts)
    assert all(len(a.pal) <= 256 for a in arts) and len(arts) > 4 and sum(k[2] * k[3] for k in put) == w * h
    assert all(arts[n].pal[arts[n].px[r * k[2] + q]] == many[(k[1] + r) * w + k[0] + q] for k, n in put.items() for r in range(k[3]) for q in range(k[2]))

def test_resume(tmp):
    """a run that is stopped during the AI: the next one asks only for the pages that are missing, and gives the same pictures"""
    import copy
    pal = (0, 0x1F, 0x3E0, 0x7FFF); arts = [d.Art(256, 256, bytes((x // (5 + k) + y // 7) % 4 for y in range(256) for x in range(256)), pal) for k in range(3)]; asked = []; got = []
    def ai(exe, card, src, dst, say, state):
        names = sorted(os.listdir(src)); asked.append(len(names))
        for i, n in enumerate(names):
            w, h, c, b = d.read_png(os.path.join(src, n)); f = os.path.join(dst, n)
            d.png(f, w * 2, h * 2, b''.join(q * 2 for q in (b''.join(b[j:j + 4] * 2 for j in range(y * w * 4, (y + 1) * w * 4, 4)) for y in range(h))))
            if cut and i == 1: os.truncate(f, os.path.getsize(f) // 2); raise KeyboardInterrupt      # one page finished, one half written
        return 0, ''
    tool = copy.copy(TOOL); tool.blend = lambda arts, hd, *_: got.append(hd); keep = d.cards, d.try_card, d.ask_ai; d.cards, d.try_card, d.ask_ai = lambda *_: [(0, 'none')], lambda *_: None, ai; say = d.Report(False)
    try:
        with multiprocessing.Pool(3) as pool:
            for turn, cut in enumerate((True, False, False)):
                new, work = (os.path.join(tmp, '%s-%d' % (s, turn)) for s in ('new', 'work')); os.makedirs(new); os.makedirs(work)
                try: d.pack_2(tool, None, arts, {}, [None] * 3, new, say, work, pool, .1, .2, .3)
                except KeyboardInterrupt: assert cut
                assert os.path.isdir(os.path.join(tmp, 'tools', 'unfinished')) == cut, 'the pages stay only while the pack is unfinished'
    finally: d.cards, d.try_card, d.ask_ai = keep
    assert asked == [3, 2, 3] and len(got) == 2 and got[0] == got[1] and all(got[0].values()), asked

def test_thin(tmp):
    """a slanting stroke, three dots wide, whose light line fades along its way: whole with thin=True, cut without it"""
    n = 12; pal = (0,) + tuple(v * 0x421 for v in (8, 9, 14, 17, 20, 23, 26, 29)); px = [0] * (n * n)      # 1, 2: the sides, near each other; 3 to 8: the line, no two near
    for k in range(6): y, x = 8 - k, 3 + k; px[y * n + x] = 3 + k; px[y * n + x - 1] = 1 + k % 2; px[(y + 1) * n + x] = 2 - k % 2
    def pieces(rows):                                 # of the line, in the picture x4: dots that touch by a side
        left = {(x, y) for y, r in enumerate(rows) for x, v in enumerate(r) if v > 2}; count = 0
        while left:
            todo = [left.pop()]; count += 1
            while todo:
                x, y = todo.pop()
                for q in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                    if q in left: left.remove(q); todo.append(q)
        return count
    a = d.Art(n, n, tuple(px), pal); assert not a.thin and not TOOL.thin and pieces(d.plain(a)) >= 6, 'off unless the game asks'
    a.thin = True; kept = d.plain(a); assert pieces(kept) == 1; back = d.Art(n, n, tuple(v for y in range(n) for v in px[y * n:(y + 1) * n][::-1]), pal); back.thin = True; assert pieces(d.plain(back)) == 1, 'the other way too'
    for b in (d.Art(16, 16, ball(16, 6, 1), PAL), d.Art(16, 16, tuple((x * 3 + y) % 255 + 1 for y in range(16) for x in range(16)), BIG), d.Art(16, 16, tuple((x + y) % 2 + 1 for y in range(16) for x in range(16)), PAL)):
        r = d.plain(b); b.thin = True; assert d.plain(b) == r, 'a drawing without such a line stays the same'
    # the choice of the game's tool reaches its pictures
    data = bytes(px); sheet = {7: dict(w=n // 2, h=n, data=data, put={}, index=(1, {(0, 0, n, n): 0}))}; ask = argparse.Namespace(ai=None, launcher=False, source='', only=None); seen = []
    for on in (False, True):
        t = d.Tool('Self test', 'selftest_dualpass.py', 1, 'x', lambda *_: ([d.Art(n, n, tuple(px), pal)], sheet), thin=on); w = os.path.join(tmp, 'thin%d' % on); os.makedirs(w)
        with multiprocessing.Pool(1) as pool: assert d.build(t, ask, d.Report(False), w, pool)[0] == 1
        W, _, _, b = d.read_png(os.path.join(w, 'new', '00000007-index.png')); seen.append(pieces([b[y * W * 4:(y + 1) * W * 4:4] for y in range(n * 4)]))
    assert seen[0] >= 6 and seen[1] == 1, seen

if __name__ == '__main__':
    if len(sys.argv) > 1: d.run(TOOL)
    else:
        with tempfile.TemporaryDirectory() as t: test(t); test_textures(t); test_kinds(t); test_follow(t); test_direct(t); test_thin(t)
        with tempfile.TemporaryDirectory() as t: test_resume(t)
        print('dualpass.py: OK')
