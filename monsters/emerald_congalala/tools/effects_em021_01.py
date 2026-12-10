"""effects_em021_01.py : Emerald Congalala's own effects for build_em021_01_arc.py: his PEL u (manifest field 17) = GU
em021_00u + his 4U motion effects (MEF em018_1) + the effect records of his new gas kinds (tools/shots_em021_01.py),
and his PSLs of motion banks 0 / 2 (fields 18 / 20) = GU's + the slots that play em018_1. The frenzy aura goes in
afterwards (build_em021_01_arc.py: tools/frenzy_arc.py add_aura, MEF family em017_0, which em018.arc ships).
C = read in code / data, S = strong, G = guess. 4U = MH4U v1.1, GU = MHGU 1.4.

His motion effects (C): 4U em018.arc's own MEF em018_1 has five records 2000..2004, kind 5, group 17 file 16
(effect\\efl\\em\\em017\\em017_016), joint 0, offset (0, 0, -30), flags 0x205, element k 1..5 (masks 2 / 4 / 8 / 16 /
32). No code posts them (no 2000..2004 immediate in the class or in uEnemy's effect code; the four `#2000` compares at
0x92fe94..0x92ffe0 are clamps). Congalala's motions (em017_0 / em017_2, shared by both arcs byte for byte) name them
in their effect event slots (lmt_events): bank 0 anim 20 (0x014) slot 1 = 2004 from frame 63; bank 2 anim 5 (0x205,
the 7/4 family's gas motion) slots 2..4 = 2000..2002 from frame 108; anim 9 (0x209) and 11 (0x20b, the twin-gas
motions) 2003 / 2004 from frame 0. Congalala's em017_0 has no record with those ids, so in 4U only Emerald plays them.
GU's em021_00 PSLs have no slot for them (GU dropped Emerald) and em017_016 is no GU file (Capcom's rebuilds of
Congalala's effects are em021_00_000..008 under other names, other element sets). So his PEL u list 1 gets the five
records on 4U's em017_016 converted under his own path (EM018_016, same length), and his PSLs of banks 0 / 2 are GU's
with those slots added at 4U's frames (PSL kind 4 = PEL u list 1, Red Khezu's KIND_U1). The same five records also
go into list 2 (same ids) for a code post, unused so far.

His gas (C for the 4U side, emerald-shells.md section 2): 4U's uShell036 draws every gas kind with EFL (29, 5) =
em017_005 and an element mask by kind (1 -> 1, 2 -> 2, 4 -> 4, 5 -> 8, 6 -> 4; gas 3 / 6 post (29, 5) with mask 16 /
32 first). em017_005's elements: 1, 1, 2 x4, 4 x3, 8 x5, 16 x2 (asserted): no element 32, so gas 6's pre-effect draws
nothing in 4U either. GU's twin em021_00_001 (list-2 id 0, posted by kinds 10 / 11 / 14 with mask -1) has elements
1 x6, 2 x3 only (asserted): GU dropped the mask-4 / 8 sets (Emerald's blast gas) and its mask 2 is part of GU's own
gas-1 look, not 4U's gas 2. So his new kinds take 4U's file converted under his own path (EM018_005) with 4U's mask,
in records made from GU's id 0 (its transform tail: the record GU's shell kinds post), colour override off (4U's
em017_005 has no code-colour block, asserted: 4U draws it in its unit colours; GU tints its rebuild a08010 by lerp).
Scale 0.7 records (4U s1 = the effect's scale, 0xc83498, C) for the 7/20 / 7/65 kinds: GU's id 0 (gas 1) and his
mask-4 record. GAS_IDS lists them; shots_em021_01.py writes these ids into the new kinds' ef files.
"""
import os, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import paths   # noqa: E402
sys.path.insert(0, paths.GU_PY)
import arcpack, efl4u2gu   # noqa: E402

