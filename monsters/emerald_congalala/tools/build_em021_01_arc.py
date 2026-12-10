r"""build_em021_01_arc.py : build nativeNX/arc/enemy/em021_01.arc (Emerald Congalala = GU Congalala variant 1, ID 0x115)
+ its data file section FILE.

  build_em021_01_arc.py      build, verify, then write (paths in monsters/emerald_congalala/):
      romfs/nativeNX/arc/enemy/em021_01.arc
      tools/em021_01_manifest.json         (51 manifest fields, file IDs, sources)
      gen/FILE.sec                         (data file section FILE: manifest + file table, tools/portdata.py)

Layout = GU's own variant arcs: the variant's own files under enemy\em021\em021_01\..., the files it shares with variant 0
under em021_00's paths and file IDs (Purple Gypceros' builder is the template). GU's class uEm021_00 runs it (variant
byte 1). 4U runs Emerald on Congalala's class and files (C, 2026-12-05): em018.arc ships 96 of its 102 files byte for
byte from em017.arc (motions, camera, MEF em017_0 and its effects, the AI table em017_cmd, the sound bank em017 with two
waves of its own inside), and em018's attackdata, hitsize, bodydata, cambodydata, visibility rows and stage data equal
em017's (asserted). Its own:
  own:
      mod\em021_01 MOD + MRL              its 4U model (em018: Congalala's skeleton, a longer crest) converted
                                           (tools/mod4u2gu.py), on GU Congalala's own materials (model(): GU em021_00's
                                           hair / body / eye / nose, each with its GU animation; the frenzy overlay
                                           'Virs' on the 'add' template)
      mod\em021_01_01_BM                  its 4U colours x GU Congalala's detail at 1024, its own 4U picture where it
                                           paints what Congalala does not (recolour_em021_01.py; the user's "4U-Form,
                                           scharf", 2026-12-05)
      mod\em021_01_01_NM_MIRROR (+A)      GU em021_00's normal and specular maps under its paths: GU's conversion of
                                           Congalala's 4U maps, the same atlas (its 4U normal map r 0.97 with em017's)
      mod\em021_01_02_BM (+A)             the frenzy overlay's 4U texture (groups 50 / 51, hidden: no quest frenzies it)
      mod\em021_01 XFS                    GU em021_00's parts states, groups 50 / 51 hidden in base state 0
      dt_tune\em021_01_dttune             GU em021_00's with 4U em018's values where the 4U em017 and em018 conversions
                                           differ (Tigerstripe's rule; GU's retunes there scaled, SCALED), etd word 24
                                           (a block dt_convert leaves as GU's) the same way (unconverted_blocks); dt_base
                                           = GU's (the conversions are equal, asserted)
      hagi\hagi_s0..s4_em021_01           carves: 4U High tables in s2, G in s4, GU's filler (hagi_em021_01.py)
      cmd_tbl\em021_01_cmdtbl             GU's AI table with 4U's em-18 bodies put back (ai_em021_01.py)
      area_link / area_eat / map_info /    GU em021_00's with map 11 (the Ancestral Steppe) from 4U em018's stage-1 data
      area_select (em021_01)               (AREA_FIELDS below; GU's Congalala has no map-11 records, so until 0.1.1 it
                                           never changed area there: user test 2026-12-06, C)
  shared, GU em021_00 (original paths + file IDs): motion banks, camera, sounds, PEL c / u, PSLs, shells, attack / hit /
      body / cambody data, dtbase, dtbparts, area_patrol (4U em018's stage data = em017's, asserted: on the Sunken Hollow
      the map's em021_00 copies serve it as they serve Congalala, its own area files through [port_routes] em021_01).
Known deviation: 4U emd word 32 (the part colour words, em017 / em018 differ in one record's bytes 29..31) has no known GU
field (as Azure Rathalos' / Pink Rathian's).
"""
import json, os, struct, sys, zlib
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
MON = os.path.dirname(HERE)                         # monsters/emerald_congalala
ROOT = os.path.dirname(os.path.dirname(MON))
sys.path.insert(0, os.path.join(ROOT, 'tools'))     # core converters + paths.py
sys.path.insert(0, HERE)
import paths
sys.path.insert(0, paths.GU_PY)
from romfs import RomFS
import alloc, arcpack, emc, frenzy_arc,emdata4u, lmt, mod as modlib, mod4u2gu, mrl, mrl_build, portdata, routes4u, tex, xfs

