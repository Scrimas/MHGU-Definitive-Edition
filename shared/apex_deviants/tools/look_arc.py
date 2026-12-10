"""look_arc.py : an Apex Deviant's arc nativeNX/arc/enemy/emNNN_14.arc, loaded instead of GU's emNNN_04.arc while an
Apex Deviant quest names that Deviant (module/frenzy.c frenzy_arc_path: variant 14). GU's arc, its paths and file names
kept (as the frenzy arcs), with:

  tint   Normal_to_VirusLv2 / VirusLv2_to_Normal (module/frenzy.c plays them) on the body materials: every opaque
         material with meshes, not the eye, whose GU animations leave its colour and specular alone. The entries are
         the Apex donor's 4U ones of its tinted body material (the donor's 4U base arc, as tools/frenzy_arc.py --lv2
         takes them), the albedo end replaced by the Deviant's TINT (default the donor's), the specular relative to the
         Deviant material's own (frenzy_arc.specular_map)
  eye    the eye mesh (DEVIANTS) copied into the first free group from 50 (vertex and index data shared, envelopes
         copied) on a copy of the eye material with albedo RED and emission 1, hidden in every parts state:
         module/frenzy.c s_dev shows that group and hides GU's eye groups while Apex. No eye mesh: no red eye
  aura   the donor's 4U MEF records 1013 (the head smoke, moved to the Deviant's head joint HEAD), 1027 / 1028 / 1030 /
         1031 from its 4U Apex arc (frenzy_arc.aura), sized to the Deviant (aura_scale) and moved by AURA_SHIFT, the
         Wystone and Apex bounce records, the virus patches
  hard   bodydata flag 4 of +12 (the Apex hardness module/frenzy.c's bounce reads; GU leaves the bit unused, its own
         set bits on Diablos and Bloodbath are 4U leftovers, notes "Hardness"): Grimclaw, Thunderlord and Bloodbath
         take their base's 4U Apex set by the twin match of monsters/apex/tools/build_apex_arc.py (C); the other 15
         the donor's, each volume the flag of the donor's 4U Apex volume nearest to it with both models' volumes
         scaled to one box (the maintainer: a set per Deviant in the same spirit; the donors are by body plan), except
         the parts of PARTS

  look_arc.py NAME [OUT] [--tint R,G,B] [--red R,G,B]
      NAME as in DEVIANTS (Redhelm, ...); OUT default dump/apex_deviants/emNNN_14.arc
"""
import os, struct, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import paths
sys.path.insert(1, paths.GU_PY)
from romfs import RomFS
import arcpack, efl4u2gu, emdata4u, frenzy_arc, mod as modlib, mod4u2gu, mrl, mrl_anim, mrl_build
import numpy as np
sys.path.insert(0, os.path.join(ROOT, 'monsters', 'apex', 'tools'))
import build_apex_arc

T = frenzy_arc.T
# the Apex donors (module/frenzy.c s_dev `apex`): 4U base em, 4U Apex em
DONORS = {'rajang': (19, 112), 'deviljho': (42, 113), 'zinogre': (48, 114), 'gravios': (40, 115),
          'diablos': (99, 119), 'tigrex': (11, 121), 'seregios': (88, 122)}
