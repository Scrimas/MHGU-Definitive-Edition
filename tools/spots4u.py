"""spots4u.py : 4U's own sleep spot and eat spot of each area, as 4U's AI table picks them (2026-12-08; the user's rule:
every behaviour as in 4U, read from 4U's data and code; side-session notes spots4u-build.md, stygian-sleep-turn.md).

  spots4u.py NAME | all        readable table of a data entry's places (leave4u.places), with the "not found" cases

4U's side (C for the reads unless marked; 4U = MH4U v1.1, EMC op ids / lengths as tools/routes4u.py):
  * When no area move runs (g0 s0: `61` a move runs and `3f` a move is wanted both false, `54` false as in
    tools/leave4u.py), 4U's think goes on into the class's area scripts: a `2a` stage switch > `07` area switch. In the
    sleep area the weakened branch (`35 IF`, HP at or below the weakened threshold, 0x9517ec) sets a walk target and
    then starts the lie-down action; in the eat area (mostly under `41 IF`, 0x951ccc) the same with the eat action.
    Proven case: the Zinogre class em048_cmd g0 s2, stage 5 area 7 (stygian-sleep-turn.md).
  * The walk target: `01 00 05 08 n` = own point n of the area (emd word 18, leave4u.own_points), `06 r 00` = route r of
    the area (emd word 19, leave4u.emd_routes); an in-area route (head 252 / 250 / 254) ends at its step 0 (route end
    0x930264: no area change), so its spot = the own point of step 0 (S as in the Stygian notes: the walk ends there and
    the action runs there).
  * The action of each class: ACTS (4U action numbers of its own AI table; how each was found is noted there).
  * prog_type (op `63`, W+0x7982 = the quest's spawn record byte +0xC) switches the spot in some classes; spots() gives
    prog 0 (every quest's default) and the other values only where a 4U quest of that stage uses them (quest00 /
    quest01 spawn records; the stage = the quest's u32 at +0xC4, low byte, S). section() carries used_prog()'s spots.
This is a symbolic run (tools/leave4u.py's way): stage, area, prog_type and the species' em number (op `46`) are known
switches; every other condition takes each branch once (a branch that neither reaches the action nor sets a target is
passed by without fixing its condition); class constants as leave4u.CLASS_CONST.

Facing: 4U's lie-down / eat actions read here do not turn (1/14 of the Zinogre class: 0x8474d4, no turn, C; the other
classes not read, G); the monster lies the way it walked in. yaw = the heading of the last walked leg (route step 1 ->
step 0, or the target set before the spot -> the spot, or the in-area route the class walks toward that point when it is
still far: its step 1 -> step 0), as a u16 in the convention of the 4U-converted point_pos angles
(maps/heavens_mount/tools/build_heavens_mount.py: atan2(dx, dz) / pi * 32768), always S; None when no leg is known
(the section then says 0xffff = keep the facing he walked in with). Some classes run a cat-2 action between the walk
and the lie-down (the Rath class 2/7): it is named in `how`; whether it turns to a set angle is not read (G).

Section SP4U (format 1): u32 count, then count x 24 B {u16 GU em ID, u8 GU map (where, as leave4u.places), u8 GU area (=
the 4U area: leave4u.records() puts 4U's area numbers in unchanged), u8 kind (0 sleep, 1 eat), u8 variant (0 / 1: 4U's
scripts give one spot per area and prog_type, so 0), u16 yaw (0xffff = keep the facing), f32 x, y, z (area-local, as
the AR4U points), u32 0}, sorted by (em, map, area, kind, variant).
"""
import math, os, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import paths, leave4u          # noqa: E402

TAG = 'SP4U'
ENTRY = struct.Struct('<HBBBBH3fI')
assert ENTRY.size == 24
KIND_SLEEP, KIND_EAT = 0, 1
KINDS = {KIND_SLEEP: 'sleep', KIND_EAT: 'eat'}
KEEP_FACING = 0xffff
KNOWN = {0x2a: 'stage', 0x07: 'area', 0x63: 'prog', 0x46: 'emnum'}   # op 0x46 = the species' em number (emc.em_only)
GATES = (0x3f, 0x61, 0x54)     # false when no area move runs (leave4u: `61` a move runs, `3f` one is wanted, `54`)
MAX_STEPS = 3_000_000

