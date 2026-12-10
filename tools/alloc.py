"""alloc.py : the central ID registry (allocations.toml at the repo root) of every ported monster.

  alloc.py               check: values inside their pools, no two monsters overlap, registry order consistent
  alloc.py show          print every monster's allocations
  alloc.py header OUT    write the C header (module/build.py writes module/out/alloc.h)

  import alloc
  m = alloc.monster('gogmazios')         # dict of its allocations (allocations.toml [[monster]])
  alloc.offset('gogmazios', 'kireaji')   # records the monsters before it append to that table (0 for the first)

Entries: one [[monster]] = one registry index. Optional keys: `package` (the monsters/ folder, default the name:
several entries can share one package), `companion_of` (a second enemy spawned with its owner's monster, e.g. a tail
half: registry index, em ID, donor and files of its own; its owner's name entry; a save tally slot that companions may
share with each other, never with a monster; no Notes entry, quests, items or gear), `quest_append = true` (its quests
are new quest list entries after GU's, module/quest.c quest_group_append, instead of renaming `quest_slots`),
`notes = false` (no Hunter's Notes entry, as a companion: module/notes.c skips notes_entry 0; a forgotten notes_entry
still fails; entries from 128 have no save bit, module/notes.c), `save = "lease"` (no save_index: the monster borrows a free
save slot for each quest and its hunts, captures and size records go to the mod's store, module/save.c; every
save_index is taken since Black Gravios, and a monster that has one keeps it), `guest_in = [quest, ...]` (quests of
another entry in which this monster is a further boss under its standin_id, e.g. Desert Seltas in the Queen's: module/port.c
port_guest; an entry of another package too, e.g. Tidal Najarala as an intruder of Red Khezu's 11259: the core swaps it
in only while it is installed, else the GU stand-in spawns as itself, module/main.c standin_swap; a guest of another
package unlocks its Notes entry through such a quest only once it has spawned there, module/notes.c, which keys that
bit in the save by the quest's index here: append only once shipped, tools/release.py checks),
`variant_alias = ID` (a variant of its parent ID's em that GU's class runs with
the parent's variant byte, as the Apex monsters: monsters/apex/module/apex_alias.c; it shows the parent's name, so its
name_entry is the parent's, GU's registry index or the parent entry's name_entry, which it may share),
`upgrade_in = [quest, ...]` (with variant_alias: quests of another package's entry whose boss or intruder of the alias
ID becomes this entry while it is installed: the alias parent's own quests (Apex Tidal Najarala in Tidal's 11453), or,
for a GU-native parent, any quest of another package's entry naming it (Apex Rajang in Desert Seltas' 11138):
module/main.c standin_swap, table PORT_UPGRADES of the header), `upgrade_only = [quest, ...]` (a part of upgrade_in,
GU-native parent: the quest's intruder slot of the parent ID is there for this entry alone; while it is not installed
the core takes the slot out of the intruder roll, module/main.c port_intruder_strip: Apex Seregios in Black Gravios'
11430), `quest_maps = [[quest, map], ...]` (one of its quests on another map package than its stage_alias', a map its
package requires: module/port.c port_quest_stage; Apex Tigrex's 11394 on Sunken Hollow),
`ai_stage_maps = [map, ...]` (maps its package requires whose alias makes its 4U stage cases run: while a quest on one
of them plays on its GU host, the stage the entry's AI table (EMC op 0x2a) and its class-code hooks see is the map's
[stage] ai_stage, GU's number for that 4U stage in GU's AI tables, instead of the host's; module/stage_alias.c
port_ai_stage. Red Khezu / Purple Gypceros: the Sunken Hollow; Pink Rathian: the Sunken Hollow and Heaven's Mount),
`stage_alias_quests = [quest, ...]` (with stage_alias: its quests that run on the alias, default all; module/port.h
stage_mask. Leave out its quests on other GU maps, e.g. Red Khezu's on the Frozen Seaway, and one on the alias's GU host
itself, e.g. Purple Gypceros' 10451 on the Primal Forest),
`guest_no_standin = [quest, ...]` (guest_in quests of another package whose GU stand-in cannot play the quest's map,
e.g. GU's Najarala on the Frozen Seaway of 11259: while the guest's package is absent, GU's intruder roll leaves the
guest's intruder slot out and gives its share to the other slots, module/main.c port_intruder_strip; an intruder slot
only, 2..4: a target keeps its stand-in. Elsewhere the stand-in is the fallback, e.g. GU's Seltas in 11142),
`[[monster.guest_add]]` tables (a guest_in quest of another package whose builder left the entry's 4U intruder entry out
because GU lacked it: while the entry is installed the core puts it in an empty intruder slot, module/quest.c
port_guest_add, table PORT_GUEST_ADDS of the header; `quest`, `slot` (GU boss slot 2..4), `weight` (4U's), `record`
(restore, vital, attack, other, difficulty of a GU intruder record of the species and the quest's rank), `size`,
`size_table`, `stamina`, `area`, `angle` (degrees), `pos` (x, y, z: 4U's); the entry's quest builder asserts the row
against 4U's file and the owner's built quest, tools/quest4u.py guest_add_check. Azure Rathalos in Black Gravios'
11430).
[[map]] entries: a map package (maps/<name>) that owns quest IDs, never a registry index: its Harvest Tours (`quests`,
described by the map's package.toml [[tour]] tables: tours()), appended to the quest list right after the quests of
the monster `append_after` (module/quest.c).
[[shared]] entries: a shared package (shared/<name>) that owns quest IDs (the frenzy package's quests): `quests`,
described by its package.toml [[quest]] tables {quest, from_4u: its 4U quest (none: the package's own quest), map: the
map package whose stage alias it runs on, optional}, appended after the quests and tours of the monster
`append_after`, like a map's tours (pkg_quests()). A shared package may append items too (`items` + `[shared.append]
items`, as a monster): it then has a data file nativeNX/mhgu_de/<name>.bin (shared/<name>/gen, tools/portdata.py),
which the core loads like a monster's (module/port.c data index PORT_N + k), and its records follow those of
`append_after` in every appended table (data_entries()).
"""
import os, struct, sys, tomllib

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import paths

