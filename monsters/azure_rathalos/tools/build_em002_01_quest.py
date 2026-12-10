"""build_em002_01_quest.py : Azure Rathalos' 4U quests for MHGU (two caravan quests for the village, seven guild quests
for the hub), appended to GU's quest list by the core (module/quest.c quest_group_append; allocations.toml quests +
quest_append). Builder rules: Pink Rathian's (monsters/pink_rathian/tools/build_em001_01_quest.py, whose readers and
record choices this repeats; the Desert Seltas' readers, monsters/desert_seltas/tools/build_seltas_quest.py), the
capture / delivery subquests as Stygian Zinogre's, the frenzy subquest as the frenzy package's (tools/quest4u.py
SUBQ_FRENZY), the board icons by quest4u.board_icons.

  build_em002_01_quest.py [--hp-table N] [--out DIR] [--only ID]

Writes (default DIR = monsters/azure_rathalos/romfs), per quest: the quest arc, loose questData / questLink and the 7
GMDs (tools/quest4u.py assemble / write); and gen/QGAT-quest.sec (the village quests' gate).

Quests (C, every 4U quest of quest00 / 01.arc with em 4 among its spawns, intruders or objectives: the phase-1 study,
rechecked 2026-12-01 over all 508 quests: 13): caravan -> village, guild -> hub (the project's rule,
2026-11-08), no Arena or event quests:
  1069   m00904 caravan 9 "An Omen in the Skies", Volcanic Hollow: hunt an Azure Rathalos (area 8); a Seregios in round
         1 (area 8, no target: it comes only after the round-0 boss is gone, so a cleared hunt ends first, as 4U's
         data); subquest deliver 1 Large Wyvern Tear
  1070   m00912 caravan 9, the same title: hunt an Azure Rathalos; intruder Seregios 100, 100 % from minute 5, the first
         check 30 %; subquest deliver 1 Large Wyvern Tear
  10796  m10602 guild 6 "Bring Down the Sky King", Heaven's Mount: hunt (area 8); intruders Seltas 70, Deviljho 25,
         Savage Deviljho 5, 30 % from minute 5, the first check 10 %; subquest wound his wing
  10797  m10609 guild 6 "Advanced: Heaven and Earth", Heaven's Mount: hunt him (area 8) and a Pink Rathian (area 6),
         both at the start; subquest deliver 1 Large Wyvern Tear. Pink Rathian = guest_in of her package (Rathian 0x1
         stand-in, GU's Rathian when absent); objective GU's hunt-all (Pink's 10553 rule)
  10798  m10613 guild 6 "Advanced: Pair of Kings", Volcanic Hollow: hunt a Rathalos (area 8) and him (area 6, round 1);
         both +0xF 2 (frenzy state 2); subquest sever his tail. He is named by Dreadking Rathalos 0x402 there
         (allocations.toml standin_alt)
  10799  m10617 guild 6 "Advanced: Azure Alert", Volcanic Hollow: capture him (area 8, +0xF 2); intruders Iodrome 55,
         Deviljho 40, Savage Deviljho 5, 30 % from minute 5, 10 %; subquest wound his wing
  11396  m10905 G2 "The Azure King and the Tyrant", Heaven's Mount: hunt him (area 8) and a Tigrex (area 5), both at the
         start; subquest deliver 1 Large Wyvern Tear
  11397  m10917 G2 "Azure Arrival", Volcanic Hollow: hunt him (area 8); intruders Berserk Tetsucabra 50 (+0xF 1),
         Gravios 30, Rajang 20 (+0xF 1), 30 % from minute 10, 10 %; subquest wound his head
  11398  m11012 G3 "Advanced: Lab Partners", Volcanic Hollow: hunt a Brachydios (area 2) and him (area 8), both +0xF 1;
         subquest suppress the Brachydios' frenzy once
  Not built here: m10607 (Stygian Zinogre's 10776, GU's Rathalos swapped to him while installed) and m10923 (Black
  Gravios' 11430, his intruder entry added by the core while installed): GUEST_SWAP / GUEST_ADD, checked only, the
  owners' files stay as shipped. Left out: m10724 (Tower Summit: no map); m21005 (Arena).
Placement (porting guide: each quest sits where its monster's MH4U rank falls among MHGU's quests of the same species; 4U's
base species against GU's, Red Khezu's rule): 4U Rathalos' lowest High Rank
caravan hunt is caravan 8 (m00824), GU's lowest High Rank village Rathalos hunts village 9 (q903 / q917): m00904 /
m00912 (caravan 9, one up) -> village 10 (S; Stygian's / Black Gravios' caravan 9 -> village 10). 4U Rathalos' lowest
High Rank guild quests guild 5 (m10523 / m10526 / m10529), GU's lowest High Rank hub Rathalos quests hub 6 (q10601 /
q10603): guild 6 -> hub 7 (S; Stygian's m10607 -> hub 7). 4U Rathalos' lowest G quests G2 (m10910 / m10913 / m10916),
GU's hub G3 (q11306 / q11357 / q11359): m10905 / m10917 (G2) -> hub G3, m11012 (G3) -> the G4 board under a 113NN ID
(questData star 14, the core's quest_award_star: Black Diablos' way, no 114NN ID free).

Sources (C unless marked):
  Template     per quest (QUESTS tpl): a GU quest of the same board family, star and kind, board 10, not urgent, no
               Hyper record; re-staged where GU has none on the stage (tpl_stage):
                 1069 / 1070  q1003 (village 10 one-target hunt on stage 12, fee 900 = m00904's / m00912's)
                 10796  q10705 (hub 7 one-target hunt with intruder slots, fee 1300 = m10602's), re-staged 12 -> 24
                 10797  q10717 (hub 7, type 5 "hunt all large monsters", fee 2200; 4U 1500), re-staged 9 -> 24
                 10798  q10703 (hub 7 two-target hunt, the second in round 1; fee 1400, 4U 2000), re-staged 13 -> 12
                 10799  q10705 (fee 1300, 4U 1600): GU has no hub 7 capture on a board-10 template; capture = GU
                        objective type 2 and quest type 2 (C: GU's 18 hub capture quests are all type 2)
                 11396  q11359 (G3 hunt of two targets both at the start, fee 2300 = m10905's), re-staged 8 -> 24
                 11397  q11309 (G3 one-target hunt on stage 12 with intruder slots; fee 2100, 4U 1700)
                 11398  q11467 (G4 two targets at the start; fee 3000, 4U 2900), re-staged 8 -> 12
  Money        the template's money words (+0x31 ..) where its fee is not 4U's (fee_tpl: Stygian's rule, "the rank
               moved"); the pay order differs from 4U's there (logged)
  Boss records the role's record in a GU quest, the species' size table / stamina bytes 9 / 10 (species_bytes; he takes
               Rathalos', a guest its stand-in's) and 4U's size %:
                 1069 / 1070  him q1003 slot 0 (GU's village 10 single-hunt record 37 / 66 / 19, byte 7 1; GU has no
                        village 10 Rathalos hunt), 1069's Seregios the same (4U gives both one row), 1070's intruder
                        q1033 slot 2 (GU's village 10 intruder record 29 / 66 / 19)
                 10796 / 10799  him q10705 slot 0 (43 / 64 / 57), Seltas / Iodrome q10705 slot 2 (34 / 64 / 53),
                        Deviljho q10705 slot 4 (40 / 72 / 56), Savage Deviljho q10710 slot 4 (41 / 74 / 56)
                 10797  both q10717's first (30 / 65 / 53, byte 7 0)
                 10798  q10703's two (30 / 65 / 53)
                 11396  both q11359's first (58 / 94 / 86)
                 11397  him q11309 slot 0 (71 / 92 / 86), intruders q11309 slots 2 / 3 / 3 (59 / 92 / 86)
                 11398  both q11467's first (61 / 99 / 95)
  Names        Azure Rathalos = the stand-in Rathalos (allocations.toml standin_id 0x2), swapped to 0x102 at spawn; in
               10798 Dreadking 0x402 (standin_alt), as a real Rathalos is there. Pink Rathian (4U em 3, ported): a guest
               (pink_rathian guest_in) named by her stand-in Rathian 0x1. Berserk Tetsucabra (4U em 91, ported in the
               unmerged worktree MH4U-sh-berserk, stand-in Tetsucabra 0x42): GU's Tetsucabra here (NAME_4U); its
               package's guest_in [11397] goes in once it is in this tree (the project's rule 2026-11-29). 4U em 43 =
               Savage Deviljho (tour4u.NAME_4U). Every other partner is GU's own monster by English name.
  Heaven's Mount  his own area files (tools/build_em002_01_arc.py AREA_FIELDS); the GU partners there load the frenzy
               package's em0NN_15 arcs for their 4U stage-5 area data (module/frenzy.c FRENZY_ARC_ONLY rows: 10796's
               Seltas, 10797's GU Rathian fallback, 11396's Tigrex); Deviljho / Savage Deviljho (10796 intruders) keep
               GU's own map-24 records (the Ruined Pinnacle's: DEVIATION, as the shipped Harvest Tour 10547)
  Frenzy       4U spawn byte +0xF = the frenzy engine's state (module/frenzy.c s_quests: 1 at spawn, 2 later, C). GU
               natives keep it (FRENZY, rows asserted in module/frenzy.c): 10798's Rathalos 2, 11397's Tetsucabra /
               Rajang intruders 1, 11398's Brachydios 1. His own too (10798 / 10799 state 2, 11398 state 1; phase 3,
               2026-12-01): his arc carries 4U em004's frenzy layer (build_em002_01_arc.py frenzy_model, his PEL u with
               the aura) and module/frenzy.c has his rows (0x102: start, aura, look). The board shows 4U's OUTBREAK icon
               where a kept frenzy remains.
  Intruders    4U's list (+0x30, tour4u.intruders_4u): weight per entry, slots 2..4 in 4U's order; 4U's chance / first
               minute / first check (tour4u.intrude_4u) -> +0xCC / +0xCD / +0xCE, weights +0xD2..; +0x16F bit 3 set
               exactly with them.
  Subquest     4U 0x204 {em, part} -> GU type 8 {spawn ID, code}: the Rath codes by GU's texts (Pink's: 1 head, 2 wings,
               7 tail), the 4U texts of m10602 / m10617 name the wing (part 3), m10917 the head (part 2), m10613 the
               tail (part 7). 4U 2 {item, n} -> GU type 5 {GU item, n} (Large Wyvern Tear by English name). 4U 0x4004
               {em, n} -> SUBQ_FRENZY {GU ID, n} (module/frenzy.c; sub money of GU's wound kind, the frenzy package's
               rule). Sub money (+0x3D, +0x49, +0x51): the template's where its subquest is of the same kind, else
               sub_money: village 10 delivery q1007, hub 7 wound / sever q10750, hub 7 delivery q10702, G4 wound q11463.
  Supply box   village: the 4U quest's with one Map at the start. Hub: a GU hub box of the same star (supp_tpl) with its
               delivery groups: Volcanic Hollow q10705 (hub 7), q11309 (G3), q11463 (G4); Heaven's Mount q11308 (G3);
               hub 7 has no box on stage 24: q10703's (Primal Forest, no drinks; supp_any_stage, DEVIATION logged).
  Rewards      his own materials (items_em002_01.py), 10797's partner Pink Rathian's (quest4u.port_items: her items
               ship with the core, installed or not) and the other 4U items as its OTHER_4U_GU, else by English name;
               a 4U item GU lacks is left out, logged.
  Gate         village quests: their GU monsters met once (tools/quest_gates.py; Seregios). Hub quests none.
  Small monsters 4U's first set per area (the Desert Seltas' esl_4u).
  Spawns       each boss's setEmMain (+0x0C area, +0x10 yaw, +0x14 x / y / z) = its 4U spawn record's; rounds: GU's
               mRoundNo = the rank of 4U's (list, +0xC).
  setEmMain    b_mSSemNNN_VV with VV = 50 + 5 k + slot, one content per name over this builder's quests, every other
               package's built quest arcs and GU's own quest arcs (asserted).
"""
import argparse, collections, glob, os, re, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MON = os.path.dirname(HERE)                         # monsters/azure_rathalos
ROOT = os.path.dirname(os.path.dirname(MON))
sys.path.insert(0, os.path.join(ROOT, 'tools'))     # core converters + paths.py
import paths                        # noqa: E402
sys.path.insert(0, paths.GU_PY)
import alloc, portdata, quest4u, quest_gates, tour4u   # noqa: E402
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, 'monsters', 'desert_seltas', 'tools'))
import items_em002_01               # noqa: E402
import build_seltas_quest as DS     # noqa: E402
from items4u import msg4u, text_4u  # noqa: E402
from quest4u import (arc_files, text4u, ref, T_SET, T_ESL, T_REM, T_SUPP, T_PLUS, REWARD_ROWS_4U,  # noqa: E402
                     SUB_ROW_4U)