# 4U action (cat, num) of each class's lie-down (sleep) and eating, in 4U's numbering. Found per class by the symbolic
# run below over its own AI table in its sleep / eat area (the [behaviour] areas of maps/*/package.toml = vtable slot 66,
# C), compared with GU's area_act_tbl kind 2 (sleep) / kind 3 (eat) script of the same class (resident.arc
# enemy\area_act_tbl, the class's emNNN_00 cmd_tbl; kind 2 = the sleep kind on arrival, 0x8bd20, C; kind 3 = eat, S):
#   op 6b before the act: the clear GU's own sleep kind of the Zinogre class runs first too (em057_00 g1 s162, C).
ACTS = {
    # Rath class (em001 Rathian, em002 Rathalos, em003 Pink, em004 Azure; one em001_cmd, C): sleep 6b 1/6 under `35 IF`
    # (GU em001_00 kind 2 s187: 2/1 1/6, C); eat 1/13 = the last act of g1 s61, reached from the eat area's `41(0f) IF`
    # -> g1 s15 (own point) -> g1 s74 (`16 00` near) -> g1 s61 (GU kind 3 s188 -> s61 ends in 1/13 too, C)
    'em001': ({(1, 6)}, {(1, 13)}), 'em002': ({(1, 6)}, {(1, 13)}), 'em003': ({(1, 6)}, {(1, 13)}),
    'em004': ({(1, 6)}, {(1, 13)}),
    # Seregios em088 / Apex em122 (one cmd, the Rath class's form): sleep 6b 1/6; eat 1/13 through g1 s84 -> s83 -> s82
    # (4U chain C; GU em077_00 numbers its eat 1/4: other numbering, so 4U's own chain decides)
    'em088': ({(1, 6)}, {(1, 13)}), 'em122': ({(1, 6)}, {(1, 13)}),
    # Yian Kut-Ku em008 (Blue): sleep 6b 1/21 (GU em008_00 kind 2 ends in 1/21); 4U's stage cases hold no eat walk
    'em008': ({(1, 21)}, set()),
    'em009': ({(1, 21)}, {(1, 19)}), 'em010': ({(1, 21)}, {(1, 19)}),       # Gypceros / Purple: 6b 1/21; GU 1/19
    'em011': ({(1, 13)}, {(1, 10)}), 'em121': ({(1, 13)}, {(1, 10)}),       # Tigrex / Apex: GU em032_00 1/13, 1/10
    'em013': ({(1, 22)}, {(1, 24)}),                                         # Gendrome: GU em015_00 1/22, 1/24
    # Congalala em017 / Emerald em018: sleep GU em021_00 1/15; eat = g1 s31: 1/8, route 1, then 1/54..1/57 by class
    # condition 6f(03) (the food kind; GU kind 3 s89 the same four)
    'em017': ({(1, 15)}, {(1, 54), (1, 55), (1, 56), (1, 57)}),
    'em018': ({(1, 15)}, {(1, 54), (1, 55), (1, 56), (1, 57)}),
    'em019': ({(1, 2)}, {(1, 9)}), 'em112': ({(1, 2)}, {(1, 9)}),           # Rajang / Apex: GU em023_00 1/2, 1/9
    # Kecha Wacha em020: sleep 6b 3/65 (g1 s70; GU em065_00 kind 2 ends in 3/65); eat g1 s44: own point 18, 3/69 3/66
    # 3/54 (GU kind 3 ends in 3/66; 3/54 is a common act of the class, not taken)
    'em020': ({(3, 65)}, {(3, 66)}),
    'em021': ({(1, 21)}, {(1, 19)}), 'em091': ({(1, 21)}, {(1, 19)}),       # Tetsucabra / Berserk: GU em066_00
    # Seltas em025 / Desert em094: g1 s36 (sleep): posture 5 -> 1/4, else 1/36; g1 s35 (eat): posture 5 -> 1/22, else
    # 1/16 (C 4U); GU em076_00 kind 2 ends in 1/4, kind 3 in 1/16. 3/23 (posture 1 -> 0) runs before both: not taken
    'em025': ({(1, 36), (1, 4)}, {(1, 16), (1, 22)}), 'em094': ({(1, 36), (1, 4)}, {(1, 16), (1, 22)}),
    'em026': ({(1, 22)}, {(1, 20)}), 'em095': ({(1, 22)}, {(1, 20)}),       # Seltas Queen / Desert: 6b 1/22; GU 1/20
    'em027': ({(1, 19)}, {(1, 10)}), 'em096': ({(1, 19)}, {(1, 10)}),       # Nerscylla / Shrouded: GU em070_00
    # Khezu em036 / Red em037: on the ceiling (posture 6) 3/82 sleep, 3/76 eat; on the ground 1/11, 1/41 (GU em003_00
    # kind 2 / 3, both posture branches, C); 4U em036 has 3/82 / 3/76 only (C)
    'em036': ({(3, 82), (1, 11)}, {(3, 76), (1, 41)}), 'em037': ({(3, 82), (1, 11)}, {(3, 76), (1, 41)}),
    # Gravios em041 / Apex em115: sleep 1/18 under `35 IF` (GU em005_00 kind 2 1/18); its 6b 1/36 (g1 s36) is no sleep
    # walk (no target set before it); eat 1/19 (GU)
    'em041': ({(1, 18)}, {(1, 19)}), 'em115': ({(1, 18)}, {(1, 19)}),
    'em042': ({(1, 3)}, {(1, 4)}), 'em043': ({(1, 3)}, {(1, 4)}), 'em113': ({(1, 3)}, {(1, 4)}),  # Deviljho: 6b 1/3
    # Zinogre class em048 / Stygian em049 / Apex em114: 6b 1/14 (0x8474d4 lies down, C); eat g1 s63 1/23 then 1/18
    'em048': ({(1, 14)}, {(1, 23), (1, 18)}), 'em049': ({(1, 14)}, {(1, 23), (1, 18)}),
    'em114': ({(1, 14)}, {(1, 23), (1, 18)}),
    'em092': ({(1, 21)}, {(1, 19)}),                                         # Tigerstripe Zamtrios: GU em067_00
    'em093': ({(1, 12)}, {(1, 10)}),                                         # Tidal Najarala: GU em068_00
    'em097': ({(1, 15)}, {(1, 10)}),                                         # Gore Magala: 6b 1/15; GU em071_00
    # Diablos em099 / Black em100 / Apex em119: 6b 1/5 (GU em007_00 1/5); eat 1/3 after the route (GU kind 3: 1/37,
    # 2/2, 1/3; 1/37 runs before the walk in 4U, not taken)
    'em099': ({(1, 5)}, {(1, 3)}), 'em100': ({(1, 5)}, {(1, 3)}), 'em119': ({(1, 5)}, {(1, 3)}),
    # Monoblos em101: 6b 1/7 (sleep, stage 17 area 5), eat `41(14) IF` -> route -> 1/25 (C 4U; GU's Diablos numbers
    # differ)
    'em101': ({(1, 7)}, {(1, 25)}),
    'em105': ({(1, 9)}, {(1, 11)}),                                          # Cephadrome: 6b 1/9; GU em017_00 1/11
    'em107': ({(1, 12)}, {(1, 20)}),                                         # Daimyo Hermitaur: GU em019_00
}
_PROGS = {}


