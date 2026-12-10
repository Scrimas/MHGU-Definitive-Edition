r"""build_em009_01_arc.py : build nativeNX/arc/enemy/em009_01.arc (Purple Gypceros = GU Gypceros variant 1, ID 0x109) +
its data file section FILE.

  build_em009_01_arc.py      build, verify, then write (paths in monsters/purple_gypceros/):
      romfs/nativeNX/arc/enemy/em009_01.arc
      tools/em009_01_manifest.json         (51 manifest fields, file IDs, sources)
      gen/FILE.sec                         (data file section FILE: manifest + file table, tools/portdata.py)

Layout = GU's own variant arcs: the variant's own files under enemy\em009\em009_01\..., the files it shares with
variant 0 under em009_00's paths and file IDs. GU's class uEm009_00 runs it (variant byte 1). 4U runs
Purple Gypceros on Gypceros' class and files (C, 2026-11-29): em010.arc ships 76 of em009.arc's files byte for byte
(motions, camera, Gypceros' MEF and most of its effects, sounds, AI table), and em010's attackdata, hitsize, bodydata,
cambodydata and visibility rows equal em009's. His own:
  own (model: GU Gypceros' in his 4U colours, OWN_TEX / gu_model() below; the rest converted from MH4U em010.arc):
      mod\em009_01 MOD + MRL              GU em009_00's (4U em010's model = em009's, C), texture paths his
      mod\em009_01_BM                     his 4U colours on GU em009_00's albedo detail (recolour_em009_01.py)
      mod\em009_01_BM+A, _NM_MIRROR       GU em009_00's specular and normal maps under his paths
      mod\em009_01 XFS                    GU em009_00's parts states (his 4U rows = em009's, C)
      dt_tune\em009_01_dttune             GU em009_00's with 4U em010's values where 4U em009 and em010 differ
                                           (Tigerstripe's rule), also in the blocks dt_convert leaves as GU's
      dt_base\em009_01_dtbase             GU em009_00's with 4U em010's values where the conversions differ
      hagi\hagi_s0..s4_em009_01           carves: 4U High tables in s2, G in s4, GU's filler in s0 / s1 / s3
      effect\pel\em\em009_01u             PEL u: GU em009_00u naming his copies of the glow and shot EFLs, his gas
                                           clouds' EFLs and his charged crest's record (list 2 id 2315;
                                           effects_em009_01.py), after the GU files it names
      effect\em\em009\em009_01_000 / 001 / 002 / 010   his copies of GU's mouth glow and spit flight / ground /
                                           wall EFLs, every unit in his 4U on-screen colour (effects_em009_01.py),
                                           just before the PEL u
      effect\efl\em\em010\em010_000 / 201 / 202 / 203 (+ what they name)   his 4U cloud and charged-crest EFLs,
                                           converted
      area_select\em009_01                GU em009_00's with the Primal Forest's (map 13) records from 4U em010's
                                           stage-3 routing (SELECT_PATH below, tools/routes4u.py select_file); its
                                           file ID after the shot files' (OWN_LATE)
      cmd_tbl\em009_01_cmdtbl             GU em009_00's AI table with 4U's stage-2 case of g0 s1 (no patrol walk in
                                           the Sunken Hollow's area 3) back as case 254, its stage-3 case as 13 (the
                                           Primal Forest): tools/ai_em009_01.py; its
                                           file ID after area_select's (OWN_LATE)
  his own 4U shots (not in the manifest, file IDs after it; module/em009_01_shots.c swaps them in for his requests):
      shell\em\em009_01_shellNN\...       copies of GU's families 118..123 on his PEL u and hit data, his kind
                                           parameters where 4U's differ (shots_em009_01.py), at the arc's end
  shared, GU em009_00 (original paths + file IDs): motion banks, camera, sounds, PEL c, GU's PEL u (its shell families
      name it), PSLs, shells, attack / hit / body / cambody data, dtbparts, dou mou ka, area data but area_select.
Inputs besides the arcs: dump/converted/em010/dt_*/ (build.py step dt).
"""
import json, os, struct, sys, zlib

HERE = os.path.dirname(os.path.abspath(__file__))
MON = os.path.dirname(HERE)                         # monsters/purple_gypceros
ROOT = os.path.dirname(os.path.dirname(MON))
sys.path.insert(0, os.path.join(ROOT, 'tools'))     # core converters + paths.py
import paths
sys.path.insert(0, paths.GU_PY)
from romfs import RomFS
import alloc, arcpack, emc, emdata4u, lmt, mod as modlib, mrl, portdata, tex