from romfs import RomFS             # noqa: E402

NAME = 'azure_rathalos'
ALLOC = alloc.monster(NAME)
EM_ID, BOSS_ID = ALLOC['em_id'], ALLOC['standin_id']   # 0x102; Rathalos 0x2, swapped at spawn
ALT_ID, ALT_QUESTS = ALLOC['standin_alt'][0], ALLOC['standin_alt'][1:]
EM_4U, RATHALOS = 4, 0x2
STAGE_GU = {15: 12, 5: 24}          # Volcanic Hollow -> GU's own (12); Heaven's Mount -> its alias (24)
ICON = alloc.board_byte(ALLOC['ui_icon'])
ICON_GU = {0x2: 10603, 0x20: 10602, 0x3f: 1003}   # GU quests whose first boss is that monster: its board icon (C)
INTRUDER_FLAG = 0x8
URGENT = 0x1
NAME_4U = dict(tour4u.NAME_4U)      # 43 Savage Deviljho
NAME_4U[91] = 'Tetsucabra'          # Berserk Tetsucabra: GU's Tetsucabra (docstring: Names)
GUEST = {3: 'pink_rathian'}         # 4U ems of another port in this tree, named by its standin_id (guest_in)
HUNT_ALL = bytes([3, 0, 0, 0, 0]) + bytes(5)
REM_EMPTY = struct.pack('<fI', 1.0, 1) + bytes(176)
LWT = 826                           # 4U Large Wyvern Tear (the delivery subquests)
FRENZY_C = os.path.join(ROOT, 'module', 'frenzy.c')
# k = index in allocations.toml quests; num = 4U quest; tpl / tpl_stage / type as Pink's; star / tier = GU star / rank
# tier; roles = per boss in spawn order (GU quest, slot, GU em of that record); intruders = per 4U intruder em; sub =
# ('break', 4U em, 4U part, GU code) | ('deliver', 4U item) | ('frenzy', 4U em); objective 'hunt' / 'capture' / 'all';
# extra = 4U ems spawned but no target; fee_tpl = the template's money (its fee is not 4U's); frenzy = {4U em: state}
# kept for GU natives (rows in module/frenzy.c); frenzy_dropped = 4U ems whose frenzy is left out; arc_only = GU IDs
# with a FRENZY_ARC_ONLY row; supp_any_stage = a hub box of another stage
QUESTS = [
    dict(k=0, num=904, tpl=1003, star=10, tier=3, roles=[(1003, 0, 0x3f), (1003, 0, 0x3f)], extra={88},
         sub=('deliver', LWT), sub_money=1007, gate=True),
    dict(k=1, num=912, tpl=1003, star=10, tier=3, roles=[(1003, 0, 0x3f)], intruders={88: (1033, 2, 0x41)},
         sub=('deliver', LWT), sub_money=1007, gate=True),
    dict(k=2, num=10602, tpl=10705, tpl_stage=12, star=7, tier=3, roles=[(10705, 0, 0x3f)],
         intruders={25: (10705, 2, 0x2), 42: (10705, 4, 0x2b), 43: (10710, 4, 0x52b)},
         sub=('break', 4, 3, 2), sub_money=10750, supp_tpl=10703, supp_any_stage=True, arc_only={0x4c}, gate=False),
    dict(k=3, num=10609, tpl=10717, tpl_stage=9, type=5, star=7, tier=3, roles=[(10717, 0, 0x3d), (10717, 0, 0x3d)],
         objective='all', sub=('deliver', LWT), sub_money=10702, supp_tpl=10703, supp_any_stage=True, fee_tpl=True,
         arc_only={0x1}, gate=False),
    dict(k=4, num=10613, tpl=10703, tpl_stage=13, star=7, tier=3, roles=[(10703, 0, 0x52), (10703, 1, 0x4f)],
         sub=('break', 4, 7, 7), sub_money=10750, supp_tpl=10705, fee_tpl=True, frenzy={2: 2, 4: 2},
         gate=False),
    dict(k=5, num=10617, tpl=10705, star=7, tier=3, roles=[(10705, 0, 0x3f)], objective='capture',
         intruders={14: (10705, 2, 0x2), 42: (10705, 4, 0x2b), 43: (10710, 4, 0x52b)},
         sub=('break', 4, 3, 2), sub_money=10750, supp_tpl=10705, fee_tpl=True, frenzy={4: 2}, gate=False),
    dict(k=6, num=10905, tpl=11359, tpl_stage=8, star=13, tier=5, roles=[(11359, 0, 0x24), (11359, 0, 0x24)],
         sub=('deliver', LWT), supp_tpl=11308, arc_only={0x20}, gate=False),
    dict(k=7, num=10917, tpl=11309, star=13, tier=5, roles=[(11309, 0, 0x5)],
         intruders={91: (11309, 2, 0x12), 40: (11309, 3, 0x2d), 19: (11309, 3, 0x2d)},
         sub=('break', 4, 2, 1), supp_tpl=11309, fee_tpl=True, frenzy={91: 1, 19: 1}, gate=False),
    dict(k=8, num=11012, tpl=11467, tpl_stage=8, star=14, tier=5, roles=[(11467, 0, 0x50), (11467, 0, 0x50)],
         sub=('frenzy', 44), sub_money=11463, supp_tpl=11463, fee_tpl=True, frenzy={44: 1, 4: 1},
         gate=False),
]
# 4U quests of other packages with him (allocations.toml guest_in; nothing is built here, the owners' files stay as
# shipped): 10776 = Stygian Zinogre's m10607, whose wave-2 record names GU's Rathalos (his stand-in: swapped while he is
# installed, main.c standin_swap); 11430 = Black Gravios' m10923, whose builder left his intruder entry out (the core
# adds it while he is installed: allocations.toml guest_add, module/quest.c port_guest_add; rows from GU's G4 Volcanic
# Hollow Rathalos intruder q11463 slot 3). Checked by guest_checks (tools/quest4u.py guest_swap_check /
# guest_add_check).
GUEST_SWAP = [(10776, 'stygian_zinogre', 10607)]
GUEST_ADD = [(11430, 'black_gravios', 10923, (11463, 3))]
_SETS = {}