# name: GU arc, Apex donor, the eye mesh copied (notes/apex-deviants.md "Look", C; Silverwind's 40 / 41 and Boltreaver's
# 58 / 57 are one eye in two parts states, same place, never shown together; Elderfrost's 55 is its outline), head
# joint for the 1013 smoke: the base's 4U
# aura joint (module/frenzy.c s_aura) where it has one, else the bone its eye mesh is skinned to (C: every eye vertex
# on it); Rustrazor and Soulseer have no eye: Daimyo's 1 (Ceanataur's class derives from his, his PEL list 2 posts on
# 1) and 3 (Soulseer's PEL list 1 posts on 3), S
DEVIANTS = {
    'Redhelm': ('em060_04', 'rajang', (19,), 3),
    'Snowbaron': ('em061_04', 'rajang', (2,), 3),
    'Stonefist': ('em019_04', 'gravios', (), 1),
    'Dreadqueen': ('em001_04', 'seregios', (37,), 3),
    'Drilltusk': ('em066_04', 'diablos', (0,), 3),
    'Silverwind': ('em037_04', 'tigrex', (40,), 2),
    'Crystalbeard': ('em045_04', 'deviljho', (0,), 3),
    'Deadeye': ('em018_04', 'seregios', (24,), 3),
    'Dreadking': ('em002_04', 'seregios', (31,), 3),
    'Thunderlord': ('em057_04', 'zinogre', (14,), 3),
    'Grimclaw': ('em032_04', 'tigrex', (22,), 3),
    'Hellblade': ('em080_04', 'deviljho', (54,), 3),
    'Nightcloak': ('em079_04', 'seregios', (63,), 3),
    'Rustrazor': ('em020_04', 'gravios', (), 1),
    'Soulseer': ('em082_04', 'zinogre', (), 3),
    'Boltreaver': ('em081_04', 'seregios', (58,), 3),
    'Elderfrost': ('em083_04', 'rajang', (56,), 2),
    'Bloodbath': ('em007_04', 'diablos', (37,), 3),
}
TINT = {}                       # name: (r, g, b) albedo at full Apex, the maintainer's pick from the previews
# name: forward offset of the aura records 4U puts on no joint (they spawn at the monster's position, its root). The
# other Deviants' legs line up with their donor's scaled body, so 4U's spot fits them; Drilltusk's root is at his hind
# legs with most of his body (head and jaw) ahead of it, so the donor's aura sat under his tail (side views of the hit
# volumes and offline renders of PEL 4030 at 0 / 230 / 460: the maintainer picked 230, 2026-12-10)
AURA_SHIFT = {'Drilltusk': 230.0}
RED = (1.0, 0.12, 0.12)         # the red eye's albedo (x the eye texture), G
LV2 = ('Normal_to_VirusLv2', 'VirusLv2_to_Normal')    # the only two: a Deviant is Apex or normal (frenzy.c s_to)
APEX_MEF = (1013, 1027, 1028, 1030, 1031)
OWN_APEX = ('Grimclaw', 'Thunderlord', 'Bloodbath')     # their base has a 4U Apex (decision 10)
T_BODY = 0x1ac7b52d
# the maintainer's parts (2026-12-09, from renders of the transfer), as the bone A of the volumes: the crabs' head (1),
# claws (62 / 63, 72 / 73) and back shell (142 / 143) instead of the transfer, which has no crab to go by;
# Snowbaron's lower back (0, the hips: its capsule to the tail and the belly) on top of it
CRAB = (1, 62, 63, 72, 73, 142, 143)
PARTS = {'Stonefist': (CRAB, False), 'Rustrazor': (CRAB, False), 'Snowbaron': ((0,), True)}


def arc_4u(em):
    p = os.path.join(paths.DUMP, 'romfs', 'data', 'em%03d.arc' % em)
    if not os.path.exists(p): raise SystemExit('missing 4U arc %s' % p)
    return p, arcpack.read(open(p, 'rb').read())[1]


def donor_entries(e4):
    """(4U MRL read, its tinted body material's name hash, its LV2 entries): the first 4U material with both LV2
    entries animating albedo and specular (4U's body; the other tinted materials have albedo only)"""
    _, ents4 = arc_4u(e4)
    d = [x for p, t, x in ents4 if (p, t) == ('enemy\\em%03d\\mod\\em%03d' % (e4, e4), T['MRL'])][0]
    r4, anims4 = mrl.read(d), mrl_anim.material_anims(d)[1]
    want = [mrl.name_hash(n) for n in LV2]
    for m in r4['mats']:
        sel = sorted((e for e in anims4.get(m['name'], ()) if e['name'] in want), key=lambda e: want.index(e['name']))
        names = {mrl_anim.var_name(0x20, t['cb'], t['var'])[1] for e in sel for t in e['tracks']}
        if len(sel) == 2 and {'fMaterialStdAlbedoColor', 'fMaterialStdSpecular'} <= names:
            return r4, m['name'], sel
    raise SystemExit('4U em%03d: no material with both %s on albedo and specular' % (e4, LV2))


