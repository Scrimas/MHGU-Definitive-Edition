"""notes_berserk.py : Berserk Tetsucabra in the Hunter's Notes large-monster list -> data file sections NOTE + TXTA (gen/*-notes.sec;
tools/notes4u.py for the tables and the format).

  notes_berserk.py          write the sections
  notes_berserk.py show     print them only

Description = 4U emExp[91]. No tips page: GU's Tetsucabra page is GU's own text about the normal one. Record as GU's Tetsucabra entry, listed
right after it (GU lists every variant next to its base: Drilltusk Tetsucabra comes after it in GU). Threat: 6, the earlier ports' value for a
4U subspecies at G rank (4U's own value not located, G). Its entry 141 is past the save map: module/notes.c shows it as soon as one of its
quests is cleared and writes nothing; the quest here (quests[0]) is only what the unlock table of the record names.
"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MON = os.path.dirname(HERE)                         # monsters/berserk_tetsucabra
ROOT = os.path.dirname(os.path.dirname(MON))
sys.path.insert(0, os.path.join(ROOT, 'tools'))     # core converters + paths.py
import alloc, notes4u

NAME, THREAT = 'berserk_tetsucabra', 6
EM4U, GU_INDEX, GU_ID = 91, 54, 0x42        # 4U em number = emName / emExp index; GU species' name entry = registry index, GU em ID


def gu_entry(index, gid):
    """GU's Hunter's Notes entry of the species"""
    hits = [k for k in range(notes4u.N) if notes4u.gu_record(k)[:2] == (index, gid)]
    assert len(hits) == 1, hits
    return hits[0]


def main():
    after = gu_entry(GU_INDEX, GU_ID)
    gu = notes4u.gu_record(after)
    kind, large, capturable, sizes = gu[2], gu[6], gu[7], gu[8]
    secs = notes4u.sections(NAME, kind, THREAT, after, alloc.monster(NAME)['quests'][0],
                            desc=lambda t: t['emExp'][EM4U], tips=None, large=large, capturable=capturable,
                            sizes=sizes, check_after=(GU_INDEX, GU_ID))
    notes4u.main(NAME, secs)


if __name__ == '__main__':
    main()
