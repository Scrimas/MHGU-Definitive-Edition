"""build_apex_arc.py : build an Apex monster's arc nativeNX/arc/enemy/emNNN_03.arc (variant 3 of its parent: the
GU loader's "enemy\\em%03d_%02d" for ID 0x3NN, notes/registry.md) + its data file section FILE (notes/apex-wystones.md
A4, the maintainer's decisions of 2026-11-29: full arcs).

  build_apex_arc.py [ENTRY ...]      default: all 8 (SPECIES); writes, per entry (paths in monsters/apex/):
      romfs/nativeNX/arc/enemy/emNNN_03.arc
      tools/emNNN_03_manifest.json      (51 manifest fields, file IDs, sources, notes)
      gen/<entry>/FILE.sec              (manifest + file table, tools/portdata.py)
      notes/ai-review.md                (all entries: the AI graft report, tools/apex_ai.py)

An Apex arc = its parent's arc (GU's emNNN_00 for 7, the Tidal Najarala port's em068_01 for Apex Tidal) with:
  look      4U's frenzy layer and the Apex look (tools/frenzy_arc.py build --lv2: overlay meshes, the VirusLv1 and
            VirusLv2 material animations, aura records 1013..1015 + start records). The Tidal port already ships all
            six Virus entries and the aura (C, its MRL / PEL), so her model stays the port's.
  effects   the Apex MEF records 1027 / 1028 / 1030 (group = the 4U Apex em, files 100..102 in the 4U Apex arc, C) as
            PEL u list-2 records + 3000 (frenzy_arc.aura with groups), their EFLs and resources converted.
  AI        the parent's GU table with 4U's Apex blocks grafted in (tools/apex_ai.py; HAND: placed by hand, DROP /
            EVERY / KEEP_GU: per-script rules of the "placed" ones; STAND_IN: calls redirected); the
            build stops when an Apex part picks an action nothing runs (actions_check).
  motions   Apex Rajang / Diablos: 4U's Apex-only bank 4 (manifest field 8), its PSL (field 22) and PEL u list-1
            records (bank4()); the other six Apex arcs carry only the base's banks (C).
  shells    Apex Deviljho: his own copies of GU Deviljho's stomp family em043_00_shell04 (the Apex kinds 1 / 2) and
            breath family em043_00_shell01 (the Apex mouth hit, the line's hit data) (tools/shots_apex.py; swapped in
            by the core's module/shellswap.c, module/apex_shells.c), their defs own files after the fields' (EXTRA);
            the stomps' kind-2 effect (GU Savage's record 70) in his PEL u list 2 (shots_apex.effects, CODE_FX).
            Apex Zinogre: his copy of GU Zinogre's em057_00_shell01 with the thunderbug orb and burst hits, and the
            orbs' effects in PEL u list 2 (tools/orbs_apex.py; posted by module/apex_orbs.c, CODE_FX).
            Apex Rajang: his copy of GU Rajang's rock family em023_00_shell22 held at 4U's Apex joint and offset
            (tools/rock_apex.py; swapped in for his Apex lift by module/apex_shells.c).
            Every entry: the frenzy's virus patches, GU Gore's virus-area effects (his PEL u list 2 records 30 / 31
            under our em071_15u, their EFLs, his PTS u: tools/frenzy_arc.py virus_patches, posted by module/frenzy.c),
            as in the frenzy arcs.
  carves    the hagi files s0..s4 (manifest fields 46..50): the 4U Apex em's carve / shiny tables in the parent's
            layout (tools/items_apex.py carves; filler where 4U has no table of that rank).
  hardness  bodydata (manifest field 30) = the parent's with the 4U Apex em's +12 flag 4 (the Apex hardness, read by
            module/frenzy.c's bounce hooks) per volume: each GU record takes the flag of the 4U record whose volume it
            is in the bind pose (model space; hard_bodydata). GU rebuilt these files and dropped most flags; the Tidal
            port already ships 4U's file.
  tuning    dttune / dtbase = the parent's + the bytes where tools/dt_convert.py (donor = the parent's GU file) gives
            the 4U Apex != the 4U base (the Tidal port's rule for her own differences): HP, ailment and range blocks
            the vote maps. Where GU retuned a byte the Apex changes: the HP is GU's x (4U Apex / 4U base), anything
            else is listed and keeps GU's value.
Layout (GU's own variant arcs, as the ports): the changed files under the Apex's own paths (emNNN_03) with own file IDs
(allocations.toml file_ids), every other file under the parent's path and file ID (GU's, or the Tidal port's, whose
data file always ships in core: tools/portdata.py). The parent's replaced files are dropped unless a kept file names
them by path.
Not converted (listed in the notes): 4U emd words 43..45 (S: part / hitzone tables; the hardness flags are
bodydata's, emd word 8, above; dtbase maps only the first 56 bytes of word 43), which only the Apex data changes there.
"""
import json, os, re, struct, sys, zlib
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
MON = os.path.dirname(HERE)
ROOT = os.path.dirname(os.path.dirname(MON))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
sys.path.insert(0, HERE)
import paths
sys.path.insert(1, paths.GU_PY)
from romfs import RomFS
import alloc, arcpack, dt_convert, efl4u2gu, emc, emdata4u, frenzy_arc, guemu, gu_schema, lmt, portdata
import mod as modlib
import apex_ai, items_apex, orbs_apex, rock_apex, routes_native, shots_apex

# entry -> parent arc (GU id or port arc), 4U base em, 4U Apex em, GU em, the parent's variant (the alias), slot 125 of
# the parent's GU class (vtable slot 125, the action dispatcher, C; Rajang's Apex parts pick no action, so none)
SPECIES = {
    'apex_rajang': dict(parent='em023_00', e4b=19, e4a=112, gu_em=23, variant=0),
    'apex_deviljho': dict(parent='em043_00', e4b=42, e4a=113, gu_em=43, variant=0, s125=0xE81B4C),
    'apex_zinogre': dict(parent='em057_00', e4b=48, e4a=114, gu_em=57, variant=0, s125=0xF03620),
    'apex_gravios': dict(parent='em005_00', e4b=40, e4a=115, gu_em=5, variant=0, s125=0xD31128),
    'apex_diablos': dict(parent='em007_00', e4b=99, e4a=119, gu_em=7, variant=0, s125=0xD35E58),
    'apex_tidal_najarala': dict(parent='em068_01', e4b=93, e4a=120, gu_em=68, variant=1, port='tidal_najarala',
                                s125=0xF8903C),
    'apex_tigrex': dict(parent='em032_00', e4b=11, e4a=121, gu_em=32, variant=0, s125=0xE37570),
    'apex_seregios': dict(parent='em077_00', e4b=88, e4a=122, gu_em=77, variant=0, s125=0xFDE1A8),
}
# scripts placed by hand (tools/apex_ai.py "by hand")
HAND = {'apex_zinogre': {(1, 20), (1, 31), (1, 57), (1, 80)}}
# Apex blocks left out of a placed script (tools/apex_ai.py "placed"): (group, index) -> {block number: why}
DROP = {'apex_diablos': {(0, 3): {0: 'its ELSE (empty) sits in 4U\'s frenzy test `80 00 .. 80 02 [block] 80 ff`, which '
                                    'GU\'s script dropped with the `14 0a` after it (GU heads it with its own op-0x0c '
                                    'tests): no GU place; its body only sets an op-0x01 value at random (3 %)'}}}
