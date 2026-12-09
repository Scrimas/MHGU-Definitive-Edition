"""build_dunes_night.py : the Dunes at night (4U stage 18, m18) for MHGU, as an alias of GU stage 5, the Dunes (12 areas;
host = maps/dunes_night/package.toml gu_stage / folder), the map package maps/dunes_night (its tours: tools/tour4u.py;
notes/dunes-night.md).

  build_dunes_night.py [--out DIR]     write (default DIR = maps/dunes_night/romfs)
                                         DIR/nativeNX/arc/stage/m32d/{m32d,a00..a11}.arc
                                         DIR/nativeNX/loc/arc/stage/map_com/m32.arc
                                         DIR/nativeNX/sound/bgm/map/m32d/wav/m32_aNNd.opus (4U str_m18 streams),
                                         m32cmpd.opus (4U bgm_map_18), sound/bgm/battle/wav/bgm_stage_m32.opus
                                       report: dump/converted/dunes_night/dunes_night_report.json

Route = Heaven's Mount's / Sunken Hollow's (maps/heavens_mount/tools/build_heavens_mount.py and
maps/sunken_hollow/tools/build_sunken_hollow.py: their generic helpers are reused, the lighting / filter rules are
theirs): our arcs keep GU stage 5's INTERNAL paths (stage\\m05d\\..., sound\\...\\m05d\\...), so every file ID GU
computes for stage 5 resolves by path hash to our resources; they ship at new RomFS paths (folder m32 = package.toml
folder) that the core asks for while a quest of the map runs (module/stage_alias.c). GU's own Dunes (stage 5, the day
map) stays untouched: its quests keep loading m05.

GU stage 5 IS 4U's day Dunes (m17): Capcom's port, 12 areas, the same area numbers, collision and whole-map offsets
(C: notes/dunes-night.md section 1). 4U's night Dunes m18 is that map again with its own night models and textures
(the night light is baked into them), its own sets, filters and area sounds, and other geometry in areas 3 (larger:
exits to 7 and 11), 5 and 7 (C, 4U m17 against m18). So the port takes from 4U m18 what differs from m17 and keeps
Capcom's GU files where 4U's day and night are the same:

  area arcs a00..a11 (GU m05 aNN.arc as the base):
    - main model m05aNNd <- 4U m18aNNd (stage4u2gu convert_models / build_mrl / textures)
    - set schedulers: GU's (day props) go with their props; the 4U sets of the area (-a0N, -sky; AREAS) take the GU
      slots -a00.., and where 4U places its sky in the area filter (uBaseModel objects of 4U -f: areas 1..4, 7, 11)
      those objects become one more set (f_sky_set: GU's filters carry no props). The 4U -col / -e0N schedulers run
      the "Effect" controller GU lacks: not shipped (Heaven's Mount's rule).
    - filter -f: GU's own (its objects kept: same terrain), 4U's static night filter -f for its lights / fog (port_filter,
      filter_4u_only, gu_corrector, mhfilter_gradient: Heaven's Mount's / Sunken Hollow's rules). 4U's -f02 (the
      night mist of areas 1, 3, 4, 5, 7, 10) is used by 4U only with a Kushala Daora quest (filter variant 2, 4U
      0x6c7a98..0x6c7c40, C): not ported.
    - area SE: 4U m18aNNd bank, request, waves and call (tools/snd_area.py) replace GU's
  stage arc m32d.arc (GU m05d.arc): KowareObj schedulers: GU's (day versions of 4U m17's: a05 k01..k04, a07 k01 + the
    scroll object k02 with its collision s00, a10 k01) dropped with their models; 4U m18's night ones (KOBJ): a05
    k01..k04 (mId 1..4; 4U's fifth, k05, has no GU slot: GU's creator 0x4fe9c0 asks k01..k04 per area, and Capcom left
    it out of the day map too, with its collision part 9), a07 k02 / k03 (mId 2 / 3), a10 k00 (mId 1) -> GU slot k01.
    The gathering model m05d-item stays GU's (Capcom's, made for 4U m17's gathering heights). Area streams: 4U str_m18
    (sequence = area), quest-start jingle 4U bgm_map_18, the map's battle STQR 4U bgm_stage_18.
  map_com m32.arc (GU m05.arc):
    - area collision: areas 3, 5, 7 from 4U m18 (5 kinds; area 5 without the parts of 4U's k05, 9 / 10, as Capcom's
      day map); the other areas keep GU's (Capcom's port of 4U m17's, which equals m18's there: same counts, C)
    - area info SIS: 4U m18's, every area (hm.exits_walkable); its section 4 (spheres) is empty in m18
    - item pops: 4U m18d points with GU's bug icons (BUG_ICONS, checked against Capcom's own mapping of m17 -> m05),
      the Low / High / G lists in GU item IDs (items_dunes_night.py, hm.gu_ipl)
    - kowareObjData: 4U stage-18 state table A without (5, 5, 4) (k05: no slot); vitals GU's where area and mId match
      (areas 5, 10: the same objects, S), else hm.KOD_VITAL (area 7: other objects than GU's, G)
    - relation\\m05\\m05a03 / a05 / a07 regenerated from the 4U floors (stage4u2gu relation_for); the per-area camera
      XFS etc\\m05aNNd-cam of areas 3 / 5 / 7 removed (GU rail cameras of the day geometry)
    - whole-map record: GU's (= 4U m18's offsets, C); supply rocket points of areas 3 / 5 / 7 checked on the night
      floors; the area temperatures 4U m18's: areas 2 and 7 cold (temperatures(); GU's / 4U day's: hot there)
    - the monsters' night area moves (2026-12-08): each [routes] monster's area_link / map_info / area_select (/
      area_eat) and each own = true [port_routes] port's at alloc.route_path (enemy\\<kind>\\<em>_m32), written from
      its 4U class's stage-18 data (tools/routes_dunes_night.py, which checks every 4U hop against the m18 SIS links
      and GU's m05 points: none blocked); the ports' AR4U for stage 18: tools/leave4u.py
  after the user's test (2026-12-08): gu_day_only() removes GU's day-only sun rays (GodRaysFilter: the sun beside the
    moon) and switches off GU's heat shimmer (HazeFilter, areas 2 / 7: cold at night) in the area filters;
    keep_alpha() re-encodes 4U's alpha textures the converter made opaque (the night mist planes m18d_kiri00 / 01:
    the white veil before an area change)
Kept GU: the stage effect lists m05_000 / _100 (sand / dust: environment effects stay GU's), the stage SE, point_pos /
way_point / area_patrol (GU's points: every 4U night hop has one, routes_dunes_night.py), GU's own m05 route files
(GU's day Dunes and any monster without a [routes] entry), setItemData, stage shells. Deviations / G:
notes/dunes-night.md.
"""
import argparse, json, os, re, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)                          # maps/dunes_night
ROOT = os.path.dirname(os.path.dirname(PKG))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import paths                                         # noqa: E402
sys.path.insert(0, paths.GU_PY)
import alloc, arcpack, sbc, sdl, sis, snd_bgm        # noqa: E402
import stage4u2gu as s4                              # noqa: E402
sys.path.insert(0, os.path.join(ROOT, 'maps', 'heavens_mount', 'tools'))
sys.path.insert(0, os.path.join(ROOT, 'maps', 'sunken_hollow', 'tools'))
sys.path.insert(0, HERE)
import build_heavens_mount as hm                     # noqa: E402  (generic stage-alias helpers, same rules)
import build_sunken_hollow as sh                     # noqa: E402  (filter helpers gu_corrector / mhfilter_gradient)
import items_dunes_night                             # noqa: E402

