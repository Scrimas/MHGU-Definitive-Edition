"""leave4u.py : where a monster leaves an area and where it appears in the next one, as 4U's AI table and emd data
give it (2026-12-06, the area-move audit's group 4; the user's rule: every area change as in 4U, read from 4U's data
and code). The core (module/area4u.c) puts these points in place of GU's exit / entry points; the data travels in the
packages' data files (section AR4U, write_section / section()).

4U's side (C for the reads, S for the roles; notes in the shared audit notes "area-move-4u-vs-gu.md"):
  * The leave starts in g0 s0: op 0x3f (an area move is wanted) true -> its `20 n` selector (start); op 0x61 (a move
    runs) true -> its `14 n` script (run). Both are run symbolically here for the hop (stage, area, next area and
    move reason known; every other condition branches, each branch kept): run_traces().
  * `01 00 05 08 n` sets the walk target to the class's own point n of the area (emd word 18, routes4u.emd_points):
    the monster walks there first ('point').
  * `06 n 00` (0x9459c4) sets W+0xb58 = route n of the area (emd word 19, emd_routes; n = 255: the route whose head
    is the next area). The walk starts at the first step in list order the monster can see (0x92ef9c) and counts
    down to step 0 (0x954058 / 0x9541dc); within step 0's radius (or after 10 passes of the walk action per step,
    0x954090) it moves the monster on (0x927958 -> 0x930264 / 0x927730): head = an area -> 0x936894 puts it at own
    point (w8 & 0xff) of the next area ('route': exit = step 0, entry = that point). Head 252 / 254 / 250 = a walk
    inside the area, not tied to the hop: left to GU here.
  * No such target: 4U's walk-over (the plane half way between the areas' centres) or the class's own leave from
    where the monster stands: GU's own way stays.
A hop-state (hop a -> b, normal or weakened) is taken only when EVERY trace of it ends in the same target
(one_target); hop-states with two or more possible targets, or a target in some traces and none in others, depend on
a condition or chance that is read per class before they are added (alternatives()).

Section AR4U: u32 n, n x {u16 em_id, u8 where (GU stage number of a native map, or the alias's folder,
port_stages[].folder), u8 from, u8 to, u8 state (bit 0 normal, bit 1 weakened, bits 2 / 3 the same for a move that
passes the area (run_traces transit), STATE_HUNGER 0x10 a direct hunger move), u8 flags (1 own point / 2 route exit,
4 entry point, FLAG_WALKOVER 8: 4U crosses by its walk-over), u8 steps (the route's step count, for the log), u8 cond
(NO_COND or the class condition), u8 way (WAY_*), u16 arrival yaw (NO_YAW = none), u32 cond mask, f32 exit[3],
f32 entry[3]} = 40 B (ENTRY). Ways: 0 GU's, 1 dig where it stands, 2 dig at the exit, 3 walk to the exit then fly
over 4U's plane, 4 leap from the exit, 5 leave where it stands (no walk; with FLAG_WALKOVER: fly / leap off over 4U's
plane to the fly-in point), 6 instant area change (no action, no walk).
"""
import os, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import paths, emc, emdata4u, routes4u

TAG, KIND_POINT, KIND_ROUTE, FLAG_ENTRY, NO_COND = 'AR4U', 1, 2, 4, 0xff
ENTRY = struct.Struct('<HBBBBBBBBHI3f3f')      # byte 9 = way (dig_way, 2026-12-08); u16 at 10 = arrival yaw (2026-12-08)
# Arrival yaw (AR4U bytes 10..11, C unless marked): 4U's route end 0x930264 (head not 250 / 252 / 254, stage not 13)
# puts the monster on the entry own point (0x936894, route w8) and stores the route's u16 +10 (w10) raw to W+0x1ac
# (0x9302c4..0x9302cc); 0x918a30 (the area change) does not write W+0x1ac. W+0x1ac is a u16 binary angle (65536 = one
# turn): read with uxth into the sin / cos helper 0x568bf0 (0x91931c..0x919328) and compared with uxth(atan2 + 0x8000)
# (0x9186ec..0x91870c). Its sense = GU's rec+0x54 (atan2(dx, dz) * 32768 / pi, build_heavens_mount's face): S, the
# non-zero w10 of the ports' cross-area routes point toward the next area's origin from the entry point in that sense
# (62 of 86 within 33 degrees). w10 = 0 (175 of 261 such routes) is stored as it is (4U faces angle 0 there). An entry
# whose point is not a route end (fly-in, Desert Seltas' arrival own point 0, warp) has none: NO_YAW.
NO_YAW = 0xffff
assert ENTRY.size == 40
KNOWN = {0x2a: 'stage', 0x07: 'area', 0x49: 'next', 0x40: 'reason', 0x0c: 'posture'}   # switches known for a hop
POSTURES = (0, 4)      # op 0x0c = the monster's state (GU rec+0x1ba, 4U W+0x1c8: the same handler, C): 0 on the
                       # ground, 4 burrowed (Monoblos' notes); a move started in another state keeps GU's own way
MAX_TRACES = 6000
START = (0, 0)         # g0 s0, the script 4U's think starts each pass in (0x94f858): `61 IF` (a move runs) -> its `14 n`
                       # run script, ELSE `3f IF` (a move is wanted) -> its `20 n` start selector, in every class read
                       # (C; the shared notes "area-move-4u-decisions.md" 1c); both phases run from here, so a selector
                       # nested under a class condition (the Rath class's `6f 0c`: s25 when it is 1, s24 else; Emerald's
                       # under `6a`, Desert Seltas' under `6f 0a`) is reached as 4U reaches it (until 2026-12-06 the
                       # first `20 n` / `14 n` found was taken: s25 for the Rath class, none for those two)
# Class conditions that are a constant of the species (C): op 0x6f k 9 of the Rath class = 4U 0x6ec290: 0 for em id
# W+0x1c0 1 / 3 / 5 (Rathian, Pink, Gold), else 1; GU's slot 133 case 9 (0xcf4950) the same by its em id byte
# this+0xb5f4 == 1. Taken as the case here, so a hop-state that depends on it and on another condition (k 12) can still
# be split by that other one.
CLASS_CONST = {'em001': {'6f:09': 0, '6f:0d': 0}, 'em003': {'6f:09': 0, '6f:0d': 0}, 'em002': {'6f:09': 1, '6f:0d': 0},
               'em004': {'6f:09': 1, '6f:0d': 0}}
