#!/usr/bin/env python3
"""spyro_hdpack.py - make an HD texture pack for Spyro the Dragon (PS1, Europe) from your own disc. Python 3, standard library only.

  spyro_hdpack.py <disc.cue | disc.bin> --out <pack dir> [--ai [<Real-ESRGAN dir>]] [--gpu N] [--jobs N] [--levels 22,24]

The level textures are made 4 times larger. Keep the pack on your machine: it is made from the game's artwork. This tool contains no game
data. The two passes are explained in dualpass.py; pass 2 (--ai) needs a graphics card, pass 1 alone works without one."""
import os, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import spyro_textures as t
import dualpass as d

VERSION = 2      # raise it when the pictures or the pack's settings change: the launcher then makes the pack again
# Read by the engine in the pack's folder. Its own default, 0, forgets a whole upload as soon as the game rewrites a part of it.
CONFIG = 'MaxVRAMWriteSplits: 1024\n'

def read(source, only, say):
    """one drawing for each square of a level's texture tables (two when its palettes do not have their holes at the same places), one picture
    for each of its palettes: the faded ones are the same drawing"""
    disc = t.Disc(source)
    if 'WAD.WAD' not in disc.files: raise ValueError('no WAD.WAD on this disc: is this Spyro the Dragon?')
    wad = disc.read('WAD.WAD'); table = [struct.unpack_from('<II', wad, i) for i in range(0, 0x800, 8)]
    levels = [int(v) for v in only.split(',')] if only else list(t.LEVELS); arts = []; names = []; taken = set()
    for number, m in enumerate(levels):
        say(.1 + .02 * number / len(levels), 'Reading the disc: %d of %d levels' % (number, len(levels)))
        offset, size = table[m]
        if not size: continue
        image, hashes, found = t.textures(wad[offset:offset + size])
        for (x, y, w, h, bits), palettes in sorted(found.items()):
            half = y // 256; index = t.pixels(image, x, y, w, h, bits); groups = {}; n = 1 << bits
            for raw in palettes:
                # The engine hashes the colour numbers' range that a draw uses; a name with the whole range covers every draw.
                name = 'texupload-P%d-%s-%016X-512x256-%d-%d-%dx%d-P0-%d.png' % (bits, hashes[half], t.xxh3(raw), x, y - half * 256, w, h, n - 1)
                if name in taken: continue
                taken.add(name); pal = struct.unpack('<%dH' % n, raw); groups.setdefault(d.holes(index, pal), []).append((name, pal))
            for group in groups.values():
                # bit 15 of a colour: the console draws it see-through when the face asks for it
                for name, pal in group: names.append((name, len(arts), pal, any(pal[i] & 0x8000 for i in set(index))))
                arts.append(d.texture(w, h, index, group[0][1]))
    return arts, names

if __name__ == '__main__':
    d.run(d.Tool('Spyro the Dragon', 'spyro_hdpack.py', VERSION, 'replacements', read, __doc__,
                 only=('--levels', 'level data members of WAD.WAD, for a test: 22,24'), few=1000, config=CONFIG))