def species_bytes(R, gid, hub, tier):
    """(byte 9, byte 10) of GU's boss records of species gid: Pink Rathian's rule"""
    here, every = collections.Counter(), collections.Counter()
    for qid in list(range(101, 1100)) + list(range(10001, 11500)):
        p = '/nativeNX/loc/arc/quest/q%07d.arc' % qid
        if p not in R.files: continue
        d = DS.quest_data(R, qid)
        for r in DS.boss_records(d):
            if r[0] == gid and r[1] == 0:
                every[(r[9], r[10])] += 1
                if (qid >= 10000) == hub and d[0x13] == tier: here[(r[9], r[10])] += 1
    assert every, hex(gid)
    c = here or every
    return max(c, key=lambda v: (c[v], every[v]))


def gu_of(em, qid, ems):
    """(the GU ID a boss record names, its GU ID at spawn) of a 4U em in quest qid"""
    if em == EM_4U:
        return (ALT_ID if qid in ALT_QUESTS else BOSS_ID), EM_ID
    if em in GUEST:
        g = alloc.monster(GUEST[em])
        assert qid in g.get('guest_in', []), (GUEST[em], qid, 'not in its guest_in')
        return g['standin_id'], g['standin_id']
    gid = ems[NAME_4U.get(em, msg4u('eng')['emName'][em])]
    assert gid != (ALT_ID if qid in ALT_QUESTS else BOSS_ID), (qid, hex(gid), 'a GU boss with his stand-in ID')
    return gid, gid


