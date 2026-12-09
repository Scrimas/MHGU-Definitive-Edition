"""build.py : rebuild the Dunes (Night) map package from the dumps (game data: the outputs are gitignored, never
published).

  python3 maps/dunes_night/build.py [STEP ...]      default: every step, in order (--list: the steps)

Outputs: maps/dunes_night/romfs/ (stage folder m32 = 4U m18 on the alias of GU stage 5, the Dunes: area + stage arcs,
map_com, area streams; its area maps and whole map; its Harvest Tours: tools/tour4u.py, package.toml [[tour]]) and its
own data file maps/dunes_night/gen/dunes_night.bin (the board name, TXTA; it ships with the core's data files:
allocations.toml [map.append]). Inputs: the 4U ROM, dump/m18_unpacked (made when missing), dump/gu_stage and the GU
dumps of tools/paths.py. The installer's Harvest Tours card brings it (bundles/harvest_tours). Notes:
maps/dunes_night/notes/dunes-night.md.
One line per step on stdout, the step's own output in $BUILD_LOGS/<step>.log (tools/steps.py).
"""
import os, sys
MAP = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(MAP, '..', '..', 'tools'))
from steps import py, main

T = os.path.join(MAP, 'tools')
STEPS = [
    ('stage', 'stage m32 (alias of 5)', lambda: [py(os.path.join(T, 'build_dunes_night.py'), flags=('-B',))]),
    ('ui', 'its area maps + whole map (after stage)', lambda: [py(os.path.join(T, 'build_dunes_night_ui.py'),
                                                                  flags=('-I', '-B'))]),
    ('tours', 'Harvest Tours 844 11399 (4U m813 m10908)',
     lambda: [py('tools/tour4u.py', 'dunes_night', flags=('-B',))]),
    ('stagename', 'board name "Dunes (Night)" (TXTA)',
     lambda: [py('tools/stage_name_map.py', 'dunes_night', flags=('-B',))]),
    ('pack', 'gen/*.sec -> gen/dunes_night.bin', lambda: [py('tools/portdata.py', 'pack', 'dunes_night')]),
]

if __name__ == '__main__':
    main('dunes_night', STEPS)
