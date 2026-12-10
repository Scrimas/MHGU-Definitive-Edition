"""build_sunken_hollow.py : Sunken Hollow (4U stage 2, m02) for MHGU, as an alias of GU stage 13, the Primal Forest
(11 areas; host = maps/sunken_hollow/package.toml gu_stage / folder, every GU path below follows it; the m07 / stage-7
names below are from the first host, stage 7), the map package maps/sunken_hollow (its tours: tools/tour4u.py;
notes/sunken-hollow.md).

  build_sunken_hollow.py [--out DIR]   write (default DIR = maps/sunken_hollow/romfs)
                                         DIR/nativeNX/arc/stage/m31d/{m31d,a00..a10}.arc
                                         DIR/nativeNX/loc/arc/stage/map_com/m31.arc
                                         DIR/nativeNX/sound/bgm/map/m31d/wav/m31aNNd.opus (4U str_m02 streams)
                                       report: dump/converted/sunken_hollow/sunken_hollow_report.json

Route = Heaven's Mount's (maps/heavens_mount/tools/build_heavens_mount.py: its generic helpers are reused,
monsters/stygian_zinogre/notes/heavens-mount.md has the lighting / filter rules): our arcs keep GU stage 7's INTERNAL
paths (stage\\m07d\\..., sound\\...\\m07d\\...), so every file ID GU computes for stage 7 resolves by path hash to our
resources; they ship at new RomFS paths (folder m31 = package.toml folder) that the core asks for while a quest on
the map runs (module/stage_alias.c). Stage 7's own files stay untouched. 4U m02 has 11 areas (4U
area-count table 0xe087b4: stage 2 -> 11, C), GU stage 13 too (0x162bbe8[13] = 11, C; [7] = 11 as well): 4U area
N = GU area N, the 4U area info SIS ships unchanged and no GU area is left over.

  area arcs a00..a10 (GU m07 aNN.arc as the base):
    - main model m07aNNd <- 4U m02aNNd (stage4u2gu convert_models / build_mrl / textures)
    - set schedulers: every GU one goes with its props; every 4U set scheduler of the area arc (all but -f / -col /
      -e0N / -k0N: -a0N, -sky, a05's -nolight) takes a GU slot -a00.. in name order (AREAS)
    - filter -f: GU's structure without its props, 4U light / fog values (Heaven's Mount's rules; 4U m02 has no weather
      filter -f01)
    - area SE: 4U m02aNNd bank, request, waves and call (tools/snd_area.py) replace GU's
  stage arc m31d.arc (GU m07d.arc): KowareObj schedulers: GU's own ones (none in m07d) dropped
    with their models; 4U m02a03d-k01..k04 (hit-breakable rocks, mId 1..4) ->
    m07a03d-k01..k04. Area stream STQR bgm_m07d <- 4U str_m02 streams (sequence = area).
  map_com m31.arc (GU m07.arc): area collision (5 kinds x 11 areas; a missing 4U shell -> its main file; area 6 without
    the parts 4U switches off at stage start, HIDDEN_PARTS), area info SIS (4U verbatim), item pops (4U m02d), stage
    effect lists m07_000 / m07_100 emptied, whole-map offsets = 4U m02's (aMap02 0x655f98 literals: W 60000, 11
    records), kowareObjData = 4U stage-2 state table A ((3, 1, 0) (3, 2, 1) (3, 3, 2) (3, 4, 3)), monster navigation:
    relation\\m07\\m07aNN regenerated from the 4U floors (GU ships 5 of them), point_pos of areas 1..10 from the 4U SIS
    (Heaven's Mount's rule), area 0 / way_point = GU's empty forms, area_patrol\\_map13 emptied; the per-area camera XFS
    etc\\m07aNNd-cam removed; the GU monsters' route files (package.toml [routes]: Khezu) rebuilt for the
    4U area graph at alloc.route_path (module/port.c route_c serves them for the monsters' own file IDs), with 4U's
    stage-2 walk points in the area_patrol of the [patrol] monsters (Gypceros).
Kept GU: the stage SE (snd_m07d), pec_m07d, snd_fs_ase07, setItemData, stage shells (gimmick flags 0x111, the
common set). Deviations / G: notes/sunken-hollow.md.
"""
import argparse, json, math, os, re, struct, sys, tomllib

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)                          # maps/sunken_hollow
ROOT = os.path.dirname(os.path.dirname(PKG))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import paths                                         # noqa: E402
sys.path.insert(0, paths.GU_PY)
import alloc, arcpack, sbc, sdl, snd_area, snd_bgm, xfs   # noqa: E402
import stage4u2gu as s4                              # noqa: E402
sys.path.insert(0, os.path.join(ROOT, 'maps', 'heavens_mount', 'tools'))
import build_heavens_mount as hm                     # noqa: E402  (generic stage-alias helpers, same rules)

A4, S4 = 2, 'm02'                                    # 4U stage
N4 = 11                                              # 4U areas (0xe087b4[2])
U4 = os.path.join(ROOT, 'dump', 'm02_unpacked')      # 4U loc/data/m02*.arc unpacked (done here when missing)
U4_ARCS = (S4,) + tuple('%sa%02d' % (S4, a) for a in range(N4))
STR4U = os.path.join(ROOT, 'dump', 'romfs', 'sound', 'bgm', 'str_map', S4)
JINGLE4U = os.path.join(ROOT, 'dump', 'romfs', 'sound', 'bgm', 'stage', 'wav', 'bgm_map_%s.mca' % S4[1:])
THEME4U = os.path.join(ROOT, 'dump', 'romfs', 'sound', 'bgm', 'stage', 'wav', 'bgm_stage_%s.mca' % S4[1:])
T_STQ4U = 0x3a6a5a4d                                 # 4U STRQ (str_m02, bgm_st_02 in m02.arc)
REPORT = os.path.join(ROOT, 'dump', 'converted', 'sunken_hollow', 'sunken_hollow_report.json')
PKGT = paths.package_toml('sunken_hollow')
STAGE, FOLDER = PKGT['gu_stage'], PKGT['folder']     # 13, 31
NGU = 11                                             # GU 0x162bbe8[13] (C)
G = 'm%02d' % STAGE
T_MOD, T_MRL, T_TEX, T_SDL = s4.T_MOD, s4.T_MRL, s4.T_TEX, s4.T_SDL
T_SBC, T_SIS, T_STQR, T_WMAP, T_REL = s4.T_SBC, s4.T_SIS, s4.T_STQR, s4.T_WMAP, s4.T_REL
T_IPS, T_IPL, T_PEL, T_KOD = hm.T_IPS, hm.T_IPL, hm.T_PEL, hm.T_KOD
T_SID, T_FLD = 0x0c6d4399, 0x6a1670f0      # table\stage\setItemData\mNNd, table\stageloorLvData\mNNd


# setItemData (sid: f32 1.0, u32 areas, 4 B per area; C from GU m03 / m07 / m11 / m13 / m24): every camp is
# 01 01 01 ff (the Primal Forest's area 10 too: its second camp), other areas 00 00 00 ff or a 02 .. .. NN entry (GU
# m11 / m13 / m24, meaning not traced). Sunken Hollow: the camp entry where the 4U area info has camp points (SIS
# section-0 kinds 0 / 1 / 2: area 0 only), 00 00 00 ff elsewhere (S: the Primal Forest's area-10 camp and its area 2 /
# 7 entries landed on Sunken Hollow's areas; user 2026-11-02 "do the area numbers fit?").
def set_item_data(d):
    import sis
    ver, n = struct.unpack_from('<fI', d, 0)
    assert n == N4 and len(d) == 8 + 4 * n, (n, len(d))
    out = bytearray(d[:8])
    camps = []
    for a in range(N4):
        kinds = {struct.unpack_from('<H', r, 16)[0] for r in sis_of(a)['sec'][0]}
        camp = {0, 1, 2} <= kinds
        out += bytes([1, 1, 1, 0xff] if camp else [0, 0, 0, 0xff])
        if camp: camps.append(a)
    return bytes(out), 'setItemData: camps %s (4U camp points; GU m13 had %s)' % (
        camps, [a for a in range(n) if d[8 + 4 * a] == 1])


# Levels (re-test 2026-11-02: "in areas with two levels (4, 6: web / ceiling) monsters do not climb between them; with
# the hunter under the web they should come down after a while"). GU's level system, from the data of every GU stage
# (C unless marked):
#   - floorLvData (fld: f32 1.1, u32 n, n x 9 B {u8 area, up to 7 floor ids, 0xff pad}; m10 / m11 / m12 / m13 / m26)
#     lists per area the "level" floors (m13: area 2 -> 2 / 4, 6 -> 2, 7 -> 4..7);
#   - relation attribute 16 (next to 1 walk / 2 / 4 / 8 by height, stage4u2gu relation_pairs) appears ONLY between a
#     non-level floor and a level floor (22 of 22 direct pairs, both ways, dir 0 up / 1 down, dy 350..1700), one or two
#     such links per area (S: the monsters' level change, e.g. m13a06 ground 1 <-> canopy 2, dy 949);
#   - the level floors' collision groups: every floor with a group word-2 bit 8 (GU m13a06 floor 2: w0 0x90 / 0x9c /
#     0xfb, w1 low 0x27, w2 8) is a level floor in all 10 GU areas with either (exactly the list in 4: m10a01, m12a05,
#     m13a02, m13a06; a subset elsewhere).
# 4U m02 marks its web / canopy floors the same way (w2 8, w1 low 0x28, w0 0x90 / 0x94 / 0xdd / 0xfb): area 4 floors 9 /
# 10 (y 1047 / 860, the webs), area 5 floor 1 (its only floor), area 6 floor 2 (y 1033 over ground 1 at 67) (C, the
# 4U g00 files). So: level floors = the 4U floors with a w2-bit-8 group (S: GU's own rule may list more); floorLvData
# gets them; a level floor L and a non-level floor F get attribute 16 when L is >= LEVEL_DY above F and at least
# LEVEL_COVER of L's vertices lie right over F (area 4: 9 <-> 3, 10 <-> 2; area 6: 2 <-> 1), the other pairs keep
# relation_pairs' attributes. G: 4U's own level logic (its monsters' web moves) is not traced in 4U code.
LEVEL_W2, LEVEL_DY, LEVEL_COVER = 8, 350.0, 0.5


def level_floors(gsbc):
    s = sbc.parse(gsbc)
    return sorted({struct.unpack_from('<I', s['groups'], 32 * i + 4)[0] >> 24 for i in range(s['nG'])
                   if struct.unpack_from('<I', s['groups'], 32 * i + 8)[0] & LEVEL_W2})


def cover(tris, pts):
    """share of pts with a triangle of tris (n, 3, xyz) right above or below them (x / z inside)"""
    import numpy as np
    A, B, C = tris[:, 0], tris[:, 1], tris[:, 2]
    e0, e1 = C - A, B - A
    d00 = e0[:, 0] ** 2 + e0[:, 2] ** 2; d01 = e0[:, 0] * e1[:, 0] + e0[:, 2] * e1[:, 2]; d11 = e1[:, 0] ** 2 + e1[:, 2] ** 2
    den = d00 * d11 - d01 * d01
    ok = np.abs(den) > 1e-6
    den = np.where(ok, den, 1)
    n = 0
    for x, y, z in pts:
        px, pz = x - A[:, 0], z - A[:, 2]
        d20 = px * e0[:, 0] + pz * e0[:, 2]; d21 = px * e1[:, 0] + pz * e1[:, 2]
        u = (d11 * d20 - d01 * d21) / den; v = (d00 * d21 - d01 * d20) / den
        n += bool((ok & (u >= 0) & (v >= 0) & (u + v <= 1)).any())
    return n / len(pts)


def relation_4u(gsbc, tpl):
    """GU relation XFS of a converted 4U g00 (stage4u2gu relation_for + the level links above) -> (bytes, what)"""
    fl = s4.collision_floors(gsbc)
    pairs = s4.relation_pairs(fl)
    lv = level_floors(gsbc)
    links = []
    for L in lv:
        for F in sorted(fl):
            if not F or F in lv or fl[L][1] - fl[F][1] < LEVEL_DY: continue
            if cover(fl[F][0].reshape(-1, 3, 3), fl[L][0][::3]) >= LEVEL_COVER:
                pairs[(F, L)], pairs[(L, F)] = (16, 0), (16, 1)
                links.append('%d-%d' % (F, L))
    assert s4.relation_xfs(tpl, s4.relation_parse(tpl)) == tpl
    rows = s4.relation_table(fl, pairs)
    out = s4.relation_xfs(tpl, rows)
    assert s4.relation_parse(out) == rows
    desc = ' '.join('%d-%d:%d/%d' % (a, b, at, dr) for (a, b), (at, dr) in sorted(pairs.items()) if a < b)
    return out, 'floors %s, levels %s, level links %s, direct %s' % (sorted(fl), lv, links, desc)


def floor_lv_data(d):
    """floorLvData: the host's (Primal Forest) records -> one per Sunken Hollow area with level floors"""
    ver, n = struct.unpack_from('<fI', d, 0)
    assert len(d) == 8 + 9 * n, (n, len(d))
    recs = []
    for a in range(N4):
        lv = level_floors(sbc.convert_4u(collision_4u('%sa%02dd' % (S4, a), 'g00')[1]))
        if lv:
            assert len(lv) <= 7, (a, lv)
            recs.append(bytes([a] + lv + [0xff] * (8 - len(lv))))
    return struct.pack('<fI', ver, len(recs)) + b''.join(recs), 'floorLvData: Primal Forest areas %s -> %s' % (
        [d[8 + 9 * i] for i in range(n)], [(r[0], [x for x in r[1:] if x != 0xff]) for r in recs])
T_PP, T_WP, T_PATROL, T_CAMX = hm.T_PP, hm.T_WP, hm.T_PATROL, hm.T_CAMX
MEM4U = hm.MEM4U
# 4U stage-2 map class (stage init 0x6c5a74 case 2 -> 0x656040): its +0x10 function 0x655f98 calls 0x6c2ac8(obj, W,
# records, 11) with the literals {records, W} at 0x655fe0 (C). It also creates the KowareObj schedulers
# 0x6c2d4c(stage 2, area 3, k 1..4) (0x655f78.., C) and ends with 0x6c80b4 (below).
AMAP02_WMAP = 0x655fe0
KOD_4U, KOD_VITAL, PEL_EMPTY = hm.KOD_4U, hm.KOD_VITAL, hm.PEL_EMPTY
T_SOUND = hm.T_SOUND
UBASEMODEL, GRASS2, BILLBOARD = hm.UBASEMODEL, hm.GRASS2, hm.BILLBOARD
# GU area -> (4U main model, {GU set-scheduler slot: 4U scheduler}): every 4U set of the area arc (C: the list below
# is the arcs' SDL entries minus -f / -col / -e0N / -k0N)
SETS4U = {0: ['a00', 'sky'], 1: ['a00', 'sky'], 2: ['a00'], 3: ['a00', 'sky'], 4: ['sky'], 5: ['a01', 'nolight', 'sky'],
          6: ['a00'], 7: ['a00', 'a01'], 8: ['a00', 'sky'], 9: ['sky'], 10: ['a00']}
AREAS = {a: ('stage\\%sd\\%sa%02dd\\%sa%02dd' % (S4, S4, a, S4, a),
             {'a%02d' % k: '%sa%02dd-%s' % (S4, a, n) for k, n in enumerate(sets)}) for a, sets in SETS4U.items()}
# KowareObj: GU slot path -> (4U scheduler, mId, area); 4U kod (3, k, k - 1) = scheduler k0k
KOBJ = {'stage\\%sd\\%sa03d\\sdl\\%sa03d-k%02d' % (G, G, G, k): ('stage\\%sd\\%sa03d\\sdl\\%sa03d-k%02d' % (S4, S4, S4, k),
                                                               k, 3) for k in (1, 2, 3, 4)}
