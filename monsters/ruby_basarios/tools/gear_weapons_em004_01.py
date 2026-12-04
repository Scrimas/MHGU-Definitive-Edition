"""gear_weapons_em004_01.py : the 8 Ruby Basarios weapons (4U's 2 lines of his materials: Hammer and Hunting Horn) as
records appended to GU's loaded weapon tables -> data file sections TBLA / TXTA of the ruby_basarios entry
(gen/*-weapons.sec, tools/portdata.py; read by module/gear.c). Tables, 4U records and the rules every monster shares:
tools/weapons4u.py; this file: Ruby Basarios' inputs (as Black Gravios' gear_weapons_em005_01.py). Facts: C = read in
code / data, S = strong, G = guess.

  gear_weapons_em004_01.py          write the sections (and check module/gear_hooks.txt holds the weapon class hooks)
  gear_weapons_em004_01.py show     print the per-weapon summary, the tables and the hooks; write nothing

Lines (C, 4U v1.1 exe, 2026-11-10): a scan of every 4U create and upgrade recipe for the four R.Basarios materials found
two lines whose recipes are mainly his: Hammer Oregalore (77) > Gemgalore (78) > Gemgalore+ (189) > Meteorgalore (190),
parent 76 Basarios Bash; Hunting Horn Beating Gunrock (64) > Fleeting Gunrock (65) > Heavy Facemelter (138) > Lullaby
Facemelter (139), parent 61 Basarios Rock Mk.II (each link single, checked along the upgrade table's child IDs, record
+16). Five other 4U weapons take one R.Basarios item among other monsters' materials (SnS Mortal Heart, Lance Watery
Trishula+, Bow Kelbi Strongshot and Gigacles, DB Verdant Slashers): not his, left out. Each line branches off a GU
Basarios weapon in 4U, so the first weapon is forged from its 4U create recipe (both have one) and no GU weapon record
is touched (additions only).
Data: raw, element, affinity, defense, slots, rarity, price, sharpness = the 4U records'. Stand-ins (records copied, then
every 4U field set): GU Basarios Blow (Hammer 119) and Basarios Rock (HH 101), the GU weapons of the same family.
Models (C): 4U's numbers, Hammer 60 and Hunting Horn 41 (allocations.toml weapon_models, free in GU), arcs
tools/weapon4u2gu.py (build.py weapons). Sounds (C): each 4U arc's own set.
"""
import os, re, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MON = os.path.dirname(HERE)                         # monsters/ruby_basarios
ROOT = os.path.dirname(os.path.dirname(MON))
sys.path.insert(0, os.path.join(ROOT, 'tools'))     # core converters + paths.py
sys.path.insert(0, HERE)
import paths
sys.path.insert(0, paths.GU_PY)
import arcpack, gear4u, items_em004_01, portdata, weapons4u   # noqa: E402
from gear4u import EXE, EXE_BASE, RomFS, gu_arc       # noqa: E402

NAME = 'ruby_basarios'
# 4U status -> GU mElement: Sleep 3 -> 8 (S: the rule of Black Gravios' / Dalamadur's statuses, 4U Poison 1 -> GU 6, Para 2 -> 7,
# Blast 4 -> 9, i.e. + 5)
STATUS = {3: 8}
# 4U items GU lacks (G, as Dalamadur's and Black Gravios' recipes): B. Gravios -> Gravios, 4U's Blue Kut-Ku cortex -> Kut-Ku's,
# the 4U ores Yoldspar (HR) / Cosmicite (G) -> Fucium / Meldspar (the same rarity tier, as Dalamadur's)
SUBSTITUTES = {'B.Gravios Scalp': 'Gravios Scalp', 'B.Gravios Crown': 'Gravios Crown', 'Blue Kut-Ku Cortex': 'Kut-Ku Cortex',
               'Yoldspar Ore': 'Fucium Ore', 'Cosmicite Ore': 'Meldspar Ore'}
# GU NN, GU stand-in ID, 4U parent (checked: its children include the line's first weapon), 4U IDs (first weapon, then each
# upgrade of the previous one), first weapon forged from its 4U upgrade recipe (False: from its 4U create recipe)
LINES = [(2, 119, 76, (77, 78, 189, 190), False),        # Basarios Blow -> Oregalore .. Meteorgalore (Hammer)
         (12, 101, 61, (64, 65, 138, 139), False)]       # Basarios Rock -> Beating Gunrock .. Lullaby Facemelter (HH)
# sound set per model where the 4U arc holds another model's set: none known
SRQR_MODEL = {}
# the sharpness table is full (GU 164 + the ports' rows = 256, mKireType is a byte): 4U entries equal to a GU row take it
# (kire_reuse), the others the nearest GU row of GU's own 164 (sum of absolute differences; 4U entries ending at 400 stay
# on GU's row of them) as the fallback, and the weapons keep their 4U bars through KIRX (build(spec, exact)): 4U entry -> GU row
KIRE_NEAR = {24: 24, 46: 46, 96: 83, 100: 26, 45: 45, 40: 40, 38: 38}
PWL_FIX = []                             # every model's GU motion set has its gNN arc (check_pwl)
GEAR_SRC = os.path.join(ROOT, 'dump/gear_src/weapons/4u/data')
PFX = {0: 'two', 1: 'one', 2: 'ham', 3: 'lan', 4: 'hbg', 6: 'lbg', 7: 'swo', 8: 'axe', 9: 'gun', 10: 'bow',
       11: 'sou', 12: 'hue', 13: 'rod', 14: 'gaxe'}