SRC_4U = os.path.join(ROOT, 'dump', 'romfs', 'data', 'em018.arc')
MEM4 = open(os.path.join(paths.DUMP, 'exefs_v11', 'mem.bin'), 'rb').read()
BASE4 = 0x100000
BS = '\\'
T_PEL, T_EFL, T_PSL, T_LMT, T_MEF = 0x5A525C16, efl4u2gu.T['EFL'], 0x254309C9, 0x76820D81, efl4u2gu.T['MEF']
PEL_GU, PEL_U = BS.join(['effect', 'pel', 'em', 'em021_00u']), BS.join(['effect', 'pel', 'em', 'em021_01u'])
PEL_FIELD = 17
PSL_FIELD = {0: 18, 2: 20}                       # manifest fields 18..23 = PSLs of banks 0..5 (Azure's PSL_FIELD 22 = 4)
LMT_FIELD = {0: 4, 2: 6}                         # fields 4..9 = motion lists 0..5
PSL_GU = BS.join(['effect', 'psl', 'enemy', 'em021', 'em021_00', 'mot', 'em021_00_%d'])
PSL_OURS = BS.join(['effect', 'psl', 'enemy', 'em021', 'em021_01', 'mot', 'em021_01_%d'])
LMT_4U = BS.join(['enemy', 'em017', 'mot', 'em017_%d'])
MEF_HIS = BS.join(['effect', 'mef', 'em', 'em018_1'])
EFL_4U = BS.join(['effect', 'efl', 'em', 'em017', 'em017_%03d'])
EFL_HIS = BS.join(['effect', 'efl', 'em', 'em018', 'em018_%03d'])     # his own paths (same length)
EFL_TABLE = 0xef895c                             # 4U EFL path by (group, element)
GAS_EFL_4U = (29, 5)                             # uShell036's EFL for kinds 0..9 but 7 / 8 (emerald-shells.md)
MEF_IDS = (2000, 2001, 2002, 2003, 2004)
MEF_FILE = (17, 16)                              # group, file of every em018_1 record
# 4U event slots of em018_1 ids (C, lmt_events of em017_0 / em017_2): (bank, anim) -> {id: first frame}
MEF_SLOTS = {(0, 20): {2004: 63}, (2, 5): {2000: 108, 2001: 108, 2002: 108}, (2, 9): {2003: 0, 2004: 0},
             (2, 11): {2003: 0, 2004: 0}}
KIND_U1 = 4                                      # PSL kind: PEL u list 1 (Red Khezu's effects_em003_01.py, C)
ENTRY_DATA = 0x144
GU_GAS_ID, GU_GAS_EFL = 0, BS.join(['effect', 'em', 'em021', 'em021_00_001'])
GU_GAS_ELEMENTS = [1] * 6 + [2] * 3              # GU em021_00_001's element words (asserted)
EM017_005_ELEMENTS = [1, 1, 2, 2, 2, 2, 4, 4, 4, 8, 8, 8, 8, 8, 16, 16]
# his gas records in PEL u list 2: id -> (EFL: 'gu' = GU's id 0 record, else his 4U file; element mask; effect scale)
GAS_IDS = {2010: ('his', 2, 1.0),                # 4U gas 2 (kind 16)
           2011: ('his', 4, 1.0),                # 4U gas 4 and gas 6 (kinds 17 / 19)
           2012: ('his', 8, 1.0),                # 4U gas 5 (kind 18)
           2014: ('gu', None, 0.7),              # 4U gas 1 at s1 0.7 (kind 20): GU's own record scaled
           2015: ('his', 4, 0.7)}                # 4U gas 4 at s1 0.7 (kind 21)
# record layout (162 B after the path: 2 bytes + 160; shots_seltas.py / effects_em009_01.py)
REC_ID, REC_MASK, REC_SCL = 2 + 0x30, 2 + 0x48, 2 + 0x20
EFFECT_MODEL = BS.join(['effect', 'base', 'em', 'em017', 'ef_em017'])
SOLID_FILL = (127, 127, 127, 255)                # vertex RGB 127 = 1.0 (porting guide: effect models, Tidal Najarala)


def u32(a): return struct.unpack_from('<I', MEM4, a - BASE4)[0]


def efl_4u(group, element):
    p = u32(u32(EFL_TABLE + 4 * group) + 4 * element) - BASE4
    return MEM4[p:MEM4.index(b'\0', p)].decode('ascii')


def element_words(d):
    """word 0 of each element of an EFL (the element mask the post's mask selects)"""
    p = efl4u2gu.efl_parse(d)
    return [struct.unpack_from('<i', d, (e[0] >> 8) + 0x30)[0] if e[0] >> 8 else None for e in p['ents']]


def records(n, body):
    """[[path, bytearray 162 B]] of a PEL list"""
    out, i = [], 0
    for _ in range(n):
        L = body[i]
        out.append([body[i + 1:i + 1 + L].decode('ascii'), bytearray(body[i + 1 + L:i + 1 + L + 162])])
        i += 1 + L + 162
    assert i == len(body), 'PEL list layout'
    return out