def yaw_of(a, b):
    """u16 heading from a to b in the ground plane (build_heavens_mount's atan2(dx, dz) convention)"""
    return int(math.atan2(b[0] - a[0], b[2] - a[2]) / math.pi * 32768) & 0xffff


class _Idle:
    """symbolic run of em's AI table from g0 s0 with no area move running (module docstring): every wanted act with the
    walk target set before it in the same trace"""
    def __init__(self, em, ctx, want):
        self.G, self.ctx, self.want = leave4u._groups(em), ctx, want
        self.const = leave4u.CLASS_CONST.get(em, {})
        self.found, self.follow, self.n, self.seen, self._m = [], set(), 0, set(), {}
        self.where = {}
        for g in (0, 1):
            for s, sc in enumerate(self.G[g]):
                self._tag(sc, 'g%d s%d' % (g, s))

    def _tag(self, items, name):
        for it in items:
            self.where[id(it)] = name
            if it[0] == 'BLOCK':
                for _, s in it[3]: self._tag(s, name)

    def _fix(self, name, leaf, goto_leaf=False):
        """{id(item): True when the item can reach a leaf} (calls `14` / gotos `20` by a fixpoint over the scripts)"""
        if name in self._m: return self._m[name]
        S = {}

        def item(it, memo):
            k = id(it)
            if k not in memo:
                if it[0] == 'BLOCK': memo[k] = any([seq(x, memo) for _, x in it[3]])
                elif it[0] == 0x14 and it[1] and it[1][0] < len(self.G[1]): memo[k] = S.get((1, it[1][0]), False)
                elif it[0] == 0x20 and goto_leaf: memo[k] = True
                elif it[0] == 0x20 and it[1] and it[1][0] < len(self.G[0]): memo[k] = S.get((0, it[1][0]), False)
                else: memo[k] = bool(leaf(it))
            return memo[k]

        def seq(items, memo):
            return any([item(it, memo) for it in items])
        while True:
            memo, ch = {}, False
            for g in (0, 1):
                for n, sc in enumerate(self.G[g]):
                    v = seq(sc, memo)
                    if v != S.get((g, n), False): S[(g, n)] = v; ch = True
            if not ch:
                self._m[name] = memo
                return memo

    def reach(self, items, j=0):
        m = self._fix('reach', lambda it: it[0] == 0 and tuple(it[1][:2]) in self.want)
        return any(m[id(it)] for it in items[j:])

    def sets(self, items):
        m = self._fix('sets', lambda it: (it[0] == 1 and it[1][:3] == bytes([0, 5, 8])) or it[0] == 6)
        return any(m[id(it)] for it in items)

    def jumps(self, items):
        m = self._fix('jumps', lambda it: False, True)
        return any(m[id(it)] for it in items)

    def run(self):
        self._ex([(self.G[0][0], 0)], {}, (), (), (), frozenset())
        return self.found

    def _ex(self, stack, assign, conds, tgts, pre, called):
        """tgts: the walk targets set so far ((kind, n, script), ...); pre: the acts since the last target"""
        while stack:
            self.n += 1
            if self.n > MAX_STEPS: raise AssertionError('more than %d steps' % MAX_STEPS)
            items, i = stack[-1]
            if i >= len(items):
                stack = stack[:-1]
                continue
            stack = stack[:-1] + [(items, i + 1)]
            it = items[i]
            if it[0] == 'BLOCK':
                op, cond, cs = it[1], it[2], it[3]
                switch = any(l.startswith('CASE') for l, _ in cs)
                key = '%02x%s' % (op, (':' + cond.hex()) if cond else '')
                if (op in KNOWN or key in self.const) and switch:
                    v = self.const[key] if key in self.const else self.ctx[KNOWN[op]]
                    body = next((s for l, s in cs if l == 'CASE %d' % v), None)
                    if body is not None and op in (0x2a, 0x07, 0x63): conds += (('%02x' % op, 'CASE %d' % v),)
                    stack = stack + [(body if body is not None else next((s for l, s in cs if l == 'ELSE'), []), 0)]
                    continue
                if op in GATES and not switch:
                    stack = stack + [(next((s for l, s in cs if l == 'ELSE'), []), 0)]
                    continue
                alts = [(l, s) for l, s in cs if not (l == 'IF' and switch and not s)]
                if switch and not any(l == 'ELSE' for l, _ in alts): alts.append(('none', []))
                if not switch and not any(l == 'ELSE' for l, _ in alts): alts.append(('ELSE', []))
                vals = {int(l.split()[1]) for l, _ in cs if l.startswith('CASE')}
                st = assign.get(key)
                if st is not None:
                    if not switch: alts = [x for x in alts if x[0] == st[1]]
                    elif st[0] == 'eq':
                        alts = [x for x in alts if x[0] == 'CASE %d' % st[1]] or \
                               [x for x in alts if x[0] in ('ELSE', 'none')]
                    else:
                        alts = [x for x in alts if not (x[0].startswith('CASE') and int(x[0].split()[1]) in st[1])]
                cont = any(self.reach(x, j) for x, j in stack)
                use = [x for x in alts if self.reach(x[1]) or (cont and self.sets(x[1]))]
                if tgts and tgts[-1][0] == 'point':      # a sibling branch that walks a route toward the point
                    self.follow.update((tgts[-1][1], x[1][0]) for _, s in alts for x in s if x[0] == 0x06)
                skip = False
                if cont:
                    rest = [x for x in alts if x not in use]
                    if any(not self.jumps(x[1]) for x in rest): skip = True      # passed by, its condition not fixed
                    else: use += rest
                for l, s in use:
                    a2 = dict(assign)
                    if not switch: a2[key] = ('if', l)
                    elif l.startswith('CASE'): a2[key] = ('eq', int(l.split()[1]))
                    else: a2[key] = ('ne', frozenset((st[1] if st and st[0] == 'ne' else set()) | vals))
                    st2 = stack + [(s, 0)]
                    sk = (tuple((id(x), j) for x, j in st2), tgts[-1:], frozenset(a2.items()), called)
                    if sk in self.seen: continue
                    self.seen.add(sk)
                    self._ex(st2, a2, conds + ((key, l),), tgts, pre, called)
                if skip:
                    sk = (tuple((id(x), j) for x, j in stack), tgts[-1:], frozenset(assign.items()), called)
                    if sk not in self.seen:
                        self.seen.add(sk)
                        self._ex(stack, assign, conds, tgts, pre, called)
                return
            op, a = it
            if op == 0x14:
                if a[0] in called: continue
                called = called | {a[0]}
                stack = stack + [(self.G[1][a[0]], 0)]
                continue
            if op == 0x20:
                if ('g0', a[0]) in called: return
                stack, called = [(self.G[0][a[0]], 0)], called | {('g0', a[0])}
                continue
            if op == 0x01 and a[:3] == bytes([0, 5, 8]):
                tgts, pre = tgts + (('point', a[3], self.where.get(id(it))),), ()
            elif op == 0x06:
                if tgts and tgts[-1][0] == 'point': self.follow.add((tgts[-1][1], a[0]))
                tgts, pre = tgts + (('route', a[0], self.where.get(id(it))),), ()
            elif op == 0x6b:
                pre += ('6b',)
            elif op == 0x00:
                if tuple(a[:2]) in self.want:
                    self.found.append((tuple(a[:2]), tgts, conds, pre, self.where.get(id(it))))
                pre += ('%d/%d' % tuple(a[:2]),)