A4, S4, S4DAY = 18, 'm18', 'm17'                     # 4U stage (night), its day stage
N4 = 12                                              # 4U areas (0xe087b4[18])
U4 = os.path.join(ROOT, 'dump', 'm18_unpacked')      # 4U loc/data/m18*.arc unpacked (done here when missing)
U4_ARCS = (S4,) + tuple('%sa%02d' % (S4, a) for a in range(N4))
SRC4U = os.path.join(ROOT, 'dump', 'romfs', 'loc', 'data')
STR4U = os.path.join(ROOT, 'dump', 'romfs', 'sound', 'bgm', 'str_map', S4)
STAGE4U = os.path.join(ROOT, 'dump', 'romfs', 'sound', 'bgm', 'stage', 'wav')
JINGLE4U = os.path.join(STAGE4U, 'bgm_map_%s.mca' % S4[1:])
T_STQ4U = hm.T_STQ4U
REPORT = os.path.join(ROOT, 'dump', 'converted', 'dunes_night', 'dunes_night_report.json')
PKGT = paths.package_toml('dunes_night')
STAGE, FOLDER = PKGT['gu_stage'], PKGT['folder']     # 5, 32
NGU = 12                                             # GU 0x162bbe8[5]
G = 'm%02d' % STAGE
T_MOD, T_MRL, T_TEX, T_SDL = s4.T_MOD, s4.T_MRL, s4.T_TEX, s4.T_SDL
T_SBC, T_SIS, T_STQR, T_WMAP, T_REL = s4.T_SBC, s4.T_SIS, s4.T_STQR, s4.T_WMAP, s4.T_REL
T_IPS, T_IPL, T_KOD, T_CAMX = hm.T_IPS, hm.T_IPL, hm.T_KOD, hm.T_CAMX
T_SOUND = hm.T_SOUND
UBASEMODEL = hm.UBASEMODEL
MEM4U = hm.MEM4U
KOD_4U = hm.KOD_4U
# the areas whose geometry differs between 4U's day and night Dunes (collision, floors, cameras: from 4U m18)
NIGHT_GEOMETRY = (3, 5, 7)
# 4U m18 set schedulers per area (every -a0N / -sky of its area arc, C) -> GU slots -a00.. in this order; F_SKY: the
# areas whose 4U -f holds uBaseModel objects (the sky domes m18aNNd-sky00, C), one more set after them
SETS4U = {0: ['a00'], 1: [], 2: ['a00', 'a01'], 3: ['a00'], 4: ['a00', 'a01'], 5: ['a00', 'a01', 'sky'], 6: ['a00'],
          7: ['a00', 'a01'], 8: ['a00'], 9: ['a00'], 10: ['a01', 'sky'], 11: ['a00', 'a01']}
