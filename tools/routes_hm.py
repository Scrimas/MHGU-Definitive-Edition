"""routes_hm.py : a GU-native monster's 4U Heaven's Mount area behaviour (4U stage 5, m05) on the mod's alias of it
(GU map 24, maps/heavens_mount) -> its GU area files (manifest fields 40 area_link, 41 area_eat, 42 map_info,
43 area_select), for the frenzy arcs (tools/frenzy_arc.py HEAVENS_MOUNT). Stygian Zinogre's heavens_mount_plan
(monsters/stygian_zinogre/tools/build_em057_01_arc.py, whose alias_graph is repeated here) for any 4U em; the readers
and writers are monsters/desert_seltas/tools/routes_seltas.py's (formats in its docstring, C).

Per species (C unless marked): areas = the rows of its 4U stage-5 hop table (emd word 14; the reader runs past the
stage's 9 areas into the next data, so rows from 9 up are not areas: they hold no 0 on the diagonal, and word 15's
stay list, where the species has one, is exactly the rows below 9, asserted), hops of 1 = its 4U neighbours; links =
its 4U one-hop neighbours as they are (2026-12-06, user rule: no invented detours; until then a 4U hop the alias
has no exit for was walked over other areas). GU moves a monster over such a hop itself (C): the resident area_link
"direct exit" rows (on the alias module/stage_alias.c's [stage] links = alias_graph, the 4U SIS exits made two-way, the
pairs the alias' point_pos gives exit / entry points for) pick its MAIN move type for a direct hop and its SUB type for
any other (area_act_tbl, gu_move: [normal main, weakened main, normal sub, weakened sub]); a sub type of 0 / 6 takes
off where it stands, 1 / 5 leaves by any flags-4 point and enters by a flags-0x10 one (the alias' one flags-0x34 point
per area, every group), so no exit point is needed (check_moves, asserted per GU species: area_files' gu_em); next
areas = its AI table's stage-5 case (its em_cmd reduced to its em), stay timers = emd
word 17, sleep / eating areas = its class' slot 66 (frenzy_arc HEAVENS_MOUNT). A species GU gives no map-24 records
gets GU Rathalos' map-24 record shapes (DONOR: a GU species of that map, kinds 1 / 2 / 4 as GU Diablos' map-5 shapes
in routes_seltas; every value from the 4U data); area_eat keeps the species' own map-24 record where GU has one, else
takes its own eating row in the donor's record (routes_seltas.area_eat_file). area_patrol stays GU's.
pass_through (an area outside the species' 4U ones, entered only to cross a hop) is no longer used (frenzy_arc
PASS_THROUGH empty since 2026-12-06: Gore Magala's flights into 8 are sub-type take-offs).
"""
import os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths, emc
sys.path.insert(1, paths.GU_PY)
import arcpack
sys.path.insert(0, os.path.join(paths.ROOT, 'monsters', 'desert_seltas', 'tools'))
import routes_seltas as routes

MAP, STAGE, N_AREAS = 24, 5, 9                     # GU map of the alias, 4U stage, 4U areas (camp + 8: C)
STAGE_ARC = os.path.join(paths.DUMP, 'romfs', 'loc', 'data', 'm05.arc')
T_SIS = 0x065375d5
DONOR = ('/nativeNX/arc/enemy/em002_00.arc', 'em002_00', 'GU Rathalos\'')
FILES = {'area_link': routes.area_link_file, 'area_eat': routes.area_eat_file, 'map_info': routes.map_info_file,
         'area_select': routes.area_select_file}