def tint_materials(mg, rg):
    """GU material indices (MRL order) the tint goes on (the docstring's rule)"""
    used = {x['material'] for x in mg['mesh_list']}
    out = []
    for i, m in enumerate(rg['mats']):
        names = [n for n in mg['material_names'] if mrl.name_hash(n) == m['name']]
        if not names or mg['material_names'].index(names[0]) not in used or 'eye' in names[0]: continue
        if m['states'][0] != 'BSSolid': continue          # the blend state (a 5th BS* state is another kind, S)
        animated = {mrl_anim.var_name(0x22, t['cb'], t['var'])[1]
                    for e in (mrl_anim.parse(m['anim']) if m['anim'] else ()) for t in e['tracks']}
        if animated & {'fAlbedoColor', 'fSpecularColor'}: continue
        out.append(i)
    return out


def tint(gid, mg, rg, r4, h4, sel, rgb):
    """{GU material index: new animation block}, notes"""
    anims, notes, donor = {}, [], None
    for i in tint_materials(mg, rg):
        m = rg['mats'][i]
        cbw, cbo = {}, {}
        for k in range(m['words'][6] & 0xFFF):
            a, v, word = struct.unpack_from('<III', m['block'], 12 * k)
            if a & 0xF == 1: cbw[mrl.rec_name(0x22, word)], cbo[mrl.rec_name(0x22, word)] = word, v
        new = mrl_anim.gu_entries(sel, cbw, extra=frenzy_arc.specular_map(m, cbo, r4, h4))
        alb = [t for e in new for t in e['tracks'] if mrl_anim.var_name(0x22, t['cb'], t['var'])[1] == 'fAlbedoColor']
        donor = donor or alb[0]['keys'][-1][1:4]          # Normal_to_VirusLv2's end
        for t in alb:
            assert all(k[1:4] in ((1.0, 1.0, 1.0), donor) for k in t['keys']), '%s: albedo keys %s' % (gid, t['keys'])
            t['keys'] = [k if k[1:4] == (1.0, 1.0, 1.0) else (k[0],) + tuple(rgb or donor) + k[4:] for k in t['keys']]
        old = mrl_anim.parse(m['anim']) if m['anim'] else []
        assert not {e['name'] for e in old} & {e['name'] for e in new}, '%s: GU material %d has Lv2 entries' % (gid, i)
        old = [dict(name=e['name'], frames=e['frames'], flags=e['flags'], tracks=e['tracks']) for e in old]
        assert not old or mrl_anim.build(old) == m['anim'], '%s: GU animation block of %d does not round-trip' % (gid, i)
        anims[i] = mrl_anim.build(old + new)
        name = [n for n in mg['material_names'] if mrl.name_hash(n) == m['name']][0]
        notes.append('tint: %s + %s' % (name, list(LV2)))
    notes.append('tint: albedo (1, 1, 1) -> %s (%s)' % (tuple(round(x, 3) for x in rgb or donor),
                                                         'TINT' if rgb else 'the donor\'s'))
    return anims, notes


