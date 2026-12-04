"""build.py : rebuild every Ruby Basarios output from the dumps (game data: the outputs are gitignored, never published).

  python3 monsters/ruby_basarios/build.py [STEP ...]      default: every step, in order (--list: the steps)

Outputs (monsters/ruby_basarios/): romfs/ (converted RomFS = its assets package), gen/ruby_basarios.bin (its data
  file, packed from the gen/*.sec sections, tools/portdata.py), tools/em004_01_manifest.json.
Inputs: dump/romfs (4U em038.arc, em039.arc, em_data.arc) and the GU RomFS / main of tools/paths.py (the .venv runs the
  dt step). Work files in dump/converted/em039/. One line per step on stdout, the step's own output in
  $BUILD_LOGS/<step>.log (tools/steps.py).
First versions: no own effects, normal maps or shells of his (notes/plan.md).
"""
import os, sys
MON = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(MON, '..', '..', 'tools'))
from steps import DUMP, py, armor, weapon, weapon_sound, main

T = os.path.join(MON, 'tools')
ROMFS = os.path.join(MON, 'romfs')
# Basarios U / Basarios Z, both on models 177 (Blademaster) / 178 (Gunner) (tools/gear_em004_01.py)
ARMOR = (177, 178)
# helm XFS (hair, face and neck shown per hairstyle; no 4U source, tools/armor4u2gu.py): from GU's Basarios helms 147 / 148
# (the HR templates' models, tools/gear_em004_01.py), as Blue Yian Kut-Ku's XFS_FROM; the default 354's male face flags
# 0x01ff hid the hunter's face and neck under the visor (the user's screenshot 2026-12-01)
XFS_FROM = {177: 147, 178: 148}


def armors():
    for n in ARMOR:
        yield from armor(ROMFS, (n,), '--xfs-from', XFS_FROM[n])


# class, 4U arc prefix, models, sound models (tools/gear_weapons_em004_01.py): Hammer model 60, Hunting Horn model 41
WEAPONS = (('02', 'ham', ('060',), ('060',)), ('12', 'hue', ('041',), ('041',)))


def dt():     # dtbase / dttune of 4U em038 and em039 on GU em004_00 (tools/dt_convert.py, needs unicorn: the .venv)
    return [py('tools/dt_convert.py', 'build', em, 'em004_00', os.path.join(DUMP, 'converted', 'em039', 'dt_' + em),
               venv=True) for em in ('em038', 'em039')]


def weapons():
    for c, pf, ms, ss in WEAPONS:
        for m in ms:
            yield weapon(ROMFS, int(c), pf + m, m, '--alpha-test-4u', '--anim-4u', '--shield-bone0')
        for m in ss:
            yield weapon_sound(ROMFS, int(c), pf + m, m)


STEPS = [
    ('dt', 'dump/converted/em039/dt_em03N/', dt),
    ('hdtex', 'dump/converted/em039/hd/ HD albedo maps (GU Basarios + Lanczos x4 of his own parts)',
     lambda: [py(os.path.join(T, 'hdtex_em004_01.py'))]),
    ('arc', 'monster arc (carves) + manifest + FILE', lambda: [py(os.path.join(T, 'build_em004_01_arc.py'))]),
    ('name', 'TXTA monsterName (4U names, 5 languages)', lambda: [py(os.path.join(T, 'name_em004_01.py'))]),
    ('items', 'TBLA + TXTA (materials) + BUI2 / BUI4', lambda: [py(os.path.join(T, 'items_em004_01.py'))]),
    ('gear', 'armor records (Basarios U, Basarios Z)', lambda: [py(os.path.join(T, 'gear_em004_01.py'))]),
    ('armor', 'armor model arcs (20)',
     armors),
    ('weapons', 'weapon model + sound arcs', weapons),
    ('gearw', 'weapon table records (2 lines, 8)', lambda: [py(os.path.join(T, 'gear_weapons_em004_01.py'))]),
    ('notes', "Hunter's Notes entry 140", lambda: [py(os.path.join(T, 'notes_em004_01.py'), flags=('-B',))]),
    ('quest', 'quests 11131 (Hub G1, on GU q11328) and 10551 (Hub HR5, on GU q10545)',
     lambda: [py(os.path.join(T, 'build_em004_01_quest.py'), '--g-rank')]),
    ('gather', 'GPTS: the crystal mining point lists (4U em 39 list 1)', lambda: [py(os.path.join(T, 'gather_em004_01.py'))]),
    ('pack', 'gen/*.sec -> gen/ruby_basarios.bin', lambda: [py('tools/portdata.py', 'pack', 'ruby_basarios')]),
]

if __name__ == '__main__':
    main('ruby_basarios', STEPS)
