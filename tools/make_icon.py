#!/usr/bin/env python3
"""make_icon.py: the port's own icon (a cut gem with a flame, drawn here; nothing from the game). Writes assets/psxrecomp.svg, .png and .ico,
the names the kit's build looks for. Run with python3 -I from anywhere; standard library only."""
import os, struct, zlib

ASSETS = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets')
S = 512                                                   # the drawing is 512 x 512
BACK = '#171228'
SHAPES = [                                                # (colour, polygon), painted in this order
    # the flame behind the gem
    ('#e8571f', [(256, 40), (300, 108), (330, 92), (356, 164), (388, 196), (376, 262), (136, 262), (124, 196), (168, 140), (176, 184), (206, 152), (214, 100)]),
    ('#f79a27', [(258, 92), (298, 158), (322, 152), (344, 212), (332, 262), (180, 262), (168, 210), (196, 170), (210, 200), (236, 152)]),
    ('#ffd65a', [(256, 160), (288, 208), (302, 262), (210, 262), (224, 212)]),
    # the gem: top table, then its facets
    ('#c9a2ff', [(164, 232), (348, 232), (308, 286), (204, 286)]),
    ('#a878f0', [(164, 232), (204, 286), (88, 286)]),
    ('#8d5ce0', [(348, 232), (424, 286), (308, 286)]),
    ('#9a6ae8', [(204, 286), (308, 286), (256, 468)]),
    ('#7444c8', [(88, 286), (204, 286), (256, 468)]),
    ('#5a31a8', [(308, 286), (424, 286), (256, 468)]),
    ('#efe4ff', [(196, 244), (246, 244), (222, 274)]),
]


def rgb(c): return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))


def inside(poly, x, y):
    hit, j = False, len(poly) - 1
    for i in range(len(poly)):
        (xi, yi), (xj, yj) = poly[i], poly[j]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi:
            hit = not hit
        j = i
    return hit


def corner(x, y, r=96):
    """True inside the rounded square."""
    cx, cy = min(max(x, r), S - r), min(max(y, r), S - r)
    return (x - cx) ** 2 + (y - cy) ** 2 <= r * r


def render(n=3):
    big = []                                              # one row of colours for each of the S * n lines, None = outside
    for j in range(S * n):
        y = (j + 0.5) / n
        row = [rgb(BACK) if corner((i + 0.5) / n, y) else None for i in range(S * n)]
        for colour, poly in SHAPES:
            ys = [p[1] for p in poly]
            if not min(ys) <= y <= max(ys):
                continue
            cuts = sorted((x2 - x1) * (y - y1) / (y2 - y1) + x1
                          for (x1, y1), (x2, y2) in zip(poly, poly[1:] + poly[:1]) if (y1 > y) != (y2 > y))
            c = rgb(colour)
            for a, b in zip(cuts[::2], cuts[1::2]):
                for i in range(max(0, int(a * n + 0.5)), min(S * n, int(b * n + 0.5))):
                    row[i] = c
        big.append(row)
    out = []
    for j in range(S):
        line = []
        for i in range(S):
            seen = [big[j * n + b][i * n + a] for a in range(n) for b in range(n)]
            full = [p for p in seen if p]
            if not full:
                line.append((0, 0, 0, 0)); continue
            line.append(tuple(round(sum(p[k] for p in full) / len(full)) for k in range(3)) + (round(255 * len(full) / len(seen)),))
        out.append(line)
    return out


def shrink(image, size):
    n, out = len(image), []
    for j in range(size):
        line = []
        for i in range(size):
            box = [image[y][x] for y in range(j * n // size, (j + 1) * n // size) for x in range(i * n // size, (i + 1) * n // size)]
            a = sum(p[3] for p in box)
            line.append(tuple(round(sum(p[k] * p[3] for p in box) / a) if a else 0 for k in range(3)) + (round(a / len(box)),))
        out.append(line)
    return out


def png(image):
    n = len(image)
    raw = b''.join(b'\0' + bytes(v for p in line for v in p) for line in image)
    def chunk(kind, data): return struct.pack('>I', len(data)) + kind + data + struct.pack('>I', zlib.crc32(kind + data))
    return b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', n, n, 8, 6, 0, 0, 0)) + chunk(b'IDAT', zlib.compress(raw, 9)) + chunk(b'IEND', b'')


def main():
    full = render()
    with open(os.path.join(ASSETS, 'psxrecomp.png'), 'wb') as f:
        f.write(png(full))
    sizes = (256, 128, 64, 48, 32, 16)
    pictures = [png(shrink(full, s)) for s in sizes]
    head, at = struct.pack('<HHH', 0, 1, len(sizes)), 6 + 16 * len(sizes)
    for s, p in zip(sizes, pictures):
        head += struct.pack('<BBBBHHII', s % 256, s % 256, 0, 0, 1, 32, len(p), at)
        at += len(p)
    with open(os.path.join(ASSETS, 'psxrecomp.ico'), 'wb') as f:
        f.write(head + b''.join(pictures))
    shapes = ''.join(f'<polygon fill="{c}" points="{" ".join(f"{x},{y}" for x, y in p)}"/>' for c, p in SHAPES)
    with open(os.path.join(ASSETS, 'psxrecomp.svg'), 'w', encoding='utf-8') as f:
        f.write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {S} {S}"><rect width="{S}" height="{S}" rx="96" fill="{BACK}"/>{shapes}</svg>\n')
    print('icon written')


if __name__ == '__main__':
    main()