def set_name(stage, gid, k, slot):
    assert k < 10 and slot < 5, (k, slot)
    return 'b_m%02dem%03d_%02d' % (stage, gid & 0xff, 50 + 5 * k + slot)


def other_sets(R):
    """{setEmMain path: {data, ...}} of every other package's built quest arcs and GU's own quest arcs"""
    out = collections.defaultdict(set)
    pat = os.path.join(ROOT, '%s', '*', 'romfs', 'nativeNX', 'loc', 'arc', 'quest', 'q*.arc')
    for p in sorted(glob.glob(pat % 'monsters') + glob.glob(pat % 'maps') + glob.glob(pat % 'shared')):
        if os.path.abspath(p).startswith(os.path.abspath(MON) + os.sep): continue
        for name, (t, d) in arc_files(open(p, 'rb').read()).items():
            if t == T_SET: out[name].add(d)
    for f in R.files:
        if f.startswith('/nativeNX/loc/arc/quest/q') and f.endswith('.arc'):
            for name, (t, d) in arc_files(R.read(f)).items():
                if t == T_SET: out[name].add(d)
    return out


def frenzy_rows():
    """{(quest, GU ID): (state, slot)} of module/frenzy.c s_quests (ARC_ONLY = 0xff)"""
    src = open(FRENZY_C, encoding='utf-8').read()
    out = {}
    for q, gid, st, slot in re.findall(r'\{ *(\d+), *(0x[0-9a-f]+), *(\w+), *(\d+) *\}', src):
        out[(int(q), int(gid, 16))] = (0xff if st == 'FRENZY_ARC_ONLY' else int(st), int(slot))
    return out


