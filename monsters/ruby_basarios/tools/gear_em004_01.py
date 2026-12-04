"""gear_em004_01.py : Ruby Basarios' armor (4U Basarios U: HR, Basarios Z: G = 2 series pairs, 20 pieces; in 4U both are
crafted from R.Basarios materials) as records appended to GU's loaded tables -> data file sections TBLA / TXTA
(gen/*-armor.sec, tools/portdata.py; module/gear.c). Formats, 4U records and the shared rules: tools/gear4u.py.
Weapons: gear_weapons_em004_01.py. Models: build.py step armor (tools/armor4u2gu.py, the 20 arcs
pl_{m,f}_<part>{177,178} from the 3DS image).
  gear_em004_01.py          write the sections
  gear_em004_01.py show     print them only
4U data (C, 2026-11-10, scan of the create recipes 0xf3f000..): the pieces whose 4U create recipes use R.Basarios
materials, per pair the Blademaster piece IDs below (Gunner = ID + 1): Basarios U (rarity 6) and Basarios Z (rarity 8),
both on model 177 (Blademaster) / 178 (Gunner), which no GU armor uses (GU's Basarios / Basarios X are 147 / 148 and
424 / 425). Recipes = 4U's (every item exists in GU or is ours). The Kirin leg pieces 231 / 232 / 722 / 723 and the
Guild Knight waists 369..372 only take one R.Basarios material: other sets, not his.
Choices (the rules of Black Gravios' armor, listed for review):
  - Templates: GU Basarios Helm / Cap (724 / 725, HR rarity 5) for U, Basarios Helm X / Cap X (847 / 848, rarity 8) for
    Z: max level, limit levels, defense table, sound, look.
  - Defense: 4U defense x the GU / 4U ratio of the plain Basarios set of the same tier (ANCHORS: 4U Basarios S 174 / 175
    -> GU 724 / 725, 4U Basarios X 712 / 713 -> GU 847 / 848).
  - Skills by GU tree name (TREE_4U_GU for renamed trees); a 4U tree GU lacks is dropped (DROPPED_TREES).
  - Level rows: the template's (Basarios sets), its Basarios materials swapped for the R. ones (PAIRS level-row swaps).
  - Default dye = 4U's colour index.
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
MON = os.path.dirname(HERE)                         # monsters/ruby_basarios
ROOT = os.path.dirname(os.path.dirname(MON))
sys.path.insert(0, os.path.join(ROOT, 'tools'))     # core converters + paths.py
sys.path.insert(0, HERE)
import gear4u, items_em004_01, portdata           # noqa: E402
from gear4u import EXE, RomFS, gu_arc, gmd, text4u   # noqa: E402
NAME = 'ruby_basarios'
# (pair, 4U Blademaster IDs head / body / arms / waist / legs, GU template pair, model pair, tier, level-row swaps)
PAIRS = [('Basarios U', [176, 177, 172, 171, 173], (724, 725), (177, 178), 'HR', {}),
         ('Basarios Z', [714, 718, 702, 702, 710], (847, 848), (177, 178), 'G', {})]
# tier -> ([(4U head ID, GU series)] Blademaster, [...] Gunner)
ANCHORS = {'HR': ([(174, 724)], [(175, 725)]),
           'G': ([(712, 847)], [(713, 848)])}
TREE_4U_GU = {}
# DEVIATION (the user, 2026-12-03: "replace heat cancel with guard up", then "give something equivalent to bowgun builds"):
# 4U's Heat Res points on every piece, same values (10), go to Guard Up on Blademaster pieces and to Reload Speed (Reload
# Speed +1, every bowgun's core skill) on Gunner pieces
CLASS_TREE = ({'Heat Res': 'Guard Up'}, {'Heat Res': 'Reload Spd'})   # (Blademaster, Gunner)
DROPPED_TREES = set()
TEMPLATE_WORD = None
# 4U items GU does not have (C: no such name in GU's itemData_eng), replaced in the recipes by the nearest GU item of
# the same kind (G: a DEVIATION, listed in notes/plan.md): the 4U Blue Kut-Ku shard by Kut-Ku's, the 4U Velocidrome
# hardclaw by GU's top Velocidrome claw (Talon, G rank), the 4U Gendrome tail and the generic Tough Bird Wyvern Hide by a
# GU Gendrome / Velocidrome hide+ (the same bird-wyvern drop tier)
SUBSTITUTES = {'Blue Kut-Ku Shard': 'Kut-Ku Shard', 'Velocidrome Hardclaw': 'Velocidrome Talon',
               'Gendrome Tail': 'Gendrome Hide+', 'Tough Bird Wyv Hide': 'Velocidrome Hide+'}


def defense_map(exe, series, tier, defs):
    """{4U defense: GU defense} of one pair's Blademaster / Gunner defenses `defs`"""
    out = {}
    for g, d4 in enumerate(defs):
        ratios = [series[8 + 127 * gu + 106] / gear4u.armor_4u(exe, 33, k)['defense'] for k, gu in ANCHORS[tier][g]]
        out[d4] = int(d4 * sum(ratios) / len(ratios) + 0.5)
    return out


def armor_specs(R, exe, mats):
    t4 = text4u('eng')
    res = gu_arc(R.read('/nativeNX/loc/arc/resident.arc'))
    series = res['table\\armorSeriesData']
    gst = gmd(gu_arc(R.read('/nativeNX/eng/arc/resident_eng.arc'))['eng\\table\\skillTypeData_eng'])
    gtree = {gst[i]: i // 2 for i in range(0, len(gst), 2)}

    def tree_of(g):
        def tree(tree4, name):
            if name in DROPPED_TREES: return None
            return gtree[CLASS_TREE[g].get(name, TREE_4U_GU.get(name, name))]
        return tree
    specs = []
    for pair, parts, tpl, model, tier, swap in PAIRS:
        recipes = []
        for (part, _), k in zip(gear4u.PARTS, parts):
            r = [(t4['itemName'][it], c) for it, c in gear4u.armor_recipe_4u(exe, part, k)]
            assert r == [(t4['itemName'][it], c) for it, c in gear4u.armor_recipe_4u(exe, part, k + 1)], (pair, part)
            recipes.append([(SUBSTITUTES.get(n, n), c) for n, c in r])
        defs = [gear4u.armor_4u(exe, 33, parts[0] + g)['defense'] for g in range(2)]
        specs.append(dict(template=tpl, model=model, parts=parts, defense=defense_map(exe, series, tier, defs),
                          tree=(tree_of(0), tree_of(1)), recipes=recipes, scrap=None, level_swap=swap, template_word=TEMPLATE_WORD))
    return specs


def main():
    R = RomFS(gear4u.GU_ROMFS)
    exe = open(EXE, 'rb').read()
    mats = items_em004_01.materials(R, exe)
    specs = armor_specs(R, exe, mats)
    for (pair, *_), s in zip(PAIRS, specs):
        print('%-10s defense %s' % (pair, s['defense']))
    tables, texts = gear4u.armors(NAME, [mats], specs, R, exe)
    secs = [portdata.tbla(tables), portdata.txta(texts)]
    if sys.argv[1:] == ['show']:
        for s in secs: print(s.tag, portdata.decode(s.tag, s.bytes()))
        return
    for s in secs: print('wrote', portdata.write_section(NAME, s, 'armor'))


if __name__ == '__main__':
    main()