NAME = 'emerald_congalala'
ALLOC = alloc.monster(NAME)
FILE_ID_BASE, FILE_ID_LAST = ALLOC['file_ids']      # IDs served by the module (allocations.toml)
SRC_4U = os.path.join(ROOT, 'dump/romfs/data/em018.arc')
SRC_4U_PARENT = os.path.join(ROOT, 'dump/romfs/data/em017.arc')
GU_ARC = '/nativeNX/arc/enemy/em021_00.arc'
OUT_ARC = os.path.join(MON, 'romfs/nativeNX/arc/enemy/em021_01.arc')
OUT_JSON = os.path.join(HERE, 'em021_01_manifest.json')
FILES_TABLE = 0x1732A68          # registry index -> manifest (51 x s32 file IDs)
FILEID_TABLE = 0x15A0CE0         # file ID -> (path hash, type hash), 8 B, entry = ID
T = dict(MOD=0x58A15856, MRL=0x2749C8A8, TEX=0x241F5DEB, XFS=0x7CD0E77E, LMT=0x76820D81)
P4 = 'enemy\\em018\\'            # 4U Emerald's own paths
P0 = 'enemy\\em021\\em021_00\\'  # GU variant 0
P = 'enemy\\em021\\em021_01\\'   # ours
MOD_4U = P4 + 'mod\\em018'
GU_MOD = P0 + 'mod\\em021_00'
# manifest fields with our own file: IDs are given in this order (append only: IDs never move once shipped)
OWN_ORDER = [0, 3, 33, 46, 47, 48, 49, 50, 37]
OWN_LATE = [17, 18, 20, 15, 40, 41, 42, 43]  # after his shot family's def (file ID 0x10e89, module/em021_01.h): his PEL u (effects
                                 # + frenzy aura) and his PSLs of banks 0 / 2 (effects_em021_01.py)
EM_4U = 18                       # his 4U em: the aura's MEF family em017_0 ships in em018.arc (C)
HIDDEN_GROUPS = (50, 51)         # its 4U frenzy look (no GU state names them; GU's model has neither)
VIRS = 'XfBA1__m03_Virs'         # the frenzy overlay's material (groups 50 / 51)
DT_DIR = os.path.join(ROOT, 'dump/converted/em018')            # build.py step dt
STAGES_4U = (1, 2)               # its 4U quests' stages (Ancestral Steppe, Sunken Hollow): its stage data = em017's
# Its area files (fields 40 area_link, 41 area_eat, 42 map_info, 43 area_select): GU em021_00's with map 11 (GU's
# Ancestral Steppe = 4U stage 1, routes_seltas' docstring) from its 4U stage-1 data (emd words 14 / 15 / 17 and em017_cmd's
# stage-1 routing reduced to em 18), written by Desert Seltas' converter (monsters/desert_seltas/tools/routes_seltas.py,
# which builds Desert Seltas' own map 11 the same way). GU's em021_00 has no map-11 records (C), so the map-11 record
# shapes are AS_DONOR's (every value from the 4U data). Its 4U one-hop moves 2 / 3 / 8 -> 9 stay direct (steppe_plan). Sleep 9 / eat 8 = uEm017 slot 66 0x72d314 on stage
# 1, no species test (0x72d384 `moveq r1, #9` -> 0x93e0ac, the weakened move; 0x72d448 `mov r4, #8` -> 0x942358, the
# hunger move; C). The moves use GU Congalala's area_act_tbl entry (its donor_index, 121: gu_exits' group). Every other
# map's records stay GU Congalala's; on the Sunken Hollow the map's em021_00 copies serve it ([port_routes] em021_01).
AREA_FIELDS = {40: 'area_link', 41: 'area_eat', 42: 'map_info', 43: 'area_select'}
AS_STAGE, AS_MAP, AS_SLEEP, AS_EAT = 1, 11, [9], [8]
AS_DONOR = ('/nativeNX/arc/enemy/em001_00.arc', 'em001_00', "GU Rathian's")   # map-11 record shapes (kinds 1 / 2 / 4,
                                 # as Congalala's own area_link records; GU Diablos, routes_seltas' DONOR, has no map 11)
for i, name in enumerate(('XfBAN__E0__m00_hair', 'XfB_N__E_m00_body', 'XfB__m02_eye', 'XfB_N__E_m01_nose')):
    mrl_build.TEMPLATES.setdefault('conga_%d' % i, (GU_ARC, GU_MOD, i))
    assert mrl_build.TEMPLATES['conga_%d' % i] == (GU_ARC, GU_MOD, i)
GU_MATS = {'XfBAN__E0__m00_hair': 0, 'XfB_N__E_m00_body': 1, 'XfB__m02_eye': 2, 'XfB_N__E_m01_nose': 3}


def phash(path):
    return zlib.crc32(path.encode('ascii')) ^ 0xFFFFFFFF


def manifest_of(img, index):
    return list(struct.unpack_from('<51i', img, struct.unpack_from('<I', img, FILES_TABLE + 4 * index)[0]))


def fileid_entry(img, fid):
    return struct.unpack_from('<II', img, FILEID_TABLE + 8 * fid)