# Area 6: 0x6c80b4 (stage 2 branch 0x6c81b0, run at every stage-2 area load) sets model groups / collision parts
# 40..45 of area 6 from the stage state word +0x1c: 0x6c2f34(stage, 6, n, on) for n = 40..45, on = !bit for even n,
# bit for odd n (bits 0 / 1 / 2 for the pairs 40 / 41, 42 / 43, 44 / 45). The word is 0 at stage init (0x6c5a80) and
# changed only by 0x6c722c from a hunter action (0x79ff1c..: ids 1..4), so at quest start groups / parts 40, 42, 44 are
# on and 41, 43, 45 off (C for the code, S for "quest start"). The model has groups 40 / 42 / 44 only (all kept);
# the collision parts 41 / 43 / 45 are dropped (the hunter action that swaps them has no GU counterpart: DEVIATION).
HIDDEN_PARTS = {6: {41, 43, 45}}
ITEM_POPS = {('stage\\%sd\\%sd' % (G, G), T_IPS): 'stage\\m02d\\m02d',
             ('stage\\%sd\\%sd_low' % (G, G), T_IPL): 'stage\\m02d\\m02d',
             ('stage\\%sd\\%sd_high' % (G, G), T_IPL): 'stage\\m02d\\m02d_high',
             ('stage\\%sd\\%sd_g' % (G, G), T_IPL): 'stage\\m02d\\m02d_g'}
ROUTES = tomllib.load(open(os.path.join(PKG, 'package.toml'), 'rb')).get('routes', {})
ROUTE_TYPES = {'area_link': 0x4bf84f6f, 'area_select': 0x15e98d21, 'area_patrol': 0x0947f3c8, 'area_eat': 0x56d892d0,
               'map_info': 0x197e4d7a}
BEHAVIOUR = tomllib.load(open(os.path.join(PKG, 'package.toml'), 'rb')).get('behaviour', {})


def behaviour(em):
    """{sleep: [areas], eat: [areas]} of GU monster arc `em`: package.toml [behaviour.<em>] (4U class constants)"""
    own = BEHAVIOUR.get(em, {})
    assert own.get('sleep') and own.get('eat'), (em, 'no [behaviour] sleep / eat')
    return {k: own[k] for k in ('sleep', 'eat')}
MAP_INFO_HEAD, MAP_INFO_BLOCK = 12, 86      # 'MTD\0', u32, u32 28, then one 86-B block per map (C)


def unpack_4u():
    """4U arcs -> U4/<arc>/<path>.<type> (tools/arcpack.py unpack layout, read by stage4u2gu.u4_find)"""
    src = os.path.join(ROOT, 'dump', 'romfs', 'loc', 'data')
    if not all(os.path.exists(os.path.join(src, a + '.arc')) for a in U4_ARCS) or not os.path.exists(JINGLE4U) or \
            not os.path.exists(THEME4U):
        import subprocess
        subprocess.run([sys.executable, '-I', '-B', os.path.join(ROOT, 'tools', 'ctr.py'), 'x', paths.ROM_4U,
                        r'^/(loc/data/%s|sound/bgm/str_map/%s/|sound/bgm/stage/wav/bgm_(map|stage)_%s\.)' % (S4, S4, S4[1:]),
                        os.path.join(ROOT, 'dump', 'romfs')], check=True)
    for a in U4_ARCS:
        out = os.path.join(U4, a)
        if os.path.exists(os.path.join(out, '_order.txt')): continue
        ver, ents = arcpack.read(open(os.path.join(src, a + '.arc'), 'rb').read())
        order = []
        for path, th, data in ents:
            rel = path.replace('\\', '/') + '.%08x' % th
            os.makedirs(os.path.dirname(os.path.join(out, rel)), exist_ok=True)
            open(os.path.join(out, rel), 'wb').write(data)
            order.append(rel)
        open(os.path.join(out, '_order.txt'), 'w').write(''.join(r + '\n' for r in order))


def gu_file(rel):
    return hm.gu_file(rel)


u4, u4_has = hm.u4, hm.u4_has


def area_sound(k, ents, log):
    new = snd_area.convert_area(k, 'a%02d' % k, True, log, u4=U4, s4=S4, sg=G)
    mine = ('sound\\se\\map\\%sd\\%sa%02dd\\' % (G, G, k), 'sound\\call\\map\\%sd\\%sa%02dd' % (G, G, k))
    gone = [e for e in ents if e[1] in T_SOUND and e[0].startswith(mine)]
    return [e for e in ents if e not in gone] + new, '%d GU entries -> %d (4U %sa%02dd)' % (len(gone), len(new), S4, k)


# Colour corrector (test 2026-11-02: "camp too bright; right during the first-entry cutscene"): 4U m02a00d-f is the only
# m02 filter with ColorCorrectFilter mType 3 (factor 0.6; the other areas: type 2, 0.50..0.55, C). GU's stage filters
# use types 2 and 4 only (C: 186 correctors of every GU stage arc -f / -f01 / -f02), so GU's meaning of 3 is not one any
# GU stage was tuned for; it overexposed the camp. A 4U type outside GU_CC_TYPES keeps the host's own corrector
# (m13a00d: type 2, 0.52). G: what 4U's type 3 does (its shader is not traced); the cutscene, which looked right, runs
# GU's demo filter over ours (S).
GU_CC_TYPES = {2, 4}
# Camp "white veil" (re-test 2026-11-02, screenshot: tent, ground and background milky; right during the first-entry
# cutscene): 4U's MhFilter is a screen gradient from mTopPos 0 (Top colours) to mBottomPos 256 (Btm colours, alpha 0
# everywhere in m02), blend state 0; the camp's Top colours are the palest of m02 (Near 0.89 / 0.91 / 0.78, alpha 0.35).
# GU m13a00d's MhFilter object has no mTopPos / mBottomPos tracks (C; its MhFilter_top / _bottom, same class
# 0x60a943fd, have them; m13a01d's MhFilter has them too), so port_filter / filter_4u_only could not carry 4U's
# gradient and the pale Top colour lay over the whole screen with GU's default positions (S: the only area whose
# ported MhFilter lacked the positions). Where that happens, 4U's MhFilter goes onto the host's MhFilter_top (every
# same-name track, the positions included) and GU's MhFilter is switched off. G: why the cutscene looked right (its
# camera faces the bluish Top Far / Front side, or GU's event camera skips the filter: not traced).
MHF_CLASS = 0x60a943fd


def mhfilter_gradient(fd, f4):
    u = sdl.parse(f4)
    uo = {n: tr for i, n, c, tr in sdl.objects(u)}
    f = sdl.parse(fd)
    fo = {n: (c, tr) for i, n, c, tr in sdl.objects(f)}
    if 'MhFilter' not in uo or 'mTopPos' not in uo['MhFilter'] or 'MhFilter' not in fo or 'mTopPos' in fo['MhFilter'][1]:
        return fd, None
    c, tt = fo['MhFilter_top']
    assert c == MHF_CLASS == fo['MhFilter'][0] and 'mTopPos' in tt, 'no MhFilter_top with positions'
    done = []
    for k, e in uo['MhFilter'].items():
        if k in tt and tt[k]['kind'] == sdl.KIND_4U_TO_GU[e['kind']]:
            sdl.set_values(f, tt[k], sdl.values(u, e), times=e['times'])
            done.append(k)
    t = fo['MhFilter'][1]['Draw']
    sdl.set_values(f, t, [0] * len(t['times']))
    return sdl.build(f), '4U MhFilter -> MhFilter_top (%s), MhFilter.Draw=0' % ', '.join(done)


def gu_corrector(fd, gd, f4):
    """filter fd: the ColorCorrectFilter tracks back to the GU host's (gd) when 4U's (f4) type is not a GU one"""
    u = sdl.parse(f4)
    ut = {n: tr for i, n, c, tr in sdl.objects(u)}.get('ColorCorrectFilter', {})
    if 'mType' not in ut or set(sdl.values(u, ut['mType'])) <= GU_CC_TYPES:
        return fd, None
    f, g = sdl.parse(fd), sdl.parse(gd)
    ft = {n: tr for i, n, c, tr in sdl.objects(f)}['ColorCorrectFilter']
    gt = {n: tr for i, n, c, tr in sdl.objects(g)}['ColorCorrectFilter']
    done = []
    for k, e in ft.items():
        if k in gt and gt[k]['values'] is not None and gt[k]['kind'] == e['kind']:
            sdl.set_values(f, e, sdl.values(g, gt[k]), times=gt[k]['times'])
            done.append(k)
    return sdl.build(f), '4U type %s -> GU host corrector (%s)' % (sorted(set(sdl.values(u, ut['mType']))),
                                                                  ', '.join(done))


# Backdrop (test 2026-11-02: "area 2 -> 3, just before the border: missing / broken textures, like see-through
# crystals"): the area-2 tunnel to area 3 has gaps with no geometry behind them, seen through the blended crystal rock
# m02a02d-a06 (rock05, texture alpha 34..255, BSBlendAlpha in 4U too) and the blended floor / wall layers (ray cast of
# the 4U model + sets from inside the area, C). 4U area 2 ships no sky; 4U caps such holes with black shells where it
# does (m02a03d-sky00 mesh 28 / the black00 cards, m02a08d black00, m02a09d kuro: C), and GU always draws a sky behind
# its stages (every GU -f we replace carries the host's sky uBaseModels), so GU had nothing behind these gaps (S: what
# showed through is undefined). Every area without a 4U sky dome (no sky / sora texture in its arc: 2, 3, 7, 8, 9, 10,
# C) gets a closed sphere around the area in 4U's own black00 material (m02a03d-sky00's XfB__I0__m00_, BSSolid, the
# texture pure black, C), radius BACKDROP_R (beyond every 4U m02 area model but the sky domes, which stay in their own
# areas), placed by a clone of the area's first uBaseModel set object. DEVIATION / G: 4U's clear colour is not traced.
BACKDROP_AREAS = (2, 3, 7, 8, 9, 10)
BACKDROP_SRC, BACKDROP_MESH = 'stage\\%sd\\%sa03d\\%sa03d-sky00' % (S4, S4, S4), 28
BACKDROP_R, BACKDROP_SEG = 60000.0, (24, 12)


def backdrop_model(k):
    """(path, MRL, MOD, textures) of the area-k backdrop: one sphere mesh (both windings, so no cull state matters) in
    the 4U black00 material, written in convert_models' GU layout (header, groups, names, mesh, envelope of the 4U
    source mesh)"""
    import numpy as np
    d4, mrl4 = u4(BACKDROP_SRC, T_MOD), u4(BACKDROP_SRC, T_MRL)
    m = s4.modlib.parse(d4)
    x = m['mesh_list'][BACKDROP_MESH]
    name = m['material_names'][x['material']]
    nu, nv = BACKDROP_SEG
    th = np.linspace(0, np.pi, nv + 1); ph = np.linspace(0, 2 * np.pi, nu + 1)
    n = np.stack([np.outer(np.sin(th), np.cos(ph)), np.outer(np.cos(th), np.ones_like(ph)),
                  np.outer(np.sin(th), np.sin(ph))], -1).reshape(-1, 3)
    pos = n * BACKDROP_R
    uv = np.zeros((len(pos), 2))
    col = np.tile(np.uint8([127, 127, 127, 255]), (len(pos), 1))
    idx = []
    for j in range(nv):
        for i in range(nu):
            a, b = j * (nu + 1) + i, (j + 1) * (nu + 1) + i
            for t in ((a, b, a + 1), (a + 1, b, b + 1)):
                if len({tuple(pos[v].round(3)) for v in t}) < 3: continue
                idx += [t[0], t[1], t[2], 0xFFFF, t[0], t[2], t[1], 0xFFFF]
    vb = s4.encode_mesh_gu(pos, -n, uv, col).tobytes()
    ib = struct.pack('<%dH' % len(idx), *idx)
    groups = d4[m['offsets']['groups']:m['offsets']['groups'] + 32 * m['groups']]
    names = struct.pack('<128s', name.encode('ascii'))
    eo = m['envelopes_off']
    env = bytearray(d4[eo + 144 * BACKDROP_MESH:eo + 144 * (BACKDROP_MESH + 1)]); env[4:16] = b'\0' * 12
    d0 = x['group'] | (x['lod'] << 24)
    d1 = (1 | (x['shape'] << 1) | (x['sort'] << 2) | (x['alpha'] << 8) | (s4.GU_STRIDE << 16) | (x['prim'] << 24) |
          (x['binflip'] << 30))
    mesh = struct.pack('<HHIIIIIIIIBBHHHI', x['drawMode'], len(pos), d0, d1, 0, 0, s4.GU_FMT, 0, len(idx), 0, 0, 1, 1,
                       0, len(pos) - 1, 0)
    lo, hi = pos.min(0), pos.max(0)
    o_g = 0x84; o_m = o_g + len(groups); o_me = o_m + len(names); o_env = o_me + 48; o_vb = o_env + 144
    o_ib = o_vb + len(vb); end = o_ib + len(ib)
    hdr = struct.pack('<4shHHHIII', b'MOD\0', 0xD4, 0, 1, 1, len(pos), len(idx), 0)
    hdr += struct.pack('<10I', len(vb), 0, m['groups'], 0, o_g, o_m, o_me, o_vb, o_ib, end)
    hdr += struct.pack('<4f8f', 0.0, 0.0, 0.0, BACKDROP_R, *lo, 0.0, *hi, 0.0)
    mid, low, light, bj = m['metadata']
    hdr += struct.pack('<3IB3xI', mid, low, light | 0x80000000, bj, 1)
    gmod = hdr + groups + names + mesh + bytes(env) + vb + ib + b'\0' * 4
    assert len(gmod) == end + 4 and s4.modlib.parse(gmod)['mesh_list'][0]['numVertices'] == len(pos)
    gmrl, texs, rows = s4.build_mrl([(name, 0, name)], {0: mrl4})
    return 'stage\\%sd\\%sa%02dd\\%sa%02dd-backdrop' % (S4, S4, k, S4, k), gmrl, gmod, texs


def add_backdrop(k, tail, models, r):
    """clone the first uBaseModel of the area's set schedulers (tail) as the backdrop object at the origin"""
    path, gmrl, gmod, texs = backdrop_model(k)
    for i, (p, t, d) in enumerate(tail):
        s = sdl.parse(d)
        src = [(j, n, tr) for j, n, c, tr in sdl.objects(s) if c == UBASEMODEL and 'mpModel' in tr]
        if not src: continue
        j, n, tr = src[0]
        new = sdl.clone_object(s, j, 'backdrop', model=path, pos=(0.0, 0.0, 0.0))
        nt = {e['name']: e for e in s['ents'][new + 1:] if e['parent'] == new and e['times'] is not None}
        for key, v in (('mScale', (1.0, 1.0, 1.0)), ('mAngle', (0.0, 0.0, 0.0)), ('Draw', 1), ('mDrawMode', 1)):
            if key in nt: sdl.set_values(s, nt[key], [v] * len(nt[key]['times']))
        tail[i] = (p, t, sdl.build(s))
        models.append((path, gmrl, gmod, texs))
        r['backdrop'] = dict(model=path, scheduler=p, cloned=n, radius=BACKDROP_R)
        return
    raise SystemExit('area %d: no uBaseModel set object to place the backdrop' % k)