# scripts whose Apex block goes around every copy of its ELSE (GU copied it into both branches of its own test)
EVERY = {'apex_seregios': {(1, 25)}}
# scripts left REVIEW: (group, index) -> why no Apex part fits GU's script
KEEP_GU = {'apex_rajang': {(0, 8): 'GU replaced 4U\'s area script (4U\'s area language: ops 0x40, 0x2a, 0x4a ...) '
                                   'with its own ops 0x94 / 0x95; the Apex em case only changes the case values of 4U\'s '
                                   'op-0x4a switch and the order of two tokens in it'},
           'apex_seregios': {(0, 13): 'GU rewrote the selector: op 0x4b (a target-hunter test) -> GU\'s g0 s29, else op '
                                      '0x6a case 5 -> s12, case 2 -> s16, else GU\'s new s26; 4U\'s: case 6 -> s14 '
                                      '(Apex s15), case 5 -> s3 (Apex s12), else s16 (Apex s17). GU\'s base already runs '
                                      's12 (reworked: its g1 scripts 134..136) and has no s14 / s3 branch'}}
# script calls of the Apex block bodies redirected (tools/apex_ai.py STAND_IN): entry -> {script: (stand-in, why)}
STAND_IN = {'apex_diablos': {50: (11, '4U s50 = s11 (the dive) byte for byte but its 6/31 / 6/30 for 6/20 / 6/0, '
                                      '4U 0x8d04cc(1, 1) / (0, 1) for (1, 0) / (0, 0), whose second argument only gates '
                                      'the 0x8d607c sand-burst spawn (not ported); GU emptied s50 (`a6 ff`), so the Apex '
                                      'would never dive and her underground actions (7/50 = 7/16) start on the surface')}}
ACTS_C = os.path.join(MON, 'module', 'apex_acts.c')   # the Apex picks remapped to their base twins
# actions our module code runs where the parent's GU class has no case: (entry, cat, num) -> the code
MODULE_ACTS = {('apex_diablos', 2, 17): 'monsters/black_diablos/module/em007_02.c em007_02_dive (4U 0x8cbbc4(0))',
               # 4U 0x84383c(1, 7, 32): a backstep, then 7/32; GU's 2/72..80 are GU's own (0xef7108 / 0xef7588, C)
               ('apex_zinogre', 2, 76): 'monsters/stygian_zinogre/module/em057_01_moves.c em057_01_apex_act '
                                        '(its port of 4U 0x84383c)'}
# Apex picks that still end at once (no GU case, no base twin, no port yet): listed in notes/ai-review.md
ENDS_AT_ONCE = {('apex_diablos', 7, 55): '4U 0x8ce0a8(5, 0, 0, 0): kind 5, used by no base number; GU\'s twin '
                                         '0xd3feb8 is never called with kind 5 and its kinds differ (C)'}
BASE_END = (0xCA10C, 0xCA118)     # uFestaEnemy's end of an action no case runs (notes/port.md)
APEX_MEF = (1027, 1028, 1030)     # group = the 4U Apex em in every Apex arc (C); 1028 = the Apex start (0x390f9c, C)
FILES_TABLE, FILEID_TABLE = 0x1732A68, 0x15A0CE0
T = dict(MOD=0x58A15856, MRL=0x2749C8A8, XFS=0x7CD0E77E, EMC=0x3AABBA02, PEL=0x5A525C16)
# manifest fields that may hold an own file, in ID order (append only: IDs never move once shipped)
OWN_ORDER = [0, 3, 17, 32, 33, 37, 40, 41, 42, 43, 16, 46, 47, 48, 49, 50, 8, 22]
# own fields added after EXTRA had shipped: their IDs come after the EXTRA files' (append only)
OWN_LATE = [30]
BODY = 30                         # manifest field: bodydata (notes/assets.md)
# own files without a manifest field, IDs after the fields' (append only): an entry's shell family copies (the def's
# file ID = the module's define, checked by shells_check)
EXTRA = {'apex_deviljho': (shots_apex, [('AD_SHELL04_FILE', 'AD_FAM04_ID', shots_apex.FAM[0], shots_apex.SHELL_ID),
                                         ('AD_SHELL01_FILE', 'AD_FAM01_ID', shots_apex.FAM01[0], shots_apex.SHELL01_ID)],
                          {'AD_KIND_MOUTH': shots_apex.KIND_MOUTH, 'AD_HDS_LINE': shots_apex.HDS_LINE}),
         'apex_zinogre': (orbs_apex, [('AZ_SHELL01_FILE', 'AZ_FAM01_ID', orbs_apex.FAM[0], orbs_apex.SHELL_ID)],
                          {'AZ_HDS_ORB': orbs_apex.HDS_ORB, 'AZ_HDS_BURST': orbs_apex.HDS_BURST,
                           'AZ_EFX_ORB': orbs_apex.EFX_ORB, 'AZ_EFX_BURST': orbs_apex.EFX_BURST}),
         'apex_rajang': (rock_apex, [('AR_SHELL22_FILE', 'AR_FAM22_ID', rock_apex.FAM[0], rock_apex.SHELL_ID)], {})}
