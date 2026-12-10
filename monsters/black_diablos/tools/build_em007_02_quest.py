"""build_em007_02_quest.py : Black Diablos' three 4U guild quests for MHGU's hub, appended to GU's quest list by the core
(module/quest.c quest_group_append; allocations.toml quests + quest_append). Builder rules: the Desert Seltas' (its
readers imported from monsters/desert_seltas/tools/build_seltas_quest.py), the intruders as GU's own (tools/tour4u.py:
4U's weights, chance and timing in questData +0xCC..).

  build_em007_02_quest.py [--hp-table N] [--out DIR] [--only ID]

Writes (default DIR = monsters/black_diablos/romfs), per quest: the quest arc, loose questData / questLink and the 5 GMDs
(tools/quest4u.py assemble / write).

Quests (C, 4U quest files, notes/plan.md): all guild quests on the Dunes; no caravan quest (no village quest), m22004
(Arena) not ported (the user: no Arena quests):
  11378  m10921 G2 "Showdown at Midnight": hunt Black Diablos (night Dunes); intruders Rathian 40, Diablos 30, Brute
         Tigrex 30 (4U weights), 30 % from minute 10, the first check 10 %; subquest: wound his horn
  11379  m10926 G2 "Locked Horns": hunt Diablos and Black Diablos (both targets, rule 1); subquest: Diablos' horn
  11380  m11011 G3 "Advanced: The Scathing Shore": hunt all, Seregios, Black Diablos, Rajang one after another (4U
         spawn lists 0 / 1 / 2, night Dunes); subquest: wound his back
Rank: G4 (the user, 2026-11-29: GU's own Diablos G quests are all G4, q11403 / q11406 / q11448). No 114NN quest ID is
free (C), so the three keep their 113NN IDs and are G4 by their quest files: star byte +0x12 14, every other byte from
a GU G4 hub quest (templates, rows, box, money). GU puts a quest on its board, star tab, star list and Hunt of the Day by
that byte, and the ID's digits only give the hub and the rank class (113NN and 114NN are both "hub G", C: is_G 0x3b9e50,
the loader filter 0x3b8090, board_put 0x3bb318 with the star of record +14). The one GU place where ID star 13 and 14
differ is the clear-award counter 0x3b85d8 ("all G★N quests cleared"): the core hook quest_award_star (module/quest.c)
gives it the file's star for ported hub quests (notes/plan.md, G4).
Sources (C unless marked):
  GU template  per quest (QUESTS): a GU G4 hub quest of the same kind, not urgent, no Hyper record (stars / class
               bytes, board, entry level +0x1A 8 as GU's Diablos G4 quests, start area, flags, money, small-monster
               tables, questPlus, GMD unk word): q11406 (GU's own Diablos G4 hunt "Beware Twin Horns", three intruder
               slots, re-staged 22 -> 5), q11467 (a G4 two-target hunt, rule 1, re-staged 8 -> 5), q11485 (a G4 "hunt
               all large monsters", type 5, board 10 and spawn type as q11363, re-staged 2 -> 5; GU has no G4 hunt-all
               on the Dunes).
  Boss records per boss: its role's record in a GU G4 quest (restore, HP, attack, other, byte 7: QUESTS roles) and
               its species' size table / stamina bytes (9 / 10: species_bytes, the most common over GU's records of the
               species on the same board family and rank tier; Black Diablos takes Diablos'). The 4U rows give each role
               its GU one: m10921's 61 is every 4U G2 one-boss hunt's row (the Desert Seltas' notes) -> GU's own Diablos
               G4 hunt q11406's main (74 / 97 / 87, also q11464's Diablos); m10926's two 42 (every 4U G2 two-boss hunt's)
               -> q11467's second record (57 / 97 / 87) for both (S: GU has no Diablos two-target quest); m11011's three
               equal 37 (Rajang's attack 105 against 107) -> q11485's second record (55 / 98 / 87, every first record of
               GU's G4 hunt-alls q11470 / q11471 / q11484 / q11485) for all three (4U gives them one row). Intruders:
               q11403's Diablos intruder (62 / 97 / 87, GU's most common G4 intruder row).
  Names        Black Diablos = the stand-in Diablos (allocations.toml standin_id 0x7), swapped to 0x207 at spawn by
               module/main.c; where a real Diablos is in the quest (11378's intruder, 11379's target) he is named by
               Bloodbath Diablos 0x407 (allocations.toml standin_alt; the same GU class, the Stygian / Black Gravios rule).
  Intruders    4U's list (+0x30, tour4u.intruders_4u): weight per entry; 4U's chance / first minute / first check
               (tour4u.intrude_4u) -> +0xCC / +0xCD / +0xCE; GU's weights of slots 2..4 at +0xD2..; limits +0xCF..+0xD1
               0 (as tour4u; G3 quests hold 00 00 0a, meaning G). Brute Tigrex (4U em12) is no GU monster: left out, the
               other weights scaled to 100 (Rathian 57, Diablos 43), a DEVIATION (logged).
  Waves        m11011: GU's quest start spawns slots 0 / 1 only; the boss spawn type +0xB2 = the row of 4U's waves
               (quest4u.spawn_type), quest type 5, every round 0 (the Desert Seltas' rule, GU's q11363 / q11360).
  Subquest     4U 0x204 {em, part} -> GU type 8 {spawn ID, code}: part 2 horn = code 1, part 3 back = code 2 (C: GU
               q11406 "Break Diablos's horns" code 1, q11464 "Wound Diablos's back" code 2).
  Supply box   a GU G4 hub box on the Dunes of the same objective type (supp_tpl) with its delivery groups (+0x58): 4 Maps,
               Cool Drinks on GU's hot day Dunes (11379), Hot Drinks on the night Dunes (11378 / 11380, allocations.toml
               quest_maps: quest4u.night_drinks, 2026-12-08): q11445's (G4 hunt). The hunt-all takes q11363's (G3 hunt-all on the Dunes,
               supp_star): GU has no G4 hunt-all there, and GU's G3 and G4 Dunes boxes share their base items and
               delivery groups (C: q11327 against q11445), only the quest's own extras differ.
  Sub money    where the template's subquest is another kind (sub_money): GU's own Diablos G4 wound subquest of the same
               part: q11406 "Break Diablos's horns" (code 1, 4500 / 450 / 100), q11464 "Wound Diablos's back" (code 2,
               the Dunes, 4500 / 450 / 120).
  Rewards      his own materials (items_em007_02.py, appended IDs) and the other 4U items as its OTHER_4U_GU, else by
               English name; a 4U item GU lacks is left out, logged. Reward slots 3 / 4 = GU's empty row rem_000000.
  Frenzy       m11011's spawn byte +0xF (Seregios 1, Black Diablos 1, Rajang 3; C): the core frenzy engine's rows
               (module/frenzy.c s_quests, by the spawned ID); Seregios and Rajang load the frenzy package's arcs
               (package.toml requires "frenzy"). Board: 4U's OUTBREAK icon after the boss icons (quest4u.outbreak_icons,
               4U's +0xE8 order). m10921's one frenzied monster is its Brute Tigrex intruder, left out with him.
  Small monsters 4U's first set per area (the Desert Seltas' esl_4u).
"""
import argparse, collections, os, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MON = os.path.dirname(HERE)                         # monsters/black_diablos
ROOT = os.path.dirname(os.path.dirname(MON))
sys.path.insert(0, os.path.join(ROOT, 'tools'))     # core converters + paths.py
import paths                        # noqa: E402
sys.path.insert(0, paths.GU_PY)
import alloc, quest4u, tour4u       # noqa: E402
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, 'monsters', 'desert_seltas', 'tools'))
import items_em007_02               # noqa: E402
import build_seltas_quest as DS     # noqa: E402  the Desert Seltas' readers (4U quest files, GU records, small monsters)
from items4u import EXE, msg4u, text_4u   # noqa: E402
from quest4u import arc_files, text4u, ref, T_SET, T_ESL, T_REM, T_SUPP, T_PLUS, REWARD_ROWS_4U, SUB_ROW_4U  # noqa: E402
from romfs import RomFS             # noqa: E402

