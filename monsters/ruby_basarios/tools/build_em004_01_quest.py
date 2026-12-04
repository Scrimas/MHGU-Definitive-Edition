"""build_em004_01_quest.py : Ruby Basarios' quests for MHGU (QUESTS: 11131 Hub G1, 10551 Hub HR5), appended to GU's
quest list by the core (module/quest.c quest_group_append; allocations.toml quests + quest_append).

  build_em004_01_quest.py [--out DIR] [--test-hp N]

No quest of the 4U base ROM spawns em039 (C, 2026-11-10: dump/romfs/loc/data/quest00 / 01.arc, every spawn list, notes/
plan.md Phase 0), so there is no 4U quest to port: his 4U quests, if any, are event / DLC quests outside the dump
(dump/extdata_4u). Both quests are ADDITIONS on GU single-Basarios hunts (G: q11328, stage 24; HR: q10545, stage 8)
with the boss swapped to Ruby Basarios:
  boss record   Basarios 0x4 = the stand-in the loader sees (allocations.toml standin_id), swapped to 0x104 at spawn by
                module/main.c; the objective names the real ID 0x104 (as Black Gravios' quests); GU's rows (G1's for
                11131, STARS_G1 / ROWS_G1; G: 4U's own rows for him are unknown)
  board icon    Ruby Basarios' cell (module/icons.c)
  text          QUESTS: title, objective, summary (quest4u.gu_wrap) and client in English in every language (no 4U
                text exists); failure, small monsters and the HR subquest the template's own, per language
  rewards       0.5.4: rows A / subquest = his 4U body carves, row B = his 4U break group 0 (rank per quest), slots 3 / 4
                empty (AURA_AT)
  aura          0 (the G template q11328 is a Hyper quest: 0.5.4)
  supply box, small monsters   the template's (G)
  files         setEmMain / rem / supp resources under names of their own (one content per setEmMain name, as GU's)
"""
import argparse, os, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MON = os.path.dirname(HERE)                         # monsters/ruby_basarios
ROOT = os.path.dirname(os.path.dirname(MON))
sys.path.insert(0, os.path.join(ROOT, 'tools'))     # core converters + paths.py
import paths                        # noqa: E402
sys.path.insert(0, paths.GU_PY)
import alloc, quest4u               # noqa: E402
from quest4u import arc_files, ref, T_SET, T_REM, T_SUPP, T_PLUS, T_ESL   # noqa: E402
from romfs import RomFS             # noqa: E402

ALLOC = alloc.monster('ruby_basarios')
EM_ID, BOSS_ID = ALLOC['em_id'], ALLOC['standin_id']     # 0x104; Basarios 0x4, swapped at spawn
ICON = alloc.board_byte(ALLOC['ui_icon'])
TPL = 10545                                              # GU Hub HR5 single Basarios hunt, stage 8
TPL_G = 11328                                            # GU G-rank (class 5) single Basarios hunt, stage 24 (--g-rank: tests his 7/81 roar)
# --g-rank puts it on the Hub G1 board (0.4.3, so a save that has just reached G rank can take it): GU has no G1 Basarios quest,
# so q11328 (G3, 13 stars) is the template with GU's G1 values written in. C, scan of q11101..q11130 (v1.4 RomFS): every G1 hub
# quest has stars 11 and class 5 (so 7/81 is still picked); the boss record's HP / attack / defense rows (+5..+7) of the 19
# single-boss G1 hunts are 60 / 81 / 84 in 7 of them (the majority; q11328's are 102 / 108 / 96). The ID (allocations.toml,
# 111NN = Hub G1) decides the hub; byte +8 of the record and the rewards stay the template's (G).
STARS_G1 = 11
ROWS_G1 = (60, 81, 84)
# 0.5.4 (the user, 2026-11-30: "why is it hyper", "give it the same drops it had in mh4u"). q11328 is a HYPER quest: boss record +3
# (aura) = 1 (C, as Black Gravios' issue #53 / Stygian's q10724): he spawned Hyper, and its reward rows are GU Hyper Basarios'
# (Hyper Cortex / sacs / extracts, Hyper Hunter tickets, Horns Coins). Now aura 0, and the rows are CONSTRUCTED from his 4U G tables
# (no 4U quest of his exists): row A and the subquest row = his 4U G body carve table (odds as 4U's), row B = his 4U G break group
# 0 (0x68effc lookup, items4u.breaks_em), slots 3 / 4 = GU's empty rem_000000 (as GU's regular single-boss G hunts, q11240 / q11107)
AURA_AT = 0x64 + 3
REM_EMPTY = 'rem_000000'


def rem_row(groups):
    """GU rem (184 B, quest4u.rem_4u's layout): groups [(condition, [(GU item, count, chance)])]"""
    head = b''.join(bytes([c, len(e)]) for c, e in groups)
    body = b''.join(b''.join(struct.pack('<HBB', *x) for x in e) + struct.pack('<HBB', 0, 0, 0xFF) for _, e in groups)
    d = struct.pack('<fI', 1.0, 1) + head + bytes(16 - len(head)) + body
    assert len(d) <= 184 and all(sum(x[2] for x in e) == 100 and len(e) <= 40 for _, e in groups)
    return d + bytes(184 - len(d))


