"""build_em008_01_arc.py : build nativeNX/arc/enemy/em008_01.arc (Blue Yian Kut-Ku = GU Yian Kut-Ku variant 1, ID 0x108)
+ its data file section FILE.

  build_em008_01_arc.py      build, verify, then write (paths in monsters/blue_yian_kut_ku/):
      romfs/nativeNX/arc/enemy/em008_01.arc
      tools/em008_01_manifest.json         (51 manifest fields, file IDs, sources)
      gen/FILE.sec                         (data file section FILE: manifest + file table, tools/portdata.py)

Layout = GU's own variant arcs: the variant's own files under enemy\\em008\\em008_01\\..., the files it shares with
variant 0 under em008_00's paths and file IDs. GU's class uEm008_00 runs it (variant byte 1, notes/plan.md) and still
carries his 4U branches (C): GU's AI table em008_00_cmdtbl keeps 4U's em-8 body as its op-0x92 else body (4U em007_cmd's
one op-0x46 block, g0 s2: 117 of 117 scripts equal), GU's 7/84 / 7/90 / 7/93 handler d50800 turns by 0xd556 for variant
1 (4U 0x6f26dc: em 8), GU's 7/70 / 7/71 handler d500d8 plays his bank-4 motions 0x467 / 0x46a, and GU's slot 130 ties
attacks to them (d53640). 4U runs Blue Yian Kut-Ku on Kut-Ku's class uEm007 and files (C, 2026-11-28): em008.arc ships
70 of em007.arc's files byte for byte (motions 0..3, camera, Kut-Ku's effects, sounds, AI table), and em008's
attackdata, hitsize, bodydata and visibility rows equal em007's. His own:
  own (model: GU Yian Kut-Ku's in his 4U colours, OWN_TEX / RECOLOUR / gu_model() below; the rest converted from MH4U em008.arc):
      mod\\em008_01 MOD + MRL              GU em008_00's (4U em008's model = em007's, C), texture paths his, with 4U
                                           em008's frenzy layer for the core frenzy engine (module/frenzy.c): tint
                                           Normal_to_VirusLv1 / back and the frenzy meshes (frenzy_model())
      mod\\em008_01_BM                     his 4U colours on GU em008_00's albedo detail (tools/recolour_gu.py)
      mod\\em008_01_BM+A, _NM_MIRROR       GU em008_00's specular and normal maps under his paths
      mod\\em008_01 XFS                    GU em008_00's parts states (his 4U rows = em007's, C)
      mot\\em008_01_4                      4U em008_4 (LMT 67, his six motions 0x465..0x46a) in manifest field 8, which
                                           GU's Kut-Ku leaves empty although its class asks for 0x467 / 0x46a (C)
      effect\\pel\\em\\em008_01u + effect\\psl\\...\\em008_01_4   GU's PEL u + his 4U em008_1 records (3000..3002, the
                                           only ones his bank-4 motions name, C), a bank-4 PSL, his converted EFLs;
                                           + the frenzy aura and start records in list 2 (4U MEF em007_0, shipped in
                                           em008.arc: tools/frenzy_arc.py add_aura)
      dt_tune\\em008_01_dttune             GU em008_00's with 4U em008's values where 4U em007 and em008 differ (GU's
                                           retunes of 4U Kut-Ku sit at other bytes, C: Tigerstripe's rule), also in
                                           the blocks dt_convert leaves as GU's (his tired time, trap times, etd word
                                           24: unconverted_blocks, Black Gravios' rule)
      dt_base\\em008_01_dtbase             GU em008_00's with 4U em008's byte +0x1a (2; Kut-Ku 1)
      hagi\\hagi_s0..s4_em008_01           carves: 4U High tables in s2, G in s4, GU's filler in s0 / s1 / s3
  shared, GU em008_00 (original paths + file IDs): motion banks 0..3, camera, sounds, PEL c, PSL banks 0..3, shells, AI
      table, attack / hit / body / cambody data, dtbparts, dou mou ka, area data (map 11 = 4U's Ancestral Steppe data of
      Kut-Ku and Blue Kut-Ku, C: the same areas, hops and stay timers but area 5's third, 120 s in GU, 210 s in 4U).
Inputs besides the arcs: dump/converted/em008/dt_*/ (build.py step dt).
"""
import json, os, re, struct, sys, zlib
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
MON = os.path.dirname(HERE)                         # monsters/blue_yian_kut_ku
ROOT = os.path.dirname(os.path.dirname(MON))
sys.path.insert(0, os.path.join(ROOT, 'tools'))     # core converters + paths.py
import paths
sys.path.insert(0, paths.GU_PY)
from romfs import RomFS
import alloc, arcpack, emdata4u, frenzy_arc, lmt, mod as modlib, mrl, portdata, tex