# op 0x6f k 13 of the same handler (4U 0x6ec00c's jump table -> 0x6ec2f0, C): 1 only while the global word at
# [0x6ec330] + 0xad50 is 821 (the slot-66 code 0x6ec5c0 tests the same word; S: the running 4U quest's number), else
# 0. It appears only under these classes' stage-18 cases (the night Dunes, C: every script read), where it picks the
# night routing: 0 for every quest the mod ports (2026-12-08, maps/dunes_night)
# op 0x35 IF (4U 0x9517ec): true when the HP ratio is at or below the class's weakened threshold (0x90f9a0, the table
# and compare of the weakened move 0x93e0ac, C); GU's op 0x35 (0x84a70 -> 0x87898) asks 0x817a4(enemy): rec+880 /
# rec+884 <= 0xbeecc() (C). In a weakened move (reason 1) it is true (C: the same threshold started it). A hop-state that
# depends on it carries COND_HP: module/area4u.c asks GU's 0x817a4 when the move starts (2026-12-06; before: GU's way)
COND_HP = 0xf5
# ops 0x51 / 0x18 (2026-12-07, Red Khezu / Khezu in Sunken Hollow area 8, C): 4U's op 0x51 (op table 0x9504b4 + 4 * op
# - 0x4a -> 0x952460) is a switch on W+0x5f5, the floor id of the ground it stands on (kind 81); GU keeps that id at
# enemy+0x1065 (its op 0x51, 0x833a4; module/stage_alias.c EN_FLOOR); COND_FLOOR: mask bit v = floor id v. 4U's
# op 0x18 (0x950688) `18 00 p` is a switch, kind 7 (0x92b50c -> 0x92b744), on the distance in the ground plane (y
# term 0.0, 0x92b85c) from the monster (W+408 / +416) to its own point p of the area it is in ((W+0x14c << 8) | p,
# 0x936894); CASE v holds when that distance is at most 100 * v (0x92bbf8 scales the case by 100, 0x92bd14: the case
# fails only while 100 * v < the distance). COND_NEAR: that test against the entry's own exit point (asserted: the
# target the CASE leads to is own point p itself), mask = v. Both answered by module/area4u.c from GU's own enemy
# fields; an entry list split by them is ordered floor, near, none (find() takes the first that holds).
COND_FLOOR, COND_NEAR = 0xf3, 0xf4
# Classes that dive BEFORE their walk (2026-12-07, Tigerstripe's user test: quest 11493, 6-7 minutes running into a
# wall on the Dunes' 10 -> 7): 4U em092's leave from areas 4 and 10 runs ACT 1/51 (its dive, `00 01 33`) and only
# then `06 n 00`, so it travels that route under the sand (C: every start / run trace of those hops, 1/51 before the
# route; area 7's leave runs the route first, then 1/51 = walk then dive). GU's type 3 walks to the target ON the
# ground before its dive, and a point 4U reaches under the sand can lie behind a wall up there. A hop-state whose last
# target follows such a dive keeps 4U's entry point only, no walk: module/area4u.c then turns the walk-and-dive type 3
# into the dive in place (4), as 4U starts it. Deviation (S): the swim under the sand to the route's end is not shown
# (GU's dive in place leaves at once).
DIVE_FIRST = {'em092': {(1, 51)}}
# 4U's way (2026-12-08, the night Dunes' proof: side-session notes dunes-night-way-diggers.md / -walkers.md, C unless
# marked): a route step's byte +8 is the group-2 script (op 06 0x9411a8 -> 0x93d584(this, 2, n)) the class runs on the
# way TO that step (from the step before it, or from where it stands at the start step); for these classes the scripts
# below dig in, then travel burrowed to the step and on (step 0, route end 0x930264 -> entry own point 0x936894):
#   Diablos class em099 / em100 / em101 / em119: s1 (turn, ONE walk 2/24, g1 s11 dig in 6/0 / 6/20, burrowed 6/18 +
#     6/42), s0 (g1 s42: dig in 6/21 / 6/22 if still on the surface, 6/18 6/42), normal and weakened;
#   Cephadrome em105: s0 = s1 (weakened 2/6 2/7 first, then the leap 5/44 into the sand, swim 5/26 + 5/43);
#   Seltas Queen em026 / Desert Seltas Queen em095: s0 (walk 2/0, 1/26, dig in 6/0, 6/1, 6/2); weakened also s1
#     (2/24 2/28 1/26 dig in 6/0; normal s1 = a surface walk only);
#   Daimyo Hermitaur em107: s1 (2/46 turn, dig in 6/0, 6/1, burrowed 6/4 to the step); s0 / s2 / s3 walk.
#   Gravios class em041 / em115 (2026-12-08, audit-ways-other-maps.md 2.9, its 4U st15 sub hops): s0 (on the ground
#     6/0, then 6/2 `5d` 6/3 burrowed to the step; s1 = the surface walk 2/3 2/14). S: that 6/0 digs (no posture
#     write read; the script's burrowed branch and GU's same-id dig kind say so).
# Not digging (C): the Queen's s2 / s4 (burrowed: surface 6/3; else a surface walk) and s3 (surface, walk).
# dig_way: the highest step whose script digs; it digs after reaching the step above it (WAY_DIG_AT: that step's own
# point is the exit), or where it stands when that is the route's first step (WAY_DIG_START). S: a route started at a
# lower step (the visibility start 0x92ef9c) digs at its start in 4U, ours walks to the dig step.
WAY_GU, WAY_DIG_START, WAY_DIG_AT = 0, 1, 2
WAY_FLY_IN = 3             # module/area4u.c: 4U's walk-over fly-in (tools/flyin4u.py): entry = its fly-in own point
WAY_JUMP_AT = 4            # module/area4u.c: leaps (GU's take-off) from the step its route's jump script starts at
# Jumps (2026-12-08, audit-ways-heavens-mount.md, C): the Zinogre class em048 / em049 / em114 (uEm048) g2 s3 = turn
# 2/33, then the jump 3/7 (0x8421cc: motion 40, 41 with forward offset and up speed; no walk-over, W+0x1f0 untouched)
# toward the step; the route end then puts it at the entry own point. 4U jumps from the step above it (C).
JUMP_STEP_SCRIPTS = {'em048': {3}, 'em049': {3}, 'em114': {3}}
JUMP_TYPES = (1, 5, 0, 6)  # GU move types with take-off kind scripts
_DIABLOS = ({0, 1}, {0, 1})
DIG_STEP_SCRIPTS = {'em099': _DIABLOS, 'em100': _DIABLOS, 'em101': _DIABLOS, 'em119': _DIABLOS,
                    'em105': ({0, 1}, {0, 1}), 'em026': ({0}, {0, 1}), 'em095': ({0}, {0, 1}), 'em107': ({1}, {1}),
                    'em041': ({0}, {0}), 'em115': ({0}, {0})}
DIG_TYPES = (3, 4, 9)      # GU move types with dig kind scripts (a species whose area_act_tbl types have none: GU's)
# Desert Seltas em094 (2026-12-08, side-session recipe desert-seltas-dig-recipe.md, C): every route of his on stages
# 1 / 2 / 17 / 18 is an in-area walk (head 252), then g1 s34 digs in, `05 ff` changes the area, and the arrival script
# g20 s0 (event bit 16 of 0x918a30) runs `01 00 05 08 00` (target = his own point 0 of the new area), 6/2 under
# ground there and 6/1 out. So each of his hop-states enters at own point 0 of the next area (FLAG_ENTRY); his walk
# exit stays the in-area route's step 0 (target()). His dig itself is his own area-move record (section AATO, core
# module/area_kinds.c, monsters/desert_seltas/tools/build_seltas_arc.py area_kinds), not dig_way.
ENTRY_OWN_POINT_0 = {'em094'}


def dig_way(em, r, weak):
    """(way, own point of the step it digs / jumps after or None) of route r for 4U em (normal / weakened)"""
    jump = [i for i, g in enumerate(r['g2']) if g in JUMP_STEP_SCRIPTS.get(em, ())]
    if jump and r['head'] < 250:
        k = max(jump)
        assert k < len(r['g2']) - 1, (em, r, 'a jump script at the first step')
        return (WAY_JUMP_AT, r['steps'][k + 1][0])
    dig = DIG_STEP_SCRIPTS.get(em, ((), ()))[weak]
    ks = [i for i, g in enumerate(r['g2']) if g in dig]
    if not ks or r['head'] >= 250: return (WAY_GU, None)
    k = max(ks)
    return (WAY_DIG_START, None) if k == len(r['g2']) - 1 else (WAY_DIG_AT, r['steps'][k + 1][0])
_G = {}


def _groups(em):
    if em not in _G:
        _G[em] = [[routes4u.tree(routes4u.tokens(s)) for s in g] for g in emc.parse(routes4u.emc_of(em))[1]]
    return _G[em]


class _Runner:
    """symbolic run of em's scripts: known switches take their case, other conditions branch (the same condition
    takes the same branch within one trace), calls (0x14 g1 script, 0x20 g0 selector) are followed"""
    def __init__(self, em, ctx):
        self.G, self.ctx, self.out, self.const = _groups(em), ctx, [], CLASS_CONST.get(em, {})
        self.dives = DIVE_FIRST.get(em, set())
        self.b05 = set()          # ids of `05 00` blocks' bodies (flyin4u: an action inside one runs after `05 00`)

    def run(self, start):
        self._exec([(self.G[start[0]][start[1]], 0)], {}, (), frozenset(), 0)
        assert self.out, 'no trace passes the move gate'
        return self.out

    def _exec(self, stack, assign, trace, seen, n):
        if len(self.out) >= MAX_TRACES: raise AssertionError('more than %d traces' % MAX_TRACES)
        while stack:
            items, i = stack[-1]
            if i >= len(items):
                stack = stack[:-1]
                continue
            stack = stack[:-1] + [(items, i + 1)]
            it = items[i]
            n += 1
            assert n <= 4000, 'trace loops'
            if it[0] == 'BLOCK':
                op, cond, cs = it[1], it[2], it[3]
                switch = any(l.startswith('CASE') for l, _ in cs)
                key = '%02x%s' % (op, (':' + cond.hex()) if cond else '')
                if (op in KNOWN or key in self.const) and switch:
                    v = self.const[key] if key in self.const else self.ctx[KNOWN[op]]
                    body = next((s for l, s in cs if l == 'CASE %d' % v), None)
                    stack = stack + [(body if body is not None else next((s for l, s in cs if l == 'ELSE'), []), 0)]
                    continue
                if op == 0x35 and not switch and self.ctx['reason'] == 1:     # weakened: HP is low (COND_HP, C)
                    trace += (('?', '35', 'IF'),)
                    stack = stack + [(cs[0][1], 0)]
                    continue
                if op in (0x3f, 0x61, 0x54) and not switch:
                    t = (op == 0x3f and self.ctx['phase'] == 'start') or (op == 0x61 and self.ctx['phase'] == 'run')
                    if t: trace += (('gate', op),)
                    stack = stack + [(cs[0][1] if t else next((s for l, s in cs if l == 'ELSE'), []), 0)]
                    continue
                if op == 0x05: self.b05.update(id(s) for l, s in cs if l == 'IF')
                alts = [(l, s) for l, s in cs if not (l == 'IF' and switch and not s)]
                if switch and not any(l == 'ELSE' for l, _ in alts): alts.append(('none', []))
                if not switch and not any(l == 'ELSE' for l, _ in alts): alts.append(('ELSE', []))
                vals = {int(l.split()[1]) for l, _ in cs if l.startswith('CASE')}
                st = assign.get(key)
                if st is not None:
                    if not switch:
                        alts = [x for x in alts if x[0] == st[1]]
                    elif st[0] == 'eq':
                        alts = [x for x in alts if x[0] == 'CASE %d' % st[1]] or \
                               [x for x in alts if x[0] in ('ELSE', 'none')]
                    else:
                        alts = [x for x in alts if not (x[0].startswith('CASE') and int(x[0].split()[1]) in st[1])]
                for l, s in alts:
                    a2 = dict(assign)
                    if not switch: a2[key] = ('if', l)
                    elif l.startswith('CASE'): a2[key] = ('eq', int(l.split()[1]))
                    else: a2[key] = ('ne', (st[1] if st and st[0] == 'ne' else set()) | vals)
                    ne = (('?ne', key, frozenset(vals)),) if switch and not l.startswith('CASE') else ()
                    self._exec(stack + [(s, 0)], a2, trace + (('?', key, l),) + ne, seen, n)
                return
            op, a = it
            if op == 0xff:
                continue
            if op == 0x14:
                if ('g1', a[0]) in seen: continue
                seen = seen | {('g1', a[0])}
                stack = stack + [(self.G[1][a[0]], 0)]
                continue
            if op == 0x20:
                if ('g0', a[0]) in seen:
                    self._done(trace); return
                self._exec([(self.G[0][a[0]], 0)], assign, trace, seen | {('g0', a[0])}, n)
                return
            if op == 0x01 and a[:3] == bytes([0, 5, 8]): trace += (('point', a[3]),)
            elif op == 0x06: trace += (('route', a[0]),)
            elif op == 0x03: trace += (('dest', a[0], a[1] if len(a) > 1 else None),)
            elif op == 0x00:
                if tuple(a[:2]) in self.dives: trace += (('dive',),)
                trace += (('act', a[0], a[1], any(id(x) in self.b05 for x, _ in stack)),)   # flyin4u (in a `05` body)
        self._done(trace)

    def _done(self, trace):
        # a trace that never passed its phase's gate (`3f IF` start / `61 IF` run) starts or runs no area move in 4U
        # (another state of the class: em122's `6f 00 CASE 1 -> 20 17`, em095's `6f 0f CASE 2 -> 14 2e`): left out
        if any(e[0] == 'gate' for e in trace): self.out.append(trace)