# entries whose EXTRA came after OWN_LATE had shipped: their EXTRA IDs come after OWN_LATE's (append only)
EXTRA_LATE = {'apex_rajang'}
# an entry's code-posted effects into PEL u list 2: f(4U Apex arc, ents, PEL u path, notes) -> ents
CODE_FX = {'apex_zinogre': orbs_apex.effects, 'apex_deviljho': shots_apex.effects}
# 4U area behaviour on GU's own maps (tools/routes_native.py; the area-move audit's group 2, 2026-12-06): entry -> its
# Apex quests' 4U stages [(4U stage, sleep areas, eating areas)] (vtable slot 66 of the 4U class, C: uEm038 0x809914
# Gravios stage 3 sleeps 9 / eats 5; uEm042 0x817a78 Deviljho stage 3 sleeps 9 / eats 9; uEm099 0x8d65e0 Diablos
# stage 17 / 18 sleeps 5 / eats 7; uEm088 0x8b53fc Seregios stage 17 / 18 sleeps 5 / eats 10). Data from the 4U Apex
# em's emd / em_cmd (its own, C). Gravios / Diablos / Deviljho shared GU's area files until 0.0.5: their own copies take
# IDs after every shipped one (NATIVE_LATE, append only: after OWN_LATE and EXTRA_LATE, shipped in 4.1.0).
NATIVE = {'apex_gravios': [(3, [9], [5])], 'apex_deviljho': [(3, [9], [9])], 'apex_diablos': [(17, [5], [7])],
          'apex_seregios': [(17, [5], [10])]}
NATIVE_LATE = {'apex_gravios': [40, 41, 42, 43], 'apex_deviljho': [40, 41, 42, 43], 'apex_diablos': [40, 41, 42, 43]}
AREA_KINDS = {40: 'area_link', 41: 'area_eat', 42: 'map_info', 43: 'area_select'}
SHELL_TABLE_GOT = 0x48C404 + 0x13B1450   # GU shell table pointer (0x48c388: rows of 12 B {class, param DTI, file ID})
HP = 0x38                         # dttune file offset of the base HP (u16; notes/data.md: obj+0x64 = 4U etd +0x10)
REVIEW = os.path.join(MON, 'notes', 'ai-review.md')


def phash(path):
    return zlib.crc32(path.encode('ascii')) ^ 0xFFFFFFFF


def arc_4u(em):
    p = os.path.join(paths.DUMP, 'romfs', 'data', 'em%03d.arc' % em)
    if not os.path.exists(p): raise SystemExit('missing 4U arc %s' % p)
    return p, arcpack.read(open(p, 'rb').read())[1]


class Parent:
    """the parent's arc entries, manifest and file lookups (GU's registry or the port's manifest json)"""
    def __init__(self, sp, img, rom):
        self.gid = sp['parent']
        if 'port' in sp:
            self.arc = os.path.join(paths.romfs(sp['port']), 'nativeNX', 'arc', 'enemy', self.gid + '.arc')
            if not os.path.exists(self.arc):
                raise SystemExit('%s: build the %s package first (python3 monsters/%s/build.py arc)' % (
                    self.arc, sp['port'], sp['port']))
            self.ents = arcpack.read(open(self.arc, 'rb').read())[1]
            j = json.load(open(os.path.join(paths.monster(sp['port']), 'tools', self.gid + '_manifest.json'),
                               encoding='utf-8'))
            self.man = [int(f['file_id'], 16) if f['file_id'] != -1 else -1 for f in j['manifest']]
            self.pt = {int(f['file_id'], 16): (f['path'], int(f['type'], 16)) for f in j['manifest'] if f['file_id'] != -1}
            self.gu_arc = arcpack.read(rom.read('/nativeNX/arc/enemy/%s_00.arc' % self.gid[:5]))[1]
        else:
            self.arc = '/nativeNX/arc/enemy/%s.arc' % self.gid
            self.ents = arcpack.read(rom.read(self.arc))[1]
            reg = alloc.load()
            pairs = {struct.unpack_from('<I', img, 0x1597EA4 + 8 * i)[0]: struct.unpack_from('<I', img, 0x1597EA4 + 8 * i + 4)[0]
                     for i in range(alloc.GU_COUNT)}
            idx = pairs[sp['gu_em']]
            self.man = list(struct.unpack_from('<51i', img, struct.unpack_from('<I', img, FILES_TABLE + 4 * idx)[0]))
            ghash = {(phash(p), t): (p, t) for p, t, _ in self.ents}
            self.pt = {f: ghash[struct.unpack_from('<II', img, FILEID_TABLE + 8 * f)] for f in self.man if f != -1}
            self.gu_arc = self.ents
        self.G = {(p, t): d for p, t, d in self.ents}

    def field(self, k):
        return self.pt[self.man[k]]

    def data(self, k):
        return self.G[self.field(k)]


def gu_field(arc_ents, gid, kind):
    """GU's own file of the species (the dt donor): its arc's entry of that type"""
    t = dt_convert.GU_TYPE[kind]
    d = [x for p, tt, x in arc_ents if tt == t and p.endswith(gid[:5] + '_00_' + kind)]
    assert len(d) == 1, (gid, kind)
    return d[0]


def hp_only(base, cb, ca, notes):
    """the parent's dttune with only the HP scaled (object +0x64 through GU's loader / writer): the converted files'
    size differs from the parent's (dt_convert dropped or resized a donor block), so no byte delta maps"""
    hb, ha = (struct.unpack_from('<H', x, HP)[0] for x in (cb, ca))
    other = [i for i in range(len(cb)) if cb[i] != ca[i] and not HP <= i < HP + 2]
    loader, vt, reset = gu_schema.KINDS['dttune']
    got = []

    def modify(uc, st):
        hg = struct.unpack_from('<I', bytes(uc.mem_read(guemu.OBJ + 0x64, 4)))[0]
        got.append((hg, round(hg * ha / hb)))
        uc.mem_write(guemu.OBJ + 0x64, struct.pack('<I', got[0][1]))
    out, err = guemu.load_modify_write(loader, dt_convert.WRITER['dttune'], vt, base, modify, alloc=gu_schema.ALLOC,
                                       skip={reset})
    assert len(out) == len(base)
    notes.append('dttune: base HP %d -> %d (parent x 4U Apex %d / 4U base %d; C: 4U etd +0x10); converted sizes differ '
                 'from the parent\'s, so only the HP: %d other converted bytes differ Apex / base, NOT applied' % (
                     got[0][0], got[0][1], ha, hb, len(other)))
    return out


