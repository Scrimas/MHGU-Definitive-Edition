"""routes_heavens_mount.py : Heaven's Mount's own area data of the GU-native monsters of its quests (package.toml
[routes]), as the Sunken Hollow's: each listed GU area file of the monster with its map-24 records rebuilt from its 4U
stage-5 data (tools/routes_hm.py, the frenzy arcs' writer), shipped in map_com m30.arc at alloc.route_path (module/
build.py map_routes hashes the same paths, module/port.c route_c serves them while a quest on the alias runs).

  routes_heavens_mount.py            dry run: build every copy in memory, run every check, print the report (writes
                                     nothing; exit 1 when a check fails)

Called by build_heavens_mount.py build_map_com (routes). Checks (each failure is collected, all are raised together):
  - [stage] links = 4U m05's SIS exits made two-way (routes_hm.alias_graph = build_heavens_mount.area_graph);
    [stage] ceiling_areas = [] and no 4U class lists a stage-5 no-take-off ledge (emd word 16, every class read)
  - [routes] / [behaviour] / [monsters_4u] cover the same monsters; [behaviour] = tools/frenzy_arc.py HEAVENS_MOUNT and
    [monsters_4u] = frenzy_arc SPECIES where they have the species
  - the user's rule of 2026-12-06: no detour for a 4U move: every 4U stage-5 hop (emd word 14 value 1) of a
    [routes] monster is a link as it is (no walk over other areas, no pass-through area); a hop without an alias exit
    is GU's non-direct move, made by the species' sub move type, which must need no exit point (routes_hm.check_moves,
    C: area_act_tbl); LEFT_OUT (now empty) would list a monster whose move types cannot make such a hop
  - every GU-native monster of a built stage-24 quest arc (boss slots: bosses, intruders, tours) is in [routes] or
    LEFT_OUT, and its setEmMain area is one of its 4U areas (skipped with a note where no quest arc is built)
  - per [routes] monster against its 4U data (read again with tools/routes4u.py, the other reader): map_info block 24
    (areas = 4U stay areas, eat / sleep = [behaviour], stay timers = 4U frames / 60); area_link next hops of the normal
    and hunger records toward every area and of the sleep record toward its sleep area = 4U's (routes4u.next_hops on
    4U's word-14 table); area_select: GU's pick (routes4u.select_pick) for every area and every way in (255 = none and
    each neighbour) = 4U's `22` case for it (the ELSE where 4U has no case): its destinations themselves, the area it
    is in as 255 (no move); area_eat: GU's own record or the species' eating row; area_patrol: map 24's records gone;
    every other map's records and blocks as GU's; a kind is in [routes] exactly where its copy differs from GU's file
Deviations the checks expect (listed in the report, notes/README.md "Monster routes (1.3.0)"): Congalala's one
eating mask 2 / 3 / 6 (4U eats from area 1 or 5 only, [behaviour]); a 4U case without a rule for a way in (GU's row
then = routes_seltas' fallback, listed as "4U has no value").
"""
import os, re, struct, sys, tomllib

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)                          # maps/heavens_mount
ROOT = os.path.dirname(os.path.dirname(PKG))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import paths                                         # noqa: E402
sys.path.insert(1, paths.GU_PY)
import alloc, arcpack, emc, routes4u, routes_hm, xfs   # noqa: E402

routes = routes_hm.routes                            # monsters/desert_seltas/tools/routes_seltas.py (the writers)
TOML = tomllib.load(open(os.path.join(PKG, 'package.toml'), 'rb'))
ROUTES = TOML.get('routes', {})
BEHAVIOUR = TOML.get('behaviour', {})
M4U = TOML.get('monsters_4u', {})
MAP, STAGE, FOLDER = routes_hm.MAP, routes_hm.STAGE, TOML['folder']
ROUTE_TYPES = {'area_link': 0x4bf84f6f, 'area_select': 0x15e98d21, 'area_patrol': 0x0947f3c8, 'area_eat': 0x56d892d0,
               'map_info': 0x197e4d7a}
