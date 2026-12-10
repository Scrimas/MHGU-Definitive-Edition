"""gear_berserk.py : the Tetsucabra Z armor (4U, 1 series pair, 10 pieces, crafted from Berserk Tetsucabra's materials in 4U) as records
appended to GU's loaded tables -> data file sections TBLA / TXTA of the berserk_tetsucabra entry (gen/*-armor.sec, tools/portdata.py;
module/gear.c). Formats, 4U records and the shared rules: tools/gear4u.py. Weapons: gear_weapons_berserk.py. Models: build.py step armor
(tools/armor4u2gu.py, the 20 arcs pl_{m,f}_<part>{428,429}).
  gear_berserk.py          write the sections
  gear_berserk.py show     print them only
4U data (C, 2026-11-10): the pieces whose 4U create recipes are its materials, per part the Blademaster piece ID below (Gunner = ID + 1):
Helm 520, Mail 524, Braces 508, Faulds 508, Greaves 516 Z; rarity 8, defense 80 / 43, price 6500, one resist set per series (all five
parts equal), colour index 0x10, models 428 / 429 (no GU armor arc has them).
Choices (the rules of Black Gravios', Monoblos', Tidal Najarala's, Shrouded Nerscylla's and the Desert Seltas' armor, listed for review):
  - Template: GU Tetsucabra X (817 / 818, G rank, the same species: 4U's Tetsucabra X is the Tetsucabra's G set): max level, limit levels,
    defense table, sound, look.
  - Defense: 4U defense x the GU / 4U ratio of the template's set: 4U Tetsucabra Helm X / Cap X (ANCHORS: 78 / 42) -> GU Tetsucabra X
    (102 / 61): 105 / 62. Scaled on GU's balance, as the user asked ("Skaliere ... Waffen und Rüstungen wenn nötig auf MHGU Niveau").
  - Skills by GU tree name: Bomb Boost, Hearing, Guard Up, Sharpener (Blademaster), Reload Spd (Gunner) are GU's trees (C); 4U FreeElemnt
    (Awaken, +2 on the Faulds / Coat and Greaves / Leggings) has no GU tree (GU has no hidden elements): dropped, a DEVIATION (Monoblos',
    Tidal's, Shrouded Nerscylla's rule).
  - Level rows: the template's 6 (levels 2..7), the Tetsucabra's own level-6 material swapped for its own (LEVEL_SWAP: GU's rows ask Hyper
    Tetsu. Shard; GU has no Hyper Berserk Tetsucabra, as the Desert Seltas Queen's Hyper S.Queen Cortex); the armor spheres and Paddock Cream
    (one of its 4U carves too) stay.
  - Recipe items GU lacks: SUBSTITUTES: Rhenoplos Bone -> Large Herbivore Bone (Tigerstripe Zamtrios' and Tidal Najarala's rule).
  - Default dye = 4U's colour index. Model arcs with --opaque-tint (notes/porting-guide.md, armor colour).
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
MON = os.path.dirname(HERE)                         # monsters/berserk_tetsucabra
ROOT = os.path.dirname(os.path.dirname(MON))
sys.path.insert(0, os.path.join(ROOT, 'tools'))     # core converters + paths.py
sys.path.insert(0, HERE)
import gear4u, items_berserk, portdata             # noqa: E402
from gear4u import EXE, RomFS, gu_arc, gmd, text4u   # noqa: E402
NAME = 'berserk_tetsucabra'
# (pair, 4U Blademaster IDs head / body / arms / waist / legs, GU template pair, model pair, level-row swaps)
PAIRS = [('Tetsucabra Z', [520, 524, 508, 508, 516], (817, 818), (428, 429), {'Hyper Tetsu. Shard': 'B.Tetsucabra Shard'})]
TREE_4U_GU = {}
DROPPED_TREES = {'FreeElemnt'}           # as Monoblos', Tidal's and Shrouded Nerscylla's: GU has no hidden elements
TEMPLATE_WORD = 'Tetsu.'                 # no level-row material of the normal Tetsucabra may stay (GU's rows write 'Tetsu.'; 'B.Tetsucabra
                                         # ...' is one word)
SUBSTITUTES = {'Rhenoplos Bone': 'Large Herbivore Bone'}


def anchors(t4):
    """([(4U head ID, GU series)], [..]) Blademaster, Gunner: 4U's piece of GU's template name"""
    hit = {n: k for k, n in enumerate(t4['HeadName']) if n in ('Tetsucabra Helm X', 'Tetsucabra Cap X')}
    return [(hit['Tetsucabra Helm X'], 817)], [(hit['Tetsucabra Cap X'], 818)]


def defense_map(exe, series, defs, anch):
    """{4U defense: GU defense} of one pair's Blademaster / Gunner defenses `defs`"""
    out = {}
    for g, d4 in enumerate(defs):
        ratios = [series[8 + 127 * gu + 106] / gear4u.armor_4u(exe, 33, k)['defense'] for k, gu in anch[g]]
        out[d4] = int(d4 * sum(ratios) / len(ratios) + 0.5)
    return out


def armor_specs(R, exe):
    t4 = text4u('eng')
    res = gu_arc(R.read('/nativeNX/loc/arc/resident.arc'))
    series = res['table\\armorSeriesData']
    gst = gmd(gu_arc(R.read('/nativeNX/eng/arc/resident_eng.arc'))['eng\\table\\skillTypeData_eng'])
    gtree = {gst[i]: i // 2 for i in range(0, len(gst), 2)}
    anch = anchors(t4)

    def tree(tree4, name):
        if name in DROPPED_TREES: return None
        return gtree[TREE_4U_GU.get(name, name)]
    specs = []
    for pair, parts, tpl, model, swap in PAIRS:
        recipes = []
        for (part, _), k in zip(gear4u.PARTS, parts):
            r = [(t4['itemName'][it], c) for it, c in gear4u.armor_recipe_4u(exe, part, k)]
            assert r == [(t4['itemName'][it], c) for it, c in gear4u.armor_recipe_4u(exe, part, k + 1)], (pair, part)
            recipes.append([(SUBSTITUTES.get(n, n), c) for n, c in r])
        defs = [gear4u.armor_4u(exe, 33, parts[0] + g)['defense'] for g in range(2)]
        specs.append(dict(template=tpl, model=model, parts=parts, defense=defense_map(exe, series, defs, anch),
                          tree=tree, recipes=recipes, scrap=None, level_swap=swap, template_word=TEMPLATE_WORD))
    return specs


def main():
    R = RomFS(gear4u.GU_ROMFS)
    exe = open(EXE, 'rb').read()
    mats = [items_berserk.materials(NAME, R, exe)]
    specs = armor_specs(R, exe)
    for (pair, *_), s in zip(PAIRS, specs):
        print('%-12s defense %s' % (pair, s['defense']))
    tables, texts = gear4u.armors(NAME, mats, specs, R, exe)
    secs = [portdata.tbla(tables), portdata.txta(texts)]
    if sys.argv[1:] == ['show']:
        for s in secs: print(s.tag, portdata.decode(s.tag, s.bytes()))
        return
    for s in secs: print('wrote', portdata.write_section(NAME, s, 'armor'))


if __name__ == '__main__':
    main()