TOML = os.path.join(paths.ROOT, 'allocations.toml')
GU_PAIRS, GU_COUNT = 0x1597EA4, 137      # GU registry (id, index) pairs (module/build.py REG_TABLES)
RANGES = ('file_ids', 'items', 'decorations')           # [first, last] per monster
LISTS = ('quests', 'quest_slots', 'bgm_ids')            # explicit values per monster
SCALARS = ('save_index', 'name_entry', 'ui_icon')       # one value per monster, unique
ORDERED = ('registry_index', 'notes_entry')             # consecutive in [[monster]] order
QUESTS_PER_ENTRY = 12                                   # module/port.h PORT_QUESTS
QUEST_PLACEHOLDER = 1111010      # module/quest.c QG_PLACEHOLDER: an appended quest not installed (never renamed)
ICON_PAGE2 = 196            # UI index of our atlas' cell 0 = 4U's '?' (tools/ui_icons.py, module/icons.c ICON_PAGE2)
# fixed cells at the end of that atlas (monsters' ui_icon cells grow from its start): 4U's OUTBREAK board icons, which
# 4U lists after the boss icons of a frenzy quest (4U board value 88, cmn_micon 88) and an Apex quest (123 = index 122 + 1)
ICON_OUTBREAK = ICON_PAGE2 + 48
ICON_OUTBREAK_APEX = ICON_PAGE2 + 47
BOARD_FIRST = 200           # quest board icon byte of that cell (module/icons.c BOARD_FIRST)
DATA_POOL = 1024 * 1024     # the module's memory for every monster's data file (module/port.c POOL_SIZE; checked by
                            # module/build.py). 256 KB until Monoblos, which left 864 bytes of it free; 512 KB until core
                            # 3.2.0 (98 % used with the frenzy and Apex packages)


def board_byte(ui_index):
    """quest board icon byte (questData +0xD6) showing UI index ui_index of our atlas"""
    assert ui_index >= ICON_PAGE2
    return ui_index - ICON_PAGE2 + BOARD_FIRST


def load(path=TOML):
    with open(path, 'rb') as f:
        return tomllib.load(f)


def monsters(reg=None):
    return (reg or load())['monster']


def monster(name, reg=None):
    for m in monsters(reg):
        if m['name'] == name: return m
    raise KeyError('no monster %r in allocations.toml' % name)


def maps(reg=None):
    """[[map]] entries: map packages that own quest IDs (their Harvest Tours)"""
    return (reg or load()).get('map', [])


def map_entry(name, reg=None):
    for mp in maps(reg):
        if mp['name'] == name: return mp
    raise KeyError('no [[map]] %r in allocations.toml' % name)


def map_data(reg=None):
    """the [[map]] entries with a data file of their own ([map.append]: a map no monster names, Sunken Hollow, carries
    its board name), in allocations.toml order: data slots PORT_N + k (module/port.h, port_data_names), their records
    after every monster's and shared package's (data_entries)"""
    return [mp for mp in maps(reg) if mp.get('append')]


ROUTE_FIELDS = {'area_link': 40, 'area_eat': 41, 'map_info': 42, 'area_select': 43, 'area_patrol': 44}   # GU manifest fields


def battle_stqr_path(folder):
    """path of a map's own battle-theme STQR (allocations.toml [[map]] bgm_ids), in its stage arc mNNd.arc; module/build.py
    puts its hash in port_stages[].bgm_stqr (module/bgm.c)"""
    return 'sound\\bgm\\battle\\bgm_m%02d' % folder


def route_path(em, kind, folder):
    """path of a map's copy of GU monster em's (e.g. 'em021_00') area file `kind` (ROUTE_FIELDS), shipped in its
    map_com arc (maps/<map>/package.toml [routes]); module/build.py puts its hash in port_stages[].routes (module/port.c
    route_c)"""
    return 'enemy\\%s\\%s_m%02d' % (kind, em, folder)


def tours(reg=None):
    """every tour quest, in quest-list order: [dict(quest, map, after, spec)], from maps/<map>/package.toml [[tour]]"""
    return [dict(quest=t['quest'], map=mp['name'], after=mp.get('append_after'), spec=t)
            for mp in maps(reg) for t in paths.package_toml(mp['name']).get('tour', [])]


def shared(reg=None):
    """[[shared]] entries: shared packages that own quest IDs (the frenzy package's quests)"""
    return (reg or load()).get('shared', [])


def data_entries(reg=None):
    """the entries with a data file, in append order (records appended to GU tables, item IDs, the core's TBLA / TXTA
    order: module/port.c port_data_order): the monsters in registry order, each followed by the shared packages that
    append records (a [shared.append] table) and name it as append_after, in [[shared]] order. So a later monster's
    records come after a shared package's, which moves no shipped ID. The maps with a data file of their own
    (map_data) come last. Data slots (port_data_names) are another order: monsters, maps, shared packages"""
    reg = reg or load()
    out = []
    for m in monsters(reg):
        out.append(m)
        out += [e for e in shared(reg) if 'append' in e and e.get('append_after') == m['name']]
    return out + map_data(reg)


def data_entry(name, reg=None):
    """the allocations of an entry with a data file: a monster or a shared package that appends records"""
    for e in data_entries(reg):
        if e['name'] == name: return e
    raise KeyError('no entry %r with a data file in allocations.toml' % name)