def owner_arc(owner, qid):
    return os.path.join(ROOT, 'monsters', owner, 'romfs', 'nativeNX', 'loc', 'arc', 'quest', 'q%07d.arc' % qid)


def guest_checks(R):
    """his places in other packages' quests (GUEST_SWAP, GUEST_ADD): asserted, nothing written"""
    for qid, owner, num in GUEST_SWAP:
        quest4u.guest_swap_check(NAME, owner_arc(owner, qid), qid, EM_4U,
                                 quest4u.spawn_4u_of(DS.quest_4u(num), EM_4U))
    for qid, owner, num, ref_ in GUEST_ADD:
        quest4u.guest_add_check(R, NAME, owner_arc(owner, qid), qid, DS.quest_4u(num), EM_4U, ref_)
    assert sorted([q for q, *_ in GUEST_SWAP + GUEST_ADD]) == sorted(
        q for q in ALLOC.get('guest_in', [])), ('allocations.toml guest_in', ALLOC.get('guest_in'))


def boss_icon(R, em, qid, ems):
    if em == EM_4U: return ICON
    if em in GUEST: return alloc.board_byte(alloc.monster(GUEST[em])['ui_icon'])
    gid = gu_of(em, qid, ems)[1]
    d = DS.quest_data(R, ICON_GU[gid])
    assert struct.unpack_from('<H', d, 0x64)[0] == gid and d[0xD6], (hex(gid), 'icon quest', ICON_GU[gid])
    return d[0xD6]