def shared_4u(S, notes):
    """assert what lets the other files stay GU Congalala's: em018.arc's other files equal em017.arc's, and the 4U
    attack / hit / body data, visibility rows and stage data of em017 and em018 are equal"""
    _, s7 = arcpack.read(open(SRC_4U_PARENT, 'rb').read())
    g7 = {(p, t): d for p, t, d in s7}
    own = sorted({p for p, t in S if p.startswith(P4) or 'em018_1' in p})
    shared = [(k, d) for k, d in S.items() if not k[0].startswith(P4) and 'em018_1' not in k[0]]
    assert shared and all(g7.get(k) == d for k, d in shared), 'em018.arc no longer ships em017.arc\'s files'
    d7, d8 = emdata4u.load_4u('em017'), emdata4u.load_4u('em018')
    for name, conv in (('attackdata', lambda d: emdata4u.attackdata(d['etd'])),
                       ('hitsize', lambda d: emdata4u.hitsize(d['etd'])),
                       ('bodydata', lambda d: emdata4u.bodydata(d['emd'], 8)),
                       ('cambodydata', lambda d: emdata4u.bodydata(d['emd'], 9)),
                       ('visibility rows', lambda d: emdata4u.part_rows(d['emd']))):
        assert conv(d7) == conv(d8), name + ' of em017 and em018 differ: convert it too'
    for st in STAGES_4U:
        assert routes4u.emd_stage('em017', st) == routes4u.emd_stage('em018', st), ('stage data differ', st)
    notes.append('4U em018.arc: %d files = em017.arc\'s (motions, camera, MEF em017_0 and effects, AI table, sound bank), '
                 'own: %s; attackdata / hitsize / bodydata / cambodydata / visibility rows / stage %s data = em017\'s' % (
                     len(shared), own, list(STAGES_4U)))


def steppe_points(rom):
    """{area: (leave points, enter points)} of map 11 for its area_act_tbl group: GU's area-move points of a walker of
    move type 1 / 5 (C, 2026-12-06): the exit search 0xb3640 takes, for types 1 / 5 (0xb3830: bit set 34), the first
    point of the current area with the group bit (point +0x30 mask, `1 << enemy+0x7630`) and flags bit 4, whatever the
    next area; the entry search 0xb3e4c takes, for type 5 (jump table 0xb4220 -> 0xb4454), the first point of the next
    area with the group bit and flags bit 0x10, whatever area it came from. GU Congalala's entry 121 has types 5 5 5 5
    (asserted), so it leaves and enters every area by these two points: a move between areas without an exit (4U's
    one-hop 2 / 3 / 8 -> 9 here, 4U's own m01 has no exit there either: 4U moves a monster by where the areas lie,
    0x927748 / 0x953be8, and puts it on its own word-18 point, 0x930310) needs no exit point"""
    _, res = arcpack.read(rom.read('/nativeNX/loc/arc/resident.arc'))
    aat = [d for p, t, d in res if p == 'enemy\\area_act_tbl\\enemy']
    assert len(aat) == 1 and len(aat[0]) == 12 + 137 * 44, 'area_act_tbl layout changed'
    e = aat[0][12 + 44 * ALLOC['donor_index']:12 + 44 * (ALLOC['donor_index'] + 1)]
    assert list(e[32:36]) == [5, 5, 5, 5], ('GU Congalala\'s move types changed', list(e[32:36]))
    group = e[36]
    pts = {p: d for p, t, d in arcpack.read(rom.read('/nativeNX/loc/arc/stage/map_com/m%02d.arc' % AS_MAP))[1]}
    out = {}
    for a in range(1, 11):
        d = pts.get('stage\\_point_pos\\map%02d\\m%02da%02d' % (AS_MAP, AS_MAP, a))
        if d is None: continue
        assert d[:4] == b'RPP\0', a
        recs = [struct.unpack_from('<H', d, 12 + 32 * k + 12)[0] for k in range(struct.unpack_from('<I', d, 8)[0])
                if struct.unpack_from('<I', d, 12 + 32 * k + 28)[0] >> group & 1]
        out[a] = (sum(1 for f in recs if f & 4), sum(1 for f in recs if f & 0x10))
    return group, out


