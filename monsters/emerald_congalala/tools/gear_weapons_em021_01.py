"""gear_weapons_em021_01.py : Emerald Congalala's weapons (4U's 3 lines of its materials, 12 weapons) as records appended
to GU's loaded weapon tables -> data file sections TBLA / TXTA of the emerald_congalala entry (gen/*-weapons.sec,
tools/portdata.py; read by module/gear.c). Tables, 4U records and the rules every monster shares: tools/weapons4u.py; this
file: Emerald Congalala's inputs (as Purple Gypceros' gear_weapons_em009_01.py). Facts: C = read in code / data, S =
strong, G = guess.

  gear_weapons_em021_01.py          write the sections (and check module/gear_hooks.txt holds the weapon class hooks)
  gear_weapons_em021_01.py show     print the per-weapon summary, the tables and the hooks; write nothing

Lines (C, 4U v1.1 exe, 2026-12-05: the 4U weapons whose create / upgrade recipes use its materials 411..413, 1322..1324,
along the upgrade table's child IDs), each from its first weapon of its materials to the end of its branch; standalone
lines, no GU weapon record touched, the first weapon forged from the materials of its 4U upgrade recipe (the parent left
out), every later one an upgrade:
  Bow    Jungle Bow I -> II -> III -> IV                           (28 29 124 125; parent 27 Wild Power Bow II)
  DB     Jungle Maracas -> Evergreen -> Evergreen+ -> Paradise Green (50 51 160 161; parent 49 Funky Maracas)
  HH     Jungle Bongo -> Jungle Conga -> Jungle Conga+ -> Primal Conga (49 50 128 129; parent 48 War Conga)
Left out (C): HBG Burst / Fatal Stinker (GU has its own Congalala HBG line), GL Bamboo (GU's own line), and the other
monsters' weapons with one Emerald part.
Data, sharpness and models as Purple Gypceros'. Models 24 / 4 / 15 are free in GU (check_pwl). Stand-ins (records copied,
then every 4U field set): the GU record of the 4U parent's model (C): Bow 96 Savage Wildbow (model 8), DB 114 Pink
Maracas (model 35), HH 103 War Bongo (model 4).
"""
import os, re, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MON = os.path.dirname(HERE)                         # monsters/emerald_congalala
ROOT = os.path.dirname(os.path.dirname(MON))
sys.path.insert(0, os.path.join(ROOT, 'tools'))     # core converters + paths.py
sys.path.insert(0, HERE)
import paths
sys.path.insert(0, paths.GU_PY)
import arcpack, gear4u, importlib, items_em021_01, portdata, weapons4u   # noqa: E402
from gear4u import EXE, EXE_BASE, RomFS, gu_arc, gmd   # noqa: E402

NAME = 'emerald_congalala'
STATUS = {1: 6, 3: 8}                    # 4U Poison -> GU 6 (Black Gravios' map), Sleep -> GU 8 (Gogmazios' spec, C)
# recipe items GU lacks (listed for review, the earlier ports' rules): B.Tigrex Carapace (Brute Tigrex: no GU monster)
# -> Tigrex Carapace (Monoblos' / Shrouded Nerscylla's B.Tigrex -> Tigrex)
SUBSTITUTES = {'B.Tigrex Carapace': 'Tigrex Carapace'}
# the other ports whose appended materials 4U's recipes name (their data files ship with the core, installed or not; the
# project's rule 2026-11-29): Azure Rathalos (A.Rathalos Cortex), Shrouded Nerscylla (S.Nerscylla Hardclaw)
OTHER_PORTS = (('azure_rathalos', 'items_em002_01'), ('shrouded_nerscylla', 'items_em070_01'))
# GU NN, GU stand-in ID, 4U parent (checked: its children include the line's first weapon), 4U IDs (first weapon, then
# each upgrade of the previous one), first weapon forged from its 4U upgrade recipe
LINES = [(10, 96, 27, (28, 29, 124, 125), True),    # Jungle Bow I .. IV (124 / 125: G)
         (11, 114, 49, (50, 51, 160, 161), True),   # Jungle Maracas .. Paradise Green (160 / 161: G)
         (12, 103, 48, (49, 50, 128, 129), True)]   # Jungle Bongo .. Primal Conga (128 / 129: G)