def pkg_quests(reg=None):
    """every quest a map or shared package owns, in quest-list order: the tours (tours()), then the shared packages'
    quests; dict(quest, pkg = the owning package, map = the map package of its stage alias or None, after, tour)"""
    out = [dict(t, pkg=t['map'], tour=True) for t in tours(reg)]
    for e in shared(reg):
        if package(e) != e['name']: continue        # a second entry of a package (its quests are the first's)
        for q in paths.package_toml(e['name']).get('quest', []):
            out.append(dict(quest=q['quest'], pkg=e['name'], map=q.get('map'), after=e.get('append_after'), spec=q,
                            tour=False))
    return out


def stages():
    """the map packages with a stage alias ([stage] in their package.toml), in maps/ order"""
    return [mp for mp in paths.maps() if 'stage' in paths.package_toml(mp)]


def package(m):
    """the package (monsters/ folder) of an entry"""
    return m.get('package', m['name'])


def packages(reg=None):
    """package names in registry order of their first entry"""
    out = []
    for m in monsters(reg):
        if package(m) not in out: out.append(package(m))
    return out


def stage_map(m):
    """the map package (maps/<name>) holding the stage alias of entry m (its allocations.toml stage_alias): the one
    map in its package's `requires` whose package.toml folder is stage_alias[1]; None without stage_alias"""
    if 'stage_alias' not in m: return None
    maps = [r for r in paths.requires(m['name']) if paths.package_toml(r).get('kind') == 'map']
    mine = [r for r in maps if paths.package_toml(r).get('folder') == m['stage_alias'][1]]
    if len(mine) != 1:
        raise KeyError('%s: stage_alias %s needs one required map with folder %d (package.toml requires: %s)' % (
            m['name'], m['stage_alias'], m['stage_alias'][1], maps))
    return mine[0]


def quest_map_names(m):
    """the map packages with a stage alias that entry m's package requires: the maps its quest_maps may name"""
    return [r for r in paths.requires(m['name']) if r in paths.maps() and 'stage' in paths.package_toml(r)]


def offset(name, table, sub=None, reg=None):
    """records the entries before `name` in append order (data_entries) append to `table` (weapons: sub = 'w00'..)"""
    n = 0
    for m in data_entries(reg):
        if m['name'] == name: return n
        a = m.get('append', {}).get(table, 0)
        n += a.get(sub, 0) if isinstance(a, dict) else a
    raise KeyError(name)


GU_ITEMS = 2991                          # GU's item records (IDs 0..2990), notes/items-append.md
NAME_DUMMY = ((105, 111), (221, 227))    # monsterName's entries 'dummy1'..'dummy7': first list, second list
# Entries GU leaves empty in all five languages (C, 2026-11-28): 249, the second list's twin of the nameless registry
# index 133 (em087, a quest object); 133 itself is that object's own entry and stays out. 222 was the last dummy, so the
# next monster takes 249 (a proposal to the maintainer, issue of Black Diablos / Blue Yian Kut-Ku; module/items.c
# renames an empty entry as it does a dummy one)
NAME_EMPTY = (249,)
# Entries appended to monsterName (GU has 268 in every language, C): with no dummy or empty entry left (Blue Yian
# Kut-Ku took 249), a monster's name is a TXTA append of monsterName (tools/portdata.py name_section), entries 268, 269
# ... consecutive in [[monster]] order. GU reads the name entry as a u32 everywhere but on the Notes detail page, whose
# three `ldrb` of the list record's +0 (0x5b21cc / 0x5b2298 / 0x5b230c, C) module/build.py turns into `ldr` (GU's own
# records hold the entry in a u32 with bytes 1..3 zero, C). Red Khezu, 2026-11-30: a proposal to the maintainer.
NAME_GU_COUNT = 268


def item_count(reg=None):
    """item records once every appended item is in (allocations.toml [monster.append] / [shared.append] items)"""
    return GU_ITEMS + sum(m.get('append', {}).get('items', 0) for m in data_entries(reg))


def values(m, key):
    v = m.get(key)
    if v is None: return []
    if key in RANGES: return list(range(v[0], v[1] + 1))
    return list(v) if isinstance(v, list) else [v]


