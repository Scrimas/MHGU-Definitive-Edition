"""name_em004_01.py : Ruby Basarios' name -> data file section TXTA (gen/TXTA-name.sec, tools/portdata.py
name_section).

  name_em004_01.py           write the section

monsterName_<lang>.gmd entry k = registry index k, but entry 137 already starts the GMD's second list, so ported
indexes take an unused entry. None is left, so his is appended to the GMD: entry 272, after Azure Rathalos' 271
(allocations.toml name_entry, tools/alloc.py NAME_GU_COUNT), which module/gear.c appends to the loaded GMD and the
name_index hook returns for index 165 (and for a save slot it leases, module/save.c), as Azure Rathalos' (his
name_em002_01.py). 0.5.1..0.5.9 took 'dummy5' 109, which GU also reads for the Dalamadur tails' save slot. Names =
4U emName[39] per language. Chinese (chT, chS): lang/zh_TW.toml / zh_CN.toml [monsters], added by portdata.pack.
"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MON = os.path.dirname(HERE)                         # monsters/ruby_basarios
ROOT = os.path.dirname(os.path.dirname(MON))
sys.path.insert(0, os.path.join(ROOT, 'tools'))     # core converters + paths.py
import paths
sys.path.insert(0, paths.GU_PY)
from romfs import RomFS
import alloc, gmd, portdata
from items4u import LANGS, msg4u

NAME, EM4U = 'ruby_basarios', 39


def main():
    entry = alloc.monster(NAME)['name_entry']
    assert entry >= alloc.NAME_GU_COUNT, entry
    rom = RomFS(paths.GU_ROMFS)
    names = []
    for lang in LANGS:
        s0 = gmd.gmd_strings(rom.read('/nativeNX/%s/GUI/06_msg/monsterName_%s.gmd' % (lang, lang)))
        assert len(s0) == alloc.NAME_GU_COUNT, (lang, len(s0))
        n = msg4u(lang)['emName'][EM4U]
        assert n and '\0' not in n and '\n' not in n, (lang, n)
        assert n not in s0, ('a GU monster has this name: label it (4U)', lang, n)
        names.append(n)
    sec = portdata.name_section(NAME, entry, names, rom)
    print('wrote', portdata.write_section(NAME, sec, 'name'), '(name entry %d = %s)' % (entry, ' / '.join(names)))


if __name__ == '__main__':
    main()
