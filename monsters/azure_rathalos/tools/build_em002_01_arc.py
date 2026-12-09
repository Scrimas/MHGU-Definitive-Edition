"""build_em002_01_arc.py : build nativeNX/arc/enemy/em002_01.arc (Azure Rathalos = GU Rathalos variant 1, ID 0x102) +
its data file section FILE.

  build_em002_01_arc.py      build, verify, then write (paths in monsters/azure_rathalos/):
      romfs/nativeNX/arc/enemy/em002_01.arc
      tools/em002_01_manifest.json         (51 manifest fields, file IDs, sources)
      gen/FILE.sec                         (data file section FILE: manifest + file table, tools/portdata.py)

Layout = GU's own variant arcs (em002_02, Silver Rathalos): the variant's own files under enemy\\em002\\em002_01\\...,
the files it shares with variant 0 under em002_00's paths and file IDs. GU's class uEm001_00 runs it (species byte 2,
variant byte 1). 4U runs Azure Rathalos on the Rath class uEm001 with Rathalos' files (C, the phase-1
study 2026-12-01): em004.arc ships 97 of its 103 files byte for byte from em002.arc (motions, camera, MEFs, every
effect, sounds, AI table em001_cmd), and em004's attackdata, hitsize, cambodydata and visibility rows equal em002's.
His own:
  own (model: GU Rathalos' in his 4U colours, gu_model() below; the rest converted from MH4U em004.arc / em_data.arc):
      mod\\em002_01 MOD + MRL              GU em002_00's (4U em004's model = em002's, C), texture paths his; his 4U
                                           shine compared with Rathalos' (shine(): one factor of 4U's
                                           fMaterialStdSpecular.w, applied when it is not 1)
      mod\\em002_01_BM                     his 4U colours on GU em002_00's albedo detail (recolour_em002_01.py)
      mod\\em002_01_BM+A, _NM_MIRROR       GU em002_00's specular and normal maps under his paths
      mod\\em002_01 XFS                    GU em002_00's parts states (his 4U rows = em002's, C)
      dt_tune\\em002_01_dttune             GU em002_00's with 4U em004's values where 4U em002 and em004 differ
                                           (Tigerstripe's rule: GU's retunes of 4U Rathalos sit at other bytes, C), also
                                           in the blocks dt_convert leaves as GU's (tune_em002_01.py)
      (dtbase: 4U em002's and em004's convert alike, C: GU em002_00's stays shared, no own file)
      dt_base\\em002_01_dtbparts           GU em002_00's with his 4U eating cost 20 at +0x40 (object +196, read by
                                           0x9cf7c from his 1/6 cf62b4; GU keeps one per variant arc, C: Rathalos 30,
                                           Silver and Dreadking 15 = 4U em 6's; 4U 0x6defe4: 20 for em 3 / 4)
      body_data\\em002_01_bodydata         GU em002_00's with 4U em004's bytes where 4U em002's and em004's
                                           conversions differ (bodydata(): asserted)
      mot\\em002_01_4                      GU em002_00_4 + 4U's 0x407 (GU Silver's tracks, 4U events;
                                           effects_em002_01.py)
      hagi\\hagi_s0..s4_em002_01           carves: 4U High tables in s2, G in s4, GU's filler in s0 / s1 / s3
      shell\\em\\em002_01_shell00 / _01    his copies of GU Rathalos' families 87 / 93 with the kinds GU posts for
                                           variant 1 (shots_em002_01.py), no manifest field: file IDs after the fields'
                                           (EXTRA_ORDER), swapped in for his posts (module/em002_01.c, the core's
                                           module/shellswap.c)
      area_link / area_eat / map_info /    GU em002_00's with map 24 (the Heaven's Mount alias) from 4U em004's stage-5
      area_select (em002_01)               data (tools/routes_hm.py, AREA_FIELDS below; 2026-12-01), file IDs after the
                                           shell families' (AREA_ORDER)
  phase 3 (2026-12-01; IDs after the area files, AREA_ORDER):
      cmd_tbl\\em002_01_cmdtbl             GU em001_00_cmdtbl with 4U's no-target think (g0 s1) of the Rath ports' quest
                                           stages (monsters/pink_rathian/tools/ai_em001_01.py)
      PSL of bank 4                        GU em002_00's + GU Silver's 0x407 entry (GU's ground dust;
                                           effects_em002_01.py)
      effect\\pel\\em\\em002_01u            GU em002_00u + the frenzy aura records (tools/frenzy_arc.py add_aura)
      mod (frenzy layer)                   4U em004's frenzy meshes (groups 50 / 51), textures and material entries on
                                           GU's model (frenzy_model, tools/frenzy_arc.py build), hidden in every state
  shared, GU em002_00 (original paths + file IDs): motion banks 0..3, camera, sounds, PEL c (and u for the shells),
      PSLs 0..3, shells, attack / hit / cambody data, dou mou ka, area data off Heaven's Mount.
Inputs besides the arcs: dump/converted/em004/dt_*/ (build.py step dt).
"""
import json, os, re, struct, sys, zlib