def check(reg=None, gu_main=paths.GU_MAIN):
    reg = reg or load()
    pools, ms, errs = reg['pools'], reg['monster'], []
    if QUEST_PLACEHOLDER in pools['quests'] + pools['quest_slots']:
        errs.append('quest %d is the appended quests\' placeholder (module/quest.c)' % QUEST_PLACEHOLDER)
    seen = {}
    by_name = {m.get('name'): m for m in ms}
    companions = {m.get('name') for m in ms if 'companion_of' in m}
    order = {'registry_index': 0, 'notes_entry': 0}     # next position of each ORDERED key
    for k, m in enumerate(ms):
        comp = m.get('companion_of')
        lease = m.get('save') == 'lease'
        need = ('name', 'em_id', 'registry_index', 'donor_index', 'name_entry') + (() if lease else ('save_index',))
        if m.get('save', 'lease') != 'lease' or (lease and 'save_index' in m):
            errs.append('%s: save is "lease" (then no save_index) or absent' % m.get('name', k))
        no_notes = m.get('notes', True) is False
        for key in need + (() if comp or no_notes else ('notes_entry',)):
            if key not in m: errs.append('%s: missing %s' % (m.get('name', k), key))   # module/build.py needs them
        if m.get('notes', True) not in (True, False) or (no_notes and 'notes_entry' in m):
            errs.append('%s: notes is true or false, and notes = false takes no notes_entry' % m.get('name', k))
        if m.get('em_id', 0) >> 8 == 0 and 'mapicon_class' not in m:   # a new em number has no GU size class
            errs.append('%s: missing mapicon_class' % m.get('name', k))
        if ('ui_icon' in m) != ('icon_4u' in m):                        # a cell and its art (tools/ui_icons.py)
            errs.append('%s: ui_icon and icon_4u go together' % m.get('name', k))
        if m.get('ui_icon', 0) >= ICON_OUTBREAK_APEX:
            errs.append('%s: ui_icon %d reaches the OUTBREAK cells' % (m.get('name', k), m['ui_icon']))
        if comp:
            o = by_name.get(comp)
            if not o or 'companion_of' in o:
                errs.append('%s: companion_of %r is not a monster entry' % (m['name'], comp))
            elif package(o) != package(m) or m.get('name_entry') != o.get('name_entry'):
                errs.append('%s: a companion shares its owner\'s package and name entry' % m['name'])
            for key in ('notes_entry', 'quests', 'quest_slots', 'quest_append', 'items', 'decorations', 'append',
                        'armor_models', 'weapon_models', 'bgm_ids', 'stage_alias'):
                if key in m: errs.append('%s: a companion has no %s (its owner holds them)' % (m['name'], key))
        elif 'save_index' in m and m.get('name_entry') != m['save_index']:
            # the quest result's size record names the save slot's ID: GMD entry = the slot's registry index
            # (module/main.c name_index_c; Stygian test 2026-10-28 showed the slot's dummy name)
            errs.append('%s: name_entry %s != save_index %d (the size record names the save slot)' % (
                m['name'], m.get('name_entry'), m['save_index']))
        for key in ORDERED:
            if key in m and m[key] != pools[key][0] + order[key]:
                errs.append('%s: %s %d, expected %d (consecutive in [[monster]] order)' %
                            (m['name'], key, m[key], pools[key][0] + order[key]))
            order[key] += key in m
        for key in RANGES + LISTS + SCALARS + ORDERED:
            taken = {}
            for v in values(m, key):
                lo, hi = (pools[key][0], pools[key][-1]) if key not in ('quests', 'quest_slots') else (None, None)
                if key in ('quests', 'quest_slots') and v not in pools[key]:
                    errs.append('%s: %s %d not in the pool %s' % (m['name'], key, v, pools[key]))
                elif lo is not None and not lo <= v <= hi and not (key == 'items' and m.get('append', {}).get('items')) \
                        and not (key == 'name_entry' and ('variant_alias' in m or v >= NAME_GU_COUNT)):   # the parent's /
                        # appended names (checked below)
                    errs.append('%s: %s %#x outside the pool [%#x, %#x]' % (m['name'], key, v, lo, hi))   # appended
                    # items are past GU's table instead (checked below)
                if (comp or 'variant_alias' in m) and key == 'name_entry': continue   # its owner's / parent's
                                                                    # (checked above / below)
                if (key, v) in seen and not (key == 'save_index' and comp and seen[key, v] in companions):
                    taken.setdefault(seen[key, v], []).append(v)   # companions may share one tally slot
                seen[key, v] = m['name']
            for other, vs in taken.items():
                errs.append('%s: %s %#x..%#x (%d values) already taken by %s' % (m['name'], key, vs[0], vs[-1],
                                                                                  len(vs), other))
        em = m.get('em_id', 0) & 0xff
        if not pools['em_number'][0] <= em <= pools['em_number'][1] and m.get('em_id', 0) >> 8 == 0:
            errs.append('%s: em number %d is a GU monster (variant 0)' % (m['name'], em))
        for key, v in (('em_id', m.get('em_id')), ('stage folder', (m.get('stage_alias') or [0, None])[1])):
            if v is None: continue
            # one stage alias serves every entry with the same one: the map package that holds it (stage_map; Dalamadur
            # / Shah: Speartip Crag; the Apex package on Gogmazios' Battlequarters and Stygian's Heaven's Mount)
            if key == 'stage folder' and (key, v) in seen and m['stage_alias'] == seen.get(('stage alias', v)):
                continue
            if (key, v) in seen: errs.append('%s: %s %#x already taken by %s' % (m['name'], key, v, seen[key, v]))
            seen[key, v] = m['name']
            if key == 'stage folder':
                seen[('stage alias', v)] = m['stage_alias']
        sa = m.get('stage_alias')
        if sa and not pools['stage_folder'][0] <= sa[1] <= pools['stage_folder'][1]:
            errs.append('%s: stage folder %d outside the pool' % (m['name'], sa[1]))
        for qm in m.get('quest_maps', []):              # [quest, map]: one quest on another map (port.c port_quest_stage)
            if not (isinstance(qm, list) and len(qm) == 2 and qm[0] in m.get('quests', [])):
                errs.append('%s: quest_maps %r: [one of its quests, a map package]' % (m['name'], qm))
            elif qm[1] not in quest_map_names(m):
                errs.append('%s: quest_maps %r: no map with a [stage] in its package\'s requires' % (m['name'], qm))
        ai = m.get('ai_stage_maps', [])                 # its 4U stage cases on these maps' aliases (stage_alias.c)
        if not (isinstance(ai, list) and len(set(ai)) == len(ai)):
            errs.append('%s: ai_stage_maps %r: a list of map packages, each once' % (m['name'], ai))
        for mp in ai if isinstance(ai, list) else []:
            if mp not in quest_map_names(m):
                errs.append('%s: ai_stage_maps %r: no map with a [stage] in its package\'s requires' % (m['name'], mp))
            elif not 27 < paths.package_toml(mp)['stage'].get('ai_stage', 0) < 256:
                errs.append('%s: ai_stage_maps %r: the map gives no [stage] ai_stage (GU\'s AI-table number for its '
                            '4U stage, no GU stage: 28..255)' % (m['name'], mp))
        for key, models in (('armor model', m.get('armor_models', [])),
                            *(('w%s model' % c[1:], [v]) for c, v in m.get('weapon_models', {}).items())):
            for v in models:
                if (key, v) in seen and seen[key, v] != m['name']:
                    errs.append('%s: %s %d already taken by %s' % (m['name'], key, v, seen[key, v]))
                seen[key, v] = m['name']
        wl = m.get('append', {}).get('weapon_lines', {})   # create rows of a class with several lines (weapons4u)
        for c, v in wl.items():
            if not (isinstance(v, int) and 2 <= v <= m['append'].get('weapons', {}).get(c, 0)):
                errs.append('%s: weapon_lines.%s %r: 2 .. its weapons.%s (a class with one line needs none)' % (
                    m['name'], c, v, c))
        if m.get('quest_append', False) not in (True, False):
            errs.append('%s: quest_append is true or false' % m['name'])
        elif m.get('quest_append'):                     # appended (module/quest.c): nothing renamed
            if m.get('quest_slots'): errs.append('%s: quest_append takes no quest_slots' % m['name'])
        elif len(m.get('quest_slots', [])) != len(m.get('quests', [])):
            errs.append('%s: one quest_slot per quest' % m['name'])
        if len(m.get('quests', [])) > QUESTS_PER_ENTRY:
            errs.append('%s: more than %d quests' % (m['name'], QUESTS_PER_ENTRY))
        ne = m.get('name_entry', 0)                     # one of monsterName's dummy entries, first or second list
        va = m.get('variant_alias')
        if va is not None:                              # a variant alias: its parent's em, a variant of its own
            par = [o for o in ms if o.get('em_id') == va]
            if va & 0xff != m.get('em_id', 0) & 0xff or va >> 8 == m.get('em_id', 0) >> 8 or va >> 12:
                errs.append('%s: variant_alias %#x is no other variant of em_id %#x\'s em' % (m['name'], va, m.get('em_id', 0)))
            elif par and (ne != par[0].get('name_entry') or 'variant_alias' in par[0]):
                errs.append('%s: variant_alias %#x: name_entry %d, its parent %s has %s (no alias of an alias)' % (
                    m['name'], va, ne, par[0]['name'], par[0].get('name_entry')))
        elif ne >= NAME_GU_COUNT and not comp:          # appended to monsterName: consecutive in [[monster]] order
            want = NAME_GU_COUNT + sum(o.get('name_entry', 0) >= NAME_GU_COUNT for o in ms[:k]
                                       if 'companion_of' not in o and 'variant_alias' not in o)
            if ne != want:
                errs.append('%s: appended name_entry %d, expected %d (consecutive from %d in [[monster]] order)' % (
                    m['name'], ne, want, NAME_GU_COUNT))
        elif not any(a <= ne <= b for a, b in NAME_DUMMY) and ne not in NAME_EMPTY and not comp:
            errs.append('%s: name_entry %d is no dummy entry %s, empty entry %s or appended entry (>= %d)' % (
                m['name'], ne, NAME_DUMMY, NAME_EMPTY, NAME_GU_COUNT))
        n_app = m.get('append', {}).get('items', 0)     # appended items: IDs right after GU's and the earlier ones
        if n_app:
            first = GU_ITEMS + offset(m['name'], 'items', reg=reg)
            if m.get('items') != [first, first + n_app - 1]:
                errs.append('%s: items %s, expected [%d, %d] (append items = %d)' % (m['name'], m.get('items'),
                                                                                    first, first + n_app - 1, n_app))
    for m in ms:                                    # guest_in: quests of another entry (of its package, or of another
                                                    # package: the core swaps it in only while it is installed)
        gq = m.get('guest_in', [])
        if gq and ('companion_of' in m or 'standin_id' not in m):
            # a fixed save slot is fine: save.c's slot_free keeps the quest's guests' fixed slots out of its leases
            errs.append('%s: a guest is a monster entry with a standin_id' % m['name'])
        if len(gq) > QUESTS_PER_ENTRY:
            errs.append('%s: more than %d guest_in quests' % (m['name'], QUESTS_PER_ENTRY))
        for q in gq:
            owners = [o for o in ms if q in o.get('quests', [])]
            if len(owners) != 1 or owners[0] is m:
                errs.append('%s: guest_in %d is no quest of another entry' % (m['name'], q))
            elif owners[0].get('standin_id') == m.get('standin_id') or \
                    q in owners[0].get('standin_alt', [0])[1:] and owners[0]['standin_alt'][0] == m.get('standin_id'):
                errs.append('%s: guest_in %d names the quest owner\'s own stand-in' % (m['name'], q))
        for q in m.get('guest_no_standin', []):     # another package's quests only: one package installs as a whole
            owners = [o for o in ms if q in o.get('quests', [])]
            if q not in gq or len(owners) != 1 or package(owners[0]) == package(m):
                errs.append('%s: guest_no_standin %d is no guest_in quest of another package' % (m['name'], q))
        for g in m.get('guest_add', []):            # module/quest.c port_guest_add (header PORT_GUEST_ADDS)
            q = g.get('quest')
            owners = [o for o in ms if q in o.get('quests', [])]
            num = lambda v: isinstance(v, (int, float))
            if not (q in gq and len(owners) == 1 and package(owners[0]) != package(m) and g.get('slot') in (2, 3, 4)
                    and 1 <= g.get('weight', 0) <= 100 and len(g.get('record', [])) == 5
                    and all(0 <= v < 256 for v in g['record'] + [g.get('size_table', -1), g.get('stamina', -1)])
                    and 0 < g.get('size', 0) < 65536 and 0 < g.get('area', 0) < 256 and num(g.get('angle'))
                    and len(g.get('pos', [])) == 3 and all(map(num, g['pos']))):
                errs.append('%s: guest_add %r: a guest_in quest of another package, slot 2..4, weight 1..100, record '
                            '(5 bytes), size, size_table, stamina, area, angle, pos [x, y, z]' % (m['name'], q))
        if len({g.get('quest') for g in m.get('guest_add', [])}) != len(m.get('guest_add', [])):
            errs.append('%s: guest_add: one row per quest' % m['name'])
        if 'stage_alias_quests' in m and (not m.get('stage_alias') or            # module/port.h stage_mask
                                          not set(m['stage_alias_quests']) <= set(m.get('quests', []))):
            errs.append('%s: stage_alias_quests needs stage_alias and lists only its own quests' % m['name'])
    ported = {o.get('em_id') for o in ms}
    for m in ms:                                    # upgrade_in: quests of its alias parent's entry (GU parent: any)
        uq = m.get('upgrade_in', [])
        if uq and ('variant_alias' not in m or m.get('save') != 'lease'):
            errs.append('%s: upgrade_in takes a variant_alias entry with save = "lease"' % m['name'])
        gu_parent = m.get('variant_alias') not in ported
        for q in uq:
            owners = [o for o in ms if q in o.get('quests', [])]
            if len(owners) != 1 or package(owners[0]) == package(m) or (
                    not gu_parent and owners[0].get('em_id') != m.get('variant_alias')):
                errs.append('%s: upgrade_in %d is no quest of %s (another package)' % (
                    m['name'], q, "another package's entry" if gu_parent else "its alias parent's entry"))
        if not set(m.get('upgrade_only', [])) <= set(uq) or (m.get('upgrade_only') and not gu_parent):
            errs.append('%s: upgrade_only takes upgrade_in quests of a GU-native alias parent' % m['name'])
    errs += check_maps(reg, seen)
    errs += check_shared(reg, seen)
    errs += check_packages(reg)
    if gu_main and os.path.exists(gu_main):        # the em IDs must be free in GU's own registry
        img = open(gu_main, 'rb').read()
        gu_ids = {struct.unpack_from('<I', img, GU_PAIRS + 8 * i)[0] for i in range(GU_COUNT)}
        ported = {m.get('em_id') for m in ms}
        gu_index = {struct.unpack_from('<I', img, GU_PAIRS + 8 * i)[0]: struct.unpack_from('<I', img, GU_PAIRS + 8 * i + 4)[0]
                    for i in range(GU_COUNT)}
        for m in ms:
            if m.get('em_id') in gu_ids: errs.append('%s: em_id %#x is a GU monster' % (m['name'], m['em_id']))
            va = m.get('variant_alias')
            if va is not None and va not in gu_ids | ported:
                errs.append('%s: variant_alias %#x is neither a GU monster nor a port' % (m['name'], va))
            elif va in gu_ids and m.get('name_entry') != gu_index[va]:
                errs.append('%s: name_entry %s, its GU parent %#x has entry %d (= its registry index)' % (
                    m['name'], m.get('name_entry'), va, gu_index[va]))
            em = m.get('em_id', 0) & 0xff
            if m.get('em_id', 0) >> 8 and em not in gu_ids | ported:   # a variant: variant 0 must exist (GU or ours)
                errs.append('%s: em_id %#x is a variant of em %d, which neither GU nor a port has' %
                            (m['name'], m['em_id'], em))
    return errs


