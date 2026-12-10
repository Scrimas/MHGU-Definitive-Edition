"""items_frenzy.py : the frenzy package's appended item, 4U 1645 Pure Frenzy Crystal (the frenzy engine's G-rank
crystal: module/frenzy.c, tools/frenzy4u.py CRYSTAL_GU) -> data file sections TBLA + TXTA of shared/frenzy/gen/frenzy.bin
(tools/portdata.py, notes/items-append.md; allocations.toml [[shared]] frenzy items).
  items_frenzy.py          write the sections
  items_frenzy.py show     print them only
Record (the maintainer's decision, 2026-11-29): GU's frenzy crystal family, 2134 Frenzy Shard / 2135 Frenzy Crystal /
2136 Vile Frenzy Crystal (4U 688 / 689 / 690). It starts from 2136's record (type, category, carry limit 10, flags byte
+9), with 4U 1645's rarity, icon, colour and price: checked here to be the family's steps (C, 4U item table and GU
table\\itemData): rarity one above Vile's (GU 4 / 5 / 6, 4U 4 / 5 / 6 / 7), icon 83 (the family's, in both games), price
= Vile's x 4U's Vile -> Pure ratio (4U 3000 -> 4000 sell; GU's Vile sells for 4U's price, so 4U's own values). Colour:
4U's 0 (white), where its Vile and GU's family have 5: 4U tells the Pure one apart by its colour only. Text: 4U's, 5
languages; Chinese from lang/zh_*.toml (itemData.<2 x id>, .<2 x id + 1>).
The Wystones (the next 8 items of allocations.toml [[shared]] frenzy items, the same TBLA / TXTA block): 4U's 8
stones, Lv1 1237..1240 then Lv2 1813..1816 (types Brace, Element, Force, Drive: module/wystone.h order), each from
GU's Whetstone record 56 (the item the stones' use stands in for, module/wystone.c: its type, carry limit, flags byte
+9 and category), with 4U's rarity (5 / 6) and colour (7 / 6 / 1 / 5) and GU's Whetstone icon 42 (4U's icons 104..107
are other GU icons; the item bar draws 4U's art itself, wystone.c). Price 0: never in the pouch or box, never sold.
Text: 4U's names and descriptions (3 lines, CRLF), 5 languages; Chinese from lang/zh_*.toml.
The Wystone rework (WYSTONES.md, the maintainer's design of 2026-12-10, not 4U): the four Lv1 stones get the mod's own
text (STONES: their 4U effects changed), the Lv2 ones keep 4U's (unused). The rework's 11 stones are the
frenzy_stones entry's items (allocations.toml, data file frenzy_stones.bin): the Whetstone template as above, rarity 5
(4U's Lv1), the colours of STONES, the mod's own text. Own text: English here, the other languages from lang/
(tools/translate.py OWN_ITEMS; a missing one shows English). The texts and colours were approved by the maintainer
(2026-12-10, review page WYSTONE_ITEMS.md).
"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import paths
sys.path.insert(0, paths.GU_PY)
import alloc, gear4u, items4u, portdata
from items4u import EXE, text_4u
from romfs import RomFS

NAME = 'frenzy'
PURE_4U, VILE_4U, VILE_GU = 1645, 690, 2136
FAMILY_GU = (2134, 2135, 2136)                  # GU's Frenzy Shard / Frenzy Crystal / Vile Frenzy Crystal


def check_family(R, exe):
    """the rules above hold for 4U 1645 against GU's family; returns 2136's category"""
    d = gear4u.gu_arc(R.read('/nativeNX/loc/arc/resident.arc'))['table\\itemData']
    rec = lambda i: d[8 + items4u.ITEM_FILE_REC * i:8 + items4u.ITEM_FILE_REC * (i + 1)]
    fam = [rec(i) for i in FAMILY_GU]
    sell = lambda r: int.from_bytes(r[0x13:0x17], 'little')
    rare, icon, _, _, _ = items4u.item_4u(exe, PURE_4U)
    _, _, _, v_sell, v_buy = items4u.item_4u(exe, VILE_4U)
    assert [r[5] for r in fam] == [fam[0][5] + k for k in range(3)] and rare - 1 == fam[2][5] + 1, 'rarity step'
    assert all(r[0x10] == icon for r in fam), 'GU family icon != 4U Pure Frenzy Crystal icon'
    # Vile x Pure / Vile is 4U's Pure price while GU's Vile price is 4U's
    assert sell(fam[2]) == v_sell and int.from_bytes(fam[2][0x17:0x1b], 'little') == v_buy, 'GU Vile price != 4U\'s'
    return fam[2][0x1b]


WYSTONES_4U = (1237, 1238, 1239, 1240, 1813, 1814, 1815, 1816)
WHETSTONE_GU, WHETSTONE_ICON = 56, 42
NEW_NAME, STONE_RARITY = 'frenzy_stones', 5
# module/wystone.h type order: (name, bonus line, malus line, GU item colour); the first four are 4U's Lv1 stones,
# whose 4U colour stays (None)
STONES = (
    ('Brace Wystone', 'Reduces damage taken.', 'Healing items heal half as much.', None),
    ('Element Wystone', 'Full element damage, raised.', 'Elemental hits and blights worse.', None),
    ('Force Wystone', 'Raises raw damage.', 'Blades dull 2x, guns use 2x ammo.', None),
    ('Drive Wystone', 'Weakens Apex monsters faster.', 'Recharges twice as slowly.', None),
    ('Focus Wystone', 'Hunter Arts charge faster.', 'Stamina recovers half as fast.', 4),
    ('Siphon Wystone', 'Heals you as you deal damage.', 'Hits take all health at once.', 8),
    ('Breaker Wystone', 'Breaks parts more easily.', 'No help weakening Apex.', 11),
    ('Evade Wystone', 'Longer evasion and rolls.', 'Increases damage taken.', 9),
    ('Bulwark Wystone', 'Guarding costs less stamina.', 'Shorter evasion window.', 3),
    ('Ward Wystone', 'Immune to the Frenzy Virus.', 'Max health capped at 80%.', 0),
    ('Status Wystone', 'Full status build-up, raised.', 'Your ailments last longer.', 2),
    ('Impact Wystone', 'Stuns and exhausts faster.', 'Actions cost more stamina.', 10),
    ('Rally Wystone', 'Once, heals you near death.', 'Lowers max stamina.', 12),
    ('Rider Wystone', 'Easier mounts, stronger holds.', 'Stuns are harder to escape.', 13),
    ('Overdrive Wystone', 'Raises all damage.', 'Drains health; it can kill.', 1),
)
STONE_LINE3 = 'Stops Apex deflects when active.'


def own_text(item, k, lang, en):
    """the mod's own itemData string k (0 name, 1 description) of item `item` in GU language lang: the English en,
    else lang/'s translation (en without one)"""
    import translate
    if lang == 'eng': return en
    code = {v: c for c, v in translate.LATIN.items()}[lang]
    return translate.text(code, 'text', 'itemData.%d' % (2 * item + k)) or en


