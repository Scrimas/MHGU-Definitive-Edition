"""build.py : rebuild every Berserk Tetsucabra package output from the dumps (game data: the outputs are gitignored, never published).

  python3 monsters/berserk_tetsucabra/build.py [STEP ...]      default: every step, in order (--list: the steps)

Package monsters/berserk_tetsucabra/ = Berserk Tetsucabra (allocations.toml entry berserk_tetsucabra). Outputs: romfs/ (converted RomFS = its
assets package: the monster arc em066_01, the quests), tools/em066_01_manifest.json, gen/*.sec and the entry's data file (tools/portdata.py).
Inputs: dump/romfs (4U em091 / em021 arcs, em_data.arc, quest00 / 01.arc) and the GU RomFS / main of tools/paths.py (the .venv runs the dt step).
Work files in dump/converted/em091/. One line per step on stdout, the step's own output in $BUILD_LOGS/<step>.log (tools/steps.py).
"""
import os, sys
MON = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(MON, '..', '..', 'tools'))
from steps import DUMP, py, armor, weapon, main

T = os.path.join(MON, 'tools')
ROMFS = os.path.join(MON, 'romfs')
NAME = 'berserk_tetsucabra'
# Tetsucabra Z 428 / 429 (tools/gear_berserk.py), --opaque-tint (notes/porting-guide.md, armor colour).
# Helm XFS (hair and face shown per hairstyle; no 4U source, porting guide): from its template's GU model (Tetsucabra X
# 324 / 325, GU series 817 / 818), as Purple Gypceros'. --alpha-test-4u: a material without an exact Capcom pair keeps
# 4U's alpha test (Red Khezu's test 1).
ARMOR = (428, 429)
XFS_FROM = {428: 324, 429: 325}


def armors():
    for n in ARMOR:
        yield from armor(ROMFS, (n,), '--opaque-tint', '--xfs-from', XFS_FROM[n], '--alpha-test-4u')
# class, 4U arc prefix, models (tools/gear_weapons_berserk.py): the four lines on their own 4U models. No sound arcs: each 4U arc holds a sound
# set GU ships (checked there)
WEAPONS = (('00', 'two', ('105',)), ('04', 'hbg', ('048',)), ('07', 'swo', ('089',)), ('09', 'gun', ('091',)))


def dt():     # dtbase / dttune of 4U em091 / em021 on GU em066_00: the arc step takes its 4U values + GU's retunes of the species where
    # its bytes equal the species' (tools/build_berserk_arc.py retuned_on)
    return [py('tools/dt_convert.py', 'build', em, 'em066_00', os.path.join(DUMP, 'converted', 'em091', 'dt_%s' % em), venv=True)
            for em in ('em091', 'em021')]


def weapons():
    for c, pf, ms in WEAPONS:
        for m in ms:
            yield weapon(ROMFS, int(c), pf + m, m, '--alpha-test-4u', '--anim-4u', '--shield-bone0')


STEPS = [
    ('dt', 'dump/converted/em091/dt_*/', dt),
    ('arc', 'the monster arc (carves, routes) + manifest + FILE', lambda: [py(os.path.join(T, 'build_berserk_arc.py'))]),
    ('name', 'TXTA monsterName (4U names, 5 languages)', lambda: [py(os.path.join(T, 'name_berserk.py'))]),
    ('items', 'TBLA + TXTA (materials) + BUI4', lambda: [py(os.path.join(T, 'items_berserk.py'))]),
    ('gear', 'armor records (Tetsucabra Z)', lambda: [py(os.path.join(T, 'gear_berserk.py'))]),
    ('armor', 'armor model arcs (20)', armors),
    ('weapons', 'weapon model arcs (4)', weapons),
    ('gearw', 'weapon table records (4 lines, 8 weapons)', lambda: [py(os.path.join(T, 'gear_weapons_berserk.py'))]),
    ('notes', "Hunter's Notes entry 141", lambda: [py(os.path.join(T, 'notes_berserk.py'), flags=('-B',))]),
    ('quest', '11141 11254 (4U m10803 m10916 guild)', lambda: [py(os.path.join(T, 'build_berserk_quest.py'), flags=('-I', '-B'))]),
    ('pack', 'gen/*.sec -> the entry\'s data file', lambda: [py('tools/portdata.py', 'pack', NAME)]),
]

if __name__ == '__main__':
    main(NAME, STEPS)