def check_maps(reg, seen):
    """[[map]] entries: a map package each, quests from the pool that no other entry takes, append_after a monster
    when it has quests, and its package.toml [[tour]] tables naming exactly those quests, one each"""
    errs, names = [], [m['name'] for m in monsters(reg)]
    pools = reg['pools']
    for mp in maps(reg):
        name = mp.get('name')
        if name not in paths.maps():
            errs.append('map entry %r: no maps/%s/package.toml' % (name, name)); continue
        extra = set(mp) - {'name', 'quests', 'append_after', 'append', 'bgm_ids'}
        if extra: errs.append('map %s: unknown keys %s' % (name, sorted(extra)))
        if len(mp.get('bgm_ids', [])) > 1:
            errs.append('map %s: one bgm_id (its battle theme)' % name)
        for v in mp.get('bgm_ids', []):
            if not pools['bgm_ids'][0] <= v <= pools['bgm_ids'][-1]:
                errs.append('map %s: bgm_id %#x outside the pool' % (name, v))
            if ('bgm_ids', v) in seen: errs.append('map %s: bgm_id %#x already taken by %s' % (name, v, seen['bgm_ids', v]))
            seen['bgm_ids', v] = name
        if set(mp.get('append', {})) - {'stage_name'} or mp.get('append', {}).get('stage_name', 1) != 1:
            errs.append('map %s: [map.append] holds only stage_name = 1 (its board name)' % name)
        named = [m['name'] for m in monsters(reg) if m.get('append', {}).get('stage_name') and
                 m.get('stage_alias', [0, 0])[1] == paths.package_toml(name).get('folder')]
        if mp.get('append') and named:
            errs.append('map %s: its board name is also %s\'s ([monster.append] stage_name)' % (name, named))
        if mp.get('quests') and mp.get('append_after') not in names:     # where its tours go in the quest list
            errs.append('map %s: append_after %r is no monster entry' % (name, mp.get('append_after')))
        for q in mp.get('quests', []):
            if q not in pools['quests']: errs.append('map %s: quest %d not in the pool' % (name, q))
            if ('quests', q) in seen: errs.append('map %s: quest %d already taken by %s' % (name, q, seen['quests', q]))
            seen['quests', q] = name
        ts = paths.package_toml(name).get('tour', [])
        listed = [t.get('quest') for t in ts]
        if sorted(listed) != sorted(mp.get('quests', [])):
            errs.append('map %s: quests %s, its package.toml tours name %s' % (name, mp.get('quests'), listed))
        for t in ts:
            extra = set(t) - {'quest', 'from_4u', 'template'}
            if extra: errs.append('map %s: tour %s: unknown keys %s' % (name, t.get('quest'), sorted(extra)))
            for key in ('from_4u', 'template'):
                if not isinstance(t.get(key), int): errs.append('map %s: tour %s: no %s' % (name, t.get('quest'), key))
    if len(maps(reg)) > len({mp.get('name') for mp in maps(reg)}):
        errs.append('a map has two [[map]] entries')
    return errs