HERE = os.path.dirname(os.path.abspath(__file__))
MON = os.path.dirname(HERE)                         # monsters/azure_rathalos
ROOT = os.path.dirname(os.path.dirname(MON))
sys.path.insert(0, os.path.join(ROOT, 'tools'))     # core converters + paths.py
import paths
sys.path.insert(0, paths.GU_PY)
from romfs import RomFS
import alloc, arcpack, emdata4u, frenzy_arc, lmt, mod as modlib, mrl, portdata, tex

NAME = 'azure_rathalos'
ALLOC = alloc.monster(NAME)
FILE_ID_BASE, FILE_ID_LAST = ALLOC['file_ids']      # IDs served by the module (allocations.toml)
SRC_4U = os.path.join(ROOT, 'dump/romfs/data/em004.arc')
SRC_4U_PARENT = os.path.join(ROOT, 'dump/romfs/data/em002.arc')
GU_ARC = '/nativeNX/arc/enemy/em002_00.arc'
OUT_ARC = os.path.join(MON, 'romfs/nativeNX/arc/enemy/em002_01.arc')
OUT_JSON = os.path.join(HERE, 'em002_01_manifest.json')
MODULE_C = os.path.join(MON, 'module', 'em002_01.c')
FILES_TABLE = 0x1732A68          # registry index -> manifest (51 x s32 file IDs)
FILEID_TABLE = 0x15A0CE0         # file ID -> (path hash, type hash), 8 B, entry = ID
SHELL_TABLE_GOT = 0x48C404 + 0x13B1450   # GU shell table pointer (0x48c388: rows of 12 B {class, param DTI, file ID})
T = dict(MOD=0x58A15856, MRL=0x2749C8A8, TEX=0x241F5DEB, XFS=0x7CD0E77E, LMT=0x76820D81, SHELL=0x4AA69872)
P4 = 'enemy\\em004\\'            # 4U Azure Rathalos' own paths
P0 = 'enemy\\em002\\em002_00\\'  # GU variant 0
P = 'enemy\\em002\\em002_01\\'   # ours
# manifest fields with our own file: IDs are given in this order (append only: IDs never move once shipped)
OWN_ORDER = [0, 1, 3, 33, 32, 34, 30, 8, 46, 47, 48, 49, 50]    # 1 = the tail model (cut slot 0)
EXTRA_ORDER = ['shell00', 'shell01']   # own files without a manifest field, IDs after the fields' (append only): his
                                       # shell families' defs (module/em002_01.c AR_SHELL00_FILE / AR_SHELL01_FILE)
# His area files (fields 40 area_link, 41 area_eat, 42 map_info, 43 area_select): GU em002_00's with map 24 (the
# Heaven's Mount alias, maps/heavens_mount) from 4U em004's stage-5 data (tools/routes_hm.py, Pink Rathian's way); GU's
# map-24 records of em002_00 are the Ruined Pinnacle's. Sleep 8 / eat 6 = uEm001 slot 66 0x6ec464 on stage 5, no
# species test (C, tools/frenzy_arc.py HEAVENS_MOUNT); the four files equal the same build from 4U em002 (C).
# Every other map's records stay GU Rathalos' (the Volcanic Hollow's). Their IDs
# come after the shell families' (AREA_ORDER), so AR_SHELL00_FILE / AR_SHELL01_FILE keep theirs
AREA_FIELDS = {40: 'area_link', 41: 'area_eat', 42: 'map_info', 43: 'area_select'}
AREA_ORDER = [40, 41, 42, 43,
              37,                # his AI table (Pink Rathian's tools/ai_em001_01.py, phase 3), after the area files
              22,                # his bank-4 PSL (GU's + Silver's 0x407 dust entry, effects_em002_01.py, phase 3)
              17]                # his PEL u with the frenzy aura (frenzy_model, add_aura; phase 3)
HM_SLEEP, HM_EAT = [8], [6]
# His Volcanic Hollow (GU map 12) area records from 4U em004's stage-15 data (tools/routes_native.py, 2026-12-06:
# every area change as in 4U); sleep 9 / eat 8 = uEm001 slot 66 0x6ec464 on stage 15 (C).
NATIVE_MAPS = [(15, [9], [8])]                # [(4U stage, sleep, eat)]
EM_4U = 4
DT_DIR = os.path.join(ROOT, 'dump/converted/em004')            # build.py step dt
# His look: in 4U Azure Rathalos IS Rathalos' model with other albedo maps (C: recolour_em002_01.py), so he is built as
# Capcom built Silver Rathalos, on GU's Rathalos: GU em002_00's MOD, MRL (lighting, normal and specular maps) and XFS
# under his paths, its albedo map in his own 4U colours with GU's luminance detail (tools/recolour_gu.py). DEVIATION
# from his 4U textures (GU's resolution and painted detail), as Pink Rathian's; his colours stay 4U's.
OWN_TEX = ('em002_00_NM_MIRROR', 'em002_00_BM', 'em002_00_BM+A')   # GU's arc order
TEX_FMT = {0x17: 'bc3', 0x13: 'bc1'}                                # GU TEX format -> tex.encode_gu name
COST_AT, COST_GU, COST_4U = 0x40, 30.0, 20.0                        # dtbparts: eating cost (docstring)
BODY_FIELD, DTBPARTS_FIELD = 30, 34


