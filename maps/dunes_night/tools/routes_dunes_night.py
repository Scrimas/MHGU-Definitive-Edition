"""routes_dunes_night.py : the night Dunes' own area data of the monsters of its quests (package.toml [routes] and
[port_routes] own = true), as Heaven's Mount's / the Sunken Hollow's: each listed GU area file with its map-5 records
rebuilt from the monster's 4U stage-18 data (tools/routes_native.py, the ports' writer for GU's own maps, with the
alias's direct exits), shipped in map_com m32.arc at alloc.route_path (module/build.py map_routes hashes the same
paths, module/port.c route_c serves them while a quest on the alias runs). GU's own Dunes (stage 5) keeps GU's files.

  routes_dunes_night.py            dry run: build every copy in memory, run every check, print the report (writes
                                   nothing; exit 1 when a check fails)

Called by build_dunes_night.py build_map_com. Why: GU's map-5 records describe its Dunes by day (Capcom's port of 4U
stage 17), and 4U's night Dunes (stage 18) has other exits (area 3 -> 7, C: m18's SIS against m17's) and other area
data: 4U em001 / em003 (Rathian, Pink Rathian) use area 3 at night (not by day), em099 / em100 / em101 / em119 (the
Diablos), em025 / em094 (the Seltas), em107 (Daimyo Hermitaur) have the hop 3 <-> 7, em001 / em003 1 <-> 3, 3 <-> 4,
3 <-> 7 (C: emd word 14 of stage 18 against 17, tools/routes4u.py). Rules (C unless marked):
  - [stage] links = 4U m18's SIS exits made two-way (routes_hm's rule; the alias's direct-exit test, module/
    stage_alias.c stage_direct); no ceiling_areas: the host's mask stays (Capcom's caves of the same ground, S)
  - per [routes] monster: GU's area_link / area_eat / map_info / area_select with map 5 from its [monsters_4u] class's
    stage-18 data: areas, one-hop links = 4U's hop table as it is, stay timers, routing (its 4U AI table's stage-18
    case), sleep / eating areas = [behaviour] (4U class vtable slot 66 for stage 18, by address in the toml). A hop GU's
    move type needs points for (GU's m05 point_pos, kept by the alias) is made with 4U's own exit / entry points where
    its AR4U entries carry it (tools/leave4u.py MAP_ALIASES / PORTS, module/area4u.c); a hop with neither is BLOCKED:
    this tool then fails (the user's rule of 2026-12-06: no invented detours; report it and solve it together)
  - [port_routes]: a port takes its donor's copy when its own 4U class gives the same files (compared byte for byte),
    else own = true: copies of its own from the donor's GU files (the ports' area-file rule) with its 4U class's data
  - every boss of a night quest (allocations.toml quest_maps "dunes_night", and the map's tours) is in [routes] or
    [port_routes] (a port by its standin: allocations.toml standin_id / standin_alt), its spawn area one of its 4U areas
"""
import glob, os, re, struct, sys, tomllib

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)                          # maps/dunes_night
ROOT = os.path.dirname(os.path.dirname(PKG))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import paths                                         # noqa: E402
sys.path.insert(1, paths.GU_PY)
import alloc, arcpack, emc, leave4u, routes4u, routes_hm, routes_native, sis, xfs   # noqa: E402

TOML = tomllib.load(open(os.path.join(PKG, 'package.toml'), 'rb'))
ROUTES = TOML.get('routes', {})
BEHAVIOUR = TOML.get('behaviour', {})
M4U = TOML.get('monsters_4u', {})
PORT_ROUTES = TOML.get('port_routes', {})
NAME, FOLDER, MAP, STAGE, N_AREAS = TOML['name'], TOML['folder'], TOML['gu_stage'], TOML['stage_4u'], 12
STAGE_ARC = os.path.join(paths.DUMP, 'romfs', 'loc', 'data', 'm%02d.arc' % STAGE)
T_SIS = 0x065375d5
ROUTE_TYPES = {'area_link': 0x4bf84f6f, 'area_select': 0x15e98d21, 'area_patrol': 0x0947f3c8, 'area_eat': 0x56d892d0,
               'map_info': 0x197e4d7a}
KINDS = ('area_link', 'area_eat', 'map_info', 'area_select')   # routes_native.FILES; area_patrol stays GU's
QUEST_GLOB = ('*', '*', 'romfs', 'nativeNX', 'loc', 'arc', 'quest', 'q*.arc')
T_QD, T_SET = 0x1bbfd18e, 0x2553701d                 # questData, setEmMain
assert MAP == 5 and STAGE == 18 and routes_native.MAPS[STAGE] == MAP