def body(recs): return b''.join(bytes([len(p)]) + p.encode('ascii') + bytes(r) for p, r in recs)
def rid(r): return struct.unpack_from('<H', r, REC_ID)[0]


def psl_entries(d):
    """[(header 16 B, data 0x144 B, runs [(bits, frames)]) or None] of a PSL v2 (Red Khezu's effects_em003_01.py)"""
    assert d[:4] == b'PSL\0' and struct.unpack_from('<H', d, 4)[0] == 2, 'not a PSL v2'
    n = struct.unpack_from('<H', d, 6)[0]
    out = []
    for o in struct.unpack_from('<%dI' % n, d, 8):
        if not o:
            out.append(None); continue
        head = bytearray(d[o:o + 16])
        da = struct.unpack_from('<I', head, 8)[0]
        head[8:12] = bytes(4)
        nr, ra = struct.unpack_from('<II', d, da + ENTRY_DATA)
        out.append((bytes(head), d[da:da + ENTRY_DATA], [struct.unpack_from('<II', d, ra + 8 * k) for k in range(nr)]))
    return out


def psl_build(entries):
    """a PSL v2 from psl_entries' form (efl4u2gu.build_psl's layout)"""
    n = len(entries)
    pos = (8 + 4 * n + 15) & ~15
    offs, blob = [], bytearray()
    for e in entries:
        if not e:
            offs.append(0); continue
        head, data, runs = e
        ent_at = pos + len(blob)
        data_at = ent_at + 16
        ev_at = data_at + len(data) + 8
        h = bytearray(head)
        struct.pack_into('<I', h, 8, data_at)
        blob += h + data + struct.pack('<II', len(runs), ev_at) + b''.join(struct.pack('<II', b, f) for b, f in runs)
        while len(blob) % 16: blob += b'\0'
        offs.append(ent_at)
    head = b'PSL\0' + struct.pack('<HH', 2, n) + struct.pack('<%dI' % n, *offs)
    return head + b'\0' * (pos - len(head)) + bytes(blob)


def expand(runs):
    out = []
    for b, f in runs: out += [b] * f
    return out


def compress(bits):
    runs = []
    for b in bits:
        if runs and runs[-1][0] == b: runs[-1][1] += 1
        else: runs.append([b, 1])
    return [tuple(r) for r in runs]


def lmt_frames(d, i):
    import lmt
    o = lmt.anims(d)[i]
    assert o, ('no animation', i)
    return struct.unpack_from('<I', d, o + 8)[0]


def his_psl(bank, gu_psl, gu_lmt, S, notes):
    """GU's PSL of a bank with his em018_1 slots added where 4U's motions play them (docstring)"""
    ev4 = efl4u2gu.lmt_events(S[(LMT_4U % bank, T_LMT)])
    ents = psl_entries(gu_psl)
    template = next(e for e in ents if e)[0]
    for (b, a), want in sorted(MEF_SLOTS.items()):
        if b != bank: continue
        i, frames, remap, evs = ev4[a]
        assert frames == lmt_frames(gu_lmt, a), ('GU\'s animation length differs from 4U\'s', bank, a)
        on4 = expand(evs)
        mine = [(k, r) for k, r in enumerate(remap) if r in MEF_IDS]
        first = {}
        for k, r in mine:
            first[r] = next(f for f, bits in enumerate(on4) if bits >> k & 1)
        assert first == want, ('4U em017_%d anim %d plays other em018_1 slots now' % (bank, a), first)
        had = ents[a] is not None
        if had:
            head, data, runs = ents[a]
            gbits = expand(runs)
        else:
            head = bytearray(template)
            struct.pack_into('<I', head, 0, frames)
            head, data, gbits = bytes(head), bytes(ENTRY_DATA), [0] * (frames - 1)   # GU's runs total frames - 1
        assert struct.unpack_from('<I', head, 0)[0] == frames
        mask = struct.unpack_from('<I', data, 0)[0]
        ids = list(struct.unpack_from('<32H', data, 4))
        kinds = list(struct.unpack_from('<32I', data, 68))
        free = [k for k in range(32) if not mask >> k & 1]
        added = []
        for (k4, r), kg in zip(mine, free):
            mask |= 1 << kg
            ids[kg], kinds[kg] = r, KIND_U1
            for f in range(len(gbits)):
                if f < len(on4) and on4[f] >> k4 & 1: gbits[f] |= 1 << kg
            added.append((r, kg))
        d = bytearray(data)
        struct.pack_into('<I', d, 0, mask)
        struct.pack_into('<32H', d, 4, *ids)
        struct.pack_into('<32I', d, 68, *kinds)
        ents[a] = (head, bytes(d), compress(gbits))
        notes.append('  PSL bank %d anim %d (%#x): %s entry + em018_1 slots %s (4U frames %s)' % (
            bank, a, 0x100 * bank + a, 'GU\'s' if had else 'new', added, want))
    out = psl_build(ents)
    assert psl_entries(out) == ents, 'PSL round trip'
    return out


