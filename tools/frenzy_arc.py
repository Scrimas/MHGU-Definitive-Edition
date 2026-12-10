"""frenzy_arc.py : our copy of a GU-native species' enemy arc with MH4U's frenzy layer added (notes/frenzy-apex.md).

  frenzy_arc.py GU_ID [OUT] [--lv2]     e.g. em032_00; OUT default dump/frenzy_arcs/<GU_ID>.arc
                                        --lv2 also converts the Apex look's entries (the VirusLv2 set)

Inputs: GU's nativeNX/arc/enemy/<GU_ID>.arc (tools/paths.py GU_ROMFS), 4U's dump/romfs/data/emNNN.arc (SPECIES).
Our frenzy quests load this copy instead of GU's arc, so outside a frenzy it must draw as GU's: every GU entry is
kept (same order, names and contents) except the model, its MRL and its parts states, and only additions go in:
  MOD  GU's model + 4U's frenzy overlay meshes (the meshes of 4U's 'vir' materials, group 50 / 51; no GU model uses
       those groups) in GU's vertex format (tools/mod4u2gu.py), bones matched by id (the array order differs between
       the games, the skeletons are the same by id: C), positions as they are (both games share the model frame,
       AABB and cube side: C, asserted), 4U's group records for 50 / 51, one material per 'vir' material. GU's
       meshes, groups, materials, envelopes and buffers stay byte for byte; the overlay's vertices follow as their own
       stream (vertexStart 0, indices local to the mesh, as mod4u2gu's vertex-colour meshes). + 4U's other frenzy-only
       meshes (frenzy_plan: eyes, add glows, Zinogre's light) in groups 50 / 51, each on a material of its own
       (MRL, TEX).
  MRL  GU's MRL + the overlay material(s) on Capcom's constant-colour overlay preset (GU em076_00 mat 3 'add_const',
       Capcom's conversion of 4U's CBMaterialConstant overlays: monsters/desert_seltas) with 4U's blend, depth and
       raster states (the depth bias: 4U lifts the coplanar overlay with RSMeshBiasN, without it the overlay
       z-fights with the body, Gogmazios' tar lesson), its type and its constant colour; the frenzy eye on the unlit
       preset with 4U's own constants (EYE_TEMPLATE); + 4U's frenzy material
       animations (Normal_to_VirusLv1, VirusLv1_to_Normal) on GU's materials of the same name (tools/mrl_anim.py
       gu_entries; GU's own entries kept first; specular tracks relative to GU's own colour and exponent,
       mrl_anim.specular_relative). Layout as GU's: header, textures, entries, parameter blocks,
       animation blocks, each in material order, parameter blocks 16-aligned (C: rebuilding an untouched GU MRL gives its bytes, asserted).
  TEX  the overlay's and frenzy eye's textures: always 4U's own (a 64x64 vein texture on 15 species, the body atlas
       on the others) as GU BC3 textures before the MRL, under an `_frenzy_BM` name where GU's arc has 4U's name:
       GU repainted its atlases under several of them (EYE_TEMPLATE).
  XFS  GU's parts states with the overlay groups hidden in every state, so whatever state GU's class applies hides
       them (S: an unnamed group draws, the ports hide group 50 in their base states); the frenzy code shows them.
  PEL  the aura (module/frenzy.c frenzy_aura): 4U 0x919f38 re-posts the species' MEF code records 1013 / 1014 / 1015
       (frenzied / + enraged / + tired) while frenzied (C). Their EFLs (MEF kind 5: group = the species' own EFL
       family, S) and textures / animations go in under their 4U paths (tools/efl4u2gu.py, Intensity baked as the
       ports'), the records at the end of GU's PEL u list 2 as ids + 3000 (pel_record with the MEF flag rule: 4U's code post
       0x390f9c applies the record flags as its motion-sequence post does, C). GU's records stay as they are.
AREA the species of HEAVENS_MOUNT: GU's area_link / area_eat / map_info / area_select with map 24 (the Heaven's
       Mount alias, maps/heavens_mount) from 4U's stage-5 data of the species (tools/routes_hm.py), as Stygian
       Zinogre's; GU's other maps' records stay as they are.
AREA_ONLY: a species 4U cannot frenzy whose Heaven's Mount quests need that area data too gets GU's arc with only
       AREA changed, under the same name emNNN_15.arc (the core loads it for a quest row of state FRENZY_ARC_ONLY,
       module/frenzy.h): no frenzy layer, no aura.
Facts: phase 0 R2 Q4 / Q5 (model fit), 4U ids = the notes' list C paired by name (tools/dt_map.shared_pairs).
"""
import os, re, struct, sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths
sys.path.insert(1, paths.GU_PY)
from romfs import RomFS
import arcpack, efl4u2gu, emdata4u, mod as modlib, mod4u2gu, mrl, mrl_anim, mrl_build, routes_hm, tex

T = dict(MOD=0x58A15856, MRL=0x2749C8A8, TEX=0x241F5DEB, XFS=0x7CD0E77E)
# GU id -> 4U em of the 29 GU-native species 4U can frenzy (notes/frenzy-apex.md "Which species", list C)
SPECIES = {'em001_00': 1, 'em002_00': 2, 'em008_00': 7, 'em009_00': 9, 'em032_00': 11, 'em015_00': 13, 'em016_00': 14,
           'em014_00': 16, 'em021_00': 17, 'em023_00': 19, 'em065_00': 20, 'em066_00': 21, 'em067_00': 22,
           'em068_00': 23, 'em076_00': 25, 'em069_00': 26, 'em070_00': 27, 'em018_00': 30, 'em003_00': 36,
           'em004_00': 38, 'em005_00': 40, 'em043_00': 42, 'em063_00': 44, 'em061_00': 47, 'em057_00': 48,
           'em077_00': 88, 'em007_00': 99, 'em017_00': 105, 'em019_00': 107}