def build_area(k, rep):
    """hm.build_area for 4U m02 (no hidden groups, no weather filter)"""
    g, a4 = '%sa%02dd' % (G, k), '%sa%02dd' % (S4, k)
    ver, ents = arcpack.read(gu_file('arc/stage/%sd/a%02d.arc' % (G, k)))
    main4, sets4 = AREAS[k]
    gmain = 'stage\\%sd\\%s\\%s' % (G, g, g)
    d4, mrl4 = u4(main4, T_MOD), u4(main4, T_MRL)
    gmod, mats = s4.convert_models([(d4, '')], solid_alpha=s4.alpha_tested_4u(mrl4))
    s4.check_model(gmod, [d4])
    gmrl, texs, rows = s4.build_mrl(mats, {0: mrl4})
    models = [(gmain, gmrl, gmod, texs)]
    r = rep['a%02d' % k] = dict(model=gmain, source=main4, meshes=len(mats), materials=len(rows))
    drop = {gmain}
    gsets = [(p, d) for p, t, d in ents if t == T_SDL and re.search(r'-a0\d$', p)]
    for p, d in gsets:
        drop |= set(sdl.resource_paths(sdl.parse(d)))
    ents = [e for e in ents if not (e[1] == T_SDL and re.search(r'-a0\d$', e[0]))]
    tail = []
    r['sets'] = {}
    for slot, n4 in sets4.items():
        ns = sdl.parse(sdl.convert_4u(u4('stage\\%sd\\%s\\sdl\\%s' % (S4, a4, n4), T_SDL), drop_ctrl=s4.sdl_drop_ctrl,
                                      drop_keyless=True))
        hm.camcheck_drawmode(ns)
        ms, cols = hm.props_of(ns, r)
        assert not cols, (n4, 'a set scheduler with collision', cols)
        models += ms
        tail.append(('stage\\%sd\\%s\\sdl\\%s-%s' % (G, g, g, slot), T_SDL, sdl.build(ns)))
        r['sets'][slot] = dict(source=n4, objects=len(sdl.objects(ns)), props=[m[0] for m in ms])
    r['dropped_gu_sets'] = [p for p, d in gsets]
    if k in BACKDROP_AREAS: add_backdrop(k, tail, models, r)
    fpath = 'stage\\%sd\\%s\\sdl\\%s-f' % (G, g, g)
    k_f = [i for i, e in enumerate(ents) if e[0] == fpath and e[1] == T_SDL][0]
    gu_f = ents[k_f][2]
    fs = sdl.parse(gu_f)
    props = set(sdl.resource_paths(fs))
    gone = sdl.remove_objects(fs, lambda c, n: c in (UBASEMODEL, GRASS2, BILLBOARD))
    drop |= props - set(sdl.resource_paths(fs))
    f4 = u4('stage\\%sd\\%s\\sdl\\%s-f' % (S4, a4, a4), T_SDL)
    assert not u4_has('stage\\%sd\\%s\\sdl\\%s-f01' % (S4, a4, a4), T_SDL), 'a 4U m02 weather filter'
    fd, done = s4.port_filter(sdl.build(fs), f4)
    fd, own = hm.filter_4u_only(fd, f4)
    fd, cc = gu_corrector(fd, gu_f, f4)
    fd, mhf = mhfilter_gradient(fd, f4)
    ents[k_f] = (fpath, T_SDL, fd)
    r['filter'] = dict(dropped_objects=gone, ported=len(done), lights_4u_only=own, corrector=cc, mhfilter=mhf)
    ents, r['sound'] = area_sound(k, ents, r.setdefault('sound_log', []))
    out, ndrop = hm.ordered(ents, drop, hm.models_textures(models), models, tail)
    r['dropped_gu'] = dict(models=len(drop), textures=ndrop)
    return out


def item_model(ents):
    """the host's gathering model stage\\<G>d\\<G>d-item (MOD, MRL, its textures) -> GU m12's (ITEM_M12, Volcanic
    Hollow: 4U's model plus GU's groups 12 / 21) under the host's MOD / MRL path (the file ID the host loads), its
    textures at their m12 paths (named in its MRL); in place of the host's entries, textures first (item_pop_set
    comment). The group boxes are checked against 4U's model (same origin, ITEM_SAME_TOL)."""
    host = 'stage\\%sd\\%sd-item\\' % (G, G)
    m12 = {(p, t): d for p, t, d in arcpack.read(gu_file('arc/stage/m12d/m12d.arc'))[1]
           if p.startswith(ITEM_M12.rsplit('\\', 1)[0] + '\\')}
    boxes = []
    for d, u4fmt in ((u4(ITEM_4U, T_MOD), True), (m12[(ITEM_M12, T_MOD)], False)):
        boxes.append(s4_group_boxes(d, u4fmt))
    off = {g: max(abs(a - b) for a, b in zip(boxes[0][g], boxes[1][g])) for g in boxes[0] if g in boxes[1]}
    assert max(off.values()) <= ITEM_SAME_TOL, ('m12 item model groups differ from 4U\'s', off)
    new = [(p, t, d) for (p, t), d in m12.items() if t == T_TEX]
    new += [(host + '%sd-item' % G, t, m12[(ITEM_M12, t)]) for t in (T_MRL, T_MOD)]
    assert all(p in s4.mrl_textures(m12[(ITEM_M12, T_MRL)]) or t != T_TEX for p, t, d in new)
    k = min(i for i, e in enumerate(ents) if e[0].startswith(host))
    gone = [e[0] for e in ents if e[0].startswith(host)]
    return ents[:k] + new + [e for e in ents[k:] if not e[0].startswith(host)], dict(
        host_entries_removed=len(gone), entries=len(new), groups_m12=sorted(boxes[1]), groups_4u=sorted(boxes[0]),
        max_box_offset_vs_4u=round(max(off.values()), 1), m12_only=sorted(set(boxes[1]) - set(boxes[0])),
        u4_only=sorted(set(boxes[0]) - set(boxes[1])))


def s4_group_boxes(d, u4fmt):
    """{mesh group: (min y, max y, min x, max x)} of a stage model (4U or GU vertex layout)"""
    import numpy as np
    m = s4.modlib.parse(d)
    out = {}
    for x in m['mesh_list']:
        if u4fmt:
            pos = s4.read_mesh_4u(d, m, x)[0]
        else:
            st = x['stride']; b = m['offsets']['vb'] + x.get('streamOff', 0) + x['vertexStart'] * st
            pos = np.frombuffer(np.frombuffer(d[b:b + x['numVertices'] * st], np.uint8).reshape(-1, st)[:, 0:12]
                                .tobytes(), '<f4').reshape(-1, 3)
        b = (float(pos[:, 1].min()), float(pos[:, 1].max()), float(pos[:, 0].min()), float(pos[:, 0].max()))
        o = out.get(x['group'])
        out[x['group']] = b if o is None else (min(o[0], b[0]), max(o[1], b[1]), min(o[2], b[2]), max(o[3], b[3]))
    return out


def build_stage_arc(streams, rep):
    ver, ents = arcpack.read(gu_file('arc/stage/%sd/%sd.arc' % (G, G)))
    ents, rep['item_model'] = item_model(ents)
    rows = []; drop = set()
    gu_k = [(p, d) for p, t, d in ents if t == T_SDL and re.search(r'-k0\d$', p)]
    for p, d in gu_k:
        drop |= set(sdl.resource_paths(sdl.parse(d)))
    ents = [e for e in ents if not (e[1] == T_SDL and re.search(r'-k0\d$', e[0]))]
    models, tail, cols = [], [], []
    for gp, (p4, mid, area) in KOBJ.items():
        n_se = len(hm.se_tracks(sdl.convert_4u(u4(p4, T_SDL), drop_ctrl=lambda c, n: c == s4.EFFECT_CTRL,
                                               drop_keyless=True)))
        sd = s4.convert_kobj(p4, mid, n_se, se_area=(area, area))
        ns = sdl.parse(sd)
        ms, cs = hm.props_of(ns, rep)
        models += [m for m in ms if m[0] not in [x[0] for x in models]]
        cols += [c for c in cs if c[0] not in [x[0] for x in cols]]
        tail.append((gp, T_SDL, sd))
        objs = [(n, hex(c)) for i, n, c, tr in sdl.objects(ns)]
        rows.append((gp, p4, 'mId %d' % mid, [m[0] for m in ms], [c[0] for c in cs], objs))
    ents = [(p, t, streams if t == T_STQR else d) for p, t, d in ents]
    out, ndrop = hm.ordered(ents, drop, hm.models_textures(models), models, cols + tail)
    rep['stage_arc'] = dict(kobj=rows, dropped_gu_kobj=[p for p, d in gu_k], dropped_gu_models=sorted(drop),
                            dropped_gu_textures=ndrop)
    return out


def collision_4u(area, kind):
    """4U m02aNNd collision of one kind; a missing shell -> the main file of its family"""
    for kk in (kind, kind.replace('-shell', '')):
        p = 'stage\\%sd\\%s\\collision\\%s-a-%s' % (S4, area, area, kk)
        if u4_has(p, T_SBC):
            return kk, u4(p, T_SBC)
    raise SystemExit('4U collision %s %s missing' % (area, kind))


def wholemap_points_4u():
    """4U m02's per-area point of its whole-map records (24 B {s32 x, s32 z, u32, f32 10000, u16, s16 x, y, z}, as
    maps/heavens_mount wholemap_4u): GU's 20-B records end with the supply rocket's landing point the same way
    (stage4u2gu.py "Supply rocket", issue #47); (0, 0, 0) = none"""
    m = open(MEM4U, 'rb').read()
    recs = struct.unpack_from('<I', m, AMAP02_WMAP - 0x100000)[0]
    return [struct.unpack_from('<3h', m, recs + 24 * a + 0x12 - 0x100000) for a in range(N4)]


def wholemap_offsets(d):
    """GU whole-map records (f32, u32 n, n x 20 B {s32 x, s32 z, ...}) with 4U m02's offsets for areas 0..10"""
    m = open(MEM4U, 'rb').read()
    u = lambda a: struct.unpack_from('<I', m, a - 0x100000)[0]
    recs, w = u(AMAP02_WMAP), u(AMAP02_WMAP + 4)
    offs = [struct.unpack_from('<2i', m, recs + 24 * a - 0x100000) for a in range(N4)]
    b = bytearray(d)
    assert struct.unpack_from('<I', b, 4)[0] == NGU and len(b) == 8 + 20 * NGU, len(b)
    for a, o in enumerate(offs):
        struct.pack_into('<2i', b, 8 + 20 * a, *o)
    return bytes(b), 'whole-map offsets -> 4U m02 %s (W %d)' % (offs, w)


# Gathering points (tools/stage4u2gu.py "item pops": IPS = the points, 4U positions = Sunken Hollow's own; IPL = the
# item lists by rank). Both games share the point vocabulary (type 0 gather / 2 mine / 3 bugs; icons 3 herbs, 5
# mushrooms, 7 bones, 9 / 10 ore, 11 honey, 20 spider webs: C, GU m13 and every GU stage's points with these items) but
# not the bug icon: 4U 13, GU 21..26 (21 the commonest, C) -> 21. The IPL item IDs are 4U's: GU IDs by English name
# (2026-11-02: they were shipped as 4U IDs, i.e. wrong items). No item is added for a map: a 4U item GU lacks takes the
# GU item of the same type, icon and colour, nearest rarity then price (the maintainer's rule, notes/porting-guide.md
# Phase 5 "Gathering", maps/heavens_mount/tools/items_heavens_mount.py; C: 4U v1.1 item table, GU itemData; the
# scratchpad search of 2026-11-11 over every GU item):
#   Stam Nectar: Water (kinsect feed, r3, stamina colour 7)  -> Heavy Jelly (r4, colour 7; Heaven's Mount's Stam
#                                                               Nectar: Dragon takes the same)
#   Stamina+ Nectar (r4, colour 7)                           -> Heavy Jelly (r4, colour 7)
#   Nectar: Water+ (r4, water colour 3)                      -> Water Ambrosia (r4, colour 3; as Nectar: Dragon+ ->
#                                                               Dragon Ambrosia)
#   Speed Nectar: Water+ (r5, colour 0)                      -> Speed Jelly+ (r5, colour 0)
#   Glueglopper (a cricket, r4, colour 8)                    -> Blossom Cricket (r4, colour 8: Heaven's Mount's)
# Sulfur Crystal (an ore, r1, carry 99) has none: GU's only items of its icon and colour are account or special items
# (Auristone Piece r3 carry 10, Auristone Chunk, Zaruba Fragment, a Fusion Material), so it is dropped and its share
# goes to the list's most likely entry, as Gossamite Ore on Heaven's Mount.
ITEM_SUBSTITUTES = {'Stam Nectar: Water': 'Heavy Jelly', 'Stamina+ Nectar': 'Heavy Jelly',
                    'Nectar: Water+': 'Water Ambrosia', 'Speed Nectar: Water+': 'Speed Jelly+',
                    'Glueglopper': 'Blossom Cricket'}
ITEM_DROPPED = {'Sulfur Crystal'}
BUG_ICON_4U, BUG_ICON_GU = 13, 21
# Gathering points and their models (tests 2026-11-02: "ore outcrops too deep", "some ores and plants still too
# deep", then "the area-2 ore is too high now"; user: "Volcanic Hollow is practically the same area, can't you read the
# heights from the GU map?").
# GU stage 12 (Volcanic Hollow) is Sunken Hollow's geometry: its g00 collision shares 98.7..100 % of the 4U vertices
# in areas 0, 1, 3, 4, 5, 7, 10 (same area numbers, same SIS exits), area 6 is a subset of 4U's (99 % of GU's
# vertices in 4U, 48 % the other way), areas 8 (72 / 83 %), 2 and 9 (~10 %) were rebuilt (C, M12_SAME). Its IPS keeps
# 4U's points: 16 of the 30 at the same x / z, all of them at the same height (C). They sit as deep as 4U's (ore
# rocks +36..+54 under GU m12's own visible ground) because GU's stage gathering model differs per stage:
# stage\mNNd\mNNd-item\mNNd-item (in the stage arc; mesh group = item model: 1 / 2 mushroom, 3 / 4 ore, 5 / 6 seeds,
# 7 / 8 herb, 9 / 10 hive, 11 / 12 bone, 20 spider web, 21 bug; C from their textures) has m12's ore rock reaching y
# 170, m13's (the Primal Forest host's) 103, and only m12 has group 20 (4U's spider webs had no model on the host).
# User 2026-11-03 (final): GU's models are fine, the spawn POSITIONS (x / z and height) must be 4U's. 4U m02's own
# model stage\m02d\m02-item\m02-item (static, 29 meshes; C) and GU m12's (Volcanic Hollow) share every common mesh
# group at the same origin and size (boxes within 13, C: item_model asserts it): 1 / 2 kino, 3 / 4 ore (y -95..169;
# the Primal Forest host's rock reaches 103, the first tests' "too deep" on 4U heights), 5 / 6 tane, 7 / 8 kusa, 9 /
# 10 hati, 11 bone, 20 web; m12 adds GU's 12 (second bone) and 21 (bug spot) that 4U lacks, so m31d.arc ships m12's
# model under the host's path (item_model) and needs no height offset. Placement (item_pop_set, random_groups): every
# fixed point and every random-group position keeps 4U's x / z and height; only one deeper than GU m12's deepest own
# point of its class (gather_ground uphill measure: the highest visible surface over the point / a ring of radius 30;
# GU m12's points measure the same model on the same geometry) is raised to that depth, never so far that the ground
# right under it is lower than at GU m12's most raised own point (GATHER_M12, C). No point takes a GU position.
# class -> (deepest uphill measure, highest centre measure) over GU m12's own points (C)
GATHER_M12 = {'ore': (67.0, 36.0), 'ore0': (144.0, 2.0), 'gather': (104.0, -33.0)}
ORE_ICONS = (9, 10)                                  # kind-0 points with these icons draw an ore rock
NO_MODEL_ICONS = (20,)                               # 4U spider webs (GU icon 20): hang in the air
ITEM_4U = 'stage\\m02d\\m02-item\\m02-item'
ITEM_M12 = 'stage\\m12d\\m12d-item\\m12d-item'
ITEM_SAME_TOL = 15.0                 # group boxes of m12's model vs 4U's (C: max 5, the hive group)


def gather_class(r):
    if r[0x1e] == 2: return 'ore'
    if r[0x1e] == 0 and r[0x1f] in ORE_ICONS: return 'ore0'
    if r[0x1e] == 0 and r[0x1f] not in NO_MODEL_ICONS: return 'gather'
    return None


def area_tris(a):
    """4U area a's visible triangles: main model + every set scheduler's models at their mPos (n, 3, xyz)"""
    import numpy as np
    from mod4u2gu import strip_triangles
    main4, sets4 = AREAS[a]
    srcs = [(main4, (0.0, 0.0, 0.0))]
    for n4 in sets4.values():
        s = sdl.parse(u4('stage\\%sd\\%sa%02dd\\sdl\\%s' % (S4, S4, a, n4), T_SDL))
        for i, nm, c, tr in sdl.objects(s):
            if 'mpModel' in tr and sdl.values(s, tr['mpModel'])[0]:
                srcs.append((sdl.values(s, tr['mpModel'])[0],
                             sdl.values(s, tr['mPos'])[-1][:3] if 'mPos' in tr else (0.0, 0.0, 0.0)))
    out = []
    for p, off in srcs:
        d = u4(p, T_MOD)
        m = s4.modlib.parse(d)
        for x in m['mesh_list']:
            pos, nrm, uv, col = s4.read_mesh_4u(d, m, x)
            if s4.hidden_4u(col, m['material_names'][x['material']]): continue
            t = np.array(strip_triangles(m['ib'], x['indexStart'], x['numIndices']), np.int64) - x['vertexStart']
            if len(t):
                q = pos + np.array(off)
                out.append(np.stack([q[t[:, 0]], q[t[:, 1]], q[t[:, 2]]], 1))
    return np.concatenate(out)