def alias_graph():
    """4U night Dunes exits {area: sorted neighbours} (areas 1..), from the SIS exits of m18.arc (C), made two-way"""
    _, ents = arcpack.read(open(STAGE_ARC, 'rb').read())
    E = {p: d for p, t, d in ents if t == T_SIS}
    g = {}
    for a in range(N_AREAS):
        recs = sis.parse(E['stage\\m%02dd\\m%02da%02dd\\m%02da%02dd-info' % (STAGE, STAGE, a, STAGE, a)])['sec'][1]
        g[a] = sorted({r[17] for r in recs} - {a})
    for a in list(g):
        for b in g[a]:
            if a not in g[b]: g[b] = sorted(g[b] + [a])
    return {a: [b for b in ns if b] for a, ns in g.items() if a}


def gu_ents(rom, em):
    return {(p, t): d for p, t, d in arcpack.read(rom.read('/nativeNX/arc/enemy/%s.arc' % em))[1]}


def cmd_4u(cls):
    """the 4U AI table (em_cmd of dump/romfs/data/<cls>.arc)"""
    ents = arcpack.read(open(os.path.join(paths.DUMP, 'romfs', 'data', '%s.arc' % cls), 'rb').read())[1]
    cmd = [d for p, t, d in ents if re.search(r'\\data\\em\d{3}_cmd$', p)]
    assert len(cmd) == 1, (cls, 'em_cmd')
    return cmd[0]


def scripts_4u(cls):
    """its 4U AI scripts reduced to its em (routes_native.area_files' own reduction)"""
    lens = open(paths.GU_MAIN, 'rb').read()[emc.LEN_TABLE:emc.LEN_TABLE + emc.LEN_COUNT]
    return [[emc.em_only(s, int(cls[2:]), lens) for s in g] for g in emc.parse(cmd_4u(cls))[1]]


def _resolve(items, const):
    """the script tree with each class switch of const ({'6f:0d': value}) replaced by the branch 4U takes"""
    out = []
    for it in items:
        if it[0] != 'BLOCK':
            out.append(it)
            continue
        key = '%02x%s' % (it[1], (':' + it[2].hex()) if it[2] else '')
        if key in const:
            cs = dict(it[3])
            out += _resolve(cs.get('CASE %d' % const[key], cs.get('ELSE', [])), const)
        else:
            out.append(('BLOCK', it[1], it[2], [(l, _resolve(sub, const)) for l, sub in it[3]]))
    return out


def routing(cls, scripts):
    """(where, route) of 4U class cls on stage 18: routes_seltas.routing, with the class switches leave4u.CLASS_CONST
    knows resolved first (the Rath class's `6f 0d`: its night routing sits under it, 0 = the ELSE branch for every
    ported quest, C: leave4u's note); asserted equal to routes_seltas.routing where the class has none"""
    R = routes_native.routes
    const = {k: v for k, v in leave4u.CLASS_CONST.get(cls, {}).items()}
    best = None
    for gi, g in enumerate(scripts):
        for si, s in enumerate(g):
            for path, sub in R._stage_blocks(_resolve(R.tree(R.tokens(s)), const), STAGE, []):
                areas = {}
                for it in sub:
                    if it[0] == 'BLOCK' and it[1] == 0x07:
                        for lab, items in it[3]:
                            if lab.startswith('CASE'):
                                r = R._by_back(items)
                                if any(r.values()): areas[int(lab.split()[1])] = r
                if not areas: continue
                score = (any(o == 0x40 and l == 'ELSE' for o, l in path),
                         not any(o == 0x40 and l != 'ELSE' for o, l in path), len(areas))
                if best is None or score > best[0]:
                    best = (score, 'g%d s%d' % (gi, si), areas)
    out = (best[1], best[2]) if best else (None, {})
    plain = R.routing(scripts, STAGE)
    if not const or plain[1]:
        assert out == plain, (cls, 'the resolved reader differs from routes_seltas.routing', out, plain)
    return out


def _arr(data):
    a = xfs.parse(data)['RouteFindDataResource']['mpArray']
    return a if isinstance(a, list) else [a]


def build(rom, gu, cls, beh, links, notes):
    """({kind: data} of GU species gu's files with map 5 from 4U class cls's stage 18, blocked hops)"""
    ents = gu_ents(rom, gu)
    files = {k: ents[('enemy\\%s\\%s' % (k, gu), ROUTE_TYPES[k])] for k in KINDS}
    sc = scripts_4u(cls)
    rt = routing(cls, sc)
    if not rt[1]: raise SystemExit('%s (4U %s): no stage-18 routing read' % (gu, cls))
    new, blocked = routes_native.area_files(rom, int(cls[2:]), None, files, [(STAGE, beh['sleep'], beh['eat'])], gu,
                                            notes, scripts=sc, links=links, routing=rt)
    for k in KINDS:
        if k != 'map_info':
            assert [o for o in _arr(new[k]) if o['mMapNo'] != MAP] == [o for o in _arr(files[k]) if o['mMapNo'] != MAP], (
                gu, cls, k, 'another map changed')
    return files, new, blocked[MAP]


