"""shots_em021_01.py : Emerald Congalala's own copy of GU Congalala's shell family 161 (em021_00_shell00) with nine
new kinds, for build_em021_01_arc.py; module/em021_01_shots.c swaps it in for his family-161 requests (core
module/shellswap.c, found by file ID EC_SHELL00_FILE in module/em021_01.h). C = read in code / data, S = strong,
G = guess. 4U = MH4U v1.1, GU = MHGU 1.4. The study: side-session notes emerald-shells.md (section 2 "New kinds").

GU's family (C): def em021_00_00 (XFS rShellInfo, 15 kinds; files for kinds 0, 1, 3, 10, 11, 14, the others empty),
each kind's ef (PEL u list-2 ids), snd (empty: FUP 2 0 0 0), hit (FUP: the HDS entry) and sh (FUP {2, 9 ints, 6
floats, 3 vectors}: int 0 joint, float 0 elevation, 1 z speed, 2 y speed, 3 life, vector 0 offset, 2 accel), its
hitdata (HDS, 6 entries of 56 B) and hitsize (HTS, 5 groups). GU's kind 10 = 4U gas 1, 11 = gas 3, 14 = gas 9, 0 / 1 /
3 = dung modes 0 / 1 / 3 (asserted below where 4U numbers are readable).
His copy: GU's def under his path (em021_01_shell00\\em021_01_00, same length) naming his PEL u, his hitdata / hitsize
and nine new kinds (15..23, extend_def: Tidal Najarala's) with their own files under his path; kinds 0..14 keep GU's
kind files by GU's paths (shared, byte for byte). The new kinds (numbers fixed: the C code uses them):
  15 dung mode 2 (4U 0x72a314 mode 2): kind 0's files, sh float 0 45 -> 30 (4U 0x1555), vector 0 x -120 -> 0.
  16 4U gas 2 (7/23): kind 10's, z speed -10 -> -25, accel z 0.25 -> 0.625 (4U velocity / accel index 1: static init
     0xd38458's literals 25.0 / -0.625, against index 0's 10.0 / -0.25 = GU kind 10's, asserted); HDS = 4U record 2,
     HTS = 4U volume 2 (r500, new group); ef = PEL u 2010 (4U em017_005 mask 2, effects_em021_01.py).
  17 4U gas 4 (7/62, 7/64): kind 10's sh, HDS = record 4 (blast), HTS = GU's group of volume 1 (r280); ef 2011 (mask 4).
  18 4U gas 5 (7/63): kind 16's sh, HDS = record 5 (blast level 3: +0x2c 3), HTS volume 2; ef 2012 (mask 8).
  19 4U gas 6 (death, work+1 == 4): kind 11's sh, HDS = record 6, HTS volume 1; ef 2011 (mask 4; 4U's mask-32 pre-effect
     names no element of em017_005, so it draws nothing in 4U either: C).
  20 / 21 4U gas 1 / 4 at s0 0.65, s1 0.7 (7/20, 7/65): kind 10's sh with z speed x 0.65, y speed x 0.65, accel x 0.65^2
     (C: 4U multiplies velocity by s0 and accel by s0^2, 0xc82bac); HDS = GU's entry 2 / record 4 on a new HTS group r 182
     = 280 x 0.65 (G: that s0 at +0x17c scales the hit volume); ef 2014 / 2015 (scale 0.7: 4U s1 = the effect scale, C).
  22 / 23 4U uShell003 77 / 78 (posted with gas 2 / 5 at the cloud's position 10 frames on): kind 11's files, speeds 0,
     accel 0, life 10 (their window 0 + 10, C), offset = the cloud's spawn (joint 140, (0, -80, 0)) + (v + 5a) x 10 with gas
     2 / 5's v (0, 1.5, 25) and a (0, 0, -0.625) in GU's sign (BLOB_OFFSET below); HDS = uShell003 records 77 / 78, HTS =
     their volume 58 (sphere r300, new group); no effect (ef ids -1: 4U's uShell003 77 / 78 effect rows not read, G).
The sign (C by values): 4U's uShell036 ctor turns the shell's yaw by 0x8000 and keeps +z velocities (gas 1 v.z +10, a.z
-0.25); GU's kind 10 = gas 1 carries z speed -10 and accel z +0.25 on the owner's frame (Congalala's gas leaves behind
him). So in GU's sh, 4U's +z is -z: gas 2's v.z 25 -> -25, a.z -0.625 -> +0.625, and the blob's z offset is
10 x (-25) + 50 x 0.625 = -218.75 (y: 10 x 1.5 = 15 -> -80 + 15 = -65). Which frame GU applies the sh offset in (owner
or joint 140's) is S (the owner's, as for the gas, whose offset (0, -80, 0) is only vertical): the blob sits where the
cloud is after 10 frames if the joint does not turn the offset.
HDS entries (C: GU entries 1..5 = 4U uShell036 records converted, bytes 0..0x23 equal but +0x08 (GU 0x10 always),
+0x12 (& 3, level in +0x2c), +0x19 (GU's HTS group), +0x1a (GU 11), +0x1c (GU 7 for gas, 8 for stench-only); +0x28
f32 1.0, the rest 0): his records take GU's form (hds_entry). The blob records take +0x1c 7 (S).
"""
import os, re, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MON = os.path.dirname(HERE)
ROOT = os.path.dirname(os.path.dirname(MON))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import paths   # noqa: E402

