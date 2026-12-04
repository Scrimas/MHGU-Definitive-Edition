"""build_em004_01_arc.py : build nativeNX/arc/enemy/em004_01.arc (Ruby Basarios = GU Basarios variant 1, ID 0x104) + its
data file section FILE.

  build_em004_01_arc.py      build, verify, then write (paths in monsters/ruby_basarios/):
      romfs/nativeNX/arc/enemy/em004_01.arc
      tools/em004_01_manifest.json         (51 manifest fields, file IDs, sources)
      gen/FILE.sec                         (data file section FILE: manifest + file table, tools/portdata.py)

Layout = GU's own variant arcs (as monsters/black_gravios): the variant's own files under enemy\\em004\\em004_01\\..., the
files it shares with variant 0 under em004_00's paths and file IDs. GU's class uEm004_00 runs it (variant byte 1).
4U runs Ruby Basarios on Basarios' class and files (C, 2026-11-10): em039.arc ships em038's motions, camera, AI, sound
call, sounds and effect set byte for byte (em038.arc's files) and adds its own models, textures, effects (em039_*) and
MEF em039_1. First version (notes/plan.md): only what changes the look and the numbers is converted:
  own, converted from MH4U em039.arc:
      mod\\em004_01 (+ _tail) MOD + MRL    tools/mod4u2gu.py; MRL from GU templates (tools/mrl_build.py)
      mod\\em004_01_NN_BM (+A)             albedo (BC3) + GU specular map from its alpha (no normal maps: DEVIATION)
      mod\\em004_01 XFS                    GU em004_00's parts states for em039's mesh groups
      dt_tune\\em004_01_dttune             GU em004_00's with 4U em039's values where 4U em038 and em039 differ
      hagi\\hagi_s0..s4_em004_01           carves: 4U High tables in s2, G in s4, GU's filler in s0 / s1 / s3
  shared, GU em004_00 (original paths + file IDs): motions, camera, sound, effects (PEL, PSL), AI table (GU's own
      rewrite: 4U's own em039 differences are NOT in), shells, attack / hit / body data, dtbase, dtbparts, area data.
Known deviations (notes/plan.md): AI = GU Basarios', effects = GU Basarios', no normal maps, 4U em039's emd word-32
colour table not ported.
Inputs besides the arcs: dump/converted/em039/dt_em038/ and dt_em039/ (build.py step dt: tools/dt_convert.py, donor
em004_00).
"""
import json, os, re, struct, sys, zlib
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
MON = os.path.dirname(HERE)                         # monsters/ruby_basarios
ROOT = os.path.dirname(os.path.dirname(MON))
sys.path.insert(0, os.path.join(ROOT, 'tools'))     # core converters + paths.py
import paths
sys.path.insert(0, paths.GU_PY)
from romfs import RomFS
import alloc, arcpack, emdata4u, mod as modlib, mod4u2gu, mrl, mrl_anim, mrl_build, portdata, tex

NAME = 'ruby_basarios'
ALLOC = alloc.monster(NAME)
FILE_ID_BASE, FILE_ID_LAST = ALLOC['file_ids']      # IDs served by the module (allocations.toml)
SRC_4U = os.path.join(ROOT, 'dump/romfs/data/em039.arc')
SRC_4U_BASARIOS = os.path.join(ROOT, 'dump/romfs/data/em038.arc')
GU_ARC = '/nativeNX/arc/enemy/em004_00.arc'
OUT_ARC = os.path.join(MON, 'romfs/nativeNX/arc/enemy/em004_01.arc')
OUT_JSON = os.path.join(HERE, 'em004_01_manifest.json')
FILES_TABLE = 0x1732A68          # registry index -> manifest (51 x s32 file IDs)
FILEID_TABLE = 0x15A0CE0         # file ID -> (path hash, type hash), 8 B, entry = ID
T = dict(MOD=0x58A15856, MRL=0x2749C8A8, TEX=0x241F5DEB, XFS=0x7CD0E77E)
P4 = 'enemy\\em039\\'            # 4U Ruby Basarios' own paths
P0 = 'enemy\\em004\\em004_00\\'  # GU variant 0
P = 'enemy\\em004\\em004_01\\'   # ours
# manifest fields with our own file: IDs are given in this order (append only: IDs never move once shipped)
OWN_ORDER = [0, 1, 3, 33, 46, 47, 48, 49, 50, 37, 17, 18, 19, 20, 21, 22]
DT_DIR = os.path.join(ROOT, 'dump/converted/em039')           # build.py step dt
MODELS = (('em039', 'em004_01', 0), ('em039_tail', 'em004_01_tail', 1))    # 4U name, ours, manifest field
# Material type (MRL w6 bits 21-28) = the 'mNN' of the 4U name (GU em004_00's materials carry 4U's names; G: as Black
# Gravios', checked by the asserts below where the names are readable)
MTYPE = {}
HIDDEN_GROUPS = (50,)       # 4U's Frenzy eye + virus overlay: GU has no state for it, switched off in the model (hide_meshes)
RANGE_WORDS = (10, 11)      # dttune AI distance ranges (tools/dt_convert.py RANGES)


def phash(path):
    return zlib.crc32(path.encode('ascii')) ^ 0xFFFFFFFF


def manifest_of(img, index):
    return list(struct.unpack_from('<51i', img, struct.unpack_from('<I', img, FILES_TABLE + 4 * index)[0]))


def fileid_entry(img, fid):
    return struct.unpack_from('<II', img, FILEID_TABLE + 8 * fid)


def hide_meshes(mod_bytes, groups, notes, name):
    """clear the mesh table's 'visible' bit (data1 bit 0, +8 of a 48-byte mesh record) of every mesh in `groups`.
    First test (2026-11-10): the XFS base state (parts_xfs) did not hide 4U's Frenzy group 50 (eye + virus overlay,
    black jagged patches on the neck and belly in game), so its meshes are switched off in the model itself; whether
    GU's drawer honours the bit is what the next game test shows (G)."""
    m = modlib.parse(mod_bytes)
    out = bytearray(mod_bytes)
    hit = [i for i, x in enumerate(m['mesh_list']) if x['group'] in groups]
    for i in hit:
        o = m['offsets']['meshes'] + 48 * i + 8
        struct.pack_into('<I', out, o, struct.unpack_from('<I', out, o)[0] & ~1)
    assert [x['visible'] for x in modlib.parse(bytes(out))['mesh_list']] == \
        [0 if i in hit else 1 for i in range(len(m['mesh_list']))]
    if hit: notes.append('%s: meshes %s (groups %s) have visible = 0' % (name, hit, list(groups)))
    return bytes(out)


# 0.5.2 HD textures (the user's approval of the previews, 2026-11-30): albedo maps from tools/hdtex_em004_01.py (GU
# em004_00's HD Basarios map where Ruby equals 4U Basarios, a Lanczos x4 of his own map elsewhere
# since 0.5.9, Real-ESRGAN before), and GU em004_00's own
# HD normal + specular maps for the materials 4U normal-maps (C: GU's maps are 4U em038's layout at 4x).
HD_DIR = os.path.join(ROOT, 'dump', 'converted', 'em039', 'hd')
HD = {'em039_01_BM': 'hd_01_BM.png', 'em039_02_BM': 'hd_02_BM.png'}
GU_NM = {'em039_01_NM_MIRROR': 'em004_00_01_NM_MIRROR', 'em039_02_NM_MIRROR': 'em004_00_02_NM_MIRROR'}
# 4U alpha-tested BSSolid materials (MRL w7 bit 24: his wing / grass map 02, ref 128 as GU Basarios') on GU Basarios' own
# alpha-tested wing material (em004_00 mat 2 = 42556506, w7 0x8d958000): 'solid_nm' ignored the cutout, so the grass's
# clear texels drew black (the user's test, 2026-11-30)
assert mrl_build.TEMPLATES['solid_nm_at'] == (GU_ARC, P0 + 'mod\\em004_00', 2), 'tools/mrl_build.py solid_nm_at'
_GU_TEX = {}


