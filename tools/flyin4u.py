"""flyin4u.py : 4U's fly-in of an area move (2026-12-08, the night Dunes' flyers: side-session notes
flyers-arrival-recipe.md / flyers-arrival-build.md). C unless marked.

  flyin4u.py EMNNN STAGE      print the fly-in own point per area and which hop-states fly in (normal / weakened)

How 4U flies a monster into the next area (MH4U v1.1):
- Op `05 00` (0x94fcdc -> 0x94fcfc) sets the walk-over flags W+0x1ee / W+0x1ef and setTarget(9, next hop, 255)
  (0x916bcc). GU's length table reads `05` as a block (sub 00 = IF, ff = END), so tools/routes4u.tree and leave4u's
  runner show `BLOCK 05 IF ... END` and add an ELSE 4U never takes (the handler has no skip).
- The class's flight / leap action arms the third flag at its start: class slot 47 (action start (this, cat, num))
  stores 1 to W+0x1f0. ARM below = the (cat, num) whose slot-47 run stores 1 there (scratch ways/flyin/emu47b.py: a
  concrete run of slot 47 from (cat, num), forked at compares of unknown values; every path that returns stores 1; the
  other actions run in the 05 blocks of the stage scripts store nothing). Rath class 3/9 0x6eba60, Seregios 3/9
  0x8b436c, Seltas 3/28 0x788080, Rajang 3/1 / 3/58 0x7385dc read by hand as well.
- The walk-over 0x927748 then moves it into the next area when it passes the plane half way between the two areas'
  origins (world x / z kept, y = the next area's base height), in mid-flight; GU has the same walk-over (0xa4e88) with
  another plane (take-off point / landing point): module/flyin4u.c.
- Where it flies to (the kind-9 target, 0x93aab4 case 9 at 0x93b690): 0x93fe4c(this, area) reads the class's
  fly-in table: em data record +0x44 (= emd word 19) -> 3 pointers, [2] -> {u8 stage, 3 pad, u32 list} closed by
  stage 0xff -> u16 entries (area << 8 | own point n) closed by 0xffxx; the first entry of the area -> own point n
  (0x689f7c, emd word 18). No entry: the zero vector (0x93b6d0) = the area's origin (local 0, 0, 0). In the next area
  it steers toward that point at ground height and lands where its flight action ends (Rath 3/94 in place, 0x6d789c),
  not traced how far short of the point (motion data).
Which class runs a 4U em (EM_CLASS): S, by the class's DTI name (the base species' em number: the subspecies run the
same scripts and actions); the Rath class C (its slot-133 condition 9, 0x6ec290, tests em ids 1 / 3 / 5 against the
rest of the class: leave4u.CLASS_CONST).
"""
import os, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import emdata4u, routes4u

# class slot 47 stores 1 to W+0x1f0 at the start of these actions (C, see above); the classes whose stage scripts run
# no such action after `05 00` (Gore Magala em097's 2/1 2/2 3/0, Zinogre em049's 2/78 3/4, Gigginox em020: none)
# fly no walk-over move
ARM = {'uEm001': {(3, 9)}, 'uEm007': {(3, 13)}, 'uEm009': {(3, 13)}, 'uEm011': {(3, 14)},
       'uEm017': {(3, 3), (3, 58)}, 'uEm019': {(3, 1), (3, 58)}, 'uEm025': {(3, 28)}, 'uEm036': {(3, 8)},
       'uEm088': {(3, 9)}}
EM_CLASS = {'em001': 'uEm001', 'em002': 'uEm001', 'em003': 'uEm001', 'em004': 'uEm001', 'em007': 'uEm007',
            'em008': 'uEm007', 'em009': 'uEm009', 'em010': 'uEm009', 'em011': 'uEm011', 'em121': 'uEm011',
            'em017': 'uEm017', 'em018': 'uEm017', 'em019': 'uEm019', 'em112': 'uEm019', 'em025': 'uEm025',
            'em094': 'uEm025', 'em036': 'uEm036', 'em037': 'uEm036', 'em088': 'uEm088', 'em122': 'uEm088'}
OP_EM = '46'    # op 0x46: a switch on the em number (decimal case, Seltas s34: CASE 25 flies, ELSE = em094 digs; C)


def point_id(em, stage, area):
    """own point n of area in 4U em's fly-in table on stage (emd word 19 [2]), or None (no entry: 4U flies to the
    area's origin)"""
    d = emdata4u.load_4u(em)['emd']
    w = struct.unpack_from('<I', d, 4 * 19)[0]
    if not w: return None
    lst = struct.unpack_from('<I', d, w + 8)[0]
    while lst and d[lst] != 0xff:
        if d[lst] == stage:
            p = struct.unpack_from('<I', d, lst + 4)[0]
            while p and (struct.unpack_from('<H', d, p)[0] & 0xff00) != 0xff00:
                v = struct.unpack_from('<H', d, p)[0]
                if v >> 8 == area: return v & 0xff
                p += 2
            return None
        lst += 8
    return None


def point(em, stage, area, P):
    """(own point n or None, (x, y, z)) 4U em flies to in area: its fly-in own point (P = leave4u.own_points), the
    area's origin (0, 0, 0) without an entry; None when n lies past the area's own points (4U would read past them)"""
    n = point_id(em, stage, area)
    if n is None: return (None, (0.0, 0.0, 0.0))
    if n >= len(P.get(area, [])): return None
    return (n, tuple(P[area][n][:3]))


def _flies(t, arm, em_no):
    """one trace (leave4u run events with conditions and actions): None = not a trace 4U runs (the `05` ELSE GU's
    reading adds, or another em number's branch of op 0x46), else True when an arming action runs inside `05 00`'s
    block"""
    for e in t:
        if e[0] == '?' and e[1] == '05' and e[2] != 'IF': return None
        if e[0] == '?' and e[1].startswith(OP_EM) and len(e[1]) == 2:
            if e[2].startswith('CASE') and int(e[2].split()[1]) != em_no: return None
    if any(e[0] == '?ne' and e[1] == OP_EM and em_no in e[2] for e in t): return None
    return any(e[0] == 'act' and e[3] and (e[1], e[2]) in arm for e in t)


def flies_in(em, stage, a, b, weak, transit=False, reason=None):
    """True when every trace 4U runs for the hop-state flies in by the walk-over (an arming action after `05 00`),
    False when none does, None when some do and some do not (a condition or chance: left to the caller)"""
    import leave4u
    arm = ARM.get(EM_CLASS.get(em), set())
    if not arm: return False
    em_no = int(em[2:])
    res = set()
    for t in leave4u.run_traces(em, stage, a, b, weak, 0, conds=True, transit=transit, reason=reason, acts=True):
        f = _flies(t, arm, em_no)
        if f is not None: res.add(f)
    if res == {True}: return True
    if True in res: return None
    return False


if __name__ == '__main__':
    import leave4u
    em, stage = sys.argv[1], int(sys.argv[2])
    P = leave4u.own_points(em, stage)
    print('fly-in own point per area:', {a: point_id(em, stage, a) for a in sorted(P)})
    for a, b in leave4u.hops(em, stage):
        for weak in (0, 1):
            print('%2d -> %2d %-6s flies in: %s' % (a, b, 'weak' if weak else 'normal', flies_in(em, stage, a, b, weak)))