def check_shared(reg, seen):
    """[[shared]] entries: a shared package each, quests from the pool that no other entry takes, append_after a
    monster, its package.toml [[quest]] tables naming exactly those quests, and each `map` a map package with a stage
    alias that the package requires"""
    errs, names = [], [m['name'] for m in monsters(reg)]
    for e in shared(reg):
        name = e.get('name')
        if package(e) not in paths.shared():
            errs.append('shared entry %r: no shared/%s/package.toml' % (name, package(e))); continue
        extra = set(e) - {'name', 'package', 'quests', 'append_after', 'items', 'append', 'bgm_ids'}
        if extra: errs.append('shared %s: unknown keys %s' % (name, sorted(extra)))
        for v in e.get('bgm_ids', []):
            if not reg['pools']['bgm_ids'][0] <= v <= reg['pools']['bgm_ids'][-1]:
                errs.append('shared %s: bgm_id %#x outside the pool' % (name, v))
            if ('bgm_ids', v) in seen: errs.append('shared %s: bgm_id %#x already taken by %s' % (name, v, seen['bgm_ids', v]))
            seen['bgm_ids', v] = name
        if set(e.get('append', {})) - {'items'}:        # only items so far: the core appends nothing else of theirs
            errs.append('shared %s: [shared.append] takes items only' % name)
        n_app = e.get('append', {}).get('items', 0)     # appended items: right after those of append_after
        first = GU_ITEMS + offset(name, 'items', reg=reg) if n_app and e.get('append_after') in names else None
        if (n_app or 'items' in e) and e.get('items') != [first, (first or 0) + n_app - 1]:
            errs.append('shared %s: items %s, expected [%s, %s] (append items = %d)' % (
                name, e.get('items'), first, first and first + n_app - 1, n_app))
        for v in values(e, 'items'):
            if ('items', v) in seen: errs.append('shared %s: item %d already taken by %s' % (name, v, seen['items', v]))
            seen['items', v] = name
        if e.get('append_after') not in names:
            errs.append('shared %s: append_after %r is no monster entry' % (name, e.get('append_after')))
        for q in e.get('quests', []):
            if q not in reg['pools']['quests']: errs.append('shared %s: quest %d not in the pool' % (name, q))
            if ('quests', q) in seen: errs.append('shared %s: quest %d already taken by %s' % (name, q, seen['quests', q]))
            seen['quests', q] = name
        if package(e) != name:                         # a package's second entry: items only, its quests the first's
            if e.get('quests') or e.get('bgm_ids') or not e.get('append'):
                errs.append('shared %s: a second entry of package %s takes appended items only' % (name, package(e)))
            continue
        pk = paths.package_toml(name)
        qs = pk.get('quest', [])
        if [q.get('quest') for q in qs] != e.get('quests', []):
            errs.append('shared %s: quests %s, its package.toml [[quest]] tables name %s (same order)' % (
                name, e.get('quests'), [q.get('quest') for q in qs]))
        for q in qs:
            extra = set(q) - {'quest', 'from_4u', 'map'}
            if extra: errs.append('shared %s: quest %s: unknown keys %s' % (name, q.get('quest'), sorted(extra)))
            if 'from_4u' in q and not isinstance(q['from_4u'], int):   # none: a quest of the package's own (apex_deviants)
                errs.append('shared %s: quest %s: from_4u is no 4U quest number' % (name, q.get('quest')))
            mp = q.get('map')
            if mp is not None and (mp not in stages() or mp not in pk.get('requires', [])):
                errs.append('shared %s: quest %s: map %r is no required map package with a [stage]' % (
                    name, q.get('quest'), mp))
    if len(shared(reg)) > len({e.get('name') for e in shared(reg)}):
        errs.append('a shared package has two [[shared]] entries')
    return errs


