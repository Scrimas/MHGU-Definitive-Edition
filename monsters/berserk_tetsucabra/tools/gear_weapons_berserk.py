"""gear_weapons_berserk.py : the Berserk Tetsucabra weapons (4U's lines of its materials) as records appended to GU's loaded weapon tables ->
data file sections TBLA / TXTA / KIRX of the berserk_tetsucabra entry (gen/*-weapons.sec, tools/portdata.py; read by module/gear.c).
Tables, 4U records and the rules every monster shares: tools/weapons4u.py; this file: its inputs (as the Desert Seltas'
gear_weapons_seltas.py). Facts: C = read in code / data, S = strong, G = guess.

  gear_weapons_berserk.py          write the sections (and check module/gear_hooks.txt holds the weapon class hooks)
  gear_weapons_berserk.py show     print the per-weapon summary, the tables and the hooks; write nothing

Lines (C, 4U v1.1 exe, 2026-11-10): the 4U weapons made of its materials (B.Tetsucabra Shard / Cortex / Gnawrl / Hardclaw), along the
upgrade table's child IDs (record +16, weapons4u.UPGRADE_4U): the lines on 4U models made for it (every 4U weapon of the model is made
of its materials, no GU arc has the model). One line per class (weapons4u):
    GS     Rampage Blade -> Rampage Temperline              (146 147, model 105; 4U: an upgrade of Millstone Bereaver only, so the first
                                                             is forged from its own 4U upgrade recipe's materials, the parent left out:
                                                             weapons4u first_upgrade, as Stygian's, Black Gravios', Shrouded Nerscylla's)
    HBG    Tetsu Pyrotechnus -> Tetsu Pyropinnacle          (70 71, model 48; the first has a 4U create recipe: forged from it)
    LS     Rampage Edge -> Rampage Ironsong                 (138 139, model 89; create recipe)
    GL     Rampage Cannonlance -> Rampage Firebelcher       (138 139, model 91; create recipe)
Left out (listed for review): the single weapons on models of other lines, none of them more than half its materials: LBG Ballista
Demolisher (4 of 17), DB Alated Insect+ (12 of 32), Salamanders (5 of 14), Savortooths (4 of 19), HH Naja Warning (5 of 17, Tidal
Najarala's line). No GU weapon has one of the eight names (C), so none takes a "(4U)" mark.
Data: affinity, defense, slots, rarity, price, bowgun ammo, GL shelling = the 4U records'. Raw and element = the 4U records' on GU's balance
(each class's median of GU's final level / 4U over the weapons both games have by name at 4U G rarity, weapons4u.gu_scale; raw to tens),
as Shrouded Nerscylla's and the Desert Seltas' (the user: "Skaliere ... Waffen ... wenn nötig auf MHGU Niveau"), a DEVIATION from 4U,
wanted. 4U status 4 = Blast -> GU mElement 9 (Dalamadur's spec).
Sharpness: mKireType is a byte and the table is full (C): entries GU holds take its row. The others keep their 4U row in KIRX (weapons4u
exact; module/gear.c answers GU's sharpness getter 0xf4724 with it), and mKireType holds the GU row nearest the 4U entry (kire_near: the
least sum of absolute differences over GU's own rows), the fallback, a DEVIATION at the bars' end only with a core that lacks that hook.
Stand-ins (records copied, then every 4U field set): GU has none of the 4U parents by name (Millstone Bereaver, Ratatat Drumcannon,
Accomplished Abetter, Blue Devil Opus; C), so the earlier ports' per class: GS 9, HBG 97, LS 81, GL 15 (Shrouded Nerscylla's).
Recipe items: every one is a GU item by English name (C); no substitutes.
Models (C): 4U's numbers (allocations.toml weapon_models, free in GU; GU's motion set of each number has its gNN arc), arcs from
tools/weapon4u2gu.py (build.py weapons).
Sounds (C): each 4U arc's own set (sound_set_4u): 060 / 021 / 034 / 025, all of them GU arcs: GU's arc of that number (srqr).
"""
import os, re, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MON = os.path.dirname(HERE)                         # monsters/berserk_tetsucabra
ROOT = os.path.dirname(os.path.dirname(MON))
sys.path.insert(0, os.path.join(ROOT, 'tools'))     # core converters + paths.py
sys.path.insert(0, HERE)
import paths
sys.path.insert(0, paths.GU_PY)
import arcpack, gear4u, items_berserk, portdata, weapons4u   # noqa: E402
from gear4u import EXE, EXE_BASE, RomFS, gu_arc, gmd   # noqa: E402

