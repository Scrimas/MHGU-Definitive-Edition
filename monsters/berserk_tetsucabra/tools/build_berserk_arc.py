"""build_berserk_arc.py : build nativeNX/arc/enemy/em066_01.arc (Berserk Tetsucabra = GU Tetsucabra variant 1, ID 0x142) with its data file
section FILE.

  build_berserk_arc.py      build, verify, then write (paths in monsters/berserk_tetsucabra/):
      romfs/nativeNX/arc/enemy/em066_01.arc
      tools/em066_01_manifest.json         (51 manifest fields, file IDs, sources)
      gen/FILE.sec                         (data file section FILE: manifest + file table, tools/portdata.py)

Layout = GU's own variant arcs (em001_02.arc): the variant's own files under enemy\\em066\\em066_01\\..., the files it shares with variant 0 under
em066_00's paths and file IDs (the Desert Seltas' builder, monsters/desert_seltas/tools/build_seltas_arc.py, is the template; the readings it names
hold here unless written otherwise). GU's class uEm066_00 runs it as variant 1; 4U runs Tetsucabra (em 21) and it (em 91) in one class, uEm022
(with Zamtrios em 22 / Tigerstripe em 92), with species tests; GU's class keeps 15 variant-1 tests, one pattern (notes/plan.md, "Classes").
  own, converted from MH4U em091.arc:
      mod\\em066_01 MOD + MRL        tools/mod4u2gu.py; MRL from GU templates (tools/mrl_build.py)
      mod\\em066_01_NN_BM (+A)       albedo textures (BC3) + GU specular maps made from their alpha; the body's at GU's 1024 with GU Tetsucabra's
                                     detail on its own 4U colours (sharp_body()); its 4U normal map (em091_01_NM_MIRROR) has
                                     no place in GU's templates: left out (a DEVIATION, as Shrouded Nerscylla's skin)
      mod\\em066_01 XFS              GU's parts states for its mesh groups; 4U group 50 (its frenzy look) hidden in GU's base state 0 (HIDDEN_GROUPS)
      mot\\em066_01_N                its 4U motion lists (LMT 67) with GU's finer tracks where GU has the motion (motion_bank), slots it lacks filled
                                     from GU's; banks 0 / 2 / 3 / 4 (4U em091 and GU em066_00 have no bank 1)
      cmd_tbl\\em066_01_cmdtbl       4U em091_cmd (its own table) in GU's language (cmdtbl()): GU's language where the engine needs it (EMC_GU),
                                     4U scripts past GU's count of a group appended, its 4U stage cases on GU's stage numbers (STAGE_CASE: 4U's
                                     Sunken Hollow = GU stage 13, the alias its quest 11141 runs on)
      effects                        tools/efl4u2gu.py effect_set: its EFLs (+ the qe families its MEF names) under their 4U paths, PEL u list 1
                                     from the MEF, list 2 = GU's (the GU class posts its ids: shell and code effects stay GU's), a PSL per motion
                                     list; GU's common effects where its motions are GU's (the user's rule), and there GU's dust instead of its own
                                     4U sand (the rule on environment effects); 4U ground-flag records as world records on its ground
                                     (module/berserk_fx.c); grey rock chunks hidden (hide_grey_models 'chunks', issue #6), 4U's common dust and its
                                     own sand at 1x (DUST_1X, own_sand())
      sound call / waves / bank / request   tools/snd4u2gu.py monster_entries
      dt_tune\\em066_01_dttune       its 4U values (tools/dt_convert.py on GU's file) + GU's retunes of the species where its 4U bytes equal the
                                     species' (dttune())
      hagi\\hagi_s0..s4_em066_01     carves: 4U G body / shiny tables in s4, GU's filler in s0..s3 (tools/hagi_berserk.py)
      area_link / area_eat / map_info / area_select   the Sunken Hollow map's rebuilt Tetsucabra files (maps/sunken_hollow romfs, map_com
                                     m31: GU's em066_00 files + the map-13 records of the Sunken Hollow from 4U em021's stage-2 data). Its 4U
                                     stage data (emd words 14 / 15 / 17) and its routing (em091_cmd) equal Tetsucabra's on stages 2 and 15, and 4U
                                     runs both through one sleep / eat function (uEm022 slot 66 -> 0x75d138: stage 2 sleep 9 eat 8), C. On GU's
                                     Volcanic Hollow (map 12, its 11254) its 4U em091 stage-15 data (tools/routes_native.py,
                                     2026-12-06; until then GU's own Tetsucabra records)
  shared, GU em066_00 (original paths + file IDs): camera, sound triggers (PTS), PEL c, cambodydata, dtbparts, action tune, area_patrol, attack /
      hit / body data (its 4U records equal Tetsucabra's, asserted), dtbase (equal, asserted), the shell families. A normal Tetsucabra meets it in
      4U m10803 (11141), so no file under a GU path may differ from GU's.
Inputs besides the arcs: dump/converted/em091/dt_em091 / dt_em021 (build.py step dt), the built Sunken Hollow package (its m31 route files) and the
4U ROM (core effect arcs, area colours).
"""
import difflib, json, os, re, struct, sys, zlib
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
MON = os.path.dirname(HERE)                         # monsters/berserk_tetsucabra
ROOT = os.path.dirname(os.path.dirname(MON))
sys.path.insert(0, os.path.join(ROOT, 'tools'))     # core converters + paths.py
import paths
sys.path.insert(0, paths.GU_PY)
from romfs import RomFS
import alloc, arcpack, ctr, efl4u2gu, emc, emdata4u, frenzy_arc, lmt, mod as modlib, mod4u2gu, mrl, mrl_anim, mrl_build, portdata, snd4u2gu, tex, xfs

FILES_TABLE = 0x1732A68          # registry index -> manifest (51 x s32 file IDs)
FILEID_TABLE = 0x15A0CE0         # file ID -> (path hash, type hash), 8 B, entry = ID
T = dict(MOD=0x58A15856, MRL=0x2749C8A8, TEX=0x241F5DEB, LMT=0x76820D81, XFS=0x7CD0E77E, EMC=0x3AABBA02)
GU_RS = {a for _, (a, _) in mrl.records(0x22).items() if a and a.startswith('RS')}     # GU's rasterizer states
BS = chr(92)
HIDDEN_GROUPS = (50,)                   # its 4U frenzy look (no GU state names group 50): hidden in GU's base state 0, which GU's slot 132
                                        # 0xf6681c applies every frame before its conditional states 4 / 7 / 9 / 11 / 13 (C)
# 4U's common dust at 1x (Shrouded Nerscylla's DUST_1X: 4U's Intensity 1 baked x2 draws it white-yellow in GU); its own sand too (own_sand(),
# the Desert Seltas' 0.1.4 lesson); its other own effects keep the bake
DUST_1X = tuple('qe006_%03d' % k for k in range(64))
SOLID_FILL = (127, 127, 127, 255)       # colourless 4U solid effect meshes: vertex RGB 127 = 1.0
# Its constant-colour additive materials (CBMaterialConstant: 'XfB_0__m04_sekinetu', the red-hot glow with its 4U animation
# 'Face_Light', and 'XfB_0__m03_Virs') on Capcom's constant template, as the Desert Seltas' (monsters/desert_seltas/tools/
# build_seltas_arc.py ADD_CONST, the maintainer's 0.1.19 fix: on the lit 'add' such a material is lit, its alpha the
# albedo's, and its animation tracks are dropped, so it never goes off): 'add_const' + mrl_anim.CONSTANT_MAP.
ADD_CONST = ('/nativeNX/arc/enemy/em076_00.arc', 'enemy\\em076\\em076_00\\mod\\em076_00', 3)
# Its body (the user's test 2026-11-22: "looks oiled"). 4U keeps the body's gloss mask in its normal map's alpha (em091_01_NM_MIRROR,
# two equal 256-wide halves; its BM alpha is 255 everywhere), so the BM-alpha specular map of the other templates made it fully glossy.
# Its 4U textures share the Tetsucabra's atlas (C: em091 vs em021 normal map r 0.99 per channel, its alpha 0.97; the BM layout the
# same, only recoloured), and Capcom converted that very 4U material (XfB_N__E0__m00_body) for GU's Tetsucabra: em066_00 mat 0
# (normal map, albedo, specular map; no animation block), its HD normal map em066_00_NM_MIRROR and its gloss mask in the BM alpha
# (em066_00_BM+A = that alpha in R, G, B; r 0.62 with 4U em021's normal-map alpha at 256 x 256). So its body is that material with
# its own 4U albedo and GU's two maps of the same 4U data (the rule for what both games share: GU's).
TETSU_BODY = ('/nativeNX/arc/enemy/em066_00.arc', 'enemy\\em066\\em066_00\\mod\\em066_00', 0)
mrl_build.TEMPLATES.setdefault('tetsu_body', TETSU_BODY)
assert mrl_build.TEMPLATES['tetsu_body'] == TETSU_BODY
BODY_MAT = 'XfB_N__E0__m00_body'
GU_BODY_NM = 'enemy\\em066\\em066_00\\mod\\em066_00_NM_MIRROR'
GU_BODY_SPEC = 'enemy\\em066\\em066_00\\mod\\em066_00_BM+A'
mrl_build.TEMPLATES.setdefault('add_const', ADD_CONST)
assert mrl_build.TEMPLATES['add_const'] == ADD_CONST
# ---- AI table. GU's language replaces 4U's where the engine needs it (the Desert Seltas' list, checked by cmdtbl's asserts here; C, 2026-11-10 over
#   every script of em091_cmd: the only ones with 4U-only ops are g0 s1, g0 s9, g20 s0 and g18 s3): g0 s0 (GU's area advance op 0x9e), g0 s1 (patrol:
#   GU ops 0x4e 0x96 0x97, 4U's 0x8a 0x8b), g0 s9 (4U's area move with 4U ops 0x03 0x40 0x49 0x4a; GU's s9 is an attack pick), g0 s7 (GU's area
#   move 0x94 0x95, where GU's root g0 s0 jumps on a move request `3f 00 20 07`; 4U's s7 is empty: without GU's s7 he never changed area, user test
#   2026-12-06, C; the Seltas' g0 s6), g20 s0 (GU 0xa0 0xa1,
#   4U 0x7e), g4 s0 (GU ends it with the native 0/255). GU's extra entries are appended (GU's class picks group-1 scripts by number). 4U scripts
#   past GU's count of a group are appended unless they hold a 4U-only op: 4U's g7 s0 / g16 s0 / g18 s0..s2 come, g18 s3 (4U op 0x8c, GU has no
#   group-18 script for Tetsucabra) is left out (whether GU's class asks for groups 7 / 16 / 18 is open, notes/plan.md). Every other script is its
#   4U body: GU's own retunes of the species do not come, its AI is 4U's.
EMC_LEN_TABLE, EMC_LEN_COUNT = 0x1732c8c, 167
# Op 0x87 is not 4U-only: a target-in-area test in both games (4U 0x953818, C; the Desert Seltas' lesson); the frenzy test is op 0x80, which
# the core frenzy engine answers (module/frenzy.c frenzy_op80), so both blocks stay whole (up to 0.2.0 its op-0x87 blocks kept their else body).
EMC_4U_ONLY = {0x03, 0x05, 0x40, 0x46, 0x49, 0x4a, 0x7e, 0x8a, 0x8b, 0x8c, 0x8d}
# 4U stage -> GU stage in a kept `2a 01 NN` case: Anc. Steppe 1 -> 11, Sunken Hollow 2 -> 13 (the alias stage of its 11141), Frozen Seaway 4 -> 14,
# Arena 11 -> 9, Volcanic Hollow 15 -> 12, Dunes 17 / 18 -> 5; the Primal Forest 3 shares GU's stage 13 with the alias and it has no quest there
# (no case), Heaven's Mount 5 and 13 have none either
STAGE_CASE = {1: 11, 2: 13, 3: 0xFF, 4: 14, 5: 0xFF, 11: 9, 13: 0xFF, 15: 12, 17: 5, 18: 5}
SH_MAP_COM = os.path.join(paths.map_romfs('sunken_hollow'), 'nativeNX', 'loc', 'arc', 'stage', 'map_com', 'm31.arc')
ROUTE_KINDS = {40: 'area_link', 41: 'area_eat', 42: 'map_info', 43: 'area_select'}
# Its Volcanic Hollow (GU map 12, its 11254) records from 4U em091's stage-15 data (tools/routes_native.py, 2026-12-06:
# every area change as in 4U; until then GU's Tetsucabra records); sleep 9 / eat 8 = uEm022 slot 66 0x75d138 on stage 15
# (C, the docstring's function: 0x75d1d4 mov 9, 0x75d234 mov 8)
NATIVE_MAPS = [(15, [9], [8])]                 # [(4U stage, sleep, eat)]