def check_packages(reg=None):
    """package dependencies: every `requires` names a map package (maps/<name>/package.toml, kind "map") or a shared
    one (shared/<name>/package.toml, kind "utility"), an entry with stage_alias requires exactly one map whose folder
    is stage_alias[1], every map is required by a monster"""
    errs, used = [], set()
    maps = paths.maps()
    for p in packages(reg):
        for r in paths.package_toml(p).get('requires', []):
            if not (r in maps and paths.package_toml(r).get('kind') == 'map' or
                    r in paths.shared() and paths.package_toml(r).get('kind') == 'utility'):
                errs.append('%s: requires %r, which is no map or shared package (maps/<name>, shared/<name>)' % (p, r))
            used.add(r)
    for m in monsters(reg):
        try:
            mp = stage_map(m)
        except KeyError as e:
            errs.append(str(e).strip('"\'')); continue
        if mp and paths.package_toml(mp).get('gu_stage') != m['stage_alias'][0]:
            errs.append('%s: stage_alias %s, its map %s has gu_stage %s' % (m['name'], m['stage_alias'], mp,
                                                                          paths.package_toml(mp).get('gu_stage')))
    for b in paths.bundles():                  # a map with tours and no monster yet comes with the Harvest Tours card
        used |= set(paths.package_toml(b).get('requires', []))
    for mp in maps:
        t = paths.package_toml(mp)
        if t.get('name') != mp or t.get('kind') != 'map' or not isinstance(t.get('folder'), int):
            errs.append('maps/%s/package.toml: name = its folder, kind = "map" and a folder number' % mp)
        if mp not in used:
            errs.append('map %s is required by no monster and no bundle' % mp)
    for s in paths.shared():
        t = paths.package_toml(s)
        if t.get('name') != s or t.get('kind') != 'utility':
            errs.append('shared/%s/package.toml: name = its folder and kind = "utility"' % s)
        for r in t.get('requires', []):     # the installer installs a utility's requires with it, theirs too
            if r not in maps and (r not in paths.shared() or r == s):    # (installer manifest.rs closure)
                errs.append('shared %s: requires %r, which is no map or other shared package' % (s, r))
            used.add(r)
    toured = {e['name'] for e in globals()['maps'](reg) if e.get('quests')}
    brought = set()
    for b in paths.bundles():
        t = paths.package_toml(b)
        if t.get('name') != b or t.get('kind') != 'bundle' or not t.get('requires'):
            errs.append('bundles/%s/package.toml: name = its folder, kind = "bundle" and requires' % b)
        for r in t.get('requires', []):
            if r not in maps: errs.append('bundle %s: requires %r, which is no map package' % (b, r))
        brought |= set(t.get('requires', []))
    if toured - brought:
        errs.append('maps with Harvest Tours in no bundle (bundles/harvest_tours requires): %s' % sorted(toured - brought))
    return errs