F_SKY = (1, 2, 3, 4, 7, 11)
AREAS = {a: ('stage\\%sd\\%sa%02dd\\%sa%02dd' % (S4, S4, a, S4, a), SETS4U[a]) for a in range(N4)}
# KowareObj: GU slot path -> (4U scheduler, 4U mId, area)
KOBJ = {}
for _k in (1, 2, 3, 4):
    KOBJ['stage\\%sd\\%sa05d\\sdl\\%sa05d-k%02d' % (G, G, G, _k)] = (
        'stage\\%sd\\%sa05d\\sdl\\%sa05d-k%02d' % (S4, S4, S4, _k), _k, 5)
for _k in (2, 3):
    KOBJ['stage\\%sd\\%sa07d\\sdl\\%sa07d-k%02d' % (G, G, G, _k)] = (
        'stage\\%sd\\%sa07d\\sdl\\%sa07d-k%02d' % (S4, S4, S4, _k), _k, 7)
KOBJ['stage\\%sd\\%sa10d\\sdl\\%sa10d-k01' % (G, G, G)] = ('stage\\%sd\\%sa10d\\sdl\\%sa10d-k00' % (S4, S4, S4), 1, 10)
KOBJ_DROPPED = {(5, 5)}                              # 4U (area, mId) without a GU slot (k05, see the docstring)
HIDDEN_PARTS = {5: {9, 10}}                          # its collision parts (Capcom's day map has neither)
ITEM_POPS = {('stage\\%sd\\%sd' % (G, G), T_IPS): 'stage\\%sd\\%sd' % (S4, S4),
             ('stage\\%sd\\%sd_low' % (G, G), T_IPL): 'stage\\%sd\\%sd' % (S4, S4),
             ('stage\\%sd\\%sd_high' % (G, G), T_IPL): 'stage\\%sd\\%sd_high' % (S4, S4),
             ('stage\\%sd\\%sd_g' % (G, G), T_IPL): 'stage\\%sd\\%sd_g' % (S4, S4)}
ROCKET_TOL = 30.0                                    # a supply rocket point counts as on the floor within this


def gu_file(rel):
    return hm.gu_file(rel)


def unpack_4u():
    """4U arcs -> U4/<arc>/<path>.<type> (Heaven's Mount's layout); the arcs, the area streams and the stage jingle /
    battle theme come from dump/romfs (extracted from the 4U ROM with tools/ctr.py x when missing)"""
    if not all(os.path.exists(os.path.join(SRC4U, a + '.arc')) for a in U4_ARCS + (S4DAY,)) or \
            not os.path.exists(JINGLE4U) or not os.path.exists(os.path.join(STAGE4U, 'bgm_stage_18.mca')) or \
            not os.path.isdir(STR4U):
        import subprocess
        subprocess.run([sys.executable, '-I', '-B', os.path.join(ROOT, 'tools', 'ctr.py'), 'x', paths.ROM_4U,
                        r'^/(loc/data/m1[78]|sound/bgm/str_map/m18/|sound/bgm/stage/wav/bgm_(map|stage)_18\.)',
                        os.path.join(ROOT, 'dump', 'romfs')], check=True)
    for a in U4_ARCS:
        out = os.path.join(U4, a)
        if os.path.exists(os.path.join(out, '_order.txt')): continue
        ver, ents = arcpack.read(open(os.path.join(SRC4U, a + '.arc'), 'rb').read())
        order = []
        for path, th, data in ents:
            rel = path.replace('\\', '/') + '.%08x' % th
            os.makedirs(os.path.dirname(os.path.join(out, rel)), exist_ok=True)
            open(os.path.join(out, rel), 'wb').write(data)
            order.append(rel)
        open(os.path.join(out, '_order.txt'), 'w').write(''.join(r + '\n' for r in order))


def u4(path, typ):
    return s4.u4_find(path, typ)


def u4_has(path, typ):
    try:
        u4(path, typ)
        return True
    except KeyError:
        return False


def day4u(path_suffix_type):
    """{(path with m17 -> m18, type): bytes} of the 4U day stage arc m17.arc (the comparisons of the docstring)"""
    return {(p.replace(S4DAY, S4), t): d for p, t, d in arcpack.read(open(os.path.join(SRC4U, S4DAY + '.arc'),
                                                                            'rb').read())[1]}


def area_sound(k, ents, log):
    import snd_area
    new = snd_area.convert_area(k, 'a%02d' % k, True, log, u4=U4, s4=S4, sg=G)
    mine = ('sound\\se\\map\\%sd\\%sa%02dd\\' % (G, G, k), 'sound\\call\\map\\%sd\\%sa%02dd' % (G, G, k))
    gone = [e for e in ents if e[1] in T_SOUND and e[0].startswith(mine)]
    return [e for e in ents if e not in gone] + new, '%d GU entries -> %d (4U %sa%02dd)' % (len(gone), len(new), S4, k)


def f_sky_set(a4):
    """4U area filter -f -> a set scheduler of its uBaseModel objects only (4U puts the area's sky dome there; GU's
    filters of this stage carry none, its sets carry the props)"""
    d = sdl.convert_4u(u4('stage\\%sd\\%s\\sdl\\%s-f' % (S4, a4, a4), T_SDL), drop_ctrl=s4.sdl_drop_ctrl,
                       drop_obj=lambda c, cat, n: c != UBASEMODEL, drop_keyless=True)
    ns = sdl.parse(d)
    objs = sdl.objects(ns)
    assert objs and all(c == UBASEMODEL for i, n, c, tr in objs), (a4, [(n, hex(c)) for i, n, c, tr in objs])
    return ns