NAME = 'purple_gypceros'
ALLOC = alloc.monster(NAME)
FILE_ID_BASE, FILE_ID_LAST = ALLOC['file_ids']      # IDs served by the module (allocations.toml)
SRC_4U = os.path.join(ROOT, 'dump/romfs/data/em010.arc')
SRC_4U_PARENT = os.path.join(ROOT, 'dump/romfs/data/em009.arc')
GU_ARC = '/nativeNX/arc/enemy/em009_00.arc'
OUT_ARC = os.path.join(MON, 'romfs/nativeNX/arc/enemy/em009_01.arc')
OUT_JSON = os.path.join(HERE, 'em009_01_manifest.json')
FILES_TABLE = 0x1732A68          # registry index -> manifest (51 x s32 file IDs)
FILEID_TABLE = 0x15A0CE0         # file ID -> (path hash, type hash), 8 B, entry = ID
T = dict(MOD=0x58A15856, MRL=0x2749C8A8, TEX=0x241F5DEB, XFS=0x7CD0E77E, LMT=0x76820D81)
P4 = 'enemy\\em010\\'            # 4U Purple Gypceros's own paths
P0 = 'enemy\\em009\\em009_00\\'  # GU variant 0
P = 'enemy\\em009\\em009_01\\'   # ours
# manifest fields with our own file: IDs are given in this order (append only: IDs never move once shipped)
OWN_ORDER = [0, 3, 33, 32, 46, 47, 48, 49, 50, 17, 20]
OWN_LATE = [43, 37, 40, 41, 42]  # own manifest fields added after his shot files, IDs after theirs (append only): 43 =
                                 # his area_select (below), 37 = his AI table (tools/ai_em009_01.py, 2026-12-01),
                                 # 40 / 41 / 42 his area_link / area_eat / map_info (2026-12-06, below; each only
                                 # when it differs from GU's)
# His next areas on GU's Primal Forest (map 13 = 4U stage 3; 10451): GU em009_00's stay
# areas, eating / sleeping areas and stay timers there are 4U em010's, and so are its area_link next hops for every move
# GU makes (asserted, routes4u.gu_against_4u; only area 3, which 4U lists as a dead end off 8 and no 4U route, eating or
# sleeping move enters, is missing in GU's); its area_select is not (area 2 with no area before, his 10451 spawn: GU
# 5 90 % / 6 10 %, 4U 5; area 5 with none before: GU 2, 4U 8): his own copy with the map-13 records from 4U's routing
# (routes4u.select_file), GU's other maps untouched. On the Sunken Hollow (738 / 11142) the map's em009_00 copy serves
# this field too (its package.toml [port_routes]).
SELECT_PATH, SELECT_TYPE = 'enemy\\area_select\\em009_01', 0x15E98D21
ROUTE_MAP, ROUTE_4U, ROUTE_STAGE = 13, 'em010', 3       # GU map, 4U data class (em010 = em009 there, C), 4U stage
ROUTE_EAT, ROUTE_SLEEP = 5, 9                           # 4U uEm009 slot 66 0x703080 on stage 3
ROUTE_KNOWN = ['hunger 3 -> 5: GU [], 4U [8]', 'sleep 3 -> 9: GU [], 4U [8]']   # GU Gypceros' map-13 records route nothing from area 3
# 2026-12-06 (the area-move audit's group 2, the user's rule: every area change as in 4U): GU em009_00's map-13
# area_link lacks 4U em010's one-hops 3>8, 8>3, 5>9, 6>5, 7>5 (C; gu_against_4u above compares next hops only), so his
# area files carry map 13 from 4U em010's stage-3 data (tools/routes_native.py: hops, stay timers, routing, sleep 9 /
# eat 5), GU's other maps untouched; area_select keeps its shipped ID and path.
AREA_PATHS = {40: 'enemy\\area_link\\em009_01', 41: 'enemy\\area_eat\\em009_01', 42: 'enemy\\map_info\\em009_01',
              43: SELECT_PATH}
AREA_KINDS = {40: 'area_link', 41: 'area_eat', 42: 'map_info', 43: 'area_select'}
DT_DIR = os.path.join(ROOT, 'dump/converted/em010')            # build.py step dt
# His look (2026-11-29: the method of Black Diablos and
# Blue Yian Kut-Ku). In 4U Purple Gypceros IS Gypceros' model with another albedo map (C: recolour_em009_01.py), so he is
# built as Capcom built him, on GU's Gypceros: GU em009_00's MOD, MRL (lighting, normal and specular maps) and XFS under
# his paths, its albedo map in his own 4U colours with GU's luminance detail (tools/recolour_gu.py). GU's model has no 4U
# frenzy look (group 50, a second eye), nothing to hide.
# DEVIATION from his 4U textures (GU's resolution and painted detail) by choice; his colours stay 4U's.
OWN_TEX = ('em009_00_BM', 'em009_00_NM_MIRROR', 'em009_00_BM+A')   # GU's arc order


