"""build_em001_01_arc.py : build nativeNX/arc/enemy/em001_01.arc (Pink Rathian = GU Rathian variant 1, ID 0x101) + its
data file section FILE.

  build_em001_01_arc.py      build, verify, then write (paths in monsters/pink_rathian/):
      romfs/nativeNX/arc/enemy/em001_01.arc
      tools/em001_01_manifest.json         (51 manifest fields, file IDs, sources)
      gen/FILE.sec                         (data file section FILE: manifest + file table, tools/portdata.py)

Layout = GU's own variant arcs (em001_02, Gold Rathian): the variant's own files under enemy\\em001\\em001_01\\..., the
files it shares with variant 0 under em001_00's paths and file IDs. GU's class uEm001_00 runs it (variant byte 1).
4U runs Pink Rathian on the Rath class uEm001 with Rathian's files (C, 2026-12-01): em003.arc ships 91
of its 99 files byte for byte from em001.arc (motions, camera, MEFs, every effect, sounds, AI table em001_cmd), and
em003's attackdata, hitsize, cambodydata and visibility rows equal em001's. Her own:
  own (model: GU Rathian's in her 4U colours, gu_model() below; the rest converted from MH4U em003.arc / em_data.arc):
      mod\\em001_01 MOD + MRL              GU em001_00's (4U em003's model = em001's, C), texture paths hers, her 4U
                                           shine (shine(): fSpecularColor x 0.7 / 0.5, 4U's fMaterialStdSpecular.w)
      mod\\em001_01_BM                     her 4U colours on GU em001_00's albedo detail (recolour_em001_01.py)
      mod\\em001_01_BM+A, _NM_MIRROR       GU em001_00's specular and normal maps under her paths
      mod\\em001_01 XFS                    GU em001_00's parts states (her 4U rows = em001's, C)
      dt_tune\\em001_01_dttune             GU em001_00's with 4U em003's values where 4U em001 and em003 differ
                                           (Tigerstripe's rule: GU's retunes of 4U Rathian sit at other bytes, C), also
                                           in the blocks dt_convert leaves as GU's (tune_em001_01.py)
      dt_base\\em001_01_dtbase             GU em001_00's with 4U em003's tier byte (the same rule)
      dt_base\\em001_01_dtbparts           GU em001_00's with her 4U eating cost 20 at +0x40 (object +196, read by
                                           0x9cf7c from her 1/6 cf62b4; GU keeps one per variant arc, C: Rathian 30,
                                           Gold and Dreadqueen 15 = 4U em 5's; 4U 0x6defe4: 20 for em 3 / 4)
      body_data\\em001_01_bodydata         GU em001_00's with 4U em003's hitzone row of record 4 (bone 144: row 7, as
                                           GU's own Gold; Rathian's 4), the one bodydata byte 4U em001 / em003 differ in
      mot\\em001_01_4 + its PSL             GU em001_00_4 + six 4U animations GU's Rathian lacks (GU Gold's tracks, 4U
                                           events) and their PSL entries (effects_em001_01.py)
      hagi\\hagi_s0..s4_em001_01           carves: 4U High tables in s2, G in s4, GU's filler in s0 / s1 / s3
      area_link / area_eat / map_info /    GU em001_00's with map 24 (the Heaven's Mount alias) from 4U em003's stage-5
      area_select (em001_01)               data (tools/routes_hm.py, AREA_FIELDS below; 2026-12-01)
  phase 3 (2026-12-01):
      cmd_tbl\\em001_01_cmdtbl             GU em001_00_cmdtbl with 4U's no-target think (g0 s1) of the Rath ports' quest
                                           stages (tools/ai_em001_01.py)
      mod (frenzy layer)                   4U em003's frenzy meshes (groups 50 / 51), textures and material entries on
                                           GU's model (frenzy_model, tools/frenzy_arc.py build), hidden in every state
      effect\\pel\\em\\em001_01u            GU em001_00u + the frenzy aura records (tools/frenzy_arc.py add_aura)
      shell\\em\\em001_01_shell01           GU Rathian's family 90 + GU Gold's kinds 3..5 / 38..40
                                           (tools/shots_em001_01.py, swapped in by module/em001_01.c section 6)
  shared, GU em001_00 (original paths + file IDs): motion banks 0..3, camera, sounds, PEL c (and u for the shells),
      PSLs 0..3, shells, attack / hit / cambody data, dou mou ka, area_patrol.
Inputs besides the arcs: dump/converted/em003/dt_*/ (build.py step dt).
"""
import json, os, struct, sys, zlib