def prog_types(em, stage):
    """{prog_type} of em (4U name, e.g. 'em049') in 4U's quests (quest00 / quest01) on the stage: spawn record byte +0xC
    (C, stygian-sleep-turn.md prog.py); the stage = the quest's u32 at +0xC4, low byte (S: the high bytes are flags)"""
    if not _PROGS:
        from quest4u import arc_files
        d = os.path.join(paths.ROOT, 'dump', 'romfs', 'loc', 'data')
        for arc in ('quest00.arc', 'quest01.arc'):
            for v in arc_files(open(os.path.join(d, arc), 'rb').read()).values():
                q = v[1]
                if q[4:8] != b'v005': continue
                st = struct.unpack_from('<I', q, 0xC4)[0] & 0xff
                tbl = struct.unpack_from('<I', q, 0x28)[0]
                for w in range(4):
                    rec, n = struct.unpack_from('<I', q, tbl + 4 * w)[0], 0
                    while rec and rec + 0x28 <= len(q) and struct.unpack_from('<I', q, rec)[0] != 0xFFFFFFFF and n < 8:
                        _PROGS.setdefault((struct.unpack_from('<I', q, rec)[0], st), set()).add(q[rec + 0xC])
                        rec += 0x28
                        n += 1
    return _PROGS.get((int(em[2:]), stage), set())