MEM4 = open(os.path.join(paths.DUMP, 'exefs_v11', 'mem.bin'), 'rb').read()
BASE4 = 0x100000
BS = '\\'
T_HDS, T_HTS, T_DEF, T_FUP, T_EF = 0x4EB68CEE, 0x5653C1B0, 0x4AA69872, 0x496F8F22, 0x1EB12C38
PEL_GU, PEL_OURS = BS.join(['effect', 'pel', 'em', 'em021_00u']), BS.join(['effect', 'pel', 'em', 'em021_01u'])
PTS_GU, PTS_OURS = BS.join(['sound', 'pts', 'em', 'em021_00u']), BS.join(['sound', 'pts', 'em', 'em021_01u'])
GP = BS.join(['shell', 'em', 'em021_00_shell00', 'em021_00_00'])
OP = BS.join(['shell', 'em', 'em021_01_shell00', 'em021_01_00'])
N_GU, N_KINDS = 15, 24
FID = 0x10e89                                    # the def's file ID (first after the 9 own manifest files; em021_01.h)
# 4U uShell036 (emerald-shells.md section 2, C): kind -> v/a index (u8 table), records (40 B, by kind), volume pointers
U036_IDX, U036_REC, U036_VOL = 0x102f528, 0x102f398, 0x102f388
U036_LITS = {0xd38544: 1.5, 0xd3854c: 10.0, 0xd38550: 25.0, 0xd38554: 2.5, 0xd3855c: -0.25, 0xd38560: -0.625}
U036_TABLES = (0xd38548, 0x10bc034), (0xd38558, 0x10bc064)   # static init 0xd38458: literal -> velocity / accel table
U003_REC, U003_VOL = 0x101f230, 0x101efbc        # uShell003 records by subtype, volume pointers (Purple's U003)
# sh FUP offsets: floats from +56, vectors from +80
SH_ELEV, SH_ZSPD, SH_YSPD, SH_LIFE = 56, 60, 64, 68
SH_OFF, SH_ACC = 80, 104
S0, S1 = 0.65, 0.7                               # 4U 0x728ae4 / 0x728ae0 (7/20, 7/65)
GAS_V2, GAS_A2 = (0.0, 1.5, 25.0), (0.0, 0.0, -0.625)   # 4U index 1 (gas 2 / 5)
SPAWN = (0.0, -80.0, 0.0)                        # 4U gas 1 / 2 / 4 / 5 spawn offset on joint 140 (0x72d82c)
BLOB_OFFSET = (SPAWN[0] + 10 * GAS_V2[0], SPAWN[1] + 10 * GAS_V2[1] + 50 * GAS_A2[1],
               SPAWN[2] - (10 * GAS_V2[2] + 50 * GAS_A2[2]))     # 4U +z = GU -z (docstring): (0, -65, -218.75)
