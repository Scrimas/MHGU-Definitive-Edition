"""routes_native.py : a port's 4U area behaviour on one of GU's own maps (not an alias) -> its GU area files (manifest
fields 40 area_link, 41 area_eat, 42 map_info, 43 area_select), the map's records replaced (2026-12-06, the user's
rule: every area change as in 4U, read from 4U's data and code; the area-move audit's group 2). routes_hm.py for
GU's native maps; the readers and writers are monsters/desert_seltas/tools/routes_seltas.py's (formats in its
docstring, C).

Per map (C unless marked): areas, one-hop links = the 4U stage's hop table (emd word 14) as it is, stay timers =
word 17, next areas = its AI table's stage case (its em_cmd reduced to its em), sleep / eating areas = its class's
vtable slot 66 (the caller's, read in 4U code). GU moves it over a hop with its donor's area_act_tbl move type
[normal main, weakened main, normal sub, weakened sub] (gu_move): MAIN when GU's resident area_link row of the map
calls the hop direct (value 1), else SUB; a ceiling area (the resident record's mCeilingArea) turns 0 / 6 into 1 / 5
(0x8f3a4). The points each type needs on GU's map (point_pos RPP records of the type's point group, +12 flags, +18
variant, +26 other area, +28 group mask), from GU's searches 0xb3640 (exit) and 0xb3e4c (entry):
  0 / 6   take off where it stands; a landing point (flags 0x10) in the next area
  1 / 5   a leave point (flags 4) in the area, a landing point (flags 0x10) in the next one
  2       an exit (flags 2, other = next, variant 0) and an entry (flags 1, other = this area) in the next one
  3 / 4 / 9  an exit (flags 2, other = next, variant 0) and a surface point (flags 0x20) in the next area
A 4U hop GU's map has no such points for (normal or weakened move) cannot be made there: it stays out of the links
(no invented points, no invented way), so GU reaches that area over its other links, and the hop is named in the
notes and in `blocked` for the user to decide (as the Dunes 5 -> 7 of Tigerstripe Zamtrios). Records the species'
file lacks for the map take a donor's record shapes (DONOR: GU Rathian, kinds 1 / 2 / 4 on every map used here;
every value from the 4U data); area_eat keeps the species' own record of the map, else its own eating row in the
donor's shape (routes_seltas.area_eat_file), none where 4U has no eating area. area_patrol stays GU's.
"""
import functools, os, struct, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths, emc, xfs
sys.path.insert(1, paths.GU_PY)
import arcpack
sys.path.insert(0, os.path.join(paths.ROOT, 'monsters', 'desert_seltas', 'tools'))
import routes_seltas as routes
import routes_hm

B = chr(92)
MAPS = {1: 11, 3: 13, 4: 14, 15: 12, 17: 5, 18: 5}   # 4U stage -> GU map (routes_seltas, routes_em068_01, Stygian's
                                                     # notes: the same area numbers, C)
DONOR = ('/nativeNX/arc/enemy/em001_00.arc', 'em001_00', 'GU Rathian\'s')
FILES = {'area_link': routes.area_link_file, 'area_eat': routes.area_eat_file, 'map_info': routes.map_info_file,
         'area_select': routes.area_select_file}
_RES = {}


def _resident(rom, gmap):
    """(direct rows {a: {b: value}}, ceiling mask) of GU's resident area_link record of the map (C: stage_direct /
    stage_ceiling read the same record)"""
    if not _RES:
        _, res = arcpack.read(rom.read('/nativeNX/loc/arc/resident.arc'))
        d = [x for p, t, x in res if p == 'enemy' + B + 'area_link' + B + 'enemy']
        assert len(d) == 1
        for o in routes._arr(xfs.parse(d[0])):
            rows = o['mAreaSelDataArray']['mpArray']
            rows = rows if isinstance(rows, list) else [rows]
            _RES.setdefault(o['mMapNo'], ({r: {c: row['A%02d' % c] for c in range(1, 13)} for r, row in
                                           enumerate(rows)}, o.get('mCeilingArea', 0)))
    return _RES[gmap]