def red_eye(dg, mg, rg, xfs, eyes, red):
    """(MOD, MRL material entry (words, block), XFS, group, notes) with the eye meshes copied into a free group"""
    used = {g[0] for g in mg['group_list']}
    grp = min(g for g in range(50, 256) if g not in used)
    mats = {mg['mesh_list'][k]['material'] for k in eyes}
    assert len(mats) == 1, 'eye meshes on %d materials' % len(mats)
    name = mg['material_names'][mats.pop()]
    src = [x for x in rg['mats'] if x['name'] == mrl.name_hash(name)][0]
    w, block = list(src['words']), bytearray(src['block'])
    mrl_build.set_constant(w, block, '$Globals', 'fAlbedoColor', red)
    mrl_build.set_constant(w, block, '$Globals', 'fEmissionColor', (1.0, 1.0, 1.0))
    # material type 0 (w6 bits 21-28, mrl_build 'mtype'), the default most materials carry: classes find materials by
    # type (C: Nightcloak's 0xff2a0c takes types 2 / 3 / 4 / 8 for its cloak fade, 8 its eye), and a copy keeping the
    # eye's type replaced the eye there, so the eye's fade_out was played on a material without it and the cloak never
    # finished (2026-12-09 playtest: fade step 1 for the rest of the fight)
    w[6] &= ~(0xFF << 21)
    new_name = name + '_apex'
    assert new_name not in mg['material_names']
    w[1] = mrl_build.name_hash(new_name)
    start, acc = [], 0
    for x in mg['mesh_list']:
        start.append(acc)
        acc += x['envelopes']
    assert acc == mg['envCount'], 'envelopes are not listed in mesh order'
    recs, envs, tris = [], b'', 0
    index = max(x['meshIndex'] for x in mg['mesh_list']) + 1
    for j, k in enumerate(eyes):
        x = mg['mesh_list'][k]
        f = list(struct.unpack('<HHIIIIIIIIBBHHHI', x['raw']))
        f[2] = (f[2] & ~0xFFFFFF) | grp | (mg['materials'] << 12)
        f[12] = index + j
        recs.append(struct.pack('<HHIIIIIIIIBBHHHI', *f))
        o = mg['envelopes_off'] + 144 * start[k]
        envs += dg[o:o + 144 * x['envelopes']]
        tris += len(mod4u2gu.strip_triangles(mg['ib'], x['indexStart'], x['numIndices']))
    # the group's sphere encloses the eye groups' (G: x, y, z, radius)
    spheres = [g[1:] for g in mg['group_list'] if g[0] in {mg['mesh_list'][k]['group'] for k in eyes}]
    c = [sum(s[a] for s in spheres) / len(spheres) for a in range(3)]
    r = max(sum((s[a] - c[a]) ** 2 for a in range(3)) ** 0.5 + s[3] for s in spheres)
    og = mg['offsets']['groups']
    first = [i for i, g in enumerate(mg['group_list']) if g[0] == mg['mesh_list'][eyes[0]]['group']][0]
    grec = struct.pack('<I', grp) + dg[og + 32 * first + 4:og + 32 * first + 16] + struct.pack('<4f', *c, r)
    mod = frenzy_arc.gu_mod(dg, mg, [grec], [new_name], recs, [envs[i:i + 144] for i in range(0, len(envs), 144)],
                            tris=tris)
    hdr, states = emdata4u.parse_xfs_states(xfs)
    data, nobj = emdata4u.xfs_states(states)
    assert data == xfs[hdr:], 'XFS round trip differs'
    data, nobj = emdata4u.xfs_states([st + [(grp, 0)] for st in states])
    head = bytearray(xfs[:hdr])
    struct.pack_into('<I', head, 8, nobj)
    eye_groups = sorted({mg['mesh_list'][k]['group'] for k in eyes})
    notes = ['eye: meshes %s (groups %s, %s) -> group %d, material %s (albedo %s, emission 1), hidden in all %d parts '
             'states' % (list(eyes), eye_groups, name, grp, new_name, red, len(states))]
    return mod, (w, bytes(block)), bytes(head) + data, grp, notes


def records(d):
    return [d[16 + 44 * i:60 + 44 * i] for i in range(struct.unpack_from('<I', d, 8)[0])]


def is_hard(r):
    return struct.unpack_from('<H', r, 12)[0] & 4