def check_stage(fails, rep):
    st = TOML['stage']
    g = alias_graph()
    pairs = sorted({tuple(sorted((a, b))) for a in g for b in g[a]})
    if sorted(tuple(sorted(x)) for x in st.get('links', [])) != pairs:
        fails.append('package.toml [stage] links %s != 4U m18 SIS exits made two-way %s' % (st.get('links'), pairs))
    if 'ceiling_areas' in st:
        fails.append('package.toml [stage] ceiling_areas: the host\'s mask is meant to stay (module docstring)')
    if st.get('ai_stage') != 248:
        fails.append('package.toml [stage] ai_stage %s: GU\'s number for 4U stage 18 is 248' % st.get('ai_stage'))
    ledges = {}
    for cls in sorted(set(M4U.values()) | {s['monster_4u'] for s in PORT_ROUTES.values()}):
        nt = routes4u.emd_stage(cls, STAGE)['no_takeoff']
        if nt: ledges[cls] = nt
    rep['stage'] = dict(links=pairs, ceiling='host\'s (GU map 5)', no_takeoff_4u=ledges or 'none')
    return g


def check_sources(fails):
    import frenzy_arc
    if set(ROUTES) != set(BEHAVIOUR) or set(ROUTES) != set(M4U):
        fails.append('[routes] %s / [behaviour] %s / [monsters_4u] %s differ' % (sorted(ROUTES), sorted(BEHAVIOUR),
                                                                                 sorted(M4U)))
    for em in ROUTES:
        if em in frenzy_arc.SPECIES and M4U.get(em) != 'em%03d' % frenzy_arc.SPECIES[em]:
            fails.append('%s [monsters_4u] %s != frenzy_arc SPECIES em%03d' % (em, M4U.get(em), frenzy_arc.SPECIES[em]))
        if sorted(ROUTES[em]) != sorted(set(ROUTES[em]) & set(KINDS)):
            fails.append('%s [routes] %s: only %s are rebuilt here' % (em, ROUTES[em], KINDS))
    for em, spec in PORT_ROUTES.items():
        if spec['routes'] not in ROUTES or set(spec) - {'routes', 'monster_4u', 'own'}:
            fails.append('[port_routes] %s %s: its donor is no [routes] monster' % (em, spec))


def night_quests():
    """{quest id: owning entry or map} of the quests on this map: allocations.toml quest_maps + the map's tours"""
    reg = alloc.load()
    out = {}
    for m in alloc.monsters(reg):
        for q, mp in m.get('quest_maps', []):
            if mp == NAME: out[q] = m['name']
    for t in TOML.get('tour', []):
        out[t['quest']] = NAME
    return out


def port_of(em_id, qid, reg):
    """the port arc name ('em007_02') a quest's boss slot id stands for (its standin_id / standin_alt), else None"""
    for m in alloc.monsters(reg):
        if qid not in m.get('quests', []) and qid not in m.get('guest_in', []): continue
        alt = m.get('standin_alt', [0])
        uses_alt = qid in alt[1:]               # then its standin_id slots hold a real GU monster (Black Diablos' 11378)
        if (uses_alt and alt[0] == em_id) or (not uses_alt and m.get('standin_id') == em_id):
            e = m['em_id']
            return 'em%03d_%02d' % (e & 0xff, e >> 8)
    return None