def gu_textures(rom):
    if not _GU_TEX:
        _GU_TEX.update({n.split('\\')[-1]: d for n, t, d in arcpack.read(rom.read(GU_ARC))[1] if t == T['TEX']})
    return _GU_TEX


def decode_albedo(S, src):
    name = src.split('\\')[-1]
    if name not in HD: return tex.decode(S[(src, T['TEX'])])
    p = os.path.join(HD_DIR, HD[name])
    if not os.path.exists(p): sys.exit('%s missing: run build.py hdtex first' % p)
    from PIL import Image
    return np.ascontiguousarray(np.asarray(Image.open(p).convert('RGBA')))


def textures(S, r4, slots, out, gu_tex, spec_type=1, rom=None):
    """the GU texture paths of one 4U material's albedo / normal maps (converted on first use into `out`), the rules of
    monoblos' textures(): albedo -> BC3 + its '+A' specular map in R, G, B (alpha 255; the 4U specular mask = the BM alpha
    for iMaterialStdSpecularMaskType 1, the normal map's left half alpha for type 2), normal map -> BC5.
    0.5.2: a 4U normal map GU Basarios has in HD (GU_NM) -> GU's normal map and its '+A' specular map, byte for byte;
    the albedo then is the HD one (decode_albedo), shared with the other materials."""
    paths_of = {}
    nm = slots.get('tNormalMap') if spec_type == 2 else None
    nm_src = r4['textures'][nm - 1][1] if nm else None
    if nm_src and nm_src.split('\\')[-1] in GU_NM:
        g = GU_NM[nm_src.split('\\')[-1]]
        src = r4['textures'][slots['tAlbedoMap'] - 1][1]
        if src not in gu_tex:
            textures(S, r4, {'tAlbedoMap': slots['tAlbedoMap']}, out, gu_tex, 1)
        paths_of['tAlbedoMap'] = gu_tex[src]
        for suffix, slot in (('', 'tNormalMap'), ('+A', 'tSpecularMap')):
            if ('gu', g + suffix) not in gu_tex:
                path = P + 'mod\\em004_01_' + g.split('em004_00_')[-1] + suffix
                out.append((path, T['TEX'], gu_textures(rom)[g + suffix]))
                gu_tex[('gu', g + suffix)] = path
            paths_of[slot] = gu_tex[('gu', g + suffix)]
        return paths_of
    for slot, v in slots.items():
        if not v: continue
        src = r4['textures'][v - 1][1]
        name = src.split('\\')[-1]
        if slot == 'tAlbedoMap' and src in gu_tex and gu_tex[('spec', src)] != nm_src:
            # another material (the eye) shares this albedo but wants another specular mask: its own copy
            src_key, name = src + '|' + str(nm_src), name + '_s2'
        else:
            src_key = src
        if src_key not in gu_tex:
            t = decode_albedo(S, src) if slot == 'tAlbedoMap' else tex.decode(S[(src, T['TEX'])])
            path = P +'mod\\em004_01_' + name.split('em039_')[-1]
            if slot == 'tAlbedoMap':
                m = t[..., 3]
                if nm_src:
                    n = tex.decode(S[(nm_src, T['TEX'])])
                    assert n.shape[0] == t.shape[0] and n.shape[1] == 2 * t.shape[1], (src, nm_src, n.shape, t.shape)
                    m = n[:, :t.shape[1], 3]
                s = np.empty_like(t); s[..., 0] = s[..., 1] = s[..., 2] = m; s[..., 3] = 255
                out += [(path, T['TEX'], tex.encode_gu(t, 'bc3')), (path + '+A', T['TEX'], tex.encode_gu(s, 'bc3'))]
                gu_tex[('spec', src_key)] = nm_src
            else:
                out.append((path, T['TEX'], tex.encode_gu(t, 'bc5')))
            gu_tex[src_key] = path
        paths_of[slot] = gu_tex[src_key]
        if slot == 'tAlbedoMap':
            paths_of['tSpecularMap'] = gu_tex[src_key] + '+A'
    return paths_of


def model(S, rom, src_name, dst_name, gu_tex, notes):
    """one em039 MOD + MRL (+ the textures it is the first to use) -> [(path, type, data)], the parsed 4U MOD.
    Templates as monoblos': blended -> 'add', normal-mapped -> 'solid_nm', emissive (4U CBMaterialStd emission > 0,
    diffuse 0) -> 'unlit', else 'solid'. (0.1.0 had no normal maps and put a lit tExtendMap material on 'solid_sphere'.)
    MRL before MOD, as in GU's arcs."""
    d4 = S[(P4 + 'mod\\' + src_name, T['MOD'])]
    m4, r4 = modlib.parse(d4), mrl.read(S[(P4 + 'mod\\' + src_name, T['MRL'])])
    out, tex_paths, tex_index, mats = [], [], {}, []
    for mname in m4['material_names']:
        mm = [x for x in r4['mats'] if x['name'] == mrl_build.name_hash(mname)]
        assert len(mm) == 1, (src_name, mname)
        mm = mm[0]
        states = [s for s in mm['states'] if s]
        std = [v for n, t, v in mm['params'] if t == 1 and n == 'CBMaterialStd']
        spec_at = mrl.cb_layout(0x20, 'CBMaterialStd')['iMaterialStdSpecularMaskType'][0]
        spec_type = struct.unpack_from('<I', mm['block'], std[0] + 4 * spec_at)[0] if std else 1
        assert spec_type in (0, 1, 2), (mname, spec_type)
        gp = textures(S, r4, {n: v for n, _, v in mm['params'] if n in ('tAlbedoMap', 'tNormalMap')}, out, gu_tex,
                      spec_type, rom)
        slots = {}
        for slot, path in gp.items():
            if path not in tex_index:
                tex_paths.append(path); tex_index[path] = len(tex_paths)
            slots[slot] = tex_index[path]
        e = struct.unpack_from('<8f', mm['block'], 0x60)         # emission rgba, diffuse rgba
        emissive = max(e[0:3]) > 0 and max(e[4:7]) == 0
        key = 'add' if 'BSAddAlpha' in states or 'BSBlendAlpha' in states else               ('solid_nm' if 'tNormalMap' in slots else 'unlit' if emissive else 'solid')
        extra = dict(mtype=MTYPE.get(mname, int(re.search(r'_m(\d\d)_', mname).group(1))),
                     bias=(mm['words'][7] >> 16) & 0xF)
        if key == 'solid_nm' and mm['words'][7] & mrl_build.W7_ALPHATEST and 'BSSolid' in states:   # 0.5.2: 4U alpha test
            key, extra['alpha_ref'] = 'solid_nm_at', (mm['words'][7] >> 8) & 0xFF
        mats.append((mname, key, slots, [s for s in states if s.startswith('RS')], {}, extra))
        notes.append('%s material %s: template %s, type %d, %s, 4U specular mask type %d' % (
            dst_name, mname, key, extra['mtype'], sorted(p.split('\\')[-1] for p in gp.values()), spec_type))
    mod_bytes = hide_meshes(mod4u2gu.convert(d4), HIDDEN_GROUPS, notes, dst_name)
    mrl_bytes = mrl_build.build(rom, mats, tex_paths)
    assert [m[0] for m in mats] == modlib.parse(mod_bytes)['material_names'], 'MOD / MRL material lists differ'
    out += [(P + 'mod\\' + dst_name, T['MRL'], mrl_bytes), (P + 'mod\\' + dst_name, T['MOD'], mod_bytes)]
    return out, m4


