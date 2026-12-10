"""build_berserk_quest.py : Berserk Tetsucabra's 4U quests for MHGU, appended to GU's quest list by the core (module/quest.c
quest_group_append; allocations.toml quests + quest_append). Built as the Desert Seltas' builder (monsters/desert_seltas/tools/
build_seltas_quest.py), plus a 4U intruder list of several monsters and Black Gravios' hunt-all form.

  build_berserk_quest.py [--hp-table N] [--out DIR] [--only ID]

Writes (default DIR = monsters/berserk_tetsucabra/romfs), per quest: the quest arc, loose questData / questLink and the 5 GMDs
(tools/quest4u.py assemble / write).

Its 4U quests (C, all of quest00 / 01.arc that spawn em 91):
  m10803  guild G1, the Sunken Hollow (2): hunt a Berserk Tetsucabra; its intruder list holds a Tetsucabra (80 %, stat block 2) and a
          Rajang (20 %, block 3), both spawn byte +0xF 1; subquest wound its jaw (4U part 2: the text names the jaw, as 4U m00303 /
          m00612 / m10113 of the Tetsucabra, which the Sunken Hollow builder gives GU code 1)
  m10916  guild G2, the Volcanic Hollow (15), "hunt all" (+0xA0 8): it (list 0), then a Rathalos (list 1), then a Gravios (list 2), all
          area 8, one stat block for all three (100 / 36 / 102 / 56); 4U's objective record names the Gravios (the last wave);
          subquest deliver 1 Large Wyvern Tear (4U 826)
  Not ported: m10917 (an Azure Rathalos hunt, it one of three intruders): GU has no Azure Rathalos (tools/gulib/monster-index.csv).
Placement (README: each quest sits where its monster's MH4U rank falls among MHGU's quests of the same species; the user, 2026-11-08:
guild -> hub): the 4U G1 quest -> hub G1 (GU's G1 Tetsucabra hunts q11110 / q11128), the G2 quest -> hub G2 (q11235). 11141 runs on
the Sunken Hollow map (allocations.toml stage_alias, package.toml requires maps/sunken_hollow: GU stage 13 = the alias), 11254 on GU's Volcanic Hollow
(stage 12, 4U's geometry: S, as Black Gravios' and Stygian Zinogre's quests there).

Sources (C unless marked):
  Template (tpl) GU quest of the same board and rank, board 10, class 5: stars, category, start area, flags, money, questPlus, GMD unk
                 word, small-monster rows (+0xA5..+0xA7). 11141: q11107 (GU's G1 hunt on stage 13 with two intruders); 11254: q11235
                 (GU's G2 Tetsucabra quest, a hunt; GU has no G2 hunt-all on a field map, C: its only G2 type-3 quest q11241 is an
                 arena quest, board 6), re-staged 6 -> 12.
  Hunt all       GU objective type 3 "hunt all large monsters", rule 0, target / count 0 (Black Gravios' m10606, q10742); category
                 +0x10 = 5, as every GU type-3 quest (C: 147 of 147). GU's G hunt-alls also hold +0x55 = 1 and +0xB2 = 8 (q11360 /
                 q11361 / q11363) where Black Gravios' HR template q10742 holds 0: not traced, the template's 0 is kept (G).
  Rounds         setEmMain +8 = the rank of (4U list, spawn byte +0xC) (the Desert Seltas' rule): m10916's Rathalos after it, the
                 Gravios after the Rathalos (S: GU's own rounds in hunt-alls, q615 / q1048; a later round appears after the earlier
                 ones are gone). Intruders: round 0 (q11124).
  Intruders      4U +0x30: entries {u32 chance %, spawn record 0x28 B} closed by chance 0xffff + em 0xffffffff; entry i takes stat
                 block 2 + i (C: m10803 blocks 2 / 3, m10917 blocks 2..4). GU: boss slots 2..4, one share byte per slot at +0xD2 /
                 +0xD3 / +0xD4 (S, GU data rule: over all 417 GU quests with +0x16F bit 3 the three bytes sum to 100 and are set
                 exactly on the slots 2..4 that hold a boss; no other quest sets them) = 4U's chances (80 / 20: a sum of 100, so one
                 always comes in 4U, S: 4U lists below 100 exist, m00312 50 %, m10411 30 %). When: +0xCC chance %, +0xCD first
                 minute, +0xCE first check's chance % = 4U's (tools/tour4u.py intrude_4u, C there: 4U [sub + 0x18], +0x80, +0x82;
                 m10803: 30 %, from minute 10 at 10 %, a miss retries 3 minutes later at +10 %), +0xCF..+0xD1 0 (GU's tours,
                 q11124). Until 0.2.0 these were GU q11124's 64 00 64 (100 %, minute 0, 100 %): the Tetsucabra always came at the
                 start (the user's test 2026-11-22: "spawns at once in its area"). +0x16F bit 3 set (C). Board icons: one intruder
                 icon 106 for all of them (C: q11104 / q11107 / q11110 [main, 106]).
  Rows (HP / attack / other) GU's own record of the species at the placement with its restore count, difficulty, size table and
                 stamina; size % from 4U (4U 0 -> 100, G); subtype and aura 0:
                   11141   it = GU's G1 Tetsucabra (q11110 slot 0: 60 / 81 / 84); the Tetsucabra intruder = the same record, HP by
                           its 4U row over its own 4U row here (block 2 over block 0: the Desert Seltas' ratio rule); Rajang = GU's
                           G1 intruder Rajang (q11108 slot 3: 71 / 94 / 86)
                   11254   all three = GU's G2 Tetsucabra record (q11235 slot 2: 56 / 86 / 85): 4U gives the three one stat block,
                           and GU gives Tetsucabra, Rathalos and Gravios one record next to another boss at G3 (C: 59 / 92 / 86 in
                           q11312 / q11308 / q11344); GU has no G2 Rathalos or Gravios (C), their size table / stamina from their own
                           G3 records (q11308 slot 3, q11344 slot 3) (S)
  Partners       Tetsucabra, Rajang, Rathalos and Gravios are GU's own monsters. It is named by its stand-in (allocations.toml
                 standin_id 0x42; in 11141, where a real Tetsucabra is, standin_alt 0x442), swapped to 0x142 at spawn by the core.
  Objectives     11141: hunt it, the real ID. 11254: hunt all (above).
  Subquest       4U 0x204 {em 91, part 2} -> GU type 8 {real ID, code 1} (GU's Tetsucabra code 1 = the jaw: GU's own subquest texts,
                 the Sunken Hollow builder's scan, which gives 4U m00303 / m00612 / m10113's part 2 code 1); 4U 2 {item} -> GU type 5
                 (Large Wyvern Tear, by English name). Sub money (+0x3D reward, +0x49 academy, +0x51 HRP): the template's (11254: q11235's subquest is a delivery
                 too), or a GU quest's of this rank with this kind of subquest (11141: q11109, GU's G1 hunt with a wound subquest and
                 the template's main reward 9300).
  Small monsters 4U's first set (+0x2C) per area as a GU emSetList (esl_4u, the Desert Seltas' format; the value checks of the Sunken
                 Hollow builder, which compared them over all 23051 GU records); species GU lacks are left out, logged.
  Supply box     a GU hub box of the same stars, objective type and map (supp_tpl, else the template's) with its delivery groups
                 (+0x58). 11141: q11107's (G1 stage 13; the Sunken Hollow has no hot / cold area). 11254: GU has no G1 / G2 quest on
                 stage 12 (C): the G3 Volcanic Hollow hunt q11309 (Cool Drinks), whose slots 0..15 equal the template's G2 box (C,
                 asserted: GU's G2 and G3 boxes share them; the drinks and the monster's extras follow).
  Rewards        its own materials (items_berserk.py, appended IDs), the other 4U items as items_berserk OTHER_4U_GU / SUBSTITUTES,
                 else by English name in GU itemData_eng; a 4U item GU lacks is left out, logged. Reward slots 3 / 4 = GU's empty row
                 rem_000000.
  Frenzy         spawn byte +0xF 1 (m10803's intruders): GU has no frenzy (the user: left out), logged per quest.
GU emSetList: 'esl\\0', u32 2, 14 u32 block offsets (block k = area k + 1, 0 = none), a block 'ESD\\0', u32 0x20151214, u16 n, then n
records of 0x24 B {u16 em, u8 count, 0xcd, u8 link, u8 area, u8 a, u8 b, 0, 0, 0xcd, 0xcd, f32 x, y, z, u32 0, u16 angle, u16 0, u32 0}.
4U record (0x28 B, lists per area closed by em 0xffffffff): u32 em, u32 count, u8 link, u8 area, u8 a, u8 b, f32 x, y, z @0x10, u16 angle
@0x20. Fields 1:1; 4U count 255 -> GU 99.
"""
import argparse, csv, os, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MON = os.path.dirname(HERE)                         # monsters/berserk_tetsucabra
ROOT = os.path.dirname(os.path.dirname(MON))
sys.path.insert(0, os.path.join(ROOT, 'tools'))     # core converters + paths.py
import paths                        # noqa: E402
sys.path.insert(0, paths.GU_PY)
import alloc, arcpack, gear4u, gmd, quest4u   # noqa: E402
sys.path.insert(0, HERE)
import items_berserk                # noqa: E402
from items4u import EXE, EXE_BASE, msg4u, text_4u   # noqa: E402
from quest4u import (arc_files, text4u, ref, T_SET, T_ESL, T_REM, T_SUPP, T_PLUS,  # noqa: E402
                     REWARD_ROWS_4U, SUB_ROW_4U, STATS_4U, NANDO_4U)