def phash(path):
    return zlib.crc32(path.encode('ascii')) ^ 0xFFFFFFFF


def manifest_of(img, index):
    return list(struct.unpack_from('<51i', img, struct.unpack_from('<I', img, FILES_TABLE + 4 * index)[0]))


def fileid_entry(img, fid):
    return struct.unpack_from('<II', img, FILEID_TABLE + 8 * fid)


def shared_4u(S, notes):
    """assert what lets the other files stay GU Rathalos': em004.arc's other files equal em002.arc's, and the 4U attack
    / hit / cambody data and visibility rows of em002 and em004 are equal (bodydata: bodydata() below)"""
    _, s2 = arcpack.read(open(SRC_4U_PARENT, 'rb').read())
    g2 = {(p, t): d for p, t, d in s2}
    own = sorted({p for p, t in S if p.startswith(P4) or 'em004' in p})
    shared = [(k, d) for k, d in S.items() if not k[0].startswith(P4) and 'em004' not in k[0]]
    assert shared and all(g2.get(k) == d for k, d in shared), 'em004.arc no longer ships em002.arc\'s files'
    d2, d4 = emdata4u.load_4u('em002'), emdata4u.load_4u('em004')
    for name, conv in (('attackdata', lambda d: emdata4u.attackdata(d['etd'])),
                       ('hitsize', lambda d: emdata4u.hitsize(d['etd'])),
                       ('cambodydata', lambda d: emdata4u.bodydata(d['emd'], 9)),
                       ('visibility rows', lambda d: emdata4u.part_rows(d['emd']))):
        assert conv(d2) == conv(d4), name + ' of em002 and em004 differ: convert it too'
    notes.append('4U em004.arc: %d files = em002.arc\'s (motions, camera, Rathalos\' effects, sounds, AI table), own: '
                 '%s; attackdata / hitsize / cambodydata / visibility rows = em002\'s' % (len(shared), own))


def spec_w(d4):
    """{4U material name hash: CBMaterialStd fMaterialStdSpecular.w} of a 4U MRL"""
    r, out = mrl.read(d4), {}
    lay = mrl.cb_layout(0x20, 'CBMaterialStd')['fMaterialStdSpecular'][0]
    for m in r['mats']:
        for n, k, v in m['params']:
            if k == 1 and n == 'CBMaterialStd':
                out[m['name']] = struct.unpack_from('<f', m['block'], v + 4 * lay + 12)[0]
    return out


def shine(d, factor, mats):
    """GU MRL d with the $Globals fSpecularColor (rgb) of its materials named in mats (hashes) times factor (Capcom's
    mapping of 4U's fMaterialStdSpecular rgb x w, tools/mrl_anim.py TRACK_MAP; Pink Rathian's shine) -> (bytes,
    {material hash: (old, new)})"""
    out, r, done = bytearray(d), mrl.read(d), {}
    off = mrl.cb_layout(0x22, '$Globals')['fSpecularColor'][0]
    for k, m in enumerate(r['mats']):
        if m['name'] not in mats: continue
        pl = m['words'][13]
        cbs = [v for n, kind, v in m['params'] if kind == 1 and n == '$Globals']
        assert len(cbs) == 1, ('material without one $Globals block', hex(m['name']))
        at = pl + cbs[0] + 4 * off
        old = struct.unpack_from('<3f', out, at)
        new = tuple(x * factor for x in old)
        struct.pack_into('<3f', out, at, *new)
        done[m['name']] = (tuple(round(x, 3) for x in old), tuple(round(x, 3) for x in new))
    return bytes(out), done