HERE = os.path.dirname(os.path.abspath(__file__))
MON = os.path.dirname(HERE)                         # monsters/pink_rathian
ROOT = os.path.dirname(os.path.dirname(MON))
sys.path.insert(0, os.path.join(ROOT, 'tools'))     # core converters + paths.py
import paths
sys.path.insert(0, paths.GU_PY)
from romfs import RomFS
import alloc, arcpack, emdata4u, frenzy_arc, lmt, mod as modlib, mrl, portdata, tex

NAME = 'pink_rathian'
ALLOC = alloc.monster(NAME)
FILE_ID_BASE, FILE_ID_LAST = ALLOC['file_ids']      # IDs served by the module (allocations.toml)
SRC_4U = os.path.join(ROOT, 'dump/romfs/data/em003.arc')
SRC_4U_PARENT = os.path.join(ROOT, 'dump/romfs/data/em001.arc')
GU_ARC = '/nativeNX/arc/enemy/em001_00.arc'
OUT_ARC = os.path.join(MON, 'romfs/nativeNX/arc/enemy/em001_01.arc')
OUT_JSON = os.path.join(HERE, 'em001_01_manifest.json')
FILES_TABLE = 0x1732A68          # registry index -> manifest (51 x s32 file IDs)
FILEID_TABLE = 0x15A0CE0         # file ID -> (path hash, type hash), 8 B, entry = ID
T = dict(MOD=0x58A15856, MRL=0x2749C8A8, TEX=0x241F5DEB, XFS=0x7CD0E77E, LMT=0x76820D81, SHELL=0x4AA69872)
MODULE_C = os.path.join(MON, 'module', 'em001_01.c')
SHELL_TABLE_GOT = 0x48C404 + 0x13B1450   # GU shell table pointer (0x48c388: rows of 12 B {class, param DTI, file ID})
P4 = 'enemy\\em003\\'            # 4U Pink Rathian's own paths
P0 = 'enemy\\em001\\em001_00\\'  # GU variant 0
P = 'enemy\\em001\\em001_01\\'   # ours
# manifest fields with our own file: IDs are given in this order (append only: IDs never move once shipped)
OWN_ORDER = [0, 1, 3, 33, 32, 34, 30, 8, 22, 46, 47, 48, 49, 50,   # 1 = the tail model (cut slot 0)
             40, 41, 42, 43,                                         # her Heaven's Mount area files (2026-12-01)
             37,                                                     # her AI table (tools/ai_em001_01.py, phase 3)
             17]                                                     # her PEL u with the frenzy aura (phase 3)
EXTRA_ORDER = ['shell01']        # own files without a manifest field, IDs after the fields' (append only): her shell
                                 # family copy's def (module/em001_01.c PR_SHELL01_FILE; tools/shots_em001_01.py)
