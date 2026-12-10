"""frenzy4u.py : the 4U numbers of the frenzy engine (module/frenzy.c), read from the 4U inputs at module build time.

  frenzy4u.py            print the generated header (module/build.py writes it to module/out/frenzy_data.h)

Inputs (tools/setup.py makes them): dump/exefs_v11/mem.bin (4U v1.1, loaded at 0x100000) and dump/romfs/data/
em_data.arc (4U etd per monster). Nothing extracted is kept in git: the header lives in module/out/ (gitignored).
Marks: C = read in 4U code or data, S = strong (notes/frenzy-apex.md).
- Frenzy block: etd header word 32, 40 bytes {u32 flags; f32 +4; s32 +8 tired s; f32 +0xc stamina x; s32 +0x10
  hitzone add; f32 +0x14 rate x; ptr +0x18 speed table (attacks, S); f32 +0x1c its cap; ptr +0x20 speed table (other
  actions, S); f32 +0x24 its cap} (S for the location: read by 4U 0x91b9d8; C for the fields' users). Speed tables:
  s16 pairs (weight, speed %) up to -1 (4U 0x93868c, C). The pointers are etd file offsets.
- Overcome thresholds: s16 per 4U em, 0xffecb8 (default) and 0xffedae (rank class > 4, G rank) (4U 0x948174, C).
- Frenzy timer tables (4U 0x68e524, C): 10-byte records {u16 step s, u8 chance %, u8, u16 after s, u16 max s, u16
  hp %}, table A 0xf3a2b8 (first frenzy, states 2..5), table B 0xf3a2fe (after an overcome).
- Overcome scripts: the 4U class's reaction script (runner 0x9197c0 = GU 0xa134c, S) at the address SPECIES names:
  u32 pairs (type, value) up to type 0xfe / 0xff; type 0 / 1 = a 24-byte motion record {u32 motion, s32 blend, s32
  start, u32 flags, u32 count, u32}, which GU's runner reads with float blend / start (GU 0x17e87a0.., C); type 3 =
  wait frames. Another type whose value points into 4U's image (9, 38, 52: structs with floats, motions and more
  pointers, layout not read) would hand GU a 4U address, so such a script is refused here (SPECIES keeps 0).
- Which script: 4U's overcome (reaction 8, 0x949634) requests 10/217 for every frenzy em while its state class W+0x1c8
  is 0 (ground), 10/225 in classes 1 / 3, 10/28 in 2, 10/226 in 5 (Seltas, Desert Seltas: airborne), 10/227 in 6
  (Khezu, Nerscylla, Shrouded: hanging), else 10/27 (C). SPECIES names the 10/217 script of the 4U em (the class's
  10/x dispatcher resolved with W+0x1c0 = that em, tools/disp4u.py, C). The runner's third argument is the state
  class the script runs in (0x9197c0 -> 0x9167ec(this, mode): W+0x1c8 = mode and its per-class data, C): 0 for every
  10/217 script; the 5 / 6 of Desert Seltas / Shrouded belonged to their 10/226 / 10/227 scripts (formerly here).
"""
import os, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import alloc, emdata4u, items4u, paths

MEM_4U = os.path.join(paths.DUMP, 'exefs_v11', 'mem.bin')
BASE_4U = 0x100000
THR, THR_G = 0xffecb8, 0xffedae
TIMER_A, TIMER_B = 0xf3a2b8, 0xf3a2fe
EM_COUNT = 123                     # 4U em ids 0..122: the threshold tables are contiguous (0xffecb8 + 2 * 123)
SPEED_MAX = 8                      # pairs per speed table (the longest 4U table seen holds 5)
# Frenzy crystals (C, 4U 0x6aaaa8): a monster killed or captured while frenzied, frenzied at spawn or overcome once
# (W+0x544) adds one entry of break group 1 to the quest's break list (0x6a8920(mgr, em, 1, 2)), rolled once at the
# reward screen from the em's group 1 at the quest's rank (getter 0x68effc; rank 0x6bc55c = 1 low, 2 high, 3 G).
# Group 1 holds only the crystals: 4U 688 Frenzy Shard, 689 Frenzy Crystal, 690 Vile Frenzy Crystal -> GU 2134..2136;
# 1645 Pure Frenzy Crystal (G rank) has no GU item: the frenzy package's appended one (allocations.toml [[shared]]
# frenzy items, its data file frenzy.bin: shared/frenzy/tools/items_frenzy.py).
# The 4U Apex ems have a group 1 of their own (C, items4u.breaks_em of em 112..122): 4U 1646 Zenith Wyvern Gem / 1647
# Zenith Wyvern Gem L, no GU item: the apex package's appended ones (allocations.toml apex_rajang items,
# monsters/apex/tools/items_apex.py); an Apex registry ID rolls its Apex em's group (frenzy.c frenzy_crystal_group).
CRYSTAL_GU = {688: 2134, 689: 2135, 690: 2136, 1645: alloc.data_entry('frenzy')['items'][0],
              1646: alloc.data_entry('apex_rajang')['items'][0], 1647: alloc.data_entry('apex_rajang')['items'][0] + 1}
