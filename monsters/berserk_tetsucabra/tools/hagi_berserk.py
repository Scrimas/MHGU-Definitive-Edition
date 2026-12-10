"""hagi_berserk.py : Berserk Tetsucabra's carve tables from 4U for its arc (manifest fields 46-50 = enemy\\hagi\\hagi_s0..s4_em066_01,
tools/build_berserk_arc.py). Format and 4U tables: tools/hagi4u.py.

  hagi_berserk.py       print the tables

4U em 91 is G rank only (low and high null, C, 2026-11-10): carve point 0 = body, shiny set 0 (its next point / set is the next em's own:
Tigerstripe Zamtrios', C). Layout = GU's own s4 of its species (body = table 0, shiny at header byte 14, as the Desert Seltas'); s4 = G,
s0..s3 = GU's filler (as Tigerstripe's, Tidal Najarala's, Shrouded Nerscylla's and the Desert Seltas': no quest below G); items via
tools/items_berserk.py.
"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))     # core tools
sys.path.insert(0, HERE)
import hagi4u, items_berserk
from hagi4u import KIND_BYTE


def files(name=items_berserk.NAME):
    """{manifest field: data} for fields 46..50 (hagi s0..s4) of the entry"""
    exe = hagi4u.exe()
    em = items_berserk.EM4U
    gu_item = items_berserk.materials(name).gu_item
    recs = {'body': hagi4u.carve_record_4u(exe, em, 0), 'shiny': hagi4u.shiny_record_4u(exe, em)}
    t = {}
    for kind, rec in recs.items():
        low, high, g, _ = hagi4u.record_4u(exe, rec)
        assert low == 0 and high == 0 and g, (name, kind)
        t[kind] = [(n, c, gu_item(item)) for n, c, item in hagi4u.table_4u(exe, g)]
        assert all(i is not None for _, _, i in t[kind]), (name, kind, t[kind])
    filler = hagi4u.filler()
    out = {46: filler, 47: filler, 48: filler, 49: filler}
    out[50] = hagi4u.hagi([t['body'], t['shiny']], {KIND_BYTE['shiny']: 1})
    return out


if __name__ == '__main__':
    hagi4u.show(files())