from romfs import RomFS             # noqa: E402
from tour4u import intrude_4u       # noqa: E402  4U's intruder timing (the tours' reader)

BT = alloc.monster('berserk_tetsucabra')
ALT, ALT_QUEST = BT['standin_alt']  # 0x442 names it in 11141 (a real Tetsucabra is in it)
EM_4U = 91
Q4U_DIR = os.path.join(ROOT, 'dump/romfs/loc/data')
STAGE_GU = {2: BT['stage_alias'][0], 15: 12}   # 4U Sunken Hollow -> its alias (13, maps/sunken_hollow), Volcanic Hollow -> 12
# 4U em -> (GU ID the boss record names, GU ID at spawn): its stand-in, swapped by the core
GU_OF = {EM_4U: (BT['standin_id'], BT['em_id']), 21: (0x42, 0x42), 19: (0x17, 0x17), 2: (0x2, 0x2), 40: (0x5, 0x5)}
NAME_4U = {EM_4U: 'Berserk Tetsucabra', 21: 'Tetsucabra', 19: 'Rajang', 2: 'Rathalos', 40: 'Gravios'}   # asserted: emName
ICON = alloc.board_byte(BT['ui_icon'])   # its cell (module/icons.c)
ICON_GU = {0x42: 303, 0x17: 640, 0x2: 512, 0x5: 906}   # GU quests whose first boss is that monster: its board icon (C)
SMALL_CHECK = {68: (0x101a, 307), 73: (0x102d, 313)}   # 4U Bnahabra / Konchu -> GU, a GU quest slaying it (C)
INTRUDER_ICON = 106                 # GU's board icon of intruders (C: q11104 / q11107 / q11110 [main, 106])
INTRUDER_DONOR = 11124              # GU's G1 hunt with one intruder (asserted: slot 2, its rank, +0xCF..+0xD1 0)
INTRUDER_SLOTS = (2, 3, 4)          # GU boss slots of intruders, share bytes +0xD2.. (docstring: Intruders)
INTRUDER_FLAG = 0x8                 # questData +0x16F bit 3: set exactly with an intruder (C)
URGENT = 0x1                        # questData +0x16F bit 0 = an urgent (key) quest (Monoblos' builder)
HUNT_ALL_CAT = 5                    # questData +0x10 of every GU type-3 quest (C)
REM_EMPTY = struct.pack('<fI', 1.0, 1) + bytes(176)     # GU's rem_000000 (184 B, no group; C: q10706)
# Quests: k = index in allocations.toml quests; num = 4U quest; tpl = GU template (tpl_stage: its stage when re-staged); supp_tpl = the
# GU hub quest whose box replaces the template's (supp_stars: of other stars, the reason); rows = per boss in spawn order, the
# intruders after them: (GU quest, GU ID[, nth record of it]) whose record gives rows / restore / difficulty / size table / stamina;
# species = per boss: (GU quest, GU ID) whose record gives the size table and stamina instead; ratio = per boss index: its 4U HP row is
# scaled against that 4U stat block of this quest; sub = ('break', 4U em, 4U part, GU code) | ('deliver', 4U item); sub_money = the
# GU quest whose sub money fields are taken; hunt_all = 4U's "hunt all" (+0xA0 8) as GU type 3
QUESTS = [
    dict(k=0, num=10803, tpl=11107, rows=[(11110, 0x42), (11110, 0x42), (11108, 0x17)], ratio={1: 0},
         sub=('break', EM_4U, 2, 1), sub_money=11109),
    dict(k=1, num=10916, tpl=11235, tpl_stage=6, supp_tpl=11309, supp_stars='GU has no G1 / G2 quest on stage 12',
         rows=[(11235, 0x42), (11235, 0x42), (11235, 0x42)], species=[None, (11308, 0x2), (11344, 0x5)], hunt_all=True,
         sub=('deliver', 826)),
]
_SETS = {}           # setEmMain name -> data over every quest built: one content per name, as GU's
# 4U quests of other packages with it (allocations.toml guest_in; nothing is built here, the owners' files stay as shipped):
# 11142 = Purple Gypceros' m10812 (G1), whose builder left its intruder entry out (30 %): the core adds it while it is installed
# (allocations.toml guest_add, module/quest.c port_guest_add), 4U's state +0xF 1 (module/frenzy.c). GU has no G1 Tetsucabra
# intruder (C, 2026-12-05: GU's Tetsucabra intruder records are village 3 / 7 / 8 / 9 / 10, hub 1 / 5 and G2 / G3), so its rows
# are those of its GU intruder row group at G1: q11128 slot 3 = Gypceros in GU's own G1 Tetsucabra hunt (51 / 81 / 84, the same
# as Daimyo's q11116 and Cephadrome's q11120; Tetsucabra and Gypceros share the group at village 7, Purple Gypceros' builder).
# 11397 = Azure Rathalos' m10917, whose builder names it by its stand-in Tetsucabra 0x42 (checked there, gu_of).
GUEST_ADD = [(11142, 'purple_gypceros', 10812, (11128, 3, 0x9))]
GUEST_OTHER = [11397]