def alias_graph():
    """4U Heaven's Mount exits {area: sorted neighbours} (areas 1..), from the SIS exits of m05.arc (C), made two-way
    as the alias' point_pos gives them exit points"""
    import sis
    if not os.path.exists(STAGE_ARC):
        raise SystemExit('missing 4U stage arc %s' % STAGE_ARC)
    _, ents = arcpack.read(open(STAGE_ARC, 'rb').read())
    E = {p: d for p, t, d in ents if t == T_SIS}
    g = {}
    for a in range(N_AREAS):
        recs = sis.parse(E['stage\\m05d\\m05a%02dd\\m05a%02dd-info' % (a, a)])['sec'][1]
        g[a] = sorted({r[17] for r in recs} - {a})
    # some 4U exits are one-way for hunters (drops, e.g. 4 -> 3): monsters leave by flying / climbing, so the graph is
    # made two-way (S)
    for a in list(g):
        for b in g[a]:
            if a not in g[b]: g[b] = sorted(g[b] + [a])
    return {a: [b for b in ns if b] for a, ns in g.items() if a}


def pass_through(v, areas, adj, exits, route, timers):
    """bridges the 4U hops a -> b the alias has no exit for over area v (not one of the species' 4U areas) where the
    alias has a -> v and v -> b (DEVIATION, the maintainer's choice for Gore Magala, 2026-11-29); in place: v joins
    the areas, takes b's place among a's neighbours and in a's routing by the area it came from (several b merged in
    equal shares), and is left by the area it came from: toward the b's of that area its 4U routing picks (its rules
    merged over the areas it came from), else equally. Stay timers 1 s (G: map_info's smallest; 0 = GU's 432000-frame
    default, 0xc87a8 C). Returns the bridged hops"""
    assert v not in areas, ('pass-through area is one of its 4U areas', v)
    ends = {a: [b for b in adj[a] if b not in exits[a] and v in exits[a] and b in exits[v]] for a in areas}
    ends = {a: bs for a, bs in ends.items() if bs}
    assert ends, ('pass-through area bridges nothing', v)
    route[v] = {}
    for a, bs in ends.items():
        adj[a] = sorted(set(adj[a]) - set(bs) | {v})
        r = route.get(a, {})
        came = [r.pop(b) for b in bs if b in r]
        if came:
            r[v] = [(w / len(came), z) for c in came for w, z in c]
        acc = {}
        for w, z in (x for c in r.values() for x in c):
            if z in bs: acc[z] = acc.get(z, 0) + w
        route[v][a] = sorted((w, z) for z, w in acc.items()) or [(1.0, b) for b in bs]
    adj[v] = sorted(ends)
    areas.append(v)
    areas.sort()
    timers[v] = (60, 60, 60)
    return sorted((a, b) for a, bs in ends.items() for b in bs)


def plan(e4, scripts, sleep, eat, via=()):
    """routes_seltas' map plan of 4U em e4's stage 5 on the alias (scripts: its 4U em_cmd reduced to em e4); via =
    pass-through areas (pass_through)"""
    e = routes.emd_stage('em%03d' % e4, STAGE)
    areas = sorted(a for a in e['dist'] if 0 < a < N_AREAS)
    assert areas, ('no 4U stage-5 data', e4)
    assert not e['stay'] or sorted(e['stay']) == areas, ('stay list differs from the hop rows', e4, e['stay'], areas)
    assert set(sleep) | set(eat) <= set(areas), ('sleep / eat area not one of its areas', e4, sleep, eat, areas)
    adj = {a: [b for b, v in enumerate(e['dist'][a]) if v == 1 and b != a and b in areas] for a in areas}
    exits = alias_graph()
    where, route = routes.routing(scripts, STAGE)
    bridged = {v: pass_through(v, areas, adj, exits, route, e['timers']) for v in via}
    links = {a: list(adj[a]) for a in areas}           # 4U's hops as they are (module docstring)
    assert all(set(routes.hops(links, a)) == set(areas) for a in areas), ('areas not connected', e4, links)
    return [dict(stage=STAGE, map=MAP, areas=areas, adj=adj, links=links,
                 hops={a: routes.hops(links, a) for a in areas}, dist=e['dist'], route=route, timers=e['timers'],
                 where=where, stay=areas, sleep=sleep, eat=eat, bridged=bridged)]