def dt_delta(kind, donor, base, e4b, e4a, notes):
    """base (the parent's file) + the bytes where 4U em e4a's conversion differs from em e4b's (both on GU donor)"""
    cb = dt_convert.convert(kind, donor, emdata4u.load_4u('em%03d' % e4b))
    ca = dt_convert.convert(kind, donor, emdata4u.load_4u('em%03d' % e4a))
    if cb == ca:
        notes.append('%s: the 4U em%03d and em%03d conversions are equal: the parent\'s file' % (kind, e4b, e4a))
        return base, False
    if kind == 'dttune' and len(cb) == len(ca) and not len(cb) == len(donor) == len(base):
        return hp_only(base, cb, ca, notes), True
    if not len(cb) == len(ca) == len(donor) == len(base):
        raise SystemExit('%s: converted sizes %d / %d, donor %d, parent %d: the byte delta needs equal sizes' % (
            kind, len(cb), len(ca), len(donor), len(base)))
    delta = [i for i in range(len(donor)) if cb[i] != ca[i]]
    out = bytearray(base)
    kept = []
    for i in delta:
        if base[i] != cb[i] and not (kind == 'dttune' and HP <= i < HP + 2):
            kept.append(i); continue                 # GU (or the port) retuned it: its value stays
        out[i] = ca[i]
    if kind == 'dttune' and any(HP <= i < HP + 2 for i in delta):
        hb, ha, hg = (struct.unpack_from('<H', x, HP)[0] for x in (cb, ca, base))
        hp = round(hg * ha / hb)
        struct.pack_into('<H', out, HP, hp)
        notes.append('dttune: base HP %d -> %d (parent %d x 4U Apex %d / 4U base %d; C: 4U etd +0x10)' % (hg, hp, hg, ha, hb))
    notes.append('%s: %d bytes of the 4U em%03d -> em%03d differences applied%s' % (
        kind, sum(1 for i in delta if i not in kept), e4b, e4a,
        ', %d kept as the parent\'s (retuned there): file offsets %s' % (len(kept), kept) if kept else ''))
    return bytes(out), bool(delta)


AIL24 = 0xB4                      # dttune object field of 4U etd word 24, a 12-byte ailment build-up block (S: the
                                  # pairing of dt_convert.ABSENT, from the vote; words 17..24 = fields 0x98..0xb4 in
                                  # steps of 4, of which BLOCKS maps 17..20 and 22 by 12 bytes); the vote left 24 out


def ailment24(base, e4b, e4a, notes):
    """base dttune with the bytes of 4U etd word 24's 12-byte block where the Apex differs from its base, where the
    parent's block still holds the 4U base's value (GU kept it); the rest listed"""
    blk = lambda em: (lambda u: u[struct.unpack_from('<I', u, 96)[0]:][:12])(emdata4u.load_4u('em%03d' % em)['etd'])
    b4, a4 = blk(e4b), blk(e4a)
    diff = [i for i in range(12) if a4[i] != b4[i]]
    if not diff: return base
    loader, vt, reset = gu_schema.KINDS['dttune']
    done, kept = [], []

    def modify(uc, st):
        p = struct.unpack_from('<I', bytes(uc.mem_read(guemu.OBJ + AIL24, 4)))[0]
        assert p and dict(st['blocks']).get(p, 12) >= 12, 'the parent\'s dttune has no 12-byte block at +0xb4'
        cur = bytearray(uc.mem_read(p, 12))
        for i in diff:
            if cur[i] == b4[i]: cur[i] = a4[i]; done.append(i)
            else: kept.append(i)
        uc.mem_write(p, bytes(cur))
    out, err = guemu.load_modify_write(loader, dt_convert.WRITER['dttune'], vt, base, modify, alloc=gu_schema.ALLOC,
                                       skip={reset})
    assert len(out) == len(base), 'dttune size changed by the +0xb4 edit'
    notes.append('dttune +0xb4 (4U etd word 24, ailment block, S): bytes %s of 12 from the 4U Apex%s' % (
        done, ', %s kept as the parent\'s (retuned there)' % kept if kept else ''))
    return out


def emd_unmapped(e4b, e4a):
    """4U emd header words whose sections differ between the Apex and its base outside the dtbase blocks dt_convert
    copies (none of 44 / 45, only 56 bytes of 43): [(word, bytes differing)]"""
    a, b = emdata4u.load_4u('em%03d' % e4a)['emd'], emdata4u.load_4u('em%03d' % e4b)['emd']
    assert len(a) == len(b)
    ptr = sorted((struct.unpack_from('<I', a, 4 * w)[0], w) for w in range(48) if 0xc0 <= struct.unpack_from('<I', a, 4 * w)[0] < len(a))
    mapped = [(struct.unpack_from('<I', a, 4 * w)[0], n) for fk, w, n, c, e in dt_convert.BLOCKS['dtbase'].values()
              if fk == 'emd']                   # the dtbase blocks dt_convert copies (dt_delta applied them)
    out = {}
    for i in (i for i in range(len(a)) if a[i] != b[i]):
        if any(p <= i < p + n for p, n in mapped): continue
        w = max((pw for pw in ptr if pw[0] <= i), default=(0, -1))[1]
        out[w] = out.get(w, 0) + 1
    return sorted(out.items())