def parts_xfs(gu_xfs, groups, notes):
    """GU em004_00's parts states (rMonsterPartsManager XFS) for em039's mesh groups: GU's states name 4U's group
    numbers; groups em039 lacks are dropped, groups GU names nowhere stay hidden in the base state (as Black Gravios')"""
    r, states = emdata4u.parse_xfs_states(gu_xfs)
    data, nobj = emdata4u.xfs_states(states)
    assert data == gu_xfs[r:], 'XFS round trip differs: emdata4u.xfs_states no longer matches GU files'
    kept = [[(g, v) for g, v in st if g in groups] for st in states]
    unnamed = sorted(set(groups) - {g for st in states for g, _ in st})
    hidden = tuple(unnamed)
    kept[0] += [(g, 0) for g in hidden]
    data, nobj = emdata4u.xfs_states(kept)
    head = bytearray(gu_xfs[:r])
    struct.pack_into('<I', head, 8, nobj)
    dropped = sorted({g for st in states for g, _ in st} - set(groups))
    notes.append('parts states: %d (GU layout), groups dropped (not in em039): %s, hidden at spawn (no GU state): %s' % (
        len(kept), dropped, list(hidden)))
    return bytes(head) + data


def shared_4u(S, notes):
    """assert what lets every non-model file stay GU Basarios': em039.arc's em038 / em040 files equal em038.arc's, and
    the 4U attack / hit / body data of em038 and em039 are equal"""
    _, s38 = arcpack.read(open(SRC_4U_BASARIOS, 'rb').read())
    g38 = {(p, t): d for p, t, d in s38}
    shared = [(k, d) for k, d in S.items() if 'em039' not in k[0]]
    assert shared and all(g38.get(k) == d for k, d in shared), 'em039.arc no longer ships em038.arc\'s files'
    own = sorted({p for p, t in S if 'em039' in p})
    d38, d39 = emdata4u.load_4u('em038'), emdata4u.load_4u('em039')
    for name, conv in (('attackdata', lambda d: emdata4u.attackdata(d['etd'])),
                       ('hitsize', lambda d: emdata4u.hitsize(d['etd'])),
                       ('bodydata', lambda d: emdata4u.bodydata(d['emd'], 8))):
        assert conv(d38) == conv(d39), name + ' of em038 and em039 differ: convert it too'
    notes.append('4U em039.arc: %d files = em038.arc\'s (motions, camera, AI, sound, effects), own: %s; '
                 'attackdata / hitsize / bodydata = em038\'s' % (len(shared), own))


# AI table (notes/plan.md "His AI"). 4U's em038_cmd (em039.arc ships it) serves em 38 / 39 / 41 / 115 through EMC op 0x46
# blocks (a switch on the em number); em 39 differs from em 38 in two scripts only (C, tokens compared below):
#   g0 s2 (top selector): the rank picks (op 0x6a case 6 / 5 / 2 and else) 0x12 / 0x10 / 0x03 -> 0x13 / 0x11 / 0x0b
#   g1 s7: em 38 always 7/6, em 39 at rank 5 (G) 7/81, else 7/6 (4U 0x805000 = 0x802124 with r2 = 1; 7/6 = r2 0)
# GU em004_00's table is GU's rewrite of em038_cmd (op 0x46 -> op 0x91 with case 4 = Basarios), and its g0 s11 s16 s17 s18
# s19 equal 4U's (asserted). So his table = GU's with those two scripts changed; GU's body for em 4 sits between the
# op-0x91 case 4 and the else (cmdtbl asserts the layout).
EMC_LEN_TABLE, EMC_LEN_COUNT = 0x1732c8c, 167
RANK_PICK = {0x12: 0x13, 0x10: 0x11, 0x03: 0x0b}        # g0 s2: selector number em 38 -> em 39 (by 4U's two blocks)


def emc_tokens(s, lens):
    """a script's instructions, by GU's length table (an op past the table = the end, 0xff)"""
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
    """the script with every em-switch block (4U op 0x46) reduced to em's body (its case, else the else)"""
    out, frames = bytearray(), []                   # per open block: [taking, taken]
    for t in emc_tokens(s, lens):
        if t[0] == op:
            if t[1] == 0x00: frames.append([False, False])
            elif t[1] == 0x01: frames[-1][0] = t[2] == em and not frames[-1][1]; frames[-1][1] |= frames[-1][0]
            elif t[1] == 0x02: frames[-1][0] = not frames[-1][1]; frames[-1][1] = True
            else: frames.pop()
            continue
        if all(f[0] for f in frames): out += t
    assert not frames, 'unbalanced em-switch block'
    return bytes(out)