def steppe_plan(routes, scripts, rom, notes):
    """routes_seltas' map plan (routes_seltas.plans' fields) of its 4U stage 1 on GU's map 11: its 4U hop table (emd
    word 14) as it is, every one-hop link a direct move. Its 4U table lists 2 -> 9, 3 -> 9 and 8 -> 9 as one hop, one
    way (9 -> 2 / 3 / 8: 2 / 3 / 2 hops), where neither map has an exit (4U m01 SIS: 9 only to 4 / 5; GU map 11 has no
    exit point there): GU Congalala's walk moves need none (steppe_points), so they stay one-hop moves as in 4U (C;
    until 2026-12-06 walked over area 4, which the user ruled out: no invented detours)"""
    e = routes.emd_stage('em%03d' % EM_4U, AS_STAGE)
    assert e == routes.emd_stage('em017', AS_STAGE), 'its stage-1 data differ from em017\'s'
    areas = sorted(a for a in e['dist'] if a)
    assert set(AS_SLEEP) | set(AS_EAT) <= set(areas), ('sleep / eat area not one of its areas', areas)
    links = {a: [b for b, v in enumerate(e['dist'][a]) if v == 1 and b != a] for a in areas}
    group, pts = steppe_points(rom)
    assert all(pts.get(a, (0, 0))[0] and pts.get(a, (0, 0))[1] for a in areas), (
        'an area of its without a leave (flags 4) / enter (flags 0x10) point of group %d' % group, pts)
    assert all(set(routes.hops(links, a)) == set(areas) for a in areas), ('its areas are not connected', links)
    one_way = sorted((a, b) for a in areas for b in links[a] if a not in links[b])
    where, route = routes.routing(scripts, AS_STAGE)
    assert route and all(z in areas for r in route.values() for c in r.values() for w, z in c), (
        'no stage-1 routing in em017_cmd for em 18, or a destination outside its areas')
    notes.append('Ancestral Steppe (map %d) from 4U em%03d stage %d: areas %s, 4U links %s (one way: %s), GU leave / enter '
                 'points of group %d per area %s, routing %s %s, sleep %s, eat %s' % (
                     AS_MAP, EM_4U, AS_STAGE, areas, links, one_way, group, {a: pts[a] for a in areas}, where, route,
                     AS_SLEEP, AS_EAT))
    return [dict(stage=AS_STAGE, map=AS_MAP, areas=areas, adj=links, links=links,
                 hops={a: routes.hops(links, a) for a in areas}, dist=e['dist'], route=route, timers=e['timers'],
                 where=where, stay=sorted(e['stay']), sleep=AS_SLEEP, eat=AS_EAT)]


def gu_anim(gu_mrl, index):
    """GU material `index`'s animation block (bytes; b'' if none)"""
    r = mrl.read(gu_mrl)
    w = r['mats'][index]['words']
    return gu_mrl[w[14]:w[14] + w[12]] if w[12] else b''


def nose_anim(gu_block, S, notes):
    """GU Congalala's nose animation with 4U Emerald's colours (C, 2026-12-06: the user's test saw a pale, Congalala-
    coloured nose). GU's block = 4U Congalala's (em017 'XfB_N__E_m01_nose': three entries on fMaterialStdAlbedoColor,
    rest colour 0.597 0.5 0.449 <-> enraged red 0.82 0.28 0.28, key for key; asserted), on GU's $Globals fAlbedoColor.
    4U Emerald (em018) has the same entries with its own rest colour 0.476 0.577 0.577: every key that is em017's
    rest colour takes em018's key in the same place. The 4th value stays GU's 1.0 (em018's first key has 0.0 there; GU's
    fAlbedoColor.w is the alpha factor, S: 0 could clip the nose away), the static constants stay GU's."""
    import mrl_anim
    _, s7 = arcpack.read(open(SRC_4U_PARENT, 'rb').read())
    m17 = [d for p, t, d in s7 if t == T['MRL'] and p == r'enemy\em017\mod\em017'][0]
    m18 = S[(MOD_4U, T['MRL'])]
    h = mrl_build.name_hash('XfB_N__E_m01_nose')
    e17, e18 = mrl_anim.material_anims(m17)[1][h], mrl_anim.material_anims(m18)[1][h]
    eg = mrl_anim.parse(gu_block)
    keys = lambda es: [[[tuple(round(v, 3) for v in k[1:4]) for k in tr['keys']] for tr in e['tracks']] for e in es]
    assert keys(eg) == keys(e17), "GU Congalala's nose animation is no longer 4U em017's"
    rest17 = keys(e17)[0][0][0]
    out, n = bytearray(gu_block), 0
    for ge, a, b in zip(eg, e17, e18):
        for gt, ta, tb in zip(ge['tracks'], a['tracks'], b['tracks']):
            assert gt['kind'] & 0xF == 1 and len(gt['keys']) == len(tb['keys'])
            for i, (ka, kb) in enumerate(zip(ta['keys'], tb['keys'])):
                assert ka[0] == kb[0], 'em017 / em018 key frames differ'
                if tuple(round(v, 3) for v in ka[1:4]) != rest17:
                    assert ka[1:4] == kb[1:4], 'em018 changes a key that is not the rest colour'
                    continue
                struct.pack_into('<3f', out, gt['off'] + 12 + 20 * i + 4, *kb[1:4])
                n += 1
    notes.append("nose animation: GU em021_00's (= 4U em017's) with 4U em018's rest colour %s in %d keys (was %s)" % (
        tuple(round(v, 3) for v in e18[0]['tracks'][0]['keys'][0][1:4]), n, rest17))
    return bytes(out)