ENTRIES = {
    'berserk_tetsucabra': dict(
        title='Berserk Tetsucabra', em4u='em091', parent='em021', em=91, gu='em066_00', ours='em066_01', num='066',
        banks=(0, 2, 3, 4), mod4u='enemy\\em091\\mod\\em091', mot4u='enemy\\em091\\mot\\em091_%d',
        cmd='enemy\\em091\\data\\em091_cmd', emc_gu={(0, 0), (0, 1), (0, 7), (0, 9), (20, 0), (4, 0)},
        mef='effect\\mef\\em\\em091_0', efl='effect\\efl\\em\\em091\\em091_%03d', efl_dir='effect\\efl\\em\\em091\\',
        sound=dict(name='em091', p4_wave='sound\\se\\em\\em091\\wave\\', p4_bank='sound\\se\\em\\em091\\snd_em091', p4_call='sound\\call\\em\\em021'),
        base_states=(0,),
        # file IDs are given in this order (append only: IDs never move once shipped)
        own_order=[0, 3, 4, 6, 7, 8, 37, 17, 18, 20, 21, 22, 12, 13, 33, 46, 47, 48, 49, 50, 40, 42, 43, 41],
        dt='em091'),
}


def phash(path):
    return zlib.crc32(path.encode('ascii')) ^ 0xFFFFFFFF


def manifest_of(img, index):
    return list(struct.unpack_from('<51i', img, struct.unpack_from('<I', img, FILES_TABLE + 4 * index)[0]))


def fileid_entry(img, fid):
    return struct.unpack_from('<II', img, FILEID_TABLE + 8 * fid)


class E:
    """the entry's paths and allocations"""
    def __init__(s, name):
        s.name, s.c = name, ENTRIES[name]
        c = s.c
        s.alloc = alloc.monster(name)
        s.fid_base, s.fid_last = s.alloc['file_ids']
        s.src4u = os.path.join(ROOT, 'dump/romfs/data/%s.arc' % c['em4u'])
        s.gu_arc = '/nativeNX/arc/enemy/%s.arc' % c['gu']
        s.out_arc = os.path.join(MON, 'romfs/nativeNX/arc/enemy/%s.arc' % c['ours'])
        s.out_json = os.path.join(HERE, '%s_manifest.json' % c['ours'])
        s.P0 = 'enemy\\em%s\\%s\\' % (c['num'], c['gu'])
        s.P = 'enemy\\em%s\\%s\\' % (c['num'], c['ours'])
        s.pel_u = 'effect\\pel\\em\\%su' % c['ours']
        s.pel_gu = 'effect\\pel\\em\\%su' % c['gu']
        s.psl = 'effect\\psl\\enemy\\em%s\\%s\\mot\\%s_%%d' % (c['num'], c['ours'], c['ours'])
        s.dt_dir = os.path.join(ROOT, 'dump/converted', c['dt'])


def textures(e, S, r4, slots, out, gu_tex, sharp=None):
    """the GU texture paths of one 4U material's albedo: BC3 + its '+A' specular map (the BM alpha in R, G, B, alpha 255; 4U specular mask).
    sharp: {4U path: GU-size albedo} (sharp_body) used in place of the 4U picture; its '+A' map stays the 4U alpha's"""
    paths_of = {}
    for slot, v in slots.items():
        if not v: continue
        src = r4['textures'][v - 1][1]
        name = src.split('\\')[-1]
        if src not in gu_tex:
            t = tex.decode(S[(src, T['TEX'])])
            path = e.P + 'mod\\%s_' % e.c['ours'] + name.split(e.c['em4u'] + '_')[-1]
            sp = np.empty_like(t); sp[..., 0] = sp[..., 1] = sp[..., 2] = t[..., 3]; sp[..., 3] = 255
            if sharp and src in sharp:
                t = sharp[src]
            out += [(path, T['TEX'], tex.encode_gu(t, 'bc3')), (path + '+A', T['TEX'], tex.encode_gu(sp, 'bc3'))]
            gu_tex[src] = path
        paths_of[slot] = gu_tex[src]
        if slot == 'tAlbedoMap':
            paths_of['tSpecularMap'] = gu_tex[src] + '+A'
    return paths_of


def gu_body_tex(rom, path):
    """GU's own texture of its Tetsucabra under its GU path (the same bytes; for TETSU_BODY), after checking the shared atlas"""
    gu = {p: d for p, t, d in arcpack.read(rom.read(TETSU_BODY[0]))[1] if t == T['TEX']}
    return gu[path]


GU_BODY_BM = 'enemy\\em066\\em066_00\\mod\\em066_00_BM'
LAYOUT_MIN = 0.9


def sharp_body(rom, t4, notes):
    """its body albedo at GU's size: its own 4U colours with GU Tetsucabra's detail (the porting guide's recolour lesson, tools/recolour_gu.py
    recolour()). Its 4U mesh equals the Tetsucabra's (C, 2026-12-05: same aabb, 0 of 5,365 vertices more than 6 units apart; it only adds
    the red-hot glow meshes 'sekinetu'), so its own converted mesh stays (GU's model has no glow layer), and GU's map has the 4U atlas' layout
    (C: GU em066_00_BM luminance at 256 vs 4U em021_01_BM, r >= LAYOUT_MIN): the 4U colour is read texel for texel (lightly blurred against
    4U's ETC1 block noise, bilinear up to GU's size), no triangle matching needed. GU's alpha is kept, as recolour() does."""
    import recolour_gu
    from PIL import Image
    g = tex.decode(gu_body_tex(rom, GU_BODY_BM))
    S21 = {(p, t): d for p, t, d in arcpack.read(open(os.path.join(ROOT, 'dump/romfs/data/em021.arc'), 'rb').read())[1]}
    t21 = tex.decode(S21[('enemy\\em021\\mod\\em021_01_BM', T['TEX'])])
    gl = np.asarray(Image.fromarray(np.ascontiguousarray(g[..., :3])).convert('L').resize(t21.shape[1::-1], Image.BILINEAR), np.float64)
    r = float(np.corrcoef(gl.ravel(), recolour_gu.luma(t21.astype(np.float64)).ravel())[0, 1])
    assert r >= LAYOUT_MIN, ('GU Tetsucabra\'s albedo is not in the 4U layout', r)
    H, W = g.shape[:2]
    c4 = np.stack([recolour_gu.blur(t4[..., k], 0.5) for k in range(3)], -1)
    v, u = np.meshgrid((np.arange(H) + 0.5) / H, (np.arange(W) + 0.5) / W, indexing='ij')
    colour = recolour_gu.sample(c4, u.ravel(), v.ravel()).reshape(H, W, 3)
    notes.append('body albedo: its 4U colours x GU Tetsucabra\'s detail at %d x %d (layout r %.3f)' % (W, H, r))
    return recolour_gu.recolour(g, colour, W / t4.shape[1])


def check_body_atlas(S):
    """TETSU_BODY's premise (C): its 4U normal map = the Tetsucabra's (r >= 0.98 per colour channel, >= 0.95 in the alpha)"""
    def corr(x, y):
        x = x - x.mean(); y = y - y.mean()
        return float((x * y).sum() / np.sqrt((x * x).sum() * (y * y).sum()))
    a = tex.decode(S[('enemy\\em091\\mod\\em091_01_NM_MIRROR', T['TEX'])]).astype(np.float32)
    S21 = {(p, t): d for p, t, d in arcpack.read(open(os.path.join(ROOT, 'dump/romfs/data/em021.arc'), 'rb').read())[1]}
    b = tex.decode(S21[('enemy\\em021\\mod\\em021_01_NM_MIRROR', T['TEX'])]).astype(np.float32)
    r = [corr(a[..., c], b[..., c]) for c in range(4)]
    assert min(r[:3]) >= 0.98 and r[3] >= 0.95, ('its normal map is not the Tetsucabra\'s', r)
    return r


def model(e, S, rom, gu_tex, notes):
    """the 4U MOD + MRL (+ textures) -> [(path, type, data)], the parsed 4U MOD. Templates (Shrouded Nerscylla's rules): additive -> 'add', 4U
    BSBlendAlpha -> 'blend' with the material's own constants, emissive -> 'unlit', a lit E0 material with a tExtendMap -> 'solid_sphere', alpha-tested
    -> 'solid_at', else 'solid'; a constant-colour additive one (CBMaterialConstant) -> 'add_const' (ADD_CONST); its body -> 'tetsu_body'
    (TETSU_BODY). Every 4U material animation is converted. MRL before MOD, as in GU's arcs. Its 4U normal map: left out (docstring)."""
    src = e.c['mod4u']
    d4, d4m = S[(src, T['MOD'])], S[(src, T['MRL'])]
    m4, r4 = modlib.parse(d4), mrl.read(d4m)
    anims4 = mrl_anim.material_anims(d4m)[1]
    out, tex_paths, tex_index, mats = [], [], {}, []
    normal = set()
    notes.append('body: its 4U normal map = the Tetsucabra\'s (r %s): GU em066_00 mat 0 with GU\'s NM and gloss map' % [round(x, 3) for x in check_body_atlas(S)])
    body = [x for x in r4['mats'] if x['name'] == mrl_build.name_hash(BODY_MAT)]
    assert len(body) == 1, BODY_MAT
    body_bm = r4['textures'][[v for n, _, v in body[0]['params'] if n == 'tAlbedoMap'][0] - 1][1]
    sharp = {body_bm: sharp_body(rom, tex.decode(S[(body_bm, T['TEX'])]), notes)}
    for mname in m4['material_names']:
        mm = [x for x in r4['mats'] if x['name'] == mrl_build.name_hash(mname)]
        assert len(mm) == 1, mname
        mm = mm[0]
        states = [s for s in mm['states'] if s]
        gp = textures(e, S, r4, {n: v for n, _, v in mm['params'] if n == 'tAlbedoMap'}, out, gu_tex, sharp)
        normal |= {r4['textures'][v - 1][1].split('\\')[-1] for n, _, v in mm['params'] if n == 'tNormalMap' and v}
        slots = {}
        for slot, path in gp.items():
            if path not in tex_index:
                tex_paths.append(path); tex_index[path] = len(tex_paths)
            slots[slot] = tex_index[path]
        std = struct.unpack_from('<8f', mm['block'], 0x60)
        emissive = max(std[0:3]) > 0 and max(std[4:7]) == 0
        key = 'blend' if 'BSBlendAlpha' in states else 'add' if 'BSAddAlpha' in states else 'unlit' if emissive else 'solid'
        alpha_test = 'BSSolid' in states and mm['words'][7] & mrl_build.W7_ALPHATEST
        if alpha_test: key = 'solid_at'
        w7 = mm['words'][7]
        extra = dict(mtype=int(re.search(r'_m(\d\d)_', mname).group(1)), bias=(w7 >> 16) & 0xF)
        if alpha_test: extra['alpha_ref'] = (w7 >> 8) & 0xFF
        consts = {}
        ext = [v for n, t, v in mm['params'] if n == 'tExtendMap' and v]
        if mname == BODY_MAT:              # TETSU_BODY above: GU's Tetsucabra body with its own albedo
            key = 'tetsu_body'
            for slot, path in (('tNormalMap', GU_BODY_NM), ('tSpecularMap', GU_BODY_SPEC)):
                if path not in tex_index:
                    out.append((path, T['TEX'], gu_body_tex(rom, path)))
                    tex_paths.append(path); tex_index[path] = len(tex_paths)
                slots[slot] = tex_index[path]
            normal.discard(r4['textures'][[v for n, _, v in mm['params'] if n == 'tNormalMap'][0] - 1][1].split('\\')[-1])
        if key == 'solid' and ext:
            key = 'solid_sphere'
            ext_tex = r4['textures'][ext[0] - 1][1]
            if ext_tex not in gu_tex:
                path = e.P + 'mod\\%s_' % e.c['ours'] + ext_tex.split(e.c['em4u'] + '_')[-1]
                out.append((path, T['TEX'], tex.encode_gu(tex.decode(S[(ext_tex, T['TEX'])]), 'bc3')))
                gu_tex[ext_tex] = path
            if gu_tex[ext_tex] not in tex_index:
                tex_paths.append(gu_tex[ext_tex]); tex_index[gu_tex[ext_tex]] = len(tex_paths)
            slots['tSphereMap'] = tex_index[gu_tex[ext_tex]]
            std_off = [v for n, t, v in mm['params'] if t == 1 and n == 'CBMaterialStd'][0]
            consts = {k: v for k, v in mrl_anim.static_constants(mm['block'][std_off:], 1.0).items()
                      if k in (('$Globals', 'fAlbedoColor'), ('CBMaterial', 'fDiffuseColor'), ('$Globals', 'fEmissionColor'))}
            consts[('$Globals', 'fSpecularColor')] = (0.5, 0.5, 0.5)
        ents4 = anims4.get(mm['name'], [])
        const = key == 'add' and any(n == 'CBMaterialConstant' for n, _, _ in mm['params'])
        if const:
            key = 'add_const'              # Capcom's conversion of 4U's constant-colour overlays (ADD_CONST above)
        if ents4:
            std = [v for n, t, v in mm['params'] if t == 1 and n == 'CBMaterialStd']
            if std:                        # a constant-colour material (CBMaterialConstant) has no Std block to start from
                anim_vars = mrl_anim.animated_targets(ents4)
                consts.update({k: v for k, v in mrl_anim.static_constants(mm['block'][std[0]:], 1.0).items() if k in anim_vars})
            extra['anim'] = mrl_anim.build(mrl_anim.gu_entries(ents4, mrl_build.cb_words(rom, key),
                                                               extra=mrl_anim.CONSTANT_MAP if const else None))
            if const:
                assert all(e['tracks'] for e in mrl_anim.parse(extra['anim'])), (mname, 'a constant animation lost its tracks')
        if key == 'blend':
            std_off = [v for n, t, v in mm['params'] if t == 1 and n == 'CBMaterialStd'][0]
            consts.update(mrl_anim.static_constants(mm['block'][std_off:], 1.0))
            if ents4:
                consts.update(mrl_anim.solid_constants(ents4[0]))
        rs = [s for s in states if s.startswith('RS')]
        rs_gu = [s for s in rs if s in GU_RS]
        mats.append((mname, key, slots, rs_gu[:1], consts, extra))
        notes.append('material %s: template %s, type %d, %s%s%s' % (
            mname, key, extra['mtype'], sorted(p.split('\\')[-1] for p in gp.values()), ', %d 4U animations' % len(ents4) if ents4 else '',
            ', 4U states %s -> %s' % (rs, rs_gu[:1]) if rs != rs_gu[:1] else ''))
    if normal:
        notes.append('model: its 4U normal map(s) %s left out (no place in GU\'s templates, a DEVIATION)' % sorted(normal))
    mod_bytes = mod4u2gu.convert(d4)
    mrl_bytes = mrl_build.build(rom, mats, tex_paths)
    assert [m[0] for m in mats] == modlib.parse(mod_bytes)['material_names'], 'MOD / MRL material lists differ'
    out += [(e.P + 'mod\\' + e.c['ours'], T['MRL'], mrl_bytes), (e.P + 'mod\\' + e.c['ours'], T['MOD'], mod_bytes)]
    return out, m4