# 4U children of its weapons that are not ported (checked in spec(): every other child is the line's next weapon)
OTHER_CHILDREN = {}
SRQR_MODEL = {}                          # every 4U arc holds its own model's sound set (checked)
LABEL_4U = {}
GU_MODELS = {}                           # every model is free in GU (check_pwl)
BOW = dict(kyoku=None)
PWL_FIX = []                             # every model's GU motion set has its gNN arc (check_pwl)
GEAR_SRC = os.path.join(ROOT, 'dump/gear_src/weapons/4u/data')
PFX = {0: 'two', 1: 'one', 2: 'ham', 3: 'lan', 4: 'hbg', 6: 'lbg', 7: 'swo', 8: 'axe', 9: 'gun', 10: 'bow',
       11: 'sou', 12: 'hue', 13: 'rod', 14: 'gaxe'}
LANGS_GU = ('eng', 'fre', 'ger', 'ita', 'spa')



def arc_4u(nn, model):
    """the 4U weapon arc of a model (LBG arcs are named hue in the 4U RomFS, the Desert Seltas' arc_4u)"""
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


def check_pwl(R, exe):
    """every model's GU motion set (pl_wNN record at the model number) has its gNN arc, and no GU model arc / snd arc
    exists at our numbers (GU_MODELS: GU's model of the same number is the 4U model, its arcs exist)"""
    res = gu_arc(R.read('/nativeNX/loc/arc/resident.arc'))
    ours = {(nn, weapons4u.weapon_4u(exe, nn, weapons4u.CLASS_INFO[nn][2], i)['model'])
            for nn, sid, parent, ids4u, _ in LINES for i in ids4u}
    assert set(GU_MODELS) <= ours, GU_MODELS
    for nn, m in sorted(ours):
        pwl = res['weapon\\w%02d\\pwl\\pl_w%02d' % (nn, nn)]
        assert m < struct.unpack_from('<I', pwl, 4)[0], (nn, m)
        g = struct.unpack_from('<I', pwl, 8 + 16 * m)[0]
        assert '/nativeNX/arc/weapon/w%02d/g%02d.arc' % (nn, g) in R.files, (nn, m, g)
        gu = (nn, m) in GU_MODELS
        assert ('/nativeNX/arc/weapon/w%02d/%03d.arc' % (nn, m) in R.files) == gu, (nn, m)
        assert ('/nativeNX/arc/weapon/w%02d/snd/%03d.arc' % (nn, m) in R.files) == gu, (nn, m)
    for (nn, m), gid in GU_MODELS.items():           # the GU weapon of that model, and the 4U one of the same name
        n, rows = weapons4u.table(res[[k for k in res if k.endswith('weapon%02dBaseData' % nn)][0]],
                                  weapons4u.base_layout(nn))
        assert [r['mIndex'] for r in rows if r['mModelID'] == m] == [gid], (nn, m)