NAME = 'berserk_tetsucabra'
STATUS = {4: 9}                          # 4U Blast -> GU mElement 9 (Dalamadur's spec, C)
SUBSTITUTES = {}
# GU NN, GU stand-in ID, 4U parent, 4U IDs (first weapon, then each upgrade of the previous one), first_upgrade (no 4U create recipe)
LINES = [(0, 9, 17, (146, 147), True),      # Rampage Blade .. Rampage Temperline
         (4, 97, 5, (70, 71), False),       # Tetsu Pyrotechnus .. Tetsu Pyropinnacle
         (7, 81, 20, (138, 139), False),    # Rampage Edge .. Rampage Ironsong
         (9, 15, 26, (138, 139), False)]    # Rampage Cannonlance .. Rampage Firebelcher
PARENT_NAMES = {0: 'Millstone Bereaver', 4: 'Ratatat Drumcannon', 7: 'Accomplished Abetter', 9: 'Blue Devil Opus'}
OTHER_CHILDREN = {}                      # 4U children of its weapons that are not in the line (checked in spec())
PWL_FIX = []                             # every model's GU motion set has its gNN arc (check_models)
GEAR_SRC = os.path.join(ROOT, 'dump/gear_src/weapons/4u/data')
PFX = {0: 'two', 1: 'one', 2: 'ham', 3: 'lan', 4: 'hbg', 6: 'lbg', 7: 'swo', 8: 'axe', 9: 'gun', 10: 'bow',
       11: 'sou', 12: 'hue', 13: 'rod', 14: 'gaxe'}


def arc_4u(nn, model):
    """the 4U weapon arc of a model (the converted dump; LBG arcs are named hue, as the 4U RomFS: C)"""
    for pfx in (PFX[nn],) + (('hue',) if nn == 6 else ()):
        p = os.path.join(GEAR_SRC, 'pl_%s%03d.arc' % (pfx, model))
        if os.path.exists(p): return p
    raise FileNotFoundError((nn, model))


def sound_set_4u(nn, model):
    """the wave set number of the 4U weapon arc of a model (its waves are named <pfx>NNN_k)"""
    ents = arcpack.read(open(arc_4u(nn, model), 'rb').read())[1]
    sets = {re.match(r'[a-z]+(\d+)_', p.split('\\')[-1]).group(1) for p, t, d in ents if '\\wave\\' in p}
    assert len(sets) == 1, (nn, model, sets)
    return int(sets.pop())


def children_4u(exe, nn, i):
    """child weapon IDs of a 4U weapon (upgrade table record +16, 4 x u16)"""
    ctype = weapons4u.CLASS_INFO[nn][3]
    a = weapons4u.u32(exe, weapons4u.UPGRADE_4U + 4 * (ctype - 7)) + 24 * i - EXE_BASE
    return [c for c in struct.unpack_from('<4H', exe, a + 16) if c]


def check_models(R, exe, res):
    """own models: GU's motion set (pl_wNN record at the model number) has its gNN arc and no GU model arc exists at the number"""
    for nn, sid, parent, ids4u, first_upgrade in LINES:
        ms = {weapons4u.weapon_4u(exe, nn, weapons4u.CLASS_INFO[nn][2], i)['model'] for i in ids4u}
        assert len(ms) == 1, (nn, ms)
        m = ms.pop()
        pwl = res['weapon\\w%02d\\pwl\\pl_w%02d' % (nn, nn)]
        assert m < struct.unpack_from('<I', pwl, 4)[0], (nn, m)
        gg = struct.unpack_from('<I', pwl, 8 + 16 * m)[0]
        assert '/nativeNX/arc/weapon/w%02d/g%02d.arc' % (nn, gg) in R.files, (nn, m, gg)
        assert '/nativeNX/arc/weapon/w%02d/%03d.arc' % (nn, m) not in R.files, (nn, m, 'a GU model arc at our number')


def sound_arcs(R, exe):
    """[(class, model)] whose 4U sound set GU does not ship: build.py step weapons converts them (tools/wsnd4u2gu.py)"""
    out = []
    for nn, sid, parent, ids4u, first_upgrade in LINES:
        for m in sorted({weapons4u.weapon_4u(exe, nn, weapons4u.CLASS_INFO[nn][2], i)['model'] for i in ids4u}):
            s = sound_set_4u(nn, m)
            if '/nativeNX/arc/weapon/w%02d/snd/%03d.arc' % (nn, s) not in R.files:
                assert s == m, (nn, m, s)
                out.append((nn, m))
    return out


