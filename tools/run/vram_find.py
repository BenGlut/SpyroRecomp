#!/usr/bin/env python3
"""vram_find.py <WAD.WAD> <vram-*.bin>...: where in WAD.WAD each part of the video memory comes from. The pictures of the video memory are those of
tools/run/tex_study.py (1024x512 words, game data: never committed). Prints positions and sizes only, never bytes. Run with python3 -I.

Every 16 lines and 64 words, a row of 32 words is looked for in the archive. Rows found are grouped by (member of the archive, width of the upload):
the width W is the one for which two lines of one column are 2*W bytes apart."""
import collections, struct, sys

def members(w):
    out = []
    for i in range(0, 0x800, 8):
        o, s = struct.unpack_from('<II', w, i)
        if s: out.append((i // 8, o, s))
    return out

def place(T, w, at):
    """(member, part of the member or -1, offset in it)"""
    for k, o, s in T:
        if o <= at < o + s:
            for i in range(64):
                a, b = struct.unpack_from('<II', w, o + i * 8)
                if not b or a >= s or a + b > s: break
                if o + a <= at < o + a + b: return k, i, at - o - a
            return k, -1, at - o
    return -1, -1, at

def main(wad, shots):
    w = open(wad, 'rb').read(); T = members(w)
    for shot in shots:
        v = open(shot, 'rb').read(); found = {}; blank = lost = 0
        for y in range(0, 512, 16):
            for x in range(0, 1024, 32):
                row = v[(y * 1024 + x) * 2:(y * 1024 + x + 32) * 2]
                if len(set(row[i:i + 2] for i in range(0, 64, 2))) < 6: blank += 1; continue
                at = w.find(row)
                if at < 0: lost += 1; continue
                found[x, y] = at
        groups = collections.defaultdict(list)
        for (x, y), at in found.items():
            W = next(((found[x, y + 16] - at) // 32 for _ in (0,) if (x, y + 16) in found and (found[x, y + 16] - at) % 32 == 0), 0)
            k, i, off = place(T, w, at)
            groups[k, i, W].append((x, y, off))
        print(f'== {shot.rsplit("/", 1)[-1]}: {len(found)} rows found, {lost} not found, {blank} plain')
        for (k, i, W), g in sorted(groups.items(), key=lambda t: -len(t[1])):
            xs = [p[0] for p in g]; ys = [p[1] for p in g]; bases = collections.Counter(off - 2 * ((y) * W + x) for x, y, off in g) if W else collections.Counter()
            if len(g) > 2:
                print(f'   member {k:3d} part {i:2d} width {W:4d}: {len(g):4d} rows, x {min(xs)}-{max(xs) + 31}, y {min(ys)}-{max(ys)}, '
                      f'offsets {min(p[2] for p in g):#x}-{max(p[2] for p in g):#x}', f'starts {[(hex(b & 0xffffffff), n) for b, n in bases.most_common(2)]}' if bases else '')

if __name__ == '__main__':
    if len(sys.argv) < 3: raise SystemExit(__doc__)
    main(sys.argv[1], sys.argv[2:])