def guest_checks(R):
    """its places in other packages' quests (GUEST_ADD): asserted, nothing written"""
    for qid, owner, num, ref_ in GUEST_ADD:
        arc = os.path.join(ROOT, 'monsters', owner, 'romfs', 'nativeNX', 'loc', 'arc', 'quest', 'q%07d.arc' % qid)
        quest4u.guest_add_check(R, 'berserk_tetsucabra', arc, qid, quest_4u(num), EM_4U, ref_)
    assert sorted([q for q, *_ in GUEST_ADD] + GUEST_OTHER) == sorted(BT.get('guest_in', [])), (
        'allocations.toml guest_in', BT.get('guest_in'))


def quest_4u(num):
    """a 4U quest by number (loc/data/quest00.arc / quest01.arc)"""
    for arc in ('quest00.arc', 'quest01.arc'):
        f = arc_files(open(os.path.join(Q4U_DIR, arc), 'rb').read())
        if 'loc\\quest\\m%05d' % num in f:
            q = f['loc\\quest\\m%05d' % num][1]
            assert q[4:8] == b'v005' and struct.unpack_from('<H', q, 0xC0)[0] == num, num
            return q
    raise KeyError('4U quest m%05d' % num)


def spawns_4u(q):
    """4U boss spawns of every list of the table at +0x28 (u32 list pointers, up to 4; the "hunt all" quests put later waves in list
    1, 2), records 0x28 B closed by em 0xffffffff: [(em, count, area, (x, y, z, rot), list, +0xC, +0xF)]"""
    tbl = struct.unpack_from('<I', q, 0x28)[0]
    out = []
    for li in range(4):
        rec = struct.unpack_from('<I', q, tbl + 4 * li)[0]
        if not rec or rec + 4 > len(q): continue
        while struct.unpack_from('<I', q, rec)[0] != 0xFFFFFFFF:
            em, count = struct.unpack_from('<II', q, rec)
            out.append((em, count, q[rec + 9], struct.unpack_from('<4f', q, rec + 0x10), li, q[rec + 0xC], q[rec + 0xF]))
            rec += 0x28
    return out