# The species of the frenzy quests on Heaven's Mount (shared/frenzy/package.toml map = "heavens_mount"; + Rajang, a
# frenzied intruder of Stygian Zinogre's 11427 there): GU id -> its 4U class' sleep / eating areas on stage 5 (vtable
# slot 66: the weakened move 0x93e0ac, the hunger move 0x942358; C). Their GU area files carry the Ruined Pinnacle's
# map-24 records or none, so map 24 comes from their 4U stage-5 data (tools/routes_hm.py), as Stygian Zinogre's.
HEAVENS_MOUNT = {
    'em001_00': ([8], [6]),        # uEm001 0x6ec464, no species test on stage 5
    'em002_00': ([8], [6]),        # uEm001 too (4U has no uEm002 class, em002.arc's AI table is em001_cmd: S)
    'em021_00': ([7], [2, 3, 6]),  # uEm017 0x72d314: eats from area 1 (in 3; in 2 when W+0x200 == 3) or area 5 (in 6;
                                   # in 3 when W+0x200 == 6), elsewhere never (W+0x200 not traced, G: the area it came
                                   # from); GU's map_info has one eating mask: all three (DEVIATION)
    'em023_00': ([7], [3]),        # uEm019 0x7392cc
    'em057_00': ([7], [6]),        # uEm048 0x8589c8 (Stygian's em049 runs the same class: his 7 / 6)
    'em069_00': ([7], [6]),        # uEm026 0x79953c (both Queens, no species test)
    'em076_00': ([3], [6]),        # uEm025 0x788c64 (with a Queen in another area he goes to hers first: GU's own
                                   # pair code does that, routes_seltas notes)
    'em077_00': ([8], [6]),        # uEm088 0x8b53fc
    'em032_00': ([3], [6]),        # uEm011 0x716548 (vtable 0xe66000 slot 66, paired with the uEm011 DTI 0x10b6140 at
                                   # 0xd00fd8; stage 5: sleep 3, eat 6, no species test; C, 2026-12-01): Tigrex, a
                                   # target of Azure Rathalos' 11396 (4U m10905); GU's Tigrex has no map-24 records
}
# species 4U cannot frenzy that Stygian Zinogre's Heaven's Mount quests carry (11428, 4U m11010): GU id -> its 4U em,
# area data only (AREA_ONLY above). Gore Magala: GU em071_00 = ID 0x47; 4U em097 is built by the factory case of ems
# 28 / 29 / 97 (0x690928 -> ctor 0x7bcc34 = uEm028, C)
AREA_ONLY = {'em071_00': 97}
HEAVENS_MOUNT['em071_00'] = ([8], [1])   # uEm028 0x7bc4ac: stage 5 sleeps in 8, eats in 1 (stages 1 / 3 / 5 / 13 only, C)
# Heaven's Mount pass-through areas (routes_hm.pass_through): Gore's 4U flights 1 -> 8 and 5 -> 8 have no alias exit;
# the alias' area 3 has 1 / 5 <-> 3 <-> 8 (DEVIATION, the maintainer's choice 2026-11-29)
PASS_THROUGH = {'em071_00': [3]}
# overlays sampling the body atlas where GU's keeps 4U's layout (R2 Q5): Kut-Ku, Rajang, Seltas Queen, Khezu, Deviljho
GU_ATLAS = ('em008_00', 'em023_00', 'em069_00', 'em003_00', 'em043_00')
LV1 = ('Normal_to_VirusLv1', 'VirusLv1_to_Normal')
LV2 = ('Normal_to_VirusLv2', 'VirusLv2_to_Normal', 'VirusLv1_to_VirusLv2', 'VirusLv2_to_VirusLv1')
# 4U material -> GU material where GU renamed it (the frenzy entries go on the GU one): picked by name (same mNN
# and role) and checked by geometry (share of the 4U material's vertices within 1 unit of the GU material's: C).
# Zinogre's m03_body / m04_head, Diablos' body01 / body02 and Lagombi's m00_body / m00_hair are one GU material each;
# their 4U entries are the same (asserted), so those rows add nothing to the arc, they only say where the entries are.
MATERIAL_MAP = {
    'em063_00': {'XfB__E_m00_body': 'XfB__E0__m00_body'},                                     # Brachydios 0.80
    'em061_00': {'XfBAN__E1__m00_hair': 'XfBAN__E1__m00_body'},                               # Lagombi 1.00
    'em057_00': {'XfB_N__E_m03_body': 'XfB_N__E_m00_body', 'XfB_N__E_m04_head': 'XfB_N__E_m00_body'},  # Zinogre .98 / 1
    'em076_00': {'XfB__E_m00_wing': 'XfBA_E1__m00_wing'},                                     # Seltas 1.00
    'em015_00': {'XfB__E_m00_body': 'XfB_N__E0__m00_body'},                                   # Gendrome 0.46
    'em014_00': {'XfB__E_m00_body': 'XfB_N__E0__m00_body'},                                   # Velocidrome 0.88
    'em007_00': {'XfB_N__E_m00_body02': 'XfB_N__E_m00_body01'},                               # Diablos 1.00
    'em067_00': {'XfB__E0__m00_body': 'XfB_N__E0__m00_body'},                                 # Zamtrios 0.82
    'em023_00': {'XfB__E_m00_body': 'XfB_N__E0__m00_body', 'XfBA__E1__m00_hair': 'XfBAN__E1__m00_hair',   # Rajang
                 'XfBA__E1__m01_hairline': 'XfBAN__E1__m01_hairline', 'XfBA__E1__m02_hair_a': 'XfBAN__E1__m02_hair_a'},
    'em068_00': {'XfB__E0__m00_body': 'XfB_N__E0__m00_body', 'XfB_0__m01_alpha': 'XfB_N__E0__m01_alpha'},  # Najarala
    'em066_00': {'XfB_0__m01_tail': 'XfB_N_0__m01_tail'},                                     # Tetsucabra 1.00
}
OVERLAY_TEMPLATE = 'add_const'
ADD_CONST = ('/nativeNX/arc/enemy/em076_00.arc', 'enemy\\em076\\em076_00\\mod\\em076_00', 3)     # as Desert Seltas'
mrl_build.TEMPLATES.setdefault(OVERLAY_TEMPLATE, ADD_CONST)
assert mrl_build.TEMPLATES[OVERLAY_TEMPLATE] == ADD_CONST


def is_overlay(name):
    return 'vir' in name.lower()


# 4U draws a group only while frenzied when one of its visibility rows (emd +0x88, emdata4u.part_rows) is cond 10 mode 1
# (4U W+0x53a, the frenzy look: C per the Monoblos / Stygian ports). Besides the veins those groups hold, on 25 species
# (C, 4U data): the frenzy eye (a copy of the normal eye, same material, UVs moved by a constant offset onto the
# eye's frenzy texels; 4U hides the normal eye under cond 10 mode 0 on 18 of them), add glows (Rathian, Rathalos,
# Kecha Wacha, Seltas, Nerscylla, Gravios, Seregios, Diablos) and Zinogre's light_01 (his group 52). They join the
# overlay in the groups module/frenzy.c shows: 50 / 51 as they are, Zinogre's 52 as 51.
FRENZY_GROUP = {50: 50, 51: 51, 52: 51}
# Zinogre's other eye light: 4U em048 group 51, the same light_01 mesh mirrored onto his other eye, shown by look bit
# 0x80 (cond 7 mode 1), which 0x859920 sets while frenzied or Apex with the head (part 0) unbroken (C); into GU group
# 52, which module/frenzy.c shows on that rule (s_look head)
HEAD_LIGHT = {'em057_00': (51, 52)}
# The frenzy eye: 4U draws it self-lit (CBMaterialStd diffuse 0, emission 1; Seregios 2, Kecha Wacha 0.6; specular 1
# on Kecha Wacha and the Seltas Queen: C, every species' 4U eye material). GU's eye materials carry GU's constants
# for its own eye (Diablos' diffuse 0 / emission 1, Yian Kut-Ku's diffuse 1 / emission 0.5: C). So its own material
# on mrl_build's unlit preset ('blend' for Gypceros' BSBlendAlpha eye) with 4U's constants, on 4U's own texture:
# GU's atlas under the frenzy meshes is not 4U's on several species (playtest 2, texels at the meshes' UVs: Yian
# Kut-Ku's eye beige where 4U's is red, Khezu's overlay near-white where 4U's is dark purple, Deviljho's black where
# 4U's is dark red; a correlation over the triangles missed brightness and hue).
EYE_TEMPLATE = {'BSSolid': 'unlit', 'BSBlendAlpha': 'blend'}


