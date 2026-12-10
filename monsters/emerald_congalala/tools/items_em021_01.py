"""items_em021_01.py : Emerald Congalala materials and break rewards for module/items.c and module/gear.c -> data file
sections TBLA + TXTA (its 6 items APPENDED after Azure Rathalos', notes/items-append.md) and BUI2 / BUI4
(tools/portdata.py, tools/items4u.py).
  items_em021_01.py          write the sections
  items_em021_01.py show     print them only
Materials (C, 2026-12-05: 4U item names and its carve / shiny / break tables): the 4U items named for Emerald
Congalala, in 4U ID order -> GU 3101..3106 (allocations.toml emerald_congalala items): E.Congalala Pelt+ / Fang+ /
Claw+ (High Rank), E.Congalala Fur / Hardclaw and Vibrant Comb (G rank; "An Emerald Congalala's comb", its own G head
break reward, no GU item has the name). GU category: the most common category of the GU items with the same icon.
Break rewards (C): 4U lookup items4u.breaks_em of em 18 (its groups 0 / 2 / 3 = body, head hair, claws, the order of
Congalala's em 17 groups), mapped to GU Congalala's own break record (result.arc bui_s2 / bui_s4 em 0x15: cond 10
pelt / fang / bone, cond 20 Vibrant Pelt / Fur, cond 30 claws). 4U group 1 (Frenzy crystals) has no GU part: left out.
High (4U rank 2) -> BUI2, G (rank 3) -> BUI4.
"""
import collections, os, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MON = os.path.dirname(HERE)                         # monsters/emerald_congalala
ROOT = os.path.dirname(os.path.dirname(MON))
sys.path.insert(0, os.path.join(ROOT, 'tools'))     # core converters + paths.py
import paths
sys.path.insert(0, paths.GU_PY)
import gear4u, items4u, portdata
from items4u import EXE, LANGS, text_4u
from romfs import RomFS

NAME, EM4U = 'emerald_congalala', 18
# 4U IDs (text_4u, C). Order = GU IDs from 3101: never reorder once released (saves keep them).
ITEMS_4U = [411,    # E.Congalala Pelt+
            412,    # E.Congalala Fang+
            413,    # E.Congalala Claw+
            1322,   # E.Congalala Fur
            1323,   # E.Congalala Hardclaw
            1324]   # Vibrant Comb
# the other 4U items of its carve, shiny and break tables -> GU items of the same English name (C, GU itemData_eng;
# checked by check_other)
OTHER_4U_GU = {189: 292,    # Blue Mushroom
               190: 293,    # Nitroshroom
               195: 298,    # Dragon Toadstool
               268: 413,    # Monster Bone+
               269: 414,    # Monster Keenbone
               270: 415,    # Monster Hardbone
               274: 424,    # Jumbo Bone
               275: 425,    # Stoutbone
               407: 770,    # Vibrant Pelt
               819: 2118,   # Territorial Dung
               820: 2119,   # Territorial Dung+
               1321: 765,   # Beastly Fang
               1613: 426}   # Massive Bone
NO_GU_4U = set()   # every other item of its tables is a GU item (the Frenzy groups are left out)
BREAK_GROUPS = [(0, 10), (2, 20), (3, 30)]     # (4U group, GU cond): body, head hair, claws (GU Congalala's layout)
RANKS_4U = (2, 3)                              # High, G


def categories(R, exe):
    """{4U id: GU category} = the most common category among the GU items with the 4U item's icon"""
    d = gear4u.gu_arc(R.read('/nativeNX/loc/arc/resident.arc'))['table\\itemData']
    names = gear4u.gmd(gear4u.gu_arc(R.read('/nativeNX/eng/arc/resident_eng.arc'))['eng\\table\\itemData_eng'])
    by_icon = collections.defaultdict(collections.Counter)
    for i in range(struct.unpack_from('<I', d, 4)[0]):
        r = d[8 + 44 * i:8 + 44 * (i + 1)]
        if r[4] == 0 and names[2 * i] not in ('DUMMY', ''):           # materials (type 0) with a name
            by_icon[r[0x10]][r[0x1b]] += 1
    out = {}
    for k in ITEMS_4U:
        icon = items4u.item_4u(exe, k)[1]
        assert by_icon[icon], '4U item %d: no GU material has icon %d' % (k, icon)
        out[k] = by_icon[icon].most_common(1)[0][0]
    return out


def check_other(R):
    """every OTHER_4U_GU pair has the same English name in both games"""
    gn = gear4u.gmd(gear4u.gu_arc(R.read('/nativeNX/eng/arc/resident_eng.arc'))['eng\\table\\itemData_eng'])
    n4 = text_4u('eng')[0]
    bad = [(k, n4[k], g, gn[2 * g]) for k, g in OTHER_4U_GU.items() if n4[k] != gn[2 * g]]
    assert not bad, 'OTHER_4U_GU names differ: %s' % bad


def materials(R=None, exe=None):
    R = R or RomFS(paths.GU_ROMFS)
    exe = exe or open(EXE, 'rb').read()
    check_other(R)
    return items4u.Materials(NAME, [(k, c) for k, c in categories(R, exe).items()], (), OTHER_4U_GU, NO_GU_4U)


def main():
    R = RomFS(paths.GU_ROMFS)
    exe = open(EXE, 'rb').read()
    text = {lang: text_4u(lang) for lang in LANGS}
    m = materials(R, exe)
    out = list(m.append_sections(exe, text, R))
    for rank in RANKS_4U:
        brk = items4u.breaks_em(exe, EM4U, BREAK_GROUPS, rank, m.gu_item)
        assert len(brk) == len(BREAK_GROUPS) and all(i is not None for _, es in brk for _, _, i in es), rank
        out.append(items4u.bui_section(brk, items4u.RANK_4U_GU[rank]))
    if sys.argv[1:] == ['show']:
        for s in out: print(s.tag, portdata.decode(s.tag, s.bytes()))
        return
    for s in out: print('wrote', portdata.write_section(NAME, s))


if __name__ == '__main__':
    main()