MAP_INFO_HEAD, MAP_INFO_BLOCK = 12, 86               # 'MTD' head, one block per map (routes4u.gu_against_4u, C)
# GU-native monsters of its quests left out of [routes]: a 4U stage-5 hop the alias has no exit point for that their GU
# move types cannot make (they would keep GU's files). Empty: Rathian, Rathalos, Zinogre, Gore Magala and Seregios were
# in it (2026-12-06, morning) until GU's non-direct move was found (routes_hm.check_moves: their sub types 0 / 6 take
# off where they stand, 1 / 5 walk to any flags-4 point; C). GU id -> 4U data class
LEFT_OUT = {}
QUEST_GLOB = ('*', '*', 'romfs', 'nativeNX', 'loc', 'arc', 'quest', 'q*.arc')
T_QD, T_SET = 0x1bbfd18e, 0x2553701d                 # questData, setEmMain (hm quest builders)
CONGALALA_EAT = 'em021_00'                           # the one expected eating-mask deviation ([behaviour] comment)


def _arr(data):
    a = xfs.parse(data)['RouteFindDataResource']['mpArray']
    return a if isinstance(a, list) else [a]


def _rows(rec):
    return routes4u._entries(rec)


def gu_ents(rom, em):
    return {(p, t): d for p, t, d in arcpack.read(rom.read('/nativeNX/arc/enemy/%s.arc' % em))[1]}


def cmd_4u(e4):
    """4U em e4's AI table (em_cmd of dump/romfs/data/emNNN.arc) and its scripts reduced to em e4 (routes_hm)"""
    ents = arcpack.read(open(os.path.join(paths.DUMP, 'romfs', 'data', 'em%03d.arc' % e4), 'rb').read())[1]
    cmd = [d for p, t, d in ents if re.search(r'\\data\\em\d{3}_cmd$', p)]
    assert len(cmd) == 1, (e4, 'em_cmd')
    lens = open(paths.GU_MAIN, 'rb').read()[emc.LEN_TABLE:emc.LEN_TABLE + emc.LEN_COUNT]
    return cmd[0], [[emc.em_only(s, e4, lens) for s in g] for g in emc.parse(cmd[0])[1]]


def hops_4u(cls):
    """(areas, {area: 4U one-hop neighbours}, {area: {area: hops}}) of a 4U data class on stage 5 (routes4u reader)"""
    e = routes4u.emd_stage(cls, STAGE)
    areas = sorted(a for a in e['dist'] if 0 < a < routes_hm.N_AREAS)
    adj = {a: [b for b, v in enumerate(e['dist'][a]) if v == 1 and b != a and b in areas] for a in areas}
    d4 = {a: {b: (v if v >= 0 else 0xff) for b, v in enumerate(e['dist'][a])} for a in areas}
    return areas, adj, d4, e


def unexited(cls, graph):
    """[(a, b)]: the 4U stage-5 hops of a class the alias has no exit for"""
    areas, adj, _, _ = hops_4u(cls)
    return [(a, b) for a in areas for b in adj[a] if b not in graph.get(a, [])]


def check_stage(graph, fails, rep):
    st = TOML['stage']
    sis = routes_hm.alias_graph()
    if graph is not None and graph != sis:
        fails.append('build_heavens_mount.area_graph %s != routes_hm.alias_graph %s' % (graph, sis))
    pairs = sorted({tuple(sorted((a, b))) for a in sis for b in sis[a]})
    if sorted(tuple(sorted(x)) for x in st.get('links', [])) != pairs:
        fails.append('package.toml [stage] links %s != 4U SIS exits made two-way %s' % (st.get('links'), pairs))
    if st.get('ceiling_areas', None) != []:
        fails.append('package.toml [stage] ceiling_areas %s: expected [] (no ceiling area)' % st.get('ceiling_areas'))
    ledges, read = {}, 0
    for f in sorted(os.listdir(os.path.join(paths.DUMP, 'romfs', 'data'))):
        m = re.match(r'(em\d{3})\.arc$', f)
        if not m: continue
        try:
            nt = routes4u.emd_stage(m.group(1), STAGE)['no_takeoff']
        except Exception:                            # a class without an emd the reader takes: no ledge list
            continue
        read += 1
        if nt: ledges[m.group(1)] = nt
    if ledges: fails.append('4U stage-5 no-take-off ledges %s: [stage] ceiling_areas = [] is wrong' % ledges)
    rep['stage'] = dict(links=pairs, ceiling_areas=[], classes_read=read, no_takeoff=ledges or 'none')
    return sis