def rounds(sp):
    """GU mRoundNo per spawn (setEmMain +8): the rank of (list, +0xC) (docstring: Rounds)"""
    order = sorted({(s[4], s[5]) for s in sp})
    return [order.index((s[4], s[5])) for s in sp]


def intruders_4u(q):
    """the 4U intruder list (+0x30): [(chance %, 4U em, area, (x, y, z, rot), +0xF)], [] when there is none (no list, the end mark
    first or chance 0). Entries {u32 chance, spawn record 0x28 B} closed by chance 0xffff + em 0xffffffff (C: m10803 two, m10917
    three, m10805 one)"""
    o = struct.unpack_from('<I', q, 0x30)[0]
    out = []
    while o:
        chance, em = struct.unpack_from('<II', q, o)
        if (chance, em) == (0xFFFF, 0xFFFFFFFF): break
        assert chance < 0xFFFF and em != 0xFFFFFFFF, ('4U intruder list without its end mark', hex(o))
        if chance:
            r = o + 4
            out.append((chance, em, q[r + 9], struct.unpack_from('<4f', q, r + 0x10), q[r + 0xF]))
        o += 4 + 0x28
    return out


def stats_block(q, i):
    """4U boss stat block i (+0x34 + 8 i): (size %, HP row, attack row, other row); the spawns in order, intruder i's is block 2 + i
    (C: m10803 / m10917)"""
    o = STATS_4U + 8 * i
    return (struct.unpack_from('<H', q, o)[0],) + tuple(q[o + 3:o + 6])


def objectives_4u(q):
    """4U main objectives (+0xCB count, {u32 type, u16 target, u16 count} at +0xCC / +0xD4; 1 = hunt) and the subquest record at
    +0xDC (0x204 = wound {em, part}, 2 = deliver {item, count})"""
    n = q[0xCB]
    return [struct.unpack_from('<IHH', q, 0xCC + 8 * i) for i in range(n)], struct.unpack_from('<IHH', q, 0xDC)


def quest_arc(R, qid):
    return arc_files(R.read('/nativeNX/loc/arc/quest/q%07d.arc' % qid))


def quest_data(R, qid):
    return quest_arc(R, qid)['loc\\quest\\questData\\questData_%07d' % qid][1]


def boss_records(qd):
    return [struct.unpack_from('<HBBBBBBBHBB', qd, 0x64 + 13 * k) for k in range(5)]


def gu_record(R, qid, gid, nth=0):
    """the nth boss record of GU ID gid in GU quest qid"""
    recs = [r for r in boss_records(quest_data(R, qid)) if r[0] == gid]
    assert len(recs) > nth, (qid, hex(gid))
    return recs[nth]


def link_names(f, qid):
    tl = f['loc\\quest\\questLink\\questLink_%07d' % qid][1]
    return tl, [tl[8 + 20 * i + 4:8 + 20 * (i + 1)].split(b'\0')[0].decode() for i in range(15)]


def box_of(R, qid):
    """(supp bytes, questData +0x58..+0x60 delivery groups) of a GU quest"""
    f = quest_arc(R, qid)
    return f['quest\\supp\\' + link_names(f, qid)[1][13]][1], f['loc\\quest\\questData\\questData_%07d' % qid][1][0x58:0x60]