def stone_strings(item, t, lang):
    """[name, description] of stone type t (1-based, STONES) as item `item` in GU language lang"""
    name, bonus, malus, _ = STONES[t - 1]
    return [own_text(item, 0, lang, name), own_text(item, 1, lang, '\r\n'.join((bonus, malus, STONE_LINE3)))]


def wystones(R, exe, text, first):
    """the 8 stones' records from item `first` on and their strings per language (header)"""
    import struct
    d = gear4u.gu_arc(R.read('/nativeNX/loc/arc/resident.arc'))['table\\itemData']
    tpl = d[8 + items4u.ITEM_FILE_REC * WHETSTONE_GU:8 + items4u.ITEM_FILE_REC * (WHETSTONE_GU + 1)]
    assert struct.unpack_from('<I', tpl, 0)[0] == WHETSTONE_GU and tpl[0x10] == WHETSTONE_ICON, 'GU 56 is no Whetstone'
    recs = bytearray()
    for i, k in enumerate(WYSTONES_4U):
        t, rare, _, _, _, col = struct.unpack_from('<6B', exe, items4u.ITEM_TABLE - items4u.EXE_BASE + 20 * k)
        assert t == 0, 'unexpected 4U record %d' % k
        r = bytearray(tpl)
        struct.pack_into('<I', r, 0, first + i)
        r[5] = rare                                 # 4U's byte is rarity - 1, as GU's
        struct.pack_into('<H', r, 7, first + i + 1)     # u16 sort (= id + 1, as GU's)
        r[0x11] = col
        struct.pack_into('<II', r, 0x13, 0, 0)
        recs += r
        print('item %d (appended) <- 4U %d %s' % (first + i, k, text['eng'][0][k]))
    strs = [[s for i, k in enumerate(WYSTONES_4U) for s in (
                stone_strings(first + i, i + 1, lang) if i < 4 else
                (items4u.gu_str(text[lang][0][k]), items4u.gu_str(text[lang][1][k])))]
            for lang in items4u.LANGS]
    return bytes(recs), strs