def sound_set_4u(nn, model):
    """the wave set number of the 4U weapon arc of a model (its waves are named <pfx>NNN_k)"""
    ents = arcpack.read(open(os.path.join(GEAR_SRC, 'pl_%s%03d.arc' % (PFX[nn], model)), 'rb').read())[1]
    sets = {re.match(r'[a-z]+(\d+)_', p.split('\\')[-1]).group(1) for p, t, d in ents if '\\wave\\' in p}
    assert len(sets) == 1, (nn, model, sets)
    return int(sets.pop())


def children_4u(exe, nn, i):
    """child weapon IDs of a 4U weapon (upgrade table record +16, 4 x u16)"""
    ctype = weapons4u.CLASS_INFO[nn][3]
    a = weapons4u.u32(exe, weapons4u.UPGRADE_4U + 4 * (ctype - 7)) + 24 * i - EXE_BASE
    return [c for c in struct.unpack_from('<4H', exe, a + 16) if c]


def check_pwl(R, exe):
    """every model's GU motion set (pl_wNN record at the model number) has its gNN arc, and no GU model arc / snd arc
    exists at our numbers; a borrowed set (SRQR_MODEL) is GU's own or one of ours"""
    res = gu_arc(R.read('/nativeNX/loc/arc/resident.arc'))
    ours = {(nn, weapons4u.weapon_4u(exe, nn, weapons4u.CLASS_INFO[nn][2], i)['model'])
            for nn, sid, parent, ids4u, _ in LINES for i in ids4u}
    for nn, m in sorted(ours):
        pwl = res['weapon\\w%02d\\pwl\\pl_w%02d' % (nn, nn)]
        assert m < struct.unpack_from('<I', pwl, 4)[0], (nn, m)
        g = struct.unpack_from('<I', pwl, 8 + 16 * m)[0]
        assert '/nativeNX/arc/weapon/w%02d/g%02d.arc' % (nn, g) in R.files, (nn, m, g)
        assert '/nativeNX/arc/weapon/w%02d/%03d.arc' % (nn, m) not in R.files, (nn, m)
        assert '/nativeNX/arc/weapon/w%02d/snd/%03d.arc' % (nn, m) not in R.files, (nn, m)
    for (nn, m), s in SRQR_MODEL.items():
        assert (nn, s) in ours or '/nativeNX/arc/weapon/w%02d/snd/%03d.arc' % (nn, s) in R.files, (nn, s)


def spec(R):
    exe = open(EXE, 'rb').read()
    classes, kire = [], []
    for nn, sid, parent, ids4u, first_upgrade in LINES:
        ptab = weapons4u.CLASS_INFO[nn][2]
        assert parent is None or ids4u[0] in children_4u(exe, nn, parent), (nn, parent)
        for a, b in zip(ids4u, ids4u[1:] + (None,)):     # the line follows the upgrade table; it ends there
            assert children_4u(exe, nn, a) == ([b] if b else []), (nn, a, children_4u(exe, nn, a))
        ws = [weapons4u.weapon_4u(exe, nn, ptab, i) for i in ids4u]
        srqr = {SRQR_MODEL.get((nn, w['model']), w['model']) for w in ws}
        for w in ws:                                     # each 4U arc's sound set: its own model's, or SRQR_MODEL's
            assert sound_set_4u(nn, w['model']) == SRQR_MODEL.get((nn, w['model']), w['model']), (nn, w['model'])
        c = dict(nn=nn, standin=sid, ids4u=ids4u, first_upgrade=first_upgrade)
        if len(srqr) == 1 and srqr != {ws[0]['model']}: c['srqr'] = srqr.pop()   # one set for the whole line
        classes.append(c)
        for w in ws:
            if 'sharp' in w and w['sharp'] not in kire: kire.append(w['sharp'])
    return dict(name=NAME, materials=items_em004_01.materials(R, exe), classes=classes, status=STATUS, kire_4u=kire,
                kire_reuse=True, kire_near=KIRE_NEAR, pwl_fix=PWL_FIX, substitutes=SUBSTITUTES)


def main():
    R = RomFS(gear4u.GU_ROMFS)
    check_pwl(R, open(EXE, 'rb').read())
    s = spec(R)
    exact = []                                           # the KIRE_NEAR weapons' own 4U rows (KIRX)
    tables, texts, hooks, summary, log, kire = weapons4u.build(s, exact)
    secs, hk = weapons4u.sections(tables, texts, hooks, s['pwl_fix'], exact)
    have = set(open(weapons4u.OUT_HOOKS).read().split())
    missing = [l for l in hk.splitlines() if not set(l.split()) <= have]
    weapons4u.show(summary, log, kire, tables, hooks, s['status'])
    for short, i, name, b, r, mats, k in summary:        # elements (weapons4u.show prints statuses only)
        if 'mElement1' in b:
            print('element %-6s %3d %-24s %d:%d + %d:%d' % (short, i, name, b['mElement1'], r['mElementValue1'] * 10,
                                                           b['mElement2'], r['mElementValue2'] * 10))
        elif 'mElement' in b:
            print('element %-6s %3d %-24s %d:%d' % (short, i, name, b['mElement'], r['mElementValue'] * 10))
    print('hooks missing from module/gear_hooks.txt:', missing or 'none')
    if sys.argv[1:] == ['show']:
        return
    assert not missing, 'module/gear_hooks.txt lacks %s: run tools/weapons4u.write_hooks' % missing
    for sec in secs: print('wrote', portdata.write_section(NAME, sec, 'weapons'))


if __name__ == '__main__':
    main()