def build_area(k, rep):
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
    srcs = [(n4, sdl.parse(sdl.convert_4u(u4('stage\\%sd\\%s\\sdl\\%s-%s' % (S4, a4, a4, n4), T_SDL),
                                          drop_ctrl=s4.sdl_drop_ctrl, drop_keyless=True))) for n4 in sets4]
    if k in F_SKY: srcs.append(('f (its uBaseModels)', f_sky_set(a4)))
    assert len(srcs) <= 5, (k, 'GU has 5 set slots per area', [n for n, _ in srcs])
    for slot, (n4, ns) in enumerate(srcs):
        hm.camcheck_drawmode(ns)
        ms, cols = hm.props_of(ns, r)
        assert not cols, (n4, 'a set scheduler with collision', cols)
        models += [m for m in ms if m[0] not in [x[0] for x in models]]
        tail.append(('stage\\%sd\\%s\\sdl\\%s-a%02d' % (G, g, g, slot), T_SDL, sdl.build(ns)))
        r['sets']['a%02d' % slot] = dict(source=n4, objects=len(sdl.objects(ns)), props=[m[0] for m in ms])
    r['dropped_gu_sets'] = [p for p, d in gsets]
    # a set's texture-only resources (the night mist cards m18d_kiri00 / 01 of areas 2 and 7: MhBillboard objects
    # name a texture, no model; GU's day Dunes has no mist card there, so 4U's stay: notes "environment effects")
    unres = r.pop('unresolved_resources', [])
    extra_tex = [p for p in unres if u4_has(p, T_TEX)]
    if extra_tex: r['set_textures'] = extra_tex
    if len(extra_tex) < len(unres): r['unresolved_resources'] = [p for p in unres if p not in extra_tex]
    fpath = 'stage\\%sd\\%s\\sdl\\%s-f' % (G, g, g)
    k_f = [i for i, e in enumerate(ents) if e[0] == fpath and e[1] == T_SDL][0]
    gu_f = ents[k_f][2]
    f4 = u4('stage\\%sd\\%s\\sdl\\%s-f' % (S4, a4, a4), T_SDL)
    fd, done = s4.port_filter(gu_f, f4)
    fd, own = hm.filter_4u_only(fd, f4)
    fd, cc = sh.gu_corrector(fd, gu_f, f4)
    fd, mhf = sh.mhfilter_gradient(fd, f4)
    fd, day = gu_day_only(fd, f4)
    ents[k_f] = (fpath, T_SDL, fd)
    r['filter'] = dict(kept_gu_objects=[n for i, n, c, tr in sdl.objects(sdl.parse(gu_f))], ported=len(done),
                       lights_4u_only=own, corrector=cc, mhfilter=mhf, gu_day_only=day,
                       source='-f (static night filter)')
    ents, r['sound'] = area_sound(k, ents, r.setdefault('sound_log', []))
    tex = hm.models_textures(models)
    out, ndrop = hm.ordered(ents, drop, tex + [p for p in extra_tex if p not in tex], models, tail)
    out, r['alpha_fixed'] = keep_alpha(out)
    r['dropped_gu'] = dict(models=len(drop), textures=ndrop)
    return out


# GU-only day objects of the area filters that 4U m18's -f lacks (C: no such class in any m18 -f; test 2026-12-07:
# "the sun is in the sky as well as the moon"): GodRaysFilter = GU's sun rays (mDirection / mColor 0.9..1.0 white,
# a sun glow where its direction is in view); it has no Draw track (filter_4u_only switches Draw only), so it is
# removed. HazeFilter = GU's heat shimmer of the day's hot areas 2 / 7 (cold at night in 4U): Draw 0.
DAY_REMOVE = ('GodRaysFilter',)
DAY_OFF = ('HazeFilter',)


def gu_day_only(fd, f4):
    f, u = sdl.parse(fd), sdl.parse(f4)
    un = {n for i, n, c, tr in sdl.objects(u)}
    done = []
    for i, n, c, tr in sdl.objects(f):
        if n in DAY_OFF and n not in un and 'Draw' in tr:
            sdl.set_values(f, tr['Draw'], [0] * len(tr['Draw']['times']))
            done.append('%s.Draw=0' % n)
    gone = sdl.remove_objects(f, lambda c, n: n in DAY_REMOVE and n not in un)
    return sdl.build(f), done + ['%s removed' % n for n in gone]


def keep_alpha(out):
    """4U textures with alpha that the shared converter (s4.convert_texture / build_mrl: BC3 only for 4U ETC1A4)
    wrote as opaque BC1 (test 2026-12-07: "a white veil just before the area change" = 4U's night mist image planes
    m18d_kiri00 / 01 of areas 2 / 7, ImagePlaneFilterRange, a full-screen card at the exits: 4U RGBA8 alpha 13..209
    -> BC1 alpha 255, C) -> re-encoded with their alpha: rgba8 where GU's own day texture of that name is rgba8 (the
    area-0 cloth map Fclo00_GSM, C: GU m05a00d-Fclo00_GSM_HQ_NOMIP fmt 0x07), else BC3. Only this map's arcs."""
    import tex as texlib
    idx = s4.tex4_index()
    fixed, res = [], []
    for p, t, d in out:
        if t == T_TEX and p in idx:
            h4 = texlib.parse(open(idx[p], 'rb').read())
            img = texlib.decode_3ds(h4, 0)
            if img[..., 3].min() < 255 and texlib.decode(d)[..., 3].min() == 255:
                fmt = 'rgba8' if '_GSM' in p else 'bc3'
                hg = texlib.parse(d)
                d = texlib.encode_gu(img, fmt, mips=hg['mips'])
                fixed.append('%s -> %s' % (p.split('\\')[-1], fmt))
        res.append((p, t, d))
    return res, fixed


