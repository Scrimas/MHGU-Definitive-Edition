"""hagi_em021_01.py : Emerald Congalala carve tables from 4U for the em021_01 arc (manifest fields 46-50 =
enemy\\hagi\\hagi_s0..s4_em021_01, tools/build_em021_01_arc.py). Format and 4U tables: tools/hagi4u.py.

  hagi_em021_01.py       print the tables

4U em 18 is High and G rank (low null, C, 2026-12-05): carve point 0 = body, two shiny drop sets (dung + bones, dung +
mushrooms). Layout = GU em021_00's own s2 / s4 (C): body = table 0, shiny sets at header bytes 14 / 15 / 16; the third
set (dung + ores) is GU's own (4U Congalala has two sets, C: 4U em 17 sets 0 / 1 = GU's bytes 14 / 15 with GU's
retuned chances): kept as GU's, no Congalala material in it. s0 / s1 / s3 = GU's filler (its quests are High and G
rank); items via tools/items_em021_01.py.
"""
import os, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))     # core tools
sys.path.insert(0, HERE)
import hagi4u, items_em021_01

EM_4U = 18
GU_ARC = '/nativeNX/arc/enemy/em021_00.arc'
SHINY = (14, 15, 16)                     # header bytes of GU Congalala's three shiny sets


def gu_tables():
    """{(rank, header byte): [(count, chance, GU item)]} of GU em021_00's own s2 / s4"""
    import paths
    sys.path.insert(0, paths.GU_PY)
    import arcpack
    from romfs import RomFS
    files = {p.split(chr(92))[-1]: d for p, t, d in arcpack.read(RomFS(paths.GU_ROMFS).read(GU_ARC))[1] if 'hagi' in p}
    out = {}
    for rank, s in (('high', 2), ('g', 4)):
        d = files['hagi_s%d_em021_00' % s]
        assert d[6:26] == bytes([0xff] * 8 + list(d[14:17]) + [0xff] * 9), (s, d[6:26].hex())
        v = struct.unpack_from('<%dH' % (2 * hagi4u.ENTRIES), d, 26)
        ents = list(zip(v[0::2], v[1::2]))
        for byte in SHINY:
            k, rows = d[byte], []
            while ents[k][0] != 0xFFFF:
                rows.append((ents[k][0] >> 8, ents[k][0] & 0xFF, ents[k][1]))
                k += 1
            out[rank, byte] = rows
    return out


def files():
    """{manifest field: data} for fields 46..50 (hagi s0..s4)"""
    exe = hagi4u.exe()
    gu_item = items_em021_01.materials().gu_item
    recs = {'body': hagi4u.carve_record_4u(exe, EM_4U, 0), 'shiny0': hagi4u.shiny_record_4u(exe, EM_4U, 0),
            'shiny1': hagi4u.shiny_record_4u(exe, EM_4U, 1)}
    t = {}
    for kind, rec in recs.items():
        low, high, g, _ = hagi4u.record_4u(exe, rec)
        assert low == 0 and high and g, kind
        for rank, p in (('high', high), ('g', g)):
            rows = [(n, c, gu_item(item)) for n, c, item in hagi4u.table_4u(exe, p)]
            assert all(r[2] is not None for r in rows), (kind, rank, rows)
            t[kind, rank] = rows
    gu = gu_tables()
    filler = hagi4u.filler()
    out = {46: filler, 47: filler, 49: filler}
    for field, rank in ((48, 'high'), (50, 'g')):
        print('%s: third shiny set = GU Congalala\'s own %s' % (rank, gu[rank, 16]))
        out[field] = hagi4u.hagi([t['body', rank], t['shiny0', rank], t['shiny1', rank], gu[rank, 16]],
                                 {14: 1, 15: 2, 16: 3})
    return out


if __name__ == '__main__':
    hagi4u.show(files())
