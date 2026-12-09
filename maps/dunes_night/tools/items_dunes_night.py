"""items_dunes_night.py : the GU item of every 4U item in the night Dunes' gathering lists (4U m18d IPL: Low, High, G),
used by build_dunes_night.py (hm.gu_ipl) to convert the lists. No item is added: a 4U item GU lacks takes the closest GU
item, as the earlier maps did (maps/heavens_mount/tools/items_heavens_mount.py, the maintainer 2026-11-10).

  items_dunes_night.py show     print the 4U items of the three lists that do not keep their own name

- The same English name in GU (C, GU itemData_eng).
- Heaven's Mount's substitutes (items_heavens_mount.SUBSTITUTES: the earlier ports' choices, same kind / icon / colour).
- SUBSTITUTES below: the night Dunes' own 4U-only items, each -> the GU item of the same kind, icon and colour (4U and
  GU share both numberings, tools/items4u.py), nearest rarity and price.
"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MAP = os.path.dirname(HERE)                         # maps/dunes_night
ROOT = os.path.dirname(os.path.dirname(MAP))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import paths                                         # noqa: E402
sys.path.insert(0, paths.GU_PY)
sys.path.insert(0, os.path.join(ROOT, 'maps', 'heavens_mount', 'tools'))
import gear4u                                       # noqa: E402
import items_heavens_mount                          # noqa: E402
from items4u import text_4u                         # noqa: E402
from romfs import RomFS                             # noqa: E402

SUBSTITUTES = dict(items_heavens_mount.SUBSTITUTES)
# the night Dunes' own (C: 4U v1.1 item table 0xf029e4, GU itemData; Sunken Hollow's choices where the item is the same):
#   Power Nectar: Fire (kinsect feed, r3, colour 8)  -> Power Jelly (r4, colour 8)
#   Stam Nectar: Water (r3, colour 7)                -> Heavy Jelly (r4, colour 7; as Sunken Hollow)
#   Speed Nectar: Ice (r3, colour 0)                 -> Speed Jelly (r4, colour 0)
#   Nectar: Ice+ (r4, ice colour 6)                  -> Ice Ambrosia (r4, colour 6; as Nectar: Water+ -> Water Ambrosia)
#   Speed Nectar: Ice+ (r5, colour 0)                -> Speed Jelly+ (r5, colour 0; as Speed Nectar: Water+)
#   Gloamgrass Bud (a plant, r5, carry 3, colour 12, sell 350): GU has no plant of colour 12; its G-rank plant of a
#     small carry limit and a high price is Water Lily Tuber (r4, carry 10, sell 800), as Heaven's Mount took Water
#     Lily Root for Mistentoe (G)
SUBSTITUTES.update({'Power Nectar: Fire': 'Power Jelly', 'Stam Nectar: Water': 'Heavy Jelly',
                    'Speed Nectar: Ice': 'Speed Jelly', 'Nectar: Ice+': 'Ice Ambrosia',
                    'Speed Nectar: Ice+': 'Speed Jelly+', 'Gloamgrass Bud': 'Water Lily Tuber'})
DROPPED = set(items_heavens_mount.DROPPED)           # 4U item IDs with no GU item: dropped, weight to the likeliest
_MAP = []


def item_map(R=None):
    """gu_item(4U id) -> GU item ID, or None for a dropped item; KeyError for a 4U item with no GU item"""
    R = R or RomFS(paths.GU_ROMFS)
    names4u = text_4u('eng')[0]
    by_name = gear4u.gu_item_names(R, [])
    bad = [g for g in SUBSTITUTES.values() if g not in by_name]
    assert not bad, 'substitutes with no GU item of that name: %s' % bad

    def gu_item(k):
        if k in DROPPED: return None
        nm = SUBSTITUTES.get(names4u[k], names4u[k])
        if nm not in by_name: raise KeyError('4U item %d %s: no GU item named %s' % (k, names4u[k], nm))
        return by_name[nm]
    return gu_item


def gu_item():
    if not _MAP: _MAP.append(item_map())
    return _MAP[0]


def main():
    import build_dunes_night as B
    B.unpack_4u()
    B.s4.set_source(B.U4, B.S4)
    names4u = text_4u('eng')[0]
    R = RomFS(paths.GU_ROMFS)
    by_name = gear4u.gu_item_names(R, [])
    for path in ('stage\\m18d\\m18d', 'stage\\m18d\\m18d_high', 'stage\\m18d\\m18d_g'):
        _, secs = B.hm.ipl_sections(B.u4(path, B.T_IPL))
        ks = sorted({k for lists in secs for ents in lists for _, _, k in ents})
        print(path)
        for k in ks:
            nm = SUBSTITUTES.get(names4u[k], names4u[k])
            if k in DROPPED or nm != names4u[k] or nm not in by_name:
                print('  4U %4d %-22s -> %s' % (k, names4u[k], 'dropped' if k in DROPPED else
                                                 ('GU %d %s' % (by_name[nm], nm) if nm in by_name else 'NO GU ITEM')))
        print('  (%d items, the others by the same name)' % len(ks))


if __name__ == '__main__':
    if sys.argv[1:] == ['show']: main()
    else: sys.exit(__doc__)