def run_traces(em, stage, a, b, weak, posture=0, conds=False, transit=False, reason=None, acts=False):
    """every target sequence of the hop: a start trace followed by a run trace (the run goes on from the target the
    start set; a condition both test may take different branches here, which can only add alternatives), each as the
    tuple of its target events ((kind, n), ...), with conds also its conditions ('?', key, label); transit = a move
    that began in another area and passes area a: 4U runs only the run script there (C: g0 s0's `61 IF` is true while
    W+0x1ee is set, and the area change 0x918a30 keeps the move when its destination W+0x202 lies further on,
    0x918c60), so the start phase gives no target; reason: the move reason W+0x1f3 (default 1 weakened / 0); acts:
    also its actions ('act', cat, num, inside a `05 00` body) (tools/flyin4u.py)"""
    keep = ('point', 'route', '?', '?ne', 'dive') if conds else ('point', 'route')
    if acts: keep += ('act',)
    ph = {'start': {()}} if transit else {}
    for phase in ('run',) if transit else ('start', 'run'):
        ctx = dict(stage=stage, area=a, next=b, reason=(1 if weak else 0) if reason is None else reason, phase=phase,
                   posture=posture)
        ph[phase] = {tuple(e for e in t if e[0] in keep) for t in _Runner(em, ctx).run(START)}
    return [s + r for s in ph['start'] for r in ph['run']]


def emd_routes(em, stage):
    """{area: [route]} of 4U em on stage: emd word 19 (C: word 19 -> pointer list, [0] -> {u8 stage, pad, u32} list ->
    per area 8 B {u8 area, s8 count, u16, u32 routes} -> 12-B routes {u8 head, 3 B, u32 steps, u16 w8, u16 w10} ->
    12-B steps {u16 own point, u16, f32 radius, u32} closed by 0xffff); route = dict(head, entry, steps=[(point,
    radius)])"""
    d = emdata4u.load_4u(em)['emd']
    w = struct.unpack_from('<I', d, 4 * 19)[0]
    lst = struct.unpack_from('<I', d, w)[0] if w else 0
    st = {}
    while lst and d[lst] != 0xff:
        st[d[lst]] = struct.unpack_from('<I', d, lst + 4)[0]
        lst += 8
    out, p = {}, st.get(stage)
    while p and d[p] != 0xff:
        area, cnt, _, rp = struct.unpack_from('<BbHI', d, p)
        rs = []
        for i in range(cnt):
            head, sp = d[rp + 12 * i], struct.unpack_from('<I', d, rp + 12 * i + 4)[0]
            w8, w10 = struct.unpack_from('<HH', d, rp + 12 * i + 8)
            steps, g2 = [], []
            while struct.unpack_from('<H', d, sp)[0] != 0xffff:
                pt, _, rad = struct.unpack_from('<HHf', d, sp)
                steps.append((pt, rad))
                g2.append(d[sp + 8])        # the step's group-2 script (dig_way)
                sp += 12
            rs.append(dict(head=head, next=w8 >> 8, entry=w8 & 0xff, yaw=w10, steps=steps, g2=g2))
        out[area] = rs
        p += 8
    return out


def own_points(em, stage):
    """{area: [(x, y, z)]}: 4U em's own points on stage (emd word 18, routes4u.emd_points' layout); point n = position
    n of the list, as 0x689f7c reads it (the position only, C); the extras' index is not asserted here (the Seltas
    Queen's stage-17 area 10 numbers them otherwise)"""
    d = emdata4u.load_4u(em)['emd']
    out, p = {}, routes4u._stage_list(d, 18).get(stage)
    while p and d[p] != 0xff:
        a, n, pad, pts, n2, _ = struct.unpack_from('<BBHIII', d, p)
        assert pad == 0 and n == n2, (em, stage, a, 'emd word 18 entry')
        out[a] = [struct.unpack_from('<3f', d, pts + 12 * i) for i in range(n)]
        p += 16
    return out


def hops(em, stage):
    """4U em's one-hop links on stage (emd word 14 value 1; rows without a 0 on the diagonal are other data)"""
    dist = routes4u.emd_stage(em, stage)['dist']
    areas = [a for a in dist if a and dist[a][a] == 0]
    return [(a, b) for a in areas for b, v in enumerate(dist[a]) if v == 1 and b != a and b in areas]


def target(em, stage, a, b, ev, R, weak=0):
    """one target event of a hop a -> b as (kind, exit own point of area a, (next area, entry own point) or None,
    steps, (way, dig own point) of dig_way): a point; a route of the area = its step 0, where 4U leaves (C: the walk 0x954058 counts the step index
    down, 0x9541dc, and the leave 0x927958 needs index 0 and step 0's radius; the list is stored exit-first; until
    2026-12-06 the last step was taken here), with the entry when its head is the next area (head 252 / 254 / 250: a
    walk inside the area before the class's own leave, no entry)"""
    k, n = ev
    if k == 'point':
        return (KIND_POINT, n, None, 0, (WAY_GU, None))
    rs = R.get(a, [])
    if n == 255:
        r = next((x for x in rs if x['head'] == b), None)
        if r is None: return None       # 0x9459c4 finds no route for the next area: W+0xb58 = 0, no route (C)
    else:
        assert n < len(rs), (em, stage, a, b, 'route', n, 'not in the emd')
        r = rs[n]
    assert r['steps'], (em, stage, a, b, 'route without steps')
    if r['head'] >= 250:
        return (KIND_ROUTE, r['steps'][0][0], None, len(r['steps']), (WAY_GU, None))
    assert r['head'] == r['next'] == b, (em, stage, a, b, 'route to', r)
    return (KIND_ROUTE, r['steps'][0][0], (r['next'], r['entry'], r['yaw']), len(r['steps']), dig_way(em, r, weak))


# A point the monster flies up to (2026-12-08, round 2, checklist W4; C): the Rath class's stage-17 area-5 start
# selector (Pink Rathian, 6f:0c CASE 1) walks in-area route 0 (pt 1 -> pt 0), takes off there (3/1), then sets own
# point 9 (y 20000, in the sky) and only then `05 00` 3/1 3/17 3/12 3/9 (some traces 3/17 3/96 first: up toward point
# 9). A target set after the class's take-off action is reached in the air, not on foot: the walk before the leave is
# the target before it (TAKEOFF: the class's take-off actions, C for the order in every trace; S that 3/1 is the
# take-off: the same action GU's Rath kind 7 starts with, gu-types-exit-arrival.md).
TAKEOFF = {'em001': {(3, 1)}, 'em002': {(3, 1)}, 'em003': {(3, 1)}, 'em004': {(3, 1)}}


def finals(em, stage, a, b, weak, posture, R, transit=False, reason=None):
    """[(target or None, {condition key: set of labels})] over every trace of the hop-state (its last target event,
    or the one before it when the last is set after a TAKEOFF action), the start and run traces paired only where they
    answer each condition the same way"""
    out, up = [], TAKEOFF.get(em, set())
    for t in run_traces(em, stage, a, b, weak, posture, conds=True, transit=transit, reason=reason, acts=bool(up)):
        pos = [i for i, e in enumerate(t) if e[0] in ('point', 'route')]
        if up and posture == 0 and pos and t[pos[-1]][0] == 'point' and                 any(e[0] == 'act' and (e[1], e[2]) in up for e in t[(pos[-2] if len(pos) > 1 else -1) + 1:pos[-1]]):
            pos = pos[:-1]      # flies up to that point (TAKEOFF): the walk ends at the target before the take-off
        t = tuple(e for e in t if e[0] != 'act')
        ev = [e for e in t if e[0] in ('point', 'route')][:len(pos)]
        c, ne = {}, {}
        for e in t:
            if e[0] == '?': c.setdefault(e[1], set()).add(e[2])
            if e[0] == '?ne': ne.setdefault(e[1], set()).update(e[2])
        if any(len({l for l in ls if l.startswith('CASE')}) > 1 or {'IF', 'ELSE'} <= ls for ls in c.values()):
            continue        # a start and a run trace that answer one condition two ways: not one think's path
        if any(int(l.split()[1]) in ne.get(k, ()) for k, ls in c.items() for l in ls if l.startswith('CASE')):
            continue        # the same with a switch's ELSE (its value none of that switch's cases) and a CASE of one
                            # of them (since 2026-12-06: the Rath class's `6f 0c` CASE 1 in one phase, ELSE in the other)
        tg = target(em, stage, a, b, ev[-1], R, weak) if ev else None
        if tg and posture == 0 and ('dive',) in t[:t.index(ev[-1])]:
            tg = (tg[0], None, tg[2], tg[3], tg[4])     # DIVE_FIRST: dived before this target -> its entry only, no walk
        out.append((tg, c))
    return out