def frenzy_model(notes):
    """{(path, type): data}: GU em002_00's body MOD / MRL / XFS with 4U em004's frenzy layer (4U groups 50 / 51: the
    frenzy add glow and the frenzy eye) and the textures it adds, under GU's paths: tools/frenzy_arc.py build (the
    frenzy package's code for GU's Rathalos, its em002_15.arc) run on his 4U em instead of em002, as Black Diablos'
    frenzy_model (C: 4U em004's overlay mesh and its two textures differ from em002's, the frenzy material
    animations are equal; his MEF family is em001_0, shipped in em004.arc). Phase 3, 2026-12-01: 4U frenzies
    him in m10613 / m10617 (state 2) and m11012 (state 1)."""
    frenzy_arc.SPECIES['em002_00'], frenzy_arc.EFFECT_FAMILY[4] = 4, 1
    try:
        data, fnotes = frenzy_arc.build('em002_00')
    finally:
        frenzy_arc.SPECIES['em002_00'] = 2
    notes += ['frenzy model: ' + n for n in fnotes if n.startswith(('GU material', 'frenzy', 'overlay'))]
    stem = P0 + 'mod\\em002_00'
    gu = {(p, t) for p, t, _ in arcpack.read(RomFS(paths.GU_ROMFS).read(GU_ARC))[1]}
    return {(p, t): d for p, t, d in arcpack.read(data)[1]
            if (p, t) in ((stem, T['MOD']), (stem, T['MRL']), (stem, T['XFS'])) or
            (t == T['TEX'] and p.startswith(P0) and (p, t) not in gu)}


def gu_model(rom, S4, S2, notes, fz=None):
    """GU em002_00's model files under his paths (P), in GU's arc order (textures before MRL and MOD: a model fetches
    them by path while it loads; Black Diablos 0.2.3 was drawn white without it), the albedo map in his 4U colours
    (recolour_em002_01.py), the MRLs' lighting with his 4U shine where it is not Rathalos'. The MRL names textures by
    path; ours swaps em002_00 for em002_01 (same length)."""
    sys.path.insert(0, HERE)
    import recolour_em002_01
    recoloured = recolour_em002_01.build(rom, notes)
    # his 4U shine: fMaterialStdSpecular.w of every 4U material, em004 against em002 (one factor, asserted)
    ratios, shiny = set(), set()
    for suf in ('', '_tail'):
        w2 = spec_w(S2[(P4.replace('em004', 'em002') + 'mod\\em002' + suf, T['MRL'])])
        w4 = spec_w(S4[(P4 + 'mod\\em004' + suf, T['MRL'])])
        assert set(w2) == set(w4) and all(w2[h] or not w4[h] for h in w2), 'em002 / em004 materials differ'
        ratios |= {round(w4[h] / w2[h], 4) for h in w2 if w2[h]}
        shiny |= {h for h in w2 if w2[h]}
    assert len(ratios) == 1, ('4U em004\'s shine is no longer one factor of em002\'s', ratios)
    factor = ratios.pop()
    old, new = (P0 + 'mod\\em002_00').encode('ascii'), (P + 'mod\\em002_01').encode('ascii')
    out = []
    fz = fz or {}
    ftex = [p for p, t in fz if t == T['TEX']]
    allowed = set(OWN_TEX) | {q.split('\\')[-1] for q in ftex}
    for p, t, d in arcpack.read(rom.read(GU_ARC))[1]:
        if not p.startswith(P0 + 'mod\\') or t not in (T['TEX'], T['MRL'], T['MOD']): continue
        name = p.split('\\')[-1]
        d = fz.get((p, t), d)                    # the body MOD / MRL with the frenzy layer (frenzy_model)
        if t == T['MRL'] and (p, t) in fz:       # the frenzy layer's textures before the MRL that names them
            for q in ftex:
                out.append((q.replace(P0, P).replace('em002_00', 'em002_01'), T['TEX'], fz[(q, T['TEX'])]))
        if t == T['TEX']:
            assert name in OWN_TEX, ('GU em002_00 has another model texture', name)
            if name in recoloured:
                h = tex.parse(d)
                d = tex.encode_gu(recoloured[name], TEX_FMT[h['fmt']])
                assert tex.parse(d)['width'] == h['width'] and tex.parse(d)['mips'] == h['mips'], name
        elif t == T['MRL']:
            r = mrl.read(d)
            assert {q.split('\\')[-1] for th, q in r['textures'] if q} <= allowed, r['textures']
            d = d.replace(old, new)
            if factor != 1.0:
                d, done = shine(d, factor, shiny)
                notes.append('shine %s: fSpecularColor x %.2f %s' % (name, factor, sorted(done.values())))
            assert b'em002_00' not in d and [q for th, q in mrl.read(d)['textures']] == [
                q.replace('em002_00', 'em002_01') for th, q in r['textures']]
        else:
            assert b'em002_00' not in d, 'a GU MOD names a path'
        out.append((p.replace(P0, P).replace('em002_00', 'em002_01'), t, d))
    kinds = [t for _, t, _ in out]
    assert len(out) == len(OWN_TEX) + len(ftex) + 4 and kinds.index(T['MRL']) > max(
        i for i, t in enumerate(kinds) if t == T['TEX'])
    assert set(recoloured) == {'em002_00_BM'}, sorted(recoloured)
    notes.append('model: GU em002_00 MOD / MRL / textures under em002_01 paths (GU\'s entry order), albedo map %s in '
                 'his 4U colours; 4U shine em004 / em002 = %s on every shiny material%s' % (
                     sorted(recoloured), factor, '' if factor != 1.0 else ' (Rathalos\': GU\'s lighting kept)'))
    return out