CRYSTAL_RANKS = (1, 2, 3)
CRYSTAL_N = 4                      # entries per rank (the longest 4U group 1 holds 3), then the chance-255 end
# Apex (C): the GU base ID of each 4U Apex em (notes/apex-wystones.md A1; Apex Tidal's base is the Tidal port 0x144).
# Weaken thresholds (4U 0x94c878): u16 per 4U em, 0xffeea4 (default) and 0xfff27c (when the quest flag 0x40000 holds,
# 0x6b3970, and neither 0x6a22fc nor 0x6ae2ec: not ported, frenzy.c); the normal time after a weakening (0x937664):
# s16 seconds 0xffec86 + 2 k, k = the em's place in 112..115, 119..122 (every one 130, C)
APEX = {0x17: 112, 0x2b: 113, 0x39: 114, 0x05: 115, 0x07: 119, 0x144: 120, 0x20: 121, 0x4d: 122}
APEX_THR, APEX_THR_ALT, APEX_NORMAL = 0xffeea4, 0xfff27c, 0xffec86
APEX_ORDER = (112, 113, 114, 115, 119, 120, 121, 122)

# GU em ID -> (4U em, 4U 10/217 overcome script address or 0 = not filled). List C of notes/frenzy-apex.md. Marks: C =
# the dispatch read (0x949634 + the class's 10/x dispatcher); the class / em of each address in the comment.
SPECIES = {
    0x01: (1, 0xfd1de8), 0x02: (2, 0xfd1de8),        # Rathian, Rathalos: uEm001 0x6e9118 (C)
    0x08: (7, 0xfd3010), 0x09: (9, 0xfd41bc),        # Kut-Ku uEm007 0x6f4cbc, Gypceros uEm009 0x700dc0 (C)
    0x20: (11, 0xfd4ff8),  # Tigrex: uEm011 0x712728 (C; the overcome at state class W+0x1c8 = 0, 4U 0x949634)
    # the dromes (uEm016 0x7220d8): 0xfd6ab8 holds types 38 / 52 with 4U pointers (refused, docstring): not filled
    0x0f: (13, 0), 0x10: (14, 0), 0x0e: (16, 0),
    0x15: (17, 0xfd773c), 0x17: (19, 0xfd842c),      # Congalala uEm017 0x72b664, Rajang uEm019 0x736fc4 (C)
    0x41: (20, 0xfd93ec),                            # Kecha Wacha uEm020 0x744984 (C; ends with type 0xfe)
    # Tetsucabra, Zamtrios (uEm022 0x757068, shared by 4U ems 21 / 22 / 92): the plain form (REC_MODE & 3 != 2, C);
    # Zamtrios' ice form (mode 2) runs another (0xfd9d44 for 92), not ported
    0x42: (21, 0xfd9d64), 0x43: (22, 0xfd9d64),
    0x44: (23, 0),  # Najarala uEm023 0x768094: 0xfdb274 opens with type 9 (a 4U pointer, refused): not filled
    0x4c: (25, 0xfdcca4), 0x45: (26, 0xfde1d4),      # Seltas uEm025 0x785b58, Seltas Queen uEm026 0x79463c (C)
    0x46: (27, 0xfdf368), 0x12: (30, 0xfe1d6c),      # Nerscylla uEm027 0x7a6804, Garuga uEm030 0x7c50b4 (C)
    0x03: (36, 0xfe5638),  # Khezu uEm036 0x7fa654: 0x940b50 != 2 (S: its other answer 2 runs 0xfe5610)
    0x04: (38, 0xfe6d10), 0x05: (40, 0xfe6d10),      # Basarios, Gravios uEm038 0x807014 (C)
    0x2b: (42, 0xfe7a94), 0x3f: (44, 0xfe897c),      # Deviljho uEm042 0x813994, Brachydios uEm044 0x8242f4 (C)
    0x3d: (47, 0),  # Lagombi uEm047 0x83f298: 0xfeadfc opens with type 9 (a 4U pointer, refused): not filled
    0x39: (48, 0xfec710), 0x4d: (88, 0xff6044),      # Zinogre uEm048 0x854ad0 (type 55 value 0), Seregios 0x8b0d50 (C)
    0x07: (99, 0xff8708), 0x11: (105, 0xffb454), 0x13: (107, 0xffc9d4),   # Diablos, Cephadrome, Daimyo (C)
    # the ports (variant 1 ids): their 4U em's 10/217 script (C)
    0x105: (41, 0xfe6d10), 0x139: (49, 0xfec710), 0x143: (92, 0xfd9d64),
    0x144: (93, 0),  # Tidal: 0xfdb2a4 opens with type 9 (refused), not filled
    0x14c: (94, 0xfdcca4), 0x145: (95, 0xfde1fc), 0x146: (96, 0xfdf368), 0x107: (101, 0xff97a8),
    # Black Diablos (Diablos variant 2) on uEm099 0x8d324c, Blue Yian Kut-Ku (Kut-Ku variant 1) on uEm007 0x6f4cbc: the
    # 10/217 case takes no em test, the same script as Diablos' / Kut-Ku's (C, disp4u.py with W+0x1c0 = 100 / 8)
    0x207: (100, 0xff8708), 0x108: (8, 0xfd3010),
    # Pink Rathian (Rathian variant 1), Azure Rathalos (Rathalos variant 1) on uEm001 0x6e9118: its 10/217 case
    # (0x6e96d0) takes no em test, Rathian's / Rathalos' script (C, 2026-12-01)
    0x101: (3, 0xfd1de8), 0x102: (4, 0xfd1de8),
    # Berserk Tetsucabra (Tetsucabra variant 1) on uEm022 0x757068: its mode byte W+0x1c9 is read for ems 22 / 92 only,
    # so em 91 takes the plain form, Tetsucabra's script (C, 2026-12-05: disp4u.py 0x757068 0x1c0 0x1cb=217 -> 0xfd9d64
    # for 21 / 22 / 91 / 92)
    0x142: (91, 0xfd9d64),
    # Emerald Congalala (Congalala variant 1) on uEm017 0x72b664: 10/217 and 10/227 resolve to the same scripts for 17 and
    # 18 (C, disp4u.py 0x72b664; the side-session site map)
    0x115: (18, 0xfd773c),
}