def frenzy_plan(gid, e4, mg, m4):
    """the frenzy meshes besides the veins: ({4U mesh index: (GU group, GU material index)}, [(GU name, 4U name)] of
    their new materials, numbered after the veins'"""
    rows = emdata4u.part_rows(emdata4u.load_4u('em%03d' % e4)['emd'])
    frz = {g for g, c, m, p, t in rows if c == 10 and m == 1}
    head4, head_gu = HEAD_LIGHT.get(gid, (None, None))
    if head4 is not None:
        assert (head4, 7, 1, 128, 0) in rows, '%s: 4U group %d is not shown by look bit 0x80' % (gid, head4)
        frz.add(head4)
    n4, ng = m4['material_names'], mg['material_names']
    base = mg['materials'] + sum(1 for n in n4 if is_overlay(n))
    extra, new = {}, []
    for k, x in enumerate(m4['mesh_list']):
        name = n4[x['material']]
        if x['group'] not in frz or is_overlay(name): continue
        own = name + '_frenzy' if name in ng else name
        if (own, name) not in new: new.append((own, name))
        extra[k] = (head_gu if x['group'] == head4 else FRENZY_GROUP[x['group']], base + new.index((own, name)))
    return extra, new


def gu_mod(d, m, groups=(), names=(), meshes=(), envs=(), vb=b'', ib=b'', verts=0, tris=0):
    """GU model d (parsed m) + group records (inserted by group id), material names, mesh records, envelopes, vertex
    bytes (after GU's buffer padded to 16) and index bytes (after GU's indices); header counts grow by verts / tris"""
    o = m['offsets']
    nb, ng, nmat, nm, ne = m['bones'], m['groups'], m['materials'], m['meshes'], m['envCount']
    old_g = [d[o['groups'] + 32 * i:o['groups'] + 32 * i + 32] for i in range(ng)]
    grp = b''.join(sorted(old_g + list(groups), key=lambda g: struct.unpack_from('<I', g)[0]))
    bones = d[o['bones']:o['groups']] if nb else b''
    mats = d[o['materials']:o['materials'] + 128 * nmat] + b''.join(n.encode('ascii').ljust(128, b'\0') for n in names)
    recs = d[o['meshes']:o['meshes'] + 48 * nm] + b''.join(meshes)
    env = d[m['envelopes_off']:m['envelopes_off'] + 144 * ne] + b''.join(envs)
    gvb = m['vb'] + (b'\0' * (-len(m['vb']) % 16) + vb if vb else b'')
    gib = m['ib'] + ib
    o_b = 0x84
    o_g = o_b + len(bones)
    o_m = o_g + len(grp)
    o_me = o_m + len(mats)
    o_vb = o_me + len(recs) + len(env)
    o_ib = o_vb + len(gvb)
    end = o_ib + len(gib)
    end += -end % 4
    hdr = d[0:6] + struct.pack('<HHHIII', nb, nm + len(meshes), nmat + len(names), m['vertices'] + verts,
                               len(gib) // 2, m['edges'] + tris)
    hdr += struct.pack('<10I', len(gvb), m['textures'], ng + len(groups), o_b if nb else 0, o_g, o_m, o_me, o_vb, o_ib, end)
    hdr += d[0x40:0x80] + struct.pack('<I', ne + len(envs))
    out = hdr + bones + grp + mats + recs + env + gvb + gib
    return out + b'\0' * (end + 4 - len(out))


# species whose GU body differs from 4U's under the overlay: GU group whose surface the far overlay vertices go onto.
# Yian Garuga: GU reshaped the head (4U body vertices on bones 6 / 10 up to 21 units from GU's surface, every other 4U
# body vertex within 1 unit; 27 of the vein mesh's 101 vertices more than SNAP_MIN off, up to 14: C)
SNAP = {'em018_00': 0}
SNAP_MIN = 0.6        # model units: the other species' overlays are within this of GU's surface (notes)


def gu_triangles(dg, mg, group):
    """(n, 3, 3) normalised positions of the triangles of GU's meshes in `group` (s16 positions, indices absolute in
    the mesh's stream: C)"""
    out = []
    for x in mg['mesh_list']:
        if x['group'] != group: continue
        t = np.array(mod4u2gu.strip_triangles(mg['ib'], x['indexStart'], x['numIndices']))
        if not len(t): continue
        st = x['stride']
        v = np.frombuffer(dg, np.uint8, (int(t.max()) + 1) * st, mg['offsets']['vb'] + x['streamOff']).reshape(-1, st)
        p = np.frombuffer(v[:, :6].tobytes(), '<i2').reshape(-1, 3) / 32767
        assert (p[t] >= 0).all(), 'GU mesh format %#x: no s16 positions' % x['fmt']
        out.append(p[t])
    return np.concatenate(out)


def closest_points(P, T):
    """closest point on the triangles T (n, 3, 3) to each point of P, and its distance"""
    a, b, c = T[:, 0], T[:, 1], T[:, 2]
    ab, ac = b - a, c - a
    nrm = np.cross(ab, ac)
    nn = (nrm * nrm).sum(1)
    d00, d01, d11 = (ab * ab).sum(1), (ab * ac).sum(1), (ac * ac).sum(1)
    den = np.where(nn > 0, d00 * d11 - d01 * d01, 1)

    def seg(p, u, w):
        e = w - u
        t = np.clip(((p - u) * e).sum(1) / np.maximum((e * e).sum(1), 1e-30), 0, 1)
        return u + t[:, None] * e

    out, dist = np.empty_like(P), np.empty(len(P))
    for k, p in enumerate(P):
        q = p - (((p - a) * nrm).sum(1) / np.where(nn > 0, nn, 1))[:, None] * nrm
        ap = q - a
        d20, d21 = (ap * ab).sum(1), (ap * ac).sum(1)
        v, w = (d11 * d20 - d01 * d21) / den, (d00 * d21 - d01 * d20) / den
        inside = (nn > 0) & (v >= 0) & (w >= 0) & (v + w <= 1)
        cands = [np.where(inside[:, None], q, seg(p, a, b)), seg(p, b, c), seg(p, c, a)]
        D = np.stack([((cd - p) ** 2).sum(1) for cd in cands])
        D[1:, inside] = np.inf
        j, i = np.unravel_index(np.argmin(D), D.shape)
        out[k], dist[k] = cands[j][i], np.sqrt(D[j, i])
    return out, dist


def overlay_mod(dg, mg, d4, m4, snap=None, extra=None, extra_names=()):
    """GU MOD bytes with 4U's overlay meshes; returns (bytes, overlay groups, [(4U material name, GU material index)],
    number of vertices moved onto GU's surface). snap: SNAP's GU group, or None. extra: {4U mesh index: (GU group, GU
    material index)} of the frenzy meshes (frenzy_plan), extra_names: their new material names, after the veins'"""
    # the position frame is the AABB's min corner + the cube side; Rajang's AABB max y differs (GU 127.22, 4U 126.31)
    assert mg['aabb'][:3] == m4['aabb'][:3] and mg['invbind'][0][0] == m4['invbind'][0][0], 'model frames differ'
    over = [i for i, n in enumerate(m4['material_names']) if is_overlay(n)]
    names = [m4['material_names'][i] for i in over]
    extra = extra or {}
    assert not set(names + list(extra_names)) & set(mg['material_names']), 'GU has an overlay material name already'
    gu_index = {i: mg['materials'] + k for k, i in enumerate(over)}
    target = {}                                       # 4U mesh index -> (GU group, GU material index)
    for k, x in enumerate(m4['mesh_list']):
        if x['material'] in over: target[k] = (x['group'], gu_index[x['material']])
    assert not set(target) & set(extra), 'a frenzy mesh is a vein mesh'
    target.update(extra)
    # 4U bone array index -> bone id -> GU bone array index
    id_of = {m4['remap'][b]: b for b in range(256) if m4['remap'][b] != 255}
    lut = np.full(256, 255, np.int64)
    for idx4, bid in id_of.items():
        lut[idx4] = mg['remap'][bid]
    L, mn = mg['invbind'][0][0], np.array(mg['aabb'][:3])
    surface = gu_triangles(dg, mg, snap) if snap is not None else None
    moved = 0
    vb_base = len(mg['vb']) + (-len(mg['vb']) % 16)
    vb, ib, recs, envs = bytearray(), bytearray(), [], []
    nverts = tris = 0
    mesh_index = max(x['meshIndex'] for x in mg['mesh_list']) + 1
    for k, x in enumerate(m4['mesh_list']):
        if k not in target: continue
        pos, nrm, uv, gb, w, tan = mod4u2gu.read_4u_vertices(d4, m4, x)
        if surface is not None and x['material'] in over:
            near, dist = closest_points(pos, surface)
            far = dist * L > SNAP_MIN
            pos = np.where(far[:, None], near, pos)
            moved += int(far.sum())
        gb = lut[gb]
        gb[w == 0] = 0
        assert (gb[w > 0] != 255).all(), '4U overlay bone without a GU bone of the same id'
        enc, nweights = mod4u2gu.encode_gu_vertices(pos, nrm, uv, gb, w, tan)
        e = mod4u2gu.envelopes_for(mn + pos * L, gb, w)
        run = np.frombuffer(m4['ib'][2 * x['indexStart']:2 * (x['indexStart'] + x['numIndices'])], '<u2').astype(np.int64)
        assert len(run) == x['numIndices'], 'short 4U index buffer'
        local = np.where(run == 0xFFFF, 0xFFFF, run - x['vertexStart']).astype('<u2')
        assert (local[local != 0xFFFF] < x['numVertices']).all(), '4U overlay index outside its mesh'
        istart = len(mg['ib']) // 2 + len(ib) // 2
        stream = vb_base + len(vb)
        vb += enc.tobytes()
        vb += b'\0' * (-len(vb) % 16)
        ib += local.tobytes() + b'\xff\xff'
        d0 = target[k][0] | (target[k][1] << 12) | (x['lod'] << 24)
        d1 = (1 | (x['shape'] << 1) | (x['sort'] << 2) | (min(4, max(3, nweights)) << 3) | (x['alpha'] << 8) |
              (mod4u2gu.GU_STRIDE << 16) | (x['prim'] << 24) | (x['binflip'] << 30))
        recs.append(struct.pack('<HHIIIIIIIIBBHHHI', mod4u2gu.gu_drawmode(x['drawMode']), x['numVertices'], d0, d1, 0,
                                stream, mod4u2gu.GU_FMT, istart, len(local), 0, 0, len(e), mesh_index, 0,
                                x['numVertices'] - 1, 0))
        envs += e
        mesh_index += 1
        nverts += x['numVertices']
        tris += len(mod4u2gu.strip_triangles(m4['ib'], x['indexStart'], x['numIndices']))
    src = {}                                          # GU group -> the 4U group whose record it takes
    for k, (g, _) in target.items():
        assert src.setdefault(g, m4['mesh_list'][k]['group']) == m4['mesh_list'][k]['group'], 'two 4U groups in GU group %d' % g
    groups = sorted(src)
    assert not set(groups) & {g[0] for g in mg['group_list']}, 'GU uses an overlay group already'
    og = m4['offsets']['groups']
    rec4 = {g[0]: d4[og + 32 * i:og + 32 * i + 32] for i, g in enumerate(m4['group_list'])}
    grecs = [struct.pack('<I', g) + rec4[src[g]][4:] for g in groups]
    out = gu_mod(dg, mg, grecs, names + list(extra_names), recs, envs, bytes(vb), bytes(ib), nverts, tris)
    return out, groups, list(zip(names, (gu_index[i] for i in over))), moved


def gu_mrl(d, r, textures=(), mats=(), anims=None):
    """GU MRL d (read r) + texture paths, material entries [(15 words, parameter block)] and new animation blocks
    {GU material index: block}, laid out as GU's (see the docstring)"""
    anims = anims or {}
    toff = 0x1C
    ntex = len(r['textures']) + len(textures)
    rows = [(list(m['words']), m['block'], anims.get(i, m['anim'])) for i, m in enumerate(r['mats'])]
    rows += [(list(w), b, b'') for w, b in mats]
    pos = toff + 76 * ntex + 60 * len(rows)
    for w, b, a in rows:
        pos += -pos % 16
        w[2], w[13] = len(b), pos
        pos += len(b)
    for w, b, a in rows:
        w[12], w[14] = (len(a), pos) if a else (0, 0)
        pos += len(a)
    old = r['textures']
    hdr = struct.pack('<4s6I', b'MRL\0', r['version'], len(rows), ntex, r['pkg'], toff, toff + 76 * ntex)
    tab = d[toff:toff + 76 * len(old)] + b''.join(struct.pack('<3I64s', T['TEX'], 0, 0, p.encode('ascii')) for p in textures)
    out = hdr + tab + b''.join(struct.pack('<15I', *w) for w, _, _ in rows)
    for w, b, _ in rows:
        out += b'\0' * (w[13] - len(out)) + b
    return out + b''.join(a for _, _, a in rows)


def overlay_material(rom, r4, name, tex_index, gu_name=None, template=OVERLAY_TEMPLATE):
    """(15 words, parameter block) of one overlay material on OVERLAY_TEMPLATE with 4U's states, type, depth-bias
    nibble and constant colour (CBMaterialConstant -> $Globals.fConstantColor, mrl_anim.CONSTANT_MAP). A frenzy eye
    (EYE_TEMPLATE) takes 4U's CBMaterialStd constants (mrl_anim.static_constants: emission, diffuse, specular), every
    texture slot on tex_index. gu_name: the material's name in GU when it is not 4U's"""
    mm = [x for x in r4['mats'] if x['name'] == mrl.name_hash(name)][0]
    states = [mrl_build.RS_MAP.get(s, s) for s in mm['states'] if s and s[:2] in ('BS', 'DS', 'RS')]
    consts = {}
    if template == OVERLAY_TEMPLATE:
        cb = [v for n, t, v in mm['params'] if t == 1 and n == 'CBMaterialConstant']
        assert cb, '%s: not a constant-colour material (no CBMaterialConstant)' % name
        fo, rows, cols = mrl.cb_layout(0x20, 'CBMaterialConstant')['fMaterialConstantBase']
        base = struct.unpack_from('<%df' % (rows * cols), mm['block'], cb[0] + 4 * fo)
        consts = {g: tuple(f(base, 1.0)) for g, f, _ in mrl_anim.CONSTANT_MAP[('CBMaterialConstant', 'fMaterialConstantBase')]}
    else:
        std = [v for n, t, v in mm['params'] if t == 1 and n == 'CBMaterialStd']
        assert std, '%s: not a CBMaterialStd material' % name
        consts = mrl_anim.static_constants(mm['block'][std[0]:], 1.0)
    extra = dict(mtype=int(re.search(r'_m(\d\d)_', name).group(1)), bias=(mm['words'][7] >> 16) & 0xF)
    b = mrl_build.build(rom, [(gu_name or name, template, {'tAlbedoMap': tex_index}, states, consts, extra)], [])
    w = struct.unpack_from('<15I', b, 0x1C)
    return w, b[w[13]:w[13] + w[2]], states


AURA_IDS = (1013, 1014, 1015)     # 4U 0x919f38: 0x3f5 / 0x3f6 / 0x3f7 (C)
# taken when the species' MEF has them (module/frenzy.c start_post / frenzy_aura): 1018 the pose's (4U 0x91a18c, C),
# 1016 / 1019 / 1026 the start chain's (Tigrex 1/19, 1/50, C); 1016 / 1019 / 1026 are kind-1 records of group 13 =
# effect\efl\qe\qe013 (efl4u2gu.GROUP_EFL; the Gogmazios port ships qe013 files the same way, S)
START_IDS = (1016, 1018, 1019, 1026)
# the overcome / Apex weakening effect: every frenzy class's vt47 posts MEF 1031 at the start of its 10/217 right after
# 0x937664 (1032 at 10/225, a reaction the engine does not run; C: the 27 class sites of both literals, e.g. Tigrex
# 0x7155f0, Diablos 0x8d5c78); module/frenzy.c posts it at its overcome action, whose script is 10/217's
OVERCOME_IDS = (1031,)
AURA_PEL = 3000                   # PEL id = MEF id + 3000 (frenzy.c AURA_PEL): GU's own 1015 is the Seltas Queen's; no
                                  # GU PEL u list 2 of the 29 species uses 2000..9999 (C, scanned)
# the Wystone effect (module/wystone.c WYSTONE_PEL): 4U 0xb37294(pl, element) posts group 1 file 118 of the flat EFL
# table 0xef895c = qe008_024 on the hunter, element mask 1 << element: 0 at the use (0xb3cc3c), 1 every 60 units while
# a stone is active (0xb362ac), each post playing once (4U posts again) and following the hunter. Frenzy arcs (and the
# Apex arcs built on them) only: the stones act on frenzied / Apex monsters, and wystone.c posts through one of them
WYSTONE_PEL = 2900
WYSTONE_RECS = [('effect\\efl\\qe\\qe008\\qe008_024', dict(id=WYSTONE_PEL + k, joint=0, k=k, pos=(0.0, 0.0, 0.0),
                 rot=(0.0, 0.0, 0.0), scl=(1.0, 1.0, 1.0), follow=True, once=True)) for k in (0, 1)]
# the Apex bounce spark (module/frenzy.c APEX_BOUNCE_PEL): on an Apex hard-part bounce 4U's hit effect functions
# 0xbf203c / 0xbf14b4 post group 1 file 5 of the flat EFL table = qe000_005 at the hit point where a hit posts file 4
# (qe000_004), while hunter +0x2838 holds the bounce (C). Their colour kind (0x92c740: 3 on a frenzied / Apex monster,
# 7 with hunter +0x2840) picks a code colour, which qe000_005 does not take (no code-colour block, pel_colour; kinds 3
# and 7 are the same (255, 0, 120) in 4U's table 0x10b9530 anyway, filled by 0xd34560, C). Apex arcs only (build lv2)
APEX_BOUNCE_PEL = 2910
APEX_BOUNCE_RECS = [('effect\\efl\\qe\\qe000\\qe000_005', dict(id=APEX_BOUNCE_PEL, joint=-1, k=-1, pos=(0.0, 0.0, 0.0),
                     rot=(0.0, 0.0, 0.0), scl=(1.0, 1.0, 1.0), world=True))]


# 4U species whose effects live in another species' family (their arc carries that family's MEF _0 and EFLs; C):
# Rathalos -> Rathian's em001, Gendrome / Iodrome -> Velocidrome's em016
EFFECT_FAMILY = {2: 1, 13: 16, 14: 16}


def aura_path(r, e4, groups=()):
    fam = EFFECT_FAMILY.get(e4, e4)
    if r['kind'] == 5 and (r['grp'] == fam or r['grp'] in groups):
        return 'effect\\efl\\em\\em%03d\\em%03d_%03d' % (r['grp'], r['grp'], r['file'])
    assert r['kind'] == 1 and r['grp'] == 13, 'em%03d: MEF %d outside its own EFL family and qe013' % (e4, r['id'])
    return efl4u2gu.GROUP_EFL[13] % r['file']


def aura(gid, e4, p4, ents, ids=AURA_IDS + START_IDS + OVERCOME_IDS, need=AURA_IDS, groups=(), code=(), joint=None,
         scale=1.0, shift=0.0):
    """[(path, type, bytes)] of the aura's EFLs and their resources, GU's PEL u path and its bytes with the aura records
    appended to list 2, notes. ids / need / groups: the MEF records taken / required and the EFL groups besides the
    species' own (the Apex records 1027 / 1028 / 1030 of group = the 4U Apex em: monsters/apex/tools/build_apex_arc.py);
    code: [(efl path, record)] our module posts, with their own ids (WYSTONE_RECS); joint: the joint of the records 4U
    puts on one, for another species' skeleton (shared/apex_deviants/tools/look_arc.py); scale: the records' size
    and offset, for another species' body (look_arc.py aura_scale); shift: forward offset added to the records on no
    joint, which spawn at the monster's position (look_arc.py AURA_SHIFT)"""
    E = efl4u2gu
    S = E.sources(p4, [])
    mef = 'effect\\mef\\em\\em%03d_0' % EFFECT_FAMILY.get(e4, e4)
    recs = [r for r in E.mef_records(S[(mef, E.T['MEF'])]) if r['id'] in ids]
    assert {r['id'] for r in recs} >= set(need), 'em%03d: no MEF aura record %s' % (e4, need)
    pel = 'effect\\pel\\em\\%su' % gid
    gp = [d for p, t, d in ents if (p, t) == (pel, E.T['PEL'])]
    assert len(gp) == 1, '%s: no PEL %s' % (gid, pel)
    lists = E.pel_lists(gp[0])
    n2, body2 = lists[2]
    gu_ids, i = set(), 0
    for _ in range(n2):
        gu_ids.add(struct.unpack_from('<H', body2, i + 1 + body2[i] + 2 + 0x30)[0])
        i += 1 + body2[i] + 2 + 160
    assert not gu_ids & ({r['id'] + AURA_PEL for r in recs} | {r['id'] for _, r in code}), \
        '%s: GU\'s PEL u list 2 has an aura id already' % gid
    new, need, notes = {}, set(), []
    for r in recs:
        path = aura_path(r, e4, groups)
        d4 = S[(path, E.T['EFL'])]
        if path not in new:
            new[path] = (E.T['EFL'], E.convert_efl(d4, intensity=True))
            assert not E.check_efl(new[path][1])[1], path
            need |= set(E.efl_paths(d4))
        if joint is not None and r['joint'] >= 0: r = dict(r, joint=joint)
        if scale != 1.0: r = dict(r, pos=tuple(x * scale for x in r['pos']), scl=tuple(x * scale for x in r['scl']))
        if shift and r['joint'] < 0: r = dict(r, pos=(r['pos'][0], r['pos'][1], r['pos'][2] + shift))
        rec = bytearray(E.pel_record(path, dict(r, id=r['id'] + AURA_PEL), S, motion=True, mef_rotation=True))
        # end mode +0x3a 0: the effect plays out. These are code posts nothing stops, and PEL_TAIL_PREV's 1 restarts
        # the effect each time it ends, so every post of the timer lived on: Khezu's aura piled up until his own
        # lightning / roar effects stopped showing, Zamtrios' 1018 head mist stayed after his death (Discord report,
        # 2026-12-04). 4U posts these again on its timer (0x919f38)
        rec[1 + rec[0] + 2 + 0x3a] = 0
        body2 += bytes(rec)
        notes.append('aura: MEF %d -> PEL u list 2 record %d, %s element %d, joint %d, every %g f, scale %.2f, offset %s' % (
            r['id'], r['id'] + AURA_PEL, path.split('\\')[-1], r['k'], r['joint'], r['interval'], r['scl'][0],
            [round(x) for x in r['pos']]))
    for path, r in code:
        if path not in new:
            d4 = S[(path, E.T['EFL'])]
            new[path] = (E.T['EFL'], E.convert_efl(d4, intensity=True))
            assert not E.check_efl(new[path][1])[1], path
            need |= set(E.efl_paths(d4))
        body2 += E.pel_record(path, r, S)
        notes.append('code: PEL u list 2 record %d, %s element %d' % (r['id'], path.split('\\')[-1], r['k']))
    conv, log = {'TEX': {}, 'EAN': {}, 'MRL': {}, 'MOD': {}}, []
    E.resources(S, need, conv, log, {})
    assert not [l for l in log if 'MISSING' in l or 'NOT converted' in l], (gid, log)
    notes += ['aura: ' + l for l in log if l.startswith('MODEL')]
    res = [(p, E.T[k], conv[k][p]) for k in ('TEX', 'EAN', 'MRL', 'MOD') for p in sorted(conv[k])]   # effect_set's load order
    out = gp[0][:8] + b''.join(struct.pack('<I', n) + b for n, b in lists[:2])
    out += struct.pack('<I', n2 + len(recs) + len(code)) + body2
    return res + [(p, t, d) for p, (t, d) in new.items()], pel, out, notes


def add_aura(gid, e4, p4, ents):
    """a port's arc entries with the aura in: its PEL u replaced, the aura's files it does not ship yet put before it
    (its own conversions of the same paths kept: their soil / chunk colours), notes"""
    res, pel, pel_u, notes = aura(gid, e4, p4, ents)
    have = {(p, t) for p, t, _ in ents}
    add = [e for e in res if (e[0], e[1]) not in have]
    out = []
    for p, t, d in ents:
        if (p, t) == (pel, efl4u2gu.T['PEL']):
            out += add
            d = pel_u
        out.append((p, t, d))
    notes.append('aura: %d files added (%s), %d shipped by the port already' % (
        len(add), sorted(p.split('\\')[-1] for p, t, _ in add), len(res) - len(add)))
    return out, notes


def heavens_mount(rom, gid, e4, ents, ents4, notes):
    """{arc path: data} of the species' four area files with map 24 from its 4U stage-5 data (AREA)"""
    cmd = [d for p, t, d in ents4 if re.search(r'\\data\\em\d{3}_cmd$', p)]
    assert len(cmd) == 1, '%s: 4U em%03d has %d AI tables' % (gid, e4, len(cmd))
    kinds = {'enemy\\%s\\%s' % (k, gid): k for k in routes_hm.FILES}
    files = {kinds[p]: d for p, t, d in ents if p in kinds}
    assert len(files) == len(kinds) == sum(1 for p, t, d in ents if p in kinds), '%s: area files' % gid
    new = routes_hm.area_files(rom, e4, cmd[0], files, *HEAVENS_MOUNT[gid], notes, PASS_THROUGH.get(gid, ()))
    return {p: new[k] for p, k in kinds.items()}


def specular_map(m, cb_offsets, r4, h4):
    """mrl_anim.specular_relative for GU material m (its own fSpecularColor / fShininess) under the frenzy entries of 4U
    material h4 (its static fMaterialStdSpecular as the normal value)"""
    def gu(var):
        fo, rows, cols = mrl.cb_layout(0x22, '$Globals')[var]
        return struct.unpack_from('<%df' % (rows * cols), m['block'], cb_offsets['$Globals'] + 4 * fo)
    m4 = [x for x in r4['mats'] if x['name'] == h4][0]
    std = [v for n, t, v in m4['params'] if t == 1 and n == 'CBMaterialStd'][0]
    normal4 = mrl_anim.static_constants(m4['block'][std:])[('$Globals', 'fSpecularColor')]
    return mrl_anim.specular_relative(gu('fSpecularColor'), gu('fShininess')[0], normal4)


# GU Gore Magala's lingering virus patches for frenzied and Apex monsters (a LABELLED ADDITION, the maintainer's
# decision from 4U footage; no 4U code posts them for such a monster: module/frenzy.c "Virus patches"). A patch is GU
# Gore's virus area (0xfc3764), no shell: the module lays it and posts its effect, PEL u list 2 record PATCH_RECS[0]
# while it lasts and PATCH_RECS[1] at its end (Gore's code-effect ids 1001 / 1002 through his table 0x16a84d4). One
# copy of the PEL under our own path (GU's two records, same ids) with GU's EFLs and a copy of Gore's PTS u (his PEL's
# sound pair) under our own path, its record-30 entry silenced (PATCH_SILENT), the same bytes in every frenzy and Apex
# arc, so the module finds both by path hash
# (port.c port_resource) whichever arc loaded them: no file ID (the frenzy arcs keep GU's manifests and a shared
# package has no FILE section), allocations.toml untouched.
PATCH_ARC = '/nativeNX/arc/enemy/em071_00.arc'
PATCH_PEL = ('effect\\pel\\em\\em071_00u', 'effect\\pel\\em\\em071_15u')    # GU Gore's PEL u -> ours (two records)
PATCH_PTS = ('sound\\pts\\em\\em071_00u', 'sound\\pts\\em\\em071_15u')   # its sound pair (0xb628 beside 0xb624) -> ours
# Gore's PTS entry for record 30 (effect type 2, id 30) loops request 208 every 82 frames from the bank of the monster
# posting it (subclass 1, index 0; S, the call not traced), heard "way too loud" (the maintainer, 2026-12-10). Ours
# asks for request PATCH_SILENT, which no GU request file has (no GU request id is above 9999); the module plays Gore's
# hum itself, quieter (module/frenzy.c PATCH_SE, tools/se4u.py GU_SE)
PATCH_SILENT = 0xFFFF
PATCH_FX_TABLE = 0x16a84d4                  # Gore's code-effect table: id 1000 + k -> PEL u list 2 record [k] (0xfc3c64)
PATCH_RECS = (30, 31)                       # ids 1001 (0xfc3764, the area's start) / 1002 (0xfb2490, its end)
PATCH_C = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'module', 'frenzy.c')