def convert(S, notes):
    """his 4U EFLs (em017_016, em017_005) converted under his paths, and the resources they name (4U paths: no GU
    file has them; the aura shares them)"""
    out, need = [], set()
    for n in (5, 16):
        d4 = S[(EFL_4U % n, T_EFL)]
        d = efl4u2gu.convert_efl(d4, intensity=True)
        assert not efl4u2gu.check_efl(d)[1], EFL_4U % n
        assert len(EFL_HIS % n) == len(EFL_4U % n)
        out.append((EFL_HIS % n, T_EFL, d))
        need |= set(efl4u2gu.efl_paths(d4))
    conv, log = {'TEX': {}, 'EAN': {}, 'MRL': {}, 'MOD': {}}, []
    efl4u2gu.resources(S, need, conv, log, {'solid_fills': {EFFECT_MODEL: SOLID_FILL}})
    assert not [l for l in log if 'MISSING' in l or 'NOT converted' in l], log
    notes += ['  ' + l for l in log if l.startswith('MODEL')]
    res = [(p, efl4u2gu.T[k], conv[k][p]) for k in ('TEX', 'EAN', 'MRL', 'MOD') for p in sorted(conv[k])]
    notes.append('  converted: %s (4U em017_005 / 016 under his paths) + %d resources %s' % (
        [p.split(BS)[-1] for p, _, _ in out], len(res), sorted(p.split(BS)[-1] for p, _, _ in res)))
    return res + out


# His tied SE list (rFestaPelTiedSe, manifest field 15; the family def's PelTiedSeList): GU em021_00u's rows (XFS, 70
# objects of 56 B: mEffectType (PEL list), mUniqueID (PEL id), mSrqrParentSubclassType, mSrqrIndexInParent, mReqNo,
# mEventType, mLoopFrame, mShellType, mSeCallType, mLandMatType) + one row per new gas record, a copy of GU's row of
# list-2 id 0 (the gas: reqNo 201, event 1) with his id and 4U's sound. reqNo follows 4U's request numbering (S: GU's
# rows give the gas cloud 201 and the dung impact (ids 210 / 220) 202 = 4U 0x72d7f4's 201 and the impact sound 202 of
# uShell001 55, C in 4U; 361..368 exceed GU's 166 request entries, so reqNo is no index). GU kept Emerald's two
# requests: GU entries 143 / 146 carry 4U entries 207 / 210's key word w0 and settings (C), and the bank keeps the
# waves em021_01_vf_big_blast (group 20) and em021_01_se_bind_sp (group 10) (C). 4U (C): gas 4 / 6 -> 207, gas 5 ->
# 210, the others 201. That GU resolves reqNo 207 / 210 to entries 143 / 146 is S (how reqNo maps to an entry not read).
PTS_FIELD, T_PTS = 15, 0x4541367C
PTS_GU, PTS_OURS = BS.join(['sound', 'pts', 'em', 'em021_00u']), BS.join(['sound', 'pts', 'em', 'em021_01u'])
SE_4U = {2010: 201, 2011: 207, 2012: 210, 2014: 201, 2015: 207}
PTS_OBJ, PTS_UID, PTS_REQ = 60, 17, 33           # object stride (header 8 + 52), u16 uid / reqNo offsets in an object