NAME = 'blue_yian_kut_ku'
ALLOC = alloc.monster(NAME)
FILE_ID_BASE, FILE_ID_LAST = ALLOC['file_ids']      # IDs served by the module (allocations.toml)
SRC_4U = os.path.join(ROOT, 'dump/romfs/data/em008.arc')
SRC_4U_KUTKU = os.path.join(ROOT, 'dump/romfs/data/em007.arc')
GU_ARC = '/nativeNX/arc/enemy/em008_00.arc'
OUT_ARC = os.path.join(MON, 'romfs/nativeNX/arc/enemy/em008_01.arc')
OUT_JSON = os.path.join(HERE, 'em008_01_manifest.json')
FILES_TABLE = 0x1732A68          # registry index -> manifest (51 x s32 file IDs)
FILEID_TABLE = 0x15A0CE0         # file ID -> (path hash, type hash), 8 B, entry = ID
T = dict(MOD=0x58A15856, MRL=0x2749C8A8, TEX=0x241F5DEB, LMT=0x76820D81, XFS=0x7CD0E77E)
P4 = 'enemy\\em008\\'            # 4U Blue Yian Kut-Ku's own paths
P0 = 'enemy\\em008\\em008_00\\'  # GU variant 0
P = 'enemy\\em008\\em008_01\\'   # ours
# manifest fields with our own file: IDs are given in this order (append only: IDs never move once shipped)
OWN_ORDER = [0, 3, 8, 33, 32, 17, 22, 46, 47, 48, 49, 50, 12]
OWN_LATE = [40, 41, 42, 43]      # own since 2026-12-06 (below), IDs after the shipped ones (append only); each only when
                                 # it differs from GU's
# His area files (2026-12-06, the area-move audit's group 2, the user's rule: every area change as in 4U): GU
# em008_00's map-11 area_link lacks 4U em008's one-hops 3>6, 7>5, 8>6 (C), so his area files carry the Ancestral Steppe
# (map 11) from 4U em008's stage-1 data (tools/routes_native.py: hops, stay timers, routing). Sleep 5 = 4U uEm007
# vtable slot 66 0x6f6cd8 on stage 1 (C); no eating area: uEm007 has no hunger move (C, no caller of 0x942358). GU's
# other maps untouched.
NATIVE_MAPS = [(1, [5], [])]
AREA_KINDS = {40: 'area_link', 41: 'area_eat', 42: 'map_info', 43: 'area_select'}
DT_DIR = os.path.join(ROOT, 'dump/converted/em008')            # build.py step dt
# His look (the user, 2026-11-29, after Black Diablos 0.2.5: "Bekommen wir das auch so beim blauen Yian Kut-Ku hin";
# a preview, then "Yes, Blue too"). In 4U Blue Yian Kut-Ku IS Kut-Ku's model with other albedo maps (C: all 13 em008
# meshes equal em007's in positions and UVs; the materials and their 4U animations too), and GU em008_00's model kept
# 4U's UV layout at 4x the size (C: median UV error < 6e-4 on every textured mesh). So he is built as Capcom built him,
# on GU's Kut-Ku: GU em008_00's MOD, MRL (lighting, normal and specular maps, GU's eye) and XFS under his paths, its
# albedo map in his own 4U colours (his em008_01_BM with the torn-ear fix TORN_EAR, carried per triangle) with GU's
# luminance detail (tools/recolour_gu.py, Black Diablos' method). His 4U frenzy look comes back with frenzy_model()
# (the tint, his group-50 frenzy eye and veins). DEVIATION from his 4U textures by the user's wish; his colours and
# pattern stay 4U's.
OWN_TEX = ('em008_00_BM', 'em008_00_NM_MIRROR', 'em008_00_BM+A')   # in GU em008_00's arc order
RECOLOUR = dict(
    gu_arc=GU_ARC, gu_dir=P0 + 'mod' + chr(92), gu_models=('em008_00',),
    gu_maps={'em008_00_BM': ('XfB_N__E_m00_body', 'XfB_0__m01_eye', 'XfBAN__E0__m50_wing')},
    u4_arc=SRC_4U, u4_models=(P4 + 'mod' + chr(92) + 'em008',),
    mat_4u={'XfB_N__E_m00_body': ('XfB_N__E_m00_body',), 'XfB_0__m01_eye': ('XfB_0__m01_eye',),
            'XfBAN__E0__m50_wing': ('XfBAN__E0__m50_wing',)},
    skip_groups=(50, 51))