def _points(rom, gmap):
    pts = {p: d for p, t, d in arcpack.read(rom.read('/nativeNX/loc/arc/stage/map_com/m%02d.arc' % gmap))[1]}
    out = {}
    for a in range(16):
        d = pts.get('stage' + B + '_point_pos' + B + 'map%02d' % gmap + B + 'm%02da%02d' % (gmap, a))
        if d is None: continue
        assert d[:4] == b'RPP\0', (gmap, a)
        out[a] = [(struct.unpack_from('<H', d, 12 + 32 * k + 12)[0], struct.unpack_from('<H', d, 12 + 32 * k + 18)[0],
                   d[12 + 32 * k + 26], struct.unpack_from('<I', d, 12 + 32 * k + 28)[0])
                  for k in range(struct.unpack_from('<I', d, 8)[0])]
    return out


def need(t, P, a, b, g):
    """True when GU's map has the points move type t needs for a -> b, point group g (module docstring)"""
    mine = lambda area: [(f, v, o) for f, v, o, m in P.get(area, []) if m >> g & 1]
    if t in (0, 6):
        return any(f & 0x10 for f, v, o in mine(b))
    if t in (1, 5):
        return any(f & 4 for f, v, o in mine(a)) and any(f & 0x10 for f, v, o in mine(b))
    ex = any(f & 2 and o == b and v == 0 for f, v, o in mine(a))
    if t == 2:
        return ex and any(f & 1 and o == a for f, v, o in mine(b))
    if t in (3, 4, 9):
        return ex and any(f & 0x20 for f, v, o in mine(b))
    raise AssertionError('move type %d: its points are not known' % t)


def move_types(rom, gmap, gu_em, a, b, links=None):
    """(normal, weakened) GU move type of a -> b (module docstring); links = a map alias's [stage] links as {area:
    neighbours}: its direct-exit test (module/stage_alias.c stage_direct) instead of GU's resident rows of the host map
    (the alias keeps the host's ceiling mask when its [stage] has no ceiling_areas)"""
    types, _ = routes_hm.gu_move(gu_em)
    rows, ceil = _resident(rom, gmap)
    if links is not None:
        k = 0 if b in links.get(a, ()) else 2
    else:
        k = 0 if rows.get(a, {}).get(b) == 1 else 2
    up = (lambda t: {0: 1, 6: 5}.get(t, t)) if ceil >> a & 1 else (lambda t: t)
    return up(types[k]), up(types[k + 1])


def plan(rom, e4, stage, scripts, sleep, eat, gu_em, notes, links=None, routing=None):
    """routes_seltas' map plan of 4U em e4's stage on its GU map; hops without GU points left out (p['blocked']);
    links: an alias's direct exits (move_types); routing: (where, route) read by the caller (a class switch the
    reader cannot resolve, maps/dunes_night/tools/routes_dunes_night.py), else routes_seltas.routing"""
    gmap = MAPS[stage]
    e = routes.emd_stage('em%03d' % e4, stage)
    areas = sorted(a for a in e['dist'] if a and e['dist'][a][a] == 0)   # rows past the stage's areas are other data
    assert areas, ('no 4U stage data', e4, stage)                       # (no 0 on the diagonal: routes_hm)
    lone = sorted(set(e['stay']) - set(areas))       # a stay area with no hop row and no stay timer: no 4U way in or
    assert not any(a in e['timers'] for a in lone), ('stay list outside the hop rows', e4, stage, e['stay'])
    if lone:                                         # out (4U em107 Dunes 5, C); GU's files use the hop rows only
        notes.append('4U em%03d stage %d: stay area(s) %s without a hop row or a stay timer: not one of its areas here'
                     % (e4, stage, lone))
    assert set(sleep) | set(eat) <= set(areas), ('sleep / eat area not one of its areas', e4, stage, sleep, eat, areas)
    adj = {a: [b for b, v in enumerate(e['dist'][a]) if v == 1 and b != a and b in areas] for a in areas}
    _, g = routes_hm.gu_move(gu_em)
    P = _points(rom, gmap)
    import leave4u
    ar4u = leave4u.records(0, 0, 'em%03d' % e4, stage, [])
    gap = [(a, b) for a in areas for b in adj[a]
           if not all(need(t, P, a, b, g) for t in move_types(rom, gmap, gu_em, a, b, links))]
    own = [h for h in gap if covered(ar4u, h[0], h[1], move_types(rom, gmap, gu_em, *h, links=links))]
    blocked = sorted(set(gap) - set(own))
    links = {a: [b for b in adj[a] if (a, b) not in blocked] for a in areas}
    assert all(set(routes.hops(links, a)) == set(areas) for a in areas), ('areas not connected', e4, stage, links)
    if routing is not None:
        where, route = routing
    else:
        where, route = routes.routing(scripts, stage)
        if not route and stage == 17:
            where, route = routes.routing(scripts, 18)
    return dict(stage=stage, map=gmap, areas=areas, adj=adj, links=links, hops={a: routes.hops(links, a) for a in areas},
                dist=e['dist'], route=route, timers=e['timers'], where=where, stay=sorted(e['stay']), sleep=sleep,
                eat=eat, blocked=blocked, own=sorted(own))