def need(path):
    if not os.path.exists(path):
        sys.exit('frenzy4u: %s is missing: run python3 tools/setup.py (the 4U inputs)' % path)


def speed_table(etd, off):
    pairs = []
    while True:
        w, s = struct.unpack_from('<hh', etd, off + 4 * len(pairs))
        if w == -1: return pairs
        pairs.append((w, s))
        if len(pairs) > SPEED_MAX: sys.exit('frenzy4u: speed table at etd+%#x longer than %d pairs' % (off, SPEED_MAX))


def script_c(mem, gu, addr):
    """C text of one overcome script (records first), its name"""
    name, recs, items = 'frz_script_%02x' % gu, [], []
    a = addr - BASE_4U
    while True:
        t, v = struct.unpack_from('<II', mem, a)
        a += 8
        if t in (0, 1):
            m, blend, start, flags, count, last = struct.unpack_from('<IiiIII', mem, v - BASE_4U)
            rec = '%s_r%d' % (name, len(recs))
            recs.append('static const struct frenzy_mrec %s = { 0x%x, %d.0f, %d.0f, 0x%x, %u, %u };'
                        % (rec, m, blend, start, flags, count, last))
            items.append('{ %u, &%s }' % (t, rec))
        else:
            if BASE_4U <= v < BASE_4U + len(mem):
                sys.exit('frenzy4u: script %#x (GU %#x): type %u carries the 4U pointer %#x, GU cannot read it' % (addr, gu, t, v))
            items.append('{ %u, (const void *)%u }' % (t, v))
        if t in (0xfe, 0xff): break
        if len(items) > 32: sys.exit('frenzy4u: script %#x has no end' % addr)
    return recs + ['static const struct frenzy_step %s[] = { %s };' % (name, ', '.join(items))], name