HIDDEN_GROUPS = (50, 51)         # 4U's frenzy look (rows cond 10, as Kut-Ku's): GU has no frenzy, hidden at spawn
BANK4_FIELD = 8                  # manifest field of motion list 4 (fields 4..8 = lists 0..4)
CALL_FIELD = 12                  # manifest field of the sound call (sound\\call\\em\\em008 in GU em008_00)
P_CALL, P4_CALL = 'sound\\call\\em\\em008_01', 'sound\\call\\em\\em007'   # ours; 4U em008.arc carries em007's
T_CALL, T4_CALL = 0x10EBE843, 0x6E171A6E                                   # MSS, GU / 4U (tools/snd4u2gu.py)
PEL_U = 'effect\\pel\\em\\em008_01u'
PSL4 = 'effect\\psl\\enemy\\em008\\em008_01\\mot\\em008_01_4'
MEF_4U = 'effect\\mef\\em\\em008_1'
# 4U MEF group -> EFL family (efl4u2gu GROUP_EFL: the em number for the monster's own family, qe for the common ones):
# em008_1's records name group 8 file 0 (his own em008_000, C: the only em008 EFL) and group 6 file 0 (qe006_000)
EFX_GROUPS = {8: 'effect\\efl\\em\\em008\\em008_%03d', 6: 'effect\\efl\\qe\\qe006\\qe006_%03d'}
DTBASE_OWN = (0x1a,)             # dtbase bytes where 4U em008's conversion differs from em007's (C)
# dttune blocks tools/dt_convert.py does not convert (it only gates them), where 4U em008 differs from em007 (C, the
# balance helpers 2026-11-29: a raw diff of the two etd files, every differing byte accounted for). GU em008_00 holds
# them in 4U's layout at these offsets, so both conversions carry GU's bytes there and dt_merge cannot see his values.
UNCONV_U16 = {16: 0x1e0}         # etd word 16 u32[0] -> u16 (GU 0xbd1ec reads it into rec+0x50c in the tired state,
                                 # role S: his tired time, frames; 4U Kut-Ku 3600, his 3000)
UNCONV_AT = {24: 0x326}          # etd word 24: u16 150 + 5 pairs of u8 (GU 0xbeecc, role G; Black Gravios' UNCONV_AT)
UNCONV_TRAPS = (26, 0x340)       # etd word 26: 4 pointers to {u16 normal, enraged, tired, pad}; GU: 4 x 3 u16 (GU
                                 # 0xc0654 picks a column by rage / tired state; role S: trap and similar durations,
                                 # frames; which kind is which trap: G)


def phash(path):
    return zlib.crc32(path.encode('ascii')) ^ 0xFFFFFFFF


def manifest_of(img, index):
    return list(struct.unpack_from('<51i', img, struct.unpack_from('<I', img, FILES_TABLE + 4 * index)[0]))


def fileid_entry(img, fid):
    return struct.unpack_from('<II', img, FILEID_TABLE + 8 * fid)


def shared_4u(S, notes):
    """assert what lets the other files stay GU Kut-Ku's: em008.arc's other files equal em007.arc's, and the 4U attack /
    hit / body data and visibility rows of em007 and em008 are equal"""
    _, s7 = arcpack.read(open(SRC_4U_KUTKU, 'rb').read())
    g7 = {(p, t): d for p, t, d in s7}
    own = sorted({p for p, t in S if p.startswith(P4) or 'em008' in p})
    shared = [(k, d) for k, d in S.items() if not k[0].startswith(P4) and 'em008' not in k[0]]
    assert shared and all(g7.get(k) == d for k, d in shared), 'em008.arc no longer ships em007.arc\'s files'
    d7, d8 = emdata4u.load_4u('em007'), emdata4u.load_4u('em008')
    for name, conv in (('attackdata', lambda d: emdata4u.attackdata(d['etd'])),
                       ('hitsize', lambda d: emdata4u.hitsize(d['etd'])),
                       ('bodydata', lambda d: emdata4u.bodydata(d['emd'], 8)),
                       ('cambodydata', lambda d: emdata4u.bodydata(d['emd'], 9)),
                       ('visibility rows', lambda d: emdata4u.part_rows(d['emd']))):
        assert conv(d7) == conv(d8), name + ' of em007 and em008 differ: convert it too'
    notes.append('4U em008.arc: %d files = em007.arc\'s (motions 0..3, camera, Kut-Ku\'s effects, sounds, AI table), own: '
                 '%s; attackdata / hitsize / bodydata / cambodydata / visibility rows = em007\'s' % (len(shared), own))


# His torn ear (the user's test 2026-11-29: "bei gebrochenem Kopf eine rote Färbung wie beim normalen"; C, scratch t2/):
# GU's parts state 4 (head broken, uEm008_00 slot 132 d53efc) hides mesh group 2 (his intact ears) and shows group 3
# (the torn ears). Group 3's UVs (4U em008 model, rows = 1 - v) lie at rows 79..127, columns 44..128 of his 256 x 256
# albedo; its lower bar (rows 109..127) is Kut-Ku's red-brown, byte for byte as in 4U em007_01_BM (mean difference
# < 1 / 255): Capcom recoloured only the green end of that bar for Blue. So 4U itself shows the red. DEVIATION by the
# user's wish: the red-brown texels (red / green > 1.45, blended in up to 1.75) take the mean colour of his intact ear
# (group 2, rows 131..179, columns 135..185, the tan part), their own light and dark detail kept.
TORN_EAR = (slice(109, 128), slice(44, 112))
INTACT_EAR = (slice(131, 180), slice(135, 186))