def hardness(name, dg, body, e4b, e4a):
    """(the Deviant's bodydata with the Apex hardness, notes)"""
    notes = []
    if name in OWN_APEX:
        class Par:
            data = staticmethod(lambda k: {build_apex_arc.BODY: body, 0: dg}[k])
        out = build_apex_arc.hard_bodydata({'e4a': e4a, 'e4b': e4b}, Par, notes)
        return out, notes + ['hardness: the base\'s 4U Apex em%03d set (twin match)' % e4a]
    g_recs = records(body)
    u_recs = records(emdata4u.bodydata(emdata4u.load_4u('em%03d' % e4a)['emd'], 8))
    _, ents4 = arc_4u(e4a)
    m4 = next(d for p, t, d in ents4 if (p, t) == ('enemy\\em%03d\\mod\\em%03d' % (e4b, e4b), T['MOD']))
    G, U = build_apex_arc.volumes(dg, g_recs), build_apex_arc.volumes(m4, u_recs)
    # bone 255: the whole-body spheres round the model origin, soft in every 4U Apex set (C), left out of the box
    gi = [i for i, r in enumerate(g_recs) if struct.unpack_from('<H', r, 0)[0] != 255]
    ui = [k for k, r in enumerate(u_recs) if struct.unpack_from('<H', r, 0)[0] != 255]
    assert not any(is_hard(u_recs[k]) for k in range(len(u_recs)) if k not in ui), 'a bone-255 4U Apex volume is hard'

    def box(V, idx):
        P = np.array([p for i in idx for p in V[i][:2]])
        lo, hi = P.min(0), P.max(0)
        return [((V[i][0] - lo) / (hi - lo), (V[i][1] - lo) / (hi - lo)) for i in range(len(V))]
    Gn, Un = box(G, gi), box(U, ui)
    gap = build_apex_arc.gap
    bones, transfer = PARTS.get(name, ((), True))
    out = bytearray(body)
    for i in range(len(g_recs)):
        f = struct.unpack_from('<H', out, 16 + 44 * i + 12)[0] & ~4
        if struct.unpack_from('<H', g_recs[i], 0)[0] in bones: f |= 4
        elif transfer and i in gi:
            A, B = Gn[i]
            k = min(ui, key=lambda k: max(gap(A, *Un[k]), gap(B, *Un[k]), gap(Un[k][0], A, B), gap(Un[k][1], A, B)))
            if is_hard(u_recs[k]): f |= 4
        struct.pack_into('<H', out, 16 + 44 * i + 12, f)
    on = [i for i, r in enumerate(records(bytes(out))) if is_hard(r)]
    notes.append('hardness: %s -> GU records %s hard (%d of %d; GU had %s)' % (
        'donor 4U Apex em%03d (%d of %d volumes hard)%s' % (e4a, sum(1 for r in u_recs if is_hard(r)), len(u_recs),
                                                          ' + bones %s' % (bones,) if bones else '')
        if transfer else 'bones %s' % (bones,), on, len(on), len(g_recs), [i for i, r in enumerate(g_recs) if is_hard(r)]))
    return bytes(out), notes


def body_size(mod_data, body):
    """the diagonal of the box round a model's bodydata volumes in bind pose, bone 255 (the whole-body spheres round
    the origin) left out"""
    recs = [r for r in records(body) if struct.unpack_from('<H', r, 0)[0] != 255]
    P = np.array([p + s * rad for a, b, rad in build_apex_arc.volumes(mod_data, recs) for p in (a, b) for s in (-1, 1)])
    return float(np.linalg.norm(P.max(0) - P.min(0)))


def aura_scale(dg, body, e4b, e4a):
    """the Deviant's body size over its donor's 4U Apex body: the donor's aura records are sized for its own body,
    and on Elderfrost (3.8 x Rajang's) the aura was barely visible (the maintainer, 2026-12-10). Same-species pairs
    measure 0.99..1.05 (Thunderlord / Zinogre, Grimclaw / Tigrex, Bloodbath / Diablos), so the units agree"""
    _, ents4 = arc_4u(e4a)
    m4 = next(d for p, t, d in ents4 if (p, t) == ('enemy\\em%03d\\mod\\em%03d' % (e4b, e4b), T['MOD']))
    return body_size(dg, body) / body_size(m4, emdata4u.bodydata(emdata4u.load_4u('em%03d' % e4a)['emd'], 8))