def parts_xfs(e, gu_xfs, groups, notes):
    """GU's parts states (rMonsterPartsManager XFS) for the 4U model's mesh groups; HIDDEN_GROUPS (no GU state names them) hidden in the base states"""
    r, states = emdata4u.parse_xfs_states(gu_xfs)
    data, nobj = emdata4u.xfs_states(states)
    assert data == gu_xfs[r:], 'XFS round trip differs: emdata4u.xfs_states no longer matches GU files'
    kept = [[(g, v) for g, v in st if g in groups] for st in states]
    named = {g for st in states for g, _ in st}
    unnamed = sorted(set(groups) - named - set(HIDDEN_GROUPS))
    assert not unnamed, '%s groups without a GU state: %s' % (e.c['em4u'], unnamed)
    assert not set(HIDDEN_GROUPS) & named, 'GU names a hidden group now'
    assert (0, 1) in kept[e.c['base_states'][0]], 'not a base state'
    for k in e.c['base_states']:
        kept[k] += [(g, 0) for g in HIDDEN_GROUPS if g in groups]
    data, nobj = emdata4u.xfs_states(kept)
    head = bytearray(gu_xfs[:r])
    struct.pack_into('<I', head, 8, nobj)
    dropped = sorted(named - set(groups))
    notes.append('parts states: %d (GU layout), groups dropped (not in %s): %s, hidden in base states %s: %s' % (
        len(kept), e.c['em4u'], dropped, list(e.c['base_states']), [g for g in HIDDEN_GROUPS if g in groups]))
    return bytes(head) + data


def skeleton_check(e, gu_mod, our_mod, notes):
    """GU's class and the shared camera / data drive our model: the same bone ids, parents and bind positions (C)"""
    def by_id(m):
        bl = m['bone_list']
        return {b['index']: (bl[b['parent']]['index'] if b['parent'] != 255 else None, b['pos']) for b in bl}
    g, o = by_id(modlib.parse(gu_mod)), by_id(modlib.parse(our_mod))
    assert set(g) == set(o) and all(g[k][0] == o[k][0] for k in g), '%s skeleton differs from GU %s\'s' % (e.c['em4u'], e.c['gu'])
    far = max((max(abs(a - b) for a, b in zip(g[k][1], o[k][1])), k) for k in g)
    notes.append('skeleton: %d bones equal to GU %s\'s; largest bind position difference %.1f (bone %d)' % (len(o), e.c['gu'], *far))


def motion_bank(e, S, gfile, b, notes):
    """the 4U list b, the motions shared with GU's list in GU's form (GU's tracks, the 4U event blocks kept: sound and effect timing, the PSLs come
    from them), with the slots only GU's list has (GU's class may ask for them)"""
    d = S[(e.c['mot4u'] % b, T['LMT'])]
    gu = gfile(4 + b)
    ga, oa = lmt.anims(gu), lmt.anims(d)
    frames = lambda x, o: struct.unpack_from('<I', x, o + 8)[0]
    both = [i for i, o in enumerate(oa) if o and i < len(ga) and ga[i]]
    diff = [i for i in both if frames(d, oa[i]) != frames(gu, ga[i])]
    # a slot whose GU animation has other frames or tracks than the 4U one (GU reworked it) keeps the 4U animation whole
    swap = [(i, i) for i in both if i not in diff and lmt._track_keys(d, oa[i]) == lmt._track_keys(gu, ga[i])]
    size4 = len(d)
    d = lmt.with_tracks(d, gu, swap)
    notes.append('motions bank %d: GU\'s tracks in %d slots, the 4U event blocks kept; 4U\'s kept whole in %s (GU\'s frames differ: %s); %d slots only '
                 'the 4U list has (%s); file %d B -> %d B' % (b, len(swap), sorted(set(both) - {i for i, _ in swap}), diff,
                                                         sum(1 for o in oa if o) - len(both),
                                                         [i for i, o in enumerate(oa) if o and not (i < len(ga) and ga[i])], size4, len(d)))
    fill = [(i, i) for i, o in enumerate(ga) if o and i < len(oa) and not oa[i]]
    past = [i for i, o in enumerate(ga) if o and i >= len(oa)]
    if past:
        notes.append('motions bank %d: GU slots %s lie past the 4U table of %d' % (b, past, len(oa)))
    if not fill: return d
    out = lmt.splice(d, gu, fill)
    notes.append('motions bank %d: the 4U list + GU\'s animations in the slots it lacks %s' % (b, [i for i, _ in fill]))
    return out


def emc_tokens(s, lens):
    out, i = [], 0
    while i < len(s):
        op = s[i]
        if op >= len(lens):
            out.append(s[i:]); break
        v = lens[op]
        n = 1 + v if v < 0x80 else 2 + (v & 0xf) if s[i + 1] == 0 else 2 + (v >> 4) - 7 if s[i + 1] == 1 else 2
        out.append(s[i:i + n]); i += n
    assert b''.join(out) == s, 'EMC script does not tokenize'
    return out


def emc_em_only(s, em, lens, op=0x46):
    out, frames = bytearray(), []
    for t in emc_tokens(s, lens):
        if t[0] == op:
            if t[1] == 0x00: frames.append([False, False])
            elif t[1] == 0x01: frames[-1][0] = t[2] == em and not frames[-1][1]; frames[-1][1] |= frames[-1][0]
            elif t[1] == 0x02: frames[-1][0] = not frames[-1][1]; frames[-1][1] = True
            else: frames.pop()
            continue
        if all(f[0] for f in frames): out += t
    assert not frames, 'unbalanced switch block'
    return bytes(out)


def stage_cases(s, lens):
    """4U `2a 01 NN` stage cases of a kept script -> GU's numbers"""
    out = []
    for t in emc_tokens(s, lens):
        if t[0] == 0x2a and t[1] == 1:
            assert t[2] in STAGE_CASE, ('4U stage case without a GU number', t.hex())
            t = bytes([0x2a, 1, STAGE_CASE[t[2]]])
        out.append(t)
    return b''.join(out)


def cmdtbl(e, d4, gu, img, notes):
    """the 4U table for em in GU's language (see EMC_4U_ONLY's comment) -> EMC bytes"""
    lens = img[EMC_LEN_TABLE:EMC_LEN_TABLE + EMC_LEN_COUNT]
    ver, u4 = emc.parse(d4)
    _, g = emc.parse(gu)
    assert len(u4) == 23 and len(g) == 21 and not u4[21] and not u4[22], 'EMC group layout changed'
    ops = lambda s: {t[0] for t in emc_tokens(s, lens)}
    out, own, same, gu_taken, dropped, left_out = [], [], [], [], [], []
    for gi in range(21):
        scripts = []
        for k in range(len(g[gi])):
            gv = emc_em_only(g[gi][k], 1, lens, 0x92)       # GU's variant-1 body (its else body where GU has no variant-1 case)
            if (gi, k) in e.c['emc_gu'] or k >= len(u4[gi]):
                scripts.append(gv)
                if k < len(u4[gi]): gu_taken.append((gi, k))
                continue
            mine = emc_em_only(u4[gi][k], e.c['em'], lens)
            mine = stage_cases(mine, lens)
            # an op of that list GU's own script holds too is GU's language there
            assert not ops(mine) & EMC_4U_ONLY - ops(gv), ('4U op left', e.name, gi, k, sorted(ops(mine) & EMC_4U_ONLY - ops(gv)))
            if any(t[0] == 0x92 for t in emc_tokens(g[gi][k], lens)):
                (same if mine == gv else own).append((gi, k))
            scripts.append(mine)
        for k in range(len(g[gi]), len(u4[gi])):        # 4U scripts past GU's count: appended, 4U's body
            mine = emc_em_only(u4[gi][k], e.c['em'], lens)
            mine = stage_cases(mine, lens)
            if ops(mine) & EMC_4U_ONLY:                   # GU's engine has no such op and GU's class no script there: left out, the rest of the
                left_out.append((gi, k, sorted(ops(mine) & EMC_4U_ONLY)))   # group stays numbered
                break
            scripts.append(mine)
            dropped.append((gi, k))
        out.append(scripts)
    assert all(len(x) >= len(y) for x, y in zip(out, g)), 'our table must carry every GU entry number'
    # the root's move request (op 0x3f, then `20 NN` = group-0 script NN) must reach GU's move ops 0x94 (setup) and 0x95 (start)
    root = emc_tokens(out[0][0], lens)
    jumps = [root[i + 1][1] for i in range(len(root) - 1) if root[i][:2] == b'\x3f\x00' and root[i + 1][0] == 0x20]
    assert jumps and all({0x94, 0x95} <= ops(out[0][j]) for j in jumps), ('area move selector without ops 0x94 / 0x95', jumps)
    notes.append('AI table: the root\'s move request reaches g0 s%s with ops 0x94 / 0x95 (GU\'s area move)' % jumps)
    notes.append('AI table: 4U %s for em %d; GU\'s variant-1 body in %s; GU extra entries appended (%s); GU\'s op-0x92 scripts whose variant-1 body equals '
                 'the 4U one %s, differs %s; 4U scripts past GU\'s count appended %s; left out (a 4U-only op): %s' % (
                     e.c['cmd'].split('\\')[-1], e.c['em'], sorted(gu_taken), ['g%d s%d..s%d' % (gi, len(u4[gi]), len(g[gi]) - 1) for gi in range(21)
                                                                              if len(g[gi]) > len(u4[gi])], same, own, dropped, left_out))
    return emc.build(out, ver)