def phash(path):
    return zlib.crc32(path.encode('ascii')) ^ 0xFFFFFFFF


def manifest_of(img, index):
    return list(struct.unpack_from('<51i', img, struct.unpack_from('<I', img, FILES_TABLE + 4 * index)[0]))


def fileid_entry(img, fid):
    return struct.unpack_from('<II', img, FILEID_TABLE + 8 * fid)


def shared_4u(S, notes):
    """assert what lets the other files stay GU Gypceros's: em010.arc's other files equal em009.arc's, and the 4U attack /
    hit / body data and visibility rows of em009 and em010 are equal"""
    _, s6 = arcpack.read(open(SRC_4U_PARENT, 'rb').read())
    g6 = {(p, t): d for p, t, d in s6}
    own = sorted({p for p, t in S if p.startswith(P4) or 'em010' in p})
    shared = [(k, d) for k, d in S.items() if not k[0].startswith(P4) and 'em010' not in k[0]]
    assert shared and all(g6.get(k) == d for k, d in shared), 'em010.arc no longer ships em009.arc\'s files'
    d6, d7 = emdata4u.load_4u('em009'), emdata4u.load_4u('em010')
    for name, conv in (('attackdata', lambda d: emdata4u.attackdata(d['etd'])),
                       ('hitsize', lambda d: emdata4u.hitsize(d['etd'])),
                       ('bodydata', lambda d: emdata4u.bodydata(d['emd'], 8)),
                       ('cambodydata', lambda d: emdata4u.bodydata(d['emd'], 9)),
                       ('visibility rows', lambda d: emdata4u.part_rows(d['emd']))):
        assert conv(d6) == conv(d7), name + ' of em009 and em010 differ: convert it too'
    notes.append('4U em010.arc: %d files = em009.arc\'s (motions, camera, Gypceros\' MEF and effects, sounds, AI table), own: %s; '
                 'attackdata / hitsize / bodydata / cambodydata / visibility rows = em009\'s' % (len(shared), own))


def gu_model(rom, notes):
    """GU em009_00's model files under his paths (P), in GU's arc order (textures before MRL and MOD: a model fetches
    them by path while it loads; Black Diablos 0.2.3 was drawn white without it), the albedo map in his
    4U colours (recolour_em009_01.py). The MRL names textures by path; ours swaps em009_00 for em009_01 (same length)."""
    sys.path.insert(0, HERE)
    import recolour_em009_01
    recoloured = recolour_em009_01.build(rom, notes)
    old, new = (P0 + 'mod\\em009_00').encode('ascii'), (P + 'mod\\em009_01').encode('ascii')
    out = []
    for p, t, d in arcpack.read(rom.read(GU_ARC))[1]:
        if not p.startswith(P0 + 'mod\\') or t not in (T['TEX'], T['MRL'], T['MOD']): continue
        name = p.split('\\')[-1]
        if t == T['TEX']:
            assert name in OWN_TEX, ('GU em009_00 has another model texture', name)
            if name in recoloured:
                h = tex.parse(d)
                d = tex.encode_gu(recoloured[name], {0x17: 'bc3'}[h['fmt']])
                assert tex.parse(d)['width'] == h['width'] and tex.parse(d)['mips'] == h['mips'], name
        elif t == T['MRL']:
            r = mrl.read(d)
            assert {q.split('\\')[-1] for th, q in r['textures'] if q} <= set(OWN_TEX), r['textures']
            d = d.replace(old, new)
            assert b'em009_00' not in d and [q for th, q in mrl.read(d)['textures']] == [
                q.replace('em009_00', 'em009_01') for th, q in r['textures']]
        else:
            assert b'em009_00' not in d, 'a GU MOD names a path'
        out.append((p.replace(P0, P).replace('em009_00', 'em009_01'), t, d))
    kinds = [t for _, t, _ in out]
    assert len(out) == len(OWN_TEX) + 2 and kinds.index(T['MRL']) > max(i for i, t in enumerate(kinds) if t == T['TEX'])
    assert set(recoloured) == {'em009_00_BM'}, sorted(recoloured)
    notes.append('model: GU em009_00 MOD / MRL / textures under em009_01 paths (GU\'s entry order), albedo maps %s in '
                 'his 4U colours' % sorted(recoloured))
    return out


