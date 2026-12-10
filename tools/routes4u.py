"""routes4u.py : a 4U monster's own area data for one stage (static RE, MH4U v1.1, 2026-11-03).

  routes4u.py EMNNN STAGE        print what the tables say (4U data class, e.g. em036 = Khezu, stage 2 = m02)

4U keeps a monster's area behaviour per stage in two places (C unless marked):
- em_data.arc emd (rEnemyData; the record the code reads is the file from +8, 0xf3a024 / writer 0x68959c):
    word 14: list {u8 stage, 3 pad, u32 offset} closed by stage 0xff (lookup 0x68cbc4) -> per area a row pointer (0 =
             the monster never enters it) -> one s8 per target area: the hop distance, -1 = unreachable (route step
             0x947658 -> 0x68eb34). Rows are 12 B for 11 areas.
    word 15: same list form -> the areas it stays in, bytes closed by 0xff (0x935b18 / 0x92b22c: area-move targets
             must be in it); missing on some monsters (word 0).
    word 16: {u8 stage, u8 area, u8 floor} closed by 0xff: ledges where the monster does not take off. 0x92e218 (the
             ledge take-off test, r1 = 0 from 0x9394cc -> 12/0) answers 1 only in posture 0 / 3 / 4 on ground whose
             word W+0x5f8 has bit 13 and when (W+0x14b stage, W+0x14c area, W+0x5f5 floor) is not listed (C; the
             third byte is the floor id: S). Stage 2: Khezu (2/2/2, 2/3/3), Gypceros (2/3/3), on m02's only bit-13
             floors (C). emd_stage keeps the areas ('no_takeoff').
    word 17: list form -> 8-B records {u8 area, pad, u16 x3} closed by 0xff: per-area stay timers in frames (GU's
             map_info triples are these / 60, S: same values on GU's own maps).
    word 18: list form -> per area 16-B entries {u8 area, u8 n, u16 0, u32 points, u32 n, u32 extras} closed by 0xff:
             n points {f32 x, y, z} (12 B) and n extras {u32 own index, f32 radius} (8 B). 0x689f7c reads point n
             of an area ((area << 8) | n: the walk-to-point op `01 00 05 08 n` through setTarget kind 5 sub 8, and the
             classes' own picks, e.g. Gypceros 0x6ffa74 / 0x701aa8), the position only; who reads the radius is not
             traced (C for the layout, every area of every stage of em009 / em010 parses to n == n). emd_points.
    word 19: a pointer to a list-form table (2026-12-06, C) -> per area 8-B entries {u8 area, s8 count, u16, u32
             routes} closed by 0xff -> count 12-B patrol routes {u8 0xfc, ..., u32 steps, ...} -> 12-B steps {u16 own
             point n (word 18), pad, f32 radius (300 / 500), ...} closed by 0xffff. The EMC op `06 n 00` (0x9411a8)
             walks route n of the current area: rec+0xb04 = the em_cmd resource + 104 (0x915afc; the loader 0x682cc8
             puts "emNNN_cmd" in the slot), setTarget kind 8 (0x92ed9c) -> 0x9459c4 -> 0x68ef40 reads this word
             (record +0x44); n = 255 picks the route whose first byte = the next area. Used as an in-area patrol (GU's
             area_patrol: Rathian stage 2 has 1 route per area, area 4 two, area 7 three, and her g1 s14 picks 1 / 2
             there) and, before a move, as 4U's route exit: the monster walks the route to its step 0 and leaves
             there (tools/leave4u.py, module/area4u.c; 2026-12-06; until then read as a patrol only).
- EMC (cmdtbl of dump/romfs/data/emNNN.arc): `2a CASE stage > 07 CASE area` blocks with `03 01 Z` = go toward area Z
  (4U op 0x03 = 0x9361e4, kind 1 0x936264: destination Z, next hop by the word-14 table; kind 2 the same with checks;
  kind 6 direct; 0xfd = the target the move logic set in +0x1f4), switched on `22` (the area it came from, 0xff =
  none) and `4a` (random pick, the case value is the weight in %). The normal mode is the `40 ELSE` branch.
Sleep / eating areas are code constants of each class (vtable slot 66: stage -> area for 0x93e0ac, the weakened move,
and for 0x942358, the hunger move); they live in the stage packages' [behaviour] with their addresses.

GU's side (2026-11-30, C unless marked): the next area of a normal move comes from the area_select record (map,
area) through 0xb7b1c (called by 0xb75f4 / 0xb83ec, the stay timer's moves; the result goes to the destination
this+0x73f6, and 0xb31a0 takes the next hop toward it from the area_link record of the move's kind). Each entry's
Status is a bit set: bit 2 (2) matches when BackArea = the area it came from (this+0x73f7, written by the area
transfer 0xb5d6c), bit 4 (4) when that area is 255 (none: a quest boss's from its spawn entry +0xe, which the quest
setup 0x5fcb4 sets to 255 at 0x5fe64 and the creation 0x5fa14 copies at 0x5fbb4; the reset 0xb8c54 writes 255 for a
kind-1 spawn at 0xb8d50, the transfer with r1 = 1 at 0xb5e58); the
matching entry with the highest Status wins, else the Status-0 entry (first pass RouteNo = [rec+0x1428]+0x1a6, then
RouteNo 0; with nothing at all the record's last entry). So Status 4 is 4U's `22` case 0xff, Status 2 a case of one
area, Status 0 the `22` ELSE (GU's own conversions say the same: Khezu map 14 areas 3 / 6 and Gypceros map 13 area 8
hold 4U's 0xff cases as Status 4). The weakened move to the sleep area and the hunger move to the eating area take
no area_select row: their destination is map_info's sleep / eat area (0xb8568 / 0xb8034, move reasons this+0x73f5 1
/ 3 or 4; the normal moves write 2 / 7) and the hops come from area_link (mKind bit 1 normal, bit 2 hunger, bit 4
sleep: 0x69e1e4(.., map, bit) -> this+0x7618 / 0x761c / 0x7620, picked by the reason in 0xb31a0). select_file builds
a map's records that way.

EMC instruction lengths: GU's table (main 0x1732c8c, 167 entries, monsters/tigerstripe_zamtrios/notes/area-move.md);
the 4U interpreter (0x94f488) uses the same op ids and lengths for the ops read here (C on every script parsed).
"""
import os, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths                                         # noqa: E402
sys.path.insert(0, paths.GU_PY)
import arcpack, emc, emdata4u                        # noqa: E402