def check_sources(fails):
    import frenzy_arc
    if set(ROUTES) != set(BEHAVIOUR) or set(ROUTES) != set(M4U):
        fails.append('[routes] %s / [behaviour] %s / [monsters_4u] %s differ' % (sorted(ROUTES), sorted(BEHAVIOUR),
                                                                                 sorted(M4U)))
    for em in ROUTES:
        b = BEHAVIOUR.get(em, {})
        if em in frenzy_arc.HEAVENS_MOUNT and (b.get('sleep'), b.get('eat')) != frenzy_arc.HEAVENS_MOUNT[em]:
            fails.append('%s [behaviour] %s != frenzy_arc HEAVENS_MOUNT %s' % (em, b, frenzy_arc.HEAVENS_MOUNT[em]))
        if em in frenzy_arc.SPECIES and M4U.get(em) != 'em%03d' % frenzy_arc.SPECIES[em]:
            fails.append('%s [monsters_4u] %s != frenzy_arc SPECIES em%03d' % (em, M4U.get(em),
                                                                              frenzy_arc.SPECIES[em]))
    if set(ROUTES) & set(LEFT_OUT): fails.append('in [routes] and LEFT_OUT: %s' % sorted(set(ROUTES) & set(LEFT_OUT)))


def check_quests(fails, rep, areas_of):
    """the built stage-24 quest arcs: every GU-native boss slot is in [routes] or LEFT_OUT, its spawn area one of its
    4U areas (areas_of: GU id -> 4U areas)"""
    import glob
    files = sorted(glob.glob(os.path.join(ROOT, *QUEST_GLOB)))
    seen, spawns = {}, []
    for f in files:
        ents = arcpack.read(open(f, 'rb').read())[1]
        qd = [d for p, t, d in ents if t == T_QD]
        if not qd or qd[0][0x14] != MAP: continue
        qid = struct.unpack_from('<I', qd[0], 12)[0]
        for s in range(5):
            em = struct.unpack_from('<H', qd[0], 0x64 + 13 * s)[0]
            if em: seen.setdefault('em%03d_%02d' % (em & 0xff, em >> 8), set()).add(qid)
        for p, t, d in ents:
            m = re.search(r'b_m%02dem(\d{3})_' % MAP, p)
            if t == T_SET and m:
                spawns.append((qid, 'em%s' % m.group(1), struct.unpack_from('<I', d, 12)[0]))
    if not seen:
        rep['quests'] = 'no stage-24 quest arc built: quest checks skipped'
        return
    for em, qs in sorted(seen.items()):
        if em not in ROUTES and em not in LEFT_OUT:
            fails.append('%s (quests %s) on the map: neither in [routes] nor LEFT_OUT' % (em, sorted(qs)))
    bad = []
    for qid, sp, area in spawns:
        for em in (e for e in ROUTES if e.startswith(sp + '_')):
            if area not in areas_of[em]: bad.append((qid, em, area, areas_of[em]))
    if bad: fails.append('spawn areas outside the 4U areas: %s' % bad)
    rep['quests'] = dict(species={em: sorted(qs) for em, qs in sorted(seen.items())},
                         spawns=sorted(set((sp, a) for _, sp, a in spawns)))