def bank4(sp, par, own_path, p4a, ents, pel, notes):
    """4U's Apex-only motion bank 4 (an LMT _4 of the 4U Apex arc the base arc lacks: Rajang em019_4, Diablos em119_4)
    -> (ents with it in, {manifest field: (path, type)}), or None. GU's classes still ask for these motions (C: uEm023_00
    1/60 0x405 / 0x406 after 7/78 at G rank, the monster stood still in the floor without them; uEm007_00 0x418
    d3c128, 0x425 d3c3c8, 0x419 / 0x41a d3d1ec), and the parents' field 8 is empty. The bank is copied as is (C: the 4U
    model's bone IDs, parents and local positions = the parent GU model's, every bank-4 track bone in it); its
    group-2 MEF ids go into PEL u list 1 (their EFLs converted) and a bank-4 PSL, the Blue Kut-Ku port's effects().
    The sound call stays the parent's: GU's holds every bank-4 key of 4U's (C)."""
    E = efl4u2gu
    _, a4 = arc_4u(sp['e4a'])
    _, b4 = arc_4u(sp['e4b'])
    base = {d for p, t, d in b4 if t == E.T['LMT']}
    lm = [(p, d) for p, t, d in a4 if t == E.T['LMT'] and p.endswith('_4') and d not in base]
    if not lm: return None
    assert len(lm) == 1 and par.man[8] == par.man[22] == -1, (sp, 'the parent has a bank 4 or its PSL now')
    lpath, ldata = lm[0]
    ids = sorted({r for a in E.lmt_events(ldata) if a and a[2] for r in a[2] if r})
    recs = [r for p, t, d in a4 if t == E.T['MEF'] for r in E.mef_records(d) if r['id'] in ids]
    assert sorted(r['id'] for r in recs) == ids, ('bank-4 MEF ids without one record', ids)
    S = E.sources(p4a, [])
    have = {(p, t) for p, t, _ in ents}
    new, need, log = {}, set(), []
    pel_recs = []
    for r in recs:
        assert r['kind'] in (1, 5), r                 # 5 = an em family, 1 = a common qe one (4U 0x390c70)
        path = 'effect\\efl\\em\\em%03d\\em%03d_%03d' % (r['grp'], r['grp'], r['file']) if r['kind'] == 5 else \
            E.GROUP_EFL[r['grp']] % r['file']
        pel_recs.append(E.pel_record(path, r, S, motion=True))
        if path in new or (path, E.T['EFL']) in have: continue
        d4 = S[(path, E.T['EFL'])]
        new[path] = E.convert_efl(d4, log)
        new[path] = E.hide_grey_models(new[path], d4, log, E.CHUNK_MODELS)   # issue #6, every port
        assert not E.check_efl(new[path])[1], path
        need |= set(E.efl_paths(d4))
    conv = {'TEX': {}, 'EAN': {}, 'MRL': {}, 'MOD': {}}
    E.resources(S, need, conv, log, {})
    assert not [l for l in log if 'MISSING' in l or 'NOT converted' in l], log
    res = [(p, E.T[k], conv[k][p]) for k in ('TEX', 'EAN', 'MRL', 'MOD') for p in sorted(conv[k])]
    res = [e for e in res if e[:2] not in have] + [(p, E.T['EFL'], d) for p, d in sorted(new.items())]
    lists = E.pel_lists([d for p, t, d in ents if (p, t) == (pel, E.T['PEL'])][0])
    n1, body1 = lists[1]
    gu1, i = set(), 0
    for _ in range(n1):
        gu1.add(struct.unpack_from('<H', body1, i + 1 + body1[i] + 2 + 0x30)[0])
        i += 1 + body1[i] + 2 + 160
    assert not gu1 & set(ids), ('PEL u list-1 ids collide with GU\'s', sorted(gu1 & set(ids)))
    pel_out = b'PEL\0' + struct.pack('<I', 15) + struct.pack('<I', lists[0][0]) + lists[0][1] + \
        struct.pack('<I', n1 + len(pel_recs)) + body1 + b''.join(pel_recs) + struct.pack('<I', lists[2][0]) + lists[2][1]
    psl_log = []
    psl = E.build_psl(ldata, set(ids), psl_log)
    assert not psl_log, psl_log
    own_lmt = own_path(par.field(4)[0])[:-1] + '4'
    own_psl = own_path(par.field(18)[0])[:-1] + '4'
    out = []
    for p, t, d in ents:
        if (p, t) == (pel, E.T['PEL']):
            out += res + [(p, t, pel_out), (own_lmt, E.T['LMT'], ldata), (own_psl, E.T['PSL'], psl)]
        else:
            out.append((p, t, d))
    notes.append('motions bank 4: 4U %s (slots %s) in field 8, its PSL in field 22; MEF %s -> PEL u list 1 (%d EFLs, '
                 '%d resources converted)' % (lpath, [i for i, o in enumerate(lmt.anims(ldata)) if o], ids, len(new),
                                              len(res) - len(new)))
    return out, {8: (own_lmt, E.T['LMT']), 22: (own_psl, E.T['PSL'])}


def _w(img, a):
    return struct.unpack_from('<I', img, a)[0]


def _b(img, a):
    """target of the b / bl at a, else None"""
    i = _w(img, a)
    if (i & 0x0E000000) != 0x0A000000: return None
    o = i & 0xFFFFFF
    return a + 8 + 4 * (o - 0x1000000 if o & 0x800000 else o)


def _switch(img, a):
    """(table, max, default) of GU's jump-table switch at a (`cmp rX, #max; bhi default; lsl; add rY, pc, #4; ldr;
    add pc`: every slot 125 and number dispatcher of the parent classes, C), None if a holds none"""
    n = dflt = None
    for k in range(0, 0x60, 4):
        i = _w(img, a + k)
        if n is None and (i & 0x0FF0F000) == 0x03500000:
            r = (i >> 8 & 15) * 2
            n = ((i & 0xFF) >> r | (i & 0xFF) << (32 - r)) & 0xFFFFFFFF
        elif dflt is None and (i & 0xFF000000) == 0x8A000000:
            dflt = _b(img, a + k)
        elif n is not None and (i & 0x0FFF0FFF) == 0x028F0004:
            return a + k + 12, n, dflt
    return None


def gu_case(img, s125, cat, num):
    """1 = GU's class (slot 125 at s125) has a case for (cat, num), 0 = it ends the action at once, None = not decoded.
    The category's entry tail-calls its number dispatcher (`b`) or calls it (`mov r0, r4; bl`); a number has no case
    when its entry is the switch's default or code that reaches the base end 0xca10c / 0xca118 before any other call
    or jump (C: Tigrex 7/86 0xe35c30, Diablos 7/48 0xd37ef8, Zinogre 2/76 0xef7d14)"""
    sw = _switch(img, s125)
    if not sw: return None
    tab, n, _ = sw
    if cat > n: return 0
    e = (tab + _w(img, tab + 4 * cat)) & 0xFFFFFFFF
    sub = _b(img, e + 4) if _w(img, e) == 0xE1A00004 else _b(img, e)
    sw = sub and _switch(img, sub)
    if not sw: return None
    tab, n, dflt = sw
    if num > n: return 0
    t = (tab + _w(img, tab + 4 * num)) & 0xFFFFFFFF
    if t == dflt: return 0
    for k in range(0, 32, 4):
        b = _b(img, t + k)
        if b is None: continue
        if b in BASE_END: return 0
        if _w(img, t + k) >> 28 == 0xE or (_w(img, t + k) & 0x0F000000) == 0x0B000000: return 1
    return 1


def apex_twins():
    """monsters/apex/module/apex_acts.c's rows: (entry, cat, Apex number) -> base twin number"""
    src = open(ACTS_C, encoding='utf-8').read()
    rows = re.findall(r'\{ APEX_(\w+)_EM_ID, (\d+), (\d+), (\d+) \}', src)
    assert rows, 'no rows in %s' % ACTS_C
    return {('apex_' + e.lower(), int(c), int(n)): int(b) for e, c, n, b in rows}