def pts_rows(d):
    """(array count offset, first object offset, [object bytes]) of a tied SE list"""
    root = 0x18 + struct.unpack_from('<I', d, 0x14)[0]
    at = root + 8 + 8 + 6 + 4 + 8 + 5              # quality, first unique type, mData's object header, mAutoDelete
    n = struct.unpack_from('<I', d, at)[0]
    first = at + 4
    assert first + PTS_OBJ * n == len(d) and struct.unpack_from('<I', d, 8)[0] == n + 2
    objs = [d[first + PTS_OBJ * k:first + PTS_OBJ * (k + 1)] for k in range(n)]
    assert all(struct.unpack_from('<HHI', o, 0)[1:] == (2 + k, 56) for k, o in enumerate(objs))
    return root, at, objs


def his_pts(gu, notes):
    root, at, objs = pts_rows(gu)
    row = lambda o: (o[12], struct.unpack_from('<H', o, PTS_UID)[0], struct.unpack_from('<H', o, PTS_REQ)[0])
    gas = [o for o in objs if row(o)[:2] == (2, GU_GAS_ID)]
    assert len(gas) == 1 and row(gas[0])[2] == 201, 'GU\'s gas row (list 2 id 0 -> 201)'
    assert {row(o)[2] for o in objs if row(o)[:2] in ((2, 210), (2, 220))} == {202}, 'GU\'s dung impact rows'
    assert not {row(o)[1] for o in objs if o[12] == 2} & set(SE_4U)
    new = []
    for k, (i, se) in enumerate(sorted(SE_4U.items())):
        o = bytearray(gas[0])
        struct.pack_into('<H', o, 2, 2 + len(objs) + k)
        struct.pack_into('<H', o, PTS_UID, i)
        struct.pack_into('<H', o, PTS_REQ, se)
        new.append(bytes(o))
    grow = PTS_OBJ * len(new)
    out = bytearray(gu) + b''.join(new)
    struct.pack_into('<I', out, 8, len(objs) + len(new) + 2)
    struct.pack_into('<I', out, at, len(objs) + len(new))
    for o in (root + 4, root + 8 + 8 + 6 + 4 + 4):                 # root size, mData object size
        struct.pack_into('<I', out, o, struct.unpack_from('<I', out, o)[0] + grow)
    r2, at2, objs2 = pts_rows(bytes(out))
    assert objs2[:len(objs)] == objs and [row(o) for o in objs2[len(objs):]] == [(2, i, s) for i, s in sorted(SE_4U.items())]
    notes.append('  tied SE %s = GU em021_00u + rows %s (4U request numbers, GU row of id 0)' % (
        PTS_OURS, sorted(SE_4U.items())))
    return bytes(out)


def check_4u(S, G):
    assert efl_4u(*GAS_EFL_4U) == EFL_4U % 5, 'EFL table (29, 5) is no longer em017_005'
    assert element_words(S[(EFL_4U % 5, T_EFL)]) == EM017_005_ELEMENTS, '4U em017_005 elements'
    assert efl4u2gu.efl_colour_block(S[(EFL_4U % 5, T_EFL)])[0] & 0x10 == 0, '4U em017_005 takes a code colour now'
    assert efl4u2gu.efl_colour_block(S[(EFL_4U % 16, T_EFL)]) is None
    assert element_words(G[(GU_GAS_EFL, T_EFL)]) == GU_GAS_ELEMENTS, 'GU em021_00_001 elements changed'
    recs = efl4u2gu.mef_records(S[(MEF_HIS, T_MEF)])
    assert [r['id'] for r in recs] == list(MEF_IDS) and all(
        (r['kind'], r['grp'], r['file'], r['joint'], r['k']) == (5,) + MEF_FILE + (0, k + 1) for k, r in
        enumerate(recs)), 'em018_1 records changed'
    own = [r['id'] for r in efl4u2gu.mef_records(S[(BS.join(['effect', 'mef', 'em', 'em017_0']), T_MEF)])]
    assert not set(own) & set(MEF_IDS), 'Congalala\'s MEF has an em018_1 id now'
    return recs