def own_rows(rank4u):
    """(row A, row B) from his 4U tables of rank rank4u (2 High, 3 G; see above), with the GU items of tools/items_em004_01.py"""
    import hagi4u, items4u, items_em004_01
    exe = hagi4u.exe()
    gu_item = items_em004_01.materials().gu_item
    _, high, g, _ = hagi4u.record_4u(exe, hagi4u.carve_record_4u(exe, 39, 0))
    body = [(gu_item(item), n, c) for n, c, item in hagi4u.table_4u(exe, high if rank4u == 2 else g)]
    (_, brk), = items4u.breaks_em(exe, 39, [(0, 1)], rank4u, gu_item)
    a, b = rem_row([(1, body)]), rem_row([(1, [(item, n, c) for c, n, item in brk])])
    print('reward row A (4U rank %d body carves): %s' % (rank4u, body))
    print('reward row B (4U rank %d break group 0): %s' % (rank4u, [(item, n, c) for c, n, item in brk]))
    return a, b


# 0.5.8 (the user, 2026-11-30: "add the proper hr and grank quest"): two quests, no test text. Neither has a 4U original (no 4U base-ROM
# quest spawns em039: his 4U quests are guild / event ones outside the dump), so both are ADDITIONS on GU single-Basarios templates:
#   High Rank 10551 (Hub HR5, allocations.toml; 10549 until 0.5.9, Red Khezu's upstream): GU q10545 (Hub HR5, stage 8, regular Basarios, aura 0), his 4U High rows; his HR gear
#     (Basarios U, the Oregalore / Beating Gunrock lines) needs these materials.
#   G rank 11131 (Hub G1, as since 0.4.3): GU q11328 (G3, Hyper: aura cleared) with GU's G1 stars / rows, his 4U G rows.
# text: [title, objective, failure, summary, other monsters, client, subquest]. None = the template's own string in each
# language (2026-12-01, the user's G card: "Main Monsters -" and the summary in one squeezed line): GU's failure wording,
# the template stage's small monsters (the card lists them under "Main Monsters"), its subquest; the summary goes
# through quest4u.gu_wrap.
QUESTS = [
    dict(qid=11131, tpl=TPL_G, g=True, rank4u=3, set_name='b_m08em004_60',
         text=['The Crimson Rock Wyvern', 'Hunt a Ruby Basarios', None,
               'A Basarios with a hide of ruby crystal has settled in. It flings rocks that burst into crystal shards, and '
               'the shards it leaves behind can be mined. Show it what a G Rank hunter can do!',
               None, 'Guild Geologist', 'Wound the Ruby Basarios']),
    dict(qid=10551, tpl=TPL, g=False, rank4u=2, set_name='b_m08em004_61',
         text=['Jewel of the Volcano', 'Hunt a Ruby Basarios', None,
               'A crimson Basarios, its back studded with ruby, has been spotted. Its crystals are worth a fortune to any smith, '
               'if you can bring it down.', None, 'Guild Geologist', None]),   # subquest None: q10545's own (a delivery)
]