def build_stage_arc(streams, rep):
    ver, ents = arcpack.read(gu_file('arc/stage/%sd/%sd.arc' % (G, G)))
    rows = []; drop = set()
    gu_k = [(p, d) for p, t, d in ents if t == T_SDL and re.search(r'-k0\d$', p)]
    gu_cols = set()
    for p, d in gu_k:
        res = set(sdl.resource_paths(sdl.parse(d)))
        drop |= res
        gu_cols |= {x for x in res if '\\collision\\' in x}
    ents = [e for e in ents if not (e[1] == T_SDL and re.search(r'-k0\d$', e[0]))]
    gone_cols = [e[0] for e in ents if e[1] == T_SBC and e[0] in gu_cols]
    ents = [e for e in ents if not (e[1] == T_SBC and e[0] in gu_cols)]   # GU's scroll object's collision s00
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
                            dropped_gu_collision=gone_cols, dropped_gu_textures=ndrop)
    return out


def build_streams(outroot, rep):
    """4U str_m18 area streams -> GU opus (m32d paths) + the stage STQR (GU m05's sequences: id = area; ours point at
    the 4U stream of the same 4U sequence id), the quest-start jingle (GU 0x32) <- 4U bgm_map_18, levels = 4U dB + the
    median battle-theme delta (Heaven's Mount's build_streams). Returns (the stage STQR, the map's battle STQR)"""
    log = []
    med, _ = snd_bgm.levels(log)
    ns4, q4 = hm.stq4u(open(os.path.join(STR4U, 'str_%s.stq' % S4), 'rb').read())
    wavs = sorted(f[:-4] for f in os.listdir(os.path.join(STR4U, 'wav')) if f.endswith('.mca'))
    assert wavs == ['%s_a%02dn' % (S4, a) for a in range(N4)], wavs
    ver, ents = arcpack.read(gu_file('arc/stage/%sd/%sd.arc' % (G, G)))
    base = [d for p, t, d in ents if t == T_STQR][0]
    s = snd_bgm.stqr_parse(base)
    assert snd_bgm.stqr_build(s) == base, 'bgm_m05d.stqr does not rebuild byte-identically'
    # 4U stream index -> its wav: each 36-B stream record (from 0x18) starts with the file offset of its path (C,
    # str_m18.stq: 13 streams = m18_a00n..a11n + com\wav\rain, the last for sequence 20, no area's)
    stq = open(os.path.join(STR4U, 'str_%s.stq' % S4), 'rb').read()
    names4 = []
    for i in range(ns4):
        o = struct.unpack_from('<I', stq, 0x18 + 36 * i)[0]
        names4.append(stq[o:stq.index(b'\0', o)].decode().split('\\')[-1])
    streams = []; idx4 = {}
    for si, nm in enumerate(names4):
        if nm not in wavs:
            log.append('4U stream %d %s: no wav (not used by an area sequence)' % (si, nm)); continue
        path = 'sound\\bgm\\map\\m%02dd\\wav\\m%02d%sd' % (FOLDER, FOLDER, nm[3:-1])
        log.append(path)
        opus, n, ls, le, rms = snd_bgm.convert_track(open(os.path.join(STR4U, 'wav', nm + '.mca'), 'rb').read(), log)
        f = os.path.join(outroot, 'nativeNX', path.replace('\\', '/') + '.opus')
        os.makedirs(os.path.dirname(f), exist_ok=True)
        open(f, 'wb').write(opus)
        streams.append([path, len(opus), n, 2, snd_bgm.RATE, ls, le, snd_bgm.STREAM_HASH, 0])
        idx4[si] = len(streams) - 1
    st4 = u4('sound\\bgm\\stage\\bgm_st_%s' % S4[1:], T_STQ4U)
    _, jseq = hm.stq4u(st4)
    assert jseq[10][0] == 0 and b'bgm_map_%s' % S4[1:].encode() in st4, jseq
    jpath = 'sound\\bgm\\map\\m%02dd\\wav\\m%02dcmpd' % (FOLDER, FOLDER)
    log.append(jpath)
    opus, n, ls, le, rms = snd_bgm.convert_track(open(JINGLE4U, 'rb').read(), log)
    open(os.path.join(outroot, 'nativeNX', jpath.replace('\\', '/') + '.opus'), 'wb').write(opus)
    streams.append([jpath, len(opus), n, 2, snd_bgm.RATE, ls, le, snd_bgm.STREAM_HASH, 0])
    cmp_new = len(streams) - 1
    s['streams'] = streams
    seqs, other = [], []
    for q in s['seqs']:
        q = bytearray(q)
        sid = struct.unpack_from('<I', q, 0)[0]
        if sid == 0x32:
            struct.pack_into('<I', q, 92, cmp_new)
            struct.pack_into('<f', q, 36, jseq[10][1] + med)
        else:
            if sid not in q4 or q4[sid][0] not in idx4:
                other.append(hex(sid))
            k4, db = q4[sid] if sid in q4 and q4[sid][0] in idx4 else q4[min(sid, N4 - 1) if sid < N4 else 1]
            struct.pack_into('<I', q, 92, idx4[k4])
            struct.pack_into('<f', q, 36, db + med)
        seqs.append(bytes(q))
    s['seqs'] = seqs
    out = snd_bgm.stqr_build(s)
    chk = snd_bgm.stqr_parse(out)
    assert [x[0] for x in chk['streams']] == [x[0] for x in streams]
    rep['streams'] = dict(log=log, gu_sequences_without_4u=other, streams_4u=names4,
                          sequences=[(hex(struct.unpack_from('<I', q, 0)[0]), struct.unpack_from('<I', q, 92)[0],
                                      round(struct.unpack_from('<f', q, 36)[0], 2)) for q in seqs])
    return out, hm.build_battle_theme(outroot, 'dunes_night', st4, jseq, med, rep, os.path.dirname(REPORT))