BLOB_LIFE = 10.0
# HTS groups: GU's 0..4 (2 = 4U volume 1 r280), then his
G_VOL1, G_VOL2, G_SMALL, G_BLOB = 2, 5, 6, 7
# the new kinds: kind -> (GU template kind, hds entry source, HTS group, PEL u list-2 id or None, sh changes)
#   hds source: ('u036', record) | ('u003', record) | ('gu', entry); sh changes: [(offset, GU value, his value)]
KINDS = {
    15: (0, ('gu', 0), None, 'gu', [(SH_ELEV, 45.0, 30.0), (SH_OFF, -120.0, 0.0)]),
    16: (10, ('u036', 2), G_VOL2, 2010, [(SH_ZSPD, -10.0, -25.0), (SH_ACC + 8, 0.25, 0.625)]),
    17: (10, ('u036', 4), G_VOL1, 2011, []),
    18: (10, ('u036', 5), G_VOL2, 2012, [(SH_ZSPD, -10.0, -25.0), (SH_ACC + 8, 0.25, 0.625)]),
    19: (11, ('u036', 6), G_VOL1, 2011, []),
    20: (10, ('gu', 2), G_SMALL, 2014, [(SH_ZSPD, -10.0, -10.0 * S0), (SH_YSPD, 1.5, 1.5 * S0),
                                        (SH_ACC + 8, 0.25, 0.25 * S0 * S0)]),
    21: (10, ('u036', 4), G_SMALL, 2015, [(SH_ZSPD, -10.0, -10.0 * S0), (SH_YSPD, 1.5, 1.5 * S0),
                                          (SH_ACC + 8, 0.25, 0.25 * S0 * S0)]),
    22: (11, ('u003', 77), G_BLOB, None, [(SH_YSPD, 2.5, 0.0), (SH_LIFE, 88.0, BLOB_LIFE),
                                          (SH_OFF + 4, 0.0, BLOB_OFFSET[1]), (SH_OFF + 8, 0.0, BLOB_OFFSET[2])]),
    23: (11, ('u003', 78), G_BLOB, None, [(SH_YSPD, 2.5, 0.0), (SH_LIFE, 88.0, BLOB_LIFE),
                                          (SH_OFF + 4, 0.0, BLOB_OFFSET[1]), (SH_OFF + 8, 0.0, BLOB_OFFSET[2])]),
}
EF_ID_AT = 393 + 20                              # ef file: first slot's uniqueId (Tidal Najarala's EF_ID0)


def u32(a): return struct.unpack_from('<I', MEM4, a - BASE4)[0]
def f32(a): return struct.unpack_from('<f', MEM4, a - BASE4)[0]
def u036_rec(k): return MEM4[U036_REC + 40 * k - BASE4:U036_REC + 40 * k + 40 - BASE4]
def u003_rec(k): return MEM4[U003_REC + 40 * k - BASE4:U003_REC + 40 * k + 40 - BASE4]


def vol(ptrs, r):
    p = u32(ptrs + 4 * r[0x19]) - BASE4
    assert struct.unpack_from('<H', MEM4, p + 40)[0] == 0xFFFF, 'more than one volume'
    return MEM4[p:p + 40]


def radius(v): return struct.unpack_from('<f', v, 0x0c)[0]


def check_4u():
    """the 4U numbers the kinds stand on (docstring)"""
    assert {a: f32(a) for a in U036_LITS} == U036_LITS, 'uShell036 static-init literals'
    assert all(u32(lit) == tab for lit, tab in U036_TABLES), 'static init 0xd38458 fills other tables'
    idx = MEM4[U036_IDX - BASE4:U036_IDX - BASE4 + 10]
    assert list(idx) == [0, 0, 1, 2, 0, 1, 2, 3, 3, 0], 'uShell036 v/a index by kind'
    assert (GAS_V2[2], GAS_A2[2]) == (f32(0xd38550), f32(0xd38560)) and GAS_V2[1] == f32(0xd38544)
    for k, (power, b0b, status) in {1: (30, 15, 0x11), 2: (40, 15, 0x11), 3: (30, 15, 0x11), 4: (40, 30, 0x12),
                                     5: (40, 30, 0x12), 6: (30, 30, 0x12)}.items():
        r = u036_rec(k)
        assert (struct.unpack_from('<H', r, 4)[0], r[0x0b]) == (power, b0b), ('uShell036 record', k)
        assert r[status], ('uShell036 record status', k)
    assert [u036_rec(k)[0x12] for k in (4, 5, 6)] == [0x02, 0x0e, 0x02], 'blast / blast level 3'
    assert [radius(vol(U036_VOL, u036_rec(k))) for k in (1, 2, 4, 5, 6)] == [280.0, 500.0, 280.0, 500.0, 280.0]
    for k, (power, st) in {77: (55, 0x11), 78: (60, 0x12)}.items():
        r = u003_rec(k)
        assert struct.unpack_from('<H', r, 4)[0] == power and r[st] and r[2] == 10, ('uShell003', k)
        assert radius(vol(U003_VOL, r)) == 300.0
    assert round(0x1555 * 360 / 65536) == 30