def _split(fs):
    """the alternatives of one hop-state split by one class condition (op 0x6f: GU 0x81ff8(enemy, k), the same
    evaluator GU's interpreter calls for the op, C; that GU's class answers it as 4U's does: S, GU's own AI tables
    test the same conditions): [(target, k, mask)] (mask bit v = the condition's value v, bit 31 = 31 or more), or
    None when no single op-0x6f condition separates them (a condition of another op, or chance: left to GU)"""
    by = {}
    for t, c in fs:
        by.setdefault(t, []).append(c)
    keys = {k for cs in by.values() for c in cs for k in c if k.startswith('6f:') and len(k) == 5}
    if any('35' in c for cs in by.values() for c in cs):       # op 0x35 (COND_HP): IF = 1, ELSE = 0
        out, ok = [], True
        for t, cs in by.items():
            m = 0
            for c in cs:
                labs = c.get('35')
                if not labs or len(labs) > 1: ok = False; break
                m |= 2 if 'IF' in labs else 1
            if not ok: break
            out.append((t, COND_HP, m))
        if ok and all(not (x[2] & y[2]) for i, x in enumerate(out) for y in out[i + 1:]):
            return out
    nested = _split_floor_near(by)
    if nested is not None:
        return nested
    for k in sorted(keys):
        cases = {int(l.split()[1]) for cs in by.values() for c in cs for l in c.get(k, ()) if l.startswith('CASE')}
        assert all(v < 31 for v in cases), (k, cases)
        out, ok = [], True
        for t, cs in by.items():
            m = 0
            for c in cs:
                labs = c.get(k)
                if not labs: ok = False; break         # a trace of this target never tests it
                vs = {int(l.split()[1]) for l in labs if l.startswith('CASE')}
                assert len(vs) <= 1, (k, labs)
                m |= (1 << next(iter(vs))) if vs else (0xffffffff & ~sum(1 << v for v in cases))
            if not ok: break
            out.append((t, int(k[3:], 16), m))
        if ok and all(not (x[2] & y[2]) for i, x in enumerate(out) for y in out[i + 1:]):
            return out
    return None


def hop_states(em, stage, transit=False):
    """{(a, b, weak): [(walk target or None, entry (b, own point) or None, cond k or None, mask)] or None (two or more
    targets no op-0x6f condition separates: GU's own way)}: the walk before the leave = the target the posture-0
    traces end in (on the ground), one per value of the class condition when they differ; the entry = that target's
    when it is the hop's route, else the one route a burrowed monster takes under ground (posture 4, op 0x0c case 4)
    when the class has such a case (posture 4 gives other targets than posture 0); transit: the hop-states of a move
    passing area a (run_traces)"""
    R = emd_routes(em, stage)
    out = {}
    for a, b in hops(em, stage):
        for weak in (0, 1):
            f0 = finals(em, stage, a, b, weak, 0, R, transit)
            assert f0, (em, stage, a, b, weak, 'no consistent trace')
            t0 = {t for t, _ in f0}
            f4 = {t for t, _ in finals(em, stage, a, b, weak, 4, R, transit)}
            t4 = next(iter(f4)) if len(f4) == 1 and f4 != t0 else None
            under = t4[2] if t4 else None
            if len(t0) == 1:
                t = next(iter(t0))
                out[a, b, weak] = [(t, (t[2] if t else None) or under, None, 0)]
                continue
            sp = _split(f0)
            out[a, b, weak] = None if sp is None else [(t, (t[2] if t else None) or under, k, m) for t, k, m in sp]
    return out


class FlyIn(tuple):
    """a hop-state's 4U fly-in entry (next area, fly-in own point n or None = the area's origin), .xyz its position"""
    def __new__(cls, b, n, xyz):
        o = tuple.__new__(cls, (b, n))
        o.xyz = xyz
        return o


def walk_areas(where):
    """[stage] walk_areas of the map alias at `where` (an area move out of or into one walks: no flight under its rock,
    module/stage_alias.c stage_walk_c), an empty set elsewhere"""
    for name, (w, _) in MAP_ALIASES.items():
        if w == where:
            return set(paths.package_toml(name).get('stage', {}).get('walk_areas', []))
    return set()


# Leaving where it stands (2026-12-08, round 2: checklist L1, D1, W3; side-session notes leave4u-round2.md; C unless
# marked). A hop-state whose every 4U trace sets no walk target (no own point, no route) and runs the class's take-off /
# leap after `05 00` leaves from where the monster stands: `05 00` sets W+0x1ee / W+0x1ef and the kind-9 target (the
# fly-in own point, flyin4u), the arming action sets W+0x1f0, and the walk-over 0x927748 (W+0x1ee, W+0x1ef, W+0x1f0
# all 1, target kind not 8, area != W+0x201) moves it at the half-way plane. Such entries carry WAY_IN_PLACE and
# FLAG_WALKOVER (no exit, entry = the fly-in own point); the existing WAY_FLY_IN entries without an exit are the same
# move and are written so too (way 3 now always has an exit = the walk before the take-off).
WAY_IN_PLACE = 5
WAY_WARP = 6               # op 06 finds no route for the hop: 0x9411a8 -> 0x9412e8 -> 0x941300 0x918a30(this, 2): the
                           # area changes at once, no action, no walk-over, no position write (W+0x198 kept, C;
                           # 4U's areas have their own local frames, S: own points of every area lie around 0, 0, 0)
FLAG_WALKOVER = 8          # AR4U flags bit 3: 4U crosses by its walk-over (4U's half-way plane, entry = fly-in point)
# Gore Magala (uEm028, em097): its stage scripts run 3/0 after `05 00`; 3/0 (cat-3 table 0x7ad290 on W+0x1cb, num 0 ->
# 0x7a9d38(this, 0, 0)) ends by 0x94ef9c(this, 3, 1) (r2 0) or (this, 3, 16) (0x7a9ff8..0x7aa028: the next action),
# and slot 47 0x7bb010 stores 1 to W+0x1f0 for cat 3 num 1 / 16 (0x7bb114 -> 0x7bb21c -> 0x7bb244). So 3/0 leads into
# an arming flight (C; that 0x94ef9c queues the next action: S, it stores cat / num to W+0x1d0 / W+0x1d1).
CHAIN_ARM = {'em097': {(3, 0)}}
LEAPERS = ('uEm017', 'uEm019')   # Congalala, Rajang: leaps (passing: whether the leap repeats is not read, D1)


_FLIES = {}


def flies_in(em, stage, a, b, weak, transit=False, reason=None):
    """tools/flyin4u.flies_in with CHAIN_ARM's actions counted as arming (cached)"""
    key = (em, stage, a, b, weak, transit, reason)
    if key not in _FLIES: _FLIES[key] = _flies_in(*key)
    return _FLIES[key]


def _flies_in(em, stage, a, b, weak, transit, reason):
    import flyin4u
    arm = flyin4u.ARM.get(flyin4u.EM_CLASS.get(em), set()) | CHAIN_ARM.get(em, set())
    if not arm: return False
    res = set()
    for t in run_traces(em, stage, a, b, weak, 0, conds=True, transit=transit, reason=reason, acts=True):
        f = flyin4u._flies(t, arm, int(em[2:]))
        if f is not None: res.add(f)
    return True if res == {True} else None if True in res else False


def warps(em, stage, a, b, weak, R, transit=False):
    """1 when every 4U trace of the hop-state ends in `06 ff 00` and area a has no route whose head is b (0x9459c4
    finds none: W+0xb58 = 0 -> the instant change 0x941300, WAY_WARP)"""
    ts = run_traces(em, stage, a, b, weak, 0, transit=transit)
    return bool(ts) and all(t and t[-1] == ('route', 255) for t in ts) and \
        not any(r['head'] == b for r in R.get(a, []))


def kind9_into(em, stage, a, weak):
    """1 when every 4U one-hop move into area a (x -> a, not passing) flies in by the walk-over: a move that passes a
    then still holds target kind 9 (W+0x278), which 0x918a30 aims at the next hop's fly-in point (0x918c8c..0x918cb0)"""
    ins = [x for x, y in hops(em, stage) if y == a]
    return bool(ins) and all(flies_in(em, stage, x, a, weak) is True for x in ins)


def fly_in(em, stage, a, b, weak, P, gu=(), walk=(), transit=False, reason=None):
    """4U's fly-in of hop-state a -> b (tools/flyin4u.py): None when 4U does not fly it in over the walk-over (or not in
    every trace: a str then), a str why ours leaves it to GU (GU's move type gu (main, for a passing move also sub)
    does not fly: not MOVE_FREE; a or b in walk_areas; the fly-in own point past area b's list), else FlyIn (entry =
    the fly-in own point of area b, or b's origin when its table has none)"""
    import flyin4u
    f = flies_in(em, stage, a, b, weak, transit, reason)
    if f is False: return None
    if f is None: return 'some 4U traces fly in, some do not'
    if any(t not in MOVE_FREE for t in gu): return 'GU move type %s walks' % '/'.join(map(str, gu))
    if a in walk or b in walk: return 'walk_areas: GU walks'
    pt = flyin4u.point(em, stage, b, P)
    if pt is None: return 'fly-in point past the own points of area %d' % b
    return FlyIn(b, pt[0], pt[1])