def _phash(path):
    import zlib
    return zlib.crc32(path.encode('ascii')) ^ 0xFFFFFFFF


def virus_patches(rom, ents):
    """[(path, type, bytes)] to append to the arc ents (the patch effects, our PEL, Gore's PTS u), notes; files ents
    holds already with the same bytes are left out"""
    E = efl4u2gu
    gore = arcpack.read(rom.read(PATCH_ARC))[1]
    img = open(paths.GU_MAIN, 'rb').read()
    assert struct.unpack_from('<3i', img, PATCH_FX_TABLE) == (-1,) + PATCH_RECS, 'GU Gore\'s code-effect table'
    # our PEL u: GU Gore's list-2 records PATCH_RECS (same ids: the file is ours), lists 0 / 1 empty
    G = {(p, t): data for p, t, data in gore}
    pu = G[(PATCH_PEL[0], E.T['PEL'])]
    n2, body2 = E.pel_lists(pu)[2]
    body, i, efl, found = b'', 0, set(), []
    for _ in range(n2):
        r = body2[i:i + 3 + body2[i] + 160]
        if struct.unpack_from('<H', r, len(r) - 160 + 0x30)[0] in PATCH_RECS:
            body += r
            efl.add(r[1:1 + r[0]].decode('ascii'))
            found.append(struct.unpack_from('<H', r, len(r) - 160 + 0x30)[0])
        i += len(r)
    assert found == list(PATCH_RECS), ('GU Gore\'s PEL u list 2', found)
    pel_u = pu[:8] + struct.pack('<II', 0, 0) + struct.pack('<I', len(found)) + body
    assert [n for n, _ in E.pel_lists(pel_u)] == [0, 0, len(found)]
    # the effects: the EFLs and everything they name, as GU's (paths, types, bytes), in GU's arc order
    paths_g = {p for p, _, _ in gore}
    need, todo = set(), set(efl)
    while todo:
        p = todo.pop()
        assert p in paths_g, ('Gore\'s arc lacks', p)
        need.add(p)
        for t2, data in [(t, x) for (q, t), x in G.items() if q == p]:
            todo |= {x.decode() for x in re.findall(rb'effect\\[ -~]+?(?=\0)', data)} - need
    fx = [(p, t, data) for p, t, data in gore if p in need]
    pts = [(p, t, data) for p, t, data in gore if p == PATCH_PTS[0]]
    assert len(pts) == 1 and not re.search(rb'[a-z]+\\[ -~]{4,}', pts[0][2])
    import xfs
    root = xfs.parse(pts[0][2])
    hit = [o for o in xfs.walk(root) if o.get('mEffectType') == 2 and o.get('mUniqueID') == PATCH_RECS[0]]
    assert len(hit) == 1 and hit[0]['mReqNo'] == 208, 'GU Gore\'s PTS entry for record %d' % PATCH_RECS[0]
    hit[0]['mReqNo'] = PATCH_SILENT
    assert not [o for o in xfs.walk(root) if o.get('mEffectType') == 2 and o.get('mUniqueID') == PATCH_RECS[1]], \
        'GU Gore\'s PTS has a sound for record %d' % PATCH_RECS[1]
    pts = [(PATCH_PTS[1], pts[0][1], xfs.build(pts[0][2], root))]
    out = fx + [(PATCH_PEL[1], E.T['PEL'], pel_u)] + pts
    # the module names the two path hashes, their types and the records
    csrc = open(PATCH_C, encoding='utf-8').read()
    num = lambda name: int(re.search(r'#define %s\s+(0x[0-9a-f]+|\d+)u' % name, csrc).group(1), 0)
    assert (num('PATCH_PEL_HASH'), num('T_PEL')) == (_phash(PATCH_PEL[1]), E.T['PEL']), 'module/frenzy.c PEL'
    assert (num('PATCH_PTS_HASH'), num('T_PTS')) == (_phash(PATCH_PTS[1]), pts[0][1]), 'module/frenzy.c PTS'
    assert (num('PATCH_EFX_ON'), num('PATCH_EFX_OFF')) == PATCH_RECS, 'module/frenzy.c records'
    have = {(p, t): data for p, t, data in ents}
    for p, t, data in out:
        assert have.get((p, t), data) == data, 'the arc holds %s with other bytes' % p
    add = [e for e in out if (e[0], e[1]) not in have]
    notes = ['virus patches: GU Gore\'s PEL u list 2 records %s as %s (%d EFLs, %d files), PTS %s; %d files added, '
             '%d bytes' % (found, PATCH_PEL[1], len({p for p, t, _ in fx if t == E.T['EFL']}), len(fx),
                           PATCH_PTS[1].split('\\')[-1], len(add), sum(len(e[2]) for e in add))]
    return add, notes


