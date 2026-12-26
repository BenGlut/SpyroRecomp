#!/usr/bin/env python3
"""tint.py <pack> <out>: a copy of an HD pack whose every picture is magenta where it draws, to see on screen which surfaces the pack serves
(HD_PACK=<out> tools/run/run.sh ... hd_look.py). A study: the copy is game data, never committed."""
import os, shutil, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets'))
import dualpass as d

pack, out = sys.argv[1:3]; os.makedirs(f'{out}/replacements', exist_ok=True); shutil.copy(f'{pack}/config.yaml', out)
for name in os.listdir(f'{pack}/replacements'):
    w, h, c, p = d.read_png(f'{pack}/replacements/{name}'); rgba = bytearray(p); rgba[0::4] = b'\xff' * (w * h); rgba[1::4] = bytes(w * h); rgba[2::4] = b'\xff' * (w * h)
    d.png(f'{out}/replacements/{name}', w, h, bytes(rgba))