def records(em_id, where, em, stage, notes, skip=()):
    """AR4U entries of 4U em on stage for GU em_id at `where`: [(em_id, where, a, b, state, flags, steps, cond, mask,
    exit, entry)] (normal / weakened / passing merged: state bit 0 normal, 1 weakened, 2 / 3 the same for a move that
    passes area a, module/area4u.c), every left-out hop-state named in notes"""
    P, R = own_points(em, stage), emd_routes(em, stage)
    merged, alt, gu, conds, unreach, nodig, here = {}, [], [], set(), [], [], []
    jumps = em in JUMP_STEP_SCRIPTS and (not em_id or any(t in JUMP_TYPES for t in gu_types(em_id)))
    digs = em in DIG_STEP_SCRIPTS and (not em_id or any(t in DIG_TYPES for t in gu_types(em_id)))   # em_id 0: points only
    hs = [((a, b, weak, tr), v) for tr in (0, 1) for (a, b, weak), v in hop_states(em, stage, bool(tr)).items()]
    types, walk, flys, nofly = (gu_types(em_id) if em_id else None), walk_areas(where), [], []
    for (a, b, weak, tr), v in sorted(hs):
        name = '%d->%d %s%s' % (a, b, 'weak' if weak else 'normal', ' passing' if tr else '')
        if (a, b) in skip: continue
        fly = fly_in(em, stage, a, b, weak, P, (types[weak], types[2 + weak]) if tr and types else
                     (types[weak],) if types else (), walk, bool(tr))     # 4U flies in over the walk-over (flyin4u)
        if isinstance(fly, str): nofly.append('%s (%s)' % (name, fly))
        if isinstance(fly, FlyIn):
            if v is None or all(t is None and ent is None for t, ent, _, _ in v):
                v = [(None, None, None, 0)]      # no 4U walk GU can follow: the fly-in entry only (GU's take-off)
            if any(ent or (t and t[4][0] != WAY_GU) for t, ent, _, _ in v):
                nofly.append('%s (a 4U route entry / dig / jump)' % name)
            else:
                flys.append(name)
                v = [(t, fly, k, m) for t, _, k, m in v]
        if v is None:
            alt.append(name)
            continue
        force = None
        if all(t is None and ent is None for t, ent, _, _ in v):
            ip = leave_here(em, stage, a, b, weak, bool(tr), P, R)     # in place / warp (round 2), else GU's way
            if isinstance(ip, str) or ip is None:
                gu.append(name + (' (%s)' % ip if ip else ''))
                continue
            force, ent0, why = ip
            v = [(None, ent0, None, 0)]
            here.append('%s (%s)' % (name, why))
        for t, ent, k, m in v:
            kind, ex, steps, (way, dpt) = (t[0], t[1], t[3], t[4]) if t else (0, None, 0, (WAY_GU, None))
            if way == WAY_JUMP_AT and not jumps:
                nodig.append(name + ' (jump)')
                way = WAY_GU
            if way not in (WAY_GU, WAY_JUMP_AT) and not digs:
                nodig.append(name)      # 4U digs, GU's species has no dig move type: GU's way
                way = WAY_GU
            if way in (WAY_DIG_AT, WAY_JUMP_AT) and ex is not None: ex = dpt
            if em in ENTRY_OWN_POINT_0: ent = (b, 0, NO_YAW)    # his arrival script's own point 0 (ENTRY_OWN_POINT_0)
            if isinstance(ent, FlyIn): way = WAY_FLY_IN
            if force is not None: way = force
            exit_ = entry = (0.0, 0.0, 0.0)
            if ex is not None and ex >= len(P.get(a, [])):
                # a class script shared by several species (the Rath class's condition 9: Rathalos' area-6 point 7,
                # which Rathian's data lacks): a branch this species' data cannot take, left out
                assert k is not None, (em, stage, a, 'own point', ex, 'not in word 18')
                unreach.append('%s: point %d (condition %d)' % (name, ex, k))
                continue
            if ex is not None:
                exit_ = P[a][ex][:3]
            if ent and not isinstance(ent, FlyIn) and ent[1] >= len(P.get(b, [])):
                # the route's entry point past the next area's list (the Seltas Queen's stage-1 route 4 -> 2: point 9
                # of 9): 4U would read past the list there, GU's entry stays
                unreach.append('%s: entry point %d past the %d of area %d' % (name, ent[1], len(P.get(b, [])), b))
                ent = None
            if isinstance(ent, FlyIn):
                entry = ent.xyz
            elif ent:
                assert ent[0] == b, (em, stage, a, b, 'entry', ent)
                entry = P[b][ent[1]][:3]
            if k is not None: conds.add(k)
            flags = (kind if ex is not None else 0) | (FLAG_ENTRY if ent else 0)
            way, flags = in_place_way(way, flags, ex is None, isinstance(ent, FlyIn))
            yaw = ent[2] if ent and not isinstance(ent, FlyIn) else NO_YAW     # a route end's w10 (NO_YAW above)
            # own points walked before the route (walk_records): hop-states that walk different ones stay apart
            pre = (pre_points(em, stage, a, b, weak) if flags & 3 == KIND_ROUTE and not tr else ()) or ()
            key = (a, b, flags, steps, NO_COND if k is None else k, m, exit_, entry, way, yaw, pre)
            merged[key] = merged.get(key, 0) | (1 << (weak + 2 * tr))
    out = [(em_id, where, a, b, st, fl, steps, k, m, ex, en, way, yaw) for (a, b, fl, steps, k, m, ex, en, way, yaw, _),
           st in sorted(merged.items())]
    n = lambda f: len({(r[2], r[3], w) for r in out if f(r) for w in range(4) if r[4] >> w & 1})
    notes.append('4U area moves of em%03x at %d from 4U %s stage %d: %d hop-states with a 4U walk before the leave, %d '
                 'with a 4U entry point, %d of them by class condition %s (op 0x6f); GU\'s own way (4U none): %s; two '
                 'or more 4U targets by another condition (left to GU): %s; branches to an own point the species\' '
                 'data lacks (left out): %s; 4U digs or jumps (dig_way): %d hop-states (dig at the start %d, dig at a step %d), GU\'s species '
                 'cannot (its way kept): %s; 4U flies in over the walk-over (WAY_FLY_IN, tools/flyin4u.py): %d '
                 'hop-states (%s); 4U flies in, left to GU: %s; leaves where it stands / warps (WAY_IN_PLACE / '
                 'WAY_WARP, round 2): %s' % (
                     em_id, where, em, stage, n(lambda r: r[5] & 3), n(lambda r: r[5] & FLAG_ENTRY),
                     n(lambda r: r[7] != NO_COND), sorted(conds) or 'none', ', '.join(gu) or 'none',
                     ', '.join(alt) or 'none', ', '.join(unreach) or 'none',
                     n(lambda r: r[11] in (WAY_DIG_START, WAY_DIG_AT, WAY_JUMP_AT)),
                     n(lambda r: r[11] == WAY_DIG_START), n(lambda r: r[11] == WAY_DIG_AT), ', '.join(nodig) or 'none',
                     len(flys), ', '.join(flys) or 'none', ', '.join(nofly) or 'none', ', '.join(here) or 'none'))
    return out


def in_place_way(way, flags, no_exit, walkover):
    """(way, flags) as written: a fly-in with no 4U walk before it leaves where it stands (WAY_IN_PLACE); every
    WAY_IN_PLACE entry with a fly-in point crosses by 4U's walk-over (FLAG_WALKOVER)"""
    if way == WAY_FLY_IN and no_exit: way = WAY_IN_PLACE
    if way == WAY_IN_PLACE and walkover: flags |= FLAG_WALKOVER
    return way, flags


def leave_here(em, stage, a, b, weak, transit, P, R):
    """for a hop-state with no 4U walk target: (WAY_WARP, None, why) when 4U changes the area at once (warps), else
    (WAY_IN_PLACE, FlyIn, why) when 4U flies / leaps off where it stands by its walk-over (not passing: flies_in;
    passing: the class flies (not a leaper) and every hop into area a flies in, so target kind 9 is re-aimed at area
    b's fly-in point, kind9_into); a str why not built; None = nothing found (GU's own way)"""
    import flyin4u
    if warps(em, stage, a, b, weak, R, transit):
        return (WAY_WARP, None, 'no route to %d: instant change 0x941300' % b)
    cls = flyin4u.EM_CLASS.get(em)
    if transit:
        if not (flyin4u.ARM.get(cls) or CHAIN_ARM.get(em)): return None
        if cls in LEAPERS: return 'passing leap: whether 4U leaps again is not read'
        if not kind9_into(em, stage, a, weak): return 'passing: not every move into %d flies in' % a
        why = 'passing: keeps flying, kind 9 re-aimed (0x918c8c)'
    else:
        f = flies_in(em, stage, a, b, weak)
        if f is None: return 'some 4U traces fly off, some do not'
        if not f: return None
        why = 'takes off / leaps where it stands'
    pt = flyin4u.point(em, stage, b, P)
    if pt is None: return 'fly-in point past the own points of area %d' % b
    return (WAY_IN_PLACE, FlyIn(b, pt[0], pt[1]), why)


TAG_STOP = 'AR4S'
STOP = struct.Struct('<HBBHHB3xI')
assert STOP.size == 16
STOP_REASONS = (1, 3, 4)   # GU move reasons (+0x73f5) = 4U's W+0x1f3: 1 weakened, 3 / 4 hunger (stage_alias.c move_log)