def build(gid, lv2=False):
    if gid not in SPECIES and gid not in AREA_ONLY:
        raise SystemExit('%s: not one of the 29 GU-native species 4U can frenzy (SPECIES) nor AREA_ONLY' % gid)
    e4 = SPECIES.get(gid) or AREA_ONLY[gid]
    p4 = os.path.join(paths.DUMP, 'romfs', 'data', 'em%03d.arc' % e4)
    if not os.path.exists(p4):
        raise SystemExit('missing 4U arc %s' % p4)
    rom = RomFS(paths.GU_ROMFS)
    dg_arc = rom.read('/nativeNX/arc/enemy/%s.arc' % gid)
    ver, ents = arcpack.read(dg_arc)
    _, ents4 = arcpack.read(open(p4, 'rb').read())
    if gid in AREA_ONLY:
        notes = []
        area = heavens_mount(rom, gid, e4, ents, ents4, notes)
        return arcpack.build([(p, t, area.get(p, d)) for p, t, d in ents]), notes
    num = gid[2:5]
    P = 'enemy\\em%s\\%s\\mod\\' % (num, gid)
    stem, stem4 = P + gid, 'enemy\\em%03d\\mod\\em%03d' % (e4, e4)
    G = {(p, t): k for k, (p, t, _) in enumerate(ents)}
    F4 = {(p, t): data for p, t, data in ents4}
    dg, rgb, xfs = (ents[G[(stem, T[k])]][2] for k in ('MOD', 'MRL', 'XFS'))
    d4, r4b = F4[(stem4, T['MOD'])], F4[(stem4, T['MRL'])]
    mg, m4, rg, r4 = modlib.parse(dg), modlib.parse(d4), mrl.read(rgb), mrl.read(r4b)
    assert gu_mod(dg, mg) == dg, '%s: MOD rebuild differs from GU\'s file' % gid
    assert gu_mrl(rgb, rg) == rgb, '%s: MRL rebuild differs from GU\'s file' % gid
    try:
        anims4 = mrl_anim.material_anims(r4b)[1]
    except struct.error as ex:
        raise SystemExit('%s: 4U em%03d MRL animations not readable by tools/mrl_anim.py (%s)' % (gid, e4, ex))
    want = {mrl.name_hash(n): n for n in LV1 + (LV2 if lv2 else ())}
    notes = []
    # material animations on GU's materials of the same name (or MATERIAL_MAP's)
    anims, conv = {}, {}
    gnames = {mrl.name_hash(n) for n in mg['material_names']}
    names4 = {mrl.name_hash(n): n for n in m4['material_names']}
    for h4, entries in anims4.items():
        sel = [e for e in entries if e['name'] in want]
        if not sel: continue
        name4 = names4.get(h4, '%08x' % h4)
        h = mrl.name_hash(MATERIAL_MAP[gid][name4]) if name4 in MATERIAL_MAP.get(gid, {}) else h4
        if h not in gnames:
            notes.append('4U material %s (%d frenzy entries) has no GU material of its name: not converted' % (name4, len(sel)))
            continue
        i = [k for k, m in enumerate(rg['mats']) if m['name'] == h][0]
        m = rg['mats'][i]
        cbw, cbo = {}, {}
        for k in range(m['words'][6] & 0xFFF):
            a, v, word = struct.unpack_from('<III', m['block'], 12 * k)
            if a & 0xF == 1: cbw[mrl.rec_name(0x22, word)], cbo[mrl.rec_name(0x22, word)] = word, v
        spec = specular_map(m, cbo, r4, h4) if any(
            mrl_anim.var_name(0x20, t['cb'], t['var'])[1] == 'fMaterialStdSpecular' for e in sel for t in e['tracks']) else None
        if i in conv:
            cbw, done = conv[i]
            assert mrl_anim.gu_entries(sel, cbw, extra=spec) == done, '%s: 4U %s differs from the entries already on its GU material' % (gid, name4)
            notes.append('4U material %s: same entries as the ones already on its GU material' % name4)
            continue
        old = mrl_anim.parse(m['anim']) if m['anim'] else []
        assert not {e['name'] for e in old} & set(want), '%s: GU material %08x has frenzy entries already' % (gid, h)
        old = [dict(name=e['name'], frames=e['frames'], flags=e['flags'], tracks=e['tracks']) for e in old]
        assert not old or mrl_anim.build(old) == m['anim'], '%s: GU animation block of %08x does not round-trip' % (gid, h)
        conv[i] = cbw, mrl_anim.gu_entries(sel, cbw, extra=spec)
        anims[i] = mrl_anim.build(old + conv[i][1])
        dropped = sum(1 for e in sel for t in e['tracks'] if mrl_anim.var_name(0x20, t['cb'], t['var']) not in mrl_anim.TRACK_MAP)
        gname = [n for n in mg['material_names'] if mrl.name_hash(n) == h][0]
        notes.append('GU material %s: + %s%s%s' % (gname, [want[e['name']] for e in sel], ' (4U %s)' % name4 if h != h4 else '',
                     ', %d 4U tracks without a GU equivalent dropped' % dropped if dropped else ''))
    if not anims and not any(is_overlay(n) for n in m4['material_names']):
        raise SystemExit('%s: 4U em%03d has no frenzy layer GU can take' % (gid, e4))
    new_tex, new_mats, groups = [], [], []
    mod_out = dg
    extra, fmats = frenzy_plan(gid, e4, mg, m4)
    if extra or any(is_overlay(n) for n in m4['material_names']):
        mod_out, groups, gmats, moved = overlay_mod(dg, mg, d4, m4, SNAP.get(gid), extra, [a for a, _ in fmats])
        if gid in SNAP:
            notes.append('overlay: %d vertices more than %g units from GU\'s surface moved onto GU group %d' % (
                moved, SNAP_MIN, SNAP[gid]))
        arc_names = {p for p, t, _ in ents}

        def texture_4u(name):
            """(GU MRL texture index, path) of the 4U albedo of material `name`, converted once into the arc; under a
            name of its own where GU's arc has that name (GU's own painting, EYE_TEMPLATE)"""
            mm = [m for m in r4['mats'] if m['name'] == mrl.name_hash(name)][0]
            src = r4['textures'][[v for n, t, v in mm['params'] if n == 'tAlbedoMap'][0] - 1][1]
            path = P + src.split('\\')[-1].replace('em%03d' % e4, gid)
            if path in arc_names:
                path = path[:-3] + '_frenzy_BM' if path.endswith('_BM') else path + '_frenzy'
            assert path not in arc_names, '%s: GU has a texture %s already' % (gid, path)
            if path not in [p for p, _ in new_tex]:
                new_tex.append((path, tex.encode_gu(tex.decode(F4[(src, T['TEX'])]), 'bc3')))
            return len(rg['textures']) + 1 + [p for p, _ in new_tex].index(path), path

        for name, gi in gmats:
            idx, path = texture_4u(name)
            w, block, states = overlay_material(rom, r4, name, idx)
            new_mats.append((w, block))
            notes.append('overlay material %s (GU material %d): %s, states %s, texture %s (4U\'s, converted)' % (
                name, gi, OVERLAY_TEMPLATE, states, path.split('\\')[-1]))
        for gu_name, name in fmats:
            mm = [m for m in r4['mats'] if m['name'] == mrl.name_hash(name)][0]
            idx, path = texture_4u(name)
            if any(n == 'CBMaterialConstant' for n, t, v in mm['params'] if t == 1):
                key = OVERLAY_TEMPLATE
            else:
                key = EYE_TEMPLATE[[x for x in mm['states'] if x and x.startswith('BS')][0]]
            w, block, states = overlay_material(rom, r4, name, idx, gu_name, key)
            new_mats.append((w, block))
            notes.append('frenzy material %s (4U %s, GU material %d): %s, states %s, texture %s (4U\'s, converted)' % (
                gu_name, name, mg['materials'] + len(new_mats) - 1, key, states, path.split('\\')[-1]))
        for k, (g, mi) in sorted(extra.items()):
            x = m4['mesh_list'][k]
            notes.append('frenzy mesh: 4U mesh %d (group %d, %s, %d vertices) -> GU group %d, material %d' % (
                k, x['group'], m4['material_names'][x['material']], x['numVertices'], g, mi))
        r, states = emdata4u.parse_xfs_states(xfs)
        data, nobj = emdata4u.xfs_states(states)
        assert data == xfs[r:], 'XFS round trip differs: emdata4u.xfs_states no longer matches GU files'
        data, nobj = emdata4u.xfs_states([st + [(g, 0) for g in groups] for st in states])
        head = bytearray(xfs[:r])
        struct.pack_into('<I', head, 8, nobj)
        xfs = bytes(head) + data
        notes.append('overlay: %d meshes in groups %s, hidden in all %d parts states' % (
            modlib.parse(mod_out)['meshes'] - mg['meshes'], groups, len(states)))
    mrl_out = gu_mrl(rgb, rg, [p for p, _ in new_tex], new_mats, anims)
    area = heavens_mount(rom, gid, e4, ents, ents4, notes) if gid in HEAVENS_MOUNT else {}
    aura_res, pel, pel_out, aura_notes = aura(gid, e4, p4, ents, code=WYSTONE_RECS + (APEX_BOUNCE_RECS if lv2 else []))
    notes += aura_notes
    assert not {(p, t) for p, t, _ in ents} & {(p, t) for p, t, _ in aura_res}, '%s: GU has an aura resource path already' % gid
    out = []
    for p, t, data in ents:
        if (p, t) == (pel, efl4u2gu.T['PEL']):
            out += aura_res
            data = pel_out
        elif (p, t) == (stem, T['MRL']):
            out += [(tp, T['TEX'], tb) for tp, tb in new_tex]
            data = mrl_out
        elif (p, t) == (stem, T['MOD']):
            data = mod_out
        elif (p, t) == (stem, T['XFS']):
            data = xfs
        elif p in area:
            data = area[p]
        out.append((p, t, data))
    return arcpack.build(out), notes


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    if not args:
        raise SystemExit(__doc__)
    gid = args[0]
    dst = args[1] if len(args) > 1 else os.path.join(paths.DUMP, 'frenzy_arcs', gid + '.arc')
    data, notes = build(gid, '--lv2' in sys.argv)
    if gid in SPECIES:                  # the frenzy arcs (AREA_ONLY's Gore arc: area data only)
        ents = arcpack.read(data)[1]
        add, pn = virus_patches(RomFS(paths.GU_ROMFS), ents)
        data, notes = arcpack.build(ents + add), notes + pn
    os.makedirs(os.path.dirname(os.path.abspath(dst)), exist_ok=True)
    with open(dst, 'wb') as f:
        f.write(data)
    for n in notes:
        print('  ' + n)
    print('%s -> %s (%d bytes)' % (gid, dst, len(data)))