# Her area files (fields 40 area_link, 41 area_eat, 42 map_info, 43 area_select): GU em001_00's with map 24 (the
# Heaven's Mount alias, maps/heavens_mount) from 4U em003's stage-5 data (tools/routes_hm.py, Stygian Zinogre's way; the
# frenzy arc em001_15 does the same for GU's Rathian from em001's). GU's map-24 records of em001_00 are the Ruined
# Pinnacle's. Sleep 8 / eat 6 = uEm001 slot 66 0x6ec464 on stage 5, no species test (C, tools/frenzy_arc.py
# HEAVENS_MOUNT). Every other map's records stay GU Rathian's; on the Sunken Hollow the map's em001_00 copies serve her
# ([port_routes] em001_01).
AREA_FIELDS = {40: 'area_link', 41: 'area_eat', 42: 'map_info', 43: 'area_select'}
HM_SLEEP, HM_EAT = [8], [6]
# Her Dunes (GU map 5) area records from 4U em003's stage-17 data (tools/routes_native.py, 2026-12-06: every area
# change as in 4U); sleep 5 / eat 4 = uEm001 slot 66 0x6ec464 on stages 17 / 18 (C).
NATIVE_MAPS = [(17, [5], [4])]                # [(4U stage, sleep, eat)]
EM_4U = 3
DT_DIR = os.path.join(ROOT, 'dump/converted/em003')            # build.py step dt
# Her look: in 4U Pink Rathian IS Rathian's model with other albedo maps (C: recolour_em001_01.py), so she is built as
# Capcom built Gold Rathian, on GU's Rathian: GU em001_00's MOD, MRL (lighting, normal and specular maps) and XFS under
# her paths, its albedo map in her own 4U colours with GU's luminance detail (tools/recolour_gu.py). DEVIATION from her
# 4U textures (GU's resolution and painted detail, her slightly edited 4U normal maps), as Red Khezu's; her colours stay
# 4U's.
OWN_TEX = ('em001_00_NM_MIRROR', 'em001_00_BM', 'em001_00_BM+A')   # GU's arc order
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
    """assert what lets the other files stay GU Rathian's: em003.arc's other files equal em001.arc's, and the 4U
    attack / hit / cambody data and visibility rows of em001 and em003 are equal (bodydata: bodydata() below)"""
    _, s1 = arcpack.read(open(SRC_4U_PARENT, 'rb').read())
    g1 = {(p, t): d for p, t, d in s1}
    own = sorted({p for p, t in S if p.startswith(P4) or 'em003' in p})
    shared = [(k, d) for k, d in S.items() if not k[0].startswith(P4) and 'em003' not in k[0]]
    assert shared and all(g1.get(k) == d for k, d in shared), 'em003.arc no longer ships em001.arc\'s files'
    d1, d3 = emdata4u.load_4u('em001'), emdata4u.load_4u('em003')
    for name, conv in (('attackdata', lambda d: emdata4u.attackdata(d['etd'])),
                       ('hitsize', lambda d: emdata4u.hitsize(d['etd'])),
                       ('cambodydata', lambda d: emdata4u.bodydata(d['emd'], 9)),
                       ('visibility rows', lambda d: emdata4u.part_rows(d['emd']))):
        assert conv(d1) == conv(d3), name + ' of em001 and em003 differ: convert it too'
    notes.append('4U em003.arc: %d files = em001.arc\'s (motions, camera, Rathian\'s effects, sounds, AI table), own: '
                 '%s; attackdata / hitsize / cambodydata / visibility rows = em001\'s' % (len(shared), own))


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
    mapping of 4U's fMaterialStdSpecular rgb x w, tools/mrl_anim.py TRACK_MAP: her 4U w 0.7 against Rathian's 0.5 on
    GU's retuned Rathian values) -> (bytes, {material hash: (old, new)})"""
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
    """{(path, type): data}: GU em001_00's body MOD / MRL / XFS with 4U em003's frenzy layer (4U groups 50 / 51: the
    frenzy add glow and the frenzy eye) and the textures it adds, under GU's paths: tools/frenzy_arc.py build (the
    frenzy package's code for GU's Rathian, its em001_15.arc) run on her 4U em instead of em001, as Black Diablos'
    frenzy_model (C: 4U em003's overlay mesh and its two textures differ from em001's, the frenzy material
    animations are equal; her MEF family is em001_0, shipped in em003.arc). Phase 3, 2026-12-01: 4U frenzies
    her in m10915 (state 1)."""
    frenzy_arc.SPECIES['em001_00'], frenzy_arc.EFFECT_FAMILY[3] = 3, 1
    try:
        data, fnotes = frenzy_arc.build('em001_00')
    finally:
        frenzy_arc.SPECIES['em001_00'] = 1
    notes += ['frenzy model: ' + n for n in fnotes if n.startswith(('GU material', 'frenzy', 'overlay'))]
    stem = P0 + 'mod\\em001_00'
    gu = {(p, t) for p, t, _ in arcpack.read(RomFS(paths.GU_ROMFS).read(GU_ARC))[1]}
    return {(p, t): d for p, t, d in arcpack.read(data)[1]
            if (p, t) in ((stem, T['MOD']), (stem, T['MRL']), (stem, T['XFS'])) or
            (t == T['TEX'] and p.startswith(P0) and (p, t) not in gu)}