ALLOC = alloc.monster('black_diablos')
EM_ID, BOSS_ID = ALLOC['em_id'], ALLOC['standin_id']   # 0x207; Diablos 0x7, swapped at spawn
ALT, ALT_QUESTS = ALLOC['standin_alt'][0], ALLOC['standin_alt'][1:]   # Bloodbath Diablos 0x407 where a Diablos is
EM_4U = 100
STAGE_GU = {17: 5, 18: 5}           # 4U Dunes (day, night) -> GU Dunes (GU has no night Dunes)
STAR, TIER = 14, 5                  # GU hub G4 (questData +0x12 star, +0x13 rank tier; docstring: Rank)
ICON = alloc.board_byte(ALLOC['ui_icon'])   # board icon: his cell (module/icons.c; 4U +0xE8 = 110)
ICON_GU = {0x7: 1002, 0x1: 409, 0x4d: 606, 0x17: 640}  # GU quests whose first boss is that monster: its icon (C)
INTRUDER_ICON = 106                 # GU's board icon of an intruder (C: q11124 / q11217 / q11308 [.., 106])
INTRUDER_SLOTS = tour4u.INTRUDER_SLOTS
INTRUDER_FLAG = 0x8                 # questData +0x16F bit 3: set exactly with +0xCC (C)
URGENT = 0x1
NAME_4U = {12: 'Brute Tigrex'}      # 4U emName names it like its base ("Tigrex"): no GU monster
NO_GU = {12}                        # 4U intruders with no GU monster: left out (docstring: Intruders)
REM_EMPTY = struct.pack('<fI', 1.0, 1) + bytes(176)     # GU's rem_000000 (184 B, no group; C: q10706)
REWARD_SUBST = {1538: 1430,         # 4U Twisted Stouthorn (Diablos' G horn, m10926's rewards) -> GU Diablos Hardhorn
                                    # (GU Diablos' G horn; the weapons' substitute, Tidal Najarala's rule)
                1643: 351}          # Strong Armor Sphere -> King Armor Sphere (Gogmazios' / G Crimson's choice)
