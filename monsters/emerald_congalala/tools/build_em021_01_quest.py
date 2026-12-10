"""build_em021_01_quest.py : Emerald Congalala's 4U quests for MHGU (one caravan quest for the village, four guild quests
for the hub), appended to GU's quest list by the core (module/quest.c quest_group_append; allocations.toml quests +
quest_append). Builder rules: Azure Rathalos' (monsters/azure_rathalos/tools/build_em002_01_quest.py: two targets, the
delivery subquests, the frenzy rows of module/frenzy.c, the board icons), the Desert Seltas Queen's for a boss after the
quest start and her Seltas that comes back (monsters/desert_seltas/tools/build_seltas_quest.py: COMPANION, spawn type,
quest type 5), the Sunken Hollow on its stage alias as Purple Gypceros' quests (allocations.toml stage_alias).
C = read in code / data, S = strong, G = guess.

  build_em021_01_quest.py [--hp-table N] [--out DIR] [--only ID]

Writes (default DIR = monsters/emerald_congalala/romfs), per quest: the quest arc, loose questData / questLink and the 7
GMDs (tools/quest4u.py assemble / write); and gen/QGAT-quest.sec (the village quest's gate).

Quests (C, every 4U quest of quest00 / 01.arc that spawns em 18 as a boss; caravan -> village, guild -> hub, no Arena
or event quests):
  740    m00702 caravan 7 "Hot-air Buffoon", Sunken Hollow: hunt him (area 8); intruders Seltas 78, Deviljho 20, Savage
         Deviljho 2, 30 % from minute 5, the first check 10 %; subquest deliver 1 Territorial Dung+
  10554  m10409 guild 4 "Buffoonish Baboon", Sunken Hollow: hunt him; intruders Deviljho 30, Savage Deviljho 2, Gendrome
         68, 30 % from minute 5, the first check 20 %; subquest wound his comb
  10555  m10418 guild 4 "Apes of Wrath", Sunken Hollow: hunt a Kecha Wacha (area 4) and him (area 8), both at the start;
         subquest deliver 1 Large Beast Tear
  11261  m10811 guild G1 "Primate Plunder", Ancestral Steppe: hunt him (area 2); intruders Kecha Wacha 60 and Rajang 20
         (both frenzy 1) and 4U em 112 20 (Furious Rajang, 4U's emName "Rajang"; GU has no Furious Rajang: left out,
         the others scaled to 100, Kecha Wacha 75 / Rajang 25, Black Diablos' rule, a DEVIATION logged), 30 % from
         minute 10, the first check 10 %; subquest break his claw
  11262  m10919 guild G2 "Advanced: Mean and Green", Ancestral Steppe, hunt all (+0xA0 8): him (list 0, area 2), then
         (list 1, area 4) a Seltas Queen and her Seltas (count 99: he comes back), all three frenzy 1; subquest hunt a
         Seltas; objective text "Hunt an Emerald Congalala and a Seltas Queen" (4U's objective list names the Queen only)
  He intrudes in no 4U quest (C: no intruder list of quest00 / 01.arc names em 18).
Placement (porting guide: each quest sits where its monster's MH4U rank falls among MHGU's quests of the same species;
4U's base species against GU's, Red Khezu's rule): see allocations.toml quests (740 village 7, 10554 / 10555 hub 5,
11261 hub G2, 11262 the G3 board under a 112NN ID with questData star 13).

Sources (C unless marked):
  Template     per quest (QUESTS tpl): a GU quest of the same board family, star and kind, board 10, not urgent, no
               Hyper record; re-staged where GU has none on the stage (tpl_stage):
                 740    q733 (GU's own village 7 Congalala hunt, intruder slots; fee 400, 4U 500: GU's village 7 has no
                        quest of fee 500, every village 7 one-target hunt costs 200..400), re-staged 1 -> 13
                 10554  q10510 (hub 5 one-target hunt on stage 13 with three intruder slots and a wound subquest, fee
                        700 = m10409's)
                 10555  q10525 (hub 5, GU's only board-10 hunt of two at the start with a delivery subquest, fee 1000,
                        4U 900), re-staged 1 -> 13
                 11261  q11202 (G2 one-target hunt with intruder slots and a wound subquest, fee 1000 = m10811's),
                        re-staged 22 -> 11
                 11262  q11306 (G3 two-target hunt, fee 2300, 4U 2200; the Desert Seltas Queen's 11373 the same),
                        re-staged 2 -> 11; quest type 5 with 4U's waves as the spawn type (quest4u.spawn_type), every
                        round 0 (the Desert Seltas Queen's rule, issue #53)
  Money        the template's money words where its fee is not 4U's (fee_tpl: Stygian's rule)
  Boss records the role's record in a GU quest, the species' size table / stamina bytes 9 / 10 (species_bytes; he takes
               Congalala's) and 4U's size %:
                 740    him q733 slot 0 (GU's village 7 Congalala hunt, 28 / 34 / 13, byte 7 1); Seltas q722 slot 2
                        (GU's village 7 Seltas intruder, 23 / 35 / 13); Deviljho / Savage Deviljho q622 slot 4 (Purple
                        Gypceros' 738 the same: GU has no village 7 Deviljho intruder nor a village Savage Deviljho)
                 10554  him q10543 slot 0 (GU's hub 5 Congalala hunt, 34 / 46 / 55, byte 7 2); Deviljho q10510 slot 4
                        (40 / 72 / 56); Savage Deviljho q10610 slot 4 (hub 6, 41 / 74 / 56: none at hub 5, Purple
                        Gypceros' 10451 the same); Gendrome q10510 slot 3 (GU's hub 5 Gendrome intruder, 29 / 46 / 51)
                 10555  both q10525's two (GU's hub 5 board-10 two-boss hunt, 25 / 47 / 51, byte 7 0)
                 11261  him q11203 slot 0 (GU's G2 Congalala hunt, 67 / 86 / 85); Kecha Wacha q11226 slot 2 and Rajang
                        q11226 slot 4 (GU's G2 Ancestral Steppe hunt with those intruders, 56 / 86 / 85 and 71 / 94 / 86)
                 11262  GU's G3 hunt of a boss, then the Seltas Queen and her Seltas, q1011003 (type 5, spawn type 4):
                        him its first (56 / 93 / 86, byte 7 0), the Queen its second (56 / 93 / 86), her Seltas its
                        third (64 / 95 / 86, restore 5 = GU's form of 4U's count 99)
  Names        Emerald Congalala = the stand-in Congalala (allocations.toml standin_id 0x15), swapped to 0x115 at spawn.
               No quest of his holds a real Congalala. 4U em 43 = Savage Deviljho (tour4u.NAME_4U); every other partner
               is GU's own monster by English name.
  Frenzy       4U spawn byte +0xF = the frenzy engine's state (module/frenzy.c s_quests, C): 11261's intruders (Kecha
               Wacha, Rajang) 1; 11262's three 1. His own (0x115): module/frenzy.c start row (Congalala's class, em017)
               and tools/frenzy4u.py SPECIES (4U em 18's 10/217 script = em 17's, C: site map "Shared code"), his frenzy
               layer = 4U em018's own groups 50 / 51 in his model (build_em021_01_arc.py).
  Intruders    4U's list (+0x30, tour4u.intruders_4u): weight per entry, slots 2..4 in 4U's order; 4U's chance / first
               minute / first check (tour4u.intrude_4u) -> +0xCC / +0xCD / +0xCE, weights +0xD2..; +0x16F bit 3 set
               exactly with them. NO_GU ems dropped and the others' weights scaled to 100.
  Subquest     4U 0x204 {em, part} -> GU type 8 {spawn ID, code}: GU's Congalala codes are decimal digits of break
               groups (Gogmazios' notes/content-plan.md; C for Congalala by GU's texts: q733 code 1 "Wound Congalala's
               crest", q11325 code 12 "Wound Congalala's crest and claws"): 4U part 2 (his comb, m10409's text) -> 1,
               part 3 (his claw, m10811's text) -> 2 (S: the second digit of 12). 4U 2 {item, n} -> GU type 5 {GU item,
               n} by English name. 4U 1 {large em, n} -> GU type 1 {GU ID, n} (GU q11346 "014c000100": hunt 1 Seltas,
               C). Sub money: the template's where its subquest is of the same kind, else sub_money: village 7 delivery
               q706, G3 type 1 q11346.
  Supply box   village: the 4U quest's with one Map at the start. Hub: a GU hub box of the same star and stage
               (supp_tpl): q10543 (hub 5, stage 13, the Congalala hunt), q11226 (G2, stage 11), q11361 (G3, stage 11,
               GU's only G3 box there: a hunt-all quest's, objective type 3).
  Rewards      his own materials (items_em021_01.py) and the other 4U items as its OTHER_4U_GU, else by English name;
               a 4U item GU lacks is left out, logged.
  Gate         740 (village): its GU monsters met once (tools/quest_gates.py); Savage Deviljho (2 %) is not a condition
               (Purple Gypceros' rule). Hub quests none.
  Small monsters 4U's first set per area (the Desert Seltas' esl_4u).
  Spawns       each boss's setEmMain (+0x0C area, +0x10 yaw, +0x14 x / y / z) = its 4U spawn record's; rounds: GU's
               mRoundNo = the rank of 4U's (list, +0xC), 0 for all in a type-5 quest.
  setEmMain    b_mSSemNNN_VV with VV = 75 + 5 k + slot (Azure Rathalos' 50 + 5 k met 11262's Seltas name of another quest), one content per name over this builder's quests, every other
               package's built quest arcs and GU's own quest arcs (asserted).
"""
import argparse, collections, glob, os, re, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MON = os.path.dirname(HERE)                         # monsters/emerald_congalala
ROOT = os.path.dirname(os.path.dirname(MON))
sys.path.insert(0, os.path.join(ROOT, 'tools'))     # core converters + paths.py
import paths                        # noqa: E402
sys.path.insert(0, paths.GU_PY)
import alloc, portdata, quest4u, quest_gates, tour4u   # noqa: E402
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, 'monsters', 'desert_seltas', 'tools'))
import items_em021_01               # noqa: E402
import build_seltas_quest as DS     # noqa: E402
from items4u import msg4u, text_4u  # noqa: E402
from quest4u import (arc_files, text4u, ref, T_SET, T_ESL, T_REM, T_SUPP, T_PLUS, REWARD_ROWS_4U,  # noqa: E402
                     SUB_ROW_4U)