def gu_model(rom, S4, S1, notes, fz=None):
    """GU em001_00's model files under her paths (P), in GU's arc order (textures before MRL and MOD: a model fetches
    them by path while it loads; Black Diablos 0.2.3 was drawn white without it), the albedo map in her 4U colours
    (recolour_em001_01.py), the MRLs' lighting with her 4U shine. The MRL names textures by path; ours swaps em001_00
    for em001_01 (same length)."""
    sys.path.insert(0, HERE)
    import recolour_em001_01
    recoloured = recolour_em001_01.build(rom, notes)
    # her 4U shine: fMaterialStdSpecular.w of every 4U material, em003 against em001 (C: one factor, 0.7 / 0.5, on the
    # body, both wings and the tail; the eye has 0 in both). GU's tail model draws its tail with the body material.
    ratios, shiny, still = set(), set(), set()
    for suf in ('', '_tail'):
        w1 = spec_w(S1[(P4.replace('em003', 'em001') + 'mod\\em001' + suf, T['MRL'])])
        w3 = spec_w(S4[(P4 + 'mod\\em003' + suf, T['MRL'])])
        assert set(w1) == set(w3) and all(w1[h] or not w3[h] for h in w1), 'em001 / em003 materials differ'
        ratios |= {round(w3[h] / w1[h], 4) for h in w1 if w1[h]}
        shiny |= {h for h in w1 if w1[h]}
        still |= {h for h in w1 if not w1[h]}
    assert ratios == {1.4}, ('4U em003\'s shine is no longer one factor of em001\'s', ratios)
    factor = ratios.pop()
    shiny |= {mrl.name_hash('XfBN__E1__m00_body')}
    assert mrl.name_hash('XfB__m01_eye') in still, 'the 4U eye has a shine now'
    old, new = (P0 + 'mod\\em001_00').encode('ascii'), (P + 'mod\\em001_01').encode('ascii')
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
                out.append((q.replace(P0, P).replace('em001_00', 'em001_01'), T['TEX'], fz[(q, T['TEX'])]))
        if t == T['TEX']:
            assert name in OWN_TEX, ('GU em001_00 has another model texture', name)
            if name in recoloured:
                h = tex.parse(d)
                d = tex.encode_gu(recoloured[name], TEX_FMT[h['fmt']])
                assert tex.parse(d)['width'] == h['width'] and tex.parse(d)['mips'] == h['mips'], name
        elif t == T['MRL']:
            r = mrl.read(d)
            assert {q.split('\\')[-1] for th, q in r['textures'] if q} <= allowed, r['textures']
            d, done = shine(d.replace(old, new), factor, shiny)
            assert b'em001_00' not in d and [q for th, q in mrl.read(d)['textures']] == [
                q.replace('em001_00', 'em001_01') for th, q in r['textures']]
            notes.append('shine %s: fSpecularColor x %.2f %s' % (name, factor, sorted(done.values())))
        else:
            assert b'em001_00' not in d, 'a GU MOD names a path'
        out.append((p.replace(P0, P).replace('em001_00', 'em001_01'), t, d))
    kinds = [t for _, t, _ in out]
    assert len(out) == len(OWN_TEX) + len(ftex) + 4 and kinds.index(T['MRL']) > max(
        i for i, t in enumerate(kinds) if t == T['TEX'])
    assert set(recoloured) == {'em001_00_BM'}, sorted(recoloured)
    notes.append('model: GU em001_00 MOD / MRL / textures under em001_01 paths (GU\'s entry order), albedo map %s in '
                 'her 4U colours' % sorted(recoloured))
    return out


def parts_xfs(gu_xfs, groups, notes):
    """GU em001_00's parts states for its own model's mesh groups (her 4U rows = em001's, asserted in shared_4u)"""
    r, states = emdata4u.parse_xfs_states(gu_xfs)
    data, nobj = emdata4u.xfs_states(states)
    assert data == gu_xfs[r:], 'XFS round trip differs: emdata4u.xfs_states no longer matches GU files'
    unnamed = sorted(set(groups) - {g for st in states for g, _ in st})
    assert not unnamed, 'em001_00 groups without a GU state: %s' % unnamed
    notes.append('parts states: %d (GU em001_00\'s, its model\'s groups %s)' % (len(states), groups))
    return gu_xfs