# k = index in allocations.toml quests; num = 4U quest; tpl = GU template (tpl_stage: its stage when re-staged);
# supp_tpl = the GU hub quest whose box replaces the template's (supp_star: its star when another, docstring: Supply
# box); roles = per boss in spawn order: (GU quest, slot) whose record gives restore / rows / byte 7; intruder = the same
# for every intruder; sub = ('break', 4U em, GU code); sub_money = the GU quest whose sub money it takes where the
# template's subquest is another kind (docstring: Sub money)
QUESTS = [
    dict(k=0, num=10921, tpl=11406, tpl_stage=22, supp_tpl=11445, roles=[(11406, 0)], intruder=(11403, 3),
         sub=('break', 100, 1)),
    dict(k=1, num=10926, tpl=11467, tpl_stage=8, supp_tpl=11445, roles=[(11467, 1), (11467, 1)], sub=('break', 99, 1),
         sub_money=11406),
    dict(k=2, num=11011, tpl=11485, tpl_stage=2, supp_tpl=11363, supp_star=13, roles=[(11485, 1)] * 3,
         sub=('break', 100, 2), sub_money=11464),
]
_SETS = {}           # setEmMain name -> data over every quest built: one content per name, as GU's


def species_bytes(R, gid, hub, tier):
    """(byte 9, byte 10) of GU's boss records of species gid (size table, stamina): the most common over GU's quests of
    the same board family (hub / village) and rank tier (+0x13), a tie broken by the count over all its records, and
    all its records where GU has none there (C: GU's size tables go by rank, e.g. Seregios 18 / 1 at High Rank, 37 / 3
    at hub G; the verify helper's rule, 2026-11-29)"""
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
        return (ALT if qid in ALT_QUESTS else BOSS_ID), EM_ID
    gid = ems[msg4u('eng')['emName'][em]]
    return gid, gid


def set_name(stage, gid, k, slot):
    """setEmMain names, one content per name (asserted over the quests built): b_mSSemNNN_VV with VV = 70 + 5 k + slot;
    GU's own names stay below 60 and the earlier ports' use 60..69 / 80..99 on other ems (C: their builders)"""
    assert k < 6 and slot < 5, (k, slot)
    return 'b_m%02dem%03d_%02d' % (stage, gid & 0xff, 70 + 5 * k + slot)


def gu_icon(R, gid):
    q = ICON_GU[gid]
    d = DS.quest_data(R, q)
    assert struct.unpack_from('<H', d, 0x64)[0] == gid and d[0xD6], (hex(gid), 'icon quest', q)
    return d[0xD6]


