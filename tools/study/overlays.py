#!/usr/bin/env python3
"""overlays.py <WAD.WAD> <out aot/overlays.json>: the list of code pieces the game loads later, for psxrecomp's ahead-of-time pipeline.
Writes positions, sizes, load addresses and SHA-256 sums only, never bytes of the game. Run with python3 -I.

WAD.WAD starts with 0x800 bytes of (byte offset, byte size) pairs. Code is in the whole members listed below; the other members are data.
Load addresses, from the program itself: its zeroed memory ends at 0x80081428, where members 2 and 93 go (their entries are the targets of the four
`jal` out of the program: 0x8008159C and 0x80083E54 in member 2, 0x80081458 and 0x800829E8 in member 93). The 35 level members go to 0x800813DC:
thousands of their own pointers then fall on the start of a function (four times more than with any other address)."""
import hashlib, json, struct, sys

LEVELS = {'load': 0x800813DC, 'members': range(21, 90, 2)}
SPECIAL = {2: ['0x8008159c', '0x80083e54'], 93: ['0x80081458', '0x800829e8']}      # load 0x80081428
SHA1 = '52bba2f6a7eec6ac7dc4d08de13a01b0bbce30b6'                                  # data track of SCES-01438


def main(wad_path, out):
    wad = open(wad_path, 'rb').read()
    table = [struct.unpack_from('<II', wad, i) for i in range(0, 0x800, 8)]
    extents, seen = [], set()
    for member, load, entries in [(m, 0x80081428, e) for m, e in sorted(SPECIAL.items())] + [(m, LEVELS['load'], []) for m in LEVELS['members']]:
        offset, size = table[member]
        body = wad[offset:offset + size]
        if not size or body.count(struct.pack('<I', 0x03E00008)) < 1:
            raise SystemExit(f'member {member} holds no code')
        seen.add((load, hashlib.sha256(body).hexdigest()))
        # the pipeline names an extent by file, address and size: the address is the place in WAD.WAD, or two levels of one size share a name
        item = dict(file='WAD.WAD', base='0x0', address=hex(offset), size=hex(size), load_addr=hex(load), sha256=hashlib.sha256(body).hexdigest())
        if entries:
            item['entries'] = entries
        extents.append(item)
    profile = dict(
        schema='psxrecomp AOT methods v1', game_id='SCES-01438', disc_hashes={'sha1': SHA1},
        static_output='generated/overlays_static.c',
        generic_exclude_files=[
            dict(files=['WAD.WAD'], reason='its code members are declared below, with their load addresses'),
            dict(files=['S0/CRASH.EXE', 'S0/WARP.BIN', 'S0/S000000D.NSD', 'S0/S000000D.NSF', 'S0/S000003C.NSD', 'S0/S000003C.NSF'],
                 reason='the Crash Bandicoot: Warped demo on the disc, a separate program the game can launch'),
        ],
        images=[dict(method='fixed_address_extents', allow_missing=True, extents=extents)],
        expected_records=len(seen), strict_bounds=True)
    with open(out, 'w', encoding='utf-8') as f:
        json.dump(profile, f, indent=1)
        f.write('\n')
    print(f'{len(extents)} extents, {len(seen)} different images -> {out}')


if __name__ == '__main__':
    main(*sys.argv[1:3])
