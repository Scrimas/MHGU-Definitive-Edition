"""items_berserk.py : Berserk Tetsucabra's materials and break rewards for module/items.c and module/gear.c -> data file sections TBLA + TXTA
(its items APPENDED after the Desert Seltas Queen's, notes/items-append.md) and BUI4 (tools/portdata.py, tools/items4u.py).
  items_berserk.py          write the sections
  items_berserk.py show     print them only
Materials (C, 2026-11-10: 4U item names and its carve / shiny / break tables): the 4U items named for it, in 4U ID order -> GU 3063..3066
(allocations.toml items): B.Tetsucabra Shard 1348, Cortex 1349, Gnawrl 1350, Hardclaw 1351. Its other table items exist in GU under the same
English name (OTHER_4U_GU: Vicious Visage, Massive Bone, Paddock Cream, Large Toad Tear). GU category: the most common category of the GU items
with the same icon (Black Gravios' rule).
Break rewards (C): 4U lookup items4u.breaks_em at rank 3 only (4U has it at G rank only: its carve and break tables hold nothing else), mapped
to the GU species' own break record (result.arc bui_s4, Tetsucabra 0x42): conds 10 / 20 / 30 / 40 = 4U em021's and em091's groups 0 general /
2 tusks (Gnawrl, Tusks+, Vicious Visage) / 3 claws (Hardclaw) / 4 back (Shard, Cortex): the same items in both games for the species. 4U group
1 (Frenzy crystals) has no GU part, as GU's own record has none. 4U em091's break table ends after group 4 (em092's groups follow: Tigerstripe
Zamtrios' items, C).
"""
import collections, os, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MON = os.path.dirname(HERE)                         # monsters/berserk_tetsucabra
ROOT = os.path.dirname(os.path.dirname(MON))
sys.path.insert(0, os.path.join(ROOT, 'tools'))     # core converters + paths.py
import paths
sys.path.insert(0, paths.GU_PY)
import gear4u, items4u, portdata
from items4u import EXE, LANGS, text_4u
from romfs import RomFS

NAME = 'berserk_tetsucabra'
# 4U IDs (text_4u, C). Order = GU IDs from the entry's first: never reorder once released (saves keep them).
EM4U = 91
ITEMS = [1348,          # B.Tetsucabra Shard
         1349,          # B.Tetsucabra Cortex
         1350,          # B.Tetsucabra Gnawrl
         1351]          # B.TetsucabraHardclaw
BREAKS = [(0, 10), (2, 20), (3, 30), (4, 40)]
# the other 4U items of its break, carve and shiny tables and of the gear recipes -> GU items of the same English name (C, GU itemData_eng)
OTHER_4U_GU = {1347: 924,    # Vicious Visage
               1613: 426,    # Massive Bone
               1607: 927,    # Paddock Cream
               824: 2123}    # Large Toad Tear
# 4U items of its quests' reward rows GU lacks (monsters/berserk_tetsucabra/tools/build_berserk_quest.py): Strong Armor Sphere (4U rarity
# 8) -> King Armor Sphere (GU rarity 8), Gogmazios' rule (items_em089.py); the nectars have no GU item at all (Tigerstripe Zamtrios' NO_GU_4U)
SUBSTITUTES = {1643: 351}    # Strong Armor Sphere -> King Armor Sphere
NO_GU_4U = {135, 151}        # Stam Nectar: Water, Speed Nectar: Water+ (m10803 row B)
RANKS_4U = (3,)              # G


def categories(R, exe, items):
    """{4U id: GU category} = the most common category among the GU items with the 4U item's icon"""
    d = gear4u.gu_arc(R.read('/nativeNX/loc/arc/resident.arc'))['table\\itemData']
    names = gear4u.gmd(gear4u.gu_arc(R.read('/nativeNX/eng/arc/resident_eng.arc'))['eng\\table\\itemData_eng'])
    by_icon = collections.defaultdict(collections.Counter)
    for i in range(struct.unpack_from('<I', d, 4)[0]):
        r = d[8 + 44 * i:8 + 44 * (i + 1)]
        if r[4] == 0 and names[2 * i] not in ('DUMMY', ''):           # materials (type 0) with a name
            by_icon[r[0x10]][r[0x1b]] += 1
    out = {}
    for k in items:
        icon = items4u.item_4u(exe, k)[1]
        assert by_icon[icon], '4U item %d: no GU material has icon %d' % (k, icon)
        out[k] = by_icon[icon].most_common(1)[0][0]
    return out


def check_other(R):
    """every OTHER_4U_GU pair has the same English name in both games; every SUBSTITUTES key has no GU item of its name"""
    gn = gear4u.gmd(gear4u.gu_arc(R.read('/nativeNX/eng/arc/resident_eng.arc'))['eng\\table\\itemData_eng'])
    n4 = text_4u('eng')[0]
    bad = [(k, n4[k], g, gn[2 * g]) for k, g in OTHER_4U_GU.items() if n4[k] != gn[2 * g]]
    assert not bad, 'OTHER_4U_GU names differ: %s' % bad
    have = set(gn[0::2])
    assert not [k for k in SUBSTITUTES if n4[k] in have], 'a substituted 4U item is in GU now'
    assert not [k for k in ITEMS if n4[k] in have], 'one of its materials is in GU now: take GU\'s'


def materials(name=NAME, R=None, exe=None):
    R = R or RomFS(paths.GU_ROMFS)
    exe = exe or open(EXE, 'rb').read()
    check_other(R)
    other = dict(OTHER_4U_GU)
    other.update(SUBSTITUTES)
    return items4u.Materials(name, [(k, c) for k, c in categories(R, exe, ITEMS).items()], (), other, NO_GU_4U)


def main():
    R = RomFS(paths.GU_ROMFS)
    exe = open(EXE, 'rb').read()
    text = {lang: text_4u(lang) for lang in LANGS}
    show = sys.argv[1:] == ['show']
    m = materials(NAME, R, exe)
    out = list(m.append_sections(exe, text, R))
    for rank in RANKS_4U:
        brk = items4u.breaks_em(exe, EM4U, BREAKS, rank, m.gu_item)
        assert len(brk) == len(BREAKS) and all(i is not None for _, es in brk for _, _, i in es), rank
        out.append(items4u.bui_section(brk, items4u.RANK_4U_GU[rank]))
    for s in out:
        if show: print(NAME, s.tag, portdata.decode(s.tag, s.bytes()))
        else: print('wrote', portdata.write_section(NAME, s))


if __name__ == '__main__':
    main()
