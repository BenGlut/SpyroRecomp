"""spyro_textures.py: the level textures of Spyro the Dragon (Europe, SCES-01438), read from the player's own disc. Python 3, standard library only.

WAD.WAD begins with 0x800 bytes of (byte offset, byte size) pairs; a level's data member (22, 24, ... 90) begins the same way for its own parts.
Part 0 starts with the level's textures as they go to video memory: 512 words from x = 512, 512 lines, uploaded as two halves of 256 lines.
Part 1 starts with the table of the ground's textures: the size of the table, their number, then 23 records of 8 bytes for each:
(u v clut) (u1 v1 page flags), the two upper corners of a square of 16 or 32 texels, of 4 or of 8 bits as the page says (most records are
8 bits: the ground near the player). A palette of 4 bits is one of 16 rows of the video memory: the same square as it fades into the
distance. Other faces of the level carry the console's usual four corners: (u v clut) (u v page)
(u v) (u v)."""
import os, re, struct
from xxh3 import xxh3

class Disc:
    """the files of a disc image: a .cue, a raw .bin (2352 bytes a sector) or a 2048-byte image"""
    def __init__(self, path):
        if path.lower().endswith('.cue'):
            with open(path, encoding='utf-8', errors='replace') as f: name = re.search(r'^\s*FILE\s+"?(.+?)"?\s+BINARY', f.read(), re.M | re.I)
            if not name: raise ValueError('no data file in ' + path)
            path = os.path.join(os.path.dirname(os.path.abspath(path)), name[1])
        self.f = open(path, 'rb'); head = self.f.read(16)
        self.size, self.skip = (2352, 24 if head[15:16] == b'\x02' else 16) if head[:12] == b'\x00' + b'\xff' * 10 + b'\x00' else (2048, 0)
        top = self.sector(16)
        if top[1:6] != b'CD001': raise ValueError('not a disc image this tool can read: ' + path)
        self.files = {}; self.walk(struct.unpack_from('<I', top, 158)[0], struct.unpack_from('<I', top, 166)[0], '', 0)
    def sector(self, n):
        self.f.seek(n * self.size + self.skip); return self.f.read(2048)
    def walk(self, lba, size, folder, depth):
        for n in range((size + 2047) // 2048):
            s = self.sector(lba + n); o = 0
            while o + 33 < len(s) and s[o]:
                length, flags = s[o + 32], s[o + 25]; name = s[o + 33:o + 33 + length]
                at, big = struct.unpack_from('<I', s, o + 2)[0], struct.unpack_from('<I', s, o + 10)[0]
                if name not in (b'\x00', b'\x01'):
                    path = folder + name.decode('ascii', 'replace').split(';')[0]
                    if flags & 2:
                        if depth < 8: self.walk(at, big, path + '/', depth + 1)
                    else: self.files[path] = at, big
                o += s[o]
    def read(self, path):
        lba, size = self.files[path]
        return b''.join(self.sector(lba + n) for n in range((size + 2047) // 2048))[:size]

LEVELS = range(22, 92, 2)           # the level data members of WAD.WAD
TITLE = 3                           # the title screen's flight: built like a level, with one upload only, the upper one
HALF = 0x40000                      # one upload: 512 x 256 words

def part(member, i):
    offset, size = struct.unpack_from('<II', member, i * 8); return member[offset:offset + size]

def records(member):
    """-> [(x, y, w, h, clut, bits)] of a level data member: x in texels of the uploaded 512 words (4 or 8 bits, as the record's page says),
    y in lines (0..511)"""
    table = part(member, 1); size, n = struct.unpack_from('<II', table, 0)
    if size != 8 + n * 184: raise ValueError('the texture table of this level is not the expected one')
    out = []
    for i in range(n * 23):
        u0, v0, clut, u1, v1, page, flags = struct.unpack_from('<BBHBBBB', table, 8 + i * 8)
        bits = 8 if page & 0x80 else 4; per = 16 // bits        # texels in a word
        x, y, w = (page & 15) * 64 * per - 512 * per + u0, (256 if page & 16 else 0) + v0, u1 - u0 + 1
        if x >= 0 and w in (16, 32): out.append((x, y, w, w, clut, bits))
    seen = set()
    for k in range(0, len(member) - 11, 2):
        u0, v0, clut, u1, v1, page, u2, v2, u3, v3 = struct.unpack_from('<BBHBBHBBBB', member, k)
        if page >= 0x40 or page & 15 < 8 or clut >= 0x8000: continue
        a, b, e, f = min(u0, u1, u2, u3), min(v0, v1, v2, v3), max(u0, u1, u2, u3), max(v0, v1, v2, v3)
        if e - a not in (15, 31, 63) or f - b not in (15, 31, 63) or {u0, u1, u2, u3} != {a, e} or {v0, v1, v2, v3} != {b, f}: continue
        if len({(u0, v0), (u1, v1), (u2, v2), (u3, v3)}) != 4: continue
        seen.add(((page & 15) * 256 - 2048 + a, (256 if page & 16 else 0) + b, e - a + 1, f - b + 1, clut, 4))
    return out + sorted(seen)

def textures(member, halves=2):
    """-> (the 512 KB of video memory, [hash of each upload: the upper half, the lower half], {(x, y, w, h, bits): [palette, ...]})
    A palette is 32 bytes (4 bits) or 512 (8 bits). With 4 bits the 16 rows from a row that divides by 16 are the fog's fades of one palette,
    the first one in full colour; a palette of 256 colours stands alone."""
    image = part(member, 0)[:halves * HALF]
    if len(image) != halves * HALF: raise ValueError('a level without its textures')
    hashes = ['%016X' % xxh3(image[k * HALF:(k + 1) * HALF]) for k in range(halves)]; image += bytes(2 * HALF - len(image)); out = {}
    for x, y, w, h, clut, bits in records(member):
        cx, cy, n = (clut & 63) * 16 - 512, clut >> 6, 1 << bits
        if cx < 0 or cx + n > 512 or x + w > 8192 // bits or y // 256 != (y + h - 1) // 256 or y // 256 >= halves: continue
        rows = out.setdefault((x, y, w, h, bits), {})
        for f in range(16 if bits == 4 and cy % 16 == 0 else 1):
            pal = image[((cy + f) * 512 + cx) * 2:((cy + f) * 512 + cx + n) * 2]
            if any(pal): rows.setdefault(bytes(pal), None)
    return image, hashes, {k: list(v) for k, v in out.items() if v}

def pixels(image, x, y, w, h, bits=4):
    """the colour numbers of a rectangle of 4 or 8 bit texels, one byte each"""
    out = bytearray()
    for row in range(y, y + h):
        if bits == 8: out += image[row * 1024 + x:row * 1024 + x + w]; continue
        b = image[row * 1024 + x // 2:row * 1024 + (x + w + 1) // 2]
        r = bytearray(len(b) * 2); r[0::2] = bytes(v & 15 for v in b); r[1::2] = bytes(v >> 4 for v in b)
        out += r[x & 1:(x & 1) + w]
    return bytes(out)