def build(name, rgb=None, red=RED):
    gid, donor, eyes, head = DEVIANTS[name]
    e4b, e4a = DONORS[donor]
    rom = RomFS(paths.GU_ROMFS)
    ents = arcpack.read(rom.read('/nativeNX/arc/enemy/%s.arc' % gid))[1]
    stem = 'enemy\\em%s\\%s\\mod\\%s' % (gid[2:5], gid, gid)
    G = {(p, t): d for p, t, d in ents}
    dg, rgb_, xfs = (G[(stem, T[k])] for k in ('MOD', 'MRL', 'XFS'))
    mg, rg = modlib.parse(dg), mrl.read(rgb_)
    assert frenzy_arc.gu_mod(dg, mg) == dg, '%s: MOD rebuild differs from GU\'s file' % gid
    assert frenzy_arc.gu_mrl(rgb_, rg) == rgb_, '%s: MRL rebuild differs from GU\'s file' % gid
    r4, h4, sel = donor_entries(e4b)
    notes = ['donor: %s (4U em%03d / Apex em%03d), 4U material %08x' % (donor, e4b, e4a, h4)]
    anims, n = tint(gid, mg, rg, r4, h4, sel, rgb)
    notes += n
    mod_out, mats, eye_grp = dg, [], None
    if eyes:
        mod_out, mat, xfs, eye_grp, n = red_eye(dg, mg, rg, xfs, eyes, red)
        mats, notes = [mat], notes + n
    mrl_out = frenzy_arc.gu_mrl(rgb_, rg, (), mats, anims)
    p4a, _ = arc_4u(e4a)
    body_path = 'enemy\\body_data\\%s_bodydata' % gid
    scale = aura_scale(dg, G[(body_path, T_BODY)], e4b, e4a)
    res, pel, pel_out, n = frenzy_arc.aura(gid, e4b, p4a, ents, ids=APEX_MEF, need=APEX_MEF, groups=(e4a,),
                                           code=frenzy_arc.WYSTONE_RECS + frenzy_arc.APEX_BOUNCE_RECS, joint=head,
                                           scale=scale, shift=AURA_SHIFT.get(name, 0.0))
    notes += ['aura: x%.2f, the body size over the donor\'s' % scale] + n
    assert not {(p, t) for p, t, _ in ents} & {(p, t) for p, t, _ in res}, '%s: GU has an aura resource path' % gid
    out = []
    for p, t, d in ents:
        if (p, t) == (pel, efl4u2gu.T['PEL']):
            out += res
            d = pel_out
        elif (p, t) == (stem, T['MRL']): d = mrl_out
        elif (p, t) == (stem, T['MOD']): d = mod_out
        elif (p, t) == (stem, T['XFS']): d = xfs
        out.append((p, t, d))
    body, n = hardness(name, dg, G[(body_path, T_BODY)], e4b, e4a)
    notes += n
    out = [(p, t, body if (p, t) == (body_path, T_BODY) else d) for p, t, d in out]
    add, n = frenzy_arc.virus_patches(rom, out)
    return arcpack.build(out + add), notes + n, eye_grp


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    if not args or args[0] not in DEVIANTS:
        raise SystemExit(__doc__)
    def opt(flag):
        return tuple(float(x) for x in sys.argv[sys.argv.index(flag) + 1].split(',')) if flag in sys.argv else None
    rgb, red = opt('--tint'), opt('--red') or RED
    args = [a for a in args if a not in {sys.argv[sys.argv.index(f) + 1] for f in ('--tint', '--red') if f in sys.argv}]
    name = args[0]
    gid = DEVIANTS[name][0]
    dst = args[1] if len(args) > 1 else os.path.join(paths.DUMP, 'apex_deviants', gid[:6] + '14.arc')
    data, notes, grp = build(name, rgb or TINT.get(name), red)
    os.makedirs(os.path.dirname(os.path.abspath(dst)), exist_ok=True)
    with open(dst, 'wb') as f:
        f.write(data)
    for n in notes:
        print('  ' + n)
    print('%s %s -> %s (%d bytes)' % (name, gid, dst, len(data)))