def _areas(em, stage):
    return sorted((set(leave4u.own_points(em, stage)) | set(leave4u.emd_routes(em, stage))) - {0})


def _find(em, stage, prog, notes):
    """{(area, kind): [(target, prev target, conds, pre, act, act script)]} of 4U em on stage (area-specific traces
    with a target only) and {area: follow pairs}"""
    sleep, eat = ACTS[em]
    out, follow = {}, {}
    for area in _areas(em, stage):
        r = _Idle(em, dict(stage=stage, area=area, prog=prog, emnum=int(em[2:])), sleep | eat)
        for act, tgts, conds, pre, w in r.run():
            if ('07', 'CASE %d' % area) not in conds or ('2a', 'CASE %d' % stage) not in conds: continue
            if not tgts: continue
            for kind, acts in ((KIND_SLEEP, sleep), (KIND_EAT, eat)):
                if act in acts:
                    out.setdefault((area, kind), []).append((tgts[-1], tgts[-2] if len(tgts) > 1 else None, conds,
                                                            pre, act, w))
        follow[area] = r.follow
    return out, follow


def _pos(t, area, P, R):
    """(own point index, xyz, route dict or None) of target t in area, or (None, reason, None)"""
    k, n = t[0], t[1]
    if k == 'point':
        if n >= len(P.get(area, [])): return None, 'own point %d past the %d of area %d' % (n, len(P.get(area, [])),
                                                                                          area), None
        return n, P[area][n][:3], None
    rs = R.get(area, [])
    if n >= len(rs): return None, 'route %d not in the emd (%d routes)' % (n, len(rs)), None
    r = rs[n]
    if r['head'] < 250: return None, 'route %d leads to area %d (not an in-area walk)' % (n, r['head']), None
    pt = r['steps'][0][0]
    if pt >= len(P.get(area, [])): return None, 'route %d step 0 = own point %d past the list' % (n, pt), None
    return pt, P[area][pt][:3], r