def collision_4u(area, kind):
    """4U m18aNNd collision of one kind; a missing shell -> the main file of its family"""
    for kk in (kind, kind.replace('-shell', '')):
        p = 'stage\\%sd\\%s\\collision\\%s-a-%s' % (S4, area, area, kk)
        if u4_has(p, T_SBC):
            return kk, u4(p, T_SBC)
    raise SystemExit('4U collision %s %s missing' % (area, kind))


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
    vital = {(a, mid): v for a, mid, bit, z, v in old}
    rows4 = kod_4u()
    assert rows4 == [(5, 1, 0), (5, 2, 1), (5, 3, 2), (5, 4, 3), (5, 5, 4), (7, 2, 5), (7, 3, 6), (10, 1, 7)], rows4
    rows = [(a, mid, bit, 0, vital[(a, mid)] if a != 7 and (a, mid) in vital else hm.KOD_VITAL)
            for a, mid, bit in rows4 if (a, mid) not in KOBJ_DROPPED]
    assert {(a, mid) for a, mid, *_ in rows} == {(v[2], v[1]) for v in KOBJ.values()}, ('kod rows vs KOBJ', rows)
    return struct.pack('<fI', ver, len(rows)) + b''.join(struct.pack('<4BH', *r) for r in rows), (old, rows)


# Bug icons: GU numbers its gathering icons on from 4U's and gave the bug spots new ones. Capcom's own m05 (= 4U m17)
# maps them, read here from every point both files have at the same x / z (bug_icons: C, asserted to be
# Sunken Hollow's 13 -> 21, 14 -> 22), and the same mapping goes onto 4U m18's points and random groups.
BUG_ICONS = sh.BUG_ICONS


def bug_icons_capcom(gu_ips, day_ips):
    """{4U icon: GU icon} over the fixed points of 4U m17 and GU m05 at the same x / z (within 1)"""
    n, (gs1, _, _) = s4.ips_sections(gu_ips)
    n4, (us1, _, _) = s4.ips_sections(day_ips)
    out = {}
    for ga, ua in zip(s4.ips_points(gs1, n), s4.ips_points(us1, n4)):
        for r in ua:
            x, y, z = struct.unpack_from('<3f', r, 4)
            for q in ga:
                gx, gy, gz = struct.unpack_from('<3f', q, 4)
                # bug spots (kind 3) only: Capcom also turned one area-6 bone pile (kind 0, icon 11) into a herb
                # spot (icon 3) on its day map, a point of its own, not an icon mapping (C)
                if abs(gx - x) < 1 and abs(gz - z) < 1 and q[0x1e] == r[0x1e] == 3 and q[0x1f] != r[0x1f]:
                    assert out.setdefault(r[0x1f], q[0x1f]) == q[0x1f], ('two GU icons for 4U icon', r[0x1f])
    return out


def item_pop_set(d, gu_ips, day_ips):
    capcom = bug_icons_capcom(gu_ips, day_ips)
    assert capcom and all(BUG_ICONS.get(k) == v for k, v in capcom.items()), ('Capcom\'s m05 icon mapping', capcom)
    n, (s1, s2, s3) = s4.ips_sections(d)
    pts = s4.ips_points(s1, n)
    areas, moved = [], 0
    for recs in pts:
        out = []
        for r in recs:
            r = bytearray(r)
            if r[0x1f] in BUG_ICONS:
                r[0x1f] = BUG_ICONS[r[0x1f]]; moved += 1
            out.append(bytes(r))
        areas.append(out)
    s3 = bytearray(s3)
    grp = 0
    for a in range(n):
        o3, c3 = struct.unpack_from('<2I', s3, 8 * a)
        for g in range(c3):
            eo, ec = struct.unpack_from('<2I', s3, o3 + 8 * g)
            for i in range(ec):
                if s3[eo + 6 * i + 4] == 3 and s3[eo + 6 * i + 5] in BUG_ICONS:
                    s3[eo + 6 * i + 5] = BUG_ICONS[s3[eo + 6 * i + 5]]; grp += 1
    new = s4.ips_build(n, (s4.ips_pack_points(areas), s2, bytes(s3)))
    assert len(new) == len(d)
    return new, '4U m18d points per area %s, bug icons %s (Capcom\'s m05 mapping %s) on %d point(s) + %d group ' \
                'entr(ies), heights 4U\'s (GU\'s m05d-item model is made for them)' % (
                    [len(a) for a in pts], BUG_ICONS, capcom, moved, grp)