from romfs import RomFS             # noqa: E402

NAME = 'emerald_congalala'
ALLOC = alloc.monster(NAME)
EM_ID, BOSS_ID = ALLOC['em_id'], ALLOC['standin_id']   # 0x115; Congalala 0x15, swapped at spawn
ALT_ID, ALT_QUESTS = None, ()       # no quest of his holds a real Congalala
EM_4U, CONGALALA = 18, 0x15
STAGE_GU = {2: ALLOC['stage_alias'][0], 1: 11}   # Sunken Hollow -> its alias (13); Ancestral Steppe -> GU's own (11)
ICON = alloc.board_byte(ALLOC['ui_icon'])
ICON_GU = {0x41: 10506, 0x45: 11305, 0x4c: 703}   # GU quests whose first boss is that monster: its board icon (C;
                                                  # Seltas 703 as build_seltas_quest.py's)
INTRUDER_FLAG = 0x8
URGENT = 0x1
NAME_4U = dict(tour4u.NAME_4U)      # 43 Savage Deviljho
NO_GU = {112}                       # 4U em 112 (Furious Rajang, 4U emName "Rajang"): no GU monster, left out
GUEST = {}                          # 4U ems of another port in this tree (none in his quests)
GATE_SKIP = {0x52b}                 # Savage Deviljho: never a gate condition (docstring: Gate)
COMPANION = 99                      # 4U spawn count of a boss that comes back (the Queen's Seltas, C: m10919)
HUNT_ALL = bytes([3, 0, 0, 0, 0]) + bytes(5)
REM_EMPTY = struct.pack('<fI', 1.0, 1) + bytes(176)
DUNG_PLUS, LBT = 820, 828           # 4U Territorial Dung+, Large Beast Tear (the delivery subquests)
SELTAS_4U = 25
FRENZY_C = os.path.join(ROOT, 'module', 'frenzy.c')
# k = index in allocations.toml quests; num = 4U quest; tpl / tpl_stage as Azure Rathalos'; star / tier = GU star / rank
# tier; roles = per boss in spawn order (GU quest, slot, GU em of that record); intruders = per kept 4U intruder em; sub =
# ('break', 4U em, 4U part, GU code) | ('deliver', 4U item) | ('hunt', 4U em); objective 'hunt' / 'all' (4U +0xA0 8:
# every boss but a COMPANION); fee_tpl = the template's money (its fee is not 4U's); frenzy = {4U em: state} kept;
# supp_obj = the objective type of supp_tpl's quest where it is not a hunt (1)
QUESTS = [
    dict(k=0, num=702, tpl=733, tpl_stage=1, star=7, tier=3, roles=[(733, 0, 0x15)],
         intruders={25: (722, 2, 0x4c), 42: (622, 4, 0x2b), 43: (622, 4, 0x2b)},
         sub=('deliver', DUNG_PLUS), sub_money=706, fee_tpl=True, gate=True),
    dict(k=1, num=10409, tpl=10510, star=5, tier=3, roles=[(10543, 0, 0x15)],
         intruders={42: (10510, 4, 0x2b), 43: (10610, 4, 0x52b), 13: (10510, 3, 0xf)},
         sub=('break', EM_4U, 2, 1), supp_tpl=10543, gate=False),
    dict(k=2, num=10418, tpl=10525, tpl_stage=1, star=5, tier=3, roles=[(10525, 0, 0x4f), (10525, 1, 0x4f)],
         sub=('deliver', LBT), supp_tpl=10543, fee_tpl=True, gate=False),
    dict(k=3, num=10811, tpl=11202, tpl_stage=22, star=12, tier=5, roles=[(11203, 0, 0x15)],
         intruders={20: (11226, 2, 0x41), 19: (11226, 4, 0x17)},
         sub=('break', EM_4U, 3, 2), supp_tpl=11226, frenzy={20: 1, 19: 1}, gate=False),
    dict(k=4, num=10919, tpl=11306, tpl_stage=2, star=13, tier=5,
         roles=[(1011003, 0, 0x46), (1011003, 1, 0x45), (1011003, 2, 0x4c)], objective='all',
         sub=('hunt', SELTAS_4U), sub_money=11346, supp_tpl=11361, supp_obj=3, fee_tpl=True,
         frenzy={18: 1, 26: 1, 25: 1}, gate=False),
]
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
    assert k < 5 and slot < 5, (k, slot)
    return 'b_m%02dem%03d_%02d' % (stage, gid & 0xff, 75 + 5 * k + slot)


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
    assert len(bosses) == len(spec['roles']) and all(b['count'] in (1, COMPANION) for b in bosses) and \
        EM_4U in [b['em'] for b in bosses] and (len({s[4] for s in sp}) == 1 or len(sp) > 2), (m4, sp)
    intr, dropped, states = [], [], []
    o = struct.unpack_from('<I', q4, tour4u.INTRUDERS_4U)[0]
    if o and struct.unpack_from('<I', q4, o)[0] != 0xffff:
        e = o
        while struct.unpack_from('<I', q4, e)[0] != 0xffff:
            states.append(q4[e + 4 + 0xF])
            e += 0x2C
        entries = tour4u.intruders_4u(q4)
        assert len(entries) == len(states), m4
        for i, ((w, em, area, pos, ang), st) in enumerate(zip(entries, states)):
            if not w: continue
            if em in NO_GU:
                dropped.append((w, em, st))
                continue
            intr.append((w, em, area, pos, ang, 2 + i, st))
    assert sorted(e for _, e, *_ in intr) == sorted(spec.get('intruders', {})), (m4, intr)
    if intr:
        assert sum(w for w, *_ in intr) + sum(w for w, *_ in dropped) == 100 and \
            len(intr) <= len(quest4u.INTRUDER_SLOTS) and len(bosses) <= quest4u.INTRUDER_SLOTS[0], (m4, intr)
        tot = sum(w for w, *_ in intr)
        weights = [round(100 * w / tot) for w, *_ in intr]
        weights[0] += 100 - sum(weights)
        for (w, em, area, pos, ang, block, st), slot, gw in zip(intr, quest4u.INTRUDER_SLOTS, weights):
            bosses.append(dict(em=em, count=1, area=area, pos=pos, ang=ang, round=0, frenzy=st, block=block, slot=slot,
                               role=spec['intruders'][em], weight=gw, weight4=w))
    # frenzy: 4U's state per spawn; GU natives keep it (rows in module/frenzy.c), his own is dropped
    kept = {}
    for b in bosses:
        if not b['frenzy']: continue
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
    if len(sp) > 2:                        # docstring: Template (11262; the Desert Seltas Queen's rule, issue #53)
        qd[0x10] = 5
        for b in bosses:
            b['round'] = 0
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
    targets = [b['em'] for b in bosses if 'weight' not in b and b['count'] != COMPANION]
    kind = spec.get('objective', 'hunt')
    assert all(t == 1 for t, _, _ in objs) and 1 <= len(objs) <= 2, (m4, objs)
    if kind == 'all':                      # 4U's hunt all: every boss but the companion (the Desert Seltas Queen's rule)
        assert q4[0xA0] == 8 and len(objs) == 1 and objs[0][1] in targets and len(targets) == 2, (m4, objs, targets)
        objs = [(1, e, 1) for e in targets]
    else:
        assert q4[0xA0] in (2, 3) and sorted(e for _, e, n in objs for _ in range(n)) == sorted(targets), (m4, objs)
    qd[0x1D] = len(objs) - 1
    qd[0x1F:0x29] = bytes(10)
    for i, (t, e, n) in enumerate(objs):
        struct.pack_into('<BHH', qd, 0x1F + 5 * i, 1, gu_of(e, qid, ems)[1], n)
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
    else:                                  # hunt n of a large monster: GU type 1 {GU ID, n} (q11346)
        assert sub[0] == 'hunt' and sub4 == (1, sub[1], 1), (m4, sub4)
        struct.pack_into('<BHH', qd, 0x29, 1, gu_of(sub[1], qid, ems)[1], sub4[2])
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
        assert (sq[0x12], sq[0x13], sq[0x1F], sq[0x14]) == (qd[0x12], qd[0x13], spec.get('supp_obj', 1), stage), (
            'supp_tpl of another star / rank / objective / map', st_id)
        qd[0x58:0x60] = sq[0x58:0x60]
        box = 'GU q%d%s' % (st_id, ' (stage %d: DEVIATION, no hub box of this star on stage %d)' % (sq[0x14], stage)
                            if sq[0x14] != stage else '')

    # --- boss records
    recs, info = [bytes(13)] * 5, []
    for b in bosses:
        named, spawn = gu_of(b['em'], qid, ems)
        rq, rs, rem = b['role']
        role = DS.boss_records(DS.quest_data(R, rq))[rs]
        assert role[0] == rem and role[1] == 0 and role[2] == 0 and (role[3] > 1) == (b['count'] == COMPANION), (
            rq, rs, role)
        f9, f10 = species_bytes(R, CONGALALA if b['em'] == EM_4U else named if b['em'] in GUEST else spawn,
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
    for b in bosses:                       # the bosses' icons in spawn order (4U's +0xE8 lists no intruder; it lists
        if 'weight' not in b:              # the Queen's Seltas that comes back: m10919 19 / 27 / 26 / 88, C)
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
    conds = quest_gates.gates([e for e in gate_ems if e not in GATE_SKIP]) if spec['gate'] else []
    hp4 = [DS.stats_block(q4, b['block'])[1] for b in bosses if 'weight' not in b]
    print('quest %d = 4U %s (tpl q%d): star %d class %d type %d (%s) stage %d, %d min, objective %s rule %d, money %s '
          '(4U fee %d%s), sub %s (money %s); box %s; bosses %s; icons %s; small monsters %d%s%s; frenzy rows %s%s%s; '
          'gate %s' % (
              qid, m4, tpl_id, qd[0x12], qd[0x13], qd[0x10], spawn_t, stage, qd[0x16], qd[0x1F:0x29].hex(' '),
              qd[0x1D], list(struct.unpack_from('<9I', qd, 0x31)), fee4,
              ', the template\'s money' if spec.get('fee_tpl') else '', qd[0x29:0x2E].hex(' '), sub_money, box, info,
              list(qd[0xD6:0xDB]), nzak, ' (left out: %s)' % ', '.join(zak_out) if zak_out else '',
              '; intruders +0xCC %s' % qd[0xCC:0xD5].hex(' ') if intr else '', rows or 'none',
              '; 4U intruders with no GU monster LEFT OUT (deviation): %s, the others scaled to 100' % [
                  (w, em) for w, em, _ in dropped] if dropped else '',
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
    mats = items_em021_01.materials(R)
    names4 = text_4u('eng')[0]
    ours = {k: ALLOC['items'][0] + i for i, k in enumerate(items_em021_01.ITEMS_4U)}
    ours.update(items_em021_01.OTHER_4U_GU)

    def gu_item(k):
        if k in ours: return ours[k]
        if names4[k] in by_name: return by_name[names4[k]]
        print('reward: 4U %d %s has no GU item (left out)' % (k, names4[k]))
        return None
    assert mats.gu_item(items_em021_01.ITEMS_4U[0]) == ALLOC['items'][0]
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
        print('wrote', portdata.write_section(NAME, quest_gates.section(gates), 'quest'))


if __name__ == '__main__':
    main()