def build(R, ems, gu_item, names, zmap, others, fz, out, spec, hp_table=None):
    k, num, tpl_id = spec['k'], spec['num'], spec['tpl']
    qid = ALLOC['quests'][k]
    sid, m4 = '%07d' % qid, 'm%05d' % num
    village = qid < 10000
    assert village == bool(spec['gate']) == ('supp_tpl' not in spec), (qid, 'village: gate and the 4U box')
    q4 = DS.quest_4u(num)
    sp = DS.spawns_4u(q4)
    names4 = msg4u('eng')['emName']
    angs = tour4u.boss_angles_4u(q4)
    assert len(angs) == len(sp) and all(s[3][3] == 0 for s in sp), (m4, 'spawn records')
    bosses = [dict(em=s[0], count=s[1], area=s[2], pos=s[3][:3], ang=a, round=r, frenzy=s[6], block=i, slot=i,
                   role=spec['roles'][i])
              for i, (s, r, a) in enumerate(zip(sp, DS.rounds(sp), angs))]
    assert len(bosses) == len(spec['roles']) and all(b['count'] == 1 for b in bosses) and \
        EM_4U in [b['em'] for b in bosses] and len({s[4] for s in sp}) == 1, (m4, sp)
    intr = []
    o = struct.unpack_from('<I', q4, tour4u.INTRUDERS_4U)[0]
    if o and struct.unpack_from('<I', q4, o)[0] != 0xffff:
        e, i = o, 0
        states = []
        while struct.unpack_from('<I', q4, e)[0] != 0xffff:
            w, em = struct.unpack_from('<II', q4, e)
            if w: states.append(q4[e + 4 + 0xF])
            e += 0x2C
        for i, (w, em, area, pos, ang) in enumerate(tour4u.intruders_4u(q4)):
            if w: intr.append((w, em, area, pos, ang, 2 + i))
        assert len(states) == len(intr), m4
    else:
        states = []
    assert sorted(e for _, e, *_ in intr) == sorted(spec.get('intruders', {})), (m4, intr)
    if intr:
        assert sum(w for w, *_ in intr) == 100 and len(intr) <= len(quest4u.INTRUDER_SLOTS) and \
            len(bosses) <= quest4u.INTRUDER_SLOTS[0], (m4, intr)
        for (w, em, area, pos, ang, block), slot, st in zip(intr, quest4u.INTRUDER_SLOTS, states):
            bosses.append(dict(em=em, count=1, area=area, pos=pos, ang=ang, round=0, frenzy=st, block=block, slot=slot,
                               role=spec['intruders'][em], weight=w))
    # frenzy: 4U's state per spawn; GU natives keep it (rows in module/frenzy.c), his own is dropped
    kept, dropped = {}, []
    for b in bosses:
        if not b['frenzy']: continue
        if b['em'] in spec.get('frenzy_dropped', ()):
            dropped.append('%s %d' % (names4[b['em']], b['frenzy']))
            continue
        assert spec.get('frenzy', {}).get(b['em']) == b['frenzy'], (m4, 'frenzy of', b['em'], b['frenzy'])
        kept[b['em']] = b
    assert set(kept) == set(spec.get('frenzy', {})), (m4, set(kept), spec.get('frenzy'))
    rows = []
    for em, b in kept.items():
        gid = gu_of(em, qid, ems)[1]
        slot = b['slot'] + 1 if 'weight' in b else 0
        assert fz.get((qid, gid)) == (b['frenzy'], slot), (m4, 'module/frenzy.c row missing', qid, hex(gid),
                                                            b['frenzy'], slot)
        rows.append('{%d, %#x, %d, %d}' % (qid, gid, b['frenzy'], slot))
    for gid in spec.get('arc_only', ()):
        assert fz.get((qid, gid)) == (0xff, 0), (m4, 'module/frenzy.c ARC_ONLY row missing', hex(gid))
        assert gid in [gu_of(b['em'], qid, ems)[0] for b in bosses], (m4, 'ARC_ONLY of a GU ID not in it', hex(gid))
        rows.append('{%d, %#x, ARC_ONLY}' % (qid, gid))
    want_rows = {gu_of(em, qid, ems)[1] for em in kept} | set(spec.get('arc_only', ()))
    # a port swapped in for a frenzied GU stand-in here (its guest_in; Berserk Tetsucabra on 11397's Tetsucabra) has its own
    # row, its em_id being the spawned monster's ID (module/frenzy.c quest_state)
    want_rows |= {m['em_id'] for m in alloc.monsters() if qid in m.get('guest_in', []) and m.get('standin_id') in
                  {gu_of(em, qid, ems)[1] for em in kept}}
    assert {g for q, g in fz if q == qid} == want_rows, (m4, 'module/frenzy.c rows of this quest differ')
    stage = STAGE_GU[q4[0xC4]]
    tpl = arc_files(R.read('/nativeNX/loc/arc/quest/q%07d.arc' % tpl_id))
    objs, sub4 = DS.objectives_4u(q4)

    # --- questData: the template's (rank, board, start area, flags, money), then 4U's values
    qd = bytearray(tpl['loc\\quest\\questData\\questData_%07d' % tpl_id][1])
    assert len(qd) == quest4u.QD_SIZE and qd[0x14] == spec.get('tpl_stage', stage), (tpl_id, 'not on the stage')
    assert (qd[0x11], qd[0x12], qd[0x13], qd[0x10]) == (10, spec['star'], spec['tier'], spec.get('type', 0)) and \
        (tpl_id < 10000) == village, (tpl_id, 'board / star / rank tier / type / board family')
    assert not struct.unpack_from('<H', qd, 0x16F)[0] & URGENT, (tpl_id, 'template is an urgent quest')
    spawn_t = qd[0xB2]
    qd[0xB2] = 0
    assert not any(qd[0xAD:0xCC]), (tpl_id, 'template with more spawn settings than the +0xA8 condition')
    if qd[0x10] == 5:
        waves = [sum(1 for s in sp if s[4] == li) for li in sorted({s[4] for s in sp})]
        qd[0xB2] = quest4u.spawn_type(waves)
        spawn_t = 'type 5 spawn type %d (template %d) for 4U waves %s' % (qd[0xB2], spawn_t, waves)
    else:
        assert not spawn_t, (tpl_id, 'a spawn type outside a type-5 quest')
        spawn_t = 'no spawn type'
    assert not any(r[0] and r[2] for r in DS.boss_records(qd)), (tpl_id, 'template with a Hyper record')
    fee4, fee_t = struct.unpack_from('<I', q4, 0xA4)[0], struct.unpack_from('<I', qd, 0x31)[0]
    assert (fee4 == fee_t) != bool(spec.get('fee_tpl')), (tpl_id, 'fee', fee4, fee_t)
    qd[0x14] = stage
    struct.pack_into('<I', qd, 0x0C, qid)
    qd[0x16] = struct.unpack_from('<I', q4, 0xB4)[0]       # minutes (4U)
    qd[0xA8:0xAD] = bytes(5)
    # objectives
    targets = sorted(b['em'] for b in bosses if 'weight' not in b and b['em'] not in spec.get('extra', ()))
    kind = spec.get('objective', 'hunt')
    want = {'hunt': 1, 'all': 1, 'capture': 0x81}[kind]
    assert q4[0xA0] in (2, 3) and all(t == want for t, _, _ in objs) and 1 <= len(objs) <= 2, (m4, objs)
    assert sorted(e for _, e, n in objs for _ in range(n)) == targets, (m4, objs, targets)
    if kind == 'all':
        assert bytes(qd[0x1F:0x29]) == HUNT_ALL and qd[0x1D] == 0 and not intr, (tpl_id, 'not a hunt-all template')
    else:
        qd[0x1D] = len(objs) - 1
        qd[0x1F:0x29] = bytes(10)
        for i, (t, e, n) in enumerate(objs):
            struct.pack_into('<BHH', qd, 0x1F + 5 * i, 2 if t == 0x81 else 1, gu_of(e, qid, ems)[1], n)
        if kind == 'capture':
            qd[0x10] = 2                   # GU's capture quests are type 2 (docstring: Template)
    # subquest
    sub = spec['sub']
    if sub[0] == 'break':
        assert sub4 == (0x204, sub[1], sub[2]), (m4, 'the 4U subquest is not this wound', sub4)
        struct.pack_into('<BHH', qd, 0x29, 8, gu_of(sub[1], qid, ems)[1], sub[3])
    elif sub[0] == 'deliver':
        assert sub4[:2] == (2, sub[1]) and 1 <= sub4[2] <= 99, (m4, 'the 4U subquest is not this delivery', sub4)
        item = gu_item(sub[1])
        assert item is not None, (m4, '4U item %d has no GU item' % sub[1])
        struct.pack_into('<BHH', qd, 0x29, 5, item, sub4[2])
    else:
        assert sub[0] == 'frenzy' and sub4[:2] == (0x4004, sub[1]) and sub[1] in kept, (m4, sub4)
        struct.pack_into('<BHH', qd, 0x29, quest4u.SUBQ_FRENZY, gu_of(sub[1], qid, ems)[1], sub4[2])
    money_kind = 8 if qd[0x29] == quest4u.SUBQ_FRENZY else qd[0x29]
    tsub = tpl['loc\\quest\\questData\\questData_%07d' % tpl_id][1][0x29]
    if tsub == money_kind:
        assert 'sub_money' not in spec, (tpl_id, 'the template has this kind of subquest: its own sub money')
        sub_money = 'the template\'s'
    else:
        mq = DS.quest_data(R, spec['sub_money'])
        assert (mq[0x12], mq[0x13], mq[0x29]) == (qd[0x12], qd[0x13], money_kind) and \
            (spec['sub_money'] < 10000) == village, ('sub money quest of another star / rank / kind', spec['sub_money'])
        assert not any(r[0] and r[2] for r in DS.boss_records(mq)), ('sub money of a Hyper quest', spec['sub_money'])
        for o in (0x3D, 0x49, 0x51):
            qd[o:o + 4] = mq[o:o + 4]
        sub_money = 'GU q%d\'s' % spec['sub_money']
    if village:
        supp, groups = quest4u.supp_4u(q4, text_4u('eng')[0], names)
        qd[0x58:0x60] = groups or bytes(8)
        supp = DS.map_only_start(supp, names['Map'][0], m4)
        box = 'the 4U box, one Map at the start'
    else:
        st_id = spec['supp_tpl']
        st = arc_files(R.read('/nativeNX/loc/arc/quest/q%07d.arc' % st_id))
        supp = st['quest\\supp\\' + DS.link_names(st, st_id)[1][13]][1]
        sq = st['loc\\quest\\questData\\questData_%07d' % st_id][1]
        assert (sq[0x12], sq[0x13], sq[0x1F]) == (qd[0x12], qd[0x13], 1) and \
            (sq[0x14] == stage) != bool(spec.get('supp_any_stage')), ('supp_tpl of another star / rank / map', st_id)
        qd[0x58:0x60] = sq[0x58:0x60]
        box = 'GU q%d%s' % (st_id, ' (stage %d: DEVIATION, no hub box of this star on stage %d)' % (sq[0x14], stage)
                            if sq[0x14] != stage else '')

    # --- boss records
    recs, info = [bytes(13)] * 5, []
    for b in bosses:
        named, spawn = gu_of(b['em'], qid, ems)
        rq, rs, rem = b['role']
        role = DS.boss_records(DS.quest_data(R, rq))[rs]
        assert role[0] == rem and role[1] == 0 and role[2] == 0 and role[3] == 1, (rq, rs, role)
        f9, f10 = species_bytes(R, RATHALOS if b['em'] == EM_4U else named if b['em'] in GUEST else spawn,
                                not village, spec['tier'])
        hp = hp_table if (hp_table is not None and b['em'] == EM_4U) else role[4]
        size = DS.stats_block(q4, b['block'])[0] or 100
        recs[b['slot']] = struct.pack('<HBBBBBBBHBB', named, 0, 0, role[3], hp, role[5], role[6], role[7], size,
                                      f9, f10)
        info.append('slot %d %#x %d/%d/%d (q%d slot %d) size %d bytes 9 / 10 %d / %d round %d%s' % (
            b['slot'], named, hp, role[5], role[6], rq, rs, size, f9, f10, b['round'],
            ' weight %d' % b['weight'] if 'weight' in b else ''))
    qd[0x64:0x64 + 65] = b''.join(recs)
    flags = struct.unpack_from('<H', qd, 0x16F)[0]
    if intr:
        chance, minute, start = tour4u.intrude_4u(q4)
        ws = [b['weight'] for b in bosses if 'weight' in b]
        qd[0xCC:0xD5] = bytes([chance, minute, start, 0, 0, 0] + ws + [0] * (3 - len(ws)))
        flags |= INTRUDER_FLAG
    else:
        qd[0xCC:0xD5] = bytes(9)
        flags &= ~INTRUDER_FLAG
    struct.pack_into('<H', qd, 0x16F, flags)
    tic = []
    for b in bosses:                       # the targets' icons in spawn order (4U's +0xE8 lists no non-target)
        if 'weight' not in b and b['em'] not in spec.get('extra', ()):
            tic.append(boss_icon(R, b['em'], qid, ems))
    if kept:
        quest4u.board_icons(qd, tic, q4)
    else:                                  # no frenzy left: no OUTBREAK icon (board_icons without it)
        has = intr and any(recs[s] != bytes(13) for s in quest4u.INTRUDER_SLOTS)
        qd[0xD6:0xDB] = bytes((tic + [quest4u.INTRUDER_ICON] * bool(has) + [0] * 5)[:5])
    for i, lang in enumerate(quest4u.QLANGS):
        qd[0xDF + 20 * i:0xDF + 20 * (i + 1)] = ref(quest4u.T_GMD, '%s_%s' % (sid, lang))

    # --- questLink + resources
    tlink, tnames = DS.link_names(tpl, tpl_id)
    assert tnames[0] != 'b_m00em000_00', tpl_id
    base_set = tpl['quest\\boss\\setEmMain\\' + tnames[0]][1]
    res, setrefs = [], ['b_m00em000_00'] * 5
    for b in bosses:
        se = bytearray(base_set)
        (x, y, z), rot = b['pos'], tour4u.degrees(b['ang'])
        struct.pack_into('<I', se, 8, b['round'])
        struct.pack_into('<I4f', se, 0x0C, b['area'], rot, x, y, z)
        n = set_name(stage, gu_of(b['em'], qid, ems)[0], k, b['slot'])
        path = 'quest\\boss\\setEmMain\\' + n
        assert path not in tpl, ('setEmMain name taken by the template', n)
        assert _SETS.setdefault(n, bytes(se)) == bytes(se), ('setEmMain %s differs between quests' % n)
        assert others.get(path, {bytes(se)}) == {bytes(se)}, ('setEmMain %s differs from another quest\'s' % n)
        res.append((path, T_SET, bytes(se)))
        setrefs[b['slot']] = n
    res.append(('quest\\boss\\setEmMain\\b_m00em000_00', T_SET, tpl['quest\\boss\\setEmMain\\b_m00em000_00'][1]))
    esl_data, nzak, zak_out = DS.esl_4u(q4, zmap)
    esl = ['z_m%02dd_%d' % (stage, qid), 'z_m00d_000', 'z_m00d_000']
    res.append(('quest\\zako\\emSetList\\' + esl[0], T_ESL, esl_data))
    res.append(('quest\\zako\\emSetList\\z_m00d_000', T_ESL, tpl['quest\\zako\\emSetList\\z_m00d_000'][1]))
    ptr = lambda o: struct.unpack_from('<I', q4, o)[0]
    rrows = {'rem_%sa' % m4: REWARD_ROWS_4U[0], 'rem_%sb' % m4: REWARD_ROWS_4U[1]}
    sub_name = 'rem_%sa' % m4
    if ptr(SUB_ROW_4U) and ptr(SUB_ROW_4U) != ptr(REWARD_ROWS_4U[0]):
        sub_name = 'rem_%ss' % m4
        rrows[sub_name] = SUB_ROW_4U
    rems = {name: quest4u.rem_4u(q4, row, gu_item) for name, row in rrows.items()}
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

    t4 = text4u(q4)
    gmds = quest4u.quest_gmds(tpl, tpl_id, sid, t4)
    qd = bytes(qd)
    quest4u.write(out, quest4u.assemble(res, link, gmds, qd, sid))
    gate_ems = [gu_of(b['em'], qid, ems)[1] for b in bosses if b['em'] != EM_4U]
    conds = quest_gates.gates(gate_ems) if spec['gate'] else []
    hp4 = [DS.stats_block(q4, b['block'])[1] for b in bosses if 'weight' not in b]
    print('quest %d = 4U %s (tpl q%d): star %d class %d type %d (%s) stage %d, %d min, objective %s rule %d, money %s '
          '(4U fee %d%s), sub %s (money %s); box %s; bosses %s; icons %s; small monsters %d%s%s; frenzy rows %s%s%s; '
          'gate %s' % (
              qid, m4, tpl_id, qd[0x12], qd[0x13], qd[0x10], spawn_t, stage, qd[0x16], qd[0x1F:0x29].hex(' '),
              qd[0x1D], list(struct.unpack_from('<9I', qd, 0x31)), fee4,
              ', the template\'s money' if spec.get('fee_tpl') else '', qd[0x29:0x2E].hex(' '), sub_money, box, info,
              list(qd[0xD6:0xDB]), nzak, ' (left out: %s)' % ', '.join(zak_out) if zak_out else '',
              '; intruders +0xCC %s' % qd[0xCC:0xD5].hex(' ') if intr else '', rows or 'none',
              '; 4U frenzy of %s DROPPED (deviation)' % ', '.join(dropped) if dropped else '',
              '; 4U HP rows %s by slot, GU one row for both (deviation)' % hp4 if len(set(hp4)) > 1 else '',
              [quest_gates.describe(c) for c in conds] or 'none (a hub quest)'))
    return qid, conds


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--hp-table', type=int, help='his vital (HP) table byte instead of the role\'s (shorter tests)')
    ap.add_argument('--out', default=os.path.join(MON, 'romfs'))
    ap.add_argument('--only', type=int, help='build only this GU quest ID')
    a = ap.parse_args()
    R = RomFS(paths.GU_ROMFS)
    names = DS.gu_names(R)
    by_name = {n: ids[0] for n, ids in names.items()}
    mats = items_em002_01.materials(R)
    names4 = text_4u('eng')[0]
    ours = {k: ALLOC['items'][0] + i for i, k in enumerate(items_em002_01.ITEMS_4U)}
    ours.update(items_em002_01.OTHER_4U_GU)
    ours.update(quest4u.port_items('pink_rathian', 'items_em001_01'))   # 10797's partner

    def gu_item(k):
        if k in ours: return ours[k]
        if names4[k] in by_name: return by_name[names4[k]]
        print('reward: 4U %d %s has no GU item (left out)' % (k, names4[k]))
        return None
    assert mats.gu_item(items_em002_01.ITEMS_4U[0]) == ALLOC['items'][0]
    ems = tour4u.gu_ems(R)
    zmap = DS.small_gu()
    others = other_sets(R)
    fz = frenzy_rows()
    gates = {}
    assert len(QUESTS) == len(ALLOC['quests']) and [s['k'] for s in QUESTS] == list(range(len(QUESTS)))
    for spec in QUESTS:
        if a.only in (None, ALLOC['quests'][spec['k']]):
            q, c = build(R, ems, gu_item, names, zmap, others, fz, a.out, spec, a.hp_table)
            if c: gates[q] = c
    if a.only is None:
        guest_checks(R)
        print('wrote', portdata.write_section(NAME, quest_gates.section(gates), 'quest'))


if __name__ == '__main__':
    main()