def check_map_info(em, gu, new, p, e, beh, fails, dev):
    o = MAP_INFO_HEAD + MAP_INFO_BLOCK * MAP
    if gu[:o] != new[:o] or gu[o + MAP_INFO_BLOCK:] != new[o + MAP_INFO_BLOCK:]:
        fails.append('%s map_info: another block changed' % em)
    w = struct.unpack_from('<4H', new, o)
    bits = lambda m: [a for a in range(16) if m >> a & 1]
    stay = sorted(e['stay']) or p['areas']
    if bits(w[0]) != stay: fails.append('%s map_info areas %s, 4U %s' % (em, bits(w[0]), stay))
    if (bits(w[1]), bits(w[2]), w[3]) != (sorted(beh['eat']), sorted(beh['sleep']), 0):
        fails.append('%s map_info eat / sleep / prey %s, [behaviour] %s' % (em, w, beh))
    if len(beh['eat']) > 1:
        if em != CONGALALA_EAT: fails.append('%s: several eating areas %s' % (em, beh['eat']))
        dev.append('eating mask %s: 4U eats from area 1 in 3 (or 2) and from area 5 in 6 (or 3), elsewhere never '
                   '(uEm017 0x72d314); GU has one mask' % beh['eat'])
    for a in range(1, routes_hm.N_AREAS):
        g = struct.unpack_from('<3H', new, o + 8 + 6 * a)
        want = tuple(round(x / 60) for x in e['timers'][a]) if a in e['timers'] else (0, 0, 0)
        if g != want: fails.append('%s map_info area %d stay %s s, 4U %s' % (em, a, g, want))
    no_t = [a for a in p['areas'] if a not in e['timers']]
    if no_t: dev.append('4U has no stay timer for areas %s: 0 (GU\'s default)' % no_t)


def check_area_link(em, gu, new, p, d4, beh, fails, dev):
    old = [o for o in _arr(gu) if o['mMapNo'] != MAP]
    if old != [o for o in _arr(new) if o['mMapNo'] != MAP]: fails.append('%s area_link: another map changed' % em)
    kinds = sorted(o['mKind'] for o in _arr(new) if o['mMapNo'] == MAP)
    for bit, name in ((1, 'normal'), (2, 'hunger')):
        g = routes4u.link_hops(new, MAP, bit)
        if not g: fails.append('%s area_link: no %s record' % (em, name)); continue
        for a in p['areas']:
            for z in p['areas']:
                u = routes4u.next_hops(d4, a, z)
                if a != z and not u and z in routes.hops(p['links'], a):
                    dev.append('%s %d -> %d: 4U word-14 table gives no step (its row %d says %s hops, its '
                               'neighbours none), GU walks its 4U links: %s' % (
                                   name, a, z, a, d4[a].get(z), sorted(routes4u.next_hops(g, a, z))))
                elif a != z and routes4u.next_hops(g, a, z) != u:
                    fails.append('%s area_link %s %d -> %d: GU %s, 4U %s' % (
                        em, name, a, z, sorted(routes4u.next_hops(g, a, z)), sorted(routes4u.next_hops(d4, a, z))))
    g = routes4u.link_hops(new, MAP, 4)
    s = beh['sleep'][0]
    for a in p['areas']:
        if a == s: continue
        gn, un = routes4u.next_hops(g, a, s), routes4u.next_hops(d4, a, s)
        if gn and not un:
            dev.append('sleep %d -> %d: 4U word-14 table gives no step, GU walks its 4U links: %s' % (a, s, sorted(gn)))
        elif not gn or not gn <= un:
            fails.append('%s area_link sleep %d -> %d: GU %s, 4U %s' % (em, a, s, sorted(gn), sorted(un)))
        elif gn != un:
            dev.append('sleep way %d -> %d: GU\'s one-way form takes %s of 4U\'s equal %s' % (a, s, sorted(gn),
                                                                                             sorted(un)))
    return kinds