def parts_xfs(gu_xfs, groups, notes):
    """GU em002_00's parts states for its own model's mesh groups (his 4U rows = em002's, asserted in shared_4u)"""
    r, states = emdata4u.parse_xfs_states(gu_xfs)
    data, nobj = emdata4u.xfs_states(states)
    assert data == gu_xfs[r:], 'XFS round trip differs: emdata4u.xfs_states no longer matches GU files'
    unnamed = sorted(set(groups) - {g for st in states for g, _ in st})
    assert not unnamed, 'em002_00 groups without a GU state: %s' % unnamed
    notes.append('parts states: %d (GU em002_00\'s, its model\'s groups %s)' % (len(states), groups))
    return gu_xfs


# GU-retuned floats where 4U em002 and em004 differ: scaled by em004 / em002 (Red Khezu's and Pink Rathian's "MHGU
# level" rule). dttune 0x1b2: etd word 14 (rage: u16 time at 0x1b0, then four f32 multipliers), the first multiplier,
# 4U Rathalos 1.2 -> GU 1.18, 4U Azure 1.25 (C: the only bytes GU retuned in the block; its other three and the time
# are 4U's)
SCALE_F32 = {'dt_tune': (0x1b2,)}


def dt_merge(gu, c2, c4, kind, notes):
    """GU's file with 4U em004's value at every byte where the conversions of 4U em002 and em004 differ (Tigerstripe's
    rule; Black Gravios' dttune): GU retuned 4U Rathalos at other bytes only (asserted), but for SCALE_F32, so his
    values sit on GU's balance"""
    assert len(gu) == len(c2) == len(c4), (kind, 'sizes differ')
    delta = [i for i in range(len(gu)) if c2[i] != c4[i]]
    retuned = [i for i in range(len(gu)) if gu[i] != c2[i]]
    scale = SCALE_F32.get(kind, ())
    both = sorted(set(delta) & set(retuned))
    assert all(any(o <= i < o + 4 for o in scale) for i in both), (
        kind, 'GU retuned a byte where em002 and em004 differ: scale it', both)
    out = bytearray(gu)
    for i in delta: out[i] = c4[i]
    scaled = []
    for o in scale:
        g, a, b = (struct.unpack_from('<f', x, o)[0] for x in (gu, c2, c4))
        assert g != a and a != b, (kind, hex(o), g, a, b)
        struct.pack_into('<f', out, o, g * b / a)
        scaled.append('%#x %.3g (4U %.3g -> %.3g) -> %.4g' % (o, g, a, b, g * b / a))
    notes.append('%s: GU em002_00 + %d bytes of 4U em002 -> em004 differences %s; GU\'s retunes of 4U Rathalos kept '
                 '(%d bytes), scaled where both meet: %s' % (kind, len(delta), [hex(i) for i in delta][:48],
                                                             len(retuned), scaled))
    return bytes(out), delta


BODY_DELTA = [16 + 4 * 44 + 6]   # record 4's hitzone row byte (bone 144), the one bodydata byte em002 / em004 differ in


def bodydata(gu, notes):
    """GU em002_00's bodydata with 4U em004's bytes where 4U em002's and em004's conversions differ (C: record 4's
    hitzone row, emd word 8 +182: 4 -> 7, as GU's Silver), GU's retunes elsewhere kept"""
    c2 = emdata4u.bodydata(emdata4u.load_4u('em002')['emd'], 8)
    c4 = emdata4u.bodydata(emdata4u.load_4u('em004')['emd'], 8)
    out, delta = dt_merge(gu, c2, c4, 'bodydata', notes)
    assert delta == BODY_DELTA and out[delta[0]] == 7, ('bodydata: more than record 4\'s hitzone row', delta,
                                                        [out[i] for i in delta])
    return out


def dtbparts(gu, notes):
    """GU em002_00's dtbparts with his 4U eating cost (docstring)"""
    assert struct.unpack_from('<f', gu, COST_AT)[0] == COST_GU, 'GU em002_00_dtbparts: no eating cost 30 at +0x40'
    out = bytearray(gu)
    struct.pack_into('<f', out, COST_AT, COST_4U)
    notes.append('dtbparts: GU em002_00\'s, eating cost at %#x %.0f -> %.0f (4U 0x6defe4, em 4)' % (
        COST_AT, COST_GU, COST_4U))
    return bytes(out)