def build(R, ems, gu_item, zmap, out, spec, hp_table=None):
    k, num, tpl_id = spec['k'], spec['num'], spec['tpl']
    qid = ALLOC['quests'][k]
    sid, m4 = '%07d' % qid, 'm%05d' % num
    q4 = DS.quest_4u(num)
    sp = DS.spawns_4u(q4)
    names4 = msg4u('eng')['emName']
    bosses = [dict(em=s[0], count=s[1], area=s[2], pos=s[3], ang=None, round=r, frenzy=s[6], block=i, slot=i,
                   role=spec['roles'][i])
              for i, (s, r) in enumerate(zip(sp, DS.rounds(sp)))]
    assert len(bosses) == len(spec['roles']) and all(b['count'] == 1 for b in bosses), (m4, [b['em'] for b in bosses])
    # intruders (tools/tour4u.py readers): weights, 4U's chance / minute / first check
    intr, dropped = [], []
    o = struct.unpack_from('<I', q4, tour4u.INTRUDERS_4U)[0]
    if o and struct.unpack_from('<I', q4, o)[0] != 0xffff:
        for w, em, area, pos, ang in tour4u.intruders_4u(q4):
            if not w: continue
            (dropped if em in NO_GU else intr).append((w, em, area, pos, ang))
    if intr:
        tot = sum(w for w, *_ in intr)
        weights = [round(100 * w / tot) for w, *_ in intr]
        weights[0] += 100 - sum(weights)
        assert len(intr) <= len(INTRUDER_SLOTS) and len(bosses) <= INTRUDER_SLOTS[0], (m4, intr)
        for (w, em, area, pos, ang), slot, gw in zip(intr, INTRUDER_SLOTS, weights):
            bosses.append(dict(em=em, count=1, area=area, pos=pos, ang=ang, round=0, frenzy=0, block=2, slot=slot,
                               role=spec['intruder'], weight=gw, weight4=w))
    stage = STAGE_GU[q4[0xC4]]
    tpl = arc_files(R.read('/nativeNX/loc/arc/quest/q%07d.arc' % tpl_id))
    objs, sub4 = DS.objectives_4u(q4)

    # --- questData: the template's (rank, board, start area, flags, money), then 4U's values
    qd = bytearray(tpl['loc\\quest\\questData\\questData_%07d' % tpl_id][1])
    assert len(qd) == quest4u.QD_SIZE and qd[0x14] == spec.get('tpl_stage', stage), (tpl_id, 'not on the stage')
    # +0x11: 10 on GU's G3 hunts, 8 on its two-target hunt q11352 (role G): the template's
    assert (qd[0x12], qd[0x13]) == (STAR, TIER) and qd[0x11] in (8, 10) and qid >= 10000, (tpl_id, 'board / star / rank')
    assert not struct.unpack_from('<H', qd, 0x16F)[0] & URGENT, (tpl_id, 'template is an urgent quest')
    assert not any(qd[0xAD:0xB2] + qd[0xB3:0xCC]), (tpl_id, 'template with more spawn settings than the +0xA8 condition'
                                                     ' and the spawn type +0xB2')
    qd[0x14] = stage
    struct.pack_into('<I', qd, 0x0C, qid)
    qd[0x16] = struct.unpack_from('<I', q4, 0xB4)[0]       # minutes (4U)
    qd[0xA8:0xAD] = bytes(5)                                # GU's spawn condition (the Desert Seltas' rule)
    # objectives: hunt (1); 4U's hunt all (+0xA0 8) = GU's own "hunt all large monsters" (the template's, type 3)
    if q4[0xA0] == 8:
        kind = 'hunt all'
        assert struct.unpack_from('<BHH', qd, 0x1F) == (3, 0, 0) and qd[0x10] == 5, (tpl_id, 'not a hunt-all template')
        assert len(objs) == 1 and objs[0][0] == 1, (m4, objs)
        qd[0x1D] = 0
    else:
        kind = 'hunt'
        assert all(t == 1 for t, _, _ in objs) and 1 <= len(objs) <= 2, (m4, objs)
        targets = [(1, gu_of(e, qid, ems)[1], n) for t, e, n in objs]
        qd[0x1D] = len(targets) - 1                         # two targets: rule 1, both (GU's two-target hunts, q11352)
        qd[0x1F:0x29] = bytes(10)
        for i, t in enumerate(targets):
            struct.pack_into('<BHH', qd, 0x1F + 5 * i, *t)
    lists = sorted({s[4] for s in sp})
    if len(lists) > 1:                                      # docstring: Waves (issue #53)
        qd[0x10] = 5
        qd[0xB2] = quest4u.spawn_type([sum(1 for s in sp if s[4] == li) for li in lists])
        for b in bosses: b['round'] = 0
    # subquest: wound a part
    sub = spec['sub']
    assert sub[0] == 'break' and sub4[0] == 0x204 and sub4[1] == sub[1], (m4, 'the 4U subquest is not this wound', sub4)
    struct.pack_into('<BHH', qd, 0x29, 8, gu_of(sub[1], qid, ems)[1], sub[2])
    sub_money = 'the template\'s'
    if tpl['loc\\quest\\questData\\questData_%07d' % tpl_id][1][0x29] != 8:
        # the sub money of a GU quest of this rank with a wound subquest (the Desert Seltas' sub_money rule)
        mq = DS.quest_data(R, spec['sub_money'])
        assert (mq[0x12], mq[0x13], mq[0x29], mq[0x2C]) == (qd[0x12], qd[0x13], 8, sub[2]), (
            'sub money quest of another rank / kind / part',)
        for o in (0x3D, 0x49, 0x51):
            qd[o:o + 4] = mq[o:o + 4]
        sub_money = 'GU q%d\'s' % spec['sub_money']
    else:
        assert 'sub_money' not in spec, (tpl_id, 'the template has a wound subquest: its own sub money')
    # a GU hub box (4 players) with its delivery groups
    st_id = spec['supp_tpl']
    st = arc_files(R.read('/nativeNX/loc/arc/quest/q%07d.arc' % st_id))
    supp = st['quest\\supp\\' + DS.link_names(st, st_id)[1][13]][1]
    sq = st['loc\\quest\\questData\\questData_%07d' % st_id][1]
    assert (sq[0x12], sq[0x13], sq[0x1F], sq[0x14]) == (spec.get('supp_star', qd[0x12]), qd[0x13], qd[0x1F], stage), (
        'supp_tpl of another rank / objective type / map', st_id)
    qd[0x58:0x60] = sq[0x58:0x60]
    supp = quest4u.night_drinks(R, qid, supp)   # 11378 / 11380 on the night Dunes: Hot Drinks (quest4u.night_drinks)

    # --- boss records: the role's record (restore, rows, byte 7), the species' bytes 9 / 10, 4U's size %
    recs, info = [bytes(13)] * 5, []
    for b in bosses:
        named, spawn = gu_of(b['em'], qid, ems)
        rq, rs = b['role']
        role = DS.boss_records(DS.quest_data(R, rq))[rs]
        assert role[0] and role[1] == 0 and role[2] == 0 and role[3] == 1, (rq, rs, role)
        f9, f10 = species_bytes(R, 0x7 if b['em'] == EM_4U else spawn, True, TIER)
        hp = hp_table if (hp_table is not None and b['em'] == EM_4U) else role[4]
        size = DS.stats_block(q4, b['block'])[0] or 100
        recs[b['slot']] = struct.pack('<HBBBBBBBHBB', named, 0, 0, role[3], hp, role[5], role[6], role[7], size, f9, f10)
        info.append('slot %d %#x %d/%d/%d (q%d slot %d) size %d bytes 9 / 10 %d / %d round %d%s' % (
            b['slot'], named, hp, role[5], role[6], rq, rs, size, f9, f10, b['round'],
            ' weight %d (4U %d)' % (b['weight'], b['weight4']) if 'weight' in b else ''))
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
    main = [b for b in bosses if 'weight' not in b]                    # intruders come after the bosses (above)
    icons = [ICON if b['em'] == EM_4U else gu_icon(R, gu_of(b['em'], qid, ems)[1]) for b in main]
    if any(b['frenzy'] for b in main):
        icons += quest4u.outbreak_icons(q4)
    icons += [INTRUDER_ICON] * (len(main) < len(bosses))
    qd[0xD6:0xDB] = bytes((icons + [0] * 5)[:5])
    for i, lang in enumerate(quest4u.QLANGS):
        qd[0xDF + 20 * i:0xDF + 20 * (i + 1)] = ref(quest4u.T_GMD, '%s_%s' % (sid, lang))

    # --- questLink + resources: 15 refs = 5 setEmMain, 3 emSetList, 5 rem (A, B, slot 3, slot 4, subquest), supp, questPlus
    tlink, tnames = DS.link_names(tpl, tpl_id)
    assert tnames[0] != 'b_m00em000_00', tpl_id
    base_set = tpl['quest\\boss\\setEmMain\\' + tnames[0]][1]
    res, setrefs = [], ['b_m00em000_00'] * 5
    for b in bosses:                       # the template's first setEmMain, 4U's area and floats, the round
        se = bytearray(base_set)
        if b['ang'] is None:
            x, y, z, rot = b['pos']
        else:                              # an intruder: tour4u's record (16-bit angle -> degrees)
            (x, y, z), rot = b['pos'], tour4u.degrees(b['ang'])
        struct.pack_into('<I', se, 8, b['round'])
        struct.pack_into('<I4f', se, 0x0C, b['area'], rot, x, y, z)
        n = set_name(stage, gu_of(b['em'], qid, ems)[0], k, b['slot'])
        assert _SETS.setdefault(n, bytes(se)) == bytes(se), ('setEmMain %s differs between quests' % n)
        res.append(('quest\\boss\\setEmMain\\' + n, T_SET, bytes(se)))
        setrefs[b['slot']] = n
    res.append(('quest\\boss\\setEmMain\\b_m00em000_00', T_SET, tpl['quest\\boss\\setEmMain\\b_m00em000_00'][1]))
    esl_data, nzak, zak_out = DS.esl_4u(q4, zmap)
    esl = ['z_m%02dd_%d' % (stage, qid), 'z_m00d_000', 'z_m00d_000']
    res.append(('quest\\zako\\emSetList\\' + esl[0], T_ESL, esl_data))
    res.append(('quest\\zako\\emSetList\\z_m00d_000', T_ESL, tpl['quest\\zako\\emSetList\\z_m00d_000'][1]))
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
    frenzy = ['%s %d' % (names4[b['em']], b['frenzy']) for b in bosses if b['frenzy']]
    print('quest %d = 4U %s (tpl q%d): star %d class %d stage %d, %d min, %s %s rule %d, type %d spawn type %d, sub %s '
          '(money %s); bosses %s; icons %s; box GU q%d; small monsters %d%s%s%s%s; "%s"' % (
              qid, m4, tpl_id, qd[0x12], qd[0x13], stage, qd[0x16], kind, qd[0x1F:0x29].hex(' '), qd[0x1D], qd[0x10],
              qd[0xB2], qd[0x29:0x2E].hex(' '), sub_money, info, list(qd[0xD6:0xDB]), st_id, nzak,
              ' (left out: %s)' % ', '.join(zak_out) if zak_out else '',
              '; intruders +0xCC %s' % qd[0xCC:0xD5].hex(' ') if intr else '',
              '; 4U intruders with no GU monster LEFT OUT (deviation): %s' % [(w, NAME_4U.get(e, names4[e]))
                                                                             for w, e, *_ in dropped] if dropped else '',
              '; 4U frenzy states %s (module/frenzy.c s_quests)' % ', '.join(frenzy) if frenzy else '', t4['eng'][0]))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--hp-table', type=int, help='his vital (HP) table byte instead of the role\'s (shorter tests)')
    ap.add_argument('--out', default=os.path.join(MON, 'romfs'))
    ap.add_argument('--only', type=int, help='build only this GU quest ID')
    a = ap.parse_args()
    R = RomFS(paths.GU_ROMFS)
    names = DS.gu_names(R)
    by_name = {n: ids[0] for n, ids in names.items()}
    mats = items_em007_02.materials(R)
    names4 = text_4u('eng')[0]
    ours = {k: ALLOC['items'][0] + i for i, k in enumerate(items_em007_02.ITEMS_4U)}
    ours.update(items_em007_02.OTHER_4U_GU)
    ours.update(REWARD_SUBST)

    def gu_item(k):
        if k in ours: return ours[k]
        if names4[k] in by_name: return by_name[names4[k]]
        print('reward: 4U %d %s has no GU item (left out)' % (k, names4[k]))
        return None
    assert mats.gu_item(items_em007_02.ITEMS_4U[0]) == ALLOC['items'][0]
    ems = tour4u.gu_ems(R)
    zmap = DS.small_gu()
    for spec in QUESTS:
        if a.only in (None, ALLOC['quests'][spec['k']]):
            build(R, ems, gu_item, zmap, a.out, spec, a.hp_table)


if __name__ == '__main__':
    main()