def new_stones(R):
    """the frenzy_stones entry's sections: STONES[4:] as items from its first ID on (header)"""
    import struct
    first, last = alloc.data_entry(NEW_NAME)['items']
    assert last - first + 1 == len(STONES) - 4, 'allocations.toml frenzy_stones items != the rework\'s stones'
    d = gear4u.gu_arc(R.read('/nativeNX/loc/arc/resident.arc'))['table\\itemData']
    tpl = d[8 + items4u.ITEM_FILE_REC * WHETSTONE_GU:8 + items4u.ITEM_FILE_REC * (WHETSTONE_GU + 1)]
    recs = bytearray()
    for i, (name, _, _, col) in enumerate(STONES[4:]):
        r = bytearray(tpl)
        struct.pack_into('<I', r, 0, first + i)
        r[5] = STONE_RARITY - 1                     # GU's byte is rarity - 1
        struct.pack_into('<H', r, 7, first + i + 1)
        r[0x11] = col
        struct.pack_into('<II', r, 0x13, 0, 0)
        recs += r
        print('item %d (appended) <- %s' % (first + i, name))
    return recs, [[s for i in range(len(STONES) - 4) for s in stone_strings(first + i, i + 5, lang)]
                  for lang in items4u.LANGS], first


def main():
    R = RomFS(paths.GU_ROMFS)
    exe = open(EXE, 'rb').read()
    text = {lang: text_4u(lang) for lang in items4u.LANGS}
    first, last = alloc.data_entry(NAME)['items']
    assert last - first == len(WYSTONES_4U), 'allocations.toml frenzy items != the crystal + 8 stones'
    # the crystal's block from Materials, the stones appended to its one TBLA table and TXTA entry
    m = items4u.Materials.__new__(items4u.Materials)   # its __init__ wants the whole range for its list: the crystal only
    m.items, m.decos, m.gu_first = [(PURE_4U, check_family(R, exe))], [], first
    tbla, txta = m.append_sections(exe, text, R, template={PURE_4U: VILE_GU})
    t, x = portdata.decode('TBLA', tbla.bytes())[0], portdata.decode('TXTA', txta.bytes())[0]
    recs, strs = wystones(R, exe, text, first + 1)
    t['records'] = bytes.fromhex(t['records']) + recs
    t['cls'] = tuple(t['cls'])
    out = [portdata.tbla([t]), portdata.txta([(x['gmd'], x['base'], [a + b for a, b in zip(x['text'], strs)])])]
    recs, strs, first2 = new_stones(R)
    out2 = [portdata.tbla([dict(t, base=first2, records=bytes(recs))]), portdata.txta([(x['gmd'], 2 * first2, strs)])]
    if sys.argv[1:] == ['show']:
        for s in out + out2: print(s.tag, portdata.decode(s.tag, s.bytes()))
        return
    for s in out: print('wrote', portdata.write_section(NAME, s))
    for s in out2: print('wrote', portdata.write_section(NEW_NAME, s))


if __name__ == '__main__':
    main()