def shots_check(img, extra_ids, families):
    """module/em002_01.c names his families by GU shell row and file ID: they must be this build's"""
    import shots_em002_01
    src = open(MODULE_C, encoding='utf-8').read()
    num = lambda name: int(re.search(r'#define %s\s+(0x[0-9a-f]+|\d+)u' % name, src).group(1), 0)
    assert num('AR_SHELL00_FILE') == extra_ids['shell00'], 'em002_01.c AR_SHELL00_FILE != 0x%x' % extra_ids['shell00']
    assert num('AR_SHELL01_FILE') == extra_ids['shell01'], 'em002_01.c AR_SHELL01_FILE != 0x%x' % extra_ids['shell01']
    tab = struct.unpack_from('<I', img, SHELL_TABLE_GOT)[0]
    for name, macro in (('shell00', 'AR_FAM00_ID'), ('shell01', 'AR_FAM01_ID')):
        row = num(macro)
        assert row == shots_em002_01.SHELL_ID[name]
        _, dti, fid = struct.unpack_from('<3I', img, tab + 12 * row)
        assert fileid_entry(img, fid) == (phash(shots_em002_01.FAM[name][0]), T['SHELL']), \
            ('GU shell table row %d is not %s' % (row, shots_em002_01.FAM[name][0]))
        assert families[name][-1][:2] == (shots_em002_01.FAM[name][1], T['SHELL'])


