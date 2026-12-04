"""gather_em004_01.py : the item lists of Ruby Basarios' crystal mining points -> data file section GPTS (0.5.6; module:
monsters/ruby_basarios/module/em004_01_shell.c crystal_point, the technique of monsters/dalamadur/module/dala_gather.c).

  gather_em004_01.py          write the section
  gather_em004_01.py show     print it only

4U (C): the crystal uShell032 (both subtypes) makes a gathering point in its init 0xc7f2c0: 0x9357ec(owner, record, &pos, area, 0)
with record 0x102e5a4 {radius 150, height 200, type 29, 4, gathers 1, list 1}, or 0x102e5b4 (list 2) when the owner's byte
W+0x797e is 1 (G: a special state; its G list is three eggs: not ported). A point's list = [0x1002a5c + 4 * (u16 0x1003ed4[em] +
4 * list + rank)] ({u8 weight, u8 qty, u16 item} closed by weight 0xff): em 39 list 1 High = Heavenly Crystal 25 / Carbalite 50 /
Dragonite 20 / Basarios Tears 5, G = Meteor Crystal 25 / Eltalite 47 / Carbalite 20 / Basarios Tears 8 (C). The earlier notes called
this call "the crystal's sound object" (wrong: it is the mining point). 4U rank 2 / 3 -> GU rank 2 / 4 (items4u.RANK_4U_GU).
GPTS: u32 n, n x {u8 GU rank, u8 list, u16 0, u32 offset}, each list {u8 weight, u8 qty, u16 GU item} closed by {0xff, 0xff, 0}.
"""
import os, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MON = os.path.dirname(HERE)
ROOT = os.path.dirname(os.path.dirname(MON))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
sys.path.insert(0, HERE)
import paths
sys.path.insert(0, paths.GU_PY)
import gear4u, items4u, items_em004_01, portdata    # noqa: E402
from items4u import EXE, EXE_BASE, text_4u          # noqa: E402
from romfs import RomFS                             # noqa: E402

NAME, EM4U = 'ruby_basarios', 39
LISTS_4U, LIST_BASE_4U = 0x1002a5c, 0x1003ed4
LIST = 1                                            # record 0x102e5a4 byte 12 (the crystal's normal list)
RANKS = (2, 3)                                      # 4U High, G
RECORD_4U = 0x102e5a4                               # {f32 150, f32 200, u8 29, u8 4, u16 1 gather, u8 list 1}
# 4U crystals GU lacks (G, DEVIATION): the GU crystal of the same rarity and rank (GU itemData: Novacrystal 332 rarity 6, Purecrystal
# 333 rarity 8; 4U Heavenly Crystal rarity 6 HR, Meteor Crystal rarity 8 G)
SUBSTITUTES = {'Heavenly Crystal': 'Novacrystal', 'Meteor Crystal': 'Purecrystal'}


def list_4u(exe, b12, rank):
    u16 = lambda a: struct.unpack_from('<H', exe, a - EXE_BASE)[0]
    a = struct.unpack_from('<I', exe, LISTS_4U + 4 * (u16(LIST_BASE_4U + 2 * EM4U) + 4 * b12 + rank) - EXE_BASE)[0]
    out = []
    while a and exe[a - EXE_BASE] != 0xff:
        out.append(struct.unpack_from('<BBH', exe, a - EXE_BASE))
        a += 4
    return out


def main():
    R = RomFS(paths.GU_ROMFS)
    exe = open(EXE, 'rb').read()
    rec = struct.unpack_from('<ffBBHB', exe, RECORD_4U - EXE_BASE)
    assert rec == (150.0, 200.0, 29, 4, 1, LIST), ('crystal point record', rec)      # em004_01_shell.c CRYSTAL_PT_*
    mats = items_em004_01.materials(R, exe)
    names4u = text_4u('eng')[0]
    by_name = gear4u.gu_item_names(R, [mats])

    def gu_item(k):
        if k in mats.other or any(k4 == k for k4, _ in mats.items): return mats.gu_item(k)
        nm = SUBSTITUTES.get(names4u[k], names4u[k])
        assert nm in by_name, '4U item %d %s: no GU item named %s' % (k, names4u[k], nm)
        return by_name[nm]

    lists = [(items4u.RANK_4U_GU[r], LIST, list_4u(exe, LIST, r)) for r in RANKS]
    lists = [x for x in lists if x[2]]
    heads, body = bytearray(), bytearray()
    off = 4 + 8 * len(lists)
    for gr, b12, ents in lists:
        assert sum(w for w, _, _ in ents) == 100, ents
        heads += struct.pack('<BBHI', gr, b12, 0, off + len(body))
        for w, q, k in ents:
            body += struct.pack('<BBH', w, q, gu_item(k))
        body += struct.pack('<BBH', 0xff, 0xff, 0)
        print('GU rank %d list %d: %s' % (gr, b12, ['%s x%d %d%%' % (names4u[k], q, w) for w, q, k in ents]))
    sec = portdata.Section('GPTS')
    sec.raw(struct.pack('<I', len(lists)) + bytes(heads) + bytes(body))
    if sys.argv[1:] == ['show']: return
    print('wrote', portdata.write_section(NAME, sec))


if __name__ == '__main__':
    main()
