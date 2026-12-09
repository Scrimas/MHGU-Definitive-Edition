"""build.py : rebuild the Apex Deviants package from the dumps (game data: the outputs are gitignored, never published).

  python3 shared/apex_deviants/build.py [STEP ...]      default: every step, in order (--list: the steps)

Outputs: shared/apex_deviants/romfs/nativeNX/arc/enemy/emNNN_14.arc, one per Deviant of tools/look_arc.py DEVIANTS
(GU's emNNN_04.arc with the Apex look, aura and hardness), and the 54 quests' files under
shared/apex_deviants/romfs/nativeNX/loc, eng.. (tools/build_quests.py). Inputs: dump/romfs (4U's donor arcs) and the
GU RomFS of tools/paths.py. One line per step on stdout, the step's own output in $BUILD_LOGS/<step>.log
(tools/steps.py).
"""
import os, sys
PKG = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(PKG, '..', '..', 'tools'))
sys.path.insert(0, os.path.join(PKG, 'tools'))
from steps import py, main
import look_arc

ENEMY = os.path.join(PKG, 'romfs', 'nativeNX', 'arc', 'enemy')


def arcs():
    os.makedirs(ENEMY, exist_ok=True)
    # em060_04 -> em060_14.arc: the path the core swaps in (frenzy_arc_path, variant 14)
    for name, spec in look_arc.DEVIANTS.items():
        yield py(os.path.join(PKG, 'tools', 'look_arc.py'), name, os.path.join(ENEMY, spec[0][:6] + '14.arc'))


STEPS = [
    ('arcs', 'the 18 look arcs emNNN_14.arc', arcs),
    ('quests', 'the 54 quests (quests.toml, allocations.toml [[shared]])',
     lambda: [py(os.path.join(PKG, 'tools', 'build_quests.py'))]),
]

if __name__ == '__main__':
    main('apex_deviants', STEPS)