def _by_kind(em, stage, kind):
    """({(reason, cond k, mask): [start areas]}, [left to GU]): the moves of 4U em on stage whose start selector sets
    the destination by `03 kind Z` alone (op 03, 0x9361e4), per GU move reason and start area, from the start
    selector's traces (run from g0 s0, reason known): every trace that sets a destination sets it by that kind -> one
    entry; that kind in some traces only -> split by one class condition as the AR4U targets are (_split), else left to
    GU (named)"""
    first = {}
    for a, b in hops(em, stage):
        first.setdefault(a, b)
    out, other = {}, []
    for reason in STOP_REASONS:
        for a, b in sorted(first.items()):
            ctx = dict(stage=stage, area=a, next=b, reason=reason, phase='start', posture=0)
            fs = []
            for t in _Runner(em, ctx).run(START):
                ks = {e_[1] for e_ in t if e_[0] == 'dest'}
                if not ks: continue                  # this trace sets no destination: no move starts by it
                c = {}
                for e_ in t:
                    if e_[0] == '?': c.setdefault(e_[1], set()).add(e_[2])
                fs.append((ks == {kind}, c))
            if not fs or not any(t for t, _ in fs): continue
            if all(t for t, _ in fs):
                out.setdefault((reason, NO_COND, 0), []).append(a)
                continue
            sp = _split(fs)
            if sp is None:
                other.append('reason %d from %d' % (reason, a))
                continue
            for t, k, m in sp:
                if t: out.setdefault((reason, k, m), []).append(a)
    return out, other


def _fmt(out):
    return ', '.join('reason %d from %s%s' % (r, sorted(v), '' if k == NO_COND else ' (condition %d mask %x)' % (k, m))
                     for (r, k, m), v in sorted(out.items())) or 'none'


def stops(em, stage, notes=None):
    """[(reason, start areas, cond k, mask, stay areas)]: the moves of 4U em on stage that end early (C): a selector's
    `03 02 Z` (0x93629c) cuts the destination to the first area of the hop chain that is in emd word 15 (0x92b22c: 1
    when the stage has no word-15 list, else the area is in it), so the monster stops there and decides anew; `03 01
    Z` keeps Z (0x936264) and `03 06 Z` goes to Z directly (0x93623c, directs()). Per GU move reason and start area
    (_by_kind). A move of another kind passes every area on the way, as GU's own move does (GU's move setup writes the
    destination to +0x73f9, 0x8f14c, and the transfer keeps the move while +0x73f9 is not the area entered, 0xb5e74;
    C)"""
    e = routes4u.emd_stage(em, stage)
    areas = sorted(a for a in e['dist'] if a and e['dist'][a][a] == 0)
    stay = sorted(e['stay']) or areas
    out, other = _by_kind(em, stage, 2)
    if notes is not None:
        notes.append('4U moves of %s stage %d that end at the first stay area on the way (op 03 kind 2; stay %s): %s; '
                     'kind 2 by another condition (left to GU): %s' % (em, stage, stay, _fmt(out),
                                                                       ', '.join(other) or 'none'))
    return [(r, sorted(v), k, m, stay) for (r, k, m), v in sorted(out.items())]


TAG_DIRECT = 'AR4D'
STATE_HUNGER = 0x10    # AR4U state bit of a hunger move (reasons 3 / 4): only the direct moves' entries carry it
MOVE_FREE = (0, 1, 5, 6)   # GU move types that need no exit / entry point of the map for the next area (take off where
                           # it stands / after a walk, leave by any flags-4 point: tools/routes_hm.py MOVE_FREE, C)


def directs(em, stage, notes=None):
    """[(reason, start areas, cond k, mask)]: the moves of 4U em on stage that go to their destination directly (C):
    `03 06 Z` (0x93623c) writes Z to both the destination W+0x202 and the next area W+0x201, so the monster leaves for
    Z itself and enters it (0x918a30), no area on the way (0x918c60 steps on only while W+0x202 is not the area
    entered). GU has the same switch: its move setup asks vt+0x470 (0xb8b04: move reason 6 or 9) and on 1 takes the
    destination as the next area (0x8f15c..0x8f174, else 0xb31a0's hop toward it); module/area4u.c area4u_direct
    answers it from section AR4D for these moves"""
    out, other = _by_kind(em, stage, 6)
    if notes is not None:
        notes.append('4U moves of %s stage %d straight to the destination (op 03 kind 6): %s; kind 6 by another '
                     'condition (left to GU: it passes the areas on the way): %s' % (em, stage, _fmt(out),
                                                                                      ', '.join(other) or 'none'))
    return [(r, sorted(v), k, m) for (r, k, m), v in sorted(out.items())]


def gu_types(em_id):
    """GU's move types of GU em ID em_id ([normal main, weakened main, normal sub, weakened sub], area_act_tbl,
    tools/routes_hm.py gu_move): its registry index (GU's pair table), a port its allocations.toml donor_index (the
    area_act_tbl entry it runs on, as Tidal Najarala's routes_em068_01 DONOR_INDEX)"""
    import tomllib
    import routes_hm
    routes_hm.gu_move('em001_00')
    pairs, aat = routes_hm._MOVE
    idx = pairs.get(em_id)
    if idx is None:
        with open(os.path.join(paths.ROOT, 'allocations.toml'), 'rb') as f:
            idx = next(m['donor_index'] for m in tomllib.load(f)['monster'] if m.get('em_id') == em_id)
    return list(aat[12 + 44 * idx + 32:12 + 44 * idx + 36])


def direct_records(em_id, where, em, stage, types, notes):
    """(AR4U entries, AR4D records) of 4U em's direct moves (directs) for GU em_id at `where`: the hop start -> every
    other area of em (its destination is map_info's sleep / eating area, read at run time), its 4U walk before the
    leave and entry point as hop_states takes them, but with the move's own reason (state bit 1 weakened, STATE_HUNGER
    hunger); types = GU's move types of the species (area_act_tbl [normal main, weakened main, normal sub, weakened
    sub]): GU makes a hop between areas that are not neighbours with its sub type, so a start area whose sub type needs
    the map's exit / entry points (not MOVE_FREE: 2 walk, 3 walk-then-dive, 4 dig in place, 9) is direct only where 4U's
    own exit and entry points carry every such hop (asserted per hop, else that start area is left to GU and named)"""
    P, R = own_points(em, stage), emd_routes(em, stage)
    e = routes4u.emd_stage(em, stage)
    dist = e['dist']
    areas = sorted(a for a in dist if a and dist[a][a] == 0)
    recs, dl, gu = [], [], []
    walk, flys, nofly = walk_areas(where), [], []
    for reason, starts, k, m in directs(em, stage, notes):
        weak = reason == 1
        st = 2 if weak else STATE_HUNGER
        sub = types[3 if weak else 2]
        ok = []
        for a in starts:
            rs, fine = [], True
            for z in areas:
                if z == a or (weak and dist[a][z] == 1): continue     # weakened one-hops: records() has them
                fs = finals(em, stage, a, z, weak, 0, R, reason=reason)
                ts = {t for t, _ in fs}
                f4 = {t for t, _ in finals(em, stage, a, z, weak, 4, R, reason=reason)}
                t4 = next(iter(f4)) if len(f4) == 1 and f4 != ts else None
                under = t4[2] if t4 else None
                if len(ts) == 1:
                    v = [(next(iter(ts)), None, 0)]
                else:
                    sp = _split(fs)
                    v = None if sp is None else sp
                far = dist[a][z] > 1
                fly = fly_in(em, stage, a, z, weak, P, (sub if far else types[1 if weak else 0],), walk,
                             reason=reason)     # 4U flies in over the walk-over (flyin4u)
                if isinstance(fly, str): nofly.append('%d->%d reason %d (%s)' % (a, z, reason, fly))
                if isinstance(fly, FlyIn):
                    if v is None or all(t is None for t, _, _ in v): v = [(None, None, 0)]
                    if under or any(t and (t[2] or t[4][0] != WAY_GU) for t, _, _ in v):
                        nofly.append('%d->%d reason %d (a 4U route entry / dig / jump)' % (a, z, reason))
                        fly = None
                    else:
                        flys.append('%d->%d reason %d' % (a, z, reason))
                if v is None:
                    if far and sub not in MOVE_FREE: fine = False
                    gu.append('%d->%d reason %d: two or more 4U targets (GU\'s way)' % (a, z, reason))
                    continue
                for t, ck, cm in v:
                    ent = (z, 0, NO_YAW) if em in ENTRY_OWN_POINT_0 else (t[2] if t else None) or under
                    ex = t[1] if t else None
                    way = t[4][0] if t else WAY_GU
                    if isinstance(fly, FlyIn): ent, way = fly, WAY_FLY_IN
                    if way == WAY_JUMP_AT and not any(x in JUMP_TYPES for x in types): way = WAY_GU
                    if way in (WAY_DIG_START, WAY_DIG_AT) and not (em in DIG_STEP_SCRIPTS and
                                                                   any(x in DIG_TYPES for x in types)): way = WAY_GU
                    if way in (WAY_DIG_AT, WAY_JUMP_AT) and ex is not None: ex = t[4][1]
                    if ex is not None and ex >= len(P.get(a, [])): ex = None
                    if ent and not isinstance(ent, FlyIn) and ent[1] >= len(P.get(z, [])): ent = None
                    if far and sub not in MOVE_FREE and (ex is None or not ent): fine = False
                    if ex is None and not ent: continue
                    flags = (t[0] if ex is not None else 0) | (FLAG_ENTRY if ent else 0)
                    way, flags = in_place_way(way, flags, ex is None, isinstance(ent, FlyIn))
                    rs.append((em_id, where, a, z, st, flags, t[3] if t else 0, NO_COND if ck is None else ck, cm,
                               P[a][ex][:3] if ex is not None else (0.0, 0.0, 0.0),
                               ent.xyz if isinstance(ent, FlyIn) else P[z][ent[1]][:3] if ent else (0.0, 0.0, 0.0),
                               way, ent[2] if ent and not isinstance(ent, FlyIn) else NO_YAW))
            if fine:
                ok.append(a)
                recs += rs
            else:
                gu.append('from %d reason %d: GU\'s sub move type %d needs the map\'s points and 4U gives none for '
                          'a hop (GU passes the areas on the way)' % (a, reason, sub))
        if ok: dl.append((em_id, where, reason, ok, k, m))
    notes.append('4U direct moves of em%03x at %d from 4U %s stage %d: %s; AR4U entries %d; left to GU: %s; 4U flies '
                 'in over the walk-over (WAY_FLY_IN, tools/flyin4u.py; a start area left to GU drops its own): %s; 4U '
                 'flies in, left to GU: %s' % (
        em_id, where, em, stage, ', '.join('reason %d from %s' % (r, s_) for _, _, r, s_, _, _ in dl) or 'none',
        len(recs), '; '.join(gu) or 'none', ', '.join(flys) or 'none', ', '.join(nofly) or 'none'))
    return recs, dl