def parts_xfs(gu_xfs, groups, notes):
    """GU em009_00's parts states for its own model's mesh groups (his 4U rows = em009's, asserted in shared_4u)"""
    r, states = emdata4u.parse_xfs_states(gu_xfs)
    data, nobj = emdata4u.xfs_states(states)
    assert data == gu_xfs[r:], 'XFS round trip differs: emdata4u.xfs_states no longer matches GU files'
    unnamed = sorted(set(groups) - {g for st in states for g, _ in st})
    assert not unnamed, 'em009_00 groups without a GU state: %s' % unnamed
    notes.append('parts states: %d (GU em009_00\'s, its model\'s groups %s)' % (len(states), groups))
    return gu_xfs


def dt_merge(gu, c6, c7, kind, notes):
    """GU's file with 4U em010's value at every byte where the conversions of 4U em009 and em010 differ (Tigerstripe's
    rule; Black Gravios' dttune): GU retuned 4U Gypceros at other bytes only (asserted), so his values sit on GU's balance"""
    assert len(gu) == len(c6) == len(c7), (kind, 'sizes differ: convert both with --keep-ranges')
    delta = [i for i in range(len(gu)) if c6[i] != c7[i]]
    retuned = [i for i in range(len(gu)) if gu[i] != c6[i]]
    assert not set(delta) & set(retuned), (kind, 'GU retuned a byte where em009 and em010 differ: scale it',
                                           sorted(set(delta) & set(retuned)))
    out = bytearray(gu)
    for i in delta: out[i] = c7[i]
    notes.append('%s: GU em009_00 + %d bytes of 4U em009 -> em010 differences %s; GU\'s retunes of 4U Gypceros kept (%d '
                 'bytes)' % (kind, len(delta), [hex(i) for i in delta][:40], len(retuned)))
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
    gfile = lambda k: G[ghash[fileid_entry(img, gman[k])]]          # GU em009_00's file of manifest field k
    shared_4u(S, notes)

    # ---- our own files
    own, ents = {}, []
    sys.path.insert(0, HERE)
    ents += gu_model(rom, notes)
    own[0] = (P + 'mod\\em009_01', T['MOD'])
    m0 = modlib.parse(G[(P0 + 'mod\\em009_00', T['MOD'])])
    groups = sorted({x['group'] for x in m0['mesh_list']})
    ents.append((P + 'mod\\em009_01', T['XFS'], parts_xfs(gfile(3), groups, notes)))
    own[3] = (P + 'mod\\em009_01', T['XFS'])
    conv = lambda d, f: open(os.path.join(DT_DIR, d, f), 'rb').read()
    import effects_em009_01, tune_em009_01
    for k, f, kind in ((33, 'dttune.bin', 'dt_tune'), (32, 'dtbase.bin', 'dt_base')):
        typ = ghash[fileid_entry(img, gman[k])][1]
        data, delta = dt_merge(gfile(k), conv('dt_em009_gu_ranges', f), conv('dt_em010_gu_ranges', f), kind, notes)
        if k == 33: data = tune_em009_01.unconverted_blocks(data, notes)
        if k == 32: data = tune_em009_01.dtbase(data, notes)
        ents.append(('enemy\\%s\\em009_01_%s' % (kind, kind.replace('_', '')), typ, data))
        own[k] = ('enemy\\%s\\em009_01_%s' % (kind, kind.replace('_', '')), typ)
    fx_files, fx_pel, fields = effects_em009_01.effects(G, gfile, gman, notes)
    ents += fx_files
    own.update(fields)
    import hagi_em009_01                 # carves: 4U High tables in s2, G in s4, GU's filler in s0 / s1 / s3
    for k, data in hagi_em009_01.files().items():
        path, typ = 'enemy\\hagi\\hagi_s%d_em009_01' % (k - 46), ghash[fileid_entry(img, gman[k])][1]
        ents.append((path, typ, data))
        own[k] = (path, typ)
    notes.append('carves: 4U em010 High / G tables in hagi s2 / s4 (tools/hagi_em009_01.py)')
    import routes4u                      # his next areas on the Primal Forest: 4U em010's stage-3 routing (map 13)
    assert ghash[fileid_entry(img, gman[43])] == ('enemy\\area_select\\em009_00', SELECT_TYPE)
    other = routes4u.gu_against_4u(gfile(40), gfile(42), ROUTE_MAP, ROUTE_4U, ROUTE_STAGE, ROUTE_EAT, ROUTE_SLEEP)
    assert other == ROUTE_KNOWN, ('GU em009_00 map %d differs from 4U %s beyond area_select' % (ROUTE_MAP, ROUTE_4U),
                                  other)
    import ai_em009_01, routes_native
    files = {kind: gfile(k) for k, kind in AREA_KINDS.items()}
    area, _ = routes_native.area_files(rom, 10, S[(ai_em009_01.PATH_4U, ai_em009_01.EMC_TYPE)], files,
                                       [(ROUTE_STAGE, [ROUTE_SLEEP], [ROUTE_EAT])], 'em009_00', notes)
    for k, kind in AREA_KINDS.items():
        if k != 43 and area[kind] == files[kind]: continue
        typ = ghash[fileid_entry(img, gman[k])][1]
        ents.append((AREA_PATHS[k], typ, area[kind]))
        own[k] = (AREA_PATHS[k], typ)
    # his AI table: GU's with 4U's g0 s1 stage-2 / stage-3 cases (no target)
    assert ghash[fileid_entry(img, gman[37])] == ('enemy\\cmd_tbl\\em009_00_cmdtbl', ai_em009_01.EMC_TYPE)
    ents.append((ai_em009_01.PATH, ai_em009_01.EMC_TYPE, ai_em009_01.cmdtbl(
        gfile(37), S[(ai_em009_01.PATH_4U, ai_em009_01.EMC_TYPE)], img[emc.LEN_TABLE:emc.LEN_TABLE + emc.LEN_COUNT],
        notes)))
    own[37] = (ai_em009_01.PATH, ai_em009_01.EMC_TYPE)

    # ---- the shared GU em009_00 files: everything but what ours replace and em009_00's model (MOD, MRL, textures)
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
    notes.append('shared from em009_00: %d files kept, %d dropped (replaced or its model)' % (len(kept), len(drop)))
    # his PEL u after the GU files it names (an effect record finds what the arc has loaded by then: Desert Seltas'
    # builder), then his own shots: GU's families under his paths, each def after its own files (Tidal Najarala's
    # lesson), found by the module through the file IDs after the manifest's (tools/shots_em009_01.py)
    import shots_em009_01
    ents += fx_pel
    n_own = len([k for k in OWN_ORDER if k in own])
    shot_ents, shot_extra = shots_em009_01.files(G, FILE_ID_BASE + n_own, notes)
    ents += shot_ents
    for p, t, d in ents:                         # a Gypceros next to him keeps every GU file as GU's
        if (p, t) in G:
            assert G[(p, t)] == d, ('a file under GU\'s path differs from GU\'s', p)

    # ---- manifest: own fields -> our IDs (field order: IDs only ever grow), the rest = em009_00's IDs
    new_files, manifest, src_of = [], list(gman), {}
    assert set(own) <= set(OWN_ORDER) | set(OWN_LATE), 'add new own fields at the end of OWN_LATE: %s' % (
        set(own) - set(OWN_ORDER) - set(OWN_LATE))

    def own_field(k):
        fid = FILE_ID_BASE + len(new_files)
        assert fid <= FILE_ID_LAST, 'file IDs past the allocations.toml range: widen file_ids'
        new_files.append((fid,) + own[k])
        manifest[k] = fid
        src_of[k] = 'GU em009_00 model, albedo in his 4U colours' if k == 0 else \
                    'GU em009_00 parts states' if k == 3 else \
                    'GU em009_00u with his 4U colours, cloud EFLs and charged crest record' if k == 17 else \
                    'GU em009_00 %s, map 13 from 4U em010\'s stage-3 data' % AREA_KINDS[k] if k in AREA_KINDS else \
                    'GU em009_00_cmdtbl + 4U em009_cmd g0 s1\'s stage-2 / 3 cases' if k == 37 else \
                    'converted (4U em010)'
    for k in [k for k in OWN_ORDER if k in own]:
        own_field(k)
    for k in range(51):
        if k not in own and manifest[k] != -1: src_of[k] = 'shared (GU em009_00, its file ID)'
    for p, t in shot_extra:                      # files outside the manifest (his shot families' defs): IDs after it
        fid = FILE_ID_BASE + len(new_files)
        assert fid <= FILE_ID_LAST, 'file IDs past the allocations.toml range: widen file_ids'
        new_files.append((fid, p, t))
    for k in [k for k in OWN_LATE if k in own]:
        own_field(k)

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
    json.dump(dict(monster='em009_01 (Purple Gypceros)', id='0x%x' % ALLOC['em_id'],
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