def entry(d, k):
    assert d[:4] == b'HDS\0' and len(d) == 16 + 56 * struct.unpack_from('<I', d, 8)[0]
    return d[16 + 56 * k:72 + 56 * k]


def hds_entry(tpl, r4, group, b1c=7):
    """a 4U 40-B record in GU's form (docstring): GU entry tpl's bytes 0x24.. and +0x08 / +0x1a"""
    e = bytearray(tpl)
    e[0:0x24] = r4[0:0x24]
    e[0x08], e[0x1a], e[0x1c], e[0x19] = tpl[0x08], tpl[0x1a], b1c, group
    e[0x12] = r4[0x12] & 3
    e[0x2c] = r4[0x12] >> 2
    return bytes(e)


def check_gu(G):
    """GU's family as the docstring reads it: entries 2 / 3 / 5 = 4U gas 1 / 3 / 9 records in GU's form; HTS group 2 =
    4U volume 1; kind 10 / 11 sh = 4U gas 1 / 3; kind 0 sh = dung mode 0"""
    h = G[(GP + '_hitdata', T_HDS)]
    for k, (g, grp) in {2: (1, 2), 3: (3, 2), 5: (9, 4)}.items():
        e = entry(h, k)
        assert hds_entry(e, u036_rec(g), grp) == e, ('GU entry is not 4U\'s record in GU\'s form', k)
        assert (e[0x08], e[0x1a], e[0x1c], struct.unpack_from('<f', e, 0x28)[0]) == (0x10, 11, 7, 1.0), k
    s = G[(GP + '_hitsize', T_HTS)]
    c, o = struct.unpack_from('<II', s, 16 + 8 * G_VOL1)
    g, v = s[o:o + 48], vol(U036_VOL, u036_rec(1))
    assert g[0:0x0a] == v[0:0x0a] and g[0x0c:0x28] == v[0x0c:0x28], 'GU HTS group 2 is not 4U volume 1'
    sh = lambda k: G[(GP + '_sh%03d' % k, T_FUP)]
    f = lambda k, at: struct.unpack_from('<f', sh(k), at)[0]
    assert struct.unpack_from('<4I', sh(10), 4) == (2, 9, 6, 3) and len(sh(10)) == 116
    assert struct.unpack_from('<i', sh(10), 20)[0] == struct.unpack_from('<i', sh(11), 20)[0] == 140, 'joint 140'
    assert (f(10, SH_ZSPD), f(10, SH_YSPD), f(10, SH_LIFE), f(10, SH_ACC + 8)) == \
        (-f32(0xd3854c), f32(0xd38544), 88.0, -f32(0xd3855c)), 'GU kind 10 is not 4U gas 1 (sign: docstring)'
    assert struct.unpack_from('<3f', sh(10), SH_OFF) == SPAWN
    assert (f(11, SH_ZSPD), f(11, SH_YSPD), f(11, SH_LIFE)) == (0.0, f32(0xd38554), 88.0), 'GU kind 11 = 4U gas 3'
    assert struct.unpack_from('<3f', sh(11), SH_OFF) == (0.0, 0.0, 0.0)
    assert (f(0, SH_ELEV), f(0, SH_OFF)) == (45.0, -120.0), 'GU kind 0 = dung mode 0'


def check_module():
    """module/em021_01.h names the def's file ID (EC_SHELL00_FILE) the module swaps in"""
    with open(os.path.join(MON, 'module', 'em021_01.h'), encoding='utf-8') as f:
        m = re.search(r'#define EC_SHELL00_FILE +0x([0-9a-fA-F]+)u', f.read())
    assert m and int(m.group(1), 16) == FID, 'em021_01.h EC_SHELL00_FILE is not the def\'s file ID'