def check_quests(fails, rep, areas_of):
    reg = alloc.load()
    want = night_quests()
    found, spawns = {}, []
    for f in sorted(glob.glob(os.path.join(ROOT, *QUEST_GLOB))):
        ents = arcpack.read(open(f, 'rb').read())[1]
        qd = [d for p, t, d in ents if t == T_QD]
        if not qd: continue
        qid = struct.unpack_from('<I', qd[0], 12)[0]
        if qid not in want: continue
        if qd[0][0x14] != MAP: fails.append('quest %d: stage %d, not GU\'s %d' % (qid, qd[0][0x14], MAP))
        bosses = []
        for s in range(5):
            em = struct.unpack_from('<H', qd[0], 0x64 + 13 * s)[0]
            if not em: continue
            gu = 'em%03d_%02d' % (em & 0xff, em >> 8)
            port = port_of(em, qid, reg)
            who = port or gu
            bosses.append(who)
            if port and port not in PORT_ROUTES and port not in ROUTES:
                fails.append('quest %d: port %s (slot %d, %s) not in [port_routes]' % (qid, port, s, gu))
            elif not port and gu not in ROUTES:
                fails.append('quest %d: GU %s (slot %d) not in [routes]' % (qid, gu, s))
        for p, t, d in ents:
            m = re.search(r'b_m%02dem(\d{3})_' % MAP, p)
            if t == T_SET and m:
                spawns.append((qid, 'em%s' % m.group(1), struct.unpack_from('<I', d, 12)[0]))
        found[qid] = bosses
    for q in sorted(set(want) - set(found)):
        rep.setdefault('quests_not_built', []).append(q)
    bad = []
    for qid, sp, area in spawns:
        for em in [e for e in list(ROUTES) + list(PORT_ROUTES) if e.startswith(sp + '_') and e in areas_of]:
            if any(b == em for b in found[qid]) and area not in areas_of[em]: bad.append((qid, em, area, areas_of[em]))
    if bad: fails.append('spawn areas outside the 4U stage-18 areas: %s' % bad)
    rep['quests'] = dict(sorted(found.items()))
    rep['spawns'] = sorted(set(spawns))


def route_source(path):
    """the 4U class a route copy (alloc.route_path: its last part is <em>_m32) was written from"""
    em = path.split(chr(92))[-1][:8]
    return M4U[em] if em in M4U else PORT_ROUTES[em]['monster_4u']


def routes_entries(rep):
    """[(path, type, data)] for map_com m32.arc: each listed kind of each [routes] monster and of each own = true
    [port_routes] port at alloc.route_path; every check above (raises with all failures)"""
    from romfs import RomFS
    fails, out = [], []
    rom = RomFS(paths.GU_ROMFS)
    links = check_stage(fails, rep)
    check_sources(fails)
    areas_of = {}
    copies = {}
    for em in sorted(ROUTES):
        notes = []
        files, new, blocked = build(rom, em, M4U[em], BEHAVIOUR[em], links, notes)
        if blocked: fails.append('%s (4U %s): BLOCKED 4U hops (no GU points, no 4U exit / entry): %s' % (em, M4U[em],
                                                                                                     blocked))
        changed = sorted(k for k in KINDS if new[k] != files[k])
        if changed != sorted(ROUTES[em]):
            fails.append('%s: [routes] %s, files that differ from GU\'s %s' % (em, sorted(ROUTES[em]), changed))
        copies[em] = new
        areas_of[em] = sorted(a for a, r in routes4u.emd_stage(M4U[em], STAGE)['dist'].items() if a and r[a] == 0)
        rep.setdefault('monsters', {})[em] = dict(monster_4u=M4U[em], behaviour=BEHAVIOUR[em], kinds=changed,
                                                  blocked=blocked, notes=notes)
        for kind in ROUTES[em]:
            out.append((alloc.route_path(em, kind, FOLDER), ROUTE_TYPES[kind], new[kind]))
    for em, spec in sorted(PORT_ROUTES.items()):
        gu, cls = spec['routes'], spec['monster_4u']
        if gu not in copies: continue
        notes = []
        _, new, blocked = build(rom, gu, cls, BEHAVIOUR[gu], links, notes)
        if blocked: fails.append('%s (4U %s): BLOCKED 4U hops: %s' % (em, cls, blocked))
        same = all(new[k] == copies[gu][k] for k in ROUTES[gu])
        if same == bool(spec.get('own')):
            fails.append('[port_routes] %s: own = %s, but its 4U %s files are %s %s\'s' % (
                em, spec.get('own', False), cls, 'the same as' if same else 'not', gu))
        areas_of[em] = sorted(a for a, r in routes4u.emd_stage(cls, STAGE)['dist'].items() if a and r[a] == 0)
        rep.setdefault('ports', {})[em] = dict(monster_4u=cls, donor=gu, own=not same, blocked=blocked, notes=notes)
        if spec.get('own'):
            for kind in ROUTES[gu]:
                out.append((alloc.route_path(em, kind, FOLDER), ROUTE_TYPES[kind], new[kind]))
    check_quests(fails, rep, areas_of)
    if fails:
        raise SystemExit('routes_dunes_night: %d check(s) failed:\n  %s' % (len(fails), '\n  '.join(fails)))
    rep['route_files'] = [p for p, t, d in out]
    return out


def main():
    import json
    rep = {}
    try:
        out = routes_entries(rep)
    except SystemExit as x:
        print(json.dumps(rep, indent=1, default=str))
        print(x)
        return 1
    print(json.dumps(rep, indent=1, default=str))
    print('ok: %d route files (dry run, nothing written)' % len(out))
    return 0


if __name__ == '__main__':
    sys.exit(main())