T_EMC = 0x3aabba02
N_AREAS = 11                                         # rows of the word-14 tables (12 B: 11 areas + pad, C)
_LENS = None


def lens():
    global _LENS
    if _LENS is None:
        _LENS = list(open(paths.GU_MAIN, 'rb').read()[0x1732c8c:0x1732c8c + 167])
    return _LENS


def tokens(s):
    """(op, kind, args): kind '' (plain), 'IF', 'CASE', 'ELSE', 'END'"""
    L, i, out = lens(), 0, []
    while i < len(s):
        op = s[i]
        if op == 0xff: out.append((op, '', b'')); i += 1; continue
        if op >= len(L): break
        n = L[op]
        if n < 0x80:
            out.append((op, '', s[i + 1:i + 1 + n])); i += 1 + n; continue
        sub = s[i + 1]
        if sub == 0x00: out.append((op, 'IF', s[i + 2:i + 2 + (n & 15)])); i += 2 + (n & 15)
        elif sub == 0x01:
            w = {0x80: 1, 0x90: 2, 0xa0: 3, 0xb0: 4}.get(n & 0xf0, 1)
            out.append((op, 'CASE', s[i + 2:i + 2 + w])); i += 2 + w
        elif sub == 0x02: out.append((op, 'ELSE', b'')); i += 2
        elif sub == 0xff: out.append((op, 'END', b'')); i += 2
        else: i += 2
    return out


def tree(toks):
    """items: (op, args) or ['BLOCK', op, cond_args, [(label, items)]] with label 'IF' / 'CASE n' / 'ELSE'"""
    stack, blocks = [[]], []
    for op, kind, args in toks:
        if kind == 'IF':
            b = ['BLOCK', op, args, [('IF', [])]]
            stack[-1].append(b); blocks.append(b); stack.append(b[3][-1][1])
        elif kind in ('CASE', 'ELSE') and blocks:
            stack.pop(); b = blocks[-1]
            b[3].append(('ELSE' if kind == 'ELSE' else 'CASE %d' % int.from_bytes(args, 'little'), []))
            stack.append(b[3][-1][1])
        elif kind == 'END' and blocks:
            blocks.pop(); stack.pop()
        elif kind == '':
            stack[-1].append((op, args))
    return stack[0]