def header(reg=None):
    """C defines: <NAME>_<KEY> per monster, plus PORT_MONSTER_COUNT"""
    reg = reg or load()
    out = ['/* alloc.h: generated by tools/alloc.py from allocations.toml -- do not edit */', '#pragma once',
           '#define PORT_MONSTER_COUNT %du' % len(reg['monster']),
           '#define PORT_NOTES_COUNT %du' % sum('notes_entry' in m for m in reg['monster']),
           '#define PORT_ITEM_COUNT %du' % item_count(reg),
           '#define PORT_DATA_COUNT %du' % len(data_entries(reg)),
           '#define PORT_TOUR_COUNT %du' % len(pkg_quests(reg)),
           '#define PORT_STAGE_COUNT %du' % len(stages()),
           '#define PORT_FILE_ID_MIN 0x%xu' % reg['pools']['file_ids'][0],
           '#define PORT_DATA_POOL %du' % DATA_POOL]
    for e in shared(reg):                           # a shared package's appended items (wystone.c)
        if e.get('items'): out.append('#define SHARED_%s_ITEM_FIRST %du' % (e['name'].upper(), e['items'][0]))
    ups = [(q, m['variant_alias'], m['em_id'], int(q in m.get('upgrade_only', [])))
           for m in reg['monster'] for q in m.get('upgrade_in', [])]
    if ups:                                         # {quest, alias parent ID, upgraded ID, only} (module/main.c)
        out += ['#define PORT_UPGRADE_COUNT %du' % len(ups),
                '#define PORT_UPGRADES {%s}' % ', '.join('{%du, 0x%xu, 0x%xu, %du}' % u for u in ups)]
    f32 = lambda v: '%rf' % struct.unpack('<f', struct.pack('<f', v))[0]   # the float32 value, exact
    adds = [(g['quest'], m['em_id'], g['slot'], g['weight'], *g['record'], g['size'], g['size_table'], g['stamina'],
             g['area'], *map(f32, [g['angle'], *g['pos']])) for m in reg['monster'] for g in m.get('guest_add', [])]
    if adds:                                        # module/quest.c struct guest_add
        out += ['#define PORT_GUEST_ADD_COUNT %du' % len(adds),
                '#define PORT_GUEST_ADDS {%s}' % ', '.join(
                    '{%du, 0x%xu, %du, %du, %du, %du, %du, %du, %du, %du, %du, %du, %du, %s, %s, %s, %s}' % a
                    for a in adds)]
    for k, m in enumerate(reg['monster']):
        p = m['name'].upper()
        d = [('PORT', '%d' % k), ('EM_ID', '0x%xu' % m['em_id']), ('INDEX', '%du' % m['registry_index'])]
        for key, c in (('donor_index', 'DONOR_INDEX'), ('save_index', 'SAVE_INDEX'), ('name_entry', 'NAME_ENTRY'),
                       ('ui_icon', 'UI_ICON'), ('mapicon_class', 'MAPICON'), ('notes_entry', 'NOTES_ENTRY')):
            if key in m: d.append((c, '%du' % m[key]))
        if 'standin_id' in m: d.append(('STANDIN_ID', '0x%xu' % m['standin_id']))
        if 'variant_alias' in m: d += [('ALIAS_ID', '0x%xu' % m['variant_alias']),
                                       ('ALIAS_VARIANT', '%du' % (m['variant_alias'] >> 8))]
        if 'save_index' in m: d.append(('SAVE_ID', '0x%xu' % (0x1064 + m['save_index'] - 105)))
        if 'file_ids' in m: d += [('FILE_ID_FIRST', '0x%xu' % m['file_ids'][0]), ('FILE_ID_LAST', '0x%xu' % m['file_ids'][1])]
        for key, c in (('items', 'ITEM'), ('decorations', 'DECO')):
            if key in m: d += [(c + '_FIRST', '%du' % m[key][0]), (c + '_LAST', '%du' % m[key][1])]
        for key, c, f in (('quests', 'QUEST', '%du'), ('quest_slots', 'QUEST_SLOT', '%du'), ('bgm_ids', 'BGM_ID', '0x%xu')):
            for i, v in enumerate(m.get(key, [])): d.append(('%s%d' % (c, i), f % v))
        if 'stage_alias' in m: d += [('STAGE_FROM', '%du' % m['stage_alias'][0]), ('STAGE_FOLDER', '%du' % m['stage_alias'][1])]
        out.append('/* %s */' % m.get('title', m['name']))
        out += ['#define %s_%s %s' % (p, k, v) for k, v in d]
    for e in shared(reg):                               # a shared package's own sequences (frenzy.c: FRENZY_BGM_ID0..)
        out += ['#define %s_BGM_ID%d 0x%xu' % (e['name'].upper(), i, v) for i, v in enumerate(e.get('bgm_ids', []))]
    return '\n'.join(out) + '\n'


def show(reg=None):
    for m in monsters(reg):
        print('%s (%s)' % (m['name'], m.get('title', '')))
        for k, v in m.items():
            if k in ('name', 'title'): continue
            print('  %-15s %s' % (k, ', '.join('%#x' % x if k in ('em_id', 'standin_id', 'file_ids', 'bgm_ids')
                                               else str(x) for x in v) if isinstance(v, list) else v))


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['show']:
        show()
    elif a[:1] == ['header']:
        open(a[1], 'w').write(header())
    else:
        errs = check()
        for e in errs: print('ERROR', e)
        print('%d monster(s), %s' % (len(monsters()), 'OK' if not errs else '%d error(s)' % len(errs)))
        sys.exit(1 if errs else 0)