def build(R, out, q, test_hp=None):
    qid, TPLq, SET_NAME, TEXT = q['qid'], q['tpl'], q['set_name'], q['text']
    assert qid in ALLOC['quests'], ('allocations.toml ruby_basarios quests', qid)
    sid = '%07d' % qid
    tpl = arc_files(R.read('/nativeNX/loc/arc/quest/q%07d.arc' % TPLq))
    qd = bytearray(tpl['loc\\quest\\questData\\questData_%07d' % TPLq][1])
    assert len(qd) == quest4u.QD_SIZE and qd[0x1F] == 1 and struct.unpack_from('<H', qd, 0x20)[0] == BOSS_ID, 'template'
    assert [struct.unpack_from('<H', qd, 0x64 + 13 * k)[0] for k in range(5)] == [BOSS_ID, 0, 0, 0, 0], 'template bosses'
    struct.pack_into('<I', qd, 0x0C, qid)
    struct.pack_into('<H', qd, 0x20, EM_ID)                 # the objective names the real ID (as Black Gravios')
    sub = struct.unpack_from('<BHH', qd, 0x29)
    if sub[0] == 8 and sub[1] == BOSS_ID:                   # a wound / sever subquest on the boss: its real ID too
        struct.pack_into('<BHH', qd, 0x29, 8, EM_ID, sub[2])
    if q['g']:                                               # Hub G1 (see STARS_G1)
        assert qd[0x12] == 13 and qd[0x13] == 5 and tuple(qd[0x64 + 5:0x64 + 8]) == (102, 108, 96), 'G template'
        qd[0x12] = STARS_G1
        qd[0x64 + 5:0x64 + 8] = bytes(ROWS_G1)
        assert qd[AURA_AT] == 1, 'G template no longer Hyper: check the reward rows below'
    else:
        assert qd[AURA_AT] == 0 and qd[0x13] == 3, 'HR template'
    qd[AURA_AT] = 0                                          # never Hyper (0.5.4)
    if test_hp is not None:                                  # a short test: the boss HP row (em_nando_tbl, 0 = x0.1)
        qd[0x64 + 5] = test_hp
    qd[0xD6] = ICON
    for i, lang in enumerate(quest4u.QLANGS):
        qd[0xDF + 20 * i:0xDF + 20 * (i + 1)] = ref(quest4u.T_GMD, '%s_%s' % (sid, lang))

    tlink = tpl['loc\\quest\\questLink\\questLink_%07d' % TPLq][1]
    # 15 refs: 5 setEmMain, 3 emSetList, 5 rem (A, B, slot 3, slot 4, subquest), supp, questPlus
    tn = [tlink[8 + 20 * i + 4:8 + 20 * (i + 1)].split(b'\0')[0].decode() for i in range(15)]
    assert tn[1:5] == [tn[4]] * 4 or len(set(tn[1:5])) == 1, ('template has more than one boss set', tn[:5])
    assert SET_NAME not in tn, 'setEmMain name taken by the template'
    res = []
    se = bytes(tpl['quest\\boss\\setEmMain\\' + tn[0]][1])
    res.append(('quest\\boss\\setEmMain\\' + SET_NAME, T_SET, se))
    res.append(('quest\\boss\\setEmMain\\' + tn[1], T_SET, tpl['quest\\boss\\setEmMain\\' + tn[1]][1]))
    for n in sorted(set(tn[5:8])):
        res.append(('quest\\zako\\emSetList\\' + n, T_ESL, tpl['quest\\zako\\emSetList\\' + n][1]))
    row_a, row_b = own_rows(q['rank4u'])                     # 0.5.4: his own rows, slots 3 / 4 empty (see AURA_AT)
    rem_names = ['rem_t%05da0' % qid, 'rem_t%05db0' % qid, REM_EMPTY, REM_EMPTY, 'rem_t%05da0' % qid]
    rem_data = {rem_names[0]: row_a, rem_names[1]: row_b, REM_EMPTY: struct.pack('<fI', 1.0, 1) + bytes(176)}
    for n in sorted(set(rem_names)):
        res.append(('quest\\rem\\' + n, T_REM, rem_data[n]))
    res.append(('quest\\supp\\supp_' + sid, T_SUPP, tpl['quest\\supp\\' + tn[13]][1]))
    res.append(('quest\\plus\\questPlus_' + tn[14], T_PLUS, tpl['quest\\plus\\questPlus_' + tn[14]][1]))
    link = tlink[:8] + ref(T_SET, SET_NAME) + b''.join(ref(T_SET, n) for n in tn[1:5])
    link += b''.join(ref(T_ESL, n) for n in tn[5:8])
    link += b''.join(ref(T_REM, n) for n in rem_names) + ref(T_SUPP, 'supp_' + sid) + ref(T_PLUS, tn[14])
    assert len(link) == 308
    GMD_AT = (0, 4, 5, 2, 3, 1, 6)                           # TEXT field -> the GMD string (quest4u.quest_gmds order)
    def own(lang):
        tstrs = quest4u.gmd_unpack(tpl['%s\\quest\\questData\\questData_%07d_%s' %(lang, TPLq, lang)][1])[1]
        return [tstrs[GMD_AT[f]].decode('utf-8') if s is None else quest4u.gu_wrap(s) if f == 3 else s
                for f, s in enumerate(TEXT)]
    t4 = {lang: own(lang) for lang in quest4u.LANGS}
    gmds = quest4u.quest_gmds(tpl, TPLq, sid, t4)
    quest4u.write(out, quest4u.assemble(res, link, gmds, bytes(qd), sid))
    print('quest %d = GU q%d with Ruby Basarios (an addition, no 4U original): stars %d class %d stage %d, objective '
          '%s, sub %s, setEmMain %s, "%s"' % (qid, TPLq, qd[0x12], qd[0x13], qd[0x14], qd[0x1F:0x29].hex(' '),
                                              qd[0x29:0x2E].hex(' '), SET_NAME, TEXT[0]))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--out', default=os.path.join(MON, 'romfs'))
    ap.add_argument('--g-rank', action='store_true', help='(kept for build.py: both quests are always built)')
    ap.add_argument('--test-hp', type=int, help="boss HP row of em_nando_tbl instead of the template's (0 = x0.1 HP, "
                                                'for short tests)')
    a = ap.parse_args()
    R = RomFS(paths.GU_ROMFS)
    for q in QUESTS:
        build(R, a.out, q, a.test_hp)


if __name__ == '__main__':
    main()