def extend_def(d, n_old, n_new):
    """the family def with n_new kinds: new objects are copies of kind 0's with their names and serials (Tidal
    Najarala's build_em068_01_arc.py extend_def); the header's object count and the root / list sizes grow"""
    nobj = struct.unpack_from('<I', d, 8)[0]
    root = 0x18 + struct.unpack_from('<I', d, 0x14)[0]
    tag, ser, rsize = struct.unpack_from('<HHI', d, root)
    assert ser == 0 and nobj == n_old + 2
    p = root + 8
    assert struct.unpack_from('<I', d, p)[0] == 1          # mQuality
    p += 8
    assert struct.unpack_from('<I', d, p)[0] == 1          # ShellInfoList
    p += 4
    list_at = p
    ltag, lser, lsize = struct.unpack_from('<HHI', d, p)
    assert lser == 1
    p += 8
    assert struct.unpack_from('<I', d, p)[0] == 1          # mAutoDelete
    p += 5
    arr_at = p
    assert struct.unpack_from('<I', d, p)[0] == n_old
    p += 4
    objs, q = [], p
    for k in range(n_old):
        t, s, z = struct.unpack_from('<HHI', d, q)
        assert s == 2 + k
        objs.append(d[q:q + 4 + z])
        q += 4 + z
    new = list(objs)
    for k in range(n_old, n_new):
        o = bytearray(objs[0])
        for w in ('ef', 'snd', 'hit', 'sh'):
            o = o.replace(b'_%s000' % w.encode(), b'_%s%03d' % (w.encode(), k))
        assert o.count(GP.encode('ascii')) == 4
        o = o.replace(GP.encode('ascii'), OP.encode('ascii'))
        assert len(o) == len(objs[0])
        struct.pack_into('<H', o, 2, 2 + k)
        new.append(bytes(o))
    body = b''.join(new)
    grow = len(body) - sum(len(o) for o in objs)
    out = bytearray(d[:p]) + body + d[q:]
    struct.pack_into('<I', out, 8, nobj + n_new - n_old)
    struct.pack_into('<I', out, arr_at, n_new)
    struct.pack_into('<I', out, list_at + 4, lsize + grow)
    struct.pack_into('<I', out, root + 4, rsize + grow)
    return bytes(out)


def set_f(d, at, old, new, what):
    assert abs(struct.unpack_from('<f', d, at)[0] - old) < 1e-6, (what, at, old)
    d = bytearray(d)
    struct.pack_into('<f', d, at, new)
    return bytes(d)