def check_area_select(em, gu, new, p, d4, route, fails, dev):
    old = [o for o in _arr(gu) if o['mMapNo'] != MAP]
    if old != [o for o in _arr(new) if o['mMapNo'] != MAP]: fails.append('%s area_select: another map changed' % em)
    sel = {o['mAreaNo']: _rows(o) for o in _arr(new) if o['mMapNo'] == MAP}
    if sorted(sel) != p['areas']: fails.append('%s area_select areas %s, 4U %s' % (em, sorted(sel), p['areas']))
    picks = {}
    for a in p['areas']:
        r = route.get(a, {})
        for prev in [0xff] + p['adj'][a]:
            key = prev if prev in r else None        # 4U's `22` case for the way in, else its ELSE
            cases = r.get(key)
            got = dict(routes4u.select_pick(sel.get(a, []), prev))
            picks['%d<-%d' % (a, prev)] = got
            if cases is None:
                dev.append('area %d entered from %s: 4U has no value (no case, no ELSE): GU row %s' % (
                    a, 'none' if prev == 0xff else prev, got))
                continue
            acc = {}
            for w, z in cases:                       # Next = 4U's destination itself (since 2026-12-06: GU walks
                z = 0xff if z == a else z            # the areas on the way); its own area = no move (Next 255,
                acc[z] = acc.get(z, 0) + w           # routes4u.select_4u)
            tot = sum(acc.values()) or 1
            want = {z: 100 * w / tot for z, w in acc.items()}
            if set(got) != set(want) or any(abs(got[z] - want[z]) > 1 for z in want):
                fails.append('%s area_select %d from %s: GU %s, 4U %s (case %s)' % (
                    em, a, 'none' if prev == 0xff else prev, got, {z: round(v) for z, v in want.items()},
                    'ELSE' if key is None else key))
    return picks


def check_area_eat(em, gu, new, listed, fails):
    old = [o for o in _arr(gu) if o['mMapNo'] != MAP]
    if old != [o for o in _arr(new) if o['mMapNo'] != MAP]: fails.append('%s area_eat: another map changed' % em)
    mine = [o for o in _arr(new) if o['mMapNo'] == MAP]
    if listed:
        own = [r for o in old for r in _rows(o) if r['Status'] == 2]
        if len(mine) != 1 or _rows(mine[0]) != own[:1]:
            fails.append('%s area_eat: map 24 is not the species\' eating row' % em)
        return 'eating row of its own (Status 2) in GU Rathalos\' record shape'
    return 'GU\'s own map-24 record'


def area_patrol(em, data):
    """GU's area_patrol file of em without its map-24 records (GU patrol points on Ruined Pinnacle ground; the Sunken
    Hollow's rule) -> (data, records removed)"""
    root = xfs.parse(data)
    arr = root['RouteFindDataResource']['mpArray']
    arr = arr if isinstance(arr, list) else [arr]
    keep = [o for o in arr if o['mMapNo'] != MAP]
    root['RouteFindDataResource']['mpArray'] = keep
    out = xfs.build(data, root)
    assert xfs.build(out, xfs.parse(out)) == out, (em, 'area_patrol round trip')
    return out, len(arr) - len(keep)