def torn_ear(t, kutku):
    """his albedo with the torn-ear bar recoloured (TORN_EAR above); kutku = 4U em007_01_BM decoded"""
    bar = (slice(110, 128), slice(60, 105))
    assert np.abs(t[bar][..., :3].astype(int) - kutku[bar][..., :3]).mean() < 3, 'the torn-ear bar is no longer Kut-Ku\'s'
    src = t[TORN_EAR][..., :3].astype(np.float64)
    ref = t[INTACT_EAR][..., :3].reshape(-1, 3).astype(np.float64)
    w = np.clip((src[..., 0] / np.maximum(src[..., 1], 1) - 1.45) / 0.3, 0, 1)
    red = src[w >= 1]
    assert len(red) > 600, len(red)
    new = src - red.mean(0) + ref.mean(0)
    t = t.copy()
    sub = t[TORN_EAR].copy()
    sub[..., :3] = np.clip(np.round(src * (1 - w[..., None]) + new * w[..., None]), 0, 255).astype(t.dtype)
    t[TORN_EAR] = sub
    return t


def frenzy_model(rom, notes):
    """({(path, type): data} of GU em008_00's MOD / MRL with 4U em008's frenzy layer, {(path, type): data} of that
    layer's own textures), under GU's paths. tools/frenzy_arc.py build (the frenzy package's code for GU Kut-Ku) run
    on his 4U em instead of em007: the same tint entries (C), his eye and veins on his own 4U texture (frenzy_arc
    always converts 4U's: GU's atlas is not 4U's under them); his MEF is em007_0 (shipped in em008.arc)"""
    frenzy_arc.SPECIES['em008_00'], frenzy_arc.EFFECT_FAMILY[8] = 8, 7
    data, fnotes = frenzy_arc.build('em008_00')
    notes += ['frenzy model: ' + n for n in fnotes if not n.startswith('aura')]
    stem = P0 + 'mod' + chr(92) + 'em008_00'
    ents = arcpack.read(data)[1]
    out = {(p, t): d for p, t, d in ents if (p, t) in ((stem, T['MOD']), (stem, T['MRL']))}
    gu = {p for p, t, _ in arcpack.read(rom.read(GU_ARC))[1]}
    tex4 = {(p, t): d for p, t, d in ents if t == T['TEX'] and p.startswith(P0) and p not in gu}
    assert len(out) == 2
    return out, tex4


def gu_model(G, rom, notes, tex4):
    """GU em008_00's model files under his paths (P), in GU's arc order (textures before MRL and MOD: a model fetches
    them by path while it loads; Black Diablos 0.2.3 was drawn white without it), the albedo map in his 4U colours
    (RECOLOUR above). The MRL names textures by path; ours swaps em008_00 for em008_01 (same length). G: GU's files,
    the MOD / MRL with the frenzy layer, tex4 that layer's own textures (frenzy_model), put before the MRL."""
    import recolour_gu
    k7 = [d for p, ty, d in arcpack.read(open(SRC_4U_KUTKU, 'rb').read())[1] if p.endswith('em007_01_BM') and ty == T['TEX']][0]
    spec = dict(RECOLOUR, u4_edit={P4 + 'mod' + chr(92) + 'em008_01_BM': lambda a: torn_ear(a, tex.decode(k7))})
    recoloured = recolour_gu.build(rom, spec, notes)
    old, new = (P0 + 'mod' + chr(92) + 'em008_00').encode('ascii'), (P + 'mod' + chr(92) + 'em008_01').encode('ascii')
    out = []
    for p, t, _ in arcpack.read(rom.read(GU_ARC))[1]:
        if not p.startswith(P0 + 'mod' + chr(92)) or t not in (T['TEX'], T['MRL'], T['MOD']): continue
        d = G[(p, t)]
        name = p.split(chr(92))[-1]
        if t == T['TEX']:
            assert name in OWN_TEX, ('GU em008_00 has another model texture', name)
            if name in recoloured:
                h = tex.parse(d)
                d = tex.encode_gu(recoloured[name], {0x17: 'bc3'}[h['fmt']])
                assert tex.parse(d)['width'] == h['width'] and tex.parse(d)['mips'] == h['mips'], name
        elif t == T['MRL']:
            r = mrl.read(d)
            assert {q.split(chr(92))[-1] for th, q in r['textures'] if q} <= set(OWN_TEX) | {
                q.split(chr(92))[-1] for q, _ in tex4}, r['textures']
            out += [(q.replace(P0, P).replace('em008_00', 'em008_01'), u, tex4[(q, u)]) for q, u in sorted(tex4)]
            d = d.replace(old, new)
            assert b'em008_00' not in d and [q for th, q in mrl.read(d)['textures']] == [
                q.replace('em008_00', 'em008_01') for th, q in r['textures']]
        else:
            assert b'em008_00' not in d, 'a GU MOD names a path'
        out.append((p.replace(P0, P).replace('em008_00', 'em008_01'), t, d))
    kinds = [t for _, t, _ in out]
    assert len(out) == len(OWN_TEX) + len(tex4) + 2 and \
        kinds.index(T['MRL']) > max(i for i, t in enumerate(kinds) if t == T['TEX'])
    notes.append('model: GU em008_00 MOD / MRL / textures under em008_01 paths (GU\'s entry order), albedo maps %s in '
                 'his 4U colours' % sorted(recoloured))
    return out