def kire_near(exe, res, kire4):
    """{4U sharpness entry: GU row} for the entries GU has no equal row of: the least sum of absolute differences over GU's own rows
    (a port's rows exist only with its package), the lower row on a tie"""
    kn, rows = weapons4u.table(res['table\\kireajiData'], weapons4u.KIRE)
    out = {}
    for i in kire4:
        v = weapons4u.KIRE.dec(exe[weapons4u.KIRE_4U + 14 * i - EXE_BASE:][:14])
        if v in rows: continue                          # kire_reuse: GU's equal row
        out[i] = min(range(kn), key=lambda r: (sum(abs(rows[r][k] - v[k]) for k in v), r))
    return out


def spec(R):
    exe = open(EXE, 'rb').read()
    t4 = gear4u.text4u('eng')
    classes, kire = [], []
    res = gu_arc(R.read('/nativeNX/loc/arc/resident.arc'))
    lres = gu_arc(R.read('/nativeNX/eng/arc/resident_eng.arc'))
    for nn, sid, parent, ids4u, first_upgrade in LINES:
        short, txt, ptab, _ = weapons4u.CLASS_INFO[nn]
        assert t4[txt + 'Name'][parent] == PARENT_NAMES[nn] and ids4u[0] in children_4u(exe, nn, parent), (nn, parent)
        g = gmd(lres['eng\\table\\weapon%02dMsgData_eng' % nn])
        gnames = {g[6 * i] for i in range(len(g) // 6)}
        assert PARENT_NAMES[nn] not in gnames, (nn, 'GU has the parent: take it as the stand-in')
        assert not [t4[txt + 'Name'][i] for i in ids4u if t4[txt + 'Name'][i] in gnames], (nn, 'a GU weapon of the same name')
        for a, b in zip(ids4u, ids4u[1:] + (None,)):     # the line follows the upgrade table; the rest is not its
            want = ([b] if b else []) + ([OTHER_CHILDREN[nn, a]] if (nn, a) in OTHER_CHILDREN else [])
            assert sorted(children_4u(exe, nn, a)) == sorted(want), (nn, a, children_4u(exe, nn, a), want)
        ws = [weapons4u.weapon_4u(exe, nn, ptab, i) for i in ids4u]
        c = dict(nn=nn, standin=sid, ids4u=ids4u, first_upgrade=first_upgrade)
        c['raw_scale'], c['elem_scale'] = weapons4u.gu_scale(nn, res, lres, t4, exe)
        print('scale %-6s raw x %.3f, element x %.3f' % (short, c['raw_scale'], c['elem_scale']))
        m0 = ws[0]['model']
        assert all(w['model'] == m0 for w in ws), (nn, [w['model'] for w in ws])
        s = sound_set_4u(nn, m0)
        if s != m0: c['srqr'] = s                        # 4U's arc holds another weapon's set: GU's arc of that number
        classes.append(c)
        for w in ws:
            if 'sharp' in w and w['sharp'] not in kire: kire.append(w['sharp'])
    mats = items_berserk.materials(NAME, R, exe)
    return dict(name=NAME, materials=mats, classes=classes, status=STATUS, kire_4u=kire, kire_reuse=True,
                kire_near=kire_near(exe, res, kire), pwl_fix=PWL_FIX, substitutes=SUBSTITUTES)


def main():
    R = RomFS(gear4u.GU_ROMFS)
    exe = open(EXE, 'rb').read()
    check_models(R, exe, gu_arc(R.read('/nativeNX/loc/arc/resident.arc')))
    show = sys.argv[1:] == ['show']
    have = set(open(weapons4u.OUT_HOOKS).read().split())
    s = spec(R)
    exact = []                                           # its kire_near weapons' own 4U rows (KIRX)
    tables, texts, hooks, summary, log, kire = weapons4u.build(s, exact)
    secs, hk = weapons4u.sections(tables, texts, hooks, s['pwl_fix'], exact)
    missing = [l for l in hk.splitlines() if not set(l.split()) <= have]
    weapons4u.show(summary, log, kire, tables, hooks, s['status'])
    print('sharpness rows nearest the 4U entries %s' % s['kire_near'])
    for nn, wid, level, row, slash in exact:
        print('own sharpness w%02d %3d Lv%d: 4U %s, GU row %d the fallback' % (nn, wid, level, slash, row))
    for short, i, nm, b, r, mats, k in summary:          # elements (weapons4u.show prints statuses only)
        if 'mElement' in b:
            print('element %-6s %3d %-24s %d:%d' % (short, i, nm, b['mElement'], r['mElementValue'] * 10))
    print('hooks missing from module/gear_hooks.txt: %s' % (missing or 'none'))
    print('sound arcs to convert:', sound_arcs(R, exe))
    if show: return
    assert not missing, 'module/gear_hooks.txt lacks %s: run tools/weapons4u.write_hooks' % missing
    for sec in secs: print('wrote', portdata.write_section(NAME, sec, 'weapons'))


if __name__ == '__main__':
    main()