def dt_merge(gu, c1, c3, kind, notes):
    """GU's file with 4U em003's value at every byte where the conversions of 4U em001 and em003 differ (Tigerstripe's
    rule; Black Gravios' dttune): GU retuned 4U Rathian at other bytes only (asserted), so her values sit on GU's
    balance"""
    assert len(gu) == len(c1) == len(c3), (kind, 'sizes differ')
    delta = [i for i in range(len(gu)) if c1[i] != c3[i]]
    retuned = [i for i in range(len(gu)) if gu[i] != c1[i]]
    assert not set(delta) & set(retuned), (kind, 'GU retuned a byte where em001 and em003 differ: scale it',
                                           sorted(set(delta) & set(retuned)))
    out = bytearray(gu)
    for i in delta: out[i] = c3[i]
    notes.append('%s: GU em001_00 + %d bytes of 4U em001 -> em003 differences %s; GU\'s retunes of 4U Rathian kept (%d '
                 'bytes)' % (kind, len(delta), [hex(i) for i in delta][:40], len(retuned)))
    return bytes(out), delta


def bodydata(gu, notes):
    """GU em001_00's bodydata with 4U em003's bytes where 4U em001's and em003's conversions differ (record 4's hitzone
    row, C), GU's retunes elsewhere kept"""
    c1 = emdata4u.bodydata(emdata4u.load_4u('em001')['emd'], 8)
    c3 = emdata4u.bodydata(emdata4u.load_4u('em003')['emd'], 8)
    out, delta = dt_merge(gu, c1, c3, 'bodydata', notes)
    assert delta == [16 + 4 * 44 + 6] and out[delta[0]] == 7, ('bodydata: more than record 4\'s hitzone row', delta)
    return out


def dtbparts(gu, notes):
    """GU em001_00's dtbparts with her 4U eating cost (docstring)"""
    assert struct.unpack_from('<f', gu, COST_AT)[0] == COST_GU, 'GU em001_00_dtbparts: no eating cost 30 at +0x40'
    out = bytearray(gu)
    struct.pack_into('<f', out, COST_AT, COST_4U)
    notes.append('dtbparts: GU em001_00\'s, eating cost at %#x %.0f -> %.0f (4U 0x6defe4, em 3)' % (
        COST_AT, COST_GU, COST_4U))
    return bytes(out)


def shots_check(img, extra_ids, families):
    """module/em001_01.c names her family by GU shell row and file ID: they must be this build's"""
    import re, shots_em001_01
    src = open(MODULE_C, encoding='utf-8').read()
    num = lambda name: int(re.search(r'#define %s\s+(0x[0-9a-f]+|\d+)u' % name, src).group(1), 0)
    assert num('PR_SHELL01_FILE') == extra_ids['shell01'], 'em001_01.c PR_SHELL01_FILE != 0x%x' % extra_ids['shell01']
    tab = struct.unpack_from('<I', img, SHELL_TABLE_GOT)[0]
    row = num('PR_FAM01_ID')
    assert row == shots_em001_01.SHELL_ID['shell01']
    _, dti, fid = struct.unpack_from('<3I', img, tab + 12 * row)
    assert fileid_entry(img, fid) == (phash(shots_em001_01.FAM['shell01'][0]), T['SHELL']), \
        ('GU shell table row %d is not %s' % (row, shots_em001_01.FAM['shell01'][0]))
    assert families['shell01'][-1][:2] == (shots_em001_01.FAM['shell01'][1], T['SHELL'])