def parts_xfs(gu_xfs, groups, notes):
    """GU em008_00's parts states for his mesh groups (his 4U rows = em007's, asserted in shared_4u)"""
    r, states = emdata4u.parse_xfs_states(gu_xfs)
    data, nobj = emdata4u.xfs_states(states)
    assert data == gu_xfs[r:], 'XFS round trip differs: emdata4u.xfs_states no longer matches GU files'
    kept = [[(g, v) for g, v in st if g in groups] for st in states]
    unnamed = sorted(set(groups) - {g for st in states for g, _ in st} - set(HIDDEN_GROUPS))
    assert not unnamed, 'em008 groups without a GU state: %s' % unnamed
    kept[0] += [(g, 0) for g in HIDDEN_GROUPS if g in groups]
    data, nobj = emdata4u.xfs_states(kept)
    head = bytearray(gu_xfs[:r])
    struct.pack_into('<I', head, 8, nobj)
    dropped = sorted({g for st in states for g, _ in st} - set(groups))
    notes.append('parts states: %d (GU layout), groups dropped (not in em008): %s, hidden at spawn: %s' % (
        len(kept), dropped, [g for g in HIDDEN_GROUPS if g in groups]))
    return bytes(head) + data


def dt_merge(gu, c7, c8, kind, notes):
    """GU's file with 4U em008's value at every byte where the conversions of 4U em007 and em008 differ (Tigerstripe's
    rule; Black Gravios' dttune): GU retuned 4U Kut-Ku at other bytes only (asserted), so his values sit on GU's balance"""
    assert len(gu) == len(c7) == len(c8), (kind, 'sizes differ: convert both with --keep-ranges')
    delta = [i for i in range(len(gu)) if c7[i] != c8[i]]
    retuned = [i for i in range(len(gu)) if gu[i] != c7[i]]
    assert not set(delta) & set(retuned), (kind, 'GU retuned a byte where em007 and em008 differ: scale it',
                                           sorted(set(delta) & set(retuned)))
    out = bytearray(gu)
    for i in delta: out[i] = c8[i]
    notes.append('%s: GU em008_00 + %d bytes of 4U em007 -> em008 differences %s; GU\'s retunes of 4U Kut-Ku kept (%d '
                 'bytes)' % (kind, len(delta), [hex(i) for i in delta][:24], len(retuned)))
    return bytes(out), delta


def unconverted_blocks(data, notes):
    """his 4U values in the dttune blocks dt_convert does not convert (UNCONV_*), on GU's balance (Black Gravios' rule,
    the user's "MHGU level", 2026-11-29): a value GU kept from 4U em007 takes em008's, a GU-retuned one is scaled by
    em008 / em007 (rounded). Every 4U value is checked against GU's layout first."""
    import dt_convert
    e7, e8 = emdata4u.load_4u('em007')['etd'], emdata4u.load_4u('em008')['etd']
    out = bytearray(data)
    rule = lambda g, a, b: b if g == a else int(g * b / a + 0.5)
    kept = scaled = 0
    for w, at in UNCONV_U16.items():
        p = dt_convert.block_at(e7, 'etd', w)
        assert p == dt_convert.block_at(e8, 'etd', w)
        a, b = struct.unpack_from('<I', e7, p)[0], struct.unpack_from('<I', e8, p)[0]
        assert e7[p + 4:p + 12] == e8[p + 4:p + 12], ('etd word %d: more than its first value differs' % w)
        g = struct.unpack_from('<H', out, at)[0]
        assert g == a, ('etd word %d: GU %d is not 4U Kut-Ku\'s %d: check the layout' % (w, g, a))
        struct.pack_into('<H', out, at, rule(g, a, b))
        kept += 1
    for w, at in UNCONV_AT.items():
        p = dt_convert.block_at(e7, 'etd', w)
        assert p == dt_convert.block_at(e8, 'etd', w)
        a, b, g = e7[p:p + 12], e8[p:p + 12], out[at:at + 12]
        assert g[:2] == a[:2] == b[:2], ('etd word %d header' % w, g.hex(), a.hex())
        for i in range(2, 12):
            out[at + i] = rule(g[i], a[i], b[i])
            kept, scaled = kept + (g[i] == a[i]), scaled + (g[i] != a[i])
    w, at = UNCONV_TRAPS
    p7, p8 = dt_convert.block_at(e7, 'etd', w), dt_convert.block_at(e8, 'etd', w)
    for k, (q7, q8) in enumerate(zip(struct.unpack_from('<4I', e7, p7), struct.unpack_from('<4I', e8, p8))):
        a, b = struct.unpack_from('<4H', e7, q7), struct.unpack_from('<4H', e8, q8)
        assert a[3] == b[3] == 0, ('etd word %d kind %d: no pad' % (w, k))
        for j in range(3):
            o = at + 6 * k + 2 * j
            g = struct.unpack_from('<H', out, o)[0]
            assert g == a[j], ('etd word %d kind %d: GU %d is not 4U Kut-Ku\'s %d: check the layout' % (w, k, g, a[j]))
            struct.pack_into('<H', out, o, rule(g, a[j], b[j]))
            kept += 1
    notes.append('dt_tune: %d values not converted by dt_convert (etd words %s) set to his 4U values (%d where GU kept '
                 '4U Kut-Ku\'s, %d scaled from GU\'s retune); %d bytes differ from GU\'s' % (
                     kept + scaled, sorted(list(UNCONV_U16) + list(UNCONV_AT) + [w]), kept, scaled,
                     sum(x != y for x, y in zip(out, data))))
    return bytes(out)