MOVE_FREE = (0, 1, 5, 6)        # GU move types that need no exit point for the next area (module docstring, C)
_MOVE = None


def gu_move(gu_em):
    """(move types [normal main, weakened main, normal sub, weakened sub], point group) of a GU arc name (a port: its
    donor's): area_act_tbl (resident.arc, 137 x 44 B) at its registry index (the (id, index) pair table 0x1597ea4, id
    = variant << 8 | em number), bytes +32..+35 / +36 (C)"""
    global _MOVE
    import struct
    if _MOVE is None:
        from romfs import RomFS
        img = open(paths.GU_MAIN, 'rb').read()
        pairs = dict(struct.unpack_from('<II', img, 0x1597ea4 + 8 * i) for i in range(137))
        _, res = arcpack.read(RomFS(paths.GU_ROMFS).read('/nativeNX/loc/arc/resident.arc'))
        aat = [d for p, t, d in res if p == 'enemy\\area_act_tbl\\enemy']
        assert len(aat) == 1 and len(aat[0]) == 12 + 137 * 44, 'area_act_tbl layout changed'
        _MOVE = (pairs, aat[0])
    pairs, aat = _MOVE
    e = aat[12 + 44 * pairs[int(gu_em[6:8]) << 8 | int(gu_em[2:5])]:][:44]
    return list(e[32:36]), e[36]


def check_moves(gu_em, p):
    """[(a, b)]: its 4U hops without an alias exit, which GU makes with its sub move types (asserted: types that need
    no exit point, MOVE_FREE)"""
    exits = alias_graph()
    far = sorted((a, b) for a in p['areas'] for b in p['adj'][a] if b not in exits.get(a, []))
    if far:
        assert gu_em, ('4U hops without an alias exit %s: area_files needs the GU species (gu_em) to check its move '
                       'types' % far)
        types = gu_move(gu_em)[0]
        assert set(types[2:]) <= set(MOVE_FREE), (gu_em, 'GU sub move types', types[2:], 'need an exit point for', far)
    return far


def area_files(rom, e4, cmd, files, sleep, eat, notes, via=(), gu_em=None):
    """{kind: data}: GU's area files of the species (files = {kind: data}, the four of FILES) with map 24 from 4U em
    e4's stage 5; cmd = its 4U em_cmd (EMC); via = pass-through areas (pass_through); gu_em = the GU species whose
    move types run it (a port: its donor), needed when a 4U hop has no alias exit (check_moves)"""
    lens = open(paths.GU_MAIN, 'rb').read()[emc.LEN_TABLE:emc.LEN_TABLE + emc.LEN_COUNT]
    scripts = [[emc.em_only(s, e4, lens) for s in g] for g in emc.parse(cmd)[1]]
    P = plan(e4, scripts, sleep, eat, via)
    p = P[0]
    far = check_moves(gu_em, p)
    notes.append('Heaven\'s Mount (map %d) from 4U em%03d stage %d: areas %s, 4U links %s (as they are; without an alias '
                 'exit, GU\'s non-direct move by %s\'s sub move types %s: %s), routing %s, sleep %s, eat %s' % (
                     MAP, e4, STAGE, p['areas'], p['links'], gu_em, gu_move(gu_em)[0][2:] if far else '-',
                     far or 'none', p['where'] or 'none (equal shares)', sleep, eat))
    for v, hs in p['bridged'].items():
        notes.append('pass-through area %d (not one of its 4U areas, stay timers 1 s): 4U hops %s go over it; it leaves '
                     'it by the area it came from: %s' % (v, hs, p['route'][v]))
    out = {}
    for kind, fn in FILES.items():
        out[kind] = fn(files[kind], rom, P, notes) if kind == 'map_info' else fn(files[kind], rom, P, notes, DONOR)
    return out