def crystals(mem, em):
    """C initializer of frenzy_species.crystal: em's 4U break group 1 per CRYSTAL_RANKS, GU items"""
    ranks = []
    for r in CRYSTAL_RANKS:
        grp = items4u.breaks_em(mem, em, [(1, 1)], r, lambda k: CRYSTAL_GU[k])
        ents = [(c, n, i) for c, n, i in (grp[0][1] if grp else []) if i]
        if len(ents) > CRYSTAL_N: sys.exit('frenzy4u: 4U em%03d group 1 rank %d: %d entries' % (em, r, len(ents)))
        ranks.append('{ %s }' % ', '.join(['{ %d, %d, %d }' % e for e in ents] + ['{ 255, 0, 0 }']))
    return '{ %s }' % ', '.join(ranks)


def header(stub=False):
    """frenzy_data.h; stub: no species, zero timers (tools/ci_compile.py: CI has no 4U inputs)"""
    if stub:
        return '\n'.join(['/* stub of tools/frenzy4u.py (no 4U inputs): never commit it */', '#pragma once',
                          '#include "frenzy.h"', 'static const struct frenzy_species frenzy_species[1];',
                          '#define FRENZY_SPECIES_N 0', 'static const struct frenzy_timer frenzy_timer_a[4];',
                          'static const struct frenzy_timer frenzy_timer_b[4];',
                          'static const struct frenzy_apex frenzy_apex[1];', '#define FRENZY_APEX_N 0']) + '\n'
    need(MEM_4U)
    need(emdata4u.EM_DATA)
    mem = open(MEM_4U, 'rb').read()
    thr = struct.unpack_from('<%dh' % EM_COUNT, mem, THR - BASE_4U)
    thr_g = struct.unpack_from('<%dh' % EM_COUNT, mem, THR_G - BASE_4U)
    out = ['/* generated by tools/frenzy4u.py from the 4U inputs (module/build.py): never commit it */', '#pragma once',
           '#include "frenzy.h"']
    rows = []
    for gu, (em, script) in sorted(SPECIES.items()):
        etd = emdata4u.load_4u('em%03d' % em).get('etd')
        if not etd: sys.exit('frenzy4u: no etd for 4U em%03d' % em)
        p = emdata4u.hw(etd, 32)
        if not p: sys.exit('frenzy4u: 4U em%03d has no frenzy block (etd word 32)' % em)
        flags, _, tired, stam, hz, rate, t_atk, cap_atk, t_oth, cap_oth = struct.unpack_from('<IfififIfIf', etd, p)
        atk, oth = speed_table(etd, t_atk), speed_table(etd, t_oth)
        sname = '0'
        if script:
            lines, sname = script_c(mem, gu, script)
            out += lines
        tab = lambda t: '{ %s }' % ', '.join('{ %d, %d }' % x for x in t) if t else '{ { 0, 0 } }'
        rows.append('    { 0x%02x, %d, 0x%x, %d, %d, %ff, %ff, %ff, %ff, %d, %d, %d, %d, %s, %s, %s, %s },'
                    % (gu, em, flags, tired, hz, stam, rate, cap_atk, cap_oth, thr[em], thr_g[em], len(atk), len(oth),
                       tab(atk), tab(oth), sname, crystals(mem, em)))
    out += ['static const struct frenzy_species frenzy_species[] = {'] + rows + ['};',
            '#define FRENZY_SPECIES_N %d' % len(rows)]
    rows = []
    for gu, em in sorted(APEX.items()):
        thr, alt = (struct.unpack_from('<H', mem, a + 2 * em - BASE_4U)[0] for a in (APEX_THR, APEX_THR_ALT))
        normal = struct.unpack_from('<h', mem, APEX_NORMAL + 2 * APEX_ORDER.index(em) - BASE_4U)[0]
        rows.append('    { 0x%02x, %d, %d, %d, %d, %s },' % (gu, em, thr, alt, normal, crystals(mem, em)))
    out += ['static const struct frenzy_apex frenzy_apex[] = {'] + rows + ['};', '#define FRENZY_APEX_N %d' % len(rows)]
    for name, a in (('frenzy_timer_a', TIMER_A), ('frenzy_timer_b', TIMER_B)):
        recs = [struct.unpack_from('<HBBHHH', mem, a - BASE_4U + 10 * k) for k in range(4)]
        out.append('static const struct frenzy_timer %s[4] = { %s };' % (name, ', '.join(
            '{ %d, %d, %d, %d, %d }' % (r[0], r[1], r[3], r[4], r[5]) for r in recs)))
    return '\n'.join(out) + '\n'


if __name__ == '__main__':
    sys.stdout.write(header())