def _stage_blocks(items, stage, path):
    for it in items:
        if it[0] != 'BLOCK': continue
        for lab, sub in it[3]:
            p = path + [(it[1], lab)]
            if it[1] == 0x2a and lab == 'CASE %d' % stage: yield p, sub
            else: yield from _stage_blocks(sub, stage, p)


def _dests(items, w=1.0):
    out = []
    for it in items:
        if it[0] == 'BLOCK':
            cs = [(lab, sub) for lab, sub in it[3] if sub or lab != 'IF']
            if it[1] == 0x4a:
                tot = sum(int(lab.split()[1]) for lab, _ in cs if lab.startswith('CASE')) or 1
                for lab, sub in cs:
                    if lab.startswith('CASE'): out += _dests(sub, w * int(lab.split()[1]) / tot)
            else:
                for lab, sub in cs: out += _dests(sub, w / max(len(cs), 1))
        elif it[0] == 0x03 and len(it[1]) >= 2 and it[1][0] in (1, 2) and it[1][1] < N_AREAS:
            out.append((w, it[1][1]))
    return out


def _by_back(items):
    for it in items:
        if it[0] == 'BLOCK' and it[1] == 0x22:
            res = {}
            for lab, sub in it[3]:
                if lab == 'IF' and not sub: continue
                res.setdefault(None if lab == 'ELSE' else int(lab.split()[1]), []).extend(_dests(sub))
            return res
    return {None: _dests(items)}


def emc_of(em):
    ents = arcpack.read(open(os.path.join(paths.DUMP, 'romfs', 'data', '%s.arc' % em), 'rb').read())[1]
    return [d for p, t, d in ents if t == T_EMC][0]


def routing(em, stage):
    """(where, {area: {back area (0xff = none, None = any other): [(weight, destination)]}}) of the stage's routing
    script: the one with the most areas, the normal mode (`40 ELSE`) first, the weakened (`40 CASE`) last"""
    best = None
    for gi, g in enumerate(emc.parse(emc_of(em))[1]):
        for si, s in enumerate(g):
            for path, sub in _stage_blocks(tree(tokens(s)), stage, []):
                areas = {}
                for it in sub:
                    if it[0] == 'BLOCK' and it[1] == 0x07:
                        for lab, items in it[3]:
                            if lab.startswith('CASE'):
                                r = _by_back(items)
                                if any(r.values()): areas[int(lab.split()[1])] = r
                if not areas: continue
                score = (any(o == 0x40 and l == 'ELSE' for o, l in path),
                         not any(o == 0x40 and l != 'ELSE' for o, l in path), len(areas))
                if best is None or score > best[0]:
                    best = (score, 'g%d s%d' % (gi, si), areas)
    return (best[1], best[2]) if best else (None, {})


def _stage_list(d, word):
    p = struct.unpack_from('<I', d, 4 * word)[0]; out = {}
    while p and p + 8 <= len(d) and d[p] != 0xff:
        if d[p + 1:p + 4] != b'\0\0\0': return {}
        out[d[p]] = struct.unpack_from('<I', d, p + 4)[0]; p += 8
    return out


