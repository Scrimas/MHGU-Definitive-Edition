"""build.py : rebuild the frenzy package from the dumps (game data: the outputs are gitignored, never published).

  python3 shared/frenzy/build.py [STEP ...]      default: every step, in order (--list: the steps)

Outputs: shared/frenzy/romfs/nativeNX/arc/enemy/emNNN_15.arc, one per species of tools/frenzy_arc.py SPECIES (GU's
emNNN_00.arc + 4U's frenzy layer) and of its AREA_ONLY (GU's arc with 4U Heaven's Mount area data only); the frenzy /
Apex music shared/frenzy/romfs/nativeNX/mhgu_de/bgm_frenzy.stqr + its opus streams (tools/bgm_frenzy.py); the frenzy
quests' files under shared/frenzy/romfs/nativeNX/loc, eng.. (tools/build_frenzy_quest.py); its data file
shared/frenzy/gen/frenzy.bin (the appended Pure Frenzy Crystal and the Wystones, tools/items_frenzy.py: shipped in core, like a monster's). Inputs: dump/romfs (4U emNNN.arc, quest00 / 01.arc), the 4U DLC extdata (tools/extdata4u.py)
and the GU RomFS of tools/paths.py. One line per step on stdout, the step's own output (frenzy_arc.py's notes per
species, the quests' placement and frenzy rows) in $BUILD_LOGS/<step>.log (tools/steps.py).
"""
import os, sys
PKG = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(PKG, '..', '..', 'tools'))
from steps import py, main
import frenzy_arc

ENEMY = os.path.join(PKG, 'romfs', 'nativeNX', 'arc', 'enemy')


def arcs():
    os.makedirs(ENEMY, exist_ok=True)
    # em032_00 -> em032_15.arc: the path the core swaps in (frenzy_arc_path); AREA_ONLY species too (FRENZY_ARC_ONLY)
    for gid in list(frenzy_arc.SPECIES) + list(frenzy_arc.AREA_ONLY):
        yield py('tools/frenzy_arc.py', gid, os.path.join(ENEMY, gid[:6] + '15.arc'))


STEPS = [
    ('arcs', 'frenzy arcs emNNN_15.arc (29 species + AREA_ONLY)', arcs),
    ('bgm', 'the frenzy / Apex music: 4U VirusFind_loop, Perfect, Perfect_loop, Find_loop -> mhgu_de\\bgm_frenzy STQR + opus',
     lambda: [py(os.path.join(PKG, 'tools', 'bgm_frenzy.py'))]),
    ('quests', 'the frenzy quests (allocations.toml [[shared]])',
     lambda: [py(os.path.join(PKG, 'tools', 'build_frenzy_quest.py'))]),
    ('items', 'TBLA + TXTA (the appended Pure Frenzy Crystal, the Wystones; the rework\'s stones: frenzy_stones)',
     lambda: [py(os.path.join(PKG, 'tools', 'items_frenzy.py'))]),
    ('pack', 'gen/*.sec -> gen/frenzy.bin, gen/frenzy_stones/*.sec -> gen/frenzy_stones.bin',
     lambda: [py('tools/portdata.py', 'pack', 'frenzy'), py('tools/portdata.py', 'pack', 'frenzy_stones')]),
]

if __name__ == '__main__':
    main('frenzy', STEPS)
