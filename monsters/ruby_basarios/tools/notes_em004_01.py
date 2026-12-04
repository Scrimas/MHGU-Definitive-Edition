"""notes_em004_01.py : Ruby Basarios in the Hunter's Notes large-monster list -> data file sections NOTE + TXTA
(gen/*-notes.sec; tools/notes4u.py for the tables and the format).

  notes_em004_01.py          write the sections
  notes_em004_01.py show     print it only

Description = 4U emExp[39]. No tips page (G: as Black Gravios', whose 4U HunterNote has no string naming it; not
searched for Ruby Basarios). Record as GU's Basarios entry 116 (type 11, capturable, size records shown), listed right
after it (GU lists every variant next to its base). Threat 5: GU's subspecies entries sit one star over their base
(Basarios 4; S: GU's rule, 4U's own value not located). The entry 140 is past the save map: module/notes.c shows it as
soon as its quest is cleared and writes nothing; the quest here (quests[0]) is only what the unlock table of the
record names.
"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MON = os.path.dirname(HERE)                         # monsters/ruby_basarios
ROOT = os.path.dirname(os.path.dirname(MON))
sys.path.insert(0, os.path.join(ROOT, 'tools'))     # core converters + paths.py
import alloc, notes4u

NAME = 'ruby_basarios'
EM4U = 39                                # 4U em number = emName / emExp index
BASARIOS = 116                           # GU's Basarios entry (name entry 112, em 0x4)
THREAT = 5


def main():
    gu = notes4u.gu_record(BASARIOS)
    kind, large, capturable, sizes = gu[2], gu[6], gu[7], gu[8]
    secs = notes4u.sections(NAME, kind, THREAT, BASARIOS, alloc.monster(NAME)['quests'][0],
                            desc=lambda t: t['emExp'][EM4U], tips=None, large=large, capturable=capturable,
                            sizes=sizes, check_after=(112, 0x4))
    notes4u.main(NAME, secs)


if __name__ == '__main__':
    main()