def cmdtbl(d4, gu, img, notes):
    """GU em004_00's AI table with 4U em 39's two differences from em 38 (see above) -> EMC bytes"""
    import emc
    lens = img[EMC_LEN_TABLE:EMC_LEN_TABLE + EMC_LEN_COUNT]
    ver, u4 = emc.parse(d4)
    _, g = emc.parse(gu)
    assert len(u4) == 23 and len(g) == 21, 'EMC group layout changed'
    diff = [(gi, k) for gi, grp in enumerate(u4) for k, s in enumerate(grp)
            if emc_em_only(s, 38, lens) != emc_em_only(s, 39, lens)]
    assert diff == [(0, 2), (1, 7)], ('4U em 39 differs from em 38 in other scripts', diff)
    for k in (3, 11, 16, 17, 18, 19):                 # the selectors his picks name exist in GU as 4U's
        assert emc_em_only(u4[0][k], 38, lens) == g[0][k], ('GU g0 s%d is not 4U\'s' % k)
    # g0 s2: 4U's em 39 body must be 4U's em 38 body with RANK_PICK applied to the rank picks (op 0x20 = run selector)
    t38, t39 = (emc_tokens(emc_em_only(u4[0][2], e, lens), lens) for e in (38, 39))
    assert len(t38) == len(t39)
    for a, b in zip(t38, t39):
        assert a == b or (a[0] == b[0] == 0x20 and RANK_PICK.get(a[1]) == b[1]), ('g0 s2 differs elsewhere', a, b)
    # GU's script: inside its em-4 body (op 0x91 case 4 .. next 0x91 case / else) apply the same picks
    toks, out, inside = emc_tokens(g[0][2], lens), [], False
    n = 0
    for t in toks:
        if t[0] == 0x91 and t[1] == 0x01: inside = t[2] == 4
        elif t[0] == 0x91 and t[1] in (0x02, 0xff): inside = False
        if inside and t[0] == 0x20 and t[1] in RANK_PICK:
            t = bytes([0x20, RANK_PICK[t[1]]]); n += 1
        out.append(t)
    assert n == 4, ('GU g0 s2 em-4 body: expected 4 rank picks', n)         # case 6, case 5, case 2 and the else
    g02 = b''.join(out)
    # g1 s7: GU's = turn-away wrap (op 0x83) around scripts 2 / 9 and 7/6; 4U's em 39 = rank switch around 7/81 / 7/6
    assert emc_em_only(u4[1][7], 39, lens) == bytes.fromhex('6a006a0105000751' '6a02000706' '6aff' 'ff'), '4U g1 s7 em 39'
    old = bytes.fromhex('8302000706' '83ff' 'ff')
    assert g[1][7].endswith(old), 'GU g1 s7 layout'
    g17 = g[1][7][:-len(old)] + bytes.fromhex('8302' '6a006a0105000751' '6a02000706' '6aff' '83ff' 'ff')
    out = [list(x) for x in g]
    out[0][2], out[1][7] = g02, g17
    # g1 s59 (0.4.4, the rock volley): 4U's script, the same for em 38 and em 39 (no 0x46 case in it), which GU emptied (`a6 ff`); GU's g0 s17
    # and s19 are 4U's and still call it (C). Every op of it is one GU's own em004_00 table uses, and every native but the six volley actions
    # 7/75 7/76 7/82..7/85 is one GU's table names: those six reach GU's handler d2d194 (r1 kept, plans of both Gravios ports, C).
    s59 = emc_em_only(u4[1][59], 39, lens)
    assert s59 == emc_em_only(u4[1][59], 38, lens) and g[1][59] == bytes.fromhex('a6ff'), 'g1 s59 changed'
    assert all(59 in emc.refs(g[0][k])[1] for k in (17, 19)), "GU g0 s17 / s19 no longer call g1 s59"
    gu_ops = {t[0] for grp in g for s in grp for t in emc_tokens(s, lens)}
    assert {t[0] for t in emc_tokens(s59, lens)} <= gu_ops, '4U g1 s59 has an op GU em004_00 never uses'
    volley = {(7, n) for n in (75, 76, 82, 83, 84, 85)}
    gu_nat = {x for grp in g for s in grp for x in emc.refs(s)[0]}
    assert set(emc.refs(s59)[0]) - gu_nat == volley, ('4U g1 s59 natives', set(emc.refs(s59)[0]) - gu_nat)
    out[1][59] = s59
    # g1 s35 / s44 / s45 (0.5.3, Basarios' rock throw 7/28 7/31 7/32 7/33 / 7/42 7/43 / 7/44 7/45): 4U's scripts, the same for em 38 and 39,
    # which GU emptied (`a6 ff`) while its g0 s11 s12 (s17 s19 for s35 / s44) still call them; the eight reach GU's d2d3a0 (d300d0 / d300e4)
    throw = {(7, n) for n in (28, 31, 32, 33, 42, 43, 44, 45)}
    for k in (35, 44, 45):
        s = emc_em_only(u4[1][k], 39, lens)
        assert s == emc_em_only(u4[1][k], 38, lens) and g[1][k] == bytes.fromhex('a6ff'), ('g1 s%d changed' % k)
        assert any(k in emc.refs(g[0][j])[1] for j in (11, 12)), ('GU g0 s11 / s12 no longer call g1 s%d' % k)
        assert {t[0] for t in emc_tokens(s, lens)} <= gu_ops, ('4U g1 s%d has an op GU em004_00 never uses' % k)
        assert set(emc.refs(s)[0]) - gu_nat <= throw, ('4U g1 s%d natives' % k, set(emc.refs(s)[0]) - gu_nat)
        out[1][k] = s
    notes.append('AI table: 4U\'s g1 s35 s44 s45 (Basarios\' rock throw 7/28 7/31 7/32 7/33 7/42 7/43 7/44 7/45; GU had emptied them)')
    # 0.5.6 (move audit): 4U's g6 s0 and the head of g0 s2 run `01 00 05 08 00` then 3/7 before 3/1 (the same for em 38 and 39); GU cut
    # both tokens there. GU keeps 3/7's handler (cat-3 table d2a95c[7] -> d29e6c, motion 0x165 = bank 1 #101, present in GU Basarios'
    # em005_00_1, C), so they go back. Not restored (C): 1/38 / 1/41 (4U g16 s0; GU deleted group 16 and its cat-1 table d28594 sends both
    # to the default), 7/57 / 7/58 (4U g1 s39 via s42: the beam plays motion 0x43c, which neither 4U's em038_4 nor GU's em004_00_4 has:
    # Basarios never beams), 7/79 / 7/80 (g1 s60 / s61: no script reaches them for em 39).
    cut, back = bytes.fromhex('0c0101' '000301'), bytes.fromhex('0c0101' '0100050800' '000307' '000301')
    g60 = emc_em_only(u4[6][0], 39, lens)
    assert g60 == emc_em_only(u4[6][0], 38, lens) and g60 == g[6][0].replace(cut, back) and g[6][0].count(cut) == 1, '4U / GU g6 s0'
    out[6][0] = g60
    head4 = emc_em_only(u4[0][2], 39, lens)
    assert out[0][2].count(cut) == 1 and out[0][2].index(cut) < 16 and head4[:out[0][2].index(cut) + len(back)].endswith(back), 'g0 s2 head'
    out[0][2] = out[0][2].replace(cut, back)
    notes.append('AI table: 4U\'s 3/7 before 3/1 in g6 s0 and g0 s2 (GU had cut it)')
    notes.append('AI table: GU em004_00\'s with 4U em 39\'s g0 s2 rank picks %s, g1 s7 (rank 5: 7/81, else 7/6) and 4U\'s g1 s59 '
                 '(%d B: rank 5 the volley 7/75 7/76 7/82..7/85, rank 2 7/27 7/40 7/41, else 7/27; GU had emptied it)' % (
                     {hex(a): hex(b) for a, b in RANK_PICK.items()}, len(s59)))
    return emc.build(out, ver)