def model(S, rom, G, notes):
    """the 4U MOD converted + an MRL of GU Congalala's own materials -> [(path, type, data)] (textures before MRL and
    MOD: a model fetches them by path while it loads, Black Diablos 0.2.3), the parsed 4U MOD"""
    import recolour_em021_01
    d4 = S[(MOD_4U, T['MOD'])]
    m4, r4 = modlib.parse(d4), mrl.read(S[(MOD_4U, T['MRL'])])
    gu_mrl = G[(GU_MOD, T['MRL'])]
    rg = mrl.read(gu_mrl)
    gu_tex = [q for th, q in rg['textures']]
    assert [q.split('\\')[-1] for q in gu_tex] == ['em021_00_01_NM_MIRROR', 'em021_00_01_BM',
                                                    'em021_00_01_NM_MIRROR+A'], gu_tex
    sharp = recolour_em021_01.build(rom, notes)
    out, tex_paths = [], []
    for q in gu_tex:                                     # GU's three maps under its paths, the albedo its own
        name = q.split('\\')[-1]
        d = G[(q, T['TEX'])]
        if name in sharp:
            h = tex.parse(d)
            d = tex.encode_gu(sharp[name], {0x17: 'bc3'}[h['fmt']])
            assert tex.parse(d)['width'] == h['width'] and tex.parse(d)['mips'] == h['mips'], name
        path = q.replace(P0, P).replace('em021_00', 'em021_01')
        out.append((path, T['TEX'], d))
        tex_paths.append(path)
    idx = {k: i + 1 for i, k in enumerate(('tNormalMap', 'tAlbedoMap', 'tSpecularMap'))}
    virs = [x for x in r4['mats'] if x['name'] == mrl_build.name_hash(VIRS)]
    assert len(virs) == 1
    vtex = r4['textures'][[v for n, _, v in virs[0]['params'] if n == 'tAlbedoMap'][0] - 1][1]
    t = tex.decode(S[(vtex, T['TEX'])])
    sp = np.empty_like(t); sp[..., 0] = sp[..., 1] = sp[..., 2] = t[..., 3]; sp[..., 3] = 255
    vpath = P + 'mod\\em021_01_02_BM'
    out += [(vpath, T['TEX'], tex.encode_gu(t, 'bc3')), (vpath + '+A', T['TEX'], tex.encode_gu(sp, 'bc3'))]
    tex_paths += [vpath, vpath + '+A']
    mats = []
    for mname in m4['material_names']:
        mm = [x for x in r4['mats'] if x['name'] == mrl_build.name_hash(mname)]
        assert len(mm) == 1, mname
        mm = mm[0]
        if mname in GU_MATS:
            gi = GU_MATS[mname]
            assert rg['mats'][gi]['name'] == mrl_build.name_hash(mname), ('GU material order', mname)
            extra = {}
            a = gu_anim(gu_mrl, gi)
            if a: extra['anim'] = nose_anim(a, S, notes) if mname == 'XfB_N__E_m01_nose' else a
            mats.append((mname, 'conga_%d' % gi, dict(idx), [], {}, extra))
            notes.append('material %s: GU em021_00 mat %d (its states, constants%s)' % (
                mname, gi, ', animation' if a else ''))
        else:
            assert mname == VIRS, mname
            w7 = mm['words'][7]
            rs = [s for s in mm['states'] if s and s.startswith('RS')]
            mats.append((mname, 'add', {'tAlbedoMap': len(tex_paths) - 1, 'tSpecularMap': len(tex_paths)}, [], {},
                         dict(mtype=3, bias=(w7 >> 16) & 0xF)))
            notes.append('material %s: template add (4U %s), its 4U texture' % (mname, rs))
    mod_bytes = mod4u2gu.convert(d4)
    mrl_bytes = mrl_build.build(rom, mats, tex_paths)
    assert [m[0] for m in mats] == modlib.parse(mod_bytes)['material_names'], 'MOD / MRL material lists differ'
    out += [(P + 'mod\\em021_01', T['MRL'], mrl_bytes), (P + 'mod\\em021_01', T['MOD'], mod_bytes)]
    return out, m4


def skeleton_check(gu_mod, our_mod, notes):
    """GU's class and the shared camera / data drive our model: the same bone ids and parents (C)"""
    def by_id(m):
        bl = m['bone_list']
        return {b['index']: (bl[b['parent']]['index'] if b['parent'] != 255 else None, b['pos']) for b in bl}
    g, o = by_id(modlib.parse(gu_mod)), by_id(modlib.parse(our_mod))
    assert set(g) == set(o) and all(g[k][0] == o[k][0] for k in g), 'em018 skeleton differs from GU em021_00\'s'
    far = max((max(abs(a - b) for a, b in zip(g[k][1], o[k][1])), k) for k in g)
    notes.append('skeleton: %d bones equal to GU em021_00\'s; largest bind position difference %.1f (bone %d)' % (
        len(o), *far))