def effects(G, gfile, gman_path, notes):
    """([(path, type, data)] of his converted files (before the PEL u in the arc), [his PEL u and PSLs] (after the GU
    files they name), {manifest field: (path, type)}). gman_path(k) = GU em021_00's (path, type) of field k."""
    _, s4 = arcpack.read(open(SRC_4U, 'rb').read())
    S = dict(efl4u2gu.sources(SRC_4U, []))
    S.update({(p, t): d for p, t, d in s4})
    recs = check_4u(S, G)
    assert gman_path(PEL_FIELD) == (PEL_GU, T_PEL), 'manifest field 17 is no longer GU em021_00u'
    files = convert(S, notes)
    lists = efl4u2gu.pel_lists(gfile(PEL_FIELD))
    assert lists[0][0] == 0
    l1, l2 = records(*lists[1]), records(*lists[2])
    have1, have2 = {rid(r) for _, r in l1}, {rid(r) for _, r in l2}
    assert not (set(MEF_IDS) | set(GAS_IDS)) & (have1 | have2), 'GU\'s PEL u has one of his ids'
    # his motion effects: list 1 (his PSLs) and list 2 (same ids)
    S2 = dict(S)
    S2[(EFL_HIS % MEF_FILE[1], T_EFL)] = S[(EFL_4U % MEF_FILE[1], T_EFL)]       # pel_colour reads the 4U file
    for r in recs:
        b = efl4u2gu.pel_record(EFL_HIS % MEF_FILE[1], r, S2, motion=True, mef_rotation=True)
        (p, rec), = records(1, b)
        l1.append([p, rec])
        l2.append([p, bytearray(rec)])
    notes.append('  PEL u lists 1 + 2: em018_1 records %s on %s (joint 0, offset (0, 0, -30), masks 2..32)' % (
        list(MEF_IDS), (EFL_HIS % 16).split(BS)[-1]))
    # his gas records: GU's id 0 record (the one GU's kinds 10 / 11 / 14 post) on his file / scaled
    g = [r for p, r in l2 if rid(r) == GU_GAS_ID]
    assert len(g) == 1 and [p for p, r in l2 if rid(r) == GU_GAS_ID] == [GU_GAS_EFL]
    g = g[0]
    assert struct.unpack_from('<3f', g, REC_SCL) == (1.0, 1.0, 1.0) and \
        struct.unpack_from('<I', g, REC_MASK)[0] == 0xFFFFFFFF
    for i, (src, mask, scale) in sorted(GAS_IDS.items()):
        r = bytearray(g)
        struct.pack_into('<H', r, REC_ID, i)
        struct.pack_into('<3f', r, REC_SCL, scale, scale, scale)
        if src == 'gu':
            path = GU_GAS_EFL
        else:
            path = EFL_HIS % 5
            struct.pack_into('<I', r, REC_MASK, mask)
            for o, v in efl4u2gu.PEL_COLOUR_OFF:
                r[2 + o] = v
        l2.append([path, r])
        notes.append('  PEL u list 2 id %d: %s, mask %s, scale %g (GU id 0\'s record%s)' % (
            i, path.split(BS)[-1], 'GU\'s (-1)' if mask is None else mask, scale,
            '' if src == 'gu' else ', colour override off'))
    pel = gfile(PEL_FIELD)[:8] + struct.pack('<I', 0) + struct.pack('<I', len(l1)) + body(l1) + \
        struct.pack('<I', len(l2)) + body(l2)
    back = efl4u2gu.pel_lists(pel)
    assert [rid(r) for _, r in records(*back[1])][:lists[1][0]] == [rid(r) for _, r in records(*lists[1])]
    assert back[2][0] == lists[2][0] + len(MEF_IDS) + len(GAS_IDS)
    late = [(PEL_U, T_PEL, pel)]
    fields = {PEL_FIELD: (PEL_U, T_PEL)}
    for bank, k in PSL_FIELD.items():
        assert gman_path(k) == (PSL_GU % bank, T_PSL), ('field %d is no longer GU\'s bank-%d PSL' % (k, bank))
        assert gman_path(LMT_FIELD[bank])[1] == T_LMT
        late.append((PSL_OURS % bank, T_PSL, his_psl(bank, gfile(k), gfile(LMT_FIELD[bank]), S, notes)))
        fields[k] = (PSL_OURS % bank, T_PSL)
    assert gman_path(PTS_FIELD) == (PTS_GU, T_PTS), 'manifest field 15 is no longer GU em021_00u\'s tied SE list'
    late.append((PTS_OURS, T_PTS, his_pts(gfile(PTS_FIELD), notes)))
    fields[PTS_FIELD] = (PTS_OURS, T_PTS)
    notes.append('effects: PEL u %s = GU em021_00u + em018_1 (lists 1 / 2) + %d gas records; PSLs banks %s' % (
        PEL_U, len(GAS_IDS), sorted(PSL_FIELD)))
    return files, late, fields