def _yaw(t, prev, area, P, R, follow):
    """(yaw, text) of the last walked leg to target t (S), or (None, why)"""
    pt, xyz, r = _pos(t, area, P, R)
    if r is not None:
        if len(r['steps']) < 2: return None, 'one-step route'
        q = r['steps'][1][0]
        return yaw_of(P[area][q], xyz), 'leg route %d step 1 (own point %d) -> step 0' % (t[1], q)
    if prev is not None:
        q, qxyz, _ = _pos(prev, area, P, R)
        if q is not None and q != pt:
            return yaw_of(qxyz, xyz), 'leg %s %d (own point %d) -> own point %d' % (prev[0], prev[1], q, pt)
    for p, rn in sorted(follow):
        if p != pt: continue
        q, qxyz, r2 = _pos(('route', rn, None), area, P, R)
        if r2 is not None and q == pt and len(r2['steps']) > 1:
            s1 = r2['steps'][1][0]
            return yaw_of(P[area][s1], xyz), 'leg of route %d (walked toward own point %d when far): step 1 (own ' \
                                             'point %d) -> step 0' % (rn, pt, s1)
    return None, 'no walked leg known (straight from where it stands)'


def _cond_text(conds):
    return ' '.join('%s %s' % c for c in conds if c[0] not in ('2a', '07'))


def spots(em4u, stage, notes=None):
    """[dict(area4u, kind ('sleep' | 'eat'), variant, prog, pos (x, y, z), yaw (int or None), how, mark)] of 4U
    em4u on stage: prog 0 and every other prog_type a 4U quest of the stage uses (where it gives another spot); notes
    gets the left-out cases"""
    notes = [] if notes is None else notes
    if em4u not in ACTS:
        notes.append('%s stage %d: no 4U sleep / eat action known (ACTS)' % (em4u, stage))
        return []
    P, R = leave4u.own_points(em4u, stage), leave4u.emd_routes(em4u, stage)
    out, base = [], {}
    for prog in [0] + sorted(prog_types(em4u, stage) - {0}):
        found, follow = _find(em4u, stage, prog, notes)
        for (area, kind), fs in sorted(found.items()):
            tg = sorted({f[0][:2] for f in fs})
            name = '%s stage %d area %d %s (prog %d)' % (em4u, stage, area, KINDS[kind], prog)
            if len(tg) > 1:
                notes.append('%s: %d 4U targets by condition (%s), left out' % (name, len(tg), '; '.join(
                    '%s %d after %s' % (t[0], t[1], sorted({_cond_text(f[2]) for f in fs if f[0][:2] == t})[0])
                    for t in tg)))
                continue
            f = fs[0]
            pt, xyz, r = _pos(f[0], area, P, R)
            if pt is None:
                notes.append('%s: %s, left out' % (name, xyz))
                continue
            if prog and base.get((area, kind)) == pt: continue      # the same spot as prog 0
            if not prog: base[(area, kind)] = pt
            yaw, leg = _yaw(f[0], f[1], area, P, R, follow[area])
            acts = sorted({x[4] for x in fs})
            pre = sorted({' '.join(x[3]) for x in fs})
            how = 'target %s %d (set in %s) = own point %d; %s act %s (in %s); acts between: %s; conditions: %s; ' \
                  'yaw (S): %s' % (f[0][0], f[0][1], f[0][2], pt, KINDS[kind], ', '.join('%d/%d' % a for a in acts),
                                   ', '.join(sorted({x[5] for x in fs})), ' | '.join(pre) or 'none',
                                   _cond_text(min((x[2] for x in fs), key=len)) or 'none', leg)
            out.append(dict(area4u=area, kind=KINDS[kind], variant=0, prog=prog, pos=tuple(xyz), yaw=yaw, how=how,
                            mark='C' if f[0][0] == 'point' else 'S', point=pt))
        if not prog:
            for kind in (KIND_SLEEP, KIND_EAT):
                if ACTS[em4u][kind] and not any(k == kind for _, k in found):
                    notes.append('%s stage %d: no area of the stage walks to a target before its %s act %s' % (
                        em4u, stage, KINDS[kind], '/'.join('%d/%d' % a for a in sorted(ACTS[em4u][kind]))))
                elif not ACTS[em4u][kind]:
                    notes.append('%s stage %d: no %s walk in 4U\'s AI table (ACTS)' % (em4u, stage, KINDS[kind]))
    return out