def pel_ids(body):
    """record ids of a PEL list body (u8 path length, path, 2 bytes, 160 bytes: id at +0x30)"""
    ids, i = [], 0
    while i < len(body):
        L = body[i]
        ids.append(struct.unpack_from('<H', body, i + 1 + L + 2 + 0x30)[0])
        i += 1 + L + 2 + 160
    assert i == len(body), 'PEL list layout'
    return ids


def steppe_soil(notes):
    """RGBA area colour for the effects: the per-channel median of the 4U Ancestral Steppe areas' area_color_soil (his
    one 4U quest m00707 is there; Monoblos' dunes_soil rule on 4U stage 1)"""
    import ctr, efl4u2gu
    n, _ = ctr.main_ncch(efl4u2gu.ROM_4U)
    fs = n.romfs_reader()
    cols, ref_names = [], None
    for a in range(1, 11):
        p = '/loc/data/m01a%02d.arc' % a
        try:
            _, ents = arcpack.read(fs.read(p))
        except Exception:
            continue
        d = [d for p2, t, d in ents if p2 == 'stage\\m01d\\m01a%02dd\\sdl\\m01a%02dd-col' % (a, a)]
        if not d: continue
        names = re.findall(rb'[ -~]{4,}', d[0])
        ref_names = ref_names or names
        assert names == ref_names, 'm01a%02dd-col layout' % a
        cols.append([round(255 * x) for x in struct.unpack_from('<4f', d[0], 0xd0)])
    assert cols, 'no Ancestral Steppe area colour found'
    soil = bytes(sorted(c[i] for c in cols)[len(cols) // 2] for i in range(4))
    notes.append('effect area colour: Ancestral Steppe soil median %s (%d areas: %s)' % (tuple(soil), len(cols), cols))
    return soil


def effects(gu_pel_u, notes):
    """his effects -> ([(path, type, data)], {field: (path, type)}): PEL u = GU em008_00u + his 4U em008_1 records,
    a bank-4 PSL from 4U em008_4 (Monoblos' effects())"""
    import efl4u2gu
    T4 = efl4u2gu.T
    gu_lists = efl4u2gu.pel_lists(gu_pel_u)
    spec = dict(arc=SRC_4U, stage_unpacked=[], mef=MEF_4U, em_efl='effect\\efl\\em\\em008\\', groups=EFX_GROUPS,
                extra=[], lmts=[(P4 + 'mot\\em008_4', PSL4)], pel=PEL_U, soil=steppe_soil(notes), list2=gu_lists[2],
                hide_grey_models='chunks')   # issue #6: GU draws em008_000's grey rock chunks white (2026-11-29 test, 7/70)
    log = []
    out = efl4u2gu.effect_set(spec, log)
    mine_lists = efl4u2gu.pel_lists(out.pop((PEL_U, T4['PEL'])))
    mine, list2 = mine_lists[1], mine_lists[2]
    gu1 = pel_ids(gu_lists[1][1])
    assert not set(pel_ids(mine[1])) & set(gu1), 'PEL list-1 ids collide with GU\'s'
    assert list2 == gu_lists[2], 'PEL list 2 = GU\'s'
    pel = b'PEL\0' + struct.pack('<I', 15) + struct.pack('<I', gu_lists[0][0]) + gu_lists[0][1] + \
        struct.pack('<I', gu_lists[1][0] + mine[0]) + gu_lists[1][1] + mine[1] + \
        struct.pack('<I', list2[0]) + list2[1]
    lists = efl4u2gu.pel_lists(pel)
    assert pel_ids(lists[1][1]) == gu1 + pel_ids(mine[1]) and lists[2] == list2 and lists[0] == gu_lists[0], \
        'merged PEL u layout'
    assert (PSL4, T4['PSL']) in out, 'no bank-4 PSL'
    ents = [(p, t, d) for (p, t), d in out.items()] + [(PEL_U, T4['PEL'], pel)]
    notes.append('effects: PEL u = GU em008_00u (list 0: %d, list 1: %d, list 2: %d) + his 4U em008_1 records %s; PSL '
                 'bank 4 from 4U em008_4; banks 0..3 GU\'s; %d converted 4U files' % (
                     gu_lists[0][0], gu_lists[1][0], gu_lists[2][0], pel_ids(mine[1]), len(out) - 1))
    notes += ['  ' + l for l in log if not l.startswith('EFL ')]
    return ents, {17: (PEL_U, T4['PEL']), 22: (PSL4, T4['PSL'])}


def sound_call(gu, u4, bank4, notes):
    """his sound call (C): GU em008_00's 137 records + 4U em007's bank-4 records 4000, 4101..4107, which GU's file lacks
    (GU ships no Blue), so his bank-4 motions played silent (2026-11-29 test: 7/70). MSS (tools/snd4u2gu.py): header
    {'MSS\\0', version, flags << 24 | n, 0}, u16 index[512] @0x10 (0..n-1, then 0xffff), n x {u32 key = bank * 1000 +
    motion, u32 offset} @0x410 sorted by key, then the records (their event offsets are their own). His records are
    4U's bytes: the requests they name (1 2 3 21 48 64 65 78 104 112 114 116) are in GU's request file with 4U's
    entries (64 / 65: GU's own pitch word). Record +6 = the motion's last frame, as GU (120 of its 120 records with a
    motion; 4U writes 300); 4000 / 4107 (no motion) keep 300 as GU's record 0."""
    def parse(d):
        w = struct.unpack_from('<I', d, 8)[0]
        n = w & 0xFFFFFF
        pairs = [struct.unpack_from('<II', d, 0x410 + 8 * i) for i in range(n)]
        recs = {k: d[o:pairs[i + 1][1] if i + 1 < n else len(d)] for i, (k, o) in enumerate(pairs)}
        assert struct.unpack_from('<%dH' % n, d, 0x10) == tuple(range(n)), 'MSS index not 0..n-1'
        return w >> 24, recs
    flags, recs = parse(gu)
    _, recs4 = parse(u4)
    assert not any(k >= 4000 for k in recs), 'GU em008_00 has bank-4 sound records now'
    frames = {i: struct.unpack_from('<I', bank4, o + 8)[0] for i, o in enumerate(lmt.anims(bank4)) if o}
    for k in sorted(k for k in recs4 if k >= 4000):
        r = bytearray(recs4[k])
        assert struct.unpack_from('<H', r, 0)[0] == k and struct.unpack_from('<H', r, 6)[0] == 300, k
        if k % 1000 in frames:
            struct.pack_into('<H', r, 6, frames[k % 1000] - 1)
        recs[k] = bytes(r)
    keys = sorted(recs)
    assert len(keys) <= 512
    out = bytearray(gu[:8] + struct.pack('<II', flags << 24 | len(keys), 0))
    out += struct.pack('<512H', *(list(range(len(keys))) + [0xFFFF] * (512 - len(keys))))
    at = 0x410 + 8 * len(keys)
    for k in keys:
        out += struct.pack('<II', k, at)
        at += len(recs[k])
    out += b''.join(recs[k] for k in keys)
    assert parse(bytes(out))[1] == recs and bytes(out[:0x10])[:8] == gu[:8]
    notes.append('sound call: GU em008_00 (%d records) + 4U bank-4 records %s (+6 = last frame where a motion has it)' % (
        len(keys) - len([k for k in keys if k >= 4000]), [k for k in keys if k >= 4000]))
    return bytes(out)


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
    gfile = lambda k: G[ghash[fileid_entry(img, gman[k])]]          # GU em008_00's file of manifest field k
    shared_4u(S, notes)

    # ---- our own files
    own, ents = {}, []
    sys.path.insert(0, HERE)
    fm, tex4 = frenzy_model(rom, notes)
    G.update(fm)
    ents += gu_model(G, rom, notes, tex4)
    own[0] = (P + 'mod' + chr(92) + 'em008_01', T['MOD'])
    m4 = modlib.parse(G[(P0 + 'mod' + chr(92) + 'em008_00', T['MOD'])])
    groups = sorted({x['group'] for x in m4['mesh_list']})
    ents.append((P + 'mod\\em008_01', T['XFS'], parts_xfs(gfile(3), groups, notes)))
    own[3] = (P + 'mod\\em008_01', T['XFS'])
    assert gman[BANK4_FIELD] == -1, 'GU em008_00 has a motion list 4 now'
    own4 = S[(P4 + 'mot\\em008_4', T['LMT'])]
    ents.append((P + 'mot\\em008_01_4', T['LMT'], own4))
    own[BANK4_FIELD] = (P + 'mot\\em008_01_4', T['LMT'])
    notes.append('motions bank 4: 4U em008_4 (slots %s) in field %d' % (
        [i for i, o in enumerate(lmt.anims(own4)) if o], BANK4_FIELD))
    assert ghash[fileid_entry(img, gman[CALL_FIELD])] == ('sound\\call\\em\\em008', T_CALL), 'GU em008_00 sound call field'
    ents.append((P_CALL, T_CALL, sound_call(gfile(CALL_FIELD), S[(P4_CALL, T4_CALL)], own4, notes)))
    own[CALL_FIELD] = (P_CALL, T_CALL)
    conv = lambda d, f: open(os.path.join(DT_DIR, d, f), 'rb').read()
    for k, f, kind in ((33, 'dttune.bin', 'dt_tune'), (32, 'dtbase.bin', 'dt_base')):
        typ = ghash[fileid_entry(img, gman[k])][1]
        data, delta = dt_merge(gfile(k), conv('dt_em007_gu_ranges', f), conv('dt_em008_gu_ranges', f), kind, notes)
        if k == 32: assert tuple(delta) == DTBASE_OWN, ('dtbase deltas changed', delta)
        if k == 33: data = unconverted_blocks(data, notes)
        ents.append(('enemy\\%s\\em008_01_%s' % (kind, kind.replace('_', '')), typ, data))
        own[k] = ('enemy\\%s\\em008_01_%s' % (kind, kind.replace('_', '')), typ)
    assert gman[22] == -1, 'GU em008_00 has a bank-4 PSL now'
    files, fields = effects(gfile(17), notes)
    ents += files
    own.update(fields)
    # the frenzy aura and start effects (module/frenzy.c) in his PEL u; GU em008_00's arc has none of their files (C:
    # frenzy_arc.build asserts it for the frenzy package's em008_15)
    ents, aura_notes = frenzy_arc.add_aura('em008_01', 7, SRC_4U, ents)
    notes += aura_notes
    sys.path.insert(0, HERE)
    import hagi_em008_01                 # carves: 4U High tables in s2, G in s4, GU's filler in s0 / s1 / s3
    for k, data in hagi_em008_01.files().items():
        path, typ = 'enemy\\hagi\\hagi_s%d_em008_01' % (k - 46), ghash[fileid_entry(img, gman[k])][1]
        ents.append((path, typ, data))
        own[k] = (path, typ)
    notes.append('carves: 4U em008 High / G tables in hagi s2 / s4 (tools/hagi_em008_01.py)')
    import routes_native                 # his area files: the Ancestral Steppe from 4U em008's stage-1 data (OWN_LATE)
    files = {kind: gfile(k) for k, kind in AREA_KINDS.items()}
    area, _ = routes_native.area_files(rom, 8, S[('enemy\\em007\\data\\em007_cmd', 0x3AABBA02)], files,
                                       NATIVE_MAPS, 'em008_00', notes)
    for k, kind in AREA_KINDS.items():
        if area[kind] == files[kind]: continue
        typ = ghash[fileid_entry(img, gman[k])][1]
        ents.append(('enemy\\%s\\em008_01' % kind, typ, area[kind]))
        own[k] = ('enemy\\%s\\em008_01' % kind, typ)

    # ---- the shared GU em008_00 files: everything but what ours replace and em008_00's model (MOD, MRL, textures)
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
    notes.append('shared from em008_00: %d files kept, %d dropped (replaced or its model)' % (len(kept), len(drop)))

    # ---- manifest: own fields -> our IDs (field order: IDs only ever grow), the rest = em008_00's IDs
    new_files, manifest, src_of = [], list(gman), {}
    assert set(own) <= set(OWN_ORDER) | set(OWN_LATE), 'add new own fields at the end of OWN_LATE: %s' % (
        set(own) - set(OWN_ORDER) - set(OWN_LATE))
    for k in [k for k in OWN_ORDER + OWN_LATE if k in own]:
        fid = FILE_ID_BASE + len(new_files)
        assert fid <= FILE_ID_LAST, 'file IDs past the allocations.toml range: widen file_ids'
        new_files.append((fid,) + own[k])
        manifest[k] = fid
        src_of[k] = 'GU em008_00 model, albedo in his 4U colours' if k == 0 else \
                    'GU em008_00 parts states' if k == 3 else \
                    'GU em008_00 + 4U em007 bank-4 records' if k == CALL_FIELD else \
                    'GU em008_00 %s, map 11 from 4U em008\'s stage-1 data' % AREA_KINDS[k] if k in AREA_KINDS else \
                    'converted (4U em008)'
    for k in range(51):
        if k not in own and manifest[k] != -1: src_of[k] = 'shared (GU em008_00, its file ID)'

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
    json.dump(dict(monster='em008_01 (Blue Yian Kut-Ku)', id='0x%x' % ALLOC['em_id'],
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