def parts_xfs(gu_xfs, groups, notes):
    """GU em021_00's parts states for our model's groups; HIDDEN_GROUPS hidden in base state 0"""
    r, states = emdata4u.parse_xfs_states(gu_xfs)
    data, nobj = emdata4u.xfs_states(states)
    assert data == gu_xfs[r:], 'XFS round trip differs: emdata4u.xfs_states no longer matches GU files'
    named = {g for st in states for g, _ in st}
    unnamed = sorted(set(groups) - named - set(HIDDEN_GROUPS))
    assert not unnamed, 'em018 groups without a GU state: %s' % unnamed
    assert not set(HIDDEN_GROUPS) & named, 'GU names a hidden group now'
    kept = [[(g, v) for g, v in st if g in groups] for st in states]
    assert (0, 1) in kept[0], 'state 0 is not a base state'
    kept[0] += [(g, 0) for g in HIDDEN_GROUPS if g in groups]
    data, nobj = emdata4u.xfs_states(kept)
    head = bytearray(gu_xfs[:r])
    struct.pack_into('<I', head, 8, nobj)
    notes.append('parts states: %d (GU em021_00\'s), groups dropped (not in em018): %s, hidden in base state 0: %s' % (
        len(kept), sorted(named - set(groups)), [g for g in HIDDEN_GROUPS if g in groups]))
    return bytes(head) + data


# dttune values GU retuned where em017 and em018 differ (C, 2026-12-05): two u16 part values (4U Congalala 130, Emerald
# 140, GU 150) and one f32 (4U 1.2, Emerald 1.25, GU 1.12): GU's value x Emerald's / Congalala's (the "MHGU level" rule
# of Purple Gypceros' tune_em009_01.py)
SCALED = {0x50: '<H', 0x5a: '<H', 0x1c0: '<f'}


# etd word 24 (u16 150 + 5 pairs of u8; Black Gravios' UNCONV_AT, Purple Gypceros' tune_em009_01.py), a block
# dt_convert leaves as GU's: at GU em021_00_dttune 0x37e (C). 4U Congalala 20/25 20/25 18/22 16/20 16/20, Emerald
# 20/25 20/25 15/18 16/20 16/20, GU 25/30 20/25 20/25 15/20 15/20 (GU's generic row). A value GU kept from 4U Congalala
# takes Emerald's, a retuned one is GU's x Emerald's / Congalala's (rounded)
W24_AT = 0x37e


def unconverted_blocks(data, notes):
    import dt_convert
    out = bytearray(data)
    e7, e8 = emdata4u.load_4u('em017')['etd'], emdata4u.load_4u('em018')['etd']
    p7, p8 = dt_convert.block_at(e7, 'etd', 24), dt_convert.block_at(e8, 'etd', 24)
    a, b, g = e7[p7:p7 + 12], e8[p8:p8 + 12], out[W24_AT:W24_AT + 12]
    assert g[:2] == a[:2] == b[:2] == b'\x96\x00', ('etd word 24 header', g.hex(), a.hex())
    kept = scaled = 0
    for i in range(2, 12):
        out[W24_AT + i] = b[i] if g[i] == a[i] else int(g[i] * b[i] / a[i] + 0.5)
        kept, scaled = kept + (g[i] == a[i]), scaled + (g[i] != a[i])
    notes.append('dt_tune: etd word 24 at %#x = %s (%d values its own, %d scaled from GU\'s retune)' % (
        W24_AT, list(out[W24_AT:W24_AT + 12]), kept, scaled))
    return bytes(out)


def dt_merge(gu, c7, c8, kind, notes):
    """GU's file with 4U em018's value at every byte where the conversions of 4U em017 and em018 differ (Purple
    Gypceros' rule); where GU retuned such a value (SCALED, asserted to be the only ones) GU's value scaled by em018 / em017"""
    assert len(gu) == len(c7) == len(c8), (kind, 'sizes differ: convert both with --keep-ranges')
    delta = [i for i in range(len(gu)) if c7[i] != c8[i]]
    retuned = [i for i in range(len(gu)) if gu[i] != c7[i]]
    both = set(delta) & set(retuned)
    span = {o + k for o, f in SCALED.items() for k in range(struct.calcsize(f))}
    assert both <= span, (kind, 'GU retuned a byte where em017 and em018 differ: scale it', sorted(both - span))
    out = bytearray(gu)
    for i in delta:
        if i not in span: out[i] = c8[i]
    scaled = []
    for o, f in SCALED.items():
        g, a, b = (struct.unpack_from(f, x, o)[0] for x in (gu, c7, c8))
        assert g != a and a != b, ('not a retuned difference any more', hex(o))
        v = g * b / a
        struct.pack_into(f, out, o, int(v + 0.5) if f == '<H' else v)
        scaled.append('%#x: GU %s x %s / %s -> %s' % (o, round(g, 4), round(b, 4), round(a, 4), struct.unpack_from(f, out, o)[0]))
    notes.append('%s: GU em021_00 + %d bytes of 4U em017 -> em018 differences %s; GU\'s retunes of 4U Congalala kept '
                 '(%d bytes), scaled where both meet: %s' % (kind, len(delta), [hex(i) for i in delta][:48], len(retuned),
                                                             '; '.join(scaled)))
    return bytes(out), delta