def gu_names(R):
    """{GU English item name: [ids]} (GU id = itemData_eng index / 2)"""
    gu = gmd.gmd_strings(gear4u.gu_arc(R.read('/nativeNX/eng/arc/resident_eng.arc'))['eng\\table\\itemData_eng'])
    out = {}
    for i in range(0, len(gu), 2):
        out.setdefault(gu[i], []).append(i // 2)
    return out


def gu_items(names):
    """gu_item(4U id) -> GU id: its materials (appended IDs) and items_berserk's OTHER_4U_GU / SUBSTITUTES, else by English name (the
    first id of the name), None when GU has no such item"""
    names4 = text_4u('eng')[0]
    by_name = {n: ids[0] for n, ids in names.items()}
    ours = {k: BT['items'][0] + i for i, k in enumerate(items_berserk.ITEMS)}
    ours.update(items_berserk.OTHER_4U_GU)
    ours.update(items_berserk.SUBSTITUTES)

    def gu_item(k):
        if k in ours: return ours[k]
        n = names4[k]
        if n in by_name: return by_name[n]
        print('reward: 4U %d %s has no GU item (left out)' % (k, n))
        return None
    return gu_item


def small_gu():
    """{4U small monster em: GU ID} by English name: 4U emName = GU's monster list (tools/gulib/monster-index.csv, registry index =
    list index - 1), GU ID from the registry pairs; checked against GU quests slaying Bnahabra / Konchu"""
    img = open(paths.GU_MAIN, 'rb').read()
    pairs = {i: e for e, i in (struct.unpack_from('<II', img, alloc.GU_PAIRS + 8 * k) for k in range(alloc.GU_COUNT))}
    gu = {}
    for row in csv.reader(open(os.path.join(paths.GU_PY, 'monster-index.csv'), encoding='utf-8')):
        if row and row[0].isdigit() and row[2] == 'small': gu[row[1]] = pairs[int(row[0]) - 1]
    n4 = msg4u('eng')['emName']
    zmap = {e: gu[n] for e, n in enumerate(n4) if n in gu}
    for e, (gid, _) in SMALL_CHECK.items():
        assert zmap.get(e) == gid, (e, hex(zmap.get(e, 0)), hex(gid))
    return zmap


def esl_4u(q4, zmap):
    """GU emSetList from the 4U quest's first small-monster set (+0x2C; docstring: GU emSetList) -> (bytes, records, the 4U species
    left out)"""
    tbl = struct.unpack_from('<I', q4, struct.unpack_from('<I', q4, 0x2C)[0])[0]
    names4 = msg4u('eng')['emName']
    blocks, out, i = {}, [], 0
    while tbl and struct.unpack_from('<I', q4, tbl + 4 * i)[0]:
        rec = struct.unpack_from('<I', q4, tbl + 4 * i)[0]
        while struct.unpack_from('<I', q4, rec)[0] != 0xFFFFFFFF:
            em, n = struct.unpack_from('<II', q4, rec)
            link, area, a, b = q4[rec + 8:rec + 12]
            pos = struct.unpack_from('<3f', q4, rec + 0x10)
            ang = struct.unpack_from('<H', q4, rec + 0x20)[0]
            if em in zmap:
                assert 1 <= area <= 14 and (n == 255 or n <= 16), (em, area, n)
                blocks.setdefault(area, []).append((zmap[em], 99 if n == 255 else n, link, a, b, pos, ang))
            else:
                out.append(names4[em])
            rec += 0x28
        i += 1
    head, body = bytearray(b'esl\0' + struct.pack('<I', 2) + bytes(56)), bytearray()
    for area in sorted(blocks):
        struct.pack_into('<I', head, 8 + 4 * (area - 1), 64 + len(body))
        body += b'ESD\0' + struct.pack('<IH', 0x20151214, len(blocks[area]))
        for em, n, link, a, b, pos, ang in blocks[area]:
            body += struct.pack('<HBBBBBBBBBB3fIHHI', em, n, 0xcd, link, area, a, b, 0, 0, 0xcd, 0xcd, *pos, 0, ang, 0, 0)
    return bytes(head + body), sum(len(v) for v in blocks.values()), sorted(set(out))


def nando_gu(R):
    gu = {p: d for p, t, d in arcpack.read(R.read('/nativeNX/loc/arc/resident.arc'))[1]}['enemy\\resident\\em_nando_tbl']
    return [struct.unpack_from('<8f', gu, 16 + 32 * k) for k in range((len(gu) - 16) // 32)]


def hp_4u(exe, row):
    return struct.unpack_from('<8f', exe, NANDO_4U - EXE_BASE + 32 * row)[0]


def hp_row(rows, base_row, r):
    """GU em_nando_tbl row whose HP column is nearest base * r and not below it (Shrouded Nerscylla's double hunt rule)"""
    target = rows[base_row][0] * r
    return min((abs(rows[k][0] - target), k) for k in range(len(rows)) if rows[k][0] >= target - 1e-3)[1]


def set_name(stage, gid, k, slot):
    """setEmMain names, one content per name (asserted over the quests built): b_mSSemNNN_VV with VV = 70 + 5 k + slot. GU's own
    names stay below 60 (C); in use on these stages and ems (C, 2026-11-10, every package of the 1.9.0 test set): the Sunken Hollow's
    m13 em066 90..93, Black Gravios' m12 em005 60..65 / 73 / 80 and m13 em005 62 / 66 / 67"""
    assert k < 2 and slot < 5, (k, slot)
    return 'b_m%02dem%03d_%02d' % (stage, gid & 0xff, 70 + 5 * k + slot)


def gu_icon(R, gid):
    """GU's board icon of monster gid: the icon of a GU quest whose first boss it is (ICON_GU)"""
    d = quest_data(R, ICON_GU[gid])
    assert struct.unpack_from('<H', d, 0x64)[0] == gid and d[0xD6], (hex(gid), 'icon quest', ICON_GU[gid])
    return d[0xD6]


def build(R, exe, nando, gu_item, names, zmap, out, spec, hp_table=None):
    k, num, tpl_id = spec['k'], spec['num'], spec['tpl']
    qid = BT['quests'][k]
    sid, m4 = '%07d' % qid, 'm%05d' % num
    q4 = quest_4u(num)
    sp = spawns_4u(q4)
    bosses = [dict(em=s[0], count=s[1], area=s[2], pos=s[3], round=r, frenzy=s[6], block=i, slot=i, share=0)
              for i, (s, r) in enumerate(zip(sp, rounds(sp)))]
    intr = intruders_4u(q4)
    if intr:
        assert len(bosses) < INTRUDER_SLOTS[0] and len(intr) <= len(INTRUDER_SLOTS), (m4, 'bosses / intruders past GU\'s slots')
        assert sum(c for c, *_ in intr) == 100, (m4, '4U intruder chances do not sum to 100: GU\'s always-bytes do not fit', intr)
        for i, (chance, em, area, pos, fr) in enumerate(intr):
            bosses.append(dict(em=em, count=1, area=area, pos=pos, round=0, frenzy=fr, block=INTRUDER_SLOTS[0] + i,
                               slot=INTRUDER_SLOTS[i], share=chance))
    assert all(b['em'] in GU_OF for b in bosses) and len(bosses) == len(spec['rows']), (m4, [b['em'] for b in bosses])
    for b in bosses:
        assert msg4u('eng')['emName'][b['em']] == NAME_4U[b['em']], (m4, b['em'])
        assert b['count'] == 1, (m4, b)
    stage = STAGE_GU[q4[0xC4]]
    tpl = quest_arc(R, tpl_id)
    objs, sub4 = objectives_4u(q4)

    # --- questData: the template's (rank, board, start area, flags, money), then 4U's values
    qd = bytearray(tpl['loc\\quest\\questData\\questData_%07d' % tpl_id][1])
    assert len(qd) == quest4u.QD_SIZE and qd[0x14] == spec.get('tpl_stage', stage), (tpl_id, 'not on the stage')
    assert qd[0x11] == 10 and qd[0x13] == 5 and tpl_id >= 10000, (tpl_id, 'board / rank / board family')
    assert not struct.unpack_from('<H', qd, 0x16F)[0] & URGENT, (tpl_id, 'template is an urgent quest')
    assert not any(qd[0xAD:0xCC]), (tpl_id, 'template with more spawn settings than the +0xA8 condition')
    qd[0x14] = stage
    struct.pack_into('<I', qd, 0x0C, qid)
    qd[0x16] = struct.unpack_from('<I', q4, 0xB4)[0]       # minutes (4U)
    qd[0xA8:0xAD] = bytes(5)                                # GU's spawn condition (4U's lists hold none)
    qd[0x1F:0x29] = bytes(10)
    if spec.get('hunt_all'):                                # 4U "hunt all" (+0xA0 8) names the last wave's boss
        assert q4[0xA0] == 8 and len(objs) == 1 and objs[0][0] == 1 and objs[0][1] == bosses[-1]['em'], (m4, objs)
        kind = 'hunt all'
        qd[0x1D], qd[0x1F] = 0, 3
        qd[0x10] = HUNT_ALL_CAT
    else:
        assert all(t == 1 for t, _, _ in objs) and 1 <= len(objs) <= 2, (m4, objs)
        kind = 'hunt'
        qd[0x1D] = len(objs) - 1                            # two targets: rule 1, both
        for i, (t, e, n) in enumerate(objs):
            struct.pack_into('<BHH', qd, 0x1F + 5 * i, 1, GU_OF[e][1], n)
    # subquest
    sub = spec.get('sub')
    if not sub:
        assert not sub4[0], (m4, 'a 4U subquest without a spec', sub4)
        qd[0x29:0x2E] = bytes(5)
        for o in (0x3D, 0x49, 0x51):                        # sub reward, sub academy points, sub HRP
            struct.pack_into('<I', qd, o, 0)
    elif sub[0] == 'break':
        assert sub4 == (0x204, sub[1], sub[2]), (m4, 'the 4U subquest is not this wound', sub4)
        struct.pack_into('<BHH', qd, 0x29, 8, GU_OF[sub[1]][1], sub[3])
    else:
        assert sub[0] == 'deliver' and sub4[0] == 2 and sub4[1] == sub[1], (m4, 'the 4U subquest is not this delivery', sub4)
        item = gu_item(sub[1])
        assert item is not None, (m4, '4U item %d has no GU item' % sub[1])
        struct.pack_into('<BHH', qd, 0x29, 5, item, sub4[2])
    if spec.get('sub_money'):              # the sub money of a GU quest of this rank with this kind of subquest
        mq = quest_data(R, spec['sub_money'])
        assert (mq[0x12], mq[0x13], mq[0x29]) == (qd[0x12], qd[0x13], qd[0x29]), ('sub_money of another rank / kind', mq[0x29])
        for o in (0x3D, 0x49, 0x51):
            qd[o:o + 4] = mq[o:o + 4]
    elif sub:
        assert tpl['loc\\quest\\questData\\questData_%07d' % tpl_id][1][0x29] == qd[0x29], (m4, 'template sub money of another kind')
    # a GU hub box (4 players) with its delivery groups
    st_id = spec.get('supp_tpl', tpl_id)
    supp, groups = box_of(R, st_id)
    sq = quest_data(R, st_id)
    assert sq[0x13] == qd[0x13] and sq[0x14] == stage and sq[0x1F] == (1 if kind == 'hunt all' else qd[0x1F]), (
        'supp_tpl of another rank / map / objective type', st_id)
    if sq[0x12] != qd[0x12]:
        assert spec.get('supp_stars'), ('supp_tpl of other stars', st_id)
        tbox = box_of(R, tpl_id)[0]
        assert supp[:8 + 4 * 16] == tbox[:8 + 4 * 16], ('supp_tpl: slots 0..15 differ from the template\'s box', st_id)
    qd[0x58:0x60] = groups
    box = 'GU q%d%s' % (st_id, ' (%s)' % spec['supp_stars'] if sq[0x12] != qd[0x12] else '')

    # --- boss records: GU's own record of the species (rows, restore, difficulty, size table, stamina), 4U's size
    recs, info = [bytes(13)] * 5, []
    for i, b in enumerate(bosses):
        named = ALT if (b['em'] == EM_4U and qid == ALT_QUEST) else GU_OF[b['em']][0]
        row = spec['rows'][i]
        base = gu_record(R, row[0], row[1], row[2] if len(row) > 2 else 0)
        assert base[1] == 0 and base[2] == 0 and base[3] == 1, (row, 'GU base record with a subtype / aura / restore')
        sz_tbl, stamina, src = base[9], base[10], 'q%d' % row[0]
        sp_rec = (spec.get('species') or [None] * len(bosses))[i]
        if sp_rec:
            s = gu_record(R, *sp_rec)
            sz_tbl, stamina, src = s[9], s[10], 'q%d, size table / stamina q%d' % (row[0], sp_rec[0])
        hp, note = base[4], ''
        if i in spec.get('ratio', {}):
            ri = spec['ratio'][i]
            r = hp_4u(exe, stats_block(q4, b['block'])[1]) / hp_4u(exe, stats_block(q4, ri)[1])
            hp = hp_row(nando, base[4], r)
            note = ' (HP row %d x %.3f: 4U block %d over block %d)' % (base[4], r, b['block'], ri)
        if hp_table is not None and b['em'] == EM_4U: hp = hp_table
        size = stats_block(q4, b['block'])[0] or 100
        recs[b['slot']] = struct.pack('<HBBBBBBBHBB', named, 0, 0, base[3], hp, base[5], base[6], base[7], size, sz_tbl, stamina)
        info.append('slot %d %#x %d/%d/%d size %d round %d%s%s [%s]' % (
            b['slot'], named, hp, base[5], base[6], size, b['round'], ', intruder %d %%' % b['share'] if b['share'] else '',
            note, src))
    qd[0x64:0x64 + 65] = b''.join(recs)
    flags = struct.unpack_from('<H', qd, 0x16F)[0]
    if intr:
        dq = quest_data(R, INTRUDER_DONOR)
        drec = boss_records(dq)
        assert [s for s in range(5) if drec[s][0]] == [0, 2] and struct.unpack_from('<H', dq, 0x16F)[0] & INTRUDER_FLAG
        assert (dq[0x12], dq[0x13], dq[0xCC], dq[0xD2]) == (11, qd[0x13], 100, 100), ('intruder donor', INTRUDER_DONOR)
        assert dq[0xCF:0xD2] == bytes(3), ('intruder donor', INTRUDER_DONOR, dq[0xCC:0xD2].hex())
        qd[0xCC:0xD2] = bytes(intrude_4u(q4)) + bytes(3)          # 4U's chance, first minute, first check's chance
        qd[0xD2:0xD5] = bytes(next((b['share'] for b in bosses if b['slot'] == s and b['share']), 0) for s in INTRUDER_SLOTS)
        flags |= INTRUDER_FLAG
    else:
        qd[0xCC:0xD5] = bytes(9)
        flags &= ~INTRUDER_FLAG
    struct.pack_into('<H', qd, 0x16F, flags)
    icons = []
    for b in bosses:
        if b['share']:
            if INTRUDER_ICON not in icons: icons.append(INTRUDER_ICON)
        else:
            icons.append(ICON if b['em'] == EM_4U else gu_icon(R, GU_OF[b['em']][1]))
    qd[0xD6:0xDB] = bytes((icons + [0] * 5)[:5])
    for i, lang in enumerate(quest4u.QLANGS):
        qd[0xDF + 20 * i:0xDF + 20 * (i + 1)] = ref(quest4u.T_GMD, '%s_%s' % (sid, lang))

    # --- questLink + resources: 15 refs = 5 setEmMain, 3 emSetList, 5 rem (A, B, slot 3, slot 4, subquest), supp, questPlus
    tlink, tnames = link_names(tpl, tpl_id)
    assert tnames[0] != 'b_m00em000_00', tpl_id
    base_set = tpl['quest\\boss\\setEmMain\\' + tnames[0]][1]
    res, setrefs = [], ['b_m00em000_00'] * 5
    for b in bosses:                       # the template's first setEmMain (GU's records differ only in round / area / rotation /
        se = bytearray(base_set)           # position), 4U's area and floats, the round
        x, y, z, rot = b['pos']
        struct.pack_into('<I', se, 8, b['round'])
        struct.pack_into('<I4f', se, 0x0C, b['area'], rot, x, y, z)
        named = ALT if (b['em'] == EM_4U and qid == ALT_QUEST) else GU_OF[b['em']][0]
        n = set_name(stage, named, k, b['slot'])
        assert _SETS.setdefault(n, bytes(se)) == bytes(se), ('setEmMain %s differs between quests' % n)
        res.append(('quest\\boss\\setEmMain\\' + n, T_SET, bytes(se)))
        setrefs[b['slot']] = n
    res.append(('quest\\boss\\setEmMain\\b_m00em000_00', T_SET, tpl['quest\\boss\\setEmMain\\b_m00em000_00'][1]))
    # small monsters: 4U's first set
    esl_data, nzak, zak_out = esl_4u(q4, zmap)
    esl = ['z_m%02dd_%d' % (stage, qid), 'z_m00d_000', 'z_m00d_000']
    res.append(('quest\\zako\\emSetList\\' + esl[0], T_ESL, esl_data))
    res.append(('quest\\zako\\emSetList\\z_m00d_000', T_ESL, tpl['quest\\zako\\emSetList\\z_m00d_000'][1]))
    # rewards: rows A / B from 4U, the subquest row from 4U (row A's file when equal), slots 3 / 4 GU's empty row
    ptr = lambda o: struct.unpack_from('<I', q4, o)[0]
    rows = {'rem_%sa' % m4: REWARD_ROWS_4U[0], 'rem_%sb' % m4: REWARD_ROWS_4U[1]}
    sub_name = 'rem_%sa' % m4
    if ptr(SUB_ROW_4U) and ptr(SUB_ROW_4U) != ptr(REWARD_ROWS_4U[0]):
        sub_name = 'rem_%ss' % m4
        rows[sub_name] = SUB_ROW_4U
    rems = {name: quest4u.rem_4u(q4, row, gu_item) for name, row in rows.items()}
    assert not set(rems) & set(tnames), 'reward row names taken by the template'
    rems['rem_000000'] = REM_EMPTY
    assert tpl.get('quest\\rem\\rem_000000', (0, REM_EMPTY))[1] == REM_EMPTY, "GU's rem_000000 is not the empty row"
    rem = ['rem_%sa' % m4, 'rem_%sb' % m4, 'rem_000000', 'rem_000000', sub_name]
    for r in sorted(set(rem)):
        res.append(('quest\\rem\\' + r, T_REM, rems[r]))
    res.append(('quest\\supp\\supp_' + sid, T_SUPP, supp))
    plus = tnames[14]
    res.append(('quest\\plus\\questPlus_' + plus, T_PLUS, tpl['quest\\plus\\questPlus_' + plus][1]))
    link = tlink[:8] + b''.join(ref(T_SET, n) for n in setrefs) + b''.join(ref(T_ESL, n) for n in esl)
    link += b''.join(ref(T_REM, r) for r in rem) + ref(T_SUPP, 'supp_' + sid) + ref(T_PLUS, plus)
    assert len(link) == 308

    # --- text (4U, 5 languages) + arc layout + files (tools/quest4u.py)
    t4 = text4u(q4)
    gmds = quest4u.quest_gmds(tpl, tpl_id, sid, t4)
    qd = bytes(qd)
    quest4u.write(out, quest4u.assemble(res, link, gmds, qd, sid))
    frenzy = [hex(GU_OF[b['em']][1]) for b in bosses if b['frenzy']]
    print('quest %d = 4U %s (tpl q%d): star %d class %d cat %d stage %d, %d min, %s %s rule %d, sub %s (money %d / %d / %d); bosses %s; '
          'spawns %s; icons %s; box %s; small monsters %d%s%s%s; "%s"' % (
              qid, m4, tpl_id, qd[0x12], qd[0x13], qd[0x10], stage, qd[0x16], kind, qd[0x1F:0x29].hex(' '), qd[0x1D],
              qd[0x29:0x2E].hex(' '), *(struct.unpack_from('<I', qd, o)[0] for o in (0x3D, 0x49, 0x51)), info,
              [(b['slot'], b['area']) for b in bosses], list(qd[0xD6:0xDB]), box, nzak,
              ' (left out: %s)' % ', '.join(zak_out) if zak_out else '',
              '; intruders +0xCC %s (4U\'s chance %d %%, from minute %d at %d %%, 4U\'s shares)' % (
                  qd[0xCC:0xD5].hex(' '), qd[0xCC], qd[0xCD], qd[0xCE]) if intr else '',
              '; 4U frenzy of %s DROPPED (deviation)' % ', '.join(frenzy) if frenzy else '', t4['eng'][0]))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--hp-table', type=int, help='boss vital (HP) table byte instead of the computed one (shorter tests)')
    ap.add_argument('--out', default=os.path.join(MON, 'romfs'))
    ap.add_argument('--only', type=int, help='build only this GU quest ID')
    a = ap.parse_args()
    R = RomFS(paths.GU_ROMFS)
    exe = open(EXE, 'rb').read()
    names = gu_names(R)
    gu_item = gu_items(names)
    zmap = small_gu()
    for e, (gid, q) in SMALL_CHECK.items():
        d = quest_data(R, q)
        assert gid in (struct.unpack_from('<H', d, 0x20)[0], struct.unpack_from('<H', d, 0x2A)[0]), (e, q)
    nando = nando_gu(R)
    for spec in QUESTS:
        if a.only in (None, BT['quests'][spec['k']]):
            build(R, exe, nando, gu_item, names, zmap, a.out, spec, a.hp_table)
    guest_checks(R)


if __name__ == '__main__':
    main()
