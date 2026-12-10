"""notes_em021_01.py : Emerald Congalala in the Hunter's Notes large-monster list -> data file sections NOTE + TXTA
(gen/*-notes.sec; tools/notes4u.py for the tables and the format).

  notes_em021_01.py          write the sections
  notes_em021_01.py show     print it only

Description = 4U emExp[18]. No tips page: GU Congalala's page is GU's own text about the normal one (Monoblos' rule).
Record as GU's Congalala entry 115 (C: name entry 121, em 0x15, type 5 fanged beast, capturable, size records shown),
listed right after it (GU lists every variant next to its base). Threat 5 (G: one step above GU's Congalala 4, Purple
Gypceros' rule; 4U's own value not located). Its entry 140 is past the save map: module/notes.c shows it as soon as one
of its quests is cleared and writes nothing; the quest here (quests[0]) is only what the unlock table names. Its name
entry 272 is an appended one (tools/alloc.py NAME_GU_COUNT): the record holds it as a u32, as GU's do.
"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MON = os.path.dirname(HERE)                         # monsters/emerald_congalala
ROOT = os.path.dirname(os.path.dirname(MON))
sys.path.insert(0, os.path.join(ROOT, 'tools'))     # core converters + paths.py
import alloc, notes4u

NAME = 'emerald_congalala'
EM4U = 18                                # 4U em number = emName / emExp index
CONGALALA = 115                          # GU's Congalala entry (name entry 121, em 0x15)
THREAT = 5


def main():
    gu = notes4u.gu_record(CONGALALA)
    kind, large, capturable, sizes = gu[2], gu[6], gu[7], gu[8]
    secs = notes4u.sections(NAME, kind, THREAT, CONGALALA, alloc.monster(NAME)['quests'][0],
                            desc=lambda t: t['emExp'][EM4U], tips=None, large=large, capturable=capturable,
                            sizes=sizes, check_after=(121, 0x15))
    notes4u.main(NAME, secs)


if __name__ == '__main__':
    main()