def covered(recs, a, b, types):
    """1 = the port's AR4U entries (tools/leave4u.py records) give hop a -> b every point GU's map lacks, in both
    states (types = GU's (normal, weakened) move type): for every value of a class condition an entry with 4U's entry
    point, and 4U's exit point unless the type needs none once module/area4u.c has turned it (0 / 6 take off, 4 digs
    where it stands, 3 becomes 4 when 4U digs where it stands)"""
    for w, t in enumerate(types):
        rs = [r for r in recs if r[2] == a and r[3] == b and r[4] >> w & 1]
        whole = any(r[7] == leave4u_no_cond() for r in rs) or functools.reduce(lambda x, y: x | y, [r[8] for r in rs], 0) == 0xffffffff
        if not rs or not whole: return 0
        for r in rs:
            if not r[5] & 4: return 0                                   # no 4U entry point
            if not r[5] & 3 and t not in (0, 6, 4, 3): return 0         # no 4U exit, and the type walks to GU's
    return 1


def leave4u_no_cond():
    import leave4u
    return leave4u.NO_COND


def area_files(rom, e4, cmd, files, maps, gu_em, notes, donor=DONOR, scripts=None, links=None, routing=None):
    """{kind: data}: GU's area files of the port (files = {kind: data}, the four of FILES; others are passed through)
    with each map of maps = [(4U stage, sleep areas, eating areas)] from 4U em e4's data; cmd = its 4U em_cmd (EMC),
    or scripts = its scripts already reduced to em e4; gu_em = the GU species whose move types run it (its donor).
    links: a map alias's direct exits (move_types; maps/dunes_night: the night Dunes on GU's map 5); routing: the
    caller's (where, route) for every map of maps (plan).
    Returns (files, blocked hops per map)"""
    if scripts is None:
        lens = open(paths.GU_MAIN, 'rb').read()[emc.LEN_TABLE:emc.LEN_TABLE + emc.LEN_COUNT]
        scripts = [[emc.em_only(s, e4, lens) for s in g] for g in emc.parse(cmd)[1]]
    Ps = [plan(rom, e4, st, scripts, sl, ea, gu_em, notes, links, routing) for st, sl, ea in maps]
    for p in Ps:
        notes.append('GU map %d from 4U em%03d stage %d: areas %s, 4U links %s, move types of %s %s; without GU points '
                     '(left out, the user decides): %s; without GU points but with the 4U exit / entry points '
                     '(module/area4u.c, kept): %s; routing %s, sleep %s, eat %s' % (
                         p['map'], e4, p['stage'], p['areas'], p['adj'], gu_em, routes_hm.gu_move(gu_em),
                         p['blocked'] or 'none', p['own'] or 'none', p['where'] or 'none (equal shares)', p['sleep'],
                         p['eat']))
    out = dict(files)
    for kind, fn in FILES.items():
        P = Ps
        if kind == 'area_eat':          # no eating area in 4U (no hunger move, as uEm007's): no eating record added
            P = [p for p in Ps if p['eat']]
            notes += ['area_eat map %d: none added (4U em%03d stage %d has no eating area)' % (p['map'], e4, p['stage'])
                      for p in Ps if not p['eat']]
        out[kind] = fn(files[kind], rom, P, notes) if kind == 'map_info' else fn(files[kind], rom, P, notes, donor)
    return out, {p['map']: p['blocked'] for p in Ps}