def files(G, fid_next, notes):
    """(arc entries in load order: his new kind files, hit data and sizes, then the def; [(path, type)] of the def,
    which gets the file ID after the arc's own ones from fid_next). G = GU em021_00.arc {(path, type): bytes}."""
    check_4u()
    check_gu(G)
    check_module()
    assert len(GP) == len(OP) and len(PEL_GU) == len(PEL_OURS)
    notes.append('own shot family for GU shell 161 (em021_00_shell00), kinds 15..23 (shots_em021_01.py):')
    out = []
    # hit data: GU's 6 entries + his 8
    h = G[(GP + '_hitdata', T_HDS)]
    n0 = struct.unpack_from('<I', h, 8)[0]
    tpl = entry(h, 2)
    hds, at = bytearray(h), {}
    for k, (_, (src, n), grp, _, _) in sorted(KINDS.items()):
        if src == 'gu' and grp is None:
            at[k] = struct.unpack_from('<i', G[(GP + '_hit%03d' % KINDS[k][0], T_FUP)], 20)[0]
            continue
        if src == 'gu':
            e = bytearray(entry(h, n)); e[0x19] = grp; e = bytes(e)
        elif src == 'u036':
            e = hds_entry(tpl, u036_rec(n), grp)
        else:
            e = hds_entry(tpl, u003_rec(n), grp)
        at[k] = (len(hds) - 16) // 56
        hds += e
        notes.append('  kind %d: HDS entry %d = %s %d (power %d, status %s, level %d), HTS group %d' % (
            k, at[k], {'gu': 'GU entry', 'u036': '4U uShell036 record', 'u003': '4U uShell003 record'}[src], n,
            struct.unpack_from('<H', e, 4)[0], e[0x10:0x14].hex(), e[0x2c], grp))
    struct.pack_into('<I', hds, 8, (len(hds) - 16) // 56)
    # hit sizes: GU's 5 groups + 4U volume 2, volume 1 x 0.65, uShell003 volume 58
    s = G[(GP + '_hitsize', T_HTS)]
    n = struct.unpack_from('<I', s, 8)[0]
    tab = [struct.unpack_from('<II', s, 16 + 8 * k) for k in range(n)]
    assert n == 5 and all(c == 1 for c, _ in tab) and len(s) == 16 + 56 * n
    groups = [bytes(s[o:o + 48]) for _, o in tab]
    gform = lambda v: v[0:0x0a] + groups[G_VOL1][0x0a:0x0c] + v[0x0c:0x28] + bytes(8)
    small = bytearray(groups[G_VOL1])
    struct.pack_into('<f', small, 0x0c, radius(groups[G_VOL1]) * S0)
    groups += [gform(vol(U036_VOL, u036_rec(2))), bytes(small), gform(vol(U003_VOL, u003_rec(77)))]
    assert len(groups) == G_BLOB + 1
    head = bytearray(s[:16])
    struct.pack_into('<I', head, 8, len(groups))
    hts = bytes(head) + b''.join(struct.pack('<II', 1, 16 + 8 * len(groups) + 48 * k) for k in range(len(groups))) + \
        b''.join(groups)
    notes.append('  HTS groups %d..%d: radii %s (4U uShell036 volume 2, GU group 2 x %g (G), uShell003 volume 58)' % (
        n, len(groups) - 1, [radius(g) for g in groups[n:]], S0))
    # the kinds' files
    for k, (gk, _, _, ef_id, sh) in sorted(KINDS.items()):
        ef = bytearray(G[(GP + '_ef%03d' % gk, T_EF)])
        if ef_id != 'gu':
            assert struct.unpack_from('<i', ef, EF_ID_AT)[0] == 0 and \
                [struct.unpack_from('<i', ef, EF_ID_AT + 24 * j)[0] for j in (1, 2, 3)] == [-1, -1, -1]
            struct.pack_into('<i', ef, EF_ID_AT, -1 if ef_id is None else ef_id)
        snd = G[(GP + '_snd%03d' % gk, T_FUP)]
        hit = bytearray(G[(GP + '_hit%03d' % gk, T_FUP)])
        assert len(hit) == 24 and struct.unpack_from('<4I', hit, 4) == (2, 1, 0, 0)
        struct.pack_into('<i', hit, 20, at[k])
        d = G[(GP + '_sh%03d' % gk, T_FUP)]
        for o, old, new in sh:
            d = set_f(d, o, old, new, 'kind %d' % k)
        out += [(OP + '_ef%03d' % k, T_EF, bytes(ef)), (OP + '_snd%03d' % k, T_FUP, snd),
                (OP + '_hit%03d' % k, T_FUP, bytes(hit)), (OP + '_sh%03d' % k, T_FUP, d)]
        notes.append('  kind %d: from GU kind %d, ef id %s, HDS entry %d, sh %s' % (
            k, gk, 'GU\'s' if ef_id == 'gu' else ef_id, at[k],
            ', '.join('+%d %g -> %g' % (o, a, b) for o, a, b in sh) or 'GU\'s'))
    out += [(OP + '_hitdata', T_HDS, bytes(hds)), (OP + '_hitsize', T_HTS, hts)]
    # the def
    d = G[(GP, T_DEF)]
    for a, b in ((PEL_GU, PEL_OURS), (PTS_GU, PTS_OURS), (GP + '_hitdata', OP + '_hitdata'), (GP + '_hitsize', OP + '_hitsize')):
        assert d.count(b'\0' + a.encode('ascii') + b'\0') == 1, ('def path', a)
        d = d.replace(b'\0' + a.encode('ascii') + b'\0', b'\0' + b.encode('ascii') + b'\0')
    d = extend_def(d, N_GU, N_KINDS)
    assert PEL_GU.encode('ascii') not in d and PTS_GU.encode('ascii') not in d and d.count(OP.encode('ascii')) == 2 + 4 * (N_KINDS - N_GU)
    out.append((OP, T_DEF, d))
    assert fid_next == FID, ('module/em021_01.h expects file ID 0x%x for the def, the arc gives 0x%x' % (FID, fid_next))
    notes.append('  def %s (file ID 0x%x): GU\'s on %s, his hit data / sizes, %d kinds' % (OP, FID, PEL_OURS, N_KINDS))
    return out, [(OP, T_DEF)]