def main():
    img = open(paths.GU_MAIN, 'rb').read()
    rom = RomFS(paths.GU_ROMFS)
    _, src = arcpack.read(open(SRC_4U, 'rb').read())
    S = {(p, t): d for p, t, d in src}
    _, gents = arcpack.read(rom.read(GU_ARC))
    notes = []
    ghash = {(phash(p), t): (p, t) for p, t, _ in gents}
    gman = manifest_of(img, ALLOC['donor_index'])
    G = {(p, t): d for p, t, d in gents}
    gfile = lambda k: G[ghash[fileid_entry(img, gman[k])]]          # GU em021_00's file of manifest field k
    assert ghash[fileid_entry(img, gman[0])] == (GU_MOD, T['MOD'])
    shared_4u(S, notes)

    # ---- our own files
    own, ents = {}, []
    mfiles, m4 = model(S, rom, G, notes)
    ents += mfiles
    own[0] = (P + 'mod\\em021_01', T['MOD'])
    skeleton_check(G[(GU_MOD, T['MOD'])], [d for p, t, d in mfiles if t == T['MOD']][0], notes)
    groups = sorted({x['group'] for x in m4['mesh_list']})
    ents.append((P + 'mod\\em021_01', T['XFS'], parts_xfs(gfile(3), groups, notes)))
    own[3] = (P + 'mod\\em021_01', T['XFS'])
    conv = lambda d, f: open(os.path.join(DT_DIR, d, f), 'rb').read()
    assert conv('dt_em017_gu_ranges', 'dtbase.bin') == conv('dt_em018_gu_ranges', 'dtbase.bin'), 'dtbase differs now'
    typ = ghash[fileid_entry(img, gman[33])][1]
    data, delta = dt_merge(gfile(33), conv('dt_em017_gu_ranges', 'dttune.bin'), conv('dt_em018_gu_ranges', 'dttune.bin'),
                           'dt_tune', notes)
    data = unconverted_blocks(data, notes)
    ents.append(('enemy\\dt_tune\\em021_01_dttune', typ, data))
    own[33] = ('enemy\\dt_tune\\em021_01_dttune', typ)
    import hagi_em021_01                 # carves: 4U High tables in s2, G in s4, GU's filler in s0 / s1 / s3
    for k, data in hagi_em021_01.files().items():
        path, typ = 'enemy\\hagi\\hagi_s%d_em021_01' % (k - 46), ghash[fileid_entry(img, gman[k])][1]
        ents.append((path, typ, data))
        own[k] = (path, typ)
    notes.append('carves: 4U em018 High / G tables in hagi s2 / s4 (tools/hagi_em021_01.py)')
    import ai_em021_01                   # its AI table: GU's with 4U's em-18 bodies
    assert ghash[fileid_entry(img, gman[37])] == ('enemy\\cmd_tbl\\em021_00_cmdtbl', ai_em021_01.EMC_TYPE)
    ents.append((ai_em021_01.PATH, ai_em021_01.EMC_TYPE, ai_em021_01.cmdtbl(
        gfile(37), S[(ai_em021_01.PATH_4U, ai_em021_01.EMC_TYPE)], img[emc.LEN_TABLE:emc.LEN_TABLE + emc.LEN_COUNT],
        notes)))
    own[37] = (ai_em021_01.PATH, ai_em021_01.EMC_TYPE)
    sys.path.insert(0, os.path.join(ROOT, 'monsters', 'desert_seltas', 'tools'))
    import routes_seltas as routes       # its Ancestral Steppe area data (AREA_FIELDS above)
    lens = img[emc.LEN_TABLE:emc.LEN_TABLE + emc.LEN_COUNT]
    scripts = [[emc.em_only(x, EM_4U, lens) for x in g] for g in emc.parse(S[(ai_em021_01.PATH_4U, ai_em021_01.EMC_TYPE)])[1]]
    plans = steppe_plan(routes, scripts, rom, notes)
    build_area = {'area_link': routes.area_link_file, 'area_eat': routes.area_eat_file,
                  'map_info': routes.map_info_file, 'area_select': routes.area_select_file}
    for k, kind in AREA_FIELDS.items():
        gp, typ = ghash[fileid_entry(img, gman[k])]
        assert gp == 'enemy\\%s\\em021_00' % kind, (k, gp)
        assert not any(o['mMapNo'] == AS_MAP for o in routes._arr(xfs.parse(gfile(k)))) if kind != 'map_info' else True, (
            'GU em021_00 has map-%d records now: keep them?' % AS_MAP, kind)
        data = build_area[kind](gfile(k), rom, plans, notes) if kind == 'map_info' else \
            build_area[kind](gfile(k), rom, plans, notes, AS_DONOR)
        ents.append(('enemy\\%s\\em021_01' % kind, typ, data))
        own[k] = ('enemy\\%s\\em021_01' % kind, typ)
    import effects_em021_01             # his PEL u + PSLs 0 / 2: em018_1, his gas records (effects_em021_01.py)
    fx_files, fx_late, fields = effects_em021_01.effects(G, gfile, lambda k: ghash[fileid_entry(img, gman[k])], notes)
    ents += fx_files
    own.update(fields)

    # ---- the shared GU em021_00 files: everything but what ours replace and em021_00's model (MOD, MRL, textures)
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
    notes.append('shared from em021_00: %d files kept, %d dropped (replaced or its model)' % (len(kept), len(drop)))
    # his PEL u / PSLs after the GU files they name (Desert Seltas' builder), the frenzy aura into the PEL u (its files
    # before it: Azure Rathalos' add_aura), then his shot family: its kind files, hit data, then the def (Tidal
    # Najarala's lesson: a def finds only what the arc has loaded), the def's file ID right after the own manifest files
    ents += fx_late
    frenzy_arc.EFFECT_FAMILY[EM_4U] = 17
    try:
        ents, aura_notes = frenzy_arc.add_aura('em021_01', EM_4U, SRC_4U, ents)
    finally:
        del frenzy_arc.EFFECT_FAMILY[EM_4U]
    notes += aura_notes
    import shots_em021_01
    n_own = len([k for k in OWN_ORDER if k in own])
    shot_ents, shot_extra = shots_em021_01.files(G, FILE_ID_BASE + n_own, notes)
    ents += shot_ents
    for p, t, d in ents:                        # a Congalala next to it keeps every GU file as GU's
        if (p, t) in G:
            assert G[(p, t)] == d, ('a file under GU\'s path differs from GU\'s', p)

    # ---- manifest: own fields -> our IDs (field order: IDs only ever grow), the rest = em021_00's IDs
    new_files, manifest, src_of = [], list(gman), {}
    assert set(own) <= set(OWN_ORDER) | set(OWN_LATE), 'add new own fields at the end of OWN_LATE: %s' % (
        set(own) - set(OWN_ORDER) - set(OWN_LATE))

    def own_field(k):
        fid = FILE_ID_BASE + len(new_files)
        assert fid <= FILE_ID_LAST, 'file IDs past the allocations.toml range: widen file_ids'
        new_files.append((fid,) + own[k])
        manifest[k] = fid
        src_of[k] = {0: 'its 4U model converted, on GU em021_00\'s materials, its 4U colours x GU detail',
                     3: 'GU em021_00 parts states, frenzy groups hidden',
                     37: 'GU em021_00_cmdtbl + 4U em017_cmd\'s em-18 bodies',
                     17: 'GU em021_00u + 4U em018_1, his gas records, the frenzy aura',
                     18: 'GU em021_00 bank-0 PSL + em018_1 slots',
                     20: 'GU em021_00 bank-2 PSL + em018_1 slots',
                     15: 'GU em021_00u tied SE list + his gas rows (4U 201 / 207 / 210)',
                     40: 'GU em021_00 + map 11 from 4U em018 stage 1 (routes_seltas)',
                     41: 'GU em021_00 + map 11 from 4U em018 stage 1 (routes_seltas)',
                     42: 'GU em021_00 + map 11 from 4U em018 stage 1 (routes_seltas)',
                     43: 'GU em021_00 + map 11 from 4U em018 stage 1 (routes_seltas)'}.get(k, 'converted (4U em018)')
    for k in [k for k in OWN_ORDER if k in own]:
        own_field(k)
    for p, t in shot_extra:                      # his shot family's def: outside the manifest, ID after its own
        fid = FILE_ID_BASE + len(new_files)
        assert fid <= FILE_ID_LAST, 'file IDs past the allocations.toml range: widen file_ids'
        new_files.append((fid, p, t))
    for k in [k for k in OWN_LATE if k in own]:
        own_field(k)
    for k in range(51):
        if k not in own and manifest[k] != -1: src_of[k] = 'shared (GU em021_00, its file ID)'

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
    json.dump(dict(monster='em021_01 (Emerald Congalala)', id='0x%x' % ALLOC['em_id'],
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