def gather_ground(tris, x, y, z):
    """(max over the point and a ring of radius 30, value at the point) of (nearest surface above the point within
    400) - y; None where no surface"""
    import numpy as np
    A, B, C = tris[:, 0], tris[:, 1], tris[:, 2]
    e0, e1 = C - A, B - A
    d00 = e0[:, 0] ** 2 + e0[:, 2] ** 2; d01 = e0[:, 0] * e1[:, 0] + e0[:, 2] * e1[:, 2]; d11 = e1[:, 0] ** 2 + e1[:, 2] ** 2
    den = d00 * d11 - d01 * d01
    ok = np.abs(den) > 1e-6
    den = np.where(ok, den, 1)
    out = []
    ring = np.linspace(0, 2 * np.pi, 8, endpoint=False)
    for sx, sz in [(x, z)] + [(x + 30 * np.cos(w), z + 30 * np.sin(w)) for w in ring]:
        px, pz = sx - A[:, 0], sz - A[:, 2]
        d20 = px * e0[:, 0] + pz * e0[:, 2]; d21 = px * e1[:, 0] + pz * e1[:, 2]
        u = (d11 * d20 - d01 * d21) / den; v = (d00 * d21 - d01 * d20) / den
        h = A[:, 1] + u * e0[:, 1] + v * e1[:, 1]
        h = h[ok & (u >= -1e-4) & (v >= -1e-4) & (u + v <= 1 + 1e-4) & (np.abs(h - y) < 400)]
        if len(h):
            up = h[h >= y - 30]
            out.append(float(up.min() if len(up) else h.max()) - y)
        elif sx == x and sz == z:
            out.append(None)
    top = [g for g in out if g is not None]
    return (max(top) if top else None), out[0] if out else None


def m12_points():
    """GU m12's IPS points per area: [(x, y, z, kind, icon)]"""
    E = {(p, t): d for p, t, d in arcpack.read(gu_file('loc/arc/stage/map_com/m12.arc'))[1]}
    n, (s1, _, _) = s4.ips_sections(E[('stage\\m12d\\m12d', T_IPS)])
    return [[struct.unpack_from('<3f', r, 4) + (r[0x1e], r[0x1f]) for r in recs] for recs in s4.ips_points(s1, n)]


def item_pop_set(d):
    n, (s1, s2, s3) = s4.ips_sections(d)
    pts = s4.ips_points(s1, n)
    gu = m12_points()
    moved = 0
    areas = []
    placed = []
    for a, recs in enumerate(pts):
        out = []
        tris = None
        for r in recs:
            r = bytearray(r)
            if r[0x1f] == BUG_ICON_4U:
                r[0x1f] = BUG_ICON_GU; moved += 1
            cls = gather_class(r)
            if cls:
                x, y, z = struct.unpack_from('<3f', r, 4)
                near = min((((x - gx) ** 2 + (z - gz) ** 2) ** 0.5, gy - y) for gx, gy, gz, k, i in gu[a]
                           if k == r[0x1e] and i == r[0x1f]) if any(k == r[0x1e] and i == r[0x1f]
                                                                   for _, _, _, k, i in gu[a]) else None
                tris = area_tris(a) if tris is None else tris
                g, c = gather_ground(tris, x, y, z)
                deep, high = GATHER_M12[cls]
                lift = 0.0
                if g is not None and g > deep:
                    lift = g - deep if c is None else min(g - deep, c - high)
                if lift > 0:
                    struct.pack_into('<f', r, 8, y + lift)
                placed.append('a%d pt%d %s icon %d: uphill %s centre %s%s%s' % (
                    a, r[0], cls, r[0x1f], '-' if g is None else '%+.0f' % g, '-' if c is None else '%+.0f' % c,
                    ' -> raised %.0f' % lift if lift > 0 else ', 4U height',
                    '' if near is None or near[0] > 5 else ' (GU m12 same point, dy %+.0f)' % near[1]))
            out.append(bytes(r))
        areas.append(out)
    s2, s3, grp = random_groups(n, s2, s3, placed)
    new = s4.ips_build(n, (s4.ips_pack_points(areas), s2, s3))
    assert len(new) == len(d)
    return new, 'points per area %s, bug icon %d -> %d on %d point(s), random groups %s, placement %s' % (
        [len(a) for a in pts], BUG_ICON_4U, BUG_ICON_GU, moved, grp, placed)


# Random gathering groups (C, the IPS of 4U m02 and GU m12): section 2 holds per area a list of groups, each a list of
# 28-B positions (f32 x y z, radius, height, 4 bytes), section 3 per group the point types it may become, 6 B each
# (chance %, item list, 2 bytes, kind, icon); per quest the point shows at one of the group's positions (S, 4U's
# random gathering spots). 4U m02 has 2..4 groups in areas 1..9 (more than its fixed points). GU m12 keeps them at the
# same positions (most within 0..40, C) with GU's bug icons where 4U has 13 / 14: 21 / 22 (areas 5 / 6, C), so the
# port maps those (BUG_ICONS; they had stayed 4U's: GU's 13 / 14 are other item kinds) and runs the fixed points'
# height check (gather_ground / GATHER_M12) on every position of a group of plants / ores.
BUG_ICONS = {13: 21, 14: 22}


def random_groups(n, s2, s3, placed):
    s2, s3 = bytearray(s2), bytearray(s3)
    icons, lifted = 0, []
    for a in range(n):
        o2, c2 = struct.unpack_from('<2I', s2, 8 * a)
        o3, c3 = struct.unpack_from('<2I', s3, 8 * a)
        assert c2 == c3, (a, c2, c3)
        tris = None
        for g in range(c2):
            po, pc = struct.unpack_from('<2I', s2, o2 + 8 * g)
            eo, ec = struct.unpack_from('<2I', s3, o3 + 8 * g)
            ents = [s3[eo + 6 * i:eo + 6 * i + 6] for i in range(ec)]
            for i, e in enumerate(ents):
                if e[4] == 3 and e[5] in BUG_ICONS:
                    s3[eo + 6 * i + 5] = BUG_ICONS[e[5]]; icons += 1
            kinds = {(e[4], e[5]) for e in ents}
            r = bytearray(0x20); r[0x1e], r[0x1f] = min(kinds)
            cls = gather_class(r)
            for i in range(pc):
                o = po + 28 * i
                x, y, z = struct.unpack_from('<3f', s2, o)
                tag = 'a%d group %d pos %d %s icons %s' % (a, g, i, cls, sorted(k[1] for k in kinds))
                if not cls:
                    placed.append('%s: 4U height (no model check)' % tag); continue
                tris = area_tris(a) if tris is None else tris
                gg, c = gather_ground(tris, x, y, z)
                deep, high = GATHER_M12[cls]
                lift = 0.0
                if gg is not None and gg > deep:
                    lift = gg - deep if c is None else min(gg - deep, c - high)
                if lift > 0:
                    struct.pack_into('<f', s2, o + 4, y + lift); lifted.append('a%d g%d p%d +%.0f' % (a, g, i, lift))
                placed.append('%s: uphill %s centre %s%s' % (tag, '-' if gg is None else '%+.0f' % gg,
                                                            '-' if c is None else '%+.0f' % c,
                                                            ' -> raised %.0f' % lift if lift > 0 else ', 4U height'))
    return bytes(s2), bytes(s3), dict(bug_icons=icons, raised=lifted)


_GU_ITEM = None