def direct_section(recs):
    """the AR4D section bytes: as AR4S (stop_section), the stay mask 0 (module/area4u.c area4u_direct)"""
    b = struct.pack('<I', len(recs))
    for em_id, where, reason, starts, k, m in recs:
        assert k not in (COND_FLOOR, COND_NEAR), (em_id, where, 'op 0x51 / 0x18 split: AR4U only (it reads the exit)')
        b += STOP.pack(em_id, where, reason, sum(1 << x for x in starts), 0, k, m)
    return b


def stop_section(recs):
    """the AR4S section bytes: u32 n, n x {u16 em_id, u8 where, u8 reason, u16 start areas, u16 stay areas, u8 cond
    k (0xff none), 3 x pad, u32 mask} (module/area4u.c area4u_keep)"""
    b = struct.pack('<I', len(recs))
    for em_id, where, reason, starts, k, m, stay in recs:
        assert k not in (COND_FLOOR, COND_NEAR), (em_id, where, 'op 0x51 / 0x18 split: AR4U only (it reads the exit)')
        b += STOP.pack(em_id, where, reason, sum(1 << x for x in starts), sum(1 << x for x in stay), k, m)
    return b


def _split_floor_near(by):
    """4U's `51` floor switch with a `18 00 p` distance switch under its ELSE (COND_FLOOR / COND_NEAR above):
    [(target on floor v, COND_FLOOR, 1 << v), (target near own point p, COND_NEAR, v), (the other, NO_COND, 0)] in that
    order, or None when the targets are not split exactly so"""
    if len(by) != 3 or not all('51' in c for cs in by.values() for c in cs):
        return None
    near = {k for cs in by.values() for c in cs for k in c if k.startswith('18:')}
    if len(near) != 1:
        return None
    nk = next(iter(near))
    labels = lambda cs, k: {l for c in cs for l in c.get(k, ())}
    floor_t = [(t, labels(cs, '51')) for t, cs in by.items() if labels(cs, '51') != {'ELSE'}]
    if len(floor_t) != 1 or len(floor_t[0][1]) != 1 or not next(iter(floor_t[0][1])).startswith('CASE'):
        return None
    ft, fl = floor_t[0]
    fv = int(next(iter(fl)).split()[1])
    rest = {t: cs for t, cs in by.items() if t != ft}
    if any(not all(nk in c for c in cs) for cs in rest.values()):
        return None
    near_t = [(t, labels(cs, nk)) for t, cs in rest.items() if labels(cs, nk) != {'ELSE'}]
    else_t = [t for t, cs in rest.items() if labels(cs, nk) == {'ELSE'}]
    if len(near_t) != 1 or len(else_t) != 1 or len(near_t[0][1]) != 1:
        return None
    nt, nl = near_t[0]
    nv = int(next(iter(nl)).split()[1])
    assert fv < 31 and nt is not None and nt[1] == int(nk[3:], 16), (fv, nt, nk)   # the near test's point = its exit
    return [(ft, COND_FLOOR, 1 << fv), (nt, COND_NEAR, nv), (else_t[0], None, 0)]


def section(recs):
    """the AR4U section bytes of records()"""
    b = struct.pack('<I', len(recs))
    for r in recs:
        em_id, where, a, b_, st, fl, steps, k, m, ex, en = r[:11]
        b += ENTRY.pack(em_id, where, a, b_, st, fl, steps, k, r[11] if len(r) > 11 else WAY_GU,
                        r[12] if len(r) > 12 else NO_YAW, m, *ex, *en)
    return b


# 4U's route steps (2026-12-08, route-steps-build.md in the side-session notes; C unless marked): a route walk goes
# step by step, not straight to step 0. Start (0x92ef9c, after op 06's 0x9459c4): the first step in list order
# (exit first) whose byte +0xa is not 1 ("never a start") and that the monster sees: GU-twin ray 0x2b9904 from its
# position to the step's own point, both raised 300 (0 in postures 1 / 2 / 5 / 6), kind 3 when byte +0xa is 2, else
# 2; no hit (or the same point) = start there; none: step 0. Each pass of a step's g2 script ends in 0x954058: pass
# counter W+0xb4d + 1, at 10 the step counts as reached; else reached when the ground-plane distance (y term 0.0) to
# the target is at most the step's radius (+4); reached: the next lower step whose tag (+0xb) is 0 or the reached
# step's tag (0x954198..0x95424c; none: the next lower one), at step 0 the route end 0x930264. Section AR4W carries,
# per AR4U entry that walks a route (flags exit kind 2, way not WAY_DIG_START: that one digs where it stands), every
# step of that route, exit first, and the index of the step that is the entry's exit (0, or for WAY_DIG_AT /
# WAY_JUMP_AT the step its dig / jump script starts at): u32 n, n x {u16 em_id, u8 where, u8 from, u8 to, u8 state,
# u8 cond, u8 count, u8 exit step, u8 way, u8 pre, 1 pad, u32 mask} (16 B, the AR4U entry's own values; count = route steps
# + pre, pre = own points walked before the route, the last pre steps, start flag PRE_POINT, walk_records) + count x {f32 x, y, z
# (own point), f32 radius, u8 start flag (+0xa), u8 tag (+0xb), 2 pad} (20 B). module/area4u.c area4u_follow.
TAG_WALK = 'AR4W'
WALK_HEAD = struct.Struct('<HBBBBBBBBBxI')     # byte 10 = pre-points (round 2, W5): the last n steps of the record
WALK_STEP = struct.Struct('<4fBB2x')
assert WALK_HEAD.size == 16 and WALK_STEP.size == 20


def route_step_flags(em, stage):
    """{area: [[(start flag +0xa, tag +0xb) per step] per route]} in emd_routes' order (emd word 19, the same walk)"""
    d = emdata4u.load_4u(em)['emd']
    w = struct.unpack_from('<I', d, 4 * 19)[0]
    lst = struct.unpack_from('<I', d, w)[0] if w else 0
    st = {}
    while lst and d[lst] != 0xff:
        st[d[lst]] = struct.unpack_from('<I', d, lst + 4)[0]
        lst += 8
    out, p = {}, st.get(stage)
    while p and d[p] != 0xff:
        area, cnt, _, rp = struct.unpack_from('<BbHI', d, p)
        rs = []
        for i in range(cnt):
            sp, fl = struct.unpack_from('<I', d, rp + 12 * i + 4)[0], []
            while struct.unpack_from('<H', d, sp)[0] != 0xffff:
                fl.append((d[sp + 10], d[sp + 11]))
                sp += 12
            rs.append(fl)
        out[area] = rs
        p += 8
    return out


def way_step(em, r, weak):
    """the index of the step dig_way's point belongs to (WAY_JUMP_AT / WAY_DIG_AT: the step after the highest jump /
    dig script), else None; the same rule as dig_way, asserted against it"""
    way, pt = dig_way(em, r, weak)
    if way not in (WAY_DIG_AT, WAY_JUMP_AT): return None
    jump = [i for i, g in enumerate(r['g2']) if g in JUMP_STEP_SCRIPTS.get(em, ())]
    if way == WAY_JUMP_AT:
        k = max(jump) + 1
    else:
        k = max(i for i, g in enumerate(r['g2']) if g in DIG_STEP_SCRIPTS.get(em, ((), ()))[weak]) + 1
    assert r['steps'][k][0] == pt, (em, r, weak, k, pt)
    return k


# Own points before the route (2026-12-08, round 2, checklist W5; C unless marked): a start selector may walk the
# monster to its own point(s) first (`01 00 05 08 n`, then walk actions toward it) and only then set the route (op 06:
# 0x9411a8 loads the step script and starts it, 0x941278 / 0x941294, so the route walk follows the point walk; S that
# the g0 think does not run again until the route ends). pre_points gives those own points, in walk order, when every
# start trace of the hop-state walks the same ones (a point counts as walked when an action follows it before the next
# target op; a point overwritten at once is not walked, S); AR4W then carries them as its LAST steps (start flag
# PRE_POINT, radius 0 = no 4U radius: 4U's walk actions end by their own passed-target test 0x92dd04, not read), the
# first to walk at the highest index, and head byte 10 = their count; the route's own steps keep indices 0..n-1.
PRE_POINT = 3