def area_soil(notes):
    """RGBA area colour for the effects: the per-channel median of the 4U hunting areas' area_color_soil of its two quest maps, the Sunken Hollow
    (m02, 11141) and the Volcanic Hollow (m15, its 11254 runs on GU's map 12, the same map), areas 1..10 each (Black Gravios' volcano_soil, the Desert Seltas'
    dunes_soil): GU bakes one colour per file, so each map gets the median of both (a DEVIATION)"""
    m19 = os.path.join(ROOT, 'dump/m19_unpacked/m19a03/stage/m19d/m19a03d/sdl/m19a03d-col.4c0db839')
    ref = open(m19, 'rb').read()
    names = re.findall(rb'[ -~]{4,}', ref)
    n, _ = ctr.main_ncch(efl4u2gu.ROM_4U)
    fs = n.romfs_reader()
    cols, per = [], {}
    for m in (2, 15):
        for a in range(1, 11):
            _, ents = arcpack.read(fs.read('/loc/data/m%02da%02d.arc' % (m, a)))
            d = [d for p, t, d in ents if p == 'stage\\m%02dd\\m%02da%02dd\\sdl\\m%02da%02dd-col' % (m, m, a, m, a)][0]
            assert len(d) == len(ref) and re.findall(rb'[ -~]{4,}', d) == names, 'm%02da%02dd-col layout' % (m, a)
            c = [round(255 * x) for x in struct.unpack_from('<4f', d, 0xd0)]
            cols.append(c)
            per.setdefault(m, []).append(c)
    soil = bytes(sorted(c[i] for c in cols)[len(cols) // 2] for i in range(4))
    med = {m: tuple(sorted(c[i] for c in v)[len(v) // 2] for i in range(4)) for m, v in per.items()}
    notes.append('effect area colour: median of the Sunken Hollow and Volcanic Hollow soils %s (each map: %s)' % (tuple(soil), med))
    return soil


def psl_entry(psl, i):
    """(frames, slot mask, ids[32], kinds[32], per-frame bits) of PSL entry i, or None (Monoblos' psl_entry)"""
    o = struct.unpack_from('<I', psl, 8 + 4 * i)[0] if i < struct.unpack_from('<H', psl, 6)[0] else 0
    if not o: return None
    frames, _, _, _, da, _ = struct.unpack_from('<IHBBII', psl, o)
    mask = struct.unpack_from('<I', psl, da)[0]
    ids = list(struct.unpack_from('<32H', psl, da + 4))
    kinds = list(struct.unpack_from('<32I', psl, da + 68))
    nr, ra = struct.unpack_from('<II', psl, da + 0x144)
    per = [b for k in range(nr) for b, f in [struct.unpack_from('<II', psl, ra + 8 * k)] for _ in range(f)]
    return frames, mask, ids, kinds, per


def psl_put(out, i, frames, mask, ids, kinds, per):
    """entry i of the PSL bytearray out -> a new data block appended at the end (Monoblos' psl_put)"""
    assert len(per) == frames - 1, ('PSL runs', i)
    o = struct.unpack_from('<I', out, 8 + 4 * i)[0]
    runs = []
    for b in per:
        if runs and runs[-1][0] == b: runs[-1][1] += 1
        else: runs.append([b, 1])
    while len(out) % 16: out.append(0)
    data_at = len(out)
    out += struct.pack('<I32H32I32I', mask, *ids, *kinds, *([0] * 32))
    out += struct.pack('<II', len(runs), data_at + 0x144 + 8)
    out += b''.join(struct.pack('<II', b, f) for b, f in runs)
    if o:
        struct.pack_into('<II', out, o + 8, data_at, 0)
    else:
        while len(out) % 16: out.append(0)
        struct.pack_into('<I', out, 8 + 4 * i, len(out))
        out += struct.pack('<IHBBII', frames, 0, 32, 0, data_at, 0)


def pel_names(pel, li):
    """record id -> EFL file name of a PEL list"""
    n, body = efl4u2gu.pel_lists(pel)[li]
    out, i = {}, 0
    for _ in range(n):
        L = body[i]
        out[struct.unpack_from('<H', body, i + 3 + L + 0x30)[0]] = body[i + 1:i + 1 + L].decode('ascii').split('\\')[-1]
        i += 1 + L + 2 + 160
    return out


def gu_common_effects(e, psl, gu_psl, her_u, gu_c, bank, ground, notes):
    """the user's rule (2026-11-06): where an animation is the same as GU's, GU's effects, as with the roar. Its banks and GU's have equal frames in
    the shared slots it takes GU's tracks for (motion_bank). GU's common effects (PEL c, kind 3, its cm* files: air, dust, spray) go into its entry
    and replace its 4U common effects (kind 4, qe*: 4U's dust) there; its own em091_* effects stay, but for its sand on the ground (MEF ground flag,
    ids `ground`) where GU's motion has its own dust (cm202_*): the user's rule on environment effects. Where GU's motion has no common effect, its
    own stay as they are. GU's commons of other grounds: a forest debris (cm200_067, Shrouded Nerscylla's lesson) is refused"""
    out = bytearray(psl)
    done, sand, skipped = 0, {}, []
    for i in range(min(struct.unpack_from('<H', gu_psl, 6)[0], struct.unpack_from('<H', psl, 6)[0])):
        g = psl_entry(gu_psl, i)
        if not g: continue
        gf, gmask, gids, gkinds, gper = g
        add = [k for k in range(32) if gmask >> k & 1 and gkinds[k] == 3 and gu_c.get(gids[k], '').startswith('cm')]
        assert not [k for k in add if gu_c[gids[k]] == 'cm200_067'], 'GU\'s forest debris in a motion'
        if not add: continue
        en = psl_entry(out, i)
        f, mask, ids, kinds, per = en if en else (gf, 0, [0] * 32, [0] * 32, [0] * (gf - 1))
        if f != gf:                                  # its own 4U animation (other frames than GU's): its own effects stay
            skipped.append('%x' % ((bank << 8) | i))
            continue
        gu_dust = any(gu_c[gids[k]].startswith('cm202_') for k in add)
        own = e.c['em4u']
        for k in range(32):
            if not (mask >> k & 1 and kinds[k] == 4): continue
            if her_u.get(ids[k], own).startswith(own) and not (gu_dust and ids[k] in ground): continue
            if her_u.get(ids[k], own).startswith(own): sand.setdefault(i, []).append(ids[k])
            mask &= ~(1 << k)
            ids[k], kinds[k] = 0, 0
            per = [b & ~(1 << k) for b in per]
        for a in add:
            k = next(k for k in range(32) if not mask >> k & 1)
            ids[k], kinds[k] = gids[a], gkinds[a]
            mask |= 1 << k
            per = [b | ((gper[x] >> a & 1) << k) for x, b in enumerate(per)]
        psl_put(out, i, f, mask, ids, kinds, per)
        done += 1
    notes.append('effects bank %d: GU\'s common effects in %d motions; its own 4U sand left out for GU\'s dust in %s; its own 4U animations (frames '
                 'differ) keep their effects: %s' % (bank, done, {'%x' % ((bank << 8) | i): v for i, v in sorted(sand.items())}, skipped))
    return bytes(out)


def psl_ids(psl):
    """{(kind, id): [slots]} of a PSL"""
    out = {}
    for i in range(struct.unpack_from('<H', psl, 6)[0]):
        en = psl_entry(psl, i)
        if not en: continue
        for k in range(32):
            if en[1] >> k & 1: out.setdefault((en[3][k], en[2][k]), []).append(i)
    return out


def ground_rows(e):
    """the k_ground table of module/berserk_fx.c: (id, joint, offset x, offset z)"""
    src = open(os.path.join(MON, 'module', 'berserk_fx.c'), encoding='utf-8').read()
    tag = 'k_ground_%s[] = {' % e.c['ours']
    body = src[src.index(tag):]
    return [tuple(int(x) for x in m) for m in re.findall(r'\{\s*(\d+),\s*(-?\d+),\s*(-?\d+),\s*(-?\d+)\s*\}', body[:body.index('};')])]


def pel_ground_records(e, pel, S, notes):
    """its 4U effects on the ground (Tidal Najarala's way: 4U 0x391b50 copies the MEF flags into the effect; ground flag bit 1: x, z = the joint + the
    record offset, y = the ground): GU's records have no such tail, so these become world records and module/berserk_fx.c (hook on the PSL post) names
    the point and the ground set. Slot mode 1: 4U ends the effect when the event range ends; in GU that is end mode 1 (+0x3a)"""
    mef = efl4u2gu.mef_records(S[(e.c['mef'], efl4u2gu.T['MEF'])])
    ground = [r for r in mef if r['flags'] & efl4u2gu.MEF_GROUND]
    assert all(r['pos'][1] == 0.0 and r['pos'][0] == round(r['pos'][0]) and r['pos'][2] == round(r['pos'][2]) for r in ground), 'a ground record the table cannot hold'
    want = [(r['id'], r['joint'], round(r['pos'][0]), round(r['pos'][2])) for r in ground]
    assert ground_rows(e) == want, ('k_ground_%s (module/berserk_fx.c) differs from the MEF records' % e.c['ours'], want)
    by = {r['id']: r for r in mef}
    lists = efl4u2gu.pel_lists(pel)
    n, body = lists[1]
    out, i, placed, ends = bytearray(), 0, set(), 0
    for _ in range(n):
        L = body[i]
        path, two, st = body[i + 1:i + 1 + L], body[i + 1 + L:i + 3 + L], bytearray(body[i + 3 + L:i + 3 + L + 160])
        i += 3 + L + 160
        r = by.get(struct.unpack_from('<H', st, 0x30)[0])
        if r and r in ground:
            msk = bytes(st[0x48:0x4c])
            st[0x34:160] = efl4u2gu.PEL_TAIL_WORLD
            st[0x48:0x4c] = msk
            for o, v in efl4u2gu.PEL_COLOUR_OFF: st[o] = v
            placed.add(r['id'])
        if r and r['slot'] == 1:
            st[0x3a] = 1
            ends += 1
        out += bytes([len(path)]) + path + two + bytes(st)
    assert i == len(body), 'PEL list 1'
    assert placed == {r['id'] for r in ground}, 'a ground record has no PEL record'
    notes.append('effects: %d records on the ground %s (world posts, module/berserk_fx.c), %d records end with their event range' % (len(placed), sorted(placed), ends))
    res = pel[:8]
    for k, (cnt, b) in enumerate(lists):
        res += struct.pack('<I', cnt) + (bytes(out) if k == 1 else b)
    return res


def own_sand(e, S, groups):
    """its own 4U EFLs that MEF ground-flag records name: its sand / dust on the ground, drawn at 1x like 4U's common dust (DUST_1X): 4U's
    Intensity 1 baked x2 into the soil-multiplied grey reads bright yellow-white in GU (the Desert Seltas' lesson, the user 2026-11-09)"""
    mef = efl4u2gu.mef_records(S[(e.c['mef'], efl4u2gu.T['MEF'])])
    return tuple(sorted({(groups[r['grp']] % r['file']).split(BS)[-1] for r in mef if r['flags'] & efl4u2gu.MEF_GROUND and r['grp'] == e.c['em']}))


# Its code-posted effects (PEL list 2 after GU em066_00u's records: efl4u2gu effect_set extra2), from the 4U requests
# (C): 9100 = its hot shield rock, 4U 0x7591b4 for em 91: uEffect002 51 (table 0xfd0b94: group 67 element 5 =
# em091_005) at joint 131, offset (0, -230, 140), scale 1.0, mask -1, following the joint (module/berserk_rock.c
# ROCK_EFX); 9101 = its hit blast, 4U uShell003 196 (module/berserk_blast.c BLAST_EFX, the table entry in its
# docstring), placed once at the blast's point.
CODE_FX = [('effect\\efl\\em\\em091\\em091_005', dict(id=9100, joint=131, k=-1, pos=(0.0, -230.0, 140.0), rot=(0.0, 0.0, 0.0),
                                                     scl=(1.0, 1.0, 1.0), follow=True)),
           # 9102 / 9103: its thrown rocks' 4U effects (ROCK_FAMILY below names them; these records only bring the EFLs in)
           ('effect\\efl\\em\\em091\\em091_016', dict(id=9102, joint=-1, k=-1, pos=(0.0, 0.0, 0.0), rot=(0.0, 0.0, 0.0),
                                                     scl=(1.0, 1.0, 1.0), follow=True)),
           ('effect\\efl\\em\\em091\\em091_017', dict(id=9103, joint=-1, k=-1, pos=(0.0, 0.0, 0.0), rot=(0.0, 0.0, 0.0),
                                                     scl=(1.0, 1.0, 1.0), follow=False)),
           # 9101: its hit blast's look, 4U uShell003 196: table 0x101dfcc[196] = (group 1, element 126) = qe011_000,
           # mask 1, scale 0x1021a08[196] = 1.0; posted on the blast shell (module/berserk_blast.c BLAST_EFX), placed once
           ('effect\\efl\\qe\\qe011\\qe011_000', dict(id=9101, joint=-1, k=0, pos=(0.0, 0.0, 0.0), rot=(0.0, 0.0, 0.0),
                                                     scl=(1.0, 1.0, 1.0), follow=False))]
# Its charged boulders (module/berserk_boulder.c, C there): 4U uShell033 kinds 2..5 post group 67 (= its em091 EFLs)
# ids 10 (kinds 2 / 4) / 11 (3 / 5) on the shell with masks 1 (set-up), 2 (kinds 2 / 3) / 4 (4 / 5) (the first timer)
# and 8 (kinds 2 / 3 rolling, offset 0xc80298.. (0, 253.5, -166.5) / (0, 125, -35)); 20 / 21 mask -1 once at a point
# (kinds 2 / 3 at the end); uShell013 27 / 28 its resource (67, 26 / 27) on the shell; uShell003 197 / 198 post no
# effect (0x101dfcc[197 / 198] = 0xffff, C; until 0.3.6 a qe011_000 record at 0.5 stood here for 198, not 4U's).
# The mask bit b is the record's k (efl4u2gu: mask = 1 << k).
def _boulder_fx():
    out = []
    for f, base, roll in (('010', 9104, (0.0, 253.5, -166.5)), ('011', 9108, (0.0, 125.0, -35.0))):
        for k in range(4):
            out.append(('effect\\efl\\em\\em091\\em091_' + f, dict(id=base + k, joint=-1, k=k, pos=roll if k == 3 else (0.0, 0.0, 0.0),
                                                             rot=(0.0, 0.0, 0.0), scl=(1.0, 1.0, 1.0), follow=True)))
    # 20 / 21 are posted once at a point with no target (the rolling boulder's end): the world tail (PEL_TAIL_WORLD), posted
    # through the core's efx_world (module/efx.h). Until 0.3.3 they had the placed tail and went through 0x6ff74, which
    # attaches a post without a target to the monster's model: the user's test 2026-12-06 saw the burst at its body, not
    # at the rock (the Stygian Zinogre test-5 lesson, efl4u2gu PEL_TAIL_WORLD).
    for f, rid, follow, world in (('020', 9112, False, True), ('021', 9113, False, True), ('026', 9114, True, False),
                                  ('027', 9115, True, False)):
        out.append(('effect\\efl\\em\\em091\\em091_' + f, dict(id=rid, joint=-1, k=-1, pos=(0.0, 0.0, 0.0), rot=(0.0, 0.0, 0.0),
                                                         scl=(1.0, 1.0, 1.0), follow=follow, world=world)))
    # 9117 / 9118: its rock blast 1/85 (module/berserk_rock.c act_1_85, C): 4U 0x74a70c step 0 posts 0xc08628 group 67 element 6
    # = em091_006 once at its position, turned by its angles and scaled by its model scale (the request carries both), mask 1
    # below tusk count 3 (k 0), else 2 (k 1); the world tail, as 20 / 21
    # 9119 / 9120: its thrown rock lying on the ground (module/berserk_boulder.c kind 6, C): 4U uShell033 0xc7f994 posts group 67
    # element 28 = em091_028 on the shell, offset (0, 50, 0), mask -1; the flying rock's burst and the lying rock's end post
    # (67, 17) = em091_017 once at a point (module/berserk_throw.c, 0xc8030c): the world tail, as 20 / 21
    out.append(('effect\\efl\\em\\em091\\em091_028', dict(id=9119, joint=-1, k=-1, pos=(0.0, 50.0, 0.0), rot=(0.0, 0.0, 0.0),
                                                     scl=(1.0, 1.0, 1.0), follow=True)))
    out.append(('effect\\efl\\em\\em091\\em091_017', dict(id=9120, joint=-1, k=-1, pos=(0.0, 0.0, 0.0), rot=(0.0, 0.0, 0.0),
                                                     scl=(1.0, 1.0, 1.0), follow=False, world=True)))
    for rid, k in ((9117, 0), (9118, 1)):
        out.append(('effect\\efl\\em\\em091\\em091_006', dict(id=rid, joint=-1, k=k, pos=(0.0, 0.0, 0.0), rot=(0.0, 0.0, 0.0),
                                                         scl=(1.0, 1.0, 1.0), follow=False, world=True)))
    return out


CODE_FX += _boulder_fx()

# Its thrown rocks (C): 4U 0x74b0dc posts uShell001 kinds 98 / 99 where the Tetsucabra posts 61 / 62; their record is
# the Tetsucabra's (55, the same damage) and only the effects differ: flight em091_016, wall em091_017 (mask -1), no
# ground effect (tables 0x1017980 / 0x1018140 / 0x1017d60, tools via monsters/desert_seltas/tools/shots_seltas.py fx).
# GU's throw 0xf61a1c posts the unit's shell id this+0xcac8 = 0x11a (0xf5ae60: variant 4 takes 0x11e) = shell00 (file
# 0x8a6d), 12 kinds whose effect files name em066_00u list-2 ids at +413 (20 / 21 = cm202_200) and +437 / +461 / +485
# (22..25 = cm202_250): GU's common dust, no own rock effect. Its rock is its special attack (the user's rule: 4U's
# effects there), so its copy = GU's def on its own PEL (em066_01c) whose ids 20 / 21 are em091_016 (the flight slot)
# and 22..25 em091_017 (the hit slots: 4U's rocks explode where they land, the user's video 13:58; S that every GU hit
# slot is a landing), GU's hit data kept. module/berserk_shots.c swaps the copy in for its throws (file ID ROCK_FID).
ROCK_FAMILY = dict(id=0x11a, gu='shell\\em\\em066_00_shell00\\em066_00_00', ours='shell\\em\\em066_01_shell00\\em066_01_00',
                   gu_pel='effect\\pel\\em\\em066_00u', pel='effect\\pel\\em\\em066_01c',
                   records={20: 'em091_016', 21: 'em091_016', 22: 'em091_017', 23: 'em091_017', 24: 'em091_017',
                            25: 'em091_017'})
ROCK_FID = 0x10ed8             # module/berserk_shots.c FID_BT_ROCK: the first file ID after its 24 own manifest files
                               # (file_ids 0x10ec0.. since core 4.0.1; 0x10a98 before, never shipped)


# Its shell family (C; module/berserk_shell.h BT_HDS_*, berserk_blast.c, berserk_boulder.c): its blasts (4U uShell003
# 196: the hot rock's hits, 197 / 198: the rolling boulder's end), its charged boulders (4U uShell033 kinds 2..5:
# records 0x102e7d0 + 40 * 0x102e9b0[kind] = 8 / 10 / 4 / 5, volumes 0x102e79c) and their explosion (4U uShell013
# 27 / 28: records 0x102a3a8 - 800 + 40 * 0x102a3a8[sub] = 16 / 17, volumes 0x102a3a8 - 860; 0xc646c8 holds 0x102a3a8).
# GU has none of these classes: one family copy of GU's Tetsucabra boulder family shell16 (21 files: def, 4 x ef / snd /
# hit / sh params, HDS, HTS, 2 bodydata) under em066_01_shell16, its HDS = these records in BLAST_ENTRIES order (the
# module's enum, asserted),
# converted as Dalamadur's shell_hds (build_dalamadur_arc.py: +0x12 low bits kept, level to +0x2c, +0x28 1.0, +0x19
# the HTS group, +0x1c 6 where 4U's value is none of GU's 6..10 / 254), one HTS group per entry with its 4U volume
# records (48 B: 4U's 40 + 8 zero, +0x0a GU's 0x0848). Def file ID BLAST_FID (module/berserk_shell.h BT_SHELL_FID).
# Its bodydata 00 / 01 (C): the rolling boulder's hurt volume. 4U uShell033 sets it up at the charge with 0xbdc1f8(this
# + 0x200, 0x102e780[kind], 2, this, 0) (kinds 2 / 4: 0x102e674, 3 / 5: 0x102e6cc: 44-B BDD records, sphere bone 255
# r 350 / 200, off1 (0, 0, -100) / (0, 0, -50)); GU's twin 0x169b08 is called by the uShell base 0x4a2240(this, i, flag)
# with the def's bodydata i (0x48aab0: def + 0xc4 + 4 i), as GU's shell16 does (0x409084); a GU BDD is the 4U record
# unchanged (tools/emdata4u.py bodydata). So the family is shell16's (its def names two bodydata) with 4U's records.
BLAST_SRC = 'shell\\em\\em066_00_shell16\\em066_00_16'
BLAST_DST = 'shell\\em\\em066_01_shell16\\em066_01_16'
U033_BDD = [0x102e674, 0x102e6cc, 0x102e724]   # bodydata 00 / 01 (module/berserk_boulder.c: kinds 2 / 4 -> 0, 3 / 5 -> 1)
# and 02 (from 0.3.6): kind 6, its thrown rock lying on the ground (4U 0xc80084: 0xbdc1f8(+0x200, 0x102e780[6] = 0x102e724,
# ..): sphere bone 255 r 200, no offset, C). GU's def has eight bodydata slots (an XFS array of 8 rBodyData references,
# shell16 fills 0 / 1 and leaves 2..7 "null"): slot 2 is filled with a new file (BDD_NEW) copied from 01 with this
# record, and the XFS root object's size field grows by the bytes added (C: em066_00_16, root at 0x374, size to the file end)
T_BDD = 0x1ac7b52d
BLAST_FID = 0x10ed9
U003_REC, U003_VOL = 0x101f230, 0x101efbc
U033_REC, U033_VOL, U033_IDX = 0x102e7d0, 0x102e79c, 0x102e9b0
U013_IDX = 0x102a3a8
U001_REC, U001_VOL = 0x1019f30, 0x1019e50
U005_REC, U005_VOL = 0x1025bc8, 0x1025b58     # 4U uShell005 records / volumes (0x1025b58 + 112 = the records)   # 4U uShell001 records / volumes (its thrown rock: record 55, module/berserk_throw.c)
BLAST_ENTRIES = [('BT_HDS_003_196', U003_REC, U003_VOL, 196), ('BT_HDS_003_197', U003_REC, U003_VOL, 197),
                 ('BT_HDS_003_198', U003_REC, U003_VOL, 198),
                 ('BT_HDS_033_2', U033_REC, U033_VOL, ('033', 2)), ('BT_HDS_033_3', U033_REC, U033_VOL, ('033', 3)),
                 ('BT_HDS_033_4', U033_REC, U033_VOL, ('033', 4)), ('BT_HDS_033_5', U033_REC, U033_VOL, ('033', 5)),
                 ('BT_HDS_013_27', U013_IDX - 800, U013_IDX - 860, ('013', 27)),
                 ('BT_HDS_013_28', U013_IDX - 800, U013_IDX - 860, ('013', 28)),
                 ('BT_HDS_001_55', U001_REC, U001_VOL, 55), ('BT_HDS_003_254', U003_REC, U003_VOL, 254),
                 ('BT_HDS_005_5', U005_REC, U005_VOL, 5)]
# BT_HDS_005_5 (its slam's tremor, module/berserk_blast.c): 4U uShell005 record 5 (C: window 0 + 10, power 0, type 18, sphere r 600).
# GU converted the same record itself (shell01 hitdata entry 0, its landing tremor): bytes +0x0e = 4 and +0x1c = 9 are GU's
# (the converter's guesses would be 0 / 6), every other byte of the first 0x24 equal to 4U's (asserted in blast_family)
U005_GU_HDS = 'shell\\em\\em066_00_shell01\\em066_00_01_hitdata'
T_HDS, T_HTS = 0x4EB68CEE, 0x5653C1B0


def def_bodydata2(d):
    """the def with its bodydata slot 2 named (BLAST_DST + '_02_bodydata'): slots are XFS references `02 class NUL path
    NUL`, an empty one `02 'null' NUL NUL`; the root object (u16 class 1, u16 0, u32 size to the file end) grows"""
    p1 = b'\x02rBodyData\x00' + (BLAST_DST + '_01_bodydata').encode('ascii') + b'\x00'
    null = b'\x02null\x00\x00'
    i = d.find(p1)
    assert d.count(p1) == 1 and d[i + len(p1):i + len(p1) + len(null)] == null, 'bodydata slot 2 is not empty'
    root = [r for r in range(16, 0x400) if struct.unpack_from('<HHI', d, r) == (1, 0, len(d) - r - 4)]
    assert len(root) == 1, root
    new = b'\x02rBodyData\x00' + (BLAST_DST + '_02_bodydata').encode('ascii') + b'\x00'
    j = i + len(p1)
    d = bytearray(d[:j] + new + d[j + len(null):])
    struct.pack_into('<I', d, root[0] + 4, len(d) - root[0] - 4)
    return bytes(d)


def blast_family(G, notes):
    """[(path, type, data)] of its shell family (shell16 copy with BLAST_ENTRIES, their volumes and 4U's two hurt volumes),
    the def last"""
    sys.path.insert(0, os.path.join(ROOT, 'monsters', 'desert_seltas', 'tools'))
    import shots_seltas
    mem, base = shots_seltas.MEM4, shots_seltas.BASE4
    w = lambda a: struct.unpack_from('<I', mem, a - base)[0]
    hdr = open(os.path.join(MON, 'module', 'berserk_shell.h'), encoding='utf-8').read()
    names = re.findall(r'(BT_HDS_\w+)', re.search(r'enum \{(.*?)BT_HDS_N', hdr, re.S).group(1))
    assert names == [e[0] for e in BLAST_ENTRIES], ('module/berserk_shell.h BT_HDS_* order differs', names)
    assert w(0xc646c8) == U013_IDX, hex(w(0xc646c8))
    assert [w(0x102e780 + 4 * k) for k in (2, 3, 4, 5, 6)] == U033_BDD[:2] * 2 + U033_BDD[2:], 'kind records'
    recs, vols, desc = [], [], []
    for name, rt, vt, idx in BLAST_ENTRIES:
        if isinstance(idx, tuple):
            idx = w((U033_IDX if idx[0] == '033' else U013_IDX) + 4 * idx[1])
        r4 = mem[rt + 40 * idx - base:rt + 40 * idx + 40 - base]
        assert not any(r4[0x24:0x28]), (name, r4.hex())
        vp, vr = w(vt + 4 * r4[0x19]), []
        while struct.unpack_from('<H', mem, vp - base)[0] != 0xFFFF:
            v4 = mem[vp - base:vp + 40 - base]
            assert not any(v4[0x0a:0x0c]), (name, v4.hex())
            vr.append(v4)
            vp += 40
        assert vr, name
        recs.append(r4)
        vols.append(vr)
        desc.append('%s record %d (power %d, window %d + %d, %s)' % (
            name[7:], idx, r4[4], *struct.unpack_from('<hh', r4, 0),
            '/'.join('bone %d r %g' % (struct.unpack_from('<H', v, 0)[0], struct.unpack_from('<f', v, 0x0c)[0]) for v in vr)))
    assert struct.unpack_from('<hh', recs[0], 0) == (0, 12) and recs[0][0x19] == 135, recs[0].hex()   # 196 as read before
    src = sorted((p, t) for (p, t) in G if p.startswith(BLAST_SRC))
    out, n, bdd = [], 0, 0
    for p, t in src:
        d = G[(p, t)]
        np_ = BLAST_DST + p[len(BLAST_SRC):]
        if t == shots_seltas.T_DEF:
            n = d.count(BLAST_SRC.encode('ascii'))
            d = d.replace(BLAST_SRC.encode('ascii'), BLAST_DST.encode('ascii'))
            assert n == len(src) - 1 and b'em066_00_shell16' not in d, (n, len(src))
            d = def_bodydata2(d)
        elif t == T_BDD:
            i = int(p[len(BLAST_SRC):].split('_')[1])       # _00_bodydata / _01_bodydata
            assert d[:4] == b'BDD\0' and struct.unpack_from('<I', d, 8)[0] == 1 and len(d) == 16 + 88, d[:16].hex()
            r4 = mem[U033_BDD[i] - base:U033_BDD[i] + 44 - base]
            assert struct.unpack_from('<HHH', r4, 0) == (255, 0, 0), r4.hex()       # one sphere on bone 255
            d = d[:16] + r4 + d[16 + 44:]                                         # GU's terminator kept
            bdd += 1
            if i == 1:                                                             # bodydata 02: the same file, kind 6's record
                r6 = mem[U033_BDD[2] - base:U033_BDD[2] + 44 - base]
                assert struct.unpack_from('<HHH', r6, 0) == (255, 0, 0) and not any(r6[20:44]), r6.hex()   # no offset
                out.append((np_.replace('_01_bodydata', '_02_bodydata'), t, d[:16] + r6 + d[16 + 44:]))
                bdd += 1
                desc.append('bodydata 02 = 4U %s (sphere r %g)' % (hex(U033_BDD[2]), struct.unpack_from('<f', r6, 16)[0]))
            desc.append('bodydata %02d = 4U %s (sphere r %g)' % (i, hex(U033_BDD[i]), struct.unpack_from('<f', r4, 16)[0]))
        elif t == T_HDS:
            k = struct.unpack_from('<I', d, 8)[0]
            assert d[:4] == b'HDS\0' and len(d) == 16 + 56 * k, (k, len(d))
            body = b''
            for g, r4 in enumerate(recs):
                r = bytearray(56)
                r[0:0x24] = r4[0:0x24]
                r[0x12] = r4[0x12] & 3
                r[0x1c] = r4[0x1c] if r4[0x1c] in set(range(6, 11)) | {254} else 6
                struct.pack_into('<f', r, 0x28, 1.0)
                r[0x2c] = r4[0x12] >> 2
                r[0x19] = g
                if BLAST_ENTRIES[g][0] == 'BT_HDS_005_5':
                    gu = G[(U005_GU_HDS, T_HDS)][16:16 + 56]
                    diff = [k for k in range(0x24) if gu[k] != r4[k] and k not in (0x0e, 0x19, 0x1c)]
                    assert not diff, ('GU shell01 HDS 0 is not 4U uShell005 record 5', diff)
                    r[0x0e], r[0x1c] = gu[0x0e], gu[0x1c]
                body += bytes(r)
            d = d[:8] + struct.pack('<II', len(recs), struct.unpack_from('<I', d, 12)[0]) + body
        elif t == T_HTS:
            # header 16 B (+8 = group count), then {count, offset} per group (build_dalamadur_arc.py shell_hts)
            g0, o0 = struct.unpack_from('<II', d, 16)
            assert d[:4] == b'HTS\0' and struct.unpack_from('<I', d, 8)[0] >= 1 and g0 >= 1, d[:0x18].hex()
            rec0 = d[o0:o0 + 48]
            assert rec0[0x0a:0x0c] == bytes.fromhex('4808'), rec0.hex()
            head = bytearray(d[:16])
            struct.pack_into('<I', head, 8, len(vols))
            off, table, data = 16 + 8 * len(vols), b'', b''
            for vr in vols:
                table += struct.pack('<II', len(vr), off + len(data))
                for v4 in vr:
                    r = bytearray(48)
                    r[0:40] = v4
                    r[0x0a:0x0c] = rec0[0x0a:0x0c]
                    data += bytes(r)
            d = bytes(head) + table + data
        out.append((np_, t, d))
    assert len(out) == 22 and bdd == 3 and sum(t == shots_seltas.T_DEF for _, t, _ in out) == 1, (len(out), bdd)
    out.sort(key=lambda x: x[1] == shots_seltas.T_DEF)       # the def after every file it names
    notes.append('its shell family %s: %d files from %s; HDS / HTS: %s' % (BLAST_DST, len(out), BLAST_SRC, '; '.join(desc)))
    return out


# Its mud ball's splash (from 0.3.6, C): 4U uShell012 kind 44 (7/33 / 34 / 54 / 55) posts uShell003 173 where it lands
# (record 173 = 73: window 10 + 10, power 10, volume 55 = sphere bone 255 r 300). GU's ball (shell 0x11c, the same logic)
# posts its child shell 0x11b kind 0 = shell01 HDS 2 (4U record 73, bytes equal) with HTS group 2 = r 250: GU's retune.
# Its copy: GU's shell01 def renamed onto its own hitsize (the path has the same length) whose group 2 is 4U's r 300;
# everything else (effects, sounds, the landings' groups 0 / 1 / 3) is GU's. module/berserk_shots.c swaps 0x11b to it.
SPLASH = dict(id=0x11b, gu='shell~em~em066_00_shell01~em066_00_01'.replace('~', BS),
              ours='shell~em~em066_01_shell01~em066_01_01'.replace('~', BS))
ATK_FID = 0x10edb              # module/berserk.c BT_ATK_FIRST's file: the first file ID after SPLASH_FID
ATK_PATH = 'enemy\\hit_data\\em066_01_attackdata'
ATK_41_42 = (57, 58)           # module/berserk.c BT_ATK_41 / BT_ATK_42: where 4U's records 41 / 42 go in its own attack data


def attack_data(gu, notes):
    """its own attack data: GU em066_00's 57 records (GU's retunes of the species kept: records 5, 20..23 differ from 4U only
    in one or two bytes, the project's rule) + 4U's records 41 / 42 appended as 57 / 58. 4U 1/26 (0x74c10c, motion 0x31a)
    arms 41 / 42 for em 21 / 91 (power 10 / 20, frames 0..16 of the record, hitsize group 16); GU's 1/26 (0xf5ce18..0xf5cea8)
    arms GU's 41 / 42, which are other records (power 50; every byte but the group differs). Hitsize group 16 is equal in both
    files (C, the build asserts it). module/berserk.c berserk_atk turns 41 / 42 into 57 / 58 in its 1/26 only."""
    u4 = emdata4u.attackdata(emdata4u.load_4u('em091')['etd'])
    rec = lambda b: [b[16 + 32 * i:48 + 32 * i] for i in range(struct.unpack_from('<I', b, 8)[0])]
    U, Gr = rec(u4), rec(gu)
    assert len(U) == len(Gr) == ATK_41_42[0] and len(gu) == 16 + 32 * len(Gr), 'GU / 4U attack data no longer 57 records'
    retuned = [i for i in range(len(U)) if any(U[i][k] != Gr[i][k] for k in range(32) if k != 28)]
    assert retuned == [5, 20, 21, 22, 23, 41, 42], ('the 4U / GU attack records that differ changed', retuned)
    assert U[41][25] == U[42][25] == 16, '4U 41 / 42 no longer use hitsize group 16'
    data = gu[:8] + struct.pack('<I', len(Gr) + 2) + gu[12:16] + b''.join(Gr) + U[41] + U[42]
    notes.append("attackdata: GU em066_00's 57 records + 4U 41 / 42 as %d / %d (its 1/26; GU's retunes 5, 20..23 kept)" % ATK_41_42)
    return data


SPLASH_FID = 0x10eda           # module/berserk_shots.c FID_BT_SPLASH: the first file ID after BLAST_FID


def splash_family(G, notes):
    """[(path, type, data)]: its copy of GU's shell01 (def + hitsize, group 2 at 4U's r 300), the def last"""
    sys.path.insert(0, os.path.join(ROOT, 'monsters', 'desert_seltas', 'tools'))
    import shots_seltas
    mem, base = shots_seltas.MEM4, shots_seltas.BASE4
    w = lambda a: struct.unpack_from('<I', mem, a - base)[0]
    r4 = mem[U003_REC + 40 * 173 - base:U003_REC + 40 * 173 + 40 - base]
    assert r4 == mem[U003_REC + 40 * 73 - base:U003_REC + 40 * 73 + 40 - base], '4U 173 != 73'
    v4 = mem[w(U003_VOL + 4 * r4[0x19]) - base:][:40]
    assert struct.unpack_from('<H', v4, 0)[0] == 255 and struct.unpack_from('<f', v4, 0x0c)[0] == 300.0, v4.hex()
    gp, sp = SPLASH['gu'] + '_hitsize', SPLASH['ours'] + '_hitsize'
    hts = bytearray(G[(gp, T_HTS)])
    n, off = struct.unpack_from('<II', hts, 16 + 8 * 2)
    assert n == 1 and struct.unpack_from('<H', hts, off)[0] == 255 and struct.unpack_from('<f', hts, off + 0x0c)[0] == 250.0, (n, hts[off:off + 48].hex())
    struct.pack_into('<f', hts, off + 0x0c, 300.0)
    d = G[(SPLASH['gu'], shots_seltas.T_DEF)]
    assert d.count(gp.encode('ascii')) == 1 and len(gp) == len(sp)
    d = d.replace(gp.encode('ascii'), sp.encode('ascii'))
    notes.append('its splash family for GU shell 0x%x: %s with its hitsize group 2 r 250 -> 300 (4U uShell003 173 volume)' % (SPLASH['id'], SPLASH['ours']))
    return [(sp, T_HTS, bytes(hts)), (SPLASH['ours'], shots_seltas.T_DEF, d)]


def rock_family(G, notes):
    """[(path, type, data)] of its rock family copy (ROCK_FAMILY): our PEL + the def renamed onto it"""
    sys.path.insert(0, os.path.join(ROOT, 'monsters', 'desert_seltas', 'tools'))
    import shots_seltas
    f = ROCK_FAMILY
    assert len(f['ours']) == len(f['gu']) and len(f['pel']) == len(f['gu_pel'])
    notes.append('its rock family for GU shell 0x%x (%s):' % (f['id'], f['gu'].split(chr(92))[-1]))
    pel = shots_seltas.build_pel(G[(f['gu_pel'], shots_seltas.T_PEL)], {k: (v, 0xFFFFFFFF) for k, v in f['records'].items()}, notes)
    d = G[(f['gu'], shots_seltas.T_DEF)]
    assert d.count(f['gu_pel'].encode('ascii')) == 1, f['gu']
    d = d.replace(f['gu_pel'].encode('ascii'), f['pel'].encode('ascii'))
    return [(f['pel'], shots_seltas.T_PEL, pel), (f['ours'], shots_seltas.T_DEF, d)]


def pel_ids(body):
    """the ids of a PEL list's record bytes (pel_lists)"""
    out, i = [], 0
    while i < len(body):
        L = body[i]
        out.append(struct.unpack_from('<H', body, i + 1 + L + 2 + 0x30)[0])
        i += 1 + L + 2 + 160
    return out


def effects(e, S, gu_pel_u, gu_pel_c, gu_psls, soil, notes):
    """its effects (tools/efl4u2gu.py effect_set) -> [(path, type, data)]"""
    groups = {e.c['em']: e.c['efl']}
    groups.update({g: 'effect\\efl\\qe\\qe%03d\\qe%03d_%%03d' % (g, g) for g in (0, 3, 6, 8, 13)})
    sand = own_sand(e, S, groups)
    notes.append('effects: its own ground effects at 1x %s' % (sand,))
    # the 4U condition bits (MEF byte 0) that module/berserk_fx.c s_b0_em066_01 gives the core PSL gate (module/b0gate.c): each table row
    # is a MEF record with that bit. The MEF's other b0 records (0, 517..519) are posted by none of its motions (tools/gate4u.py: the
    # gate acts on PSL posts only)
    b0 = {r['id']: r['b0'] for r in efl4u2gu.mef_records(S[(e.c['mef'], efl4u2gu.T['MEF'])]) if r['b0']}
    src = open(os.path.join(MON, 'module', 'berserk_fx.c'), encoding='utf-8').read()
    rows = {int(i): int(b) for i, b in re.findall(r'\{(\d+), (\d+)\}', re.search(r's_b0_em066_01\[\] = \{(.*?)\};', src, re.S).group(1))}
    assert rows and all(b0.get(i) == b for i, b in rows.items()), ('module/berserk_fx.c s_b0_em066_01 differs from its MEF', b0)
    notes.append('effects: MEF records with a 4U condition bit: %s gated by module/berserk_fx.c (core b0gate), %s posted by no motion' % (
        sorted(rows.items()), sorted((i, b) for i, b in b0.items() if i not in rows)))
    gu2 = set(pel_ids(efl4u2gu.pel_lists(gu_pel_u)[2][1]))
    assert not {r['id'] for _, r in CODE_FX} & gu2, "CODE_FX ids collide with GU's list 2"
    used = set()   # every code-effect id the module posts has its record
    for f in ('berserk_rock.c', 'berserk_blast.c', 'berserk_boulder.c', 'berserk_throw.c'):
        used |= {int(x) for x in re.findall(r'\b(9[01]\d\d)u?\b', open(os.path.join(MON, 'module', f), encoding='utf-8').read())}
    assert used <= {r['id'] for _, r in CODE_FX}, ('module effect ids without a CODE_FX record', sorted(used - {r['id'] for _, r in CODE_FX}))
    S4 = efl4u2gu.sources(e.src4u, [])          # its arc + 4U's core arcs (the common qe effects)
    assert all((p, efl4u2gu.T['EFL']) in S4 for p, _ in CODE_FX), "a CODE_FX EFL is not in its 4U arc or 4U's core arcs"
    spec = dict(arc=e.src4u, stage_unpacked=[], mef=e.c['mef'], em_efl=e.c['efl_dir'], groups=groups, extra=[],
                lmts=[(e.c['mot4u'] % b, e.psl % b) for b in e.c['banks']], pel=e.pel_u, soil=soil,
                list2=efl4u2gu.pel_lists(gu_pel_u)[2], extra2=CODE_FX, solid_fill=SOLID_FILL, intensity=True, intensity_skip=DUST_1X + sand,
                hide_grey_models='chunks')
    log = []
    out = efl4u2gu.effect_set(spec, log)
    out[(e.pel_u, efl4u2gu.T['PEL'])] = pel_ground_records(e, out[(e.pel_u, efl4u2gu.T['PEL'])], S, notes)
    her_u, gu_c = pel_names(out[(e.pel_u, efl4u2gu.T['PEL'])], 1), {}
    for li in (1, 2):
        gu_c.update(pel_names(gu_pel_c, li))
    mef = efl4u2gu.mef_records(S[(e.c['mef'], efl4u2gu.T['MEF'])])
    ground = {r['id'] for r in mef if r['flags'] & efl4u2gu.MEF_GROUND}
    for b, gu_psl in gu_psls.items():
        k = (e.psl % b, efl4u2gu.T['PSL'])
        out[k] = gu_common_effects(e, out[k], gu_psl, her_u, gu_c, b, ground, notes)
    for b in e.c['banks']:
        left = {i: v for (kind, i), v in psl_ids(out[(e.psl % b, efl4u2gu.T['PSL'])]).items() if kind == 4 and i in ground}
        notes.append('effects bank %d: 4U ground-flag records left in its motions: %s' % (b, left))
    notes.append('effects: %d entries (tools/efl4u2gu.py effect_set)' % len(out))
    notes += ['  ' + l for l in log if not l.startswith('EFL ')]
    return [(p, t, d) for (p, t), d in out.items()]


def sound(e, rom, notes):
    """the sound call, waves, bank and request (tools/snd4u2gu.py monster_entries) -> ([(path, type, data)], {field: (path, type)}). Common-bank requests
    from GU's species, plus the ones GU's species adds (its class may post them)."""
    o = e.c['ours']
    spec = dict(e.c['sound'], src=e.src4u, pg_wave='sound\\se\\em\\%s\\wav\\' % o, pg_bank='sound\\se\\em\\%s\\snd_%s' % (o, o),
                pg_call='sound\\call\\em\\%s' % o, donor_arc=e.gu_arc, donor_name='GU ' + e.c['gu'], donor_extra=True)
    log = []
    out = snd4u2gu.monster_entries(spec, rom=rom, log=log)
    snd4u2gu.verify(out, spec)
    notes += log
    return out, {12: (spec['pg_call'], snd4u2gu.TG['CALL']), 13: (spec['pg_bank'], snd4u2gu.TG['REQ'])}


def retuned_on(gu, par, sub):
    """sub (the subspecies' 4U values on GU's layout) + GU's retunes of the species (gu vs par, the species' 4U values on the same layout) at the bytes
    where sub equals par (aligned: the layouts can differ in length); -> (bytes, retunes taken, retunes left out because sub has its own bytes there)"""
    assert len(gu) == len(par), 'GU\'s file and the species\' conversion differ in length'
    ret = {i for i in range(len(gu)) if gu[i] != par[i]}
    out = bytearray(sub)
    taken, left = 0, 0
    sm = difflib.SequenceMatcher(None, par, sub, autojunk=False)
    for tag, a0, a1, b0, b1 in sm.get_opcodes():
        if tag != 'equal': continue
        for i in range(a0, a1):
            if i in ret:
                out[b0 + i - a0] = gu[i]
                taken += 1
    left = len(ret) - taken
    return bytes(out), taken, left


def dttune(e, gu, notes):
    """its 4U values (tools/dt_convert.py on GU's file) + GU's retunes of the species where its bytes equal the species' (retuned_on): its hitzones, HP
    and parts are 4U's, GU's balance of the rest stays"""
    par = open(os.path.join(e.dt_dir, 'dt_%s' % e.c['parent'], 'dttune.bin'), 'rb').read()
    sub = open(os.path.join(e.dt_dir, 'dt_%s' % e.c['em4u'], 'dttune.bin'), 'rb').read()
    out, taken, left = retuned_on(gu, par, sub)
    notes.append('dttune: %s on GU %s\'s layout (%d B, GU %d B) + %d of GU\'s %d retuned bytes (%d left out: its own bytes there); base HP %d (GU\'s species %d)' % (
        e.c['em4u'], e.c['gu'], len(out), len(gu), taken, taken + left, left, struct.unpack_from('<H', out, 0x38)[0], struct.unpack_from('<H', gu, 0x38)[0]))
    return out


def routes(e, gtype, gfile, notes):
    """its area files = the Sunken Hollow package's rebuilt Tetsucabra files (docstring), checked: GU's maps unchanged in them, map 13 added"""
    if not os.path.exists(SH_MAP_COM):
        sys.exit('build_berserk_arc: build the Sunken Hollow map first (maps/sunken_hollow/build.py): %s' % SH_MAP_COM)
    m31 = {(p, t): d for p, t, d in arcpack.read(open(SH_MAP_COM, 'rb').read())[1]}
    out = []
    for k, kind in ROUTE_KINDS.items():
        src = [x for x in m31 if x[0] == alloc.route_path(e.c['gu'], kind, 31)]
        assert len(src) == 1 and src[0][1] == gtype(k), (kind, src)
        d, g = m31[src[0]], gfile(k)
        if kind == 'map_info':
            blocks = [b for b in range((len(g) - 12) // 86) if g[12 + 86 * b:12 + 86 * (b + 1)] != d[12 + 86 * b:12 + 86 * (b + 1)]]
            assert len(d) == len(g) and blocks == [13], ('map_info differs from GU\'s outside block 13', blocks)
        else:
            arr = lambda x: (lambda a: a if isinstance(a, list) else [a])(xfs.parse(x)['RouteFindDataResource']['mpArray'])
            ga, sa = arr(g), arr(d)
            gm = {o['mMapNo'] for o in ga}
            assert all([o for o in ga if o['mMapNo'] == m] == [o for o in sa if o['mMapNo'] == m] for m in gm), ('GU\'s maps changed in', kind)
            assert {o['mMapNo'] for o in sa} == gm | {13}, ('maps of', kind, sorted({o['mMapNo'] for o in sa}))
        out.append((k, 'enemy\\%s\\%s' % (kind, e.c['ours']), gtype(k), d))
    notes.append('routes: %s = the Sunken Hollow package\'s %s_m31 files (GU\'s maps unchanged, map 13 = the Sunken Hollow); GU\'s Volcanic Hollow (map 12) '
                 'from its 4U data next (routes_native)' % ([kind for kind in ROUTE_KINDS.values()], e.c['gu']))
    return out


def build(name):
    e = E(name)
    c = e.c
    img = open(paths.GU_MAIN, 'rb').read()
    rom = RomFS(paths.GU_ROMFS)
    _, src = arcpack.read(open(e.src4u, 'rb').read())
    S = {(p, t): d for p, t, d in src}
    _, gents = arcpack.read(rom.read(e.gu_arc))
    notes = []
    ghash = {(phash(p), t): (p, t) for p, t, _ in gents}
    gman = manifest_of(img, e.alloc['donor_index'])
    G = {(p, t): d for p, t, d in gents}
    gfile = lambda k: G[ghash[fileid_entry(img, gman[k])]]          # GU's file of manifest field k
    gtype = lambda k: ghash[fileid_entry(img, gman[k])][1]

    # ---- our own files
    own, ents, gu_tex = {}, [], {}
    files, m4 = model(e, S, rom, gu_tex, notes)
    ents += files
    own[0] = (e.P + 'mod\\' + c['ours'], T['MOD'])
    skeleton_check(e, gfile(0), [d for p, t, d in files if t == T['MOD']][0], notes)
    groups = sorted({x['group'] for x in m4['mesh_list']})
    ents.append((e.P + 'mod\\' + c['ours'], T['XFS'], parts_xfs(e, gfile(3), groups, notes)))
    own[3] = (e.P + 'mod\\' + c['ours'], T['XFS'])
    for b in c['banks']:
        ents.append((e.P + 'mot\\%s_%d' % (c['ours'], b), T['LMT'], motion_bank(e, S, gfile, b, notes)))
        own[4 + b] = (e.P + 'mot\\%s_%d' % (c['ours'], b), T['LMT'])
    gu_cmd = gfile(37)
    d4cmd = S[(c['cmd'], T['EMC'])]
    ents.append(('enemy\\cmd_tbl\\%s_cmdtbl' % c['ours'], T['EMC'], cmdtbl(e, d4cmd, gu_cmd, img, notes)))
    own[37] = ('enemy\\cmd_tbl\\%s_cmdtbl' % c['ours'], T['EMC'])
    ents += effects(e, S, gfile(17), gfile(16), {b: gfile(18 + b) for b in c['banks']}, area_soil(notes), notes)
    # the frenzy aura (module/frenzy.c; 4U's intruder state +0xF 1 in m10812 / m10917): its MEF's aura / start records as PEL u list-2
    # records + 3000 after its own, as Tigerstripe Zamtrios' (tools/frenzy_arc.py add_aura)
    ents, aura_notes = frenzy_arc.add_aura(c['ours'], c['em'], e.src4u, ents)
    notes += aura_notes
    own[17] = (e.pel_u, efl4u2gu.T['PEL'])
    for b in c['banks']:
        own[18 + b] = (e.psl % b, efl4u2gu.T['PSL'])
    files, fields = sound(e, rom, notes)
    ents += files
    own.update(fields)
    ents.append(('enemy\\dt_tune\\%s_dttune' % c['ours'], gtype(33), dttune(e, gfile(33), notes)))
    own[33] = ('enemy\\dt_tune\\%s_dttune' % c['ours'], gtype(33))
    par = open(os.path.join(e.dt_dir, 'dt_%s' % c['parent'], 'dtbase.bin'), 'rb').read()
    assert open(os.path.join(e.dt_dir, 'dt_%s' % c['em4u'], 'dtbase.bin'), 'rb').read() == par, 'its dtbase differs from the species\': own it'
    a, b4 = emdata4u.load_4u(c['parent']), emdata4u.load_4u(c['em4u'])
    assert emdata4u.bodydata(a['emd'], 8) == emdata4u.bodydata(b4['emd'], 8), 'its body data differs from the species\': own it'
    assert emdata4u.attackdata(a['etd']) == emdata4u.attackdata(b4['etd']), 'its attack data differs from the species\': own it'
    assert emdata4u.hitsize(a['etd'], True) == emdata4u.hitsize(b4['etd'], True), 'its hit sizes differ from the species\': own them'
    assert emdata4u.bodydata(a['emd'], 9) == emdata4u.bodydata(b4['emd'], 9), 'its camera body data differs from the species\': own it'
    notes.append('data: dtbase, bodydata, attackdata, hitsize, camera bodydata: its 4U records equal Tetsucabra\'s: GU\'s files shared')
    sys.path.insert(0, HERE)
    import hagi_berserk                  # carves: 4U G body / shiny tables in s4, GU's filler in s0..s3
    for k, data in hagi_berserk.files(name).items():
        path = 'enemy\\hagi\\hagi_s%d_%s' % (k - 46, c['ours'])
        ents.append((path, gtype(k), data))
        own[k] = (path, gtype(k))
    rts = routes(e, gtype, gfile, notes)
    sys.path.insert(0, os.path.join(ROOT, 'tools'))
    import routes_native                 # its Volcanic Hollow (GU map 12) from 4U em091's stage-15 data (NATIVE_MAPS)
    area, _ = routes_native.area_files(rom, c['em'], S[(c['cmd'], T['EMC'])], {ROUTE_KINDS[k]: d for k, p, t, d in rts},
                                       NATIVE_MAPS, c['gu'], notes)
    for k, path, t, data in rts:
        ents.append((path, t, area[ROUTE_KINDS[k]]))
        own[k] = (path, t)

    # ---- the shared GU files: everything but what ours replace and GU's model (MOD, MRL, textures)
    replaced = {ghash[fileid_entry(img, gman[k])] for k in own if gman[k] != -1}
    drop = replaced | {(p, t) for p, t, _ in gents if p.startswith(e.P0 + 'mod\\')}
    while True:                                  # a file a kept one names by path stays
        kept = [(p, t, d) for p, t, d in gents if (p, t) not in drop]
        named = {(p, t) for p, t in drop if any(p.encode('ascii') in kd for _, _, kd in kept)}
        if not named: break
        for p, t in sorted(named):
            notes.append('kept %s although replaced: named by %s' % (p, [kp for kp, _, kd in kept if p.encode('ascii') in kd][:4]))
        drop -= named
    ents += kept
    notes.append('shared from %s: %d files kept, %d dropped (replaced or its model)' % (c['gu'], len(kept), len(drop)))
    # a record finds what the arc has loaded: our PEL u names the shared GU files of its list 2, and GU's arc has them before its PEL u
    at = next(i for i, x in enumerate(ents) if x[0] == e.pel_u and x[1] == efl4u2gu.T['PEL'])
    want, todo, by = set(), [p.decode('ascii') for p in re.findall(rb'effect\\[A-Za-z0-9_\\]+', dict(((x[0], x[1]), x[2]) for x in ents)[(e.pel_u, efl4u2gu.T['PEL'])])], {}
    for x in ents: by.setdefault(x[0], []).append(x)
    while todo:
        p = todo.pop()
        if p in want or p not in by: continue
        want.add(p)
        for _, _, d in by[p]:
            todo += [m.decode('ascii') for m in re.findall(rb'effect\\[A-Za-z0-9_\\]+', d)]
    moved = [x for x in ents[at + 1:] if x[0] in want]
    ents = ents[:at] + moved + ents[at:at + 1] + [x for x in ents[at + 1:] if x[0] not in want]
    notes.append('effects: %d files moved before its PEL u' % len(moved))
    rock_ents = rock_family(G, notes)
    ents += rock_ents
    blast_ents = blast_family(G, notes)
    ents += blast_ents
    splash_ents = splash_family(G, notes)
    ents += splash_ents
    ents.append((ATK_PATH, gtype(26), attack_data(gfile(26), notes)))
    grp = lambda h, k: h[struct.unpack_from('<II', h, 16 + 8 * k)[1]:][:48 * struct.unpack_from('<II', h, 16 + 8 * k)[0]]
    assert grp(gfile(28), 16) == grp(emdata4u.hitsize(b4['etd'], True), 16), "hitsize group 16 (4U 41 / 42) differs from GU's"
    # no file under a GU path may differ from GU's (a normal Tetsucabra meets it in 4U m10803 / 11141)
    for p, t, d in ents:
        if (p, t) in G:
            assert G[(p, t)] == d, ('a file under GU\'s path differs from GU\'s', p)

    # ---- manifest: own fields -> our IDs (field order: IDs only ever grow), the rest = GU's IDs
    new_files, manifest, src_of = [], list(gman), {}
    assert set(own) <= set(c['own_order']), 'add new own fields at the end of own_order: %s' % (set(own) - set(c['own_order']))
    for k in [k for k in c['own_order'] if k in own]:
        fid = e.fid_base + len(new_files)
        assert fid <= e.fid_last, 'file IDs past the allocations.toml range: widen file_ids'
        new_files.append((fid,) + own[k])
        manifest[k] = fid
        src_of[k] = 'converted (4U %s)' % c['em4u'] if k not in ROUTE_KINDS else 'the Sunken Hollow package (4U em021 stage 2 = its own)'
    for k in range(51):
        if k not in own and manifest[k] != -1: src_of[k] = 'shared (GU %s, its file ID)' % c['gu']
    fid = e.fid_base + len(new_files)            # its rock family's def: the first ID after the manifest's
    assert fid == ROCK_FID and fid <= e.fid_last, ('module/berserk_shots.c expects the rock def at 0x%x, it gets 0x%x' % (ROCK_FID, fid))
    new_files.append((fid, ROCK_FAMILY['ours'], rock_ents[-1][1]))
    notes.append('  def %s (file ID 0x%x)' % (ROCK_FAMILY['ours'], fid))
    fid = e.fid_base + len(new_files)            # its blast family's def
    assert fid == BLAST_FID and fid <= e.fid_last, ('module/berserk_blast.c expects the blast def at 0x%x, it gets 0x%x' % (BLAST_FID, fid))
    new_files.append((fid, BLAST_DST, blast_ents[-1][1]))
    notes.append('  def %s (file ID 0x%x)' % (BLAST_DST, fid))
    fid = e.fid_base + len(new_files)            # its splash family's def
    assert fid == SPLASH_FID and fid <= e.fid_last, ('module/berserk_shots.c expects the splash def at 0x%x, it gets 0x%x' % (SPLASH_FID, fid))
    new_files.append((fid, SPLASH['ours'], splash_ents[-1][1]))
    notes.append('  def %s (file ID 0x%x)' % (SPLASH['ours'], fid))
    fid = e.fid_base + len(new_files)            # its own attack data (4U's 1/26 records appended), after the families
    assert fid == ATK_FID and fid <= e.fid_last, ('module/berserk.c expects the attack data at 0x%x, it gets 0x%x' % (ATK_FID, fid))
    new_files.append((fid, ATK_PATH, gtype(26)))
    manifest[26] = fid
    src_of[26] = "GU %s's + 4U em091 41 / 42" % c['gu']
    notes.append('  attackdata %s (file ID 0x%x)' % (ATK_PATH, fid))

    # ---- verify before writing anything
    arc = arcpack.build(ents)
    ver, back = arcpack.read(arc)
    assert ver == 0x11 and len(back) == len(ents)
    assert len({(p, t) for p, t, _ in back}) == len(back), 'duplicate entries'
    present = {(phash(p), t) for p, t, _ in back}
    for fid, p, t in new_files:
        assert (phash(p), t) in present, p
    for k in range(51):
        if manifest[k] != -1 and manifest[k] < e.fid_base:
            assert fileid_entry(img, manifest[k]) in present, (k, hex(manifest[k]))
    for p, t, d in back:
        if p.startswith(e.P) and t == T['MOD']: modlib.parse(d)
        if p.startswith(e.P) and t == T['TEX']: tex.decode(d)
        if p.startswith(e.P) and t == T['LMT']:
            for o in lmt.anims(d):
                if o: lmt.blocks(d, o)
    # every file before the effect that names it (Shrouded Nerscylla 0.1.7's lesson), but where GU's own arc has the same order (its resident files)
    pos = {(x[0], x[1]): i for i, x in enumerate(back)}
    gpos = {(p, t): i for i, (p, t, _) in enumerate(gents)}
    for x in back:
        if not x[0].startswith('effect'): continue
        for m in re.findall(rb'effect\\[A-Za-z0-9_\\]+', x[2]):
            for k in [k for k in pos if k[0] == m.decode('ascii') and k[0] != x[0]]:
                if k in gpos and (x[0], x[1]) in gpos and gpos[k] > gpos[(x[0], x[1])]: continue
                assert pos[k] < pos[(x[0], x[1])], ('a file after the effect that names it', x[0], k[0])

    # ---- write
    os.makedirs(os.path.dirname(e.out_arc), exist_ok=True)
    open(e.out_arc, 'wb').write(arc)
    fields = []
    for k in range(51):
        fid = manifest[k]
        if fid == -1:
            fields.append(dict(field=k, file_id=-1)); continue
        p, t = new_files[fid - e.fid_base][1:] if fid >= e.fid_base else ghash[fileid_entry(img, fid)]
        fields.append(dict(field=k, file_id='0x%x' % fid, path=p, type='0x%08x' % t, source=src_of[k]))
    json.dump(dict(monster='%s (%s)' % (c['ours'], c['title']), id='0x%x' % e.alloc['em_id'], registry_index=e.alloc['registry_index'],
                   file_id_base='0x%x' % e.fid_base, file_count=len(new_files), manifest=fields,
                   files=[dict(file_id='0x%x' % f, path=p, type='0x%08x' % t, path_hash='0x%08x' % phash(p)) for f, p, t in new_files], notes=notes),
              open(e.out_json, 'w', encoding='utf-8', newline='\n'), indent=1)    # LF on every OS (.gitattributes)
    # FILE section: the registry manifest of its index and the (path hash, type) of each of our file IDs
    sec = portdata.Section('FILE')
    sec.u32(e.fid_base, len(new_files), *[x & 0xFFFFFFFF for x in manifest])
    for fid, p, t in new_files:
        sec.u32(phash(p), t)
    print('wrote', portdata.write_section(name, sec))
    print('%s arc: %d entries, %.1f MB -> %s' % (name, len(ents), len(arc) / 1e6, e.out_arc))
    print('own file IDs 0x%x..0x%x (%d)' % (e.fid_base, e.fid_base + len(new_files) - 1, len(new_files)))
    for n in notes: print(' ', n)


def main():
    for name in (sys.argv[1:] or list(ENTRIES)):
        build(name)


if __name__ == '__main__':
    main()
