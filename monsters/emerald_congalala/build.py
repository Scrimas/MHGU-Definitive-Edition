"""build.py : rebuild every Emerald Congalala output from the dumps (game data: the outputs are gitignored, never
published).

  python3 monsters/emerald_congalala/build.py [STEP ...]      default: every step, in order (--list: the steps)

Outputs (monsters/emerald_congalala/): romfs/ (converted RomFS = its assets package), gen/emerald_congalala.bin (its data
  file, packed from the gen/*.sec sections, tools/portdata.py), tools/em021_01_manifest.json.
Inputs: dump/romfs (4U em017.arc, em018.arc, em_data.arc, quest00 / 01.arc) and the GU RomFS / main of tools/paths.py
  (the .venv runs the dt step). Work files in dump/converted/em018/. One line per step on stdout, the step's own output
  in $BUILD_LOGS/<step>.log (tools/steps.py).
"""
import os, sys
MON = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(MON, '..', '..', 'tools'))
from steps import DUMP, py, weapon, weapon_sound, main

T = os.path.join(MON, 'tools')
ROMFS = os.path.join(MON, 'romfs')
# Armor: no model step: 4U Conga U / Z wear models 181 / 182, which GU ships (its Conga GX, tools/gear_em021_01.py).
# class, 4U arc prefix, models, sound sets (tools/gear_weapons_em021_01.py): every model arc of the line, each with its
# own sound set
WEAPONS = (('10', 'bow', ('024',), ('024',)), ('11', 'sou', ('004',), ('004',)), ('12', 'hue', ('015',), ('015',)))


def weapons():
    for c, pf, ms, ss in WEAPONS:
        for m in ms:
            yield weapon(ROMFS, int(c), pf + m, m, '--alpha-test-4u', '--anim-4u', '--shield-bone0')
        for m in ss:
            yield weapon_sound(ROMFS, int(c), pf + m, m)


def dt():     # dtbase / dttune of 4U em017 and em018 on GU em021_00, GU's AI distance ranges kept: the arc step takes
    # GU's file with em018's value where the two 4U conversions differ (Tigerstripe's rule, Purple Gypceros' dt)
    return [py('tools/dt_convert.py', 'build', em, 'em021_00',
               os.path.join(DUMP, 'converted', 'em018', 'dt_%s_gu_ranges' % em), '--keep-ranges', venv=True)
            for em in ('em018', 'em017')]


STEPS = [
    ('dt', 'dump/converted/em018/dt_em018_gu_ranges/ + dt_em017_gu_ranges/', dt),
    ('arc', 'monster arc (model, parts, dttune, carves, AI table) + manifest + FILE',
     lambda: [py(os.path.join(T, 'build_em021_01_arc.py'))]),
    ('name', 'TXTA monsterName (4U names, 5 languages)', lambda: [py(os.path.join(T, 'name_em021_01.py'))]),
    ('items', 'TBLA + TXTA (materials) + BUI2 / BUI4', lambda: [py(os.path.join(T, 'items_em021_01.py'))]),
    ('gear', 'armor records (Conga U + Conga Z)', lambda: [py(os.path.join(T, 'gear_em021_01.py'))]),
    ('weapons', 'weapon model + sound arcs', weapons),
    ('gearw', 'weapon table records', lambda: [py(os.path.join(T, 'gear_weapons_em021_01.py'))]),
    ('notes', "Hunter's Notes entry 140", lambda: [py(os.path.join(T, 'notes_em021_01.py'), flags=('-B',))]),
    ('quest', '740 village 7 + 10554 / 10555 hub 5 + 11261 hub G2 + 11262 G3 board (4U m00702, m10409, m10418, m10811, '
     'm10919) + QGAT', lambda: [py(os.path.join(T, 'build_em021_01_quest.py'), flags=('-I', '-B'))]),
    ('pack', 'gen/*.sec -> gen/emerald_congalala.bin', lambda: [py('tools/portdata.py', 'pack', 'emerald_congalala')]),
]

if __name__ == '__main__':
    main('emerald_congalala', STEPS)