def main():
    img = open(paths.GU_MAIN, 'rb').read()
    rom = RomFS(paths.GU_ROMFS)
    _, src = arcpack.read(open(SRC_4U, 'rb').read())
    S = {(p, t): d for p, t, d in src}
    S2 = {(p, t): d for p, t, d in arcpack.read(open(SRC_4U_PARENT, 'rb').read())[1]}
    _, gents = arcpack.read(rom.read(GU_ARC))
    notes = []
    ghash = {(phash(p), t): (p, t) for p, t, _ in gents}
    gman = manifest_of(img, ALLOC['donor_index'])
    G = {(p, t): d for p, t, d in gents}
    gfile = lambda k: G[ghash[fileid_entry(img, gman[k])]]          # GU em002_00's file of manifest field k
    shared_4u(S, notes)

    # ---- our own files
    own, ents = {}, []
    sys.path.insert(0, HERE)
    fz = frenzy_model(notes)
    ents += gu_model(rom, S, S2, notes, fz)
    own[0] = (P + 'mod\\em002_01', T['MOD'])
    own[1] = (P + 'mod\\em002_01_tail', T['MOD'])
    m0 = modlib.parse(fz[(P0 + 'mod\\em002_00', T['MOD'])])
    groups = sorted({x['group'] for x in m0['mesh_list']})
    ents.append((P + 'mod\\em002_01', T['XFS'], parts_xfs(fz[(P0 + 'mod\\em002_00', T['XFS'])], groups, notes)))
    own[3] = (P + 'mod\\em002_01', T['XFS'])
    conv = lambda d, f: open(os.path.join(DT_DIR, d, f), 'rb').read()
    import effects_em002_01, shots_em002_01, tune_em002_01
    for k, f, kind in ((33, 'dttune.bin', 'dt_tune'), (32, 'dtbase.bin', 'dt_base')):
        typ = ghash[fileid_entry(img, gman[k])][1]
        data, delta = dt_merge(gfile(k), conv('dt_em002', f), conv('dt_em004', f), kind, notes)
        if not delta:                    # 4U em002 and em004 convert alike (dtbase, C): GU em002_00's stays shared
            assert data == gfile(k)
            notes.append('%s: 4U em002 and em004 convert alike: GU em002_00\'s file kept (shared, its file ID)' % kind)
            continue
        if k == 33: data = tune_em002_01.unconverted_blocks(data, notes)
        ents.append(('enemy\\%s\\em002_01_%s' % (kind, kind.replace('_', '')), typ, data))
        own[k] = ('enemy\\%s\\em002_01_%s' % (kind, kind.replace('_', '')), typ)
    for k, path, fn in ((DTBPARTS_FIELD, 'enemy\\dt_base\\em002_01_dtbparts', dtbparts),
                        (BODY_FIELD, 'enemy\\body_data\\em002_01_bodydata', bodydata)):
        typ = ghash[fileid_entry(img, gman[k])][1]
        ents.append((path, typ, fn(gfile(k), notes)))
        own[k] = (path, typ)
    files, fields = effects_em002_01.effects(rom, gfile, notes)
    ents += files
    own.update(fields)
    import hagi_em002_01                 # carves: 4U High tables in s2, G in s4, GU's filler in s0 / s1 / s3
    for k, data in hagi_em002_01.files().items():
        path, typ = 'enemy\\hagi\\hagi_s%d_em002_01' % (k - 46), ghash[fileid_entry(img, gman[k])][1]
        ents.append((path, typ, data))
        own[k] = (path, typ)
    notes.append('carves: 4U em004 High / G tables in hagi s2 / s4 (tools/hagi_em002_01.py)')
    import routes_hm                     # his Heaven's Mount area data (AREA_FIELDS above)
    cmd = [d for (p, t), d in S.items() if re.search(r'\\data\\em\d{3}_cmd$', p)]
    assert len(cmd) == 1, '4U em004.arc: %d AI tables' % len(cmd)
    area = routes_hm.area_files(rom, EM_4U, cmd[0], {kind: gfile(k) for k, kind in AREA_FIELDS.items()},
                                HM_SLEEP, HM_EAT, notes, gu_em='em002_00')   # his donor's move types (area_act_tbl)
    import routes_native                 # her / his 4U areas on GU's own maps (NATIVE_MAPS)
    area, _ = routes_native.area_files(rom, EM_4U, cmd[0], area, NATIVE_MAPS, 'em002_00', notes)
    # his AI table: GU's with 4U's no-target think (g0 s1) of the two Rath ports' quest stages (Pink Rathian's tool:
    # 4U's em001_cmd is one table for em 1..6 and GU's em001_00_cmdtbl one for every Rath arc, so both variants' tables
    # are built alike; AI condition 9 = the species picks his Rathalos cases)
    sys.path.insert(0, os.path.join(ROOT, 'monsters', 'pink_rathian', 'tools'))
    import emc, ai_em001_01
    path = 'enemy\\cmd_tbl\\em002_01_cmdtbl'
    assert ghash[fileid_entry(img, gman[37])] == ('enemy\\cmd_tbl\\em001_00_cmdtbl', ai_em001_01.EMC_TYPE)
    ents.append((path, ai_em001_01.EMC_TYPE, ai_em001_01.cmdtbl(
        gfile(37), cmd[0], img[emc.LEN_TABLE:emc.LEN_TABLE + emc.LEN_COUNT], notes, path)))
    own[37] = (path, ai_em001_01.EMC_TYPE)
    typ = ghash[fileid_entry(img, gman[17])][1]
    assert ghash[fileid_entry(img, gman[17])][0] == 'effect\\pel\\em\\em002_00u', (
        'GU em002_00 field 17 is not its PEL u')
    ents.append(('effect\\pel\\em\\em002_01u', typ, gfile(17)))     # the aura goes in below (add_aura)
    own[17] = ('effect\\pel\\em\\em002_01u', typ)
    for k, kind in AREA_FIELDS.items():
        gp, typ = ghash[fileid_entry(img, gman[k])]
        assert gp == 'enemy\\%s\\em002_00' % kind, (k, gp)
        ents.append(('enemy\\%s\\em002_01' % kind, typ, area[kind]))
        own[k] = ('enemy\\%s\\em002_01' % kind, typ)

    # ---- the shared GU em002_00 files: everything but what ours replace and em002_00's model (MOD, MRL, textures)
    replaced = {ghash[fileid_entry(img, gman[k])] for k in own if gman[k] != -1}
    drop = replaced | {(p, t) for p, t, _ in gents if p.startswith(P0 + 'mod\\')}
    while True:                                  # a file a kept one names by path stays
        kept = [(p, t, d) for p, t, d in gents if (p, t) not in drop]
        named = {(p, t) for p, t in drop if any(p.encode('ascii') in kd for _, _, kd in kept)}
        if not named: break
        for p, t in sorted(named):
            notes.append('kept %s although replaced: named by %s' % (p, [kp for kp, _, kd in kept
                                                                         if p.encode('ascii') in kd][:4]))
        drop -= named
    ents += kept
    notes.append('shared from em002_00: %d files kept, %d dropped (replaced or its model)' % (len(kept), len(drop)))
    # the frenzy aura and start effects (module/frenzy.c) in his own PEL u, after the shared files (Black Diablos' way:
    # tools/frenzy_arc.py add_aura ships only the aura files the arc lacks; MEF family em001_0, in 4U em004.arc)
    ents, aura_notes = frenzy_arc.add_aura('em002_01', 1, SRC_4U, ents)
    notes += aura_notes
    # ---- his shell families after GU's kept files (their defs name GU's PEL / sound files, kept above)
    families = shots_em002_01.families(rom, gents, notes)
    for name in EXTRA_ORDER:
        ents += families[name]
    extras = {name: families[name][-1][:2] for name in EXTRA_ORDER}

    # ---- manifest: own fields -> our IDs (field order: IDs only ever grow), the rest = em002_00's IDs
    new_files, manifest, src_of = [], list(gman), {}
    assert set(own) <= set(OWN_ORDER) | set(AREA_ORDER), 'add new own fields at the end of AREA_ORDER: %s' % (
        set(own) - set(OWN_ORDER) - set(AREA_ORDER))
    for k in [k for k in OWN_ORDER if k in own]:
        fid = FILE_ID_BASE + len(new_files)
        assert fid <= FILE_ID_LAST, 'file IDs past the allocations.toml range: widen file_ids'
        new_files.append((fid,) + own[k])
        manifest[k] = fid
        src_of[k] = 'GU em002_00 model, albedo in his 4U colours' if k in (0, 1) else \
                    'GU em002_00 parts states' if k == 3 else \
                    'GU em002_00 + his 4U eating cost' if k == DTBPARTS_FIELD else \
                    'GU em002_00 + his 4U hitzone row of record 4' if k == BODY_FIELD else \
                    'GU em002_00_4 + 4U 0x407 (GU em002_02_4 tracks)' if k == 8 else \
                    'GU em002_00 + 4U em004\'s values (dt_merge, tune_em002_01.py)' if k == 33 else \
                    'converted (4U em004)'
    extra_ids = {}
    for name in EXTRA_ORDER:
        fid = FILE_ID_BASE + len(new_files)
        assert fid <= FILE_ID_LAST, 'file IDs past the allocations.toml range: widen file_ids'
        new_files.append((fid,) + extras[name])
        extra_ids[name] = fid
    for k in AREA_ORDER:                 # his Heaven's Mount area files, after the shell families (AREA_FIELDS)
        fid = FILE_ID_BASE + len(new_files)
        assert fid <= FILE_ID_LAST, 'file IDs past the allocations.toml range: widen file_ids'
        new_files.append((fid,) + own[k])
        manifest[k] = fid
        src_of[k] = 'GU em001_00_cmdtbl + 4U g0 s1 stage cases (pink_rathian tools/ai_em001_01.py)' if k == 37 else \
                    'GU em002_00u + the frenzy aura records (tools/frenzy_arc.py add_aura)' if k == 17 else \
                    'GU em002_00 PSL 4 + GU Silver\'s 0x407 entry (GU\'s dust)' if k == 22 else \
                    'GU em002_00 + map 24 from 4U em004 stage 5 (tools/routes_hm.py)'
    shots_check(img, extra_ids, families)
    for k in range(51):
        if k not in own and manifest[k] != -1: src_of[k] = 'shared (GU em002_00, its file ID)'

    # ---- verify before writing anything
    arc = arcpack.build(ents)
    ver, back = arcpack.read(arc)
    assert ver == 0x11 and len(back) == len(ents)
    assert len({(p, t) for p, t, _ in back}) == len(back), 'duplicate entries'
    present = {(phash(p), t) for p, t, _ in back}
    for fid, p, t in new_files:
        assert (phash(p), t) in present, p
    for k in range(51):
        if manifest[k] != -1 and manifest[k] < FILE_ID_BASE:
            assert fileid_entry(img, manifest[k]) in present, (k, hex(manifest[k]))
    for p, t, d in back:
        if p.startswith(P) and t == T['MOD']: modlib.parse(d)
        if p.startswith(P) and t == T['TEX']: tex.decode(d)
        if p.startswith(P) and t == T['LMT']:
            for o in lmt.anims(d):
                if o: lmt.blocks(d, o)

    # ---- write
    os.makedirs(os.path.dirname(OUT_ARC), exist_ok=True)
    open(OUT_ARC, 'wb').write(arc)
    fields = []
    for k in range(51):
        fid = manifest[k]
        if fid == -1:
            fields.append(dict(field=k, file_id=-1)); continue
        p, t = new_files[fid - FILE_ID_BASE][1:] if fid >= FILE_ID_BASE else ghash[fileid_entry(img, fid)]
        fields.append(dict(field=k, file_id='0x%x' % fid, path=p, type='0x%08x' % t, source=src_of[k]))
    json.dump(dict(monster='em002_01 (Azure Rathalos)', id='0x%x' % ALLOC['em_id'],
                   registry_index=ALLOC['registry_index'], file_id_base='0x%x' % FILE_ID_BASE,
                   file_count=len(new_files), manifest=fields,
                   files=[dict(file_id='0x%x' % f, path=p, type='0x%08x' % t, path_hash='0x%08x' % phash(p))
                          for f, p, t in new_files], notes=notes),
              open(OUT_JSON, 'w', encoding='utf-8', newline='\n'), indent=1)    # LF on every OS (.gitattributes)
    sec = portdata.Section('FILE')
    sec.u32(FILE_ID_BASE, len(new_files), *[x & 0xFFFFFFFF for x in manifest])
    for fid, p, t in new_files:
        sec.u32(phash(p), t)
    print('wrote', portdata.write_section(NAME, sec))
    print('arc: %d entries, %.1f MB -> %s' % (len(ents), len(arc) / 1e6, OUT_ARC))
    print('own file IDs 0x%x..0x%x (%d)' % (FILE_ID_BASE, FILE_ID_BASE + len(new_files) - 1, len(new_files)))
    for n in notes: print(' ', n)


if __name__ == '__main__':
    main()