def build_one(rom, em, graph, fails, rep):
    """{kind: new data} of one [routes] monster (all five kinds) with the checks"""
    cls = M4U[em]
    e4 = int(cls[2:])
    beh = BEHAVIOUR[em]
    ents = gu_ents(rom, em)
    files = {k: ents[('enemy\\%s\\%s' % (k, em), ROUTE_TYPES[k])] for k in ROUTE_TYPES}
    for k, d in files.items():
        if k != 'map_info' and xfs.build(d, xfs.parse(d)) != d: fails.append('%s %s: XFS round trip' % (em, k))
    cmd, scripts = cmd_4u(e4)
    P = routes_hm.plan(e4, scripts, beh['sleep'], beh['eat'])
    try:
        far = routes_hm.check_moves(em, P[0])
    except AssertionError as x:
        fails.append('%s (4U %s): %s: move it to LEFT_OUT' % (em, cls, x))
        return {}
    p = P[0]
    areas, adj, d4, e = hops_4u(cls)
    if (p['areas'], p['adj']) != (areas, adj):
        fails.append('%s: the two 4U readers differ (routes_seltas %s %s, routes4u %s %s)' % (em, p['areas'], p['adj'],
                                                                                           areas, adj))
    assert p['links'] == p['adj'] and not p['bridged'], (em, 'walk-over in the plan')
    notes = []
    new = routes_hm.area_files(rom, e4, cmd, {k: files[k] for k in routes_hm.FILES}, beh['sleep'], beh['eat'], notes,
                               gu_em=em)
    new['area_patrol'], n_patrol = area_patrol(em, files['area_patrol'])
    dev = []
    _, route = routes.routing(scripts, STAGE)
    w4, r4 = routes4u.routing(cls, STAGE)
    if r4 != route:
        dev.append('4U routing read without the em reduction (%s) differs: the reduced one is checked' % w4)
    check_map_info(em, files['map_info'], new['map_info'], p, e, beh, fails, dev)
    kinds = check_area_link(em, files['area_link'], new['area_link'], p, d4, beh, fails, dev)
    picks = check_area_select(em, files['area_select'], new['area_select'], p, d4, route, fails, dev)
    eat = check_area_eat(em, files['area_eat'], new['area_eat'], 'area_eat' in ROUTES[em], fails)
    changed = sorted(k for k in ROUTE_TYPES if new[k] != files[k])
    if changed != sorted(ROUTES[em]):
        fails.append('%s: [routes] %s, files that differ from GU\'s %s' % (em, sorted(ROUTES[em]), changed))
    if 'area_patrol' in ROUTES[em] and not n_patrol: fails.append('%s area_patrol: no map-24 record' % em)
    rep.setdefault('monsters', {})[em] = dict(
        monster_4u=cls, areas=p['areas'], links=p['links'], non_direct=far, gu_move=routes_hm.gu_move(em),
        routing=p['where'], sleep=beh['sleep'], eat=beh['eat'],
        timers_s={a: tuple(round(x / 60) for x in t) for a, t in sorted(e['timers'].items())},
        area_link_kinds=kinds, area_eat=eat, area_patrol_removed=n_patrol, picks=picks, deviations=dev,
        notes=notes, kinds=sorted(ROUTES[em]))
    return new


def routes_entries(graph, rep):
    """[(path, type, data)] for map_com m30.arc: [routes], each listed kind of each monster at alloc.route_path;
    every check above (raises with all failures)"""
    from romfs import RomFS
    fails, out = [], []
    rom = RomFS(paths.GU_ROMFS)
    sis = check_stage(graph, fails, rep)
    check_sources(fails)
    left = {}
    for em, cls in sorted(LEFT_OUT.items()):
        ne = unexited(cls, sis)
        if not ne: fails.append('%s (4U %s) is LEFT_OUT but every 4U hop has an exit: build it' % (em, cls))
        left[em] = dict(monster_4u=cls, hops_without_exit=ne)
    rep['left_out'] = left
    areas_of = {em: hops_4u(M4U[em])[0] for em in ROUTES}
    check_quests(fails, rep, areas_of)
    for em in sorted(ROUTES):
        new = build_one(rom, em, sis, fails, rep)
        for kind in ROUTES[em]:
            if kind in new: out.append((alloc.route_path(em, kind, FOLDER), ROUTE_TYPES[kind], new[kind]))
    if fails:
        raise SystemExit('routes_heavens_mount: %d check(s) failed:\n  %s' % (len(fails), '\n  '.join(fails)))
    rep['route_files'] = [p for p, t, d in out]
    return out


def main():
    import json
    rep = {}
    try:
        out = routes_entries(None, rep)
    except SystemExit as x:
        print(json.dumps(rep, indent=1, default=str))
        print(x)
        return 1
    print(json.dumps(rep, indent=1, default=str))
    print('ok: %d route files (dry run, nothing written)' % len(out))
    return 0


if __name__ == '__main__':
    sys.exit(main())