def used_prog(em, stage):
    """the prog_type the section uses for em on stage: the one every 4U quest of em on that stage uses (e.g. Black
    Diablos em100 on stage 17: prog 1 in all its quests, C), else 0 (GU quests carry none; mixed / none: the default)"""
    ps = prog_types(em, stage)
    return next(iter(ps)) if len(ps) == 1 else 0


def records(name, notes=None):
    """[(em_id, where, area, kind, variant, yaw, x, y, z)] of data entry `name`: used_prog()'s spots, prog 0's where
    that prog gives the same spot (2026-12-08)"""
    out = []
    for em_id, where, e4, stage in leave4u.places(name):
        sp, prog = spots(e4, stage, notes), used_prog(e4, stage)
        own = {(s['area4u'], s['kind']) for s in sp if s['prog'] == prog}
        for s in sp:
            if s['prog'] != prog and (s['prog'] or (s['area4u'], s['kind']) in own): continue
            out.append((em_id, where, s['area4u'], KIND_SLEEP if s['kind'] == 'sleep' else KIND_EAT, s['variant'],
                        KEEP_FACING if s['yaw'] is None else s['yaw']) + tuple(s['pos']))
    return sorted(out)


def section(name):
    """bytes of section SP4U of data entry `name` (module docstring); b'\\0\\0\\0\\0' when it carries none"""
    recs = records(name)
    keys = [r[:5] for r in recs]
    assert len(keys) == len(set(keys)), (name, 'two spots for one (em, map, area, kind, variant)')
    return struct.pack('<I', len(recs)) + b''.join(ENTRY.pack(*r, 0) for r in recs)


def table(name):
    notes = []
    print('== %s' % name)
    pl = leave4u.places(name)
    if not pl: print('  (no places)')
    for em_id, where, e4, stage in pl:
        print('  em %x at %d = 4U %s stage %d' % (em_id, where, e4, stage))
        n0 = len(notes)
        for s in spots(e4, stage, notes):
            print('    area %2d %-5s v%d prog %d  own pt %2d  (%9.1f %9.1f %9.1f)  yaw %-5s %s' % (
                s['area4u'], s['kind'], s['variant'], s['prog'], s['point'], *s['pos'],
                'keep' if s['yaw'] is None else s['yaw'], s['mark']))
            print('        %s' % s['how'])
        for n in notes[n0:]: print('    NOT FOUND: %s' % n)
    sec = section(name)
    print('  SP4U: %d entries, %d bytes' % (struct.unpack_from('<I', sec)[0], len(sec)))


if __name__ == '__main__':
    import alloc
    want = sys.argv[1] if len(sys.argv) > 1 else 'all'
    for e in alloc.data_entries():
        if want in ('all', e['name']): table(e['name'])