def _table_len(d, o):
    """entries of the word-14 row table at o: one per area of the stage (0 included), so it ends at the next emd
    structure (C: em036's stage-4 table, the Frozen Seaway, holds 10 entries, areas 0..9, and the stage-2 stay list
    follows it; the stage-2 tables hold 11), at most N_AREAS"""
    nxt = [v for w in (14, 15, 17, 18) for v in _stage_list(d, w).values() if v > o]
    nxt += [v for v in struct.unpack_from('<%dI' % N_AREAS, d, o) if o < v < len(d)]   # rows follow the tables
    n = min(N_AREAS, (min(nxt, default=o + 4 * N_AREAS) - o) // 4)
    assert all(v == 0 or v < len(d) for v in struct.unpack_from('<%dI' % n, d, o)), (o, n, 'word-14 table')
    return n


def emd_stage(em, stage):
    """{'dist': {area: [s8 per target]}, 'stay': [areas], 'timers': {area: (f1, f2, f3) frames}, 'no_takeoff':
    [areas]} of the 4U data class `em` on `stage` (empty parts where the emd has none)"""
    d = emdata4u.load_4u(em)['emd']
    out = {'dist': {}, 'stay': [], 'timers': {}, 'no_takeoff': []}
    o = _stage_list(d, 14).get(stage)
    if o:
        for a in range(_table_len(d, o)):
            r = struct.unpack_from('<I', d, o + 4 * a)[0]
            if r: out['dist'][a] = list(struct.unpack_from('<%db' % N_AREAS, d, r))
    p = _stage_list(d, 15).get(stage)
    while p and d[p] != 0xff: out['stay'].append(d[p]); p += 1
    p = struct.unpack_from('<I', d, 4 * 16)[0]
    if p and d[:4] != d[p:p + 4]:
        while d[p] != 0xff:
            if d[p] == stage: out['no_takeoff'].append(d[p + 1])
            p += 3
    p = _stage_list(d, 17).get(stage)
    while p and d[p] != 0xff:
        out['timers'][d[p]] = struct.unpack_from('<3H', d, p + 2); p += 8
    return out


def emd_points(em, stage):
    """{area: [(x, y, z, radius)]} of the 4U data class `em` on `stage`: emd word 18 (layout above), the list index =
    4U's point number n; {} where the emd has none"""
    d = emdata4u.load_4u(em)['emd']
    out, p = {}, _stage_list(d, 18).get(stage)
    while p and d[p] != 0xff:
        a, n, pad, pts, n2, ext = struct.unpack_from('<BBHIII', d, p)
        assert pad == 0 and n == n2, (em, stage, a, 'emd word 18 entry')
        out[a] = []
        for i in range(n):
            own, r = struct.unpack_from('<If', d, ext + 8 * i)
            assert own == i, (em, stage, a, i, 'extras index')
            out[a].append(struct.unpack_from('<3f', d, pts + 12 * i) + (r,))
        p += 16
    return out


SEL_NONE, SEL_BACK, SEL_ELSE = 4, 2, 0              # GU area_select Status of 4U's `22` cases 0xff / area / ELSE (C)


def _xfs_array(root):
    arr = root['RouteFindDataResource']['mpArray']
    return arr if isinstance(arr, list) else [arr]


def _entries(rec):
    e = rec['mAreaSelDataArray']['mpArray']
    return e if isinstance(e, list) else [e]


def link_hops(data, gu_map, bit):
    """{area: {area: hops}} of a GU area_link file's record of map gu_map whose mKind has `bit` (1 normal, 2 hunger,
    4 sleep; module doc: GU's side); 255 = no way"""
    import xfs
    for o in _xfs_array(xfs.parse(data)):
        if o['mMapNo'] == gu_map and o['mKind'] & bit:
            rows = o['mAreaSelDataArray']['mpArray']
            return {r: {c: row['A%02d' % c] for c in range(1, 13)} for r, row in enumerate(rows)}
    return {}


def select_entries(cases, e0):
    """GU area_select entries of one area from its 4U routing cases ({back: [(weight, destination)]}, routing()):
    0xff -> Status 4, an area -> Status 2 with that BackArea (in 4U's case order), ELSE -> Status 0, last (GU's form;
    the module doc: GU's side); weights in %, a destination named twice summed, at most 4"""
    import copy
    out = []
    for back, status in [(k, SEL_NONE) for k in cases if k == 0xff] + \
            [(k, SEL_BACK) for k in cases if k not in (None, 0xff)] + [(k, SEL_ELSE) for k in cases if k is None]:
        acc = {}
        for w, z in cases[back]:
            acc[z] = acc.get(z, 0) + w
        assert 1 <= len(acc) <= 4, (back, cases[back], 'GU holds 1..4 next areas')
        tot = sum(acc.values())
        share = {z: round(100 * w / tot) for z, w in acc.items()}
        share[max(share, key=lambda z: (share[z], -z))] += 100 - sum(share.values())
        e = copy.deepcopy(e0)
        e.update(Status=status, RouteNo=0, Param=0, BackArea=0xff if back is None else back)
        for i in range(4):
            z = list(acc)[i] if i < len(acc) else None
            e['Next%dArea' % (i + 1)] = 0xff if z is None else z
            e['Next%dRand' % (i + 1)] = 0xff if z is None else share[z]
        out.append(e)
    return out


def select_4u(cases, e0, areas, a):
    """the area_select rows of area a from 4U's routing cases there (select_entries: Next = 4U's destination itself,
    2026-12-06): GU's move setup steps toward it one area at a time, a random one of the nearest at each step as 4U's
    0x68eb34 does, and goes on through the areas on the way (setup 0x8f14c writes the destination to +0x73f9, the
    transfer 0xb5e74 keeps the move while it is not the area entered; 4U keeps W+0x202, 0x918c60; C). Until then the
    map builders wrote the first area of one fixed path (GU stopped in every area on the way) and filled an origin
    without a 4U case with equal shares of the neighbours (G). A 4U destination = a itself (Deviljho's Heaven's Mount
    3, its 0xff case: 80 % 3) is "no move" in 4U: 0x68eb34 returns a for from == to (0x68eb7c -> 0x68ec60) and op 03
    sets the move flag W+0x1f2 only when that next hop is not the area it is in (0x9363f0..0x936404, C); its share
    becomes Next 255, the value GU's own pick writes when an area has no entry (0xb84e0; GU's pick 0xb84a4.. takes
    each Next with Rand >= 1, so 255 is picked with that share, C; GU then makes no move as with no entry, S). Until
    2026-12-06 that share went to the other destinations (G). Asserted: every other destination one of the monster's
    areas here; a 4U area without cases has no 4U destination (asserted none here: say so first). A case that sets no
    destination (an empty `22` ELSE: 4U em099 / em100 / em101 / em119 night Dunes area 3, entered from none of 1 / 4 /
    7, C: no `03` op in it, only the route call after the switch) is no move as well: Next 255 (2026-12-08)"""
    assert cases, (a, 'no 4U routing case in this area')
    cases = {b: c or [(1.0, a)] for b, c in cases.items()}
    for c in cases.values():
        for w, z in c:
            assert z in areas or z == a, (a, z, 'a 4U destination outside its areas here')
    return select_entries({b: [(w, 0xff if z == a else z) for w, z in c] for b, c in cases.items()}, e0)


def next_hops(hops, a, z):
    """the areas GU's 0xb31a0 picks from (at random) for one step from a toward z over a hop table {area: {area: n}}
    (z itself when one hop away, else the one-hop neighbours nearest to z; 4U's route step 0x947658 is taken to use
    its word-14 table the same way, S)"""
    if hops.get(a, {}).get(z) == 1 or a == z: return {z}
    v = {i: hops.get(i, {}).get(z, 0xff) for i in range(13) if i != a and hops.get(a, {}).get(i) == 1}
    m = min(v.values(), default=0xff)
    return {i for i, x in v.items() if x == m} if m < 100 else set()


def gu_against_4u(link, map_info, gu_map, em, stage, eat, sleep):
    """what GU's own area files of a monster say on map gu_map against the 4U data class `em` on `stage` (eat / sleep =
    its class's slot-66 areas there): the next hops of each area_link kind for the moves that use it (normal toward
    each 4U routing destination, hunger toward `eat`, sleep toward `sleep`: next_hops) and map_info's block (areas =
    4U's stay areas, eat, sleep, the stay timers = 4U's frames / 60). -> [difference text], [] = the same"""
    e, (_, route) = emd_stage(em, stage), routing(em, stage)
    d4 = {a: {b: (v if v >= 0 else 0xff) for b, v in enumerate(r)} for a, r in e['dist'].items()}
    out = []
    for bit, name, fixed in ((1, 'normal', None), (2, 'hunger', eat), (4, 'sleep', sleep)):
        g = link_hops(link, gu_map, bit)
        for a in sorted(set(d4) | set(route)):
            for z in ([fixed] if fixed is not None else sorted({z for cs in route.get(a, {}).values() for _, z in cs})):
                if a != z and next_hops(g, a, z) != next_hops(d4, a, z):
                    out.append('%s %d -> %d: GU %s, 4U %s' % (name, a, z, sorted(next_hops(g, a, z)),
                                                              sorted(next_hops(d4, a, z))))
    o = 12 + 86 * gu_map                               # map_info: 'MTD' head 12 B, one 86-B block per map (C)
    w = struct.unpack_from('<4H', map_info, o)
    bits = lambda m: [a for a in range(16) if m >> a & 1]
    if bits(w[0]) != sorted(e['stay']): out.append('map_info areas %s, 4U stay areas %s' % (bits(w[0]), e['stay']))
    if (bits(w[1]), bits(w[2])) != ([eat], [sleep]):
        out.append('map_info eat %s / sleep %s, 4U %d / %d' % (bits(w[1]), bits(w[2]), eat, sleep))
    for a, t in sorted(e['timers'].items()):
        g = struct.unpack_from('<3H', map_info, o + 8 + 6 * a)
        if g != tuple(round(x / 60) for x in t): out.append('map_info area %d stay %s s, 4U %s frames' % (a, g, t))
    return out


def select_pick(ents, prev):
    """((Next area, Rand), ..) GU's 0xb7b1c takes from an area's entries for the area it came from (prev, 255 = none):
    the matching entry with the highest Status (the first of them), else the Status-0 entry (the last one), else the
    last entry (module doc: GU's side); a slot counts when its Rand is >= 1 as a signed byte (0xb84a8: 0xff = -1 is
    an empty slot), so Next 255 with a share is listed (no move, select_4u)"""
    best = None
    for e in ents:
        s = e['Status'] & 6
        if s and ((s & 4 and prev == 0xff) or (s & 2 and prev == e['BackArea'])) and (best is None or
                                                                                     s > best['Status'] & 6):
            best = e
    if best is None:
        best = ([e for e in ents if not e['Status'] & 6] or ents)[-1]
    return tuple((best['Next%dArea' % i], best['Next%dRand' % i]) for i in range(1, 5)
                 if 1 <= best['Next%dRand' % i] < 0x80)


def select_file(data, gu_map, em, stage, link=None):
    """a GU monster's area_select file (XFS) with its map-gu_map records rebuilt from the 4U data class `em`'s routing
    on `stage` (routing(): one record per 4U routing area, select_entries), the other maps' records untouched; with
    `link` (the monster's GU area_link file) every 4U destination is asserted to be one hop away in its normal-move
    record (mKind bit 1), so GU's next hop is 4U's. -> (data, the 4U script, [(area, came from, GU's pick, ours)]
    where the next areas GU's lookup takes differ (select_pick; came from = 255 or a one-hop neighbour in `link`'s
    normal record, else any area 1..12))"""
    import copy, xfs
    assert xfs.build(data, xfs.parse(data)) == data, 'area_select XFS round trip'
    root = xfs.parse(data)
    arr = _xfs_array(root)
    mine = [o for o in arr if o['mMapNo'] == gu_map]
    assert mine, (gu_map, 'no record of this map to take the form from')
    where, route = routing(em, stage)
    assert route, (em, stage, 'no 4U routing')
    hops = link_hops(link, gu_map, 1) if link is not None else None
    e0 = _entries(mine[0])[0]
    gu = {o['mAreaNo']: _entries(o) for o in mine}
    recs, diff = [], []
    for a in sorted(route):
        ents = select_entries(route[a], e0)
        if hops is not None:
            for e in ents:
                for i in range(1, 5):
                    z = e['Next%dArea' % i]
                    assert z == 0xff or hops.get(a, {}).get(z) == 1, (em, stage, gu_map, a, z, 'not one hop in GU')
        r = copy.deepcopy(mine[0])
        r['mAreaNo'] = a
        r['mAreaSelDataArray']['mpArray'] = ents if len(ents) > 1 else ents[0]
        recs.append(r)
        prevs = [b for b, v in sorted(hops[a].items()) if v == 1] if hops and a in hops else list(range(1, 13))
        for prev in [0xff] + prevs:
            g = select_pick(gu[a], prev) if a in gu else ()
            if g != select_pick(ents, prev): diff.append((a, prev, g, select_pick(ents, prev)))
    for a in sorted(set(gu) - set(route)): diff.append((a, None, 'GU record', 'none'))
    at = arr.index(mine[0])
    root['RouteFindDataResource']['mpArray'] = [o for o in arr[:at] if o['mMapNo'] != gu_map] + recs + \
        [o for o in arr[at:] if o['mMapNo'] != gu_map]
    out = xfs.build(data, root)
    assert xfs.build(out, xfs.parse(out)) == out
    back = _xfs_array(xfs.parse(out))
    assert [o for o in back if o['mMapNo'] != gu_map] == [o for o in arr if o['mMapNo'] != gu_map], 'other maps'
    return out, where, diff


if __name__ == '__main__':
    em, stage = sys.argv[1], int(sys.argv[2])
    e = emd_stage(em, stage)
    print('%s stage %d: areas %s, neighbours %s' % (em, stage, sorted(e['dist']),
          {a: [b for b, v in enumerate(r) if v == 1] for a, r in sorted(e['dist'].items())}))
    print('  stay %s, no take-off %s' % (e['stay'], e['no_takeoff']))
    print('  timers (s) %s' % {a: tuple(x // 60 for x in t) for a, t in sorted(e['timers'].items())})
    where, r = routing(em, stage)
    print('  routing (%s):' % where)
    for a in sorted(r):
        print('    area %2d: %s' % (a, {k: [(round(w * 100), z) for w, z in v] for k, v in r[a].items()}))