def pre_points(em, stage, a, b, weak):
    """the own points 4U em walks to before its route on hop a -> b (normal / weakened), in walk order, or None when the
    start traces disagree (a condition or chance picks them: left out, named)"""
    ctx = dict(stage=stage, area=a, next=b, reason=1 if weak else 0, phase='start', posture=0)
    res = set()
    for t in _Runner(em, ctx).run(START):
        ev = [e for e in t if e[0] in ('point', 'route', 'act')]
        rts = [i for i, e in enumerate(ev) if e[0] == 'route']
        last = rts[-1] if rts else len(ev)
        res.add(tuple(e[1] for i, e in enumerate(ev[:last]) if e[0] == 'point' and i + 1 < len(ev) and
                      ev[i + 1][0] == 'act'))
    return next(iter(res)) if len(res) == 1 else None


def walk_records(em, stage, recs, notes):
    """AR4W records for the AR4U entries recs (records() + direct_records() of 4U em on stage): [(head tuple, [step
    tuples])]; an entry whose route cannot be told apart from another of the area (same length, exit and entry, other
    steps) is left out and named in notes; own points 4U walks before the route (pre_points) are appended"""
    P, R, F = own_points(em, stage), emd_routes(em, stage), route_step_flags(em, stage)
    out, odd, pres, nopre = [], [], [], []
    for rec in recs:
        em_id, where, a, b, st, fl, count, k, m, ex, en = rec[:11]
        way = rec[11] if len(rec) > 11 else WAY_GU
        if fl & 3 != KIND_ROUTE or way == WAY_DIG_START: continue
        weaks = {w for w in (0, 1) if st & ((1 << w) | (4 << w))} | ({0} if st & STATE_HUNGER else set())
        found = []
        for i, r in enumerate(R.get(a, [])):
            if len(r['steps']) != count or not (r['head'] == b or r['head'] >= 250): continue
            if fl & FLAG_ENTRY and r['head'] == b and em not in ENTRY_OWN_POINT_0 and \
                    (r['entry'] >= len(P.get(b, [])) or tuple(P[b][r['entry']][:3]) != tuple(en)):
                continue
            if way in (WAY_DIG_AT, WAY_JUMP_AT):
                es = {way_step(em, r, w) for w in weaks}
                if len(es) != 1 or None in es: continue
                e = es.pop()
            else:
                e = 0
            if r['steps'][e][0] >= len(P.get(a, [])) or tuple(P[a][r['steps'][e][0]][:3]) != tuple(ex): continue
            steps = [(P[a][pt][:3], rad) + F[a][i][j] for j, (pt, rad) in enumerate(r['steps'])
                     if pt < len(P.get(a, []))]
            if len(steps) != count: continue        # a step past the area's own points: 4U would read past its list
            found.append((e, tuple(steps)))
        if len(set(found)) != 1:
            odd.append('%d->%d state %x: %d routes' % (a, b, st, len(set(found))))
            continue
        e, steps = found[0]
        pre, own = (), {w for w in (0, 1) if st & (1 << w)}   # a passing / hunger move runs no start selector here
        if own and not st & STATE_HUNGER:
            ps = {pre_points(em, stage, a, b, w) for w in own}
            if len(ps) != 1 or None in ps:
                nopre.append('%d->%d state %x (%s)' % (a, b, st, 'a condition or chance picks the point' if None in ps
                                                       else 'normal and weakened differ'))
            else:
                pre = ps.pop()
                if pre and st & 12:                  # records() keeps them apart; asserted here
                    nopre.append('%d->%d state %x: merged with a passing move' % (a, b, st))
                    pre = ()
                if any(n >= len(P.get(a, [])) for n in pre):
                    nopre.append('%d->%d state %x: point past the list' % (a, b, st))
                    pre = ()
        if pre:
            pres.append('%d->%d state %x: own point(s) %s' % (a, b, st, list(pre)))
        steps = list(steps) + [(P[a][n][:3], 0.0, PRE_POINT, 0) for n in reversed(pre)]
        out.append(((em_id, where, a, b, st, k, len(steps), e, way, len(pre), m), steps))
    notes.append('4U route steps of %s stage %d: %d AR4W records (walks step by step from 4U\'s start step); left out '
                 '(route not told apart): %s; own points walked before the route (AR4W pre-points, W5): %s; not built '
                 '(the start traces walk different points, or the entry is merged with a passing move): %s' % (
                     em, stage, len(out), ', '.join(odd) or 'none', '; '.join(pres) or 'none',
                     ', '.join(nopre) or 'none'))
    return out


def walk_section(walks):
    """the AR4W section bytes of walk_records()"""
    b = struct.pack('<I', len(walks))
    for head, steps in walks:
        b += WALK_HEAD.pack(*head)
        for xyz, rad, start, tag in steps:
            b += WALK_STEP.pack(*xyz, rad, start, tag)
    return b


# Who carries which moves (data entry -> [(GU em ID, where, 4U em, 4U stage)]): each port its own on every map its
# quests use (the area-move audit's 61 combinations, C by its quest list), the GU monsters on a map alias that map's
# package ([monsters_4u]: their 4U class). where = the alias's folder (31 Sunken Hollow, 30 Heaven's Mount, 32 the night
# Dunes: its quests since 2026-12-08, maps/dunes_night) or GU's
# stage number of a native map (routes_native.MAPS: 4U 1 -> 11, 3 -> 13, 4 -> 14, 15 -> 12, 17 -> 5).
SH, HM, DN = 31, 30, 32
PORTS = {
    'red_khezu': [(0x103, SH, 'em037', 2), (0x103, 14, 'em037', 4)],
    'purple_gypceros': [(0x109, SH, 'em010', 2), (0x109, 13, 'em010', 3)],
    'pink_rathian': [(0x101, SH, 'em003', 2), (0x101, HM, 'em003', 5), (0x101, 5, 'em003', 17),
                     (0x101, DN, 'em003', 18)],
    'emerald_congalala': [(0x115, SH, 'em018', 2), (0x115, 11, 'em018', 1)],
    'desert_seltas': [(0x14c, SH, 'em094', 2), (0x14c, 5, 'em094', 17), (0x14c, 11, 'em094', 1),
                      (0x14c, DN, 'em094', 18)],
    'desert_seltas_queen': [(0x145, 5, 'em095', 17), (0x145, 11, 'em095', 1), (0x145, DN, 'em095', 18)],
    'apex_tigrex': [(0x320, SH, 'em121', 2)],
    'berserk_tetsucabra': [(0x142, SH, 'em091', 2), (0x142, 12, 'em091', 15)],
    'stygian_zinogre': [(0x139, HM, 'em049', 5), (0x139, 12, 'em049', 15), (0x139, 14, 'em049', 4)],
    'azure_rathalos': [(0x102, HM, 'em004', 5), (0x102, 12, 'em004', 15)],
    'apex_zinogre': [(0x339, HM, 'em114', 5)],
    'tigerstripe_zamtrios': [(0x143, 5, 'em092', 17)],
    'monoblos': [(0x107, 5, 'em101', 17), (0x107, DN, 'em101', 18)],
    'black_diablos': [(0x207, 5, 'em100', 17), (0x207, DN, 'em100', 18)],
    'shrouded_nerscylla': [(0x146, 5, 'em096', 17), (0x146, DN, 'em096', 18)],
    'apex_seregios': [(0x34d, 5, 'em122', 17)],
    'apex_diablos': [(0x307, 5, 'em119', 17), (0x307, DN, 'em119', 18)],
    'black_gravios': [(0x105, 12, 'em041', 15), (0x105, 13, 'em041', 3)],
    'blue_yian_kut_ku': [(0x108, 11, 'em008', 1)],
    'apex_rajang': [(0x317, 11, 'em112', 1)],
    'apex_gravios': [(0x305, 13, 'em115', 3)],
    'apex_deviljho': [(0x32b, 13, 'em113', 3)],
    'tidal_najarala': [(0x144, 14, 'em093', 4)],
}
MAP_ALIASES = {'sunken_hollow': (SH, 2), 'heavens_mount': (HM, 5), 'dunes_night': (DN, 18)}


def places(name):
    """[(GU em ID, where, 4U em, 4U stage)] the data entry `name` carries"""
    if name in MAP_ALIASES:
        where, stage = MAP_ALIASES[name]
        m4 = paths.package_toml(name)['monsters_4u']
        return [(int(gu[2:5]) | int(gu[6:8]) << 8, where, e4, stage) for gu, e4 in sorted(m4.items())]
    return PORTS.get(name, [])


def write_for(name):
    """gen AR4U.sec of data entry `name` (portdata.pack calls it first); None when it carries none"""
    import portdata
    pl = places(name)
    if not pl: return None
    notes, recs, cuts, dl, walks = [], [], [], [], []
    for em_id, where, e4, stage in pl:
        r0 = records(em_id, where, e4, stage, notes)
        recs += r0
        cuts += [(em_id, where) + c for c in stops(e4, stage, notes)]
        r, d = direct_records(em_id, where, e4, stage, gu_types(em_id), notes)
        recs += r
        dl += d
        walks += walk_records(e4, stage, r0 + r, notes)     # AR4W: 4U's route steps of those entries
    for n in notes: print(n)
    sec = portdata.Section(TAG_WALK)
    sec.raw(walk_section(walks))
    portdata.write_section(name, sec)
    sec = portdata.Section(TAG_STOP)
    sec.raw(stop_section(cuts))
    portdata.write_section(name, sec)
    sec = portdata.Section(TAG_DIRECT)
    sec.raw(direct_section(dl))
    portdata.write_section(name, sec)
    sec = portdata.Section(TAG)
    sec.raw(section(recs))
    return portdata.write_section(name, sec)


if __name__ == '__main__':
    em, stage = sys.argv[1], int(sys.argv[2])
    for (a, b, weak), v in sorted(hop_states(em, stage).items()):
        print('%2d -> %2d %-6s %s' % (a, b, 'weak' if weak else 'normal', v))