# Hot / cold areas (C): one byte per area in the stage's area records. 4U: the stage class's 24-B records (aMap17
# 0x658fa0 -> 0xdee074, aMap18 0x659258 -> 0xdee194; copied by 0x6c2ac8 to the stage object) byte +8; GU: the map_com
# stage record stage\mNNd\mNNd (20-B records) byte +0xa, read by 0x500818(sStage, area) for the hunter's hot / cold
# states (0x2a6b4c / 0x2a6c68: 1 / 2 hot, 3 / 4 cold) and the drink timers. 0 neutral, 1 hot, 2 very hot, 3 cold, 4
# very cold. 4U's day Dunes: areas 2 and 7 hot (1), GU m05 the same (Capcom's); 4U's night Dunes: areas 2 and 7 cold
# (3), and 4U's night quests carry Hot Drinks (20 of 20 stage-18 supply boxes, C). The night values go into our record.
TEMP_4U = {S4DAY: 0x658fa0, S4: 0x659258}             # 4U stage-class literals {records, W}


def temps_4u(s):
    m = open(MEM4U, 'rb').read()
    recs = struct.unpack_from('<I', m, TEMP_4U[s] - 0x100000)[0]
    return [m[recs - 0x100000 + 24 * a + 8] for a in range(N4)]


def temperatures(out, wmap):
    day, night = temps_4u(S4DAY), temps_4u(S4)
    res = []
    for p, t, d in out:
        if (p, t) == wmap:
            b = bytearray(d)
            gu = [b[8 + 20 * a + 10] for a in range(NGU)]
            assert gu == day, ('GU m05 temperatures are not 4U m17\'s', gu, day)
            for a, v in enumerate(night):
                b[8 + 20 * a + 10] = v
            d = bytes(b)
        res.append((p, t, d))
    return res, 'temperatures GU / 4U day %s -> 4U night %s (3 = cold)' % (day, night)


def sbc_tris(d):
    return sh.sbc_tris(d)