def main():
    img = open(paths.GU_MAIN, 'rb').read()
    rom = RomFS(paths.GU_ROMFS)
    _, src = arcpack.read(open(SRC_4U, 'rb').read())
    S = {(p, t): d for p, t, d in src}
    S1 = {(p, t): d for p, t, d in arcpack.read(open(SRC_4U_PARENT, 'rb').read())[1]}
    _, gents = arcpack.read(rom.read(GU_ARC))
    notes = []
    ghash = {(phash(p), t): (p, t) for p, t, _ in gents}
    gman = manifest_of(img, ALLOC['donor_index'])
    G = {(p, t): d for p, t, d in gents}
    gfile = lambda k: G[ghash[fileid_entry(img, gman[k])]]          # GU em001_00's file of manifest field k
    shared_4u(S, notes)

    # ---- our own files
    own, ents = {}, []
    sys.path.insert(0, HERE)
    fz = frenzy_model(notes)
    ents += gu_model(rom, S, S1, notes, fz)
    own[0] = (P + 'mod\\em001_01', T['MOD'])
    own[1] = (P + 'mod\\em001_01_tail', T['MOD'])
    m0 = modlib.parse(fz[(P0 + 'mod\\em001_00', T['MOD'])])
    groups = sorted({x['group'] for x in m0['mesh_list']})
    ents.append((P + 'mod\\em001_01', T['XFS'], parts_xfs(fz[(P0 + 'mod\\em001_00', T['XFS'])], groups, notes)))
    own[3] = (P + 'mod\\em001_01', T['XFS'])
    conv = lambda d, f: open(os.path.join(DT_DIR, d, f), 'rb').read()
    import effects_em001_01, tune_em001_01
    for k, f, kind in ((33, 'dttune.bin', 'dt_tune'), (32, 'dtbase.bin', 'dt_base')):
        typ = ghash[fileid_entry(img, gman[k])][1]
        data, delta = dt_merge(gfile(k), conv('dt_em001', f), conv('dt_em003', f), kind, notes)
        if k == 33: data = tune_em001_01.unconverted_blocks(data, notes)
        ents.append(('enemy\\%s\\em001_01_%s' % (kind, kind.replace('_', '')), typ, data))
        own[k] = ('enemy\\%s\\em001_01_%s' % (kind, kind.replace('_', '')), typ)
    for k, path, fn in ((DTBPARTS_FIELD, 'enemy\\dt_base\\em001_01_dtbparts', dtbparts),
                        (BODY_FIELD, 'enemy\\body_data\\em001_01_bodydata', bodydata)):
        typ = ghash[fileid_entry(img, gman[k])][1]
        ents.append((path, typ, fn(gfile(k), notes)))
        own[k] = (path, typ)
    files, fields = effects_em001_01.effects(rom, gfile, notes)
    ents += files
    own.update(fields)
    import hagi_em001_01                 # carves: 4U High tables in s2, G in s4, GU's filler in s0 / s1 / s3
    for k, data in hagi_em001_01.files().items():
        path, typ = 'enemy\\hagi\\hagi_s%d_em001_01' % (k - 46), ghash[fileid_entry(img, gman[k])][1]
        ents.append((path, typ, data))
        own[k] = (path, typ)
    notes.append('carves: 4U em003 High / G tables in hagi s2 / s4 (tools/hagi_em001_01.py)')
    import re, routes_hm                 # her Heaven's Mount area data (AREA_FIELDS above)
    cmd = [d for (p, t), d in S.items() if re.search(r'\\data\\em\d{3}_cmd$', p)]
    assert len(cmd) == 1, '4U em003.arc: %d AI tables' % len(cmd)
    area = routes_hm.area_files(rom, EM_4U, cmd[0], {kind: gfile(k) for k, kind in AREA_FIELDS.items()},
                                HM_SLEEP, HM_EAT, notes, gu_em='em001_00')   # her donor's move types (area_act_tbl)
    import routes_native                 # her / his 4U areas on GU's own maps (NATIVE_MAPS)
    area, _ = routes_native.area_files(rom, EM_4U, cmd[0], area, NATIVE_MAPS, 'em001_00', notes)
    for k, kind in AREA_FIELDS.items():
        gp, typ = ghash[fileid_entry(img, gman[k])]
        assert gp == 'enemy\\%s\\em001_00' % kind, (k, gp)
        ents.append(('enemy\\%s\\em001_01' % kind, typ, area[kind]))
        own[k] = ('enemy\\%s\\em001_01' % kind, typ)
    import emc, ai_em001_01              # her AI table: GU's with 4U's no-target think (g0 s1) of her quests' stages
    path = 'enemy\\cmd_tbl\\em001_01_cmdtbl'
    assert ghash[fileid_entry(img, gman[37])] == ('enemy\\cmd_tbl\\em001_00_cmdtbl', ai_em001_01.EMC_TYPE)
    ents.append((path, ai_em001_01.EMC_TYPE, ai_em001_01.cmdtbl(
        gfile(37), cmd[0], img[emc.LEN_TABLE:emc.LEN_TABLE + emc.LEN_COUNT], notes, path)))
    own[37] = (path, ai_em001_01.EMC_TYPE)
    typ = ghash[fileid_entry(img, gman[17])][1]
    assert ghash[fileid_entry(img, gman[17])][0] == 'effect\\pel\\em\\em001_00u', (
        'GU em001_00 field 17 is not its PEL u')
    ents.append(('effect\\pel\\em\\em001_01u', typ, gfile(17)))     # the aura goes in below (add_aura)
    own[17] = ('effect\\pel\\em\\em001_01u', typ)

    # ---- the shared GU em001_00 files: everything but what ours replace and em001_00's model (MOD, MRL, textures)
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
    notes.append('shared from em001_00: %d files kept, %d dropped (replaced or its model)' % (len(kept), len(drop)))
    # the frenzy aura and start effects (module/frenzy.c) in her own PEL u, after the shared files (Black Diablos' way:
    # tools/frenzy_arc.py add_aura ships only the aura files the arc lacks; MEF family em001_0, in 4U em003.arc)
    ents, aura_notes = frenzy_arc.add_aura('em001_01', 1, SRC_4U, ents)
    notes += aura_notes
    # ---- her shell family copy after GU's kept files (its def names GU's PEL / sound files, kept above)
    import shots_em001_01
    families = shots_em001_01.families(rom, gents, notes)
    for name in EXTRA_ORDER:
        ents += families[name]
    extras = {name: families[name][-1][:2] for name in EXTRA_ORDER}

    # ---- manifest: own fields -> our IDs (field order: IDs only ever grow), the rest = em001_00's IDs
    new_files, manifest, src_of = [], list(gman), {}
    assert set(own) <= set(OWN_ORDER), 'add new own fields at the end of OWN_ORDER: %s' % (set(own) - set(OWN_ORDER))
    for k in [k for k in OWN_ORDER if k in own]:
        fid = FILE_ID_BASE + len(new_files)
        assert fid <= FILE_ID_LAST, 'file IDs past the allocations.toml range: widen file_ids'
        new_files.append((fid,) + own[k])
        manifest[k] = fid
        src_of[k] = 'GU em001_00 model, albedo in her 4U colours, 4U shine' if k in (0, 1) else \
                    'GU em001_00 parts states' if k == 3 else \
                    'GU em001_00 + her 4U eating cost' if k == DTBPARTS_FIELD else \
                    'GU em001_00 + her 4U hitzone row of record 4' if k == BODY_FIELD else \
                    'GU em001_00_4 + 4U animations (GU em001_02_4 tracks)' if k == 8 else \
                    'GU em001_00 PSL 4 + her animations\' 4U events' if k == 22 else \
                    'GU em001_00_cmdtbl + 4U g0 s1 stage cases (tools/ai_em001_01.py)' if k == 37 else \
                    'GU em001_00u + the frenzy aura records (tools/frenzy_arc.py add_aura)' if k == 17 else \
                    'converted (4U em003)'
    extra_ids = {}
    for name in EXTRA_ORDER:             # her shell family def, after every manifest field's file (IDs never move)
        fid = FILE_ID_BASE + len(new_files)
        assert fid <= FILE_ID_LAST, 'file IDs past the allocations.toml range: widen file_ids'
        new_files.append((fid,) + extras[name])
        extra_ids[name] = fid
    shots_check(img, extra_ids, families)
    for k in range(51):
        if k not in own and manifest[k] != -1: src_of[k] = 'shared (GU em001_00, its file ID)'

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
    json.dump(dict(monster='em001_01 (Pink Rathian)', id='0x%x' % ALLOC['em_id'],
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