def gu_item_ids():
    global _GU_ITEM
    if _GU_ITEM is None:
        from romfs import RomFS
        import gmd, gear4u
        gu = gmd.gmd_strings(gear4u.gu_arc(RomFS(paths.GU_ROMFS).read('/nativeNX/eng/arc/resident_eng.arc'))[
            'eng\\table\\itemData_eng'])
        _GU_ITEM = {}
        for i in range(0, len(gu), 2):
            _GU_ITEM.setdefault(gu[i], i // 2)
    return _GU_ITEM


def item_pop_list(d):
    from items4u import text_4u
    names4, gid = text_4u('eng')[0], gu_item_ids()
    assert all(g in gid for g in ITEM_SUBSTITUTES.values()), 'a substitute GU lacks'
    n1, size1, off2, n2, size2 = struct.unpack_from('<5I', d, 0x10)
    out = bytearray(d)
    dropped, subst, lists = set(), set(), 0
    for base, n in ((0x24, n1), (0x24 + off2, n2)):
        for i in range(n):
            off, cnt = struct.unpack_from('<2I', d, base + 8 * i)
            o = base + off
            ents = [list(struct.unpack_from('<BBH', d, o + 4 * k)) for k in range(cnt)]
            assert d[o + 4 * cnt] == 0xff, ('IPL list end', i)
            keep, lost = [], 0
            for pc, c, it in ents:
                nm = ITEM_SUBSTITUTES.get(names4[it], names4[it])
                if nm != names4[it]: subst.add('%s -> %s' % (names4[it], nm))
                if nm in gid: keep.append([pc, c, gid[nm]])
                else:
                    assert names4[it] in ITEM_DROPPED, ('4U item %r: no GU item, no substitute' % names4[it])
                    lost += pc; dropped.add(names4[it])
            for e in sorted(keep, key=lambda e: -e[0])[:1]:
                e[0] += lost                                  # the left-out share to the likeliest entry
            while len(keep) < cnt:                            # same size: pad with the likeliest entry at 0 %
                keep.append([0, keep[0][1], keep[0][2]] if keep else [0, 0, 0])
            for k, (pc, c, it) in enumerate(keep):
                struct.pack_into('<BBH', out, o + 4 * k, pc, c, it)
            lists += 1
    return bytes(out), '%d lists, items -> GU IDs, substituted %s, left out %s' % (lists, sorted(subst), sorted(dropped))


def kod_4u():
    m = open(MEM4U, 'rb').read()
    p = struct.unpack_from('<I', m, KOD_4U + 4 * A4 - 0x100000)[0]
    out = []
    while m[p - 0x100000] != 255:
        out.append(tuple(m[p - 0x100000:p - 0x100000 + 3])); p += 3
    return out


def build_kod(d):
    ver, n = struct.unpack_from('<fI', d, 0)
    old = [struct.unpack_from('<4BH', d, 8 + 6 * i) for i in range(n)]
    rows = [(a, mid, bit, 0, KOD_VITAL) for a, mid, bit in kod_4u()]
    assert rows == [(3, k, k - 1, 0, KOD_VITAL) for k in (1, 2, 3, 4)], rows
    return struct.pack('<fI', ver, len(rows)) + b''.join(struct.pack('<4BH', *r) for r in rows), (old, rows)


def sis_of(a):
    import sis
    return sis.parse(u4('stage\\%sd\\%sa%02dd\\%sa%02dd-info' % (S4, S4, a, S4, a), T_SIS))


def area_graph():
    """4U Sunken Hollow area graph {area: neighbours} over areas 1..10: the SIS exits, made two-way (monsters leave
    by flying / climbing, as Heaven's Mount's), the hunters' own exits first. Areas 4 and 8 have 5 neighbours; GU's
    area_select row takes 4 next areas, so select_rows cuts each row (Status 0 leaves out the added 4 -> 7 / 8 -> 2),
    but every pair keeps its exit / entry points and way points: 2 -> 8 and 7 -> 4 are picked from areas 2 / 7, and
    without an entry point from them GU's 0xb3e4c keeps the monster at its old coordinates (test 2026-11-03 audit)"""
    g = {a: sorted({r[17] for r in sis_of(a)['sec'][1]} - {a}) for a in range(N4)}
    two = {a: list(ns) for a, ns in g.items()}
    for a in g:
        for b in g[a]:
            if a not in two[b]: two[b].append(a)
    return {a: [b for b in ns if b] for a, ns in two.items() if a}


def point_pos_4u(a, graph):
    """point_pos of area a (1..10) -> (file, what): hm.point_pos_4u's records from the 4U m02 SIS"""
    import math
    s = sis_of(a)['sec']
    exits, arrs = {}, {}
    for r in sorted(s[1], key=lambda r: r[16]):
        exits.setdefault(r[17], struct.unpack_from('<3f', r, 4))
    for r in sorted(s[2], key=lambda r: r[16]):
        arrs.setdefault(r[17], (struct.unpack_from('<3f', r, 4), struct.unpack_from('<H', r, 18)[0]))
    deg = lambda u: (u * 360 + 32768) // 65536 % 360

    def rec(pos, flags, var, ang, other):
        return struct.pack('<3fHHHHfhBBI', *pos, flags, 0, 0, var, 500.0, (ang + 180) % 360 - 180, other, 0,
                           0xffffffff)
    recs, what = [], []
    for b in graph[a]:
        edge, face = arrs[b] if b in arrs else (exits[b], None)
        far = exits.get(b, edge)
        if face is None:   # no 4U arrival from b: face from the exit toward the area (atan2 on x / z, GU yaw sense)
            face = int(math.atan2(edge[0] - far[0], edge[2] - far[2]) / math.pi * 32768) & 0xffff
        ang = deg(face)
        recs += [rec(far, 1, 0, ang, b), rec(edge, 1, 2, ang, b), rec(edge, 2, 0, ang + 180, b),
                 rec(far, 2, 2, ang + 180, b)]
        what.append('%d%s%s' % (b, '' if b in arrs else ' (no arrival)', '' if b in exits else ' (no exit)'))
    pts = [p for p, _ in arrs.values() if p]
    c = [sum(p[k] for p in pts) / len(pts) for k in range(3)]
    p, u = min(arrs.values(), key=lambda pu: sum((pu[0][k] - c[k]) ** 2 for k in range(3)))
    recs.append(struct.pack('<3fHHHHfhBBI', *p, 0x34, 0, 0, 2, 500.0, (deg(u) + 180) % 360 - 180, 0, 0, 0xffffffff))
    return (hm.PP_HEAD + struct.pack('<I', len(recs)) + b''.join(recs),
            'point_pos: %d 4U points, entry / exit for areas %s + one fixed point' % (len(recs), ', '.join(what)))


# Monster paths (test 2026-11-02: "Deviljho always ran into the wall when changing areas, probably 2 -> 3"; user: is
# there an AI for where / when monsters walk, check against MH4U). How GU moves a monster to the next area (C, notes
# of heaven's-mount.md section 4): exit = the current area's point_pos record with flags bit 1 for the next area
# (variant 0 = the edge the route follower walks to, variant 2 = the far point of the exit script), entry = the next
# area's record with bit 0 for the area left; the follower walks the way_point graph (straight to the edge when the
# area has none); every record carries a monster-group mask (+28). 4U keeps no monster points (S), so the port had
# built them from the hunters' SIS exits / arrivals with mask 0xffffffff and no way points: in area 2 the exit to 3
# was the hunters' tunnel mouth (-1494, -26, 5430), 292 above the floor under it, reached in a straight line.
# GU m12 (Volcanic Hollow, Sunken Hollow's geometry, M12_SAME) ships Capcom's monster points and way points for that
# geometry: SIS exits identical in every area but 2 (moved 100..300) and 9 (rebuilt) (C). Its monster graph (point_pos
# exits / entries, C) is not the hunters': 1 [2 4], 2 [1 3 6 7 8], 3 [2 4 8 9], 4 [1 3 5 6], 5 [4 8], 6 [2 4 7 8],
# 7 [2 6], 8 [2 3 6 9], 9 [3 8] (no 1-7, 1-10, 2-4, 5-8). The port keeps the 4U exit graph (route files) and takes,
# per transition a -> b of it, GU m12's records of area a for b (exits and entries, their masks) when GU m12 has both
# directions there and every one of them stands on the 4U ground (pp_valid: the floor distance GU's own g00 gives
# matched within PP_TOL by 4U's g00), else the 4U-built four; plus GU m12's special points (other area 0: flags 0x14
# / 0x20 / 0x34 / 0x40 / 0x80 / 0x1000 / 0x4000 / 0x8000, GU's own vocabulary) that pass the same test; the 4U fixed
# point 0x34 only where none is left. way_point: GU m12's own file in the areas of identical geometry (M12_SAME and
# 6, whose GU geometry is a subset of 4U's), else GU's empty form (2, 8, 9). S: GU's points / way points on the same
# geometry keep the monsters off the walls; G: GU's per-group choices (which monster takes which record) are kept as
# they are.
PP_TOL = 60.0
M12_SAME = (0, 1, 3, 4, 5, 7, 10)    # GU m12 areas of 4U m02's geometry (gathering comment above)
WAY_M12 = M12_SAME + (6,)
_M12 = None


def m12_mapcom():
    global _M12
    if _M12 is None:
        _M12 = {(p, t): d for p, t, d in arcpack.read(gu_file('loc/arc/stage/map_com/m12.arc'))[1]}
    return _M12


def sbc_tris(d):
    import numpy as np
    s = sbc.parse(d)
    V = np.frombuffer(s['verts'], '<f4').reshape(-1, 4)[:, :3]
    out = []
    for p in s['parts']:
        t0, tn, v0 = p['pairs'][2], p['pairs'][3], p['pairs'][4]
        for k in range(tn):
            vi = struct.unpack_from('<3H', s['tris'], 32 * (t0 + k) + 12)
            out.append(V[[v0 + x for x in vi]])
    return np.array(out)


def floor_dist(tris, x, y, z):
    """|y - nearest ground height| over (x, z), None where no ground triangle"""
    import numpy as np
    A, B, C = tris[:, 0], tris[:, 1], tris[:, 2]
    e0, e1 = C - A, B - A
    px, pz = x - A[:, 0], z - A[:, 2]
    d00 = e0[:, 0] ** 2 + e0[:, 2] ** 2; d01 = e0[:, 0] * e1[:, 0] + e0[:, 2] * e1[:, 2]; d11 = e1[:, 0] ** 2 + e1[:, 2] ** 2
    d20 = px * e0[:, 0] + pz * e0[:, 2]; d21 = px * e1[:, 0] + pz * e1[:, 2]
    den = d00 * d11 - d01 * d01
    ok = np.abs(den) > 1e-6
    den = np.where(ok, den, 1)
    u = (d11 * d20 - d01 * d21) / den; v = (d00 * d21 - d01 * d20) / den
    h = (A[:, 1] + u * e0[:, 1] + v * e1[:, 1])[ok & (u >= 0) & (v >= 0) & (u + v <= 1)]
    return float(np.abs(h - y).min()) if len(h) else None


def pp_records(d):
    assert d[:8] == hm.PP_HEAD and len(d) == 12 + 32 * struct.unpack_from('<I', d, 8)[0]
    return [d[12 + 32 * i:44 + 32 * i] for i in range(struct.unpack_from('<I', d, 8)[0])]


# GU m12's drome points (Capcom, C): the Volcanic Hollow, this map's geometry, gives the drome group (area_act_tbl group
# 3: Gendrome, move type 2) jump ways of its own, 4 -> 3, 3 -> 9 and 9 -> 3: exit records flags 0x4002 and entry records
# flags 0x8001 with mask bit 3 (0x4000 / 0x8000: GU's own vocabulary), as Capcom's Primal Forest does 6 -> 5 (m13a06
# 0x4002 / 0x8001, mask 0x1000008). They carry Gendrome's 4U one-hop 3 <-> 9 and 4 -> 3, which no exit carries (user
# 2026-12-06: "Punkte wie Capcom"). 4U's 3 -> 4: m12 has its entry (area 4, 0x8001 from 3) but no drome exit in area 3
# (m12's walking exit 3 -> 4, flags 0xa, masks group 3 out), so that exit is Capcom's 3 -> 9 jump pair, at the spot
# where m12's drome entries from 4 and from 9 both land, with other area 4: GU's search needs a drome exit record for
# 3 -> 4, and the core (module/area4u.c, AR4U) puts 4U's own exit and entry of Gendrome's 3 -> 4 in place of the
# record's point (4U em013 stage 2: 3 -> 4 and 3 -> 9 both leave by route 17, C, tools/leave4u.py em013 2). Their masks hold no other group of the
# map's monsters (groups 5 / 20 / 21 / 23 / 24 / 26 besides 3, C), and every record stands on 4U's ground (asserted).
DROME_GROUP = 3
DROME_M12 = {3: (4, 9), 4: (3,), 9: (3,)}     # area: the other areas of GU m12's drome records taken
DROME_EXIT_COPY = (3, 9, 4)                   # in area 3, its drome exit to 9 also as the exit to 4 (see above)


def point_pos_m12(a, graph, ours):
    """point_pos of area a: per 4U neighbour GU m12's records when valid on 4U's ground, else ours (comment above)"""
    E = m12_mapcom()
    gu = pp_records(E[('stage\\_point_pos\\map12\\m12a%02d' % a, T_PP)])
    g4 = sbc_tris(sbc.convert_4u(collision_4u('%sa%02dd' % (S4, a), 'g00')[1]))
    gg = sbc_tris([d for (p, t), d in E.items() if t == T_SBC and p.endswith('m12a%02dd-a-g00' % a)][0])

    def valid(r):
        x, y, z = struct.unpack_from('<3f', r, 0)
        dg, d4 = floor_dist(gg, x, y, z), floor_dist(g4, x, y, z)
        return (dg is None and d4 is None) or (dg is not None and d4 is not None and abs(d4 - dg) < PP_TOL)

    def other_of(r): return r[26]
    def flags(r): return struct.unpack_from('<H', r, 12)[0]
    mine = pp_records(ours)
    recs, what = [], []
    for b in graph[a]:
        g = [r for r in gu if other_of(r) == b]
        both = any(flags(r) & 2 for r in g) and any(flags(r) & 1 for r in g)
        back = any(other_of(r) == a and flags(r) & 1 for r in pp_records(E[('stage\\_point_pos\\map12\\m12a%02d' % b,
                                                                              T_PP)]))
        if g and both and back and all(valid(r) for r in g):
            recs += g; what.append('%d GU' % b)
        else:
            recs += [r for r in mine if other_of(r) == b]; what.append('%d 4U' % b)
    special = [r for r in gu if other_of(r) == 0]
    keep = [r for r in special if valid(r)]
    recs += keep
    if not any(flags(r) == 0x34 for r in keep):
        recs += [r for r in mine if flags(r) == 0x34]
    drome = [r for r in gu if r[26] in DROME_M12.get(a, ()) and flags(r) & 0xc000 and
             struct.unpack_from('<I', r, 28)[0] >> DROME_GROUP & 1]
    assert all(valid(r) for r in drome) and {r[26] for r in drome} == set(DROME_M12.get(a, ())), (
        a, 'GU m12 drome points missing or off the 4U ground')
    if a == DROME_EXIT_COPY[0]:
        cp = [r[:26] + bytes([DROME_EXIT_COPY[2]]) + r[27:] for r in drome if flags(r) & 2 and r[26] == DROME_EXIT_COPY[1]]
        assert len(cp) == 2, cp
        drome += cp
    recs += drome
    return (hm.PP_HEAD + struct.pack('<I', len(recs)) + b''.join(recs),
            'point_pos: %d records; per next area %s; GU m12 special points %d of %d; GU m12 drome records %d %s' % (
                len(recs), ', '.join(what), len(keep), len(special), len(drome),
                sorted((r[26], hex(flags(r)), struct.unpack_from('<H', r, 18)[0]) for r in drome)))


# Own way points for the transitions GU m12 has no valid points for (user 2026-11-02: "generate our own way points for
# 1-7, 1-10, 2-4, 2-8, 5-8, 6-8, 7-4, 8-9"; the area plan stays). The way-point file (tools/waypoint.py, decoded from
# GU's writer, every GU file rebuilt byte-identically) is one navigation graph per area with no tie to point_pos
# (C): the follower walks it towards the record's edge point. So per area (navigation):
#   - each such transition a -> b gets new point_pos records on 4U ground (tools/stagenav.py: grid of the 4U g00
#     floors, clearance to the w00 walls 30..500 above the floor): far = the walkable node nearest the passage (the
#     SIS exit centre to b, else the arrival from b, e.g. 2 -> 4's drop from 3250 above) with clearance >= FAR_CLEAR;
#     edge = the node about EDGE_DIST back along the path to the area's graph with clearance >= EDGE_CLEAR; GU's
#     record form (entry far var 0 / edge var 2, exit edge var 0 / far var 2, angles along far -> edge), mask
#     PP_MASK (GU m12's commonest entry / exit mask, C);
#   - way points: areas with GU's m12 graph (WAY_M12) keep it and get a chain from each new edge to the nearest GU
#     node; areas without (2, 8, 9) get a graph of their own: a hub (the walkable node with the least path distance
#     to the farthest exit) and a chain from every exit's edge to it, GU's points too;
#   - chains are Dijkstra paths over nodes with clearance >= WP_CLEAR, string-pulled to the fewest nodes whose straight
#     lines stay on the floor with that clearance (stagenav line_ok).
# Calibration (C, GU m12 on 4U's collision, areas 1 / 3 / 4 / 5 / 7): way-point clearance median 400..730, min 73..266,
# link 1000..3500; edge -> far 374..2645 (median ~1900), edge clearance 76..979, far clearance 40..853. G: monster
# body sizes (Deviljho) against these margins; a transition with no floor near its passage keeps the 4U-built records.
FAR_CLEAR, EDGE_CLEAR, WP_CLEAR, EDGE_DIST = 150.0, 250.0, 200.0, 1800.0
WP_TIERS = (WP_CLEAR, 100.0, 50.0)   # clearance asked of a path, lowered where GU's own nodes stand narrower (min 73)
FAR_REACH = 2500.0                   # far point within this x / z distance of the passage
HUB_CLEAR = 400.0                    # an own graph's hub: clearance asked (GU m12 way points: median 400..730)
PP_MASK = 0x3fffff


def yaw(frm, to):
    u = int(math.atan2(to[0] - frm[0], to[2] - frm[2]) / math.pi * 32768) & 0xffff
    return (u * 360 + 32768) // 65536 % 360


def pp_rec(pos, flags, var, ang, other):
    return struct.pack('<3fHHHHfhBBI', *pos, flags, 0, 0, var, 500.0, (ang + 180) % 360 - 180, other, 0, PP_MASK)


def passage(a, b):
    """the 4U spot area a's hunters leave for b (SIS exit centre), else where they arrive from b"""
    s = sis_of(a)['sec']
    for k in (1, 2):
        for r in sorted(s[k], key=lambda r: r[16]):
            if r[17] == b:
                return struct.unpack_from('<3f', r, 4)
    return None


def navigation(graph, rep):
    """{area: (point_pos bytes, way_point bytes or None = keep the plain choice, report)} (comment above)"""
    import stagenav, waypoint
    out = {}
    for a in sorted(graph):
        pp, what = point_pos_m12(a, graph, point_pos_4u(a, graph)[0])
        built = [int(x.split()[0]) for x in what.split('per next area ')[1].split(';')[0].split(', ') if x.endswith('4U')]
        own_graph = a not in WAY_M12 or not waypoint.parse(
            m12_mapcom()[('stage\\_way_point\\map12\\m12a%02d' % a, T_WP)])['nodes']    # GU m12a10 has none
        if not built and not own_graph:
            out[a] = (pp, None, what); continue
        a4 = '%sa%02dd' % (S4, a)
        nav = stagenav.Nav(*[sbc.drop_parts(sbc.convert_4u(collision_4u(a4, k)[1]), HIDDEN_PARTS.get(a, set()))
                             for k in ('g00', 'w00')])
        recs = pp_records(pp)
        gw = None if own_graph else waypoint.parse(m12_mapcom()[('stage\\_way_point\\map12\\m12a%02d' % a, T_WP)])
        # sources of every path: GU's graph nodes, or for an own graph a hub = the best-cleared node (>= HUB_CLEAR) of
        # the largest walkable component nearest the middle of the area's passages
        if own_graph:
            # the component holding the most 4U hunter arrival points (they stand on the main walkable floor; the
            # largest component can be an upper sheet, area 2's at y ~1600), then the larger
            anchors = [nav.near(struct.unpack_from('<3f', r, 4), 0.0, dy=300, maxd=300) for r in sis_of(a)['sec'][2]]
            seen, best, score = set(), [], (-1, 0)
            for s in range(len(nav.nodes)):
                if s in seen or nav.clear[s] < WP_CLEAR: continue
                st, comp = [s], {s}; seen.add(s)
                while st:
                    i = st.pop()
                    for j, _ in nav.adj[i]:
                        if j not in seen and nav.clear[j] >= WP_CLEAR: seen.add(j); st.append(j); comp.add(j)
                near_any = sum(1 for x in anchors if x is not None and any(
                    abs(nav.nodes[x][0] - nav.nodes[j][0]) <= 300 and abs(nav.nodes[x][2] - nav.nodes[j][2]) <= 300 and
                    abs(nav.nodes[x][1] - nav.nodes[j][1]) <= 150 for j in [x] + [k for k, _ in nav.adj[x]] if j in comp))
                if (near_any, len(comp)) > score: best, score = sorted(comp), (near_any, len(comp))
            mids = [passage(a, b) for b in graph[a] if passage(a, b)]
            if len(mids) < 2:                                 # one exit (9, 10): the middle of the walkable component
                mids = [nav.nodes[i] for i in best]
            cx, cz = sum(m[0] for m in mids) / len(mids), sum(m[2] for m in mids) / len(mids)
            good = [i for i in best if nav.clear[i] >= HUB_CLEAR] or best
            hub = min(good, key=lambda i: math.hypot(nav.nodes[i][0] - cx, nav.nodes[i][2] - cz))
            sources = [hub]
        else:
            sources = sorted({nav.near(n['pos'], 0.0) for n in gw['nodes']} - {None})
        n_gu = 0 if own_graph else len(gw['nodes'])
        tiers = {mc: nav.dijkstra(sources, mc) for mc in WP_TIERS}

        def reached_near(p, min_clear, reach, dy_w):
            """(node, tier): the node reached from the sources nearest p (x / z + dy_w |dy|, within reach)"""
            for mc in WP_TIERS:
                c = [i for i in tiers[mc][0] if nav.clear[i] >= min_clear and
                     math.hypot(nav.nodes[i][0] - p[0], nav.nodes[i][2] - p[2]) <= reach]
                if c:
                    return min(c, key=lambda i: math.hypot(nav.nodes[i][0] - p[0], nav.nodes[i][2] - p[2]) +
                               dy_w * abs(nav.nodes[i][1] - p[1])), mc
            return None, None
        # exits to route: the new transitions (far = reached node nearest the passage; a drop / climb exit, 7 -> 1 / 4
        # at y -3100, gets its rim) and, for an own graph, GU's edge points as they are
        # fallbacks, reported: a narrow mouth (10 -> 1: clearance 26..50) -> clearance 50; no walkable floor near the
        # passage (9 -> 8: the 4U exit lies 6700 past the floor's end, the hunters arrive from 8 above; 8 -> 3 / 5 on
        # floors reached only by climbing) -> the reached floor nearest it, i.e. the floor's end / the climb's foot
        jobs = []
        for b in graph[a] + list(DROME_M12.get(a, ())):   # drome records: chained like GU's (own graph only)
            if b in built:
                p = passage(a, b)
                got = (None, None)
                for clr, reach in ((FAR_CLEAR, FAR_REACH), (50.0, FAR_REACH), (FAR_CLEAR, 1e9), (0.0, 1e9)):
                    if p and got[0] is None: got = reached_near(p, clr, reach, 0.3)
                jobs.append((b, 'new') + got)
            elif own_graph:
                e = [r for r in recs if r[26] == b and struct.unpack_from('<H', r, 12)[0] & 2 and
                     struct.unpack_from('<H', r, 18)[0] == 0]
                jobs.append((b, 'gu') + (reached_near(struct.unpack_from('<3f', e[0], 0), 0.0, 600, 1.0) if e
                                         else (None, None)))
        chains, notes = [], []
        for b, kind, far, mc in jobs:
            if far is None:
                notes.append('%d: no reachable floor within %d of the passage' % (b, FAR_REACH)); continue
            dist, prev = tiers[mc]
            path = [far]
            while path[-1] not in sources:
                path.append(prev[path[-1]])
            if kind == 'new':
                k, acc = 0, 0.0
                while k < len(path) - 1 and (acc < EDGE_DIST or nav.clear[path[k]] < EDGE_CLEAR):
                    acc += math.dist(nav.nodes[path[k]], nav.nodes[path[k + 1]]); k += 1
                edge = path[k]
                fp, ep = nav.nodes[far], nav.nodes[edge]
                ang = yaw(fp, ep)
                recs = [r for r in recs if r[26] != b] + [pp_rec(fp, 1, 0, ang, b), pp_rec(ep, 1, 2, ang, b),
                                                         pp_rec(ep, 2, 0, ang + 180, b), pp_rec(fp, 2, 2, ang + 180, b)]
                notes.append('%d: far %s (passage %s, clear %d) edge %s (clear %d, %d along), path clearance %d' % (
                    b, [round(v) for v in fp], [round(v) for v in passage(a, b)], nav.clear[far],
                    [round(v) for v in ep], nav.clear[edge], acc, mc))
                chain = path[k:]
            else:
                chain = path
                notes.append('%d: GU edge %s, path clearance %d' % (b, [round(v) for v in nav.nodes[far]], mc))
            chains.append((nav.simplify(chain, mc), mc))
        if own_graph:
            pts, ids, edges = [], {}, set()
        else:
            pts = [n['pos'] for n in gw['nodes']]
            ids = {}
            edges = {tuple(sorted((n['id'], t))) for n in gw['nodes'] for t, _, _ in n['links']}
            for k, n in enumerate(gw['nodes']):
                i = nav.near(n['pos'], 0.0)
                if i is not None: ids.setdefault(i, k)
        tier = {}
        for ch, mc in chains:
            for i in ch:
                if i not in ids:
                    ids[i] = len(pts); pts.append(tuple(nav.nodes[i]))
            for i, j in zip(ch, ch[1:]):
                if ids[i] != ids[j]:
                    e = tuple(sorted((ids[i], ids[j])))
                    edges.add(e); tier[e] = min(tier.get(e, mc), mc)
        have = set() if own_graph else {tuple(sorted((n['id'], t))) for n in gw['nodes'] for t, _, _ in n['links']}
        if own_graph:
            w = waypoint.make(pts, sorted(edges))
        else:
            w = gw
            for p in pts[len(w['nodes']):]:
                w['nodes'].append(dict(id=len(w['nodes']), pos=p, l1=[0], links=[], shape=0, raw=b'', l2=[]))
            for i, j in sorted(edges - have):
                c = math.dist(w['nodes'][i]['pos'], w['nodes'][j]['pos']) / 100
                w['nodes'][i]['links'].append((j, [0], (c, 0.0, 0.0)))
                w['nodes'][j]['links'].append((i, [0], (c, 0.0, 0.0)))
            waypoint.bbox(w)
        wd = waypoint.build(w)
        chk = waypoint.parse(wd)
        assert waypoint.build(chk) == wd and [n['id'] for n in chk['nodes']] == list(range(len(chk['nodes'])))
        assert all((n['id'] in [t for t, _, _ in chk['nodes'][t]['links']]) for n in chk['nodes'] for t, _, _ in n['links'])
        bad = [(i, j) for i, j in sorted(edges - have) if math.dist(pts[i], pts[j]) > 1.5 * stagenav.STEP and
               not nav.line_ok(pts[i], pts[j], tier.get((i, j), 50.0))]
        out[a] = (hm.PP_HEAD + struct.pack('<I', len(recs)) + b''.join(recs), wd,
                  '%s; way points %d nodes (%s), new links not clear: %s; %s' % (
                      what, len(chk['nodes']), 'own graph' if own_graph else 'GU m12 + %d' % (len(pts) - n_gu),
                      bad, ' | '.join(notes)))
        rep.setdefault('navigation', {})[a] = out[a][2]
    return out


def mask(areas):
    return sum(1 << a for a in areas)


# ---------------------------------------------------------------- each monster's own 4U area data (tools/routes4u.py)
# 4U keeps per monster and stage (C, tools/routes4u.py doc): the areas it enters and their hop distances (emd word
# 14), the areas it stays in (word 15) and their stay timers (word 17, frames), its routing (EMC `2a CASE 2 > 07 CASE
# area`: per area and the area it came from, weighted destinations); sleep / eating areas are code constants of its
# class (package.toml [behaviour]). Its graph here = its 4U one-hop links as they are, one way where 4U's are (emd word
# 14 value 1; C), so its hop counts are 4U's own (asserted). 4U moves a monster between areas without an exit (Khezu
# 3 -> 9, Gypceros 1 -> 3, Tigrex 1 / 4 -> 8, Rajang 7 -> 8: no SIS exit; 4U changes the area by where the areas lie,
# 0x927748 / 0x953be8, and puts it on its own word-18 point, 0x930310, S), and so does GU for most of them: by its
# GU move types (area_act_tbl, gu_move) a walker of type 1 / 5 leaves by any flags-4 point of its group and enters by
# a flags-0x10 one, whatever the areas; type 0 / 6 takes off where it stands (exit search 0xb3640, entry search
# 0xb3e4c, C). Types 2 / 3 / 4 / 9 need an exit point for the next area and an entry point (check_points). Until
# 2026-12-06 (map 0.4.4) every graph was made two-way and a link without an exit was walked over other areas
# ('transit'), which the user ruled out (no invented detours: a 4U move GU cannot make is reported and decided
# together); OPEN_LINKS keeps that shipped plan for the monster whose 4U links GU's points cannot carry until then.
S4_STAGE = 2                                         # 4U stage id of m02 (the emd / EMC stage cases; C, every Sunken
                                                     # Hollow monster's tables hold case 2)
M4U = tomllib.load(open(os.path.join(PKG, 'package.toml'), 'rb')).get('monsters_4u', {})
TRANSIT_COST = 10                                    # path cost of an area outside the monster's 4U set
# A monster whose 4U links GU's points cannot carry keeps its 0.4.4 plan here until the user decides (reported as its
# deviation). Empty: Gendrome (GU move type 2 2 2 2, needs an exit / entry point per link) was in it until its 4U
# 3 <-> 4 / 3 <-> 9 got Capcom's drome points (DROME_M12, user 2026-12-06).
OPEN_LINKS = set()
NEEDS_EXIT = (2, 3, 4, 9)                            # GU move types that leave by an exit point for the next area


def sis_path(sis, a, b, home):
    """cheapest SIS path a -> b (a list of areas): 1 per area of `home`, TRANSIT_COST per other area; ties: fewest
    hops, then the lower area numbers"""
    import heapq
    best, q = {a: (0, [a])}, [(0, [a])]
    while q:
        c, p = heapq.heappop(q)
        x = p[-1]
        if x == b: return p
        if best[x][0] < c: continue
        for y in sis[x]:
            nc = c + (1 if y in home else TRANSIT_COST)
            if y not in best or (nc, len(p) + 1, p + [y]) < (best[y][0], len(best[y][1]), best[y][1]):
                best[y] = (nc, p + [y]); heapq.heappush(q, (nc, p + [y]))
    return None


def monster_plan(em, sis, cls=None, strict=False):
    """the monster's area plan on the alias: {'home': 4U areas, 'nodes': its areas, 'adj': {area: areas it moves to},
    'back': {area: areas it arrives from}, 'dead_end': its 4U areas without a link out (Gypceros 4: 4U's routing
    never sends it there, asserted; no record leads out of it, as in 4U), 'route': 4U routing, 'timers', 'stay', 'deviation': [4U links walked over
    other areas: OPEN_LINKS only], 'where'}; cls = another 4U data class than its [monsters_4u] one (a [port_routes]
    port's); strict: an OPEN_LINKS monster's 4U links as they are (its report)"""
    import routes4u
    e = routes4u.emd_stage(cls or M4U[em], S4_STAGE)
    where, route = routes4u.routing(cls or M4U[em], S4_STAGE)
    home = {a for a in e['dist'] if a}
    assert home, (em, 'no 4U stage-%d area table' % S4_STAGE)
    links, dev = set(), []
    for a in sorted(home):
        for b, v in enumerate(e['dist'][a]):
            if v != 1 or b not in home or b == a: continue
            if em not in OPEN_LINKS or strict:
                links.add((a, b))
                continue
            p = sis_path(sis, a, b, home)
            if len(p) > 2: dev.append('%d-%d via %s' % (a, b, p[1:-1]))
            links |= {xy for x, y in zip(p, p[1:]) for xy in ((x, y), (y, x))}
    nodes = sorted({x for xy in links for x in xy} | home)
    adj = {n: sorted({y for x, y in links if x == n}) for n in nodes}
    back = {n: sorted({x for x, y in links if y == n}) for n in nodes}
    if em not in OPEN_LINKS or strict:
        for a in sorted(home):
            h = {b: v for b, v in hops(adj, a).items() if b != a}
            want = {b: v for b, v in enumerate(e['dist'][a]) if b in home and b != a and v > 0}
            assert h == want, (em, cls, 'hop counts over its 4U links differ from 4U\'s', a, h, want)
    dead = [a for a in nodes if not adj[a]]
    assert not set(dead) & {z for r in route.values() for cs in r.values() for w, z in cs}, (
        em, cls, 'its 4U routing sends it to an area it has no link out of', dead)
    return dict(home=sorted(home), nodes=nodes, adj=adj, back=back, route=route, timers=e['timers'], stay=e['stay'],
                no_takeoff=e['no_takeoff'], deviation=sorted(set(dev)), where=where, dead_end=dead)


_MOVE = None


def gu_move(em):
    """(GU area-move types of its 4 slots, point group) of a GU monster arc name: its area_act_tbl entry (resident.arc,
    137 x 44 B, registry.md) at its registry index (the (id, index) pair table 0x1597ea4, id = variant << 8 | em
    number), bytes +32..+35 / +36 (C: the exit / entry searches 0xb3640 / 0xb3e4c read enemy+0xba4e and
    1 << enemy+0x7630)"""
    global _MOVE
    if _MOVE is None:
        from romfs import RomFS
        img = open(paths.GU_MAIN, 'rb').read()
        pairs = dict(struct.unpack_from('<II', img, 0x1597ea4 + 8 * i) for i in range(137))
        _, res = arcpack.read(RomFS(paths.GU_ROMFS).read('/nativeNX/loc/arc/resident.arc'))
        aat = [d for p, t, d in res if p == 'enemy\\area_act_tbl\\enemy']
        assert len(aat) == 1 and len(aat[0]) == 12 + 137 * 44, 'area_act_tbl layout changed'
        _MOVE = (pairs, aat[0])
    pairs, aat = _MOVE
    e = aat[12 + 44 * pairs[int(em[6:8]) << 8 | int(em[2:5])]:][:44]
    return list(e[32:36]), e[36]


def check_points(em, plan, pp):
    """[what is missing]: the point_pos records (pp: {area: file}) its GU move types need for its links (exit search
    0xb3640 / entry search 0xb3e4c, C): types 1 / 5 a flags-4 (leave) and a flags-0x10 (enter) point of its group in
    each of its areas; types 2 / 3 / 4 / 9 per link a -> b an exit point of area a (flags 2, other area b), and in b an
    entry point (type 2: flags 1, other area a; types 3 / 4 / 9: flags 0x20)"""
    types, g = gu_move(em)
    recs = {a: [(struct.unpack_from('<H', d, 24 + 32 * k)[0], d[38 + 32 * k], struct.unpack_from('<I', d, 40 + 32 * k)[0])
                 for k in range(struct.unpack_from('<I', d, 8)[0])] for a, d in pp.items()}
    mine = {a: [(f, o) for f, o, m in rs if m >> g & 1] for a, rs in recs.items()}
    miss = []
    if set(types) & {1, 5}:
        for a in plan['home']:
            if not any(f & 4 for f, o in mine.get(a, ())): miss.append('%d: no leave point' % a)
            if not any(f & 0x10 for f, o in mine.get(a, ())): miss.append('%d: no enter point' % a)
    if set(types) & set(NEEDS_EXIT):
        for a in sorted(plan['adj']):
            for b in plan['adj'][a]:
                if not any(f & 2 and o == b for f, o in mine.get(a, ())): miss.append('%d -> %d: no exit' % (a, b))
                if 2 in types and not any(f & 1 and o == a for f, o in mine.get(b, ())):
                    miss.append('%d -> %d: no entry (type 2)' % (a, b))
                if set(types) & {3, 4, 9} and not any(f & 0x20 for f, o in mine.get(b, ())):
                    miss.append('%d -> %d: no entry (type 3 / 4 / 9)' % (a, b))
    return types, g, miss


def hops(adj, src):
    """{area: BFS hop count from src} over an adjacency {area: [areas]}"""
    d, fr = {src: 0}, [src]
    while fr:
        nx = []
        for x in fr:
            for y in adj.get(x, ()):
                if y not in d: d[y] = d[x] + 1; nx.append(y)
        fr = nx
    return d


# map_info block (86 B per map = 43 u16; GU's reader is the per-map record this+0x7624, block at record +8, C):
# word 0 = the areas the monster uses on that map; word 1 = feeding areas (hunger move 0xb8034 picks its next area
# among them, current area excluded, C); word 2 = sleep areas (0xc8890: a weakened monster in one keeps its stay
# timers, 0x8a8a8: the sleep branch, C); word 3 = prey areas (0xb8140: hunger move toward a prey unit's area, only
# when non-zero, C); then words 4 + 3 * area = per-AREA-NUMBER u16 triple (0xc8808: record +16 + 6 * area; each
# non-zero value * a float constant -> the stay timers this+0x740c / 0x7410 / 0x7408, a zero keeps the default
# 432000.0 = the monster never leaves, C). GU fills a triple for every used area of the map (C, its files).
# Rebuilt from 4U: word 0 = the monster's areas (4U set + transit), words 1 / 2 = [behaviour] eat / sleep, word 3 = 0
# (no 4U prey table found, S), triples = 4U's stay timers (emd word 17, frames) / 60 (S: GU's own maps hold the same
# value sets, e.g. Khezu 60 / 40 / 240); the areas outside its graph, which its routes never enter and no quest starts
# it in, keep 0 = GU's default 432000 (it would stay, as in a 4U dead end; until 0.4.6 they took its shortest 4U
# triple, G). An area of its graph without a 4U timer (Khezu 1 / 6) is one it only passes: 4U's routing sends it to
# none of them (no case, no destination), and both games go on through the areas on the way of a move (select_rows),
# so it keeps 0 too (0.4.7; until then the shortest 4U triple, G, because GU then stopped in every area).
def map_info_file(data, plan, beh, sis):
    n = (len(data) - MAP_INFO_HEAD) // MAP_INFO_BLOCK
    assert len(data) == MAP_INFO_HEAD + n * MAP_INFO_BLOCK and n > STAGE, len(data)
    trip = {a: tuple(round(x / 60) for x in t) for a, t in plan['timers'].items()}
    assert trip and all(all(t) for t in trip.values()), plan['timers']
    passing = sorted(set(plan['nodes']) - set(trip))
    assert not set(passing) & {z for r in plan['route'].values() for cs in r.values() for _, z in cs}, (
        passing, '4U sends it to an area without a stay timer')
    b = bytearray(MAP_INFO_BLOCK)
    struct.pack_into('<4H', b, 0, mask(plan['nodes']), mask(beh['eat']), mask(beh['sleep']), 0)
    for a, t in sorted(trip.items()):
        struct.pack_into('<3H', b, 8 + 6 * a, *t)
    o = MAP_INFO_HEAD + MAP_INFO_BLOCK * STAGE
    return data[:o] + bytes(b) + data[o + MAP_INFO_BLOCK:], \
        'block %d: areas %s, eat %s, sleep %s, prey none, 4U stay (s) %s, others %s' % (
            STAGE, plan['nodes'], beh['eat'], beh['sleep'], trip,
            'passed only (no 4U timer): %s -> 0; outside its graph 0 (GU default)' % passing)


def select_rows(plan, e0, beh, sis):
    """area_select entries in GU's three kinds from the monster's 4U routing, by GU's lookup 0xb7b1c (C, tools/
    routes4u.py doc "GU's side"): Status 4 = it came from no area (the spawn): 4U's `22` case 0xff, where 4U has one;
    Status 2 = arrived from BackArea: 4U's case for that area; Status 0 = the rest: 4U's default (ELSE). Next = 4U's
    destination itself, weights = 4U's `4a` cases (at most 4 destinations, asserted): GU's move setup steps toward it
    over area_link one area at a time, a random one of the nearest at each step as 4U's 0x68eb34 does, and goes on
    through the areas on the way (it writes the destination to +0x73f9, 0x8f14c, and its transfer keeps the move while
    +0x73f9 is not the area entered, 0xb5e74; 4U keeps W+0x202 the same way, 0x918c60; C). The area it came from is
    the last one passed in both games (4U's op 0x22 reads W+0x200, 0x92bcc4, which the area change writes at every
    entry, 0x918aa8; GU's transfer writes +0x73f7, 0xb5e04; C). A 4U area without a case for an origin and without a
    default sets no destination there (no row: GU's lookup finds none, no move, as in 4U); only areas the monster
    passes have none (Khezu's 1 / 6). Areas outside the monster's graph get no record (since 0.4.6; no quest starts a
    monster there). RouteNo 0 only (GU repeats some Status-2 rows with RouteNo 1, read when [rec+0x1428]+0x1a6 is 1:
    not traced, G). Until 0.4.7 (2026-12-06) Next was the first area of one fixed path toward the destination, so GU
    stopped in every area on the way and the way never varied; Status 2 rows on the way continued it (G)."""
    import copy
    adj, nodes, home, route = plan['adj'], set(plan['nodes']), set(plan['home']), plan['route']

    def dests(a, cases):
        acc = {}
        for w, z in cases:
            assert z in nodes and z != a, (a, z, 'a 4U destination outside its areas, or its own')
            acc[z] = acc.get(z, 0) + w
        assert len(acc) <= 4, (a, acc, 'more than 4 destinations')
        return acc

    def entry(status, back, acc):
        e = copy.deepcopy(e0)
        ns = sorted(acc, key=lambda x: (-acc[x], x))
        tot = sum(acc[x] for x in ns)
        share = [int(100 * acc[x] / tot) for x in ns]
        share[0] += 100 - sum(share)
        e.update(Status=status, RouteNo=0, Param=0, BackArea=back)
        for i in range(4):
            e['Next%dArea' % (i + 1)] = ns[i] if i < len(ns) else 255
            e['Next%dRand' % (i + 1)] = share[i] if i < len(ns) else 255
        return e

    out = {}
    for a in sorted(nodes):
        r, rows = route.get(a, {}), []
        if not adj[a] or not r: continue               # a 4U dead end, or an area it only passes: no record
        for b in plan['back'][a]:                      # Status 2: per area it arrives from, where 4U has a case
            if b in r: rows.append(entry(2, b, dests(a, r[b])))
        if 255 in r: rows.append(entry(4, 255, dests(a, r[255])))
        if None in r: rows.append(entry(0, 255, dests(a, r[None])))
        assert rows, (a, 'no 4U destination')
        out[a] = rows
    # an area outside the monster's graph, or a 4U dead end (plan 'dead_end'), gets no record: 4U has no way out of
    # it, and no quest of the map starts a monster there (checked 2026-12-06 over the map's 16 quests' boss sets and
    # guest_add rows; the user's rule: nothing invented). Until 0.4.6 such an area led back to the nearest own area (G).
    return out


def area_link_rows(plan, sis):
    """{area: {area: hops}}: the monster's graph for its own areas; an area outside it (or a 4U dead end) has no row,
    so its file row says "no way" (4U has none; until 0.4.6 it reached the graph over the SIS, G)"""
    return {a: hops(plan['adj'], a) for a in plan['nodes'] if plan['adj'][a]}


PATROL = tomllib.load(open(os.path.join(PKG, 'package.toml'), 'rb')).get('patrol', {})
PATROL_KEY = 127                    # mIndex of the walk point records: the key every walk / pick lookup passes to
                                    # 0xb3d5c -> 0x69e664 (the walk op, setTarget kind 5 sub-kind 8 at 0xc572c;
                                    # Gypceros d56bd8 / d61b0c, C); 0x69e664 scans the records for (map, area, key)
                                    # bytes +4 / +5 / +6, so their order does not matter (C)
PATROL_GU_CONV = 10                 # GU's own conversion files 4U stage s under map s + 10 (Gypceros: maps 11 / 13 =
                                    # 4U stages 1 / 3 at the numbering its code reads, 12 = stage 2; C, positions)


def patrol_records(em, arr):
    """package.toml [patrol]: map-STAGE records of em's area_patrol from its 4U stage-2 walk points (emd word 18,
    routes4u.emd_points), each listed area's points from 4U number `first` on (GU index = n - first), radius = 4U's;
    the record / point fields not in 4U (mAutoDelete, mMoveNo, mActNo, mFlag, w) = GU's, which are the same in every
    record of the file (asserted), mIndex = PATROL_KEY (Gypceros' file has only such records; Khezu's has none, only
    its area-move keys 40 / 41 / 90 / 91 / 95, C). Asserted: GU's own conversion (map S4_STAGE + 10) has the same
    positions at the same numbering where it has the point; the same_4u classes have the same stage-2 points."""
    import copy, routes4u
    spec = PATROL[em]
    pts = routes4u.emd_points(M4U[em], S4_STAGE)
    for other in spec.get('same_4u', []):
        assert routes4u.emd_points(other, S4_STAGE) == pts, (em, other, '4U stage-2 walk points differ')
    f2i = lambda v: struct.unpack('<I', struct.pack('<f', v))[0]
    i2f = lambda v: struct.unpack('<f', struct.pack('<I', v))[0]
    plist = lambda o: o['mAreaDataArray']['mpArray'] if isinstance(o['mAreaDataArray']['mpArray'], list) else \
        [o['mAreaDataArray']['mpArray']]
    every = [p for o in arr for p in plist(o)]
    assert {o['mAreaDataArray']['mAutoDelete'] for o in arr} == {0}, (em, 'record auto-delete')
    assert {(p['mMoveNo'], p['mActNo'], p['mFlag'], p['mPointPos'] >> 96) for p in every} == {(1, 0, 0, 0)}, em
    conv = {o['mAreaNo']: plist(o) for o in arr if o['mMapNo'] == S4_STAGE + PATROL_GU_CONV}
    recs, what = [], []
    for area, first in spec['first']:
        src = pts[area][first:]
        assert src, (em, area, first, 'no 4U points')
        for i, p in enumerate(conv.get(area, [])[:len(src)]):
            gu = tuple(i2f((p['mPointPos'] >> (32 * k)) & 0xffffffff) for k in range(3))
            assert all(abs(gu[k] - src[i][k]) < 0.01 for k in range(3)), (em, area, i, 'GU conversion differs')
        r = copy.deepcopy(arr[0])
        r['mMapNo'], r['mAreaNo'], r['mIndex'] = STAGE, area, PATROL_KEY
        tpl = plist(arr[0])[0]
        r['mAreaDataArray']['mpArray'] = [dict(copy.deepcopy(tpl), mRadius=f2i(rad), mPointPos=sum(
            f2i(v) << (32 * k) for k, v in enumerate((x, y, z, 0.0)))) for x, y, z, rad in src]
        recs.append(r)
        what.append('area %d: 4U %d..%d (%d of them in GU map %d)' % (area, first, first + len(src) - 1,
                                                                      min(len(src), len(conv.get(area, []))),
                                                                      S4_STAGE + PATROL_GU_CONV))
    return recs, '; '.join(what)


def route_file(kind, data, plan, beh, sis, em=None):
    """a GU monster's area file with its map-STAGE records rebuilt from its 4U data (monster_plan): area_link kinds =
    hop counts over its graph; area_select = select_rows; area_patrol: the map's records removed (GU patrol points sit
    on GU terrain), a [patrol] monster's 4U stage-2 walk points in their place (patrol_records); area_eat (per-map
    hunger thresholds, no areas): the host map's record, else the monster's first one; map_info: map_info_file. A
    monster without host-map records gets them cloned from its first map's (G: GU never ran it there)."""
    import copy
    if kind == 'map_info':
        return map_info_file(data, plan, beh, sis)
    root = xfs.parse(data)
    arr = root['RouteFindDataResource']['mpArray']
    arr = arr if isinstance(arr, list) else [arr]
    mine = [o for o in arr if o['mMapNo'] == STAGE]
    cloned = ''
    if not mine and kind != 'area_patrol':
        first = arr[0]['mMapNo']
        mine = [dict(copy.deepcopy(o), mMapNo=STAGE) for o in arr if o['mMapNo'] == first]
        at = sum(1 for o in arr if o['mMapNo'] < STAGE)
        arr = arr[:at] + mine + arr[at:]
        cloned = ' (cloned from map %d)' % first
    if kind == 'area_eat':
        new = arr
        what = 'host-map record%s' % cloned
    elif kind == 'area_patrol':
        new = [o for o in arr if o['mMapNo'] != STAGE]
        what = '%d record(s) removed' % len(mine)
        if em in PATROL:
            recs, done = patrol_records(em, arr)
            at = sum(1 for o in new if o['mMapNo'] < STAGE)
            new = new[:at] + recs + new[at:]
            what += '; 4U stage-%d walk points as %d map-%d record(s): %s' % (S4_STAGE, len(recs), STAGE, done)
    elif kind == 'area_link':
        dist = area_link_rows(plan, sis)
        for o in mine:
            rows = o['mAreaSelDataArray']['mpArray']
            for r, row in enumerate(rows):
                for c in range(1, 13):
                    row['A%02d' % c] = (dist[r].get(c, 255) if r in dist else (0 if c == r else 255))
        new = arr
        what = 'kinds %s = hop counts over its graph %s%s' % (sorted(o['mKind'] for o in mine), plan['adj'], cloned)
    else:
        tpl = copy.deepcopy(mine[0])
        e0 = tpl['mAreaSelDataArray']['mpArray']
        e0 = copy.deepcopy(e0[0] if isinstance(e0, list) else e0)
        recs = []
        rows = select_rows(plan, e0, beh, sis)
        for a in sorted(rows):
            r = copy.deepcopy(tpl)
            r['mAreaNo'] = a
            r['mAreaSelDataArray']['mpArray'] = rows[a] if len(rows[a]) > 1 else rows[a][0]
            recs.append(r)
        at = arr.index(mine[0])
        new = [o for o in arr[:at] if o['mMapNo'] != STAGE] + recs + [o for o in arr[at:] if o['mMapNo'] != STAGE]
        what = '%d record(s) -> 4U routing %s, home %s, transit %s, %d rows (Status 0 / 2 / 4)%s' % (
            len(mine), plan['where'], plan['home'], sorted(set(plan['nodes']) - set(plan['home'])),
            sum(len(v) for v in rows.values()), cloned)
    root['RouteFindDataResource']['mpArray'] = new
    out = xfs.build(data, root)
    assert xfs.build(out, xfs.parse(out)) == out
    return out, what


PORT_ROUTES = tomllib.load(open(os.path.join(PKG, 'package.toml'), 'rb')).get('port_routes', {})


def check_port_routes(graph):
    """package.toml [port_routes]: a port takes a [routes] monster's copies (module/build.py map_routes) only when its
    4U data class gives the same plan on 4U stage 2 (areas, links, routing, stay timers) and the same class code its
    sleep / eating areas (the toml's comment, by address: [behaviour] is per GU arc); no file is written for it"""
    for em, spec in sorted(PORT_ROUTES.items()):
        gu = spec['routes']
        assert gu in ROUTES and gu in M4U and set(spec) <= {'routes', 'monster_4u', 'own'}, (
            em, spec, 'no [routes] / [monsters_4u] entry')
        same = monster_plan(gu, graph, spec['monster_4u']) == monster_plan(gu, graph)
        assert same != bool(spec.get('own')), (em, spec, 'its 4U stage-2 data differs from %s: own = true' % M4U[gu]
                                               if not same else 'own = true, but its 4U data are %s\'s' % M4U[gu])


def routes(graph, rep, pp):
    """[(path, type, data)]: package.toml [routes], each GU monster's area files rebuilt (route_file) at
    alloc.route_path (module/build.py hashes the same path); [port_routes] checked (check_port_routes); the points
    its GU move types need for its links in the built point_pos (pp: {area: file}) asserted (check_points; the
    OPEN_LINKS monster's gaps reported)"""
    from romfs import RomFS
    check_port_routes(graph)
    assert all('area_patrol' in ROUTES.get(em, ()) and em in M4U for em in PATROL), ('[patrol] without route', PATROL)
    R, out = RomFS(paths.GU_ROMFS), []
    st = tomllib.load(open(os.path.join(PKG, 'package.toml'), 'rb'))['stage']
    pairs = sorted({tuple(sorted((a, b))) for a in graph for b in graph[a]})
    assert sorted(tuple(sorted(x)) for x in st['links']) == pairs, ('package.toml [stage] links', pairs)
    # [stage] ceiling_areas = the areas of the 4U no-take-off ledges (emd word 16: (stage, area, floor) triples of the
    # ledge take-off test 0x92e218, routes4u.emd_stage 'no_takeoff' keeps their areas), the package.toml choice
    no_takeoff = set()
    for em in ROUTES: no_takeoff |= set(monster_plan(em, graph)['no_takeoff'])
    assert sorted(st['ceiling_areas']) == sorted(no_takeoff), ('package.toml [stage] ceiling_areas', no_takeoff)
    for em, kinds in sorted(ROUTES.items()):
        assert em in M4U, (em, 'no [monsters_4u] entry')
        plan, beh = monster_plan(em, graph), behaviour(em)
        assert all(a in plan['home'] for a in beh['sleep'] + beh['eat']), (em, beh, plan['home'])
        types, group, miss = check_points(em, plan, pp)
        assert em in OPEN_LINKS or not miss, (em, 'GU move types', types, 'group', group, 'points missing', miss)
        if em in OPEN_LINKS: miss = check_points(em, monster_plan(em, graph, strict=True), pp)[2]   # its 4U links
        rep.setdefault('monsters_4u', {})[em] = dict(home=plan['home'], transit=sorted(set(plan['nodes']) -
                                                     set(plan['home'])), deviation=plan['deviation'],
                                                     no_takeoff=plan['no_takeoff'], routing=plan['where'],
                                                     links=plan['adj'], dead_end=plan['dead_end'],
                                                     gu_move=(types, group), open=miss)
        ents = {(p, t): d for p, t, d in arcpack.read(R.read('/nativeNX/arc/enemy/%s.arc' % em))[1]}
        for kind in kinds:
            d = ents[('enemy\\%s\\%s' % (kind, em), ROUTE_TYPES[kind])]
            assert kind == 'map_info' or xfs.build(d, xfs.parse(d)) == d, ('XFS round trip', em, kind)
            nd, what = route_file(kind, d, plan, beh, graph, em)
            out.append((alloc.route_path(em, kind, FOLDER), ROUTE_TYPES[kind], nd))
            rep.setdefault('routes', []).append((em, kind, what))
    for em, spec in sorted(PORT_ROUTES.items()):       # own = true: copies of its own at alloc.route_path(em, ...),
        if not spec.get('own'): continue               # built from its [routes] monster's GU files (its donor's
        gu = spec['routes']                            # records, the ports' area-file rule) with its own 4U data
        plan, beh = monster_plan(gu, graph, spec['monster_4u']), behaviour(gu)
        types, group, miss = check_points(gu, plan, pp)
        assert not miss, (em, 'GU move types', types, 'points missing', miss)
        rep.setdefault('monsters_4u', {})[em] = dict(home=plan['home'], links=plan['adj'], dead_end=plan['dead_end'],
                                                     routing=plan['where'], gu_move=(types, group), own_of=gu)
        ents = {(p, t): d for p, t, d in arcpack.read(R.read('/nativeNX/arc/enemy/%s.arc' % gu))[1]}
        for kind in ROUTES[gu]:
            nd, what = route_file(kind, ents[('enemy\\%s\\%s' % (kind, gu), ROUTE_TYPES[kind])], plan, beh, graph, gu)
            out.append((alloc.route_path(em, kind, FOLDER), ROUTE_TYPES[kind], nd))
            rep.setdefault('routes', []).append((em, kind, '(own, 4U %s, %s\'s GU file) %s' % (spec['monster_4u'], gu,
                                                                                               what)))
    return out


def build_map_com(rep):
    ver, ents = arcpack.read(gu_file('loc/arc/stage/map_com/%s.arc' % G))
    E = {(p, t): d for p, t, d in ents}
    empty_pp = E[('stage\\_point_pos\\map%02d\\%sa00' % (STAGE, G), T_PP)]
    empty_wp = [d for (p, t), d in E.items() if t == T_WP]
    empty_wp = min(empty_wp, key=len)
    assert len(empty_pp) == 12, len(empty_pp)
    graph = area_graph()
    nav = navigation(graph, rep)
    g00, sis_d = {}, {}                  # area -> its converted ground collision / SIS (rocket_spot)
    rows = []; out = []; dropped = []
    area_rx = '|'.join('%02d' % a for a in range(N4))
    for p, t, d in ents:
        name = p.split('\\')[-1]
        m = re.match(r'%sa(%s)d-a-(.*)$' % (G, area_rx), name)
        if t == T_SBC and m:
            a4 = '%sa%sd' % (S4, m.group(1))
            src, d4 = collision_4u(a4, m.group(2))
            d = sbc.drop_parts(sbc.convert_4u(d4), HIDDEN_PARTS.get(int(m.group(1)), set()))
            s = sbc.parse(d)
            if m.group(2) == 'g00': g00[int(m.group(1))] = d
            rows.append((p, a4 + '-a-' + src, len(s['parts']), s['nA'], s['nB'], s['nC']))
        elif t == T_SIS and re.match(r'%sa(%s)d-info$' % (G, area_rx), name):
            a = name[4:6]
            d, walk = hm.exits_walkable(u4('stage\\%sd\\%sa%sd\\%sa%sd-info' % (S4, S4, a, S4, a), T_SIS))
            sis_d[int(a)] = d
            rows.append((p, '%sa%sd-info (verbatim: same area numbers%s)' % (S4, a, walk)))
        elif (p, t) in ITEM_POPS:
            d, what = (item_pop_set if t == T_IPS else item_pop_list)(u4(ITEM_POPS[(p, t)], t))
            rows.append((p, ITEM_POPS[(p, t)] + ' (4U item pops: %s)' % what))
        elif t == T_PEL and re.match(r'effect\\pel\\st\\%s_[01]00$' % G, p):
            assert d[:16] == PEL_EMPTY[:16], p
            rows.append((p, 'emptied (%d GU stage effects; 4U m02 has no effect list)' %
                         struct.unpack_from('<I', d, 16)[0]))
            d = PEL_EMPTY
        elif t == T_WMAP and p == 'stage\\%sd\\%sd' % (G, G):
            d, what = wholemap_offsets(d)
            rows.append((p, what))
        elif t == T_SID:
            d, what = set_item_data(d)
            rows.append((p, what))
        elif t == T_FLD:
            d, what = floor_lv_data(d)
            rows.append((p, what))
        elif t == T_KOD:
            d, (old, new) = build_kod(d)
            rows.append((p, 'kod %s -> 4U stage-2 table A %s' % (old, new)))
        elif t == T_PP and re.match(r'%sa(%s)$' % (G, area_rx), name):
            a = int(name[-2:])
            if a in graph:
                assert d[:8] == hm.PP_HEAD, p
                d, _, what = nav[a]
                rows.append((p, what))
            else:
                rows.append((p, 'point_pos %d B -> GU empty form' % len(d)))
                d = empty_pp
        elif t == T_WP and re.match(r'%sa(%s)$' % (G, area_rx), name):
            a = int(name[-2:])
            if a in nav and nav[a][1] is not None:
                d = nav[a][1]
                rows.append((p, 'way_point: own / extended graph (%d B, navigation)' % len(d)))
            elif a in WAY_M12:
                d = m12_mapcom()[('stage\\_way_point\\map12\\m12a%02d' % a, T_WP)]
                rows.append((p, 'way_point -> GU m12a%02d (%d B, same geometry)' % (a, len(d))))
            else:
                rows.append((p, 'way_point %d B -> GU empty form' % len(d)))
                d = empty_wp
        elif t == T_PATROL:
            d, n = hm.empty_xfs_array(d)
            rows.append((p, 'area_patrol: %d GU patrol records removed' % n))
        elif t == T_CAMX and re.match(r'%sa(%s)d-cam$' % (G, area_rx), name):
            dropped.append(p)
            continue
        elif t == T_REL:
            continue                                  # regenerated below
        out.append((p, t, d))
    # relation tables: the host ships them for some areas only (m13: 2, 5, 6, 7), but GU's file-ID table holds one
    # for every area 0..12 of every stage (relation\mNN\mNNaMM, type T_REL, C: 0x15a0ce0), and the game finds a
    # resource by that path among the loaded ones (registry.md), so every 4U area with two or more floors gets one
    # (areas 1, 3, 4, 8, 9 added; S: GU asks for it by ID). Template: the host's first relation file (its class
    # definitions only).
    rel = []
    tpl = [d for p, t, d in ents if t == T_REL][0]
    have = {int(p[-2:]): p for p, t, d in ents if t == T_REL}
    for a in range(N4):
        if len([f for f in s4.collision_floors(g00[a]) if f]) < 2 and a not in have: continue
        p = have.get(a, 'relation\\%s\\%sa%02d' % (G, G, a))
        d, what = relation_4u(g00[a], tpl)
        rel.append((p, '%sa%02dd floors%s: %s' % (S4, a, '' if a in have else ' (added)', what)))
        out.append((p, T_REL, d))
    # the supply rocket's landing points (issue #47, stage4u2gu.py "Supply rocket"): 4U's per-area point where it has
    # one (wholemap_points_4u), else a spot on the area's floor (rocket_spot), as maps/heavens_mount
    spots = {a: p4 if any(p4) else s4.rocket_spot(g00[a], sis_d[a]) for a, p4 in enumerate(wholemap_points_4u())}
    assert all(spots.values()), ('no supply rocket spot', spots)
    wmap = ('stage\\%sd\\%sd' % (G, G), T_WMAP)
    assert any((p, t) == wmap for p, t, d in out), wmap
    out = [(p, t, s4.rocket_spots(d, spots) if (p, t) == wmap else d) for p, t, d in out]
    rows.append((wmap[0], 'supply rocket landing points -> %s (4U m02 points where 4U has one, else rocket_spot: %s)'
                 % (spots, [a for a, p4 in enumerate(wholemap_points_4u()) if not any(p4)])))
    out += routes(graph, rep, {int(p[-2:]): d for p, t, d in out if t == T_PP and re.search(r'%sa\d\d$' % G, p)})
    rep['map_com'] = rows + rel
    rep['map_com_dropped'] = dropped
    rep['area_graph'] = graph
    # every collision file GU ships for the host's areas is replaced (a kind GU lacks for an area is not added: the GU
    # loader's per-stage shell list decides what is asked for, G; its main file then serves the shell queries too)
    n_gu = len([1 for p, t, d in ents if t == T_SBC and re.search(r'%sa(%s)d-a-' % (G, area_rx), p)])
    assert len([r for r in rows if r[0].endswith(('-g00', '-w00', '-g00-shell', '-w00-shell', '-cam'))]) == n_gu
    rep['gu_collision_missing'] = ['a%02d %s' % (a, k) for a in range(N4) for k in ('g00', 'w00', 'g00-shell',
                                                                                     'w00-shell', 'cam')
                                   if not any(p.endswith('%sa%02dd-a-%s' % (G, a, k)) for p, t, d in ents)]
    return out


def build_streams(outroot, rep):
    """4U str_m02 area streams -> GU opus (m31d paths) + the stage STQR (GU m07's sequences: id = area; ours point at
    the 4U stream of the same 4U sequence id). 4U: 10 streams = a00d a01d a02d a03d a04d a05d a07d a08d a10d + rain
    (stream 9, sequence 20, unused); areas 6 / 9 reuse a05d / a08d (C, str_m02.stq). GU sequences without a stream
    (0x14 / 0x15) stay so; 0x32 (the quest-start jingle, one-shot) -> 4U's stage jingle bgm_map_02 at m31d/wav/m31cmpd
    (GU's stage-13 m13cmpd before). Level = 4U dB + the median battle-theme
    delta (tools/snd_bgm.py levels), as Heaven's Mount's"""
    log = []
    med, _ = snd_bgm.levels(log)
    ns4, q4 = hm.stq4u(open(os.path.join(STR4U, 'str_%s.stq' % S4), 'rb').read())
    wavs = sorted(f[:-4] for f in os.listdir(os.path.join(STR4U, 'wav')) if f.endswith('.mca'))
    assert wavs == ['m02_a%02dd' % a for a in (0, 1, 2, 3, 4, 5, 7, 8, 10)] and ns4 == 10, (wavs, ns4)
    ver, ents = arcpack.read(gu_file('arc/stage/%sd/%sd.arc' % (G, G)))
    base = [d for p, t, d in ents if t == T_STQR][0]
    s = snd_bgm.stqr_parse(base)
    assert snd_bgm.stqr_build(s) == base, 'bgm_%sd.stqr does not rebuild byte-identically' % G
    gstreams = s['streams']
    cmp_i = [i for i, x in enumerate(gstreams) if x[0].endswith('%scmpd' % G)]
    assert len(cmp_i) == 1, gstreams
    streams = []
    for si, wav in enumerate(wavs):
        path = 'sound\\bgm\\map\\m%02dd\\wav\\m%02d%sd' % (FOLDER, FOLDER, wav[3:-1])
        log.append(path)
        opus, n, ls, le, rms = snd_bgm.convert_track(open(os.path.join(STR4U, 'wav', wav + '.mca'), 'rb').read(), log)
        f = os.path.join(outroot, 'nativeNX', path.replace('\\', '/') + '.opus')
        os.makedirs(os.path.dirname(f), exist_ok=True)
        open(f, 'wb').write(opus)
        streams.append([path, len(opus), n, 2, snd_bgm.RATE, ls, le, snd_bgm.STREAM_HASH, 0])
    # the quest-start jingle (GU request 0x32, kind 9, the camp jingle mNNcmpd; log 2026-11-03: "kind 9 slot 3 id
    # 32" at every start) = 4U's stage jingle: bgm_st_02 request 10 = bgm_map_02 (non-looping), as the Battlequarters'
    # (tools/snd_bgm.py STAGE: bgm_map_19 -> m28cmpd). 4U's request 11 there (bgm_stage_02) is the stage battle
    # theme: hm.build_battle_theme.
    st4 = u4('sound\\bgm\\stage\\bgm_st_%s' % S4[1:], T_STQ4U)
    ns4j, nq4j = struct.unpack_from('<II', st4, 8)
    jseq = {struct.unpack_from('<I', st4, o)[0]: (struct.unpack_from('<I', st4, o + 92)[0],
                                                  struct.unpack_from('<f', st4, o + 36)[0])
            for o in range(0x18 + 36 * ns4j, 0x18 + 36 * ns4j + 100 * nq4j, 100)}
    assert jseq[10][0] == 0 and b'bgm_map_%s' % S4[1:].encode() in st4, jseq
    jpath = 'sound\\bgm\\map\\m%02dd\\wav\\m%02dcmpd' % (FOLDER, FOLDER)
    log.append(jpath)
    opus, n, ls, le, rms = snd_bgm.convert_track(open(JINGLE4U, 'rb').read(), log)
    f = os.path.join(outroot, 'nativeNX', jpath.replace('\\', '/') + '.opus')
    open(f, 'wb').write(opus)
    streams.append([jpath, len(opus), n, 2, snd_bgm.RATE, ls, le, snd_bgm.STREAM_HASH, 0])
    cmp_new = len(streams) - 1
    cmp_db = jseq[10][1] + med
    s['streams'] = streams
    seqs = []
    for q in s['seqs']:
        q = bytearray(q)
        sid, st = struct.unpack_from('<II', q, 0)[0], struct.unpack_from('<I', q, 92)[0]
        if sid == 0x32:
            struct.pack_into('<I', q, 92, cmp_new)
            struct.pack_into('<f', q, 36, cmp_db)
        elif st != 0xFFFFFFFF:
            assert sid < N4, hex(sid)
            k4, db = q4[sid]
            struct.pack_into('<I', q, 92, k4)
            struct.pack_into('<f', q, 36, db + med)
        seqs.append(bytes(q))
    s['seqs'] = seqs
    out = snd_bgm.stqr_build(s)
    chk = snd_bgm.stqr_parse(out)
    assert [x[0] for x in chk['streams']] == [x[0] for x in streams]
    rep['streams'] = dict(log=log, sequences=[(hex(struct.unpack_from('<I', q, 0)[0]),
                                               struct.unpack_from('<i', q, 92)[0],
                                               round(struct.unpack_from('<f', q, 36)[0], 2)) for q in seqs])
    return out, hm.build_battle_theme(outroot, 'sunken_hollow', st4, jseq, med, rep, os.path.dirname(REPORT))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--out', default=paths.map_romfs('sunken_hollow'))
    a = ap.parse_args()
    unpack_4u()
    s4.set_source(U4, S4)
    s4.VCOL_FLOOR = 0.15                             # Heaven's Mount issue 7: 4U vertex RGB 0 -> pure black in GU
    s4.STAGE_LIGHTS = True                           # 4U's hemisphere light -> GU AmbientLight
    rep = {}
    sdir = os.path.join(a.out, 'nativeNX', 'arc', 'stage', 'm%02dd' % FOLDER)
    os.makedirs(sdir, exist_ok=True)
    for k in AREAS:
        ents = build_area(k, rep)
        open(os.path.join(sdir, 'a%02d.arc' % k), 'wb').write(arcpack.build(ents))
        r = rep['a%02d' % k]
        print('built a%02d.arc: %d entries (%s); sets %s; unresolved %s' % (
            k, len(ents), r['sound'], {s: v['source'] for s, v in r['sets'].items()}, r.get('unresolved_resources')),
            flush=True)
    stqr, battle = build_streams(a.out, rep)
    ents = build_stage_arc(stqr, rep) + [(alloc.battle_stqr_path(FOLDER), T_STQR, battle)]
    open(os.path.join(sdir, 'm%02dd.arc' % FOLDER), 'wb').write(arcpack.build(ents))
    print('built m%02dd.arc: %d entries, kobj %s, dropped GU kobj %s' % (
        FOLDER, len(ents), [r[:5] for r in rep['stage_arc']['kobj']], rep['stage_arc']['dropped_gu_kobj']))
    print('stream sequences (id, stream, dB):', rep['streams']['sequences'])
    mp = os.path.join(a.out, 'nativeNX', 'loc', 'arc', 'stage', 'map_com', 'm%02d.arc' % FOLDER)
    os.makedirs(os.path.dirname(mp), exist_ok=True)
    ents = build_map_com(rep)
    open(mp, 'wb').write(arcpack.build(ents))
    print('built map_com m%02d.arc: %d entries (dropped GU cameras %s)' % (FOLDER, len(ents), rep['map_com_dropped']))
    for row in rep['map_com']: print('  ', *row)
    print('area graph:', rep['area_graph'])
    for row in rep['routes']: print('  route', *row)
    if rep.get('unresolved_resources'): print('UNRESOLVED kobj resources:', rep['unresolved_resources'])
    os.makedirs(os.path.dirname(REPORT), exist_ok=True)
    json.dump(rep, open(REPORT, 'w', encoding='utf-8'), indent=1, default=str)
    print('report:', os.path.relpath(REPORT, ROOT))


if __name__ == '__main__':
    main()