def build_map_com(rep):
    ver, ents = arcpack.read(gu_file('loc/arc/stage/map_com/%s.arc' % G))
    E = {(p, t): d for p, t, d in ents}
    day = day4u(None)
    g00, sis_d = {}, {}
    rows, out, dropped = [], [], []
    area_rx = '|'.join('%02d' % a for a in range(N4))
    for p, t, d in ents:
        name = p.split('\\')[-1]
        m = re.match(r'%sa(%s)d-a-(.*)$' % (G, area_rx), name)
        if t == T_SBC and m and int(m.group(1)) in NIGHT_GEOMETRY:
            a = int(m.group(1))
            a4 = '%sa%sd' % (S4, m.group(1))
            src, d4 = collision_4u(a4, m.group(2))
            d = sbc.drop_parts(sbc.convert_4u(d4), HIDDEN_PARTS.get(a, set()))
            s = sbc.parse(d)
            if m.group(2) == 'g00': g00[a] = d
            rows.append((p, a4 + '-a-' + src, len(s['parts']), s['nA'], s['nB'], s['nC']))
        elif t == T_SBC and m:
            if m.group(2) == 'g00': g00[int(m.group(1))] = d
            out.append((p, t, d))
            continue
        elif t == T_SIS and re.match(r'%sa(%s)d-info$' % (G, area_rx), name):
            a = name[4:6]
            d, walk = hm.exits_walkable(u4('stage\\%sd\\%sa%sd\\%sa%sd-info' % (S4, S4, a, S4, a), T_SIS))
            sis_d[int(a)] = d
            rows.append((p, '%sa%sd-info (verbatim: same area numbers%s)' % (S4, a, walk)))
        elif (p, t) in ITEM_POPS and t == T_IPL:
            d, what = hm.gu_ipl(u4(ITEM_POPS[(p, t)], t), items_dunes_night.gu_item())
            rows.append((p, '%s: %s' % (ITEM_POPS[(p, t)], what)))
        elif (p, t) in ITEM_POPS:
            d, what = item_pop_set(u4(ITEM_POPS[(p, t)], t), d, day[(ITEM_POPS[(p, t)], t)])
            rows.append((p, what))
        elif t == T_KOD:
            d, (old, new) = build_kod(d)
            rows.append((p, 'kod %s -> 4U stage-18 table A %s' % (old, new)))
        elif t == T_CAMX and re.match(r'%sa(%s)d-cam$' % (G, area_rx), name) and int(name[4:6]) in NIGHT_GEOMETRY:
            dropped.append(p)
            continue
        else:
            out.append((p, t, d))
            continue
        out.append((p, t, d))
    rel = []
    out2 = []
    for p, t, d in out:
        if t == T_REL and int(p[-2:]) in NIGHT_GEOMETRY:
            a = int(p[-2:])
            d, what = s4.relation_for(g00[a], d)
            rel.append((p, '%sa%02dd floors: %s' % (S4, a, what)))
        out2.append((p, t, d))
    out = out2
    # supply rocket points (issue #47): GU's where they stay on the floor (the same geometry), else a spot on the
    # night floor of the area (stage4u2gu rocket_spot)
    wmap = ('stage\\%sd\\%sd' % (G, G), T_WMAP)
    wd = E[wmap]
    assert struct.unpack_from('<I', wd, 4)[0] == NGU and len(wd) == 8 + 20 * NGU, len(wd)
    spots, why = {}, {}
    for a in NIGHT_GEOMETRY:
        p = struct.unpack_from('<3h', wd, 8 + 20 * a + 12)
        fd = sh.floor_dist(sbc_tris(g00[a]), *p) if any(p) else None
        if not any(p):                     # (0, 0, 0): GU's day map has none there either (area 7); 4U m18's too (C)
            why[a] = 'none (GU\'s day map and 4U m18: (0, 0, 0))'
        elif fd is not None and fd <= ROCKET_TOL:
            why[a] = 'GU %s on the night floor (%.0f)' % (p, fd)
        else:
            spots[a] = s4.rocket_spot(g00[a], sis_d[a])
            assert spots[a], ('no supply rocket spot', a)
            why[a] = 'GU %s off the night floor (%s) -> %s' % (p, fd, spots[a])
    if spots:
        out = [(p, t, s4.rocket_spots(d, spots) if (p, t) == wmap else d) for p, t, d in out]
    out, temp = temperatures(out, wmap)
    rows.append((wmap[0], 'whole-map record GU\'s (= 4U m18\'s offsets); supply rockets: %s; %s' % (why, temp)))
    # the monsters' night area moves (package.toml [routes] / [port_routes], routes_dunes_night.py: from their 4U
    # stage-18 data, checked against the SIS links and GU's points; new paths, appended; GU's own m05 files stay)
    import routes_dunes_night
    for p, t, d in routes_dunes_night.routes_entries(rep):
        out.append((p, t, d))
        rows.append((p, 'GU %s with the night Dunes from 4U %s stage 18 (routes_dunes_night)' % (
            p.split(chr(92))[1], routes_dunes_night.route_source(p))))
    rep['map_com'] = rows + rel
    rep['map_com_dropped'] = dropped
    assert len([r for r in rows if r[0].endswith(('-g00', '-w00', '-g00-shell', '-w00-shell', '-cam'))]) == \
        5 * len(NIGHT_GEOMETRY), rows
    # GU ships relation tables for areas 5 and 7 of the three (none for area 3, as on its day map): only those
    assert len(sis_d) == N4 and [int(p[-2:]) for p, _ in rel] == [5, 7], (sorted(sis_d), rel)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--out', default=paths.map_romfs('dunes_night'))
    a = ap.parse_args()
    unpack_4u()
    s4.set_source(U4, S4)
    s4.VCOL_FLOOR = 0.15                             # Heaven's Mount's issue 7: 4U vertex RGB 0 -> not pure black
    s4.STAGE_LIGHTS = True                           # 4U's hemisphere light -> GU AmbientLight (Heaven's Mount)
    rep = {}
    sdir = os.path.join(a.out, 'nativeNX', 'arc', 'stage', 'm%02dd' % FOLDER)
    os.makedirs(sdir, exist_ok=True)
    for k in AREAS:
        ents = build_area(k, rep)
        open(os.path.join(sdir, 'a%02d.arc' % k), 'wb').write(arcpack.build(ents))
        r = rep['a%02d' % k]
        print('built a%02d.arc: %d entries (%s); sets %s; filter %s; unresolved %s' % (
            k, len(ents), r['sound'], {s: v['source'] for s, v in r['sets'].items()},
            {x: r['filter'][x] for x in ('corrector', 'mhfilter') if r['filter'][x]},
            r.get('unresolved_resources')), flush=True)
    stqr, battle = build_streams(a.out, rep)
    ents = build_stage_arc(stqr, rep) + [(alloc.battle_stqr_path(FOLDER), T_STQR, battle)]
    open(os.path.join(sdir, 'm%02dd.arc' % FOLDER), 'wb').write(arcpack.build(ents))
    print('built m%02dd.arc: %d entries, kobj %s, dropped GU kobj %s, GU collision %s' % (
        FOLDER, len(ents), [r[:3] for r in rep['stage_arc']['kobj']], rep['stage_arc']['dropped_gu_kobj'],
        rep['stage_arc']['dropped_gu_collision']))
    print('stream sequences (id, stream, dB):', rep['streams']['sequences'],
          'GU ids with no 4U sequence:', rep['streams']['gu_sequences_without_4u'])
    mp = os.path.join(a.out, 'nativeNX', 'loc', 'arc', 'stage', 'map_com', 'm%02d.arc' % FOLDER)
    os.makedirs(os.path.dirname(mp), exist_ok=True)
    ents = build_map_com(rep)
    open(mp, 'wb').write(arcpack.build(ents))
    print('built map_com m%02d.arc: %d entries (dropped GU cameras %s)' % (FOLDER, len(ents), rep['map_com_dropped']))
    for row in rep['map_com']: print('  ', *row)
    if rep.get('unresolved_resources'): print('UNRESOLVED resources:', rep['unresolved_resources'])
    os.makedirs(os.path.dirname(REPORT), exist_ok=True)
    json.dump(rep, open(REPORT, 'w'), indent=1, default=str)
    print('report:', os.path.relpath(REPORT, ROOT))


if __name__ == '__main__':
    main()