def check_names(R, exe):
    """no 4U name of its weapons is a GU weapon name of the same class (any of its three level names, MsgData 6 i + 0 /
    2 / 4), in any language, unless LABEL_4U labels it; no labelled name is one either"""
    for lang in LANGS_GU:
        lres = gu_arc(R.read('/nativeNX/%s/arc/resident_%s.arc' % (lang, lang)))
        t4 = gear4u.text4u(lang)
        for nn, sid, parent, ids4u, _ in LINES:
            g = gmd(lres['%s\\table\\weapon%02dMsgData_%s' % (lang, nn, lang)])
            gu_names = {g[6 * i + j] for i in range(len(g) // 6) for j in (0, 2, 4)}
            key = weapons4u.CLASS_INFO[nn][1]
            names = t4.get(key + 'Name') or t4.get(key + 'name')
            clash = sorted(i for i in ids4u if names[i] in gu_names)
            assert clash == sorted(i for i in ids4u if (nn, i) in LABEL_4U), (
                'a weapon name GU has too: label it (4U) as Monoblos\' GS', lang, nn, [names[i] for i in clash])
            assert not [i for i in ids4u if (nn, i) in LABEL_4U and names[i] + LABEL_4U[nn, i] in gu_names], (lang, nn)


def label_4u(text):
    """weapons4u's MsgData strings of a class (per language: name, description, three times per weapon, in the line's
    order) with LABEL_4U after the names of the weapons it names"""
    table, entry, strs = text
    m = re.fullmatch(r'weapon(\d\d)MsgData', table)
    if not m: return text
    nn = int(m.group(1))
    ids = next(ids for c, sid, parent, ids, _ in LINES if c == nn)
    if not any((nn, i) in LABEL_4U for i in ids): return text
    assert all(len(ss) == 6 * len(ids) for ss in strs), (table, [len(ss) for ss in strs])
    return table, entry, [[s + LABEL_4U.get((nn, ids[k // 6]), '') if k % 2 == 0 else s for k, s in enumerate(ss)]
                          for ss in strs]


def other_materials(R, exe):
    """the OTHER_PORTS' Materials (their items tools, by path)"""
    out = []
    for pkg, mod in OTHER_PORTS:
        sys.path.insert(0, os.path.join(ROOT, 'monsters', pkg, 'tools'))
        out.append(importlib.import_module(mod).materials(R, exe))
    return out


def kire_near(exe, res, kire4):
    """{4U sharpness entry: GU row} for the entries GU has no equal row of (the Desert Seltas' kire_near): an HR entry
    that ends below 450 takes GU's row of the same index where that row equals it up to its end (weapons4u: GU's rows
    0..47 are 4U's HR entries carried to 450; every bar 4U shows is then GU's, no KIRX row), else the least sum of
    absolute differences (the lower row on a tie)"""
    kn, rows = weapons4u.table(res['table\\kireajiData'], weapons4u.KIRE)
    out = {}
    for i in kire4:
        v = weapons4u.KIRE.dec(exe[weapons4u.KIRE_4U + 14 * i - EXE_BASE:][:14])
        if v in rows: continue
        vals = tuple(v.values())
        if vals[-1] < 450 and i < kn and tuple(min(x, vals[-1]) for x in rows[i].values()) == vals:
            out[i] = i
            continue
        out[i] = min(range(kn), key=lambda r: (sum(abs(rows[r][k] - v[k]) for k in v), r))
    return out


def spec(R):
    exe = open(EXE, 'rb').read()
    check_names(R, exe)
    res = gu_arc(R.read('/nativeNX/loc/arc/resident.arc'))
    lres = gu_arc(R.read('/nativeNX/eng/arc/resident_eng.arc'))
    t4 = gear4u.text4u('eng')
    classes, kire = [], []
    for nn, sid, parent, ids4u, first_upgrade in LINES:
        ptab = weapons4u.CLASS_INFO[nn][2]
        assert parent is None or ids4u[0] in children_4u(exe, nn, parent), (nn, parent)
        for a, b in zip(ids4u, ids4u[1:] + (None,)):     # the line follows the upgrade table; the rest is not ported
            want = ([b] if b else []) + list(OTHER_CHILDREN.get((nn, a), ()))
            assert sorted(children_4u(exe, nn, a)) == sorted(want), (nn, a, children_4u(exe, nn, a), want)
        ws = [weapons4u.weapon_4u(exe, nn, ptab, i) for i in ids4u]
        for w in ws:                                     # each 4U arc's sound set: its own model's
            assert sound_set_4u(nn, w['model']) == SRQR_MODEL.get((nn, w['model']), w['model']), (nn, w['model'])
        c = dict(nn=nn, standin=sid, ids4u=ids4u, first_upgrade=first_upgrade)
        c['raw_scale'], c['elem_scale'] = weapons4u.gu_scale(nn, res, lres, t4, exe)
        if nn == 10: c['bow'] = BOW
        print('scale %-6s raw x %.3f, element x %.3f' % (weapons4u.CLASS_INFO[nn][0], c['raw_scale'], c['elem_scale']))
        classes.append(c)
        for w in ws:
            if 'sharp' in w and w['sharp'] not in kire: kire.append(w['sharp'])
    return dict(name=NAME, materials=[items_em021_01.materials(R, exe)] + other_materials(R, exe), classes=classes, status=STATUS, kire_4u=kire,
                kire_reuse=True, kire_near=kire_near(exe, res, kire), pwl_fix=PWL_FIX, substitutes=SUBSTITUTES)


def main():
    R = RomFS(gear4u.GU_ROMFS)
    check_pwl(R, open(EXE, 'rb').read())
    s = spec(R)
    exact = []                                           # the kire_near weapons' own 4U rows (KIRX)
    tables, texts, hooks, summary, log, kire = weapons4u.build(s, exact)
    texts = [label_4u(t) for t in texts]
    secs, hk = weapons4u.sections(tables, texts, hooks, s['pwl_fix'], exact)
    have = set(open(weapons4u.OUT_HOOKS, encoding='utf-8').read().split())
    missing = [l for l in hk.splitlines() if not set(l.split()) <= have]
    weapons4u.show(summary, log, kire, tables, hooks, s['status'])
    print('sharpness rows nearest the 4U entries %s' % s['kire_near'])
    for nn, wid, level, row, slash in exact:
        print('own sharpness w%02d %3d Lv%d: 4U %s, GU row %d the fallback' % (nn, wid, level, slash, row))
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
