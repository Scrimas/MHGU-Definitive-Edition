"""items_em004_01.py : Ruby Basarios materials and break rewards for module/items.c and module/gear.c -> data file
sections TBLA + TXTA (his 4 items APPENDED after Azure Rathalos') and BUI2 / BUI4
(tools/portdata.py, tools/items4u.py).
  items_em004_01.py          write the sections
  items_em004_01.py show     print them only
Materials (C: 4U item names): every 4U item named for Ruby Basarios, in 4U ID order -> GU 3101..3104 (4.0.1; 3086..3089 after 16
fillers in 0.5.1..0.5.9)
(allocations.toml ruby_basarios items). GU category: the most common category of the GU items with the same icon (as
Black Gravios' items_em005_01.py).
Break rewards (C, 2026-11-10): 4U lookup items4u.breaks_em of em 39 (em039 follows Basarios em038's layout, only the
R. materials differ), mapped to GU Basarios' own break record (result.arc bui_s2 / bui_s4 em 0x4: cond 10 / 20 / 30 =
4U em038's groups 0 / 2 / 3, same item mixes with GU's chances retuned). 4U groups 1 / 5 (Frenzy crystals) have no GU
part, groups 4 / 6 / 7 of em039 are quest-only Gravios mixes (G: other 4U quests' tables): left out. High (4U rank 2) ->
BUI2, G (rank 3) -> BUI4 (module/items.c: GU file bui_s<rank>).
"""
import collections, os, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MON = os.path.dirname(HERE)                         # monsters/ruby_basarios
ROOT = os.path.dirname(os.path.dirname(MON))
sys.path.insert(0, os.path.join(ROOT, 'tools'))     # core converters + paths.py
import paths
sys.path.insert(0, paths.GU_PY)
import gear4u, items4u, portdata
from items4u import EXE, LANGS, text_4u
from romfs import RomFS

NAME, EM4U = 'ruby_basarios', 39
# 4U IDs (text_4u, C). Order = GU IDs from 3101 (allocations.toml items): never reorder once released (saves keep them).
ITEMS_4U = [558,    # R.Basarios Wing
            559,    # R.Basarios Carapace
            1463,   # R.Basarios Cortex
            1464]   # R.Basarios Fellwing
# the other 4U items of its break, carve and shiny tables -> GU items of the same English name (C, GU itemData_eng)
OTHER_4U_GU = {210: 325,    # Dragonite Ore
               216: 329,    # Carbalite Ore
               269: 414,    # Monster Keenbone
               280: 440,    # Wyvern Gem
               288: 452,    # Toxin Sac
               557: 1158,   # Basarios Tears
               825: 2128,   # Wyvern Tear
               826: 2129,   # Large Wyvern Tear
               1599: 453,   # Deadly Poison Sac
               1610: 441,   # Lrg Wyvern Gem
               1611: 417,   # Monster Slogbone
               1635: 330}   # Eltalite Ore
NO_GU_4U = set()
BREAK_GROUPS = [(0, 10), (2, 20), (3, 30)]     # (4U group, GU cond)
RANKS_4U = (2, 3)                                # High, G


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