def actions_check(entry, rep, img):
    """every native action of the Apex parts in the table must run: a case in the parent's GU class (gu_case), or a
    pick apex_acts.c remaps to a base twin that has one, or our module code (MODULE_ACTS); else the build stops
    (ENDS_AT_ONCE: known open ones, listed). The motions those actions play are not checked: a handler picks them in
    code, so no table names them. Report lines for notes/ai-review.md"""
    sp, twins, out = SPECIES[entry], apex_twins(), []
    for info in rep['same'] + rep['grafted'] + rep['hand'] + rep['placed']:
        for cat, num in info['native']:
            base = twins.get((entry, cat, num), num)
            if (entry, cat, base) in MODULE_ACTS:
                how = MODULE_ACTS[(entry, cat, base)]
            else:
                if 's125' not in sp:
                    raise SystemExit('%s %s: its Apex part picks %d/%d: give SPECIES its parent class\'s slot 125 (s125)'
                                     % (entry, info['script'], cat, num))
                ok = gu_case(img, sp['s125'], cat, base)
                if ok is None:
                    raise SystemExit('%s %s: action %d/%d: slot 125 0x%x does not decode (gu_case); name the code that '
                                     'runs it in MODULE_ACTS' % (entry, info['script'], cat, base, sp['s125']))
                how = 'GU\'s case' if ok else None
            if how and base != num:
                out.append('  actions  %s %d/%d -> base twin %d/%d (module/apex_acts.c), %s' % (
                    info['script'], cat, num, cat, base, how))
            elif how and (entry, cat, num) in MODULE_ACTS:
                out.append('  actions  %s %d/%d: %s' % (info['script'], cat, num, how))
            elif not how and (entry, cat, num) in ENDS_AT_ONCE:
                out.append('  OPEN     %s %d/%d ends at once: %s' % (info['script'], cat, num,
                                                                     ENDS_AT_ONCE[(entry, cat, num)]))
            elif not how:
                raise SystemExit('%s %s: its Apex part picks action %d/%d, which the parent\'s GU class (slot 125 '
                                 '0x%x) has no case for and no module code runs: port it (monsters/apex/module/'
                                 'apex_acts.c, MODULE_ACTS) or leave the script out' % (entry, info['script'], cat,
                                                                                      num, sp['s125']))
    return sorted(set(out))


def ai_table(entry, img=None, rom=None, parent=None):
    sp = SPECIES[entry]
    img = img or open(paths.GU_MAIN, 'rb').read()
    rom = rom or RomFS(paths.GU_ROMFS)
    parent = parent or Parent(sp, img, rom)
    lens = img[emc.LEN_TABLE:emc.LEN_TABLE + emc.LEN_COUNT]
    _, a4 = arc_4u(sp['e4a'])
    _, b4 = arc_4u(sp['e4b'])
    ca, cb = ([d for p, t, d in x if t == T['EMC']] for x in (a4, b4))
    assert len(ca) == len(cb) == 1 and ca == cb, '%s: 4U Apex AI table != the base\'s' % entry
    return apex_ai.graft(ca[0], parent.data(37), lens, sp['e4b'], sp['e4a'], sp['gu_em'], sp['variant'],
                         HAND.get(entry, ()), DROP.get(entry), EVERY.get(entry, ()), KEEP_GU.get(entry),
                         STAND_IN.get(entry))


def ca_of(e4):
    """the 4U em's em_cmd (EMC) bytes"""
    d = [x for p, t, x in arc_4u(e4)[1] if t == T['EMC']]
    assert len(d) == 1
    return d[0]


def shells_check(entry, img, fids):
    """the module (apex_shells.c, apex_orbs.c) names each copy by GU shell row and file ID, and the kind / HDS entry /
    effect record it posts: they must be this build's"""
    mod, fams, nums = EXTRA[entry]
    src = ''.join(open(os.path.join(MON, 'module', f), encoding='utf-8').read() for f in ('apex_shells.c', 'apex_orbs.c'))
    num = lambda name: int(re.search(r'#define %s\s+(0x[0-9a-f]+|\d+)u' % name, src).group(1), 0)
    tab = struct.unpack_from('<I', img, SHELL_TABLE_GOT)[0]
    for (fid_name, row_name, path, row), fid in zip(fams, fids, strict=True):
        assert num(fid_name) == fid, 'module %s != 0x%x' % (fid_name, fid)
        assert num(row_name) == row
        gfid = struct.unpack_from('<3I', img, tab + 12 * row)[2]
        assert struct.unpack_from('<II', img, FILEID_TABLE + 8 * gfid) == (phash(path), mod.T_SHELL), \
            'GU shell table row %d is not %s' % (row, path)
    for name, v in nums.items():
        assert num(name) == v, 'module %s != %d' % (name, v)