def volcano_soil(notes):
    """RGBA area colour for the effects: the per-channel median of the 4U Volcanic Hollow hunting areas'
    area_color_soil (stage\\m15d\\m15aNNd\\sdl\\m15aNNd-col, areas 1..10; layout as the Battlequarters' m19a03d-col,
    colour at +0xd0), as Tigerstripe's dunes_soil. GU has no area tint: one colour is baked in."""
    import ctr, efl4u2gu
    m19 = os.path.join(ROOT, 'dump/m19_unpacked/m19a03/stage/m19d/m19a03d/sdl/m19a03d-col.4c0db839')
    ref = open(m19, 'rb').read()
    names = re.findall(rb'[ -~]{4,}', ref)
    n, _ = ctr.main_ncch(efl4u2gu.ROM_4U)
    fs = n.romfs_reader()
    cols = []
    for a in range(1, 11):
        _, ents = arcpack.read(fs.read('/loc/data/m15a%02d.arc' % a))
        d = [d for p, t, d in ents if p == 'stage\\m15d\\m15a%02dd\\sdl\\m15a%02dd-col' % (a, a)][0]
        assert len(d) == len(ref) and re.findall(rb'[ -~]{4,}', d) == names, 'm15a%02dd-col layout' % a
        cols.append([round(255 * x) for x in struct.unpack_from('<4f', d, 0xd0)])
    soil = bytes(sorted(c[i] for c in cols)[len(cols) // 2] for i in range(4))
    notes.append('effect area colour: Volcanic Hollow soil median %s (areas 1..10: %s)' % (tuple(soil), cols))
    return soil


def pel_ids(body):
    """record ids of a PEL list body (u8 path length, path, 2 bytes, 160 bytes: id at +0x30)"""
    ids, i = [], 0
    while i < len(body):
        L = body[i]
        ids.append(struct.unpack_from('<H', body, i + 1 + L + 2 + 0x30)[0])
        i += 1 + L + 2 + 160
    assert i == len(body), 'PEL list layout'
    return ids


def psl_4u(gu, lmt4, lmt_gu, known, bank):
    """GU's PSL with 4U's slots in every motion GU gives no effect slot, whose 4U events name a record in `known` and
    whose GU frame count is 4U's: that entry's data becomes the 4U slots (kind EFX_KIND, 4U slot numbers) and 4U's runs
    (efl4u2gu build_psl's rules: GU's runs total frames - 1); every other entry stays GU's. GU's file stays as it is:
    a replaced entry gets a new data block (and a new 16-byte entry where GU has none) appended at the end, its offsets patched (GU layout:
    'PSL\\0', u16 2, u16 n, n entry offsets; entry {u32 frames, u16 0, u8 32, u8 0, u32 data, u32 0..3 (meaning G; 0 in
    efl4u2gu's PSLs and ours)}; data {u32 slot mask, u16 id[32], u32 kind[32], u32 0[32], u32 runs, u32 run offset};
    runs {u32 event bits, u32 frames}). -> (bytes, replaced, retimed by GU (kept), with GU's effects (kept))"""
    import efl4u2gu
    out = bytearray(gu)
    assert out[:4] == b'PSL\0' and struct.unpack_from('<H', out, 4)[0] == 2
    n = struct.unpack_from('<H', out, 6)[0]
    ev4, evg = efl4u2gu.lmt_events(lmt4), efl4u2gu.lmt_events(lmt_gu)
    assert n <= len(evg), ('PSL / motion list sizes', bank)         # GU's bank 0: 120 motions, PSL 105
    replaced, retimed, shared = [], [], []
    for e in ev4:
        if not e or not e[2]: continue
        i, frames4, remap, evs4 = e
        mine = [(k, r) for k, r in enumerate(remap) if r and r in known]     # 0 = an empty slot (em040_0 has an id 0)
        if not mine: continue
        g = struct.unpack_from('<I', gu, 8 + 4 * i)[0] if i < n else 0
        if g and struct.unpack_from('<I', gu, struct.unpack_from('<I', gu, g + 8)[0])[0]:
            shared.append(i); continue           # GU's Gravios plays effects in it: GU's stay
        frames = evg[i][1] if evg[i] else None
        if frames != frames4 or i >= n:          # GU retimed it, or GU's PSL ends before it (bank 3: 123 motions, 122)
            retimed.append(i); continue
        o = struct.unpack_from('<I', out, 8 + 4 * i)[0]
        if o:
            assert struct.unpack_from('<IHBB', out, o) == (frames, 0, 32, 0), ('PSL entry', bank, i)
        mask, ids, kinds = 0, [0] * 32, [0] * 32
        for k, r in mine:
            mask |= 1 << k; ids[k] = r; kinds[k] = EFX_KIND
        per = [b & mask for b, f in evs4 for _ in range(f)][:frames - 1]          # GU's runs end one frame earlier
        assert len(per) == frames - 1, ('4U runs', bank, i)
        psl_put(out, i, frames, mask, ids, kinds, per)
        replaced.append(i)
    return bytes(out), replaced, retimed, shared


def psl_put(out, i, frames, mask, ids, kinds, per):
    """entry i of the PSL bytearray out -> a new data block (slot mask, ids, kinds, per-frame bits `per`, frames - 1
    of them) appended at the end; a new 16-byte entry where the file has none (psl_4u's layout)"""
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




# Effects (notes/plan.md "0.3.0 effects"). 4U em039.arc loads em038's MEF em038_0 (Basarios' records, ids 0..1032, on em038's
# EFLs and the qe families) and its own em039_1 (28 records, ids 2004..3001: em038's EFL files 2 / 13 / 15 / 200 / 201 /
# 203 / 204 with other parameters, and his own em039_000); the shared em038 motions name both sets in their event group 2
# (in em038.arc the 20xx ids have no record, so only Ruby Basarios plays them, C). Every conditioned record carries a
# condition bit (MEF byte 0; module/em004_01_fx.c gates them, its table asserted below). The rule of Black Gravios (user,
# 2026-11-02): a move GU's own Basarios has keeps GU's effects, 4U's records only where GU has none (psl_4u). PEL u list 1 =
# GU em004_00u's + the converted 4U records, PEL list 2 (the class posts) GU's unchanged.
PEL_U = 'effect\\pel\\em\\em004_01u'
PSL = 'effect\\psl\\enemy\\em004\\em004_01\\mot\\em004_01_%d'
MEF_4U = 'effect\\mef\\em\\em038_0'
MEF_OWN = 'effect\\mef\\em\\em039_1'
EFX_GROUPS = {38: 'effect\\efl\\em\\em038\\em038_%03d', 39: 'effect\\efl\\em\\em039\\em039_%03d'}
EFX_GROUPS.update({g: 'effect\\efl\\qe\\qe%03d\\qe%03d_%%03d' % (g, g) for g in (0, 6, 8, 13)})
EFX_BANKS = (0, 1, 2, 3, 4)     # motion lists: manifest fields 4 + bank (GU's motions), PSL fields 18 + bank (ours)
EFX_KIND = 4                    # PSL slot kind of PEL u list 1
P40 = 'enemy\\em040\\'          # the motions em039.arc ships (em038.arc's: byte-equal, asserted by shared_4u)

# ---- the 7/81 shells (notes/plan.md "7/81 shells"; module/em004_01_shell.c). 4U uShell012 subtype 14 = the rock shot (record 13 of
# the uShell012 attack table 0x1028958, volume 10 = bone 1001 capsule r 130), and its landing blast = uShell003 subtype 90 (record 90 of
# 0x101f230, volume 71 = a sphere r 220 at the shell). GU has no class for either: the module's own class runs them on GU's em004_00
# shell01 family (4U uShell003, 2 entries): two entries appended to its hitdata / hitsize files (the Tidal Najarala jet's technique,
# monsters/tidal_najarala/tools/build_em068_01_arc.py shell_data). Effects: 4U table 0x1027488 row 14 = (group 49, file 29) = em039_006
# in flight, 0x10278d8 row 14 = (49, 25) = em039_001 at the landing: two PEL list-2 records posted by the module.
FAM01 = 'shell\\em\\em004_00_shell01\\em004_00_01'
HDS_T, HTS_T = 0x4EB68CEE, 0x5653C1B0
U012_VOL, U012_REC = 0x1028904, 0x1028904 + 84
U003_VOL, U003_REC = 0x101efbc, 0x101f230
SHOT_RECORD, SHOT_VOLUME, BLAST_RECORD, BLAST_VOLUME = 13, 10, 90, 71
GU_HDS_1C_SHOT = 6              # 4U byte 0x1c = 0: the rule of the earlier ports (stygian build_em057_01_arc.py hds_rule)
GU_HDS_1C_BLAST = 7             # 4U byte 0x1c = 0x1d: GU's own shell01 entry 0 is 4U uShell003 record 59 with it set to 7 (asserted)
EFL_TABLE_4U = 0xef895c
# (PEL id, EFL, rides the shell, 4U group, element, scale). 0.4.4, the rock volley 7/75 7/76 7/82..7/85 (notes/plan.md "0.4.4"; C):
# the launcher 0x8081b0 posts (49, 31) = em039_201 at the launch point, uShell012 kinds 33 / 50 fly with em039_006 (0x1027488 rows 33 / 50)
# and land with (49, 30) = em039_200 / (49, 33) = em039_205 (0x10278d8 rows 33 / 50); a kind 50 on the ground leaves uShell032 subtype 1,
# which shows (49, 26) = em039_003 at x (1.2, 1.0, 1.2) (init 0xc7f2c0) and ends with (49, 32) = em039_204 (0xc7f4bc, subtype 1).
SHOT_FX = ((4300, 'em039_006', True, 49, 29, (1.0, 1.0, 1.0)), (4301, 'em039_001', False, 49, 25, (1.0, 1.0, 1.0)),
           (4302, 'em039_201', False, 49, 31, (1.0, 1.0, 1.0)), (4303, 'em039_200', False, 49, 30, (1.0, 1.0, 1.0)),
           (4304, 'em039_205', False, 49, 33, (1.0, 1.0, 1.0)), (4305, 'em039_003', True, 49, 26, (1.2, 1.0, 1.2)),
           (4306, 'em039_204', False, 49, 32, (1.0, 1.0, 1.0)),
           # 0.5.3, the rock throw 7/28 family (0x8036f0): the marked kind 16 lands with (49, 28) = em039_005 (0x10278d8 row 16) and on the
           # ground leaves uShell032 subtype 0: (49, 26) = em039_003 unscaled (init 0xc7f2c0), (49, 27) = em039_004 at its end (0xc7f4bc)
           (4307, 'em039_005', False, 49, 28, (1.0, 1.0, 1.0)), (4308, 'em039_003', True, 49, 26, (1.0, 1.0, 1.0)),
           (4309, 'em039_004', False, 49, 27, (1.0, 1.0, 1.0)))
# 4U's rock-throw data the module copies (em004_01_moves.c k_rock_*), asserted against the 4U and GU code by rock_tables()
ROCK_N_4U, ROCK_ROWS_4U, SHOT_TABLE_4U, ROCK_N_GU = 0xfe6a10, 0xfe70f4, 0xfe7104, 0x162b878


def module_source():
    """Ruby Basarios' module code (module/em004_01*.h / .c) as one text, for the asserts that read its tables and FX ids"""
    import glob
    files = sorted(glob.glob(os.path.join(MON, 'module', 'em004_01*.[ch]')))
    return '\n'.join(open(f, encoding='utf-8').read() for f in files)


def img_gu():
    return open(paths.GU_MAIN, 'rb').read()


def rock_tables(mod, code, cbase, img):
    """em004_01_moves.c's k_rock_n / k_rock_rows / k_rock_vel = 4U's 0xfe6a10 / 0xfe70f4 / 0xfe7104 rows 0..2, and GU d2d3a0's count
    table 0x162b878 = 4U's (C)"""
    body = lambda name: mod[mod.index(name):mod.index(';', mod.index(name))]
    n = [int(x) for x in re.findall(r'\d+', body('k_rock_n[4] =').split('=', 1)[1])]
    assert n == list(code[ROCK_N_4U - cbase:ROCK_N_4U - cbase + 4]) == list(img[ROCK_N_GU:ROCK_N_GU + 4]), ('rock counts', n)
    rows = [[tuple(map(int, t)) for t in re.findall(r'\{(\d+), (\d+)\}', grp)]
            for grp in re.findall(r'\{((?:\{\d+, \d+\},? ?)+)\}', body('k_rock_rows[4][10][2] =').split('=', 1)[1])]
    for v in range(4):
        p = struct.unpack_from('<I', code, ROCK_ROWS_4U + 4 * v - cbase)[0] - cbase
        assert rows[v] == [struct.unpack_from('<II', code, p + 8 * i) for i in range(n[v])], ('rock rows', v)
    # 0.5.4, the rocks of his charges: 0x801458's rows (literal 0x8017a4 -> 0xfe6a14[r1]) and 0x80184c's (literal 0x801bbc -> 0xfe70b0),
    # two rows each, fired at frame 300 (literals 0x8017ac / 0x801ba4)
    u32 = lambda a: struct.unpack_from('<I', code, a - cbase)[0]
    assert u32(0x8017a4) == 0xfe6a14 and u32(0x801bbc) == 0xfe70b0, 'charge row tables moved'
    assert struct.unpack_from('<f', code, 0x8017ac - cbase)[0] == struct.unpack_from('<f', code, 0x801ba4 - cbase)[0] == 300.0
    want_a = [[tuple(struct.unpack_from('<II', code, u32(0xfe6a14 + 4 * v) - cbase + 8 * i)) for i in range(2)] for v in range(2)]
    want_b = [tuple(struct.unpack_from('<II', code, 0xfe70b0 - cbase + 8 * i)) for i in range(2)]
    got_a = [[tuple(map(int, t)) for t in re.findall(r'\{(\d+), (\d+)\}', grp)]
             for grp in re.findall(r'\{((?:\{\d+, \d+\},? ?)+)\}', body('k_charge_rows_a[2][2][2] =').split('=', 1)[1])]
    got_b = [tuple(map(int, t)) for t in re.findall(r'\{(\d+), (\d+)\}', body('k_charge_rows_b[2][2] =').split('=', 1)[1])]
    assert got_a == want_a and got_b == want_b, ('charge rows', got_a, want_a, got_b, want_b)
    # 7/8 (frame 80 at 0x8049a4, rows 0xfe70e4) and 7/87 (frame 174 at 0x806948, rows 0xfe6a24[side], motions 0x413 + 10 / + 9)
    f = lambda a: struct.unpack_from('<f', code, a - cbase)[0]
    assert (f(0x8049a4), u32(0x8049a8), f(0x806948), u32(0x80694c), u32(0x806590)) == (80.0, 0xfe70e4, 174.0, 0xfe6a24, 0x413)
    lob = [tuple(map(int, t)) for t in re.findall(r'\{(\d+), (\d+)\}', body('k_lob_rows[2][2] =').split('=', 1)[1])]
    assert lob == [tuple(struct.unpack_from('<II', code, 0xfe70e4 - cbase + 8 * i)) for i in range(2)], ('7/8 rows', lob)
    big = [[tuple(map(int, t)) for t in re.findall(r'\{(\d+), (\d+)\}', grp)]
           for grp in re.findall(r'\{((?:\{\d+, \d+\},? ?)+)\}', body('k_big_rows[2][2][2] =').split('=', 1)[1])]
    assert big == [[tuple(struct.unpack_from('<II', code, u32(0xfe6a24 + 4 * s) - cbase + 8 * i)) for i in range(2)] for s in range(2)], \
        ('7/87 rows', big)
    vel = [float(x) for x in re.findall(r'-?\d+\.\d+', body('k_rock_vel[3][3] =').split('=', 1)[1])]
    want = [round(x, 4) for x in struct.unpack_from('<9f', code, SHOT_TABLE_4U - cbase)]
    assert [round(x, 4) for x in vel] == want, ('rock velocities', vel, want)
U012_LIFE, U012_ATK = 0x10291c8, 0x10290b0    # uShell012 per-kind life (f32) and attack record (u32) tables (init 0xc61a84)
VOLLEY_KINDS = (33, 50)


def code_4u():
    return open(os.path.join(ROOT, 'dump/exefs_v11/code.bin'), 'rb').read(), 0x100000


def hds_entry(r4, b1c, group):
    """a 4U 40-B attack record -> a GU 56-B HDS entry (the rule of tidal_najarala / stygian: 0x00..0x23 copied, byte 0x12 bits 0-1 kept
    and its level to +0x2c, 0x1c given, +0x28 f32 1.0, 0x19 = the HTS group)"""
    assert not any(r4[0x24:0x28]), r4.hex()
    r = bytearray(56)
    r[0:0x24] = r4[0:0x24]
    r[0x12] = r4[0x12] & 3
    r[0x1c] = b1c
    struct.pack_into('<f', r, 0x28, 1.0)
    r[0x2c] = r4[0x12] >> 2
    r[0x19] = group
    return bytes(r)


def shell_data(gents, notes):
    """GU em004_00's entries with two hit entries appended to the shell01 family (hitdata + hitsize); the module's HDS_* / group
    numbers are asserted against this"""
    mod = module_source()
    want = {n: int(re.search(r'#define %s\s+(\d+)u' % n, mod).group(1)) for n in ('HDS_SHOT', 'HDS_BLAST')}
    code, base = code_4u()
    rec = lambda a, k: code[a + 40 * k - base:a + 40 * k + 40 - base]
    vol = lambda tab, v: code[struct.unpack_from('<I', code, tab + 4 * v - base)[0] - base:][:40]
    out = []
    for p, t, d in gents:
        if p == FAM01 + '_hitdata' and t == HDS_T:
            n = struct.unpack_from('<I', d, 8)[0]
            assert n == 2 and len(d) == 16 + 56 * n and want == {'HDS_SHOT': n, 'HDS_BLAST': n + 1}, 'GU shell01 hitdata / module HDS numbers changed'
            e0 = d[16:72]
            assert hds_entry(rec(U003_REC, 59), GU_HDS_1C_BLAST, e0[0x19]) == bytes(e0), 'GU shell01 entry 0 is not 4U uShell003 record 59 (byte 0x1c = 7)'
            shot, blast = rec(U012_REC, SHOT_RECORD), rec(U003_REC, BLAST_RECORD)
            assert shot[0x19] == SHOT_VOLUME and blast[0x19] == BLAST_VOLUME and shot[0x1c] == 0 and blast[0x1c] == 0x1d, '4U records changed'
            for k in (14,) + VOLLEY_KINDS:          # the volley's kinds 33 / 50 share kind 14's hit entry: same record and life (C)
                assert struct.unpack_from('<I', code, U012_ATK + 4 * k - base)[0] == SHOT_RECORD and \
                    struct.unpack_from('<f', code, U012_LIFE + 4 * k - base)[0] == 100.0, ('4U uShell012 kind %d record / life' % k)
            d = bytearray(d) + hds_entry(shot, GU_HDS_1C_SHOT, n) + hds_entry(blast, GU_HDS_1C_BLAST, n + 1)
            struct.pack_into('<I', d, 8, n + 2)
            d = bytes(d)
            notes.append('shell01 HDS entries %d / %d = 4U uShell012 record %d (rock shot: power %d, type %d) / uShell003 record %d (landing blast: power %d)' % (
                n, n + 1, SHOT_RECORD, struct.unpack_from('<H', shot, 4)[0], shot[6], BLAST_RECORD, struct.unpack_from('<H', blast, 4)[0]))
        elif p == FAM01 + '_hitsize' and t == HTS_T:
            n = struct.unpack_from('<I', d, 8)[0]
            tab = [struct.unpack_from('<II', d, 16 + 8 * k) for k in range(n)]
            assert n == 2 and all(c == 1 for c, _ in tab) and len(d) == 16 + 8 * n + 48 * n, 'GU shell01 HTS changed'
            recs = [bytes(d[o:o + 48]) for _, o in tab]
            for v, nm in ((SHOT_VOLUME, 'U012'), (BLAST_VOLUME, 'U003')):
                v4 = vol(U012_VOL if nm == 'U012' else U003_VOL, v)
                assert not any(v4[0x0a:0x0c]) and not any(v4[0x1c:0x28]), '4U volume %d changed' % v
                vg = bytearray(48)
                vg[0:40] = v4
                vg[0x0a:0x0c] = recs[0][0x0a:0x0c]          # GU's own byte of the 4U 40 B + 8 zero bytes rule (tidal_najarala)
                recs.append(bytes(vg))
                notes.append('shell01 HTS group %d = 4U %s volume %d: bone %d radius %g' % (len(recs) - 1, nm, v, struct.unpack_from('<H', v4, 0)[0], struct.unpack_from('<f', v4, 0x0c)[0]))
            head = bytearray(d[:16])
            struct.pack_into('<I', head, 8, len(recs))
            d = bytes(head) + b''.join(struct.pack('<II', 1, 16 + 8 * len(recs) + 48 * k) for k in range(len(recs))) + b''.join(recs)
        out.append((p, t, d))
    assert sum(1 for p, t, d in out if p in (FAM01 + '_hitdata', FAM01 + '_hitsize')) == 2, 'GU shell01 hit files not found'
    return out


def effects(S, gfile, notes):
    """his effects -> ([(path, type, data)], {field: (path, type)}): see above"""
    import efl4u2gu
    T4 = efl4u2gu.T
    base = efl4u2gu.mef_records(S[(MEF_4U, T4['MEF'])])
    own = efl4u2gu.mef_records(S[(MEF_OWN, T4['MEF'])])
    assert {r['grp'] for r in own} <= {38, 39}, 'em039_1 names another EFL group'
    # the 4U condition bits (MEF byte 0, 4U 0x391a7c): module/em004_01_fx.c gates the posts by its table
    fx_c = open(os.path.join(MON, 'module', 'em004_01_fx.c')).read()
    table = re.search(r's_b0\[\] = \{(.*?)\};', fx_c, re.S).group(1)
    assert [tuple(map(int, t)) for t in re.findall(r'\{(\d+), (\d+)\}', table)] == \
        [(r['id'], r['b0']) for r in base + own if r['b0']], 'module/em004_01_fx.c s_b0 differs from the MEFs'
    gu_lists = efl4u2gu.pel_lists(gfile(17))
    code, cbase = code_4u()
    extra2 = []
    mod = module_source()
    assert sorted(int(v) for v in re.findall(r'#define FX_\w+\s+(\d+)u', mod)) == sorted(r[0] for r in SHOT_FX), \
        'module/em004_01_shell.c FX_* ids differ from SHOT_FX'
    rock_tables(mod, code, cbase, img_gu())
    for rid, name, follow, grp, elem, scl in SHOT_FX:   # the shots' code-posted effects (PEL list 2), as the Tidal Najarala jet's
        p4 = struct.unpack_from('<I', code, struct.unpack_from('<I', code, EFL_TABLE_4U + 4 * grp - cbase)[0] + 4 * elem - cbase)[0] - cbase
        path = code[p4:code.index(b'\0', p4)].decode('ascii')
        assert path == 'effect\\efl\\em\\em039\\' + name, (path, name)
        extra2.append((path, dict(id=rid, joint=-1, k=-1, pos=(0.0, 0.0, 0.0), rot=(0.0, 0.0, 0.0), scl=scl, follow=follow,
                                  world=not follow, once=False)))
    assert not {r[0] for r in SHOT_FX} & set(pel_ids(gu_lists[2][1])), 'PEL list-2 ids of the shot taken'
    spec = dict(arc=SRC_4U, stage_unpacked=[], mef=MEF_4U, em_efl='effect\\efl\\em\\em039\\', groups=EFX_GROUPS,
                extra=[(EFX_GROUPS[r['grp']] % r['file'], r) for r in own], lmts=[], pel=PEL_U,
                soil=volcano_soil(notes), list2=gu_lists[2], hide_grey_models='chunks', extra2=extra2)
    log = []
    out = efl4u2gu.effect_set(spec, log)
    mine_lists = efl4u2gu.pel_lists(out.pop((PEL_U, T4['PEL'])))
    mine, list2 = mine_lists[1], mine_lists[2]
    known = set(pel_ids(mine[1]))
    gu1 = pel_ids(gu_lists[1][1])
    assert known and not known & set(gu1), "PEL list-1 ids collide with GU's"       # list 2 is looked up apart
    assert gu_lists[0][0] == 0, 'GU em004_00u list 0 not empty'
    assert list2[0] == gu_lists[2][0] + len(extra2) and list2[1].startswith(gu_lists[2][1]), "PEL list 2 = GU's + the shot's records"
    pel = b'PEL\0' + struct.pack('<I', 15) + struct.pack('<I', 0) + \
        struct.pack('<I', gu_lists[1][0] + mine[0]) + gu_lists[1][1] + mine[1] + \
        struct.pack('<I', list2[0]) + list2[1]
    lists = efl4u2gu.pel_lists(pel)
    assert pel_ids(lists[1][1]) == gu1 + pel_ids(mine[1]) and lists[2] == list2, 'merged PEL u layout'
    ents = [(p, t, d) for (p, t), d in out.items()] + [(PEL_U, T4['PEL'], pel)]
    fields = {17: (PEL_U, T4['PEL'])}
    taken = 0
    for b in EFX_BANKS:
        lmt4 = S[(P40 + 'mot\\em040_%d' % b if b < 4 else 'enemy\\em038\\mot\\em038_4', T4['LMT'])]   # bank 4 = em038's
        psl, rep, ret, shared = psl_4u(gfile(18 + b), lmt4, gfile(4 + b), known, b)
        taken += len(rep)                        # a bank without any stays our file (= GU's bytes): file IDs keep
        ents.append((PSL % b, T4['PSL'], psl))   # their order
        fields[18 + b] = (PSL % b, T4['PSL'])
        notes.append("PSL bank %d: 4U slots in motions %s (GU gives them no effect); GU's kept (GU's effects) %s; "
                     'retimed by GU %s' % (b, rep, shared, ret))
    notes.append('effects: PEL u = GU em004_00u (list 1: %d, list 2: %d) + 4U em038_0 / em039_1 records (%d, %d with an '
                 'EFL); %d converted 4U files; %d motions take 4U slots' % (gu_lists[1][0], gu_lists[2][0],
                                                                         len(base) + len(own), len(known), len(out), taken))
    notes += ['  ' + l for l in log if not l.startswith('EFL ')]
    return ents, fields


def range_rows(em):
    """4U AI distance range rows of em (etd word 10 up to its all -1 row) + its word 11 offsets (None when absent)"""
    import dt_convert
    u = emdata4u.load_4u(em)['etd']
    p, q = (dt_convert.block_at(u, 'etd', w) for w in RANGE_WORDS)
    rows = []
    while struct.unpack_from('<4f', u, p) != (-1.0,) * 4:
        rows.append(u[p:p + 16]); p += 16
    return b''.join(rows), (u[q:q + 12 * len(rows)] if q is not None else None)


def dttune(gu, notes):
    """GU em004_00's dttune with 4U em039's values where tools/dt_convert.py gives em038 != em039 (rule of black_gravios:
    GU's file is the em038 conversion with its own retunes; the ranges and what follows stay GU's)."""
    c38 = open(os.path.join(DT_DIR, 'dt_em038', 'dttune.bin'), 'rb').read()
    c39 = open(os.path.join(DT_DIR, 'dt_em039', 'dttune.bin'), 'rb').read()
    (rows, offs), r39 = range_rows('em038'), range_rows('em039')
    assert (rows, offs) == r39, '4U range rows of em038 and em039 differ: port them too'
    R = c39.find(rows)
    assert R > 0 and c38.find(rows) == R, 'range rows not at the same offset in both conversions'
    delta = [i for i in range(len(c38)) if c38[i] != c39[i]]
    assert all(i < R for i in delta), ('em038 / em039 differ past the ranges', [hex(i) for i in delta if i >= R])
    bad = [hex(i) for i in delta if gu[i] not in (c38[i], c39[i])]
    out = bytearray(gu)
    retuned = []
    for i in delta:
        if gu[i] == c38[i]:
            out[i] = c39[i]
        elif gu[i] != c39[i]:
            retuned.append(i)
    notes.append('dttune: GU em004_00 + %d bytes of 4U em038 -> em039 differences before the ranges at +%#x; '
                 'GU-retuned bytes (neither value): %s' % (len(delta), R, [hex(i) for i in retuned]))
    for i in retuned:        # a GU retune of a byte em039 changes: scaled by em039 / em038 like black_gravios' blocks
        if c38[i]:
            out[i] = min(255, int(gu[i] * c39[i] / c38[i] + 0.5))
    return bytes(out)


def main():
    img = open(paths.GU_MAIN, 'rb').read()
    rom = RomFS(paths.GU_ROMFS)
    _, src = arcpack.read(open(SRC_4U, 'rb').read())
    S = {(p, t): d for p, t, d in src}
    _, gents = arcpack.read(rom.read(GU_ARC))
    notes = []
    gents = shell_data(gents, notes)
    ghash = {(phash(p), t): (p, t) for p, t, _ in gents}
    gman = manifest_of(img, ALLOC['donor_index'])
    G = {(p, t): d for p, t, d in gents}
    gfile = lambda k: G[ghash[fileid_entry(img, gman[k])]]          # GU em004_00's file of manifest field k
    shared_4u(S, notes)

    # ---- our own files
    own, ents, gu_tex = {}, [], {}
    m4 = None
    for src_name, dst_name, field in MODELS:
        files, m = model(S, rom, src_name, dst_name, gu_tex, notes)
        ents += files
        own[field] = (P + 'mod\\' + dst_name, T['MOD'])
        m4 = m4 or m
    groups = sorted({x['group'] for x in m4['mesh_list']})
    ents.append((P + 'mod\\em004_01', T['XFS'], parts_xfs(gfile(3), groups, notes)))
    own[3] = (P + 'mod\\em004_01', T['XFS'])
    typ = ghash[fileid_entry(img, gman[33])][1]
    ents.append(('enemy\\dt_tune\\em004_01_dttune', typ, dttune(gfile(33), notes)))
    own[33] = ('enemy\\dt_tune\\em004_01_dttune', typ)
    typ = ghash[fileid_entry(img, gman[37])][1]
    ents.append(('enemy\\cmd_tbl\\em004_01_cmdtbl', typ, cmdtbl(S[('enemy\\em038\\data\\em038_cmd', typ)], gfile(37), img,
                                                                 notes)))
    own[37] = ('enemy\\cmd_tbl\\em004_01_cmdtbl', typ)
    files, fields = effects(S, gfile, notes)
    ents += files
    own.update(fields)
    sys.path.insert(0, HERE)
    import hagi_em004_01                 # carves: 4U High tables in s2, G in s4, GU's filler in s0 / s1 / s3
    for k, data in hagi_em004_01.files().items():
        path, typ = 'enemy\\hagi\\hagi_s%d_em004_01' % (k - 46), ghash[fileid_entry(img, gman[k])][1]
        ents.append((path, typ, data))
        own[k] = (path, typ)
    notes.append('carves: 4U em039 High / G tables in hagi s2 / s4 (tools/hagi_em004_01.py)')

    # ---- the shared GU em004_00 files: everything but what ours replace and em004_00's model (MOD, MRL, textures)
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
    notes.append('shared from em004_00: %d files kept, %d dropped (replaced or its model)' % (len(kept), len(drop)))

    # ---- manifest: own fields -> our IDs (field order: IDs only ever grow), the rest = em004_00's IDs
    new_files, manifest, src_of = [], list(gman), {}
    assert set(own) <= set(OWN_ORDER), 'add new own fields at the end of OWN_ORDER: %s' % (set(own) - set(OWN_ORDER))
    for k in [k for k in OWN_ORDER if k in own]:
        fid = FILE_ID_BASE + len(new_files)
        assert fid <= FILE_ID_LAST, 'file IDs past the allocations.toml range: widen file_ids'
        new_files.append((fid,) + own[k])
        manifest[k] = fid
        src_of[k] = 'converted (4U em039)'
    for k in range(51):
        if k not in own and manifest[k] != -1: src_of[k] = 'shared (GU em004_00, its file ID)'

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
    json.dump(dict(monster='em004_01 (Ruby Basarios)', id='0x%x' % ALLOC['em_id'],
                   registry_index=ALLOC['registry_index'], file_id_base='0x%x' % FILE_ID_BASE,
                   file_count=len(new_files), manifest=fields,
                   files=[dict(file_id='0x%x' % f, path=p, type='0x%08x' % t, path_hash='0x%08x' % phash(p))
                          for f, p, t in new_files], notes=notes),
              open(OUT_JSON, 'w', encoding='utf-8', newline='\n'), indent=1)    # LF on every OS (.gitattributes)
    # FILE section: the registry manifest of its index and the (path hash, type) of each of our file IDs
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