def hard_bodydata(sp, par, notes):
    """the parent's bodydata with flag 4 of +12 (4U's Apex hardness, 4U 0xbea088) set as on the 4U Apex em's record
    whose volume each GU record is: both volumes in bind-pose model space (bone matrix = inverse of the model's inverse
    bind; bone 255 = the model origin), twin = the 4U record nearest by endpoint distance + radius difference, taken
    when that is under half the smaller radius. Hardness is per volume in 4U (one part mixes hard and soft volumes),
    so no copy by part. GU records without a twin are listed and left soft."""
    def volumes(mod_data, recs):
        m = modlib.parse(mod_data)
        W = {b['index']: np.linalg.inv(np.array(m['invbind'][i]).reshape(4, 4)) for i, b in enumerate(m['bone_list'])}
        W[255] = np.eye(4)
        out = []
        for r in recs:
            a, b, shape = struct.unpack_from('<3H', r, 0)
            o1, o2 = (np.append(struct.unpack_from('<3f', r, o), 1.0) for o in (20, 32))
            p = (o1 @ W[a])[:3]
            q = p if shape == 0 else (o2 @ W[a if shape == 1 else b])[:3]
            out.append((p, q, struct.unpack_from('<f', r, 16)[0]))
        return out

    def gap(x, A, B):
        d = B - A
        t = 0.0 if not d @ d else min(1.0, max(0.0, (x - A) @ d / (d @ d)))
        return np.linalg.norm(x - A - t * d)

    gu = bytearray(par.data(BODY))
    n = struct.unpack_from('<I', gu, 8)[0]
    g_recs = [bytes(gu[16 + 44 * i:60 + 44 * i]) for i in range(n)]
    u = emdata4u.bodydata(emdata4u.load_4u('em%03d' % sp['e4a'])['emd'], 8)
    u_recs = [u[16 + 44 * i:60 + 44 * i] for i in range(struct.unpack_from('<I', u, 8)[0])]
    model4 = 'enemy\\em%03d\\mod\\em%03d' % (sp['e4b'], sp['e4b'])
    m4 = next(d for p, t, d in arc_4u(sp['e4a'])[1] if (p, t) == (model4, T['MOD']))
    G, U = volumes(par.data(0), g_recs), volumes(m4, u_recs)
    hard = lambda r: struct.unpack_from('<H', r, 12)[0] & 4
    twins, lone = {}, []
    for i, (A, B, ra) in enumerate(G):
        score = lambda k: max(gap(A, *U[k][:2]), gap(B, *U[k][:2]), gap(U[k][0], A, B), gap(U[k][1], A, B)) + abs(ra - U[k][2])
        k = min(range(len(U)), key=score)
        if score(k) < 0.5 * min(ra, U[k][2]): twins[i] = k
        else: lone.append(i)
    for i in range(n):
        f = struct.unpack_from('<H', gu, 16 + 44 * i + 12)[0] & ~4
        if i in twins and hard(u_recs[twins[i]]): f |= 4
        struct.pack_into('<H', gu, 16 + 44 * i + 12, f)
    u_hard = [k for k, r in enumerate(u_recs) if hard(r)]
    on = [i for i in range(n) if hard(gu[16 + 44 * i:])]
    was = [i for i in range(n) if hard(g_recs[i])]
    notes.append('hardness: 4U em%03d hard records %s (%d); GU records flagged %s (GU had %s); 4U hard volumes no GU '
                 'record is: %s; GU records with no 4U twin (left soft): %s' % (
                     sp['e4a'], u_hard, len(u_hard), on, was, [k for k in u_hard if k not in twins.values()], lone))
    return bytes(gu)


def build(entry, img, rom, review):
    sp = SPECIES[entry]
    a = alloc.monster(entry)
    base_id, last_id = a['file_ids']
    par = Parent(sp, img, rom)
    src_tag, dst_tag = sp['parent'], sp['parent'][:6] + '03'
    own_path = lambda p: p.replace(src_tag, dst_tag).replace(src_tag[:5] + '_00', dst_tag)   # Tidal: her own and GU's
    notes = []
    # ---- look: the frenzy layer + the Apex look on GU's arc; the Tidal port has both already
    if 'port' in sp:
        ents = list(par.ents)
        notes.append('look: the Tidal port\'s model, MRL (all six Virus entries) and aura records, unchanged')
    else:
        data, fn = frenzy_arc.build(sp['parent'], lv2=True)
        ents = arcpack.read(data)[1]
        notes += ['look: ' + n for n in fn]
    look = {(p, t): d for p, t, d in ents}
    # ---- the Apex MEF records into PEL u list 2 (+ 3000), their EFLs from the 4U Apex arc
    p4a, _ = arc_4u(sp['e4a'])
    res, pel, pel_out, an = frenzy_arc.aura(sp['parent'], sp['e4b'], p4a, ents, ids=APEX_MEF, need=APEX_MEF,
                                            groups=(sp['e4a'],))
    notes += ['apex ' + n for n in an]
    have = {(p, t) for p, t, _ in ents}
    out = []
    for p, t, d in ents:
        if (p, t) == (pel, T['PEL']):
            out += [e for e in res if (e[0], e[1]) not in have]
            d = pel_out
        out.append((p, t, d))
    ents = out
    b4 = bank4(sp, par, own_path, p4a, ents, pel, notes)
    if b4: ents = b4[0]
    if entry in CODE_FX: ents = CODE_FX[entry](p4a, ents, pel, notes)
    # ---- AI, tuning
    table, rep = ai_table(entry, img, rom, par)
    review += apex_ai.report_lines(entry, rep) + actions_check(entry, rep, img)
    repl = {par.field(37): table}
    # ---- carves: the 4U Apex tables in the parent's hagi layout (tools/items_apex.py carves)
    hagi = items_apex.carves(entry, {k: par.data(k) for k in range(46, 51)}, rom, log=lambda n: notes.append('carves: ' + n))
    repl.update({par.field(k): d for k, d in hagi.items()})
    d33 = gu_field(par.gu_arc, sp['parent'], 'dttune')
    d32 = gu_field(par.gu_arc, sp['parent'], 'dtbase')
    tune, ch = dt_delta('dttune', d33, par.data(33), sp['e4b'], sp['e4a'], notes)
    tune = ailment24(tune, sp['e4b'], sp['e4a'], notes)
    if tune != par.data(33): repl[par.field(33)] = tune
    dtb, ch = dt_delta('dtbase', d32, par.data(32), sp['e4b'], sp['e4a'], notes)
    if ch: repl[par.field(32)] = dtb
    if 'port' not in sp:
        bdd = hard_bodydata(sp, par, notes)
        if bdd != par.data(BODY): repl[par.field(BODY)] = bdd
    um = emd_unmapped(sp['e4b'], sp['e4a'])
    if um: notes.append('NOT converted: 4U emd sections differing Apex / base (word: bytes) %s (S: part / hitzone '
                        'tables, Phase 5a)' % um)
    # ---- area data on GU's own maps from the 4U Apex (NATIVE; frenzy_arc's Heaven's Mount records stay)
    if entry in NATIVE:
        E = {(p, t): d for p, t, d in ents}
        files = {kind: E[par.field(k)] for k, kind in AREA_KINDS.items()}
        new, blocked = routes_native.area_files(rom, sp['e4a'], ca_of(sp['e4a']), files, NATIVE[entry], sp['parent'], notes)
        repl.update({par.field(k): new[kind] for k, kind in AREA_KINDS.items() if new[kind] != files[kind]})
    ents = [(p, t, repl.get((p, t), d)) for p, t, d in ents]
    # ---- own paths for every parent file whose bytes changed
    P0 = {(p, t): d for p, t, d in par.ents}
    changed = {(p, t) for p, t, d in ents if (p, t) in P0 and P0[(p, t)] != d}
    fields = {par.field(k): k for k in range(51) if par.man[k] != -1}
    stem = par.field(0)[0]
    for k in changed:
        assert k in fields or k == (stem, T['MRL']), '%s: changed file %s is no manifest field' % (entry, k)
    own = {fields[k]: (own_path(k[0]), k[1]) for k in changed if k in fields}
    if b4: own.update(b4[1])
    ren = {k: own_path(k[0]) for k in changed}
    kept_parent = []
    renamed = [(ren.get((p, t), p), t, d) for p, t, d in ents]
    named = {k for k in changed if any(k[0].encode('ascii') + b'\0' in d for p, t, d in renamed)}
    for k in sorted(named):                     # a kept file names the parent's path: the parent's file stays too
        kept_parent.append(k[0])
    # the kept file takes the frenzy arc's bytes, not GU's: emNNN_15.arc ships its PEL u under the same GU path, one
    # resource per path is resident, and GU's bytes resident first lost the frenzied parent its aura records (a frenzied
    # Tigrex after an Apex Tigrex quest, 2026-12-07)
    ents = [(p, t, look[(p, t)]) for p, t in sorted(named)] + renamed
    if kept_parent: notes.append('parent files kept beside their own copies (named by path): %s' % kept_parent)
    # ---- own shell family copies (their defs name the parent's PEL / sound files, kept above)
    extra = []
    if entry in EXTRA:
        for fam in EXTRA[entry][0].families(rom, par.ents, notes):
            ents += fam
            extra.append(fam[-1][:2])
    # ---- the frenzy's virus patches (GU Gore's area effects under our PEL path, found by path hash: no file ID)
    add, pn = frenzy_arc.virus_patches(rom, ents)
    ents += add
    notes += pn
    # ---- manifest
    manifest, new_files, src = list(par.man), [], {}
    assert set(own) <= set(OWN_ORDER + OWN_LATE), 'add new own fields at the end of OWN_LATE: %s' % (
        set(own) - set(OWN_ORDER + OWN_LATE))
    late = NATIVE_LATE.get(entry, [])
    def own_ids(order):
        for k in [k for k in order if k in own and k not in late]:
            fid = base_id + len(new_files)
            new_files.append((fid,) + own[k])
            manifest[k], src[k] = fid, 'Apex (own)'
    def extra_ids():
        for p, t in extra:
            new_files.append((base_id + len(new_files), p, t))
        if extra: shells_check(entry, img, [f[0] for f in new_files[-len(extra):]])
    own_ids(OWN_ORDER)
    if entry not in EXTRA_LATE: extra_ids()
    own_ids(OWN_LATE)
    if entry in EXTRA_LATE: extra_ids()
    for k in [k for k in late if k in own]:      # own since 0.0.6: after every shipped ID (NATIVE_LATE)
        fid = base_id + len(new_files)
        new_files.append((fid,) + own[k])
        manifest[k], src[k] = fid, 'Apex (own, 4U area data)'
    assert not new_files or new_files[-1][0] <= last_id, 'file IDs past the allocations.toml range'
    for k in range(51):
        if k not in own and manifest[k] != -1: src[k] = 'shared (%s, its file ID)' % sp['parent']
    # ---- verify
    arc = arcpack.build(ents)
    ver, back = arcpack.read(arc)
    assert len({(p, t) for p, t, _ in back}) == len(back), 'duplicate entries'
    present = {(phash(p), t) for p, t, _ in back}
    for k in range(51):
        if manifest[k] == -1: continue
        p, t = new_files[manifest[k] - base_id][1:] if manifest[k] >= base_id else par.pt[manifest[k]]
        assert (phash(p), t) in present, (entry, k, p)
    # ---- write
    dst = os.path.join(MON, 'romfs', 'nativeNX', 'arc', 'enemy', dst_tag + '.arc')
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    open(dst, 'wb').write(arc)
    fl = []
    for k in range(51):
        fid = manifest[k]
        if fid == -1: fl.append(dict(field=k, file_id=-1)); continue
        p, t = new_files[fid - base_id][1:] if fid >= base_id else par.pt[fid]
        fl.append(dict(field=k, file_id='0x%x' % fid, path=p, type='0x%08x' % t, source=src[k]))
    json.dump(dict(monster='%s (%s)' % (dst_tag, a.get('title', entry)), id='0x%x' % a['em_id'],
                   registry_index=a['registry_index'], file_id_base='0x%x' % base_id, file_count=len(new_files),
                   manifest=fl, files=[dict(file_id='0x%x' % f, path=p, type='0x%08x' % t, path_hash='0x%08x' % phash(p))
                                       for f, p, t in new_files], notes=notes),
              open(os.path.join(HERE, dst_tag + '_manifest.json'), 'w', encoding='utf-8', newline='\n'), indent=1)
    sec = portdata.Section('FILE')
    sec.u32(base_id, len(new_files), *[x & 0xFFFFFFFF for x in manifest])
    for fid, p, t in new_files:
        sec.u32(phash(p), t)
    print('wrote', portdata.write_section(entry, sec))
    print('%s: %d entries, %.1f MB -> %s; own file IDs %s' % (entry, len(ents), len(arc) / 1e6, dst,
          '0x%x..0x%x (%d)' % (base_id, base_id + len(new_files) - 1, len(new_files)) if new_files else 'none'))
    for n in notes: print(' ', n)


def main(argv):
    names = argv or list(SPECIES)
    bad = [n for n in names if n not in SPECIES]
    if bad: raise SystemExit('unknown entries %s (SPECIES: %s)' % (bad, list(SPECIES)))
    img = open(paths.GU_MAIN, 'rb').read()
    rom = RomFS(paths.GU_ROMFS)
    review = []
    for n in names:
        build(n, img, rom, review)
    if names == list(SPECIES):
        with open(REVIEW, 'w', encoding='utf-8', newline='\n') as f:
            f.write('# Apex AI graft: review list\n\nGenerated by monsters/apex/tools/build_apex_arc.py (tools/apex_ai.py '
                    'explains the cases). Script = group / index of the 4U table (GU numbers its scripts alike); native =\n'
                    'the `00 cat num` actions and calls = the `14 nn` scripts of the Apex parts. "REVIEW" scripts keep GU\'s '
                    'body (no Apex part grafted);\n"grafted" and "placed" ones carry the Apex parts in GU\'s changed '
                    'script; "module" ones are run by module code.\n\n```\n')
            f.write('\n'.join(review) + '\n```\n')
        print('wrote', REVIEW)


if __name__ == '__main__':
    main(sys.argv[1:])
