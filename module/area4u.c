/* 4U's own exit and entry points of the area moves (2026-12-06, the area-move audit's group 4; the user's rule: every
 * area change as in 4U, read from 4U's data and code). C unless marked.
 *
 * 4U (tools/leave4u.py): before a move the class walks to one of its own points of the area (op `01 00 05 08 n`) or
 * along one of its routes (op `06 n 00`, emd word 19) and leaves there; a route that leads to the next area puts the
 * monster at its own entry point there (0x936894), and so does the route a burrowed monster takes under ground. GU's
 * interpreter runs op 0x06 as a no-op (op table 0x837ac: ops 3 and 6 -> 0x8470c, which only clears the result byte),
 * and GU's move code walks to the map's exit / leave point of the monster's point group instead (0xb3640) and enters
 * at the map's entry / landing / surface point (0xb3e4c). The packages' data files carry 4U's points per (em ID, map,
 * hop, state) in section AR4U (tools/leave4u.py, 40-B entries); while one matches:
 *   - area4u_pick (from stage_walk_c @0x8f40c, the move setup after vt slot 227, before 0xb3640 at 0x8f42c): the
 *     entry for the move is chosen once (normal = move reason 2 / 7, weakened = reason 1; hunger moves 3 / 4 only
 *     where 4U goes straight to the destination, area4u_direct, else GU's way), a class condition read through GU's
 *     own op-0x6f evaluator 0x81ff8(enemy, k) where 4U's targets depend on one (S: GU's classes answer it as 4U's do, GU's own AI tables test the same
 *     conditions), and the move type follows 4U's way: a walk before the leave turns GU's in-place types into their
 *     walking twins (0 -> 1, 6 -> 5, 4 -> 3: take-off / dig after the walk, 0x8d418's handlers), a dig where the
 *     monster stands GU's walk-then-dive into its dig in place (3 -> 4); GU's walk to a leave point before a take-off
 *     (1 / 5) stays even where 4U takes off where it stands: GU's ceiling step (0x8f3a4, mCeilingArea) gives 1 / 5
 *     for the areas a monster cannot take off in, and that step's input is gone here (G: 4U's own leave there);
 *     type 2 (GU's walkers) and the others stay;
 *   - area4u_exit @0xb3640 (entry; (enemy, out, from, to, [sp] variant)): GU's search runs, then out = 4U's point for
 *     variant 0 (the walk target, setup 0x8f42c and the per-type handlers) and 2 (the far point: type 2 walks to it
 *     after the edge, 0x8f824, and moves on when within +0xba2c of it; 4U moves on at the route's last step, so the
 *     far point is that same point);
 *   - area4u_entry @0xb3e4c (entry; (enemy, from, to, out, u16 *point)): GU's search runs (its point index stays),
 *     then out = 4U's entry point (the transfer 0x8f76c, the fly-in target 0x95b80 and the other handlers' calls).
 *   - a move over several areas (2026-12-06): GU's move setup writes the destination to +0x73f9 (0x8f14c, r11 =
 *     enemy+0x73f0) and its transfer keeps the move while +0x73f9 is not the area entered (0xb5e74: +0x73f3 /
 *     +0x73f5 / +0x73f6 stay; the next setup walks on toward it, S for "at the next think"), as 4U keeps W+0x202
 *     (0x918c60); there 4U runs only its run script (g0 s0 `61 IF`), so a move that passes an area picks the AR4U
 *     entries of state bits 2 / 3 (tools/leave4u.py run_traces transit);
 *   - area4u_keep @0xb5e74 (mid; MID_EXIT 0xb5e8c = GU's "arrived" path): a weakened / hunger move that 4U sets up
 *     by `03 02 Z` (0x93629c) ends at the first area of the way that is one of its stay areas (emd word 15,
 *     0x92b22c), where 4U decides anew; section AR4S (tools/leave4u.py stops) names them per (em ID, map, reason,
 *     start area, class condition). GU's own move goes on to the destination (`03 01` in 4U: no stop);
 *   - area4u_direct @0x8f15c (mid; MID_EXIT 0x8f170 = the setup's direct path): a move that 4U sets up by `03 06 Z`
 *     (0x93623c: W+0x201 = W+0x202 = Z, so the monster leaves for Z itself and no area lies on the way, 0x918c60)
 *     takes the destination as its next area, as GU does where its vt+0x470 (0xb8b04: move reasons 6 / 9) says so
 *     (0x8f168..0x8f174, else 0xb31a0's hop toward it); section AR4D (tools/leave4u.py directs) names these moves per
 *     (em ID, map, reason, start area, class condition), their 4U walk / entry points are AR4U entries of the hop to
 *     each destination (state bit 1 weakened, STATE_HUNGER for reasons 3 / 4). Not for a move passing the area: 4U
 *     runs no start selector there.
 *   - two more class conditions (2026-12-07, Khezu / Red Khezu in the Sunken Hollow's area 8, 4U em036 / em037: the
 *     walk target is own point 1 on floor 4, else own point 2 within 4000 of it, else own point 3, C): 4U's op 0x51
 *     (the floor id it stands on, W+0x5f5; GU enemy+0x1065) as AR_COND_FLOOR, and op 0x18 `18 00 p` (ground-plane
 *     distance to own point p, case v = at most 100 * v, 0x92b744 / 0x92bd14) as AR_COND_NEAR against the entry's
 *     own exit point (= point p, asserted); their entries come in that order, and find() takes the first that holds.
 *   - 4U's way (2026-12-08, the night Dunes' proof, side-session notes dunes-night-way-*.md): a 4U route step runs
 *     its group-2 script (step byte +8, op 06 0x9411a8 -> 0x93d584(this, 2, n)) on the way TO that step, and the dig
 *     lives there for the diggers (tools/leave4u.py DIG_STEP_SCRIPTS: Diablos class, Cephadrome, Seltas Queen,
 *     Daimyo); entry byte 9 says where: WAY_DIG_START = at its start (GU type 2 / 3 / 4 -> 4: dig in place, then
 *     travel burrowed to the walk target = 4U's step 0; type 9 keeps its burrowed travel to the far point = step 0
 *     and digs at its walk target = where it stands), WAY_DIG_AT = at the step after which the dig script runs (the
 *     entry's exit point; type 2 / 3 / 4 -> 3: walk there, then GU's dig kind, whose first action is the same walk
 *     2/0 4U's script starts with for the Queen). GU's type 4 travels burrowed along the route follower's path to the
 *     walk target (0x8fd38: 0xb50f0 = the path point, path from 0x97624) (S).
 *   - area4u_follow @0x97130 (2026-12-08): a move whose entry walks a 4U route (exit kind 2) walks its steps in 4U's
 *     order from 4U's start step (section AR4W, comment at step_walks below), not straight to its exit.
 * G: whether a 4U point far from GU's own exit makes a weakened move hit GU's 210-frame time-out (0x8d7f4) more
 * often (then it takes off where it stands, as GU's own does); 4U has no frame time-out found for its walk (only 10
 * passes per route step, 0x954090). */
#include <stdint.h>
#include "util.h"
#include "game.h"
#include "port.h"

enum { R0, R1, R2, R3, R4, R5, R12, LR, SP0 };

#define AR_SIZE       40
#define AS_SIZE       16          /* AR4S: u16 em, u8 where, u8 reason, u16 starts, u16 stay, u8 cond, 3 pad, u32 mask;
                                     AR4D the same, stay 0 */
#define STATE_HUNGER  0x10        /* AR4U state bit of a hunger move (reasons 3 / 4): the direct moves' entries */
#define AR_EXIT       3           /* flags: 1 = an own point, 2 = a route's last step */
#define AR_ENTRY      4           /* flags: an entry point in the next area */
#define AR_NO_COND    0xff
#define EN_AREA_NOW   0x1054      /* u8 the area it is in */
#define EN_NEXT       0x73f8      /* u8 the move's next area */
#define EN_REASON     0x73f5      /* u8 why the move runs (stage_alias.c move_log) */
#define EN_DEST       0x73f6      /* u8 the move's destination */
#define EN_KEEP       0x73f9      /* u8 the setup's copy of the destination: the transfer keeps the move while it is
                                     not the area entered (0xb5e74) */
#define FN_EXIT       0xb3640u
#define FN_ENTRY      0xb3e4cu
#define FN_COND       0x81ff8u    /* GU op 0x6f's evaluator (0x84504): (enemy, k) -> the class condition's value */
#define FN_HP_LOW     0x817a4u    /* GU op 0x35's test (0x84a70 -> 0x87898): (enemy) -> 1 when its HP ratio is at or
                                     below the weakened threshold 0xbeecc() (4U op 0x35 0x9517ec, C) */
#define AR_COND_FLOOR 0xf3        /* cond byte: 4U op 0x51, the floor id it stands on (GU enemy+0x1065), mask bit v = id v */
#define AR_COND_NEAR  0xf4        /* cond byte: 4U op 0x18 kind 7, its ground-plane distance to the entry's own exit point
                                     at most 100 * mask (0x92b744 / 0x92bd14, tools/leave4u.py COND_NEAR) */
#define EN_FLOOR_ID   0x1065      /* u8 the floor id of its ground record (GU op 0x51, 0x833a4; stage_alias.c EN_FLOOR) */
#define AR_WAY        9           /* entry byte 9: 4U's way of leaving (tools/leave4u.py dig_way, 2026-12-08) */
#define WAY_DIG_START 1           /* digs where it stands (its route's start step digs), travels burrowed to step 0 */
#define WAY_DIG_AT    2           /* walks to the exit = the step its route's dig script starts at, digs there */
#define WAY_IN_PLACE  5           /* leaves where it stands, no walk (round 2: 4U has no walk target for the hop) */
#define WAY_WARP      6           /* 4U changes the area at once with no action (op 06 without a route, 0x941300):
                                   * GU has no such move, left to GU's way */
#define FLAG_WALKOVER 8           /* flags: the entry is a fly-in point, 4U crosses by its walk-over */
#define WAY_JUMP_AT   4           /* leaps from the exit = the step its route's jump script starts at (Zinogre class 3/7) */
#define WAY_FLY_IN    3           /* flies over the half-way plane between the area origins (4U walk-over 0x927748) toward
                                   * its fly-in own point (the entry point; flyers-arrival-recipe.md): area4u_fly_in */
#define AR_COND_HP    0xf5        /* cond byte: op 0x35 (tools/leave4u.py COND_HP), mask bit 1 = true, bit 0 = false */
#define AR_YAW        10          /* entry u16 at 10: 4U's facing on arrival, 65536 per turn as GU's rec+0x54 (the
                                   * route's u16 +10, tools/leave4u.py), YAW_NONE = none */
#define YAW_NONE      0xffffu
#define EN_LEFT       0x73f7      /* u8 the area it just left (GU's transfer writes it, 0xb5e04) */
#define EN_ANGLE_TO   0xba20      /* f32 radians: the exit record's angle the type-3 dig aims along (0x8fbf4) */
#define REC_YAW       0x54        /* u32 its facing, 65536 per turn (0x8f608) */
#define PICKS         8
#define AREA4U_LOGS   40

typedef uint32_t (*fn5_t)(uint32_t, uint32_t, uint32_t, uint32_t, uint32_t);
typedef uint32_t (*cond_t)(uint32_t, uint32_t);
typedef uint32_t (*fn1_t)(uint32_t);

static struct pick {
    uint32_t en;
    uint16_t id;
    uint8_t from, to;
    const uint8_t *e;             /* its AR4U entry, 0 = none (GU's way) */
    uint8_t type;                 /* the move type area4u_pick gave */
} s_pick[PICKS];
static struct move {
    uint32_t en;
    uint8_t origin, dest, reason, passing;   /* the area the move began in; passing: the next setup goes on with it */
} s_move[PICKS];
static uint32_t s_quest, s_run, s_logs, s_next, s_inside, s_move_next;
static struct step_walk {         /* a move that walks 4U's route steps (AR4W, area4u_follow) */
    uint32_t en;
    uint16_t id;
    uint8_t from, to;
    const uint8_t *w;             /* its AR4W record */
    uint8_t n, e, k, started;     /* route steps, the exit step, the step it walks to, start step picked */
    uint8_t pre, pre_done;        /* own points 4U walks before the route (AR4W byte 10, the last steps), walked */
    uint8_t out;                  /* its exit step taken as reached (area4u_follow answers GU "arrived") */
    float best, stall;            /* the least squared distance to step k so far (-1 = none), frames since */
} s_sw[PICKS];

static void new_run(void)
{
    if (port_quest_id() != s_quest || port_quest_run() != s_run) {
        s_quest = port_quest_id();
        s_run = port_quest_run();
        s_logs = 0;
        for (int i = 0; i < PICKS; i++) s_pick[i].en = s_move[i].en = s_sw[i].en = 0;
    }
}

static int log_ok(void)
{
    return ++s_logs <= AREA4U_LOGS;
}

static uint32_t where_now(uint32_t en)
{
    const struct port_stage *s = port_running_alias();
    return s ? s->folder : FIELD(uint8_t, en, EN_STAGE);
}

static int cond_ok(uint32_t en, const uint8_t *e, uint32_t k_at, uint32_t mask_at)
{
    uint32_t v;
    if (e[k_at] == AR_NO_COND) return 1;
    if (e[k_at] == AR_COND_NEAR) {               /* 4U: the case holds unless 100 * v < the distance */
        const uint8_t *rec = FIELD(const uint8_t *, en, EN_RECORD);
        float dx, dz, lim = 100.0f * (float)FIELD(uint32_t, e, mask_at);
        if (!rec) return 0;
        dx = FIELD(float, rec, REC_POS_X) - FIELD(float, e, 16);
        dz = FIELD(float, rec, REC_POS_X + 8) - FIELD(float, e, 24);
        return dx * dx + dz * dz <= lim * lim;
    }
    v = e[k_at] == AR_COND_FLOOR ? FIELD(uint8_t, en, EN_FLOOR_ID) : e[k_at] == AR_COND_HP ? (((fn1_t)MAIN(FN_HP_LOW))(en) != 0) : ((cond_t)MAIN(FN_COND))(en, e[k_at]);
    return FIELD(uint32_t, e, mask_at) >> (v < 31 ? v : 31) & 1;
}

static struct move *move_of(uint32_t en, int add)
{
    new_run();
    for (int i = 0; i < PICKS; i++)
        if (s_move[i].en == en) return &s_move[i];
    if (!add) return 0;
    struct move *m = &s_move[s_move_next++ % PICKS];
    m->en = en;
    m->passing = 0;
    return m;
}

/* the AR4U entry for this move of en (0 = none); passing: the move began in another area */
static const uint8_t *find(uint32_t en, uint32_t from, uint32_t to, int passing)
{
    uint32_t id = FIELD(uint16_t, en, EN_ID), where = where_now(en), r = FIELD(uint8_t, en, EN_REASON), st, size;
    st = r == 1 ? 2 : (r == 2 || r == 7) ? 1 : (r == 3 || r == 4) ? STATE_HUNGER : 0;
    if (!st) return 0;
    if (passing) st <<= 2;
    for (int m = 0; m < PORT_DATA_N; m++)
        for (int nth = 0; ; nth++) {
            const uint8_t *sec = port_section(m, "AR4U", nth, &size), *e;
            uint32_t n;
            if (!sec) break;
            n = size >= 4 ? PORT_U32(sec, 0) : 0;
            if (4 + n * AR_SIZE > size) continue;
            for (uint32_t i = 0; i < n; i++) {
                e = sec + 4 + i * AR_SIZE;
                if (FIELD(uint16_t, e, 0) != id || e[2] != where || e[3] != from || e[4] != to || !(e[5] & st))
                    continue;
                if (!cond_ok(en, e, 8, 12)) continue;
                return e;
            }
        }
    return 0;
}

static struct pick *cached(uint32_t en, uint32_t from, uint32_t to)
{
    new_run();
    for (int i = 0; i < PICKS; i++)
        if (s_pick[i].en == en && s_pick[i].id == FIELD(uint16_t, en, EN_ID) && s_pick[i].from == from &&
            s_pick[i].to == to)
            return &s_pick[i];
    return 0;
}

/* 4U's route steps (2026-12-08; side-session notes route-steps-build.md; C unless marked). 4U walks a route step by
 * step: it starts at the first step in list order (exit first) it can see (0x92ef9c), walks to it, and from each
 * reached step to the next lower one of its branch, step 0 last (tools/leave4u.py, TAG_WALK). GU's walk (the route
 * follower 0x97130, every walking move type: 1 / 5 before the take-off, 2, 3 before the dive, 9 before the dig, phase
 * +0xba50 0) walks to the move's exit point +0xb9e0: its path (0xb4b10, from the setup 0x8f0f4) is a search over the
 * area's way_point graph (0x9ff964 on enemy+0xb800, path points 0xb50f0, the next one taken by 0x97624) when the area
 * has one (0xb4a80: bit 30 of +0xba44), else the straight line; the alias maps ship GU's empty way_point form
 * (Heaven's Mount: all areas, maps/heavens_mount/tools/build_heavens_mount.py), so there it walks straight. It ends
 * when the ground-plane distance to +0xb9e0 is at most +0xba2c (and the height within a limit): 0x97458..0x97544.
 * area4u_follow @0x97130 (entry): while such a move walks to a step before its exit, the follower walks to that step
 * instead (+0xb9e0 holds the step during the call; the path planned anew to it by 0xb4b10, as the setup does for the
 * exit), and the step counts as reached as 4U counts it (ground-plane distance at most the step's radius, 0x954098..
 * 0x95410c, y term 0.0) or when GU's own follower says it arrived there (S: GU's radius instead of 4U's); then the next
 * step as 4U takes it (branch tags, 0x954198..0x95424c). From the exit step on GU's walk runs; the exit step counts
 * as reached as 4U counts it (below).
 * Start step: 4U's visibility test is GU's twin ray (4U 0x2b9904 = GU 0x182f70, S: the Gogmazios port's mapping, the
 * same argument layout and null-checked out pointers, C for GU's side), called as 0x92ef9c calls it: from its position
 * to the step's own point, both 300 higher (0 in postures 1 / 2 / 5 / 6, GU rec+0x1ba = 4U W+0x1c8), area, kind 3 for
 * a step with byte +0xa 2, else 2, mask = the class's (4U 0x91dfc0 = GU vt+0xac, its last word 4U 0x911d34 = GU vt+0xa8,
 * S: their places in the twin wrappers 0x2b9cd4 / 0x1835b8) | 0x80000 | 0x8400. A start below the exit step (a WAY_DIG_AT
 * / WAY_JUMP_AT route whose dig / jump step it already sees) walks to the exit step itself (as before, S).
 * Give-up: 4U counts the passes of a step's script (W+0xb4d, 0x954078..0x954094) and takes the step as reached after
 * 10 (C); GU has no such passes, so a step it gets no STEP_GAIN closer to in STEP_STALL frames counts as reached (G:
 * the frame count is ours, not 4U's).
 * The exit step too (Nachtrag 9, 2026-12-08, after Stygian Zinogre circled on Heaven's Mount 5 -> 1 for 40 s and 55 s
 * after "route step 1 reached, on to step 0", until hit; the same move from step 0 arrived in 7 s): 4U runs the same
 * test at step 0, within the radius or after the 10 passes, and there 0x954198 -> 0x954228 ends the route at once
 * (0x930264: the area change, C). GU's follower arrives only within +0xba2c AND with the height within 300
 * (0x974f0..0x97520, literal 0x97620 = 300.0, C) and has no time-out for type 2 (0x9549c: types 0 / 1 / 5 / 6 / 8
 * only, C), so a walk that never meets both went on for ever (why it missed them there: S, the log has no positions;
 * a straight walk, Heaven's Mount has no way points, from step 1, 759 higher than step 0). Now the exit step is
 * watched as the others: within its 4U radius on the ground plane, or STEP_STALL frames without STEP_GAIN progress,
 * and the follower answers GU "arrived" as its own arrival does (bit 5 of +0xba44 cleared, 0x97538; not while GU's
 * hold bit 8 is set, 0x97530), so GU goes on as at its own arrival (the area change at 4U's exit, spots4u_exit). Every
 * route walk is watched so, also one with no step before its exit. */
#define FOLLOW_HOLD   0x100u      /* bit 8 of +0xba44: GU's follower does not arrive while set (0x97530) */
#define EN_FOLLOW_ON  0xba51      /* u8 the follower's state: 1 = walking its path (0x97158; its arrival test is there) */
#define AW_HEAD       16          /* AR4W: u16 em, u8 where, from, to, state, cond, count, exit step, way, 2 pad, u32 mask */
#define AW_STEP       20          /*       + count x {f32 x, y, z, f32 radius, u8 start flag, u8 tag, 2 pad} */
#define FN_FOLLOW     0x97130u    /* GU's route follower (enemy) -> 1 arrived at +0xb9e0 */
#define FN_PLAN       0xb4b10u    /* (enemy, 1): the path to +0xb9e0 (the setup's call 0x8f0f4) */
#define FN_RAY        0x182f70u   /* (col, from, to, area, pos out, normal out, info out, kind, mask, x) -> 1 = a hit */
#define COL_MGR       0x21270e0u  /* the collision manager pointer (GU 0x1835b8's caller's, em089_act.c COL_MGR_GU) */
#define EN_MOVE_RUN   0x73f0      /* u8 1 = an area move runs */
#define EN_MOVE_TYPE  0xba4e      /* u16 the move type */
#define EN_MOVE_PHASE 0xba50      /* u8 0 = the walk to the exit */
#define EN_MOVE_EXIT  0xb9e0      /* f32 x, y, z: the exit point the follower walks to */
#define EN_MOVE_FLAGS 0xba44      /* u32: bit 5 set by the follower's start, cleared at its arrival (0x97174 / 0x97538) */
#define FOLLOW_WALKS  0x20u
#define STEP_LIFT     300.0f      /* 4U 0x92ef8c: the ray's height over both ends (0 in postures 1 / 2 / 5 / 6) */
#define STEP_STALL    300.0f      /* frames without STEP_GAIN progress to a step: taken as reached (G, 4U: 10 passes) */
#define STEP_GAIN     150.0f

typedef uint32_t (*ray_t)(void *col, const float *from, const float *to, uint32_t area, float *pos, float *nrm,
                          uint8_t *info, uint32_t kind, uint32_t mask, uint32_t x);
typedef void (*plan_t)(uint32_t en, uint32_t r1);
static void put3(uint32_t out, const uint8_t *src);
static uint32_t s_follow, s_sw_next;

static int step_walks(uint32_t t)  /* the GU move types that walk to their exit first (0x8d418's handlers) */
{
    return t == 1 || t == 2 || t == 3 || t == 5 || t == 9;
}

static struct step_walk *step_walk_of(uint32_t en)
{
    for (int i = 0; i < PICKS; i++)
        if (s_sw[i].en == en) return &s_sw[i];
    return 0;
}

static void step_walk_drop(uint32_t en)
{
    struct step_walk *w = step_walk_of(en);
    if (w) w->en = 0;
}

static const uint8_t *step_at(const struct step_walk *w, uint32_t k)
{
    return w->w + AW_HEAD + k * AW_STEP;
}

/* the AR4W record of AR4U entry e (0 = none): the same em, map, hop, state, condition, way and exit point */
static const uint8_t *walk_rec(const uint8_t *e)
{
    uint32_t size;
    for (int m = 0; m < PORT_DATA_N; m++)
        for (int nth = 0; ; nth++) {
            const uint8_t *sec = port_section(m, "AR4W", nth, &size), *r, *end;
            uint32_t n;
            if (!sec) break;
            n = size >= 4 ? PORT_U32(sec, 0) : 0;
            r = sec + 4;
            end = sec + size;
            for (uint32_t i = 0; i < n && r + AW_HEAD <= end; i++) {
                uint32_t c = r[7], x = r[8];
                const uint8_t *s = r + AW_HEAD + x * AW_STEP;
                if (r + AW_HEAD + c * AW_STEP > end) break;
                if (FIELD(uint16_t, r, 0) == FIELD(uint16_t, e, 0) && r[2] == e[2] && r[3] == e[3] && r[4] == e[4] &&
                    r[5] == e[5] && r[6] == e[8] && r[9] == e[AR_WAY] && FIELD(uint32_t, r, 12) == FIELD(uint32_t, e, 12)
                    && x < c && FIELD(uint32_t, s, 0) == FIELD(uint32_t, e, 16) &&
                    FIELD(uint32_t, s, 4) == FIELD(uint32_t, e, 20) && FIELD(uint32_t, s, 8) == FIELD(uint32_t, e, 24))
                    return r;
                r += AW_HEAD + c * AW_STEP;
            }
        }
    return 0;
}

static void step_walk_set(uint32_t en, const uint8_t *e, uint32_t from, uint32_t to)
{
    const uint8_t *r = walk_rec(e);
    struct step_walk *w;
    if (!r || r[10] > r[7] || r[8] >= r[7] - r[10])
        return;                                    /* not a valid record: GU's walk as it is */
    w = &s_sw[s_sw_next++ % PICKS];
    w->en = en;
    w->id = FIELD(uint16_t, en, EN_ID);
    w->from = (uint8_t)from;
    w->to = (uint8_t)to;
    w->w = r;
    w->n = r[7] - r[10];
    w->pre = r[10];
    w->pre_done = 0;
    w->e = r[8];
    w->k = r[8];
    w->started = 0;
    w->out = 0;
}

/* 1 = en sees step k as 4U's start test does (0x92ef9c), 0 = not, -1 = no collision manager (cannot test) */
static int step_sees(uint32_t en, const uint8_t *rec, const uint8_t *st)
{
    void *col = *(void **)MAIN(COL_MGR);
    uint32_t vt = FIELD(uint32_t, en, 0), p = FIELD(uint8_t, rec, REC_STATE), mask, x;
    float lift = (p == 1 || p == 2 || p == 5 || p == 6) ? 0.0f : STEP_LIFT, pos[4] = {0};
    float from[4] = {FIELD(float, rec, REC_POS_X), FIELD(float, rec, REC_POS_X + 4) + lift,
                     FIELD(float, rec, REC_POS_X + 8), 0.0f};
    float to[4] = {FIELD(float, st, 0), FIELD(float, st, 4) + lift, FIELD(float, st, 8), 0.0f};
    float dx = to[0] - from[0], dy = to[1] - from[1], dz = to[2] - from[2];
    if (dx * dx + dy * dy + dz * dz < 1e-6f) return 1;
    if (!col || !vt) return -1;
    mask = ((fn1_t)FIELD(uint32_t, vt, 0xac))(en) | 0x80000u | 0x8400u;
    x = ((fn1_t)FIELD(uint32_t, vt, 0xa8))(en);
    return ((ray_t)MAIN(FN_RAY))(col, from, to, FIELD(uint8_t, en, EN_AREA_NOW), pos, 0, 0, st[16] == 2 ? 3 : 2, mask,
                                 x) == 0;
}

static float step_d2(const uint8_t *rec, const uint8_t *st)
{
    float dx = FIELD(float, rec, REC_POS_X) - FIELD(float, st, 0), dz = FIELD(float, rec, REC_POS_X + 8) - FIELD(float, st, 8);
    return dx * dx + dz * dz;
}

/* the path to step k (k > the exit step) or to the exit (+0xb9e0 as GU's setup left it) */
static void step_plan(uint32_t en, const struct step_walk *w)
{
    uint32_t sv[3] = {FIELD(uint32_t, en, EN_MOVE_EXIT), FIELD(uint32_t, en, EN_MOVE_EXIT + 4),
                      FIELD(uint32_t, en, EN_MOVE_EXIT + 8)};
    if (w->k > w->e) put3(en + EN_MOVE_EXIT, step_at(w, w->k));
    ((plan_t)MAIN(FN_PLAN))(en, 1);
    FIELD(uint32_t, en, EN_MOVE_EXIT) = sv[0];
    FIELD(uint32_t, en, EN_MOVE_EXIT + 4) = sv[1];
    FIELD(uint32_t, en, EN_MOVE_EXIT + 8) = sv[2];
}

static void step_start(uint32_t en, struct step_walk *w, const uint8_t *rec);

/* step k reached: the next lower step of its branch (tag 0 or the reached step's), as 0x954198..0x95424c; an own
 * point before the route (k >= n): the next one, after the last the route's start step as 4U picks it */
static void step_next(uint32_t en, struct step_walk *w, const char *how)
{
    uint32_t tag = step_at(w, w->k)[17], was = w->k;
    int j;
    if (w->k >= w->n) {
        w->best = -1.0f;
        w->stall = 0.0f;
        if (log_ok())
            logf("area4u: em %x area %u -> %u: own point before the route reached (%s)", w->id, w->from, w->to, how);
        if (w->k > w->n) {
            w->k--;
            step_plan(en, w);
        } else {
            w->pre_done = 1;
            w->started = 0;
            step_start(en, w, FIELD(const uint8_t *, en, EN_RECORD));
        }
        return;
    }
    for (j = (int)w->k - 1; j >= 0; j--) {
        uint32_t t = step_at(w, (uint32_t)j)[17];
        if (!t || t == tag) break;
    }
    if (j < 0) j = (int)w->k - 1;
    if (j < (int)w->e) j = w->e;
    w->k = (uint8_t)j;
    w->best = -1.0f;
    w->stall = 0.0f;
    step_plan(en, w);
    if (log_ok())
        logf("area4u: em %x area %u -> %u: route step %u reached (%s), on to step %u%s", w->id, w->from, w->to, was,
             how, w->k, w->k == w->e ? " (its exit)" : "");
}

static void step_start(uint32_t en, struct step_walk *w, const uint8_t *rec)
{
    int k = -1, seen = 1;
    if (w->pre && !w->pre_done) {                    /* 4U's own points before the route first (AR4W pre-points) */
        w->k = (uint8_t)(w->n + w->pre - 1);
        w->started = 1;
        w->best = -1.0f;
        w->stall = 0.0f;
        step_plan(en, w);
        if (log_ok())
            logf("area4u: em %x area %u -> %u walks %u own point(s) of 4U before its route", w->id, w->from, w->to,
                 w->pre);
        return;
    }
    if (!rec) return;
    for (uint32_t i = 0; i < w->n && k < 0; i++) {
        const uint8_t *st = step_at(w, i);
        int s;
        if (st[16] == 1) continue;                   /* "never a start" (0x92efb0) */
        s = step_sees(en, rec, st);
        if (s < 0) { seen = 0; break; }
        if (s) k = (int)i;
    }
    if (!seen) {                                     /* no ray: the nearest step 4U could start at (S) */
        float best = -1.0f;
        for (uint32_t i = w->e; i < w->n; i++) {
            float d = step_d2(rec, step_at(w, i));
            if (step_at(w, i)[16] != 1 && (best < 0.0f || d < best)) { best = d; k = (int)i; }
        }
    }
    if (k < 0) k = 0;                                /* none seen: step 0 (0x92f0c4) */
    w->k = (uint8_t)(k < (int)w->e ? w->e : k);
    w->started = 1;
    w->best = -1.0f;
    w->stall = 0.0f;
    if (w->k > w->e) step_plan(en, w);
    if (log_ok())
        logf("area4u: em %x area %u -> %u walks 4U's route: %u steps, starts at step %u (%s), exit step %u", w->id,
             w->from, w->to, w->n, w->k, !seen ? "no collision manager: the nearest" : k < (int)w->e ?
             "sees a step below its exit: walks to the exit" : "the first it sees", w->e);
}

/* the exit step reached as 4U counts it: the follower answers GU "arrived" as its own arrival does (0x97524..0x97544:
 * bit 5 of +0xba44 cleared, 1; only in the state its own test runs in, +0xba51 1 (0x97380..0x97544), and not while
 * GU's hold bit 8 is set: else GU's own follower, 0 = it runs) */
static int exit_reached(uint32_t en, struct step_walk *w, uint32_t *regs, const char *how)
{
    uint32_t f = FIELD(uint32_t, en, EN_MOVE_FLAGS);
    if ((f & FOLLOW_HOLD) || FIELD(uint8_t, en, EN_FOLLOW_ON) != 1) return 0;
    FIELD(uint32_t, en, EN_MOVE_FLAGS) = f & ~FOLLOW_WALKS;
    if (!w->out && log_ok())
        logf("area4u: em %x area %u -> %u: route step %u reached (%s), its exit: leaves here as 4U (0x954228)", w->id,
             w->from, w->to, w->k, how);
    w->out = 1;
    regs[R0] = 1;
    return 1;
}

/* GU's route follower 0x97130 (entry, (enemy) -> 1 = arrived): 4U's steps before the exit (above) and the exit step */
int area4u_follow_c(uint32_t *regs)
{
    uint32_t en = regs[R0], r, flags, sv[3];
    const uint8_t *rec, *st;
    struct step_walk *w;
    float d, b, g;
    if (s_follow || !en || !(w = step_walk_of(en))) return 0;
    rec = FIELD(const uint8_t *, en, EN_RECORD);
    if (!rec || FIELD(uint16_t, en, EN_ID) != w->id || !FIELD(uint8_t, en, EN_MOVE_RUN) ||
        FIELD(uint8_t, en, EN_MOVE_PHASE) || FIELD(uint8_t, en, EN_AREA_NOW) != w->from ||
        FIELD(uint8_t, en, EN_NEXT) != w->to || !step_walks(FIELD(uint16_t, en, EN_MOVE_TYPE))) {
        w->en = 0;                                   /* past the walk, ended, or another move */
        return 0;
    }
    if (!w->started) step_start(en, w, rec);
    if (w->k < w->e) return 0;
    st = step_at(w, w->k);
    d = step_d2(rec, st);
    if (w->out || d <= FIELD(float, st, 12) * FIELD(float, st, 12)) {
        if (w->k == w->e) return exit_reached(en, w, regs, "4U's radius on the ground plane");
        step_next(en, w, "4U's radius");
    } else {
        b = w->best;
        g = b - d - STEP_GAIN * STEP_GAIN;           /* sqrt(b) - sqrt(d) >= G, as stage_walk_watch */
        if (b < 0.0f || (g >= 0.0f && g * g >= 4.0f * STEP_GAIN * STEP_GAIN * d)) {
            w->best = d;
            w->stall = 0.0f;
        } else if ((w->stall += FIELD(float, en, EN_DT)) >= STEP_STALL) {
            if (w->k == w->e) return exit_reached(en, w, regs, "no progress, given up as 4U after its passes");
            step_next(en, w, "no progress, given up as 4U after its passes");
        }
    }
    if (w->k <= w->e) return 0;                      /* on to the exit: GU's walk (watched above from the next call) */
    st = step_at(w, w->k);
    sv[0] = FIELD(uint32_t, en, EN_MOVE_EXIT);
    sv[1] = FIELD(uint32_t, en, EN_MOVE_EXIT + 4);
    sv[2] = FIELD(uint32_t, en, EN_MOVE_EXIT + 8);
    put3(en + EN_MOVE_EXIT, st);
    flags = FIELD(uint32_t, en, EN_MOVE_FLAGS);
    s_follow = 1;
    r = ((fn1_t)MAIN(FN_FOLLOW))(en);
    s_follow = 0;
    FIELD(uint32_t, en, EN_MOVE_EXIT) = sv[0];
    FIELD(uint32_t, en, EN_MOVE_EXIT + 4) = sv[1];
    FIELD(uint32_t, en, EN_MOVE_EXIT + 8) = sv[2];
    if (r == 1) {                                    /* GU's follower arrived at the step: walk on */
        FIELD(uint32_t, en, EN_MOVE_FLAGS) |= flags & FOLLOW_WALKS;
        step_next(en, w, "GU's radius");
        r = 0;
    }
    regs[R0] = r;
    return 1;
}

/* stage_walk_c's first step: the move's entry is chosen and its type follows 4U's way; returns the type */
uint32_t area4u_pick(uint32_t en, uint32_t t)
{
    uint32_t from = FIELD(uint8_t, en, EN_AREA_NOW), to = FIELD(uint8_t, en, EN_NEXT), nt = t;
    struct pick *p = cached(en, from, to);
    struct move *m = move_of(en, 1);
    int passing = m->passing && m->dest == FIELD(uint8_t, en, EN_DEST) && m->reason == FIELD(uint8_t, en, EN_REASON);
    const uint8_t *e;
    if (!passing) {
        m->origin = (uint8_t)from;
        m->dest = FIELD(uint8_t, en, EN_DEST);
        m->reason = FIELD(uint8_t, en, EN_REASON);
    }
    m->passing = 0;
    e = find(en, from, to, passing);
    if (!p) {
        p = &s_pick[s_next++ % PICKS];
        p->en = en;
        p->id = FIELD(uint16_t, en, EN_ID);
        p->from = (uint8_t)from;
        p->to = (uint8_t)to;
    }
    p->e = e;
    p->type = (uint8_t)t;
    step_walk_drop(en);                           /* a new move: its route steps are picked anew below */
    if (!e) return t;
    if (e[AR_WAY] == WAY_WARP) {                  /* no GU move changes the area at once: GU's way (W3) */
        p->e = 0;
        if (log_ok())
            logf("area4u: em %x area %u -> %u: 4U changes area at once (no action), GU has no such move: GU's way",
                 p->id, from, to);
        return t;
    }
    if (e[AR_WAY] == WAY_IN_PLACE) nt = t == 1 ? 0 : t == 5 ? 6 : t;   /* takes off / leaps where it stands */
    else if (e[AR_WAY] == WAY_DIG_START) nt = t == 2 || t == 3 || t == 4 ? 4 : t;
    else if (e[AR_WAY] == WAY_DIG_AT) nt = t == 2 || t == 3 || t == 4 ? 3 : t;
    else if (e[AR_WAY] == WAY_JUMP_AT) nt = t == 2 || t == 0 || t == 6 || t == 1 ? 5 : t;   /* walk there, then leap */
    else if (e[6] & AR_EXIT) nt = t == 0 ? 1 : t == 6 ? 5 : t == 4 ? 3 : t;
    else if (t == 3) nt = 4;
    p->type = (uint8_t)nt;
    if ((e[6] & AR_EXIT) == 2 && e[AR_WAY] != WAY_DIG_START && step_walks(nt))
        step_walk_set(en, e, from, to);
    if (log_ok())
        logf("area4u: em %x area %u -> %u (reason %u%s): 4U %s%s%s%s, type %u -> %u", p->id, from, to,
             FIELD(uint8_t, en, EN_REASON), passing ? ", passing" : "", (e[6] & AR_EXIT) == 1 ? "walks to its own point" :
             (e[6] & AR_EXIT) == 2 ? "walks its route" : "leaves where it stands",
             e[6] & AR_ENTRY ? ", enters at its own point" : "", e[8] != AR_NO_COND ? " (class condition)" : "",
             e[AR_WAY] == WAY_DIG_START ? ", digs where it stands" : e[AR_WAY] == WAY_DIG_AT ? ", digs at its exit" :
             e[AR_WAY] == WAY_IN_PLACE ? (e[6] & FLAG_WALKOVER ? ", leaves where it stands over 4U's half-way plane" :
             ", leaves where it stands") :
             e[AR_WAY] == WAY_FLY_IN ? ", flies in over 4U's half-way plane" : e[AR_WAY] == WAY_JUMP_AT ?
             ", leaps from its exit" : "", t,
             nt);
    return nt;
}

/* 1 = the move just picked (area4u_pick) walks to a 4U point of its own before it leaves (an own point or its route's
 * step 0: AR_EXIT); stage_walk_c asks it where the map has no exit for the monster's point group */
int area4u_walks(uint32_t en)
{
    struct pick *p = cached(en, FIELD(uint8_t, en, EN_AREA_NOW), FIELD(uint8_t, en, EN_NEXT));
    return p && p->e && (p->e[6] & AR_EXIT);
}

/* 1 = en's move just picked is a 4U fly-in (WAY_FLY_IN) and GU flies it (type 0 / 1 / 5 / 6): GU's walk-over then tests
 * 4U's plane, half way between the two area origins (the walk-over hook asks) */
int area4u_fly_in(uint32_t en)
{
    struct pick *p = cached(en, FIELD(uint8_t, en, EN_AREA_NOW), FIELD(uint8_t, en, EN_NEXT));
    return p && p->e && (p->e[AR_WAY] == WAY_FLY_IN || (p->e[AR_WAY] == WAY_IN_PLACE && (p->e[6] & FLAG_WALKOVER))) &&
           (p->type == 0 || p->type == 1 || p->type == 5 || p->type == 6);
}

/* 1 = en's move runs on a picked AR4U entry with 4U's own exit point (route step 0): 4U changes the area on reaching it
 * (0x954058 -> 0x930264 -> 0x918a30, no action, C), so GU's type-2 walk-out after the edge (2/32 turn + walk to the far
 * point) is skipped (module/spots4u.c exit_now; side-session notes stygian-sleep-turn.md) */
int area4u_walk_exit(uint32_t en)
{
    struct pick *p = cached(en, FIELD(uint8_t, en, EN_AREA_NOW), FIELD(uint8_t, en, EN_NEXT));
    return p && p->e && (p->e[6] & AR_EXIT);
}

/* the GU map en is on as AR4U / SP4U name it (an alias map's folder, else the stage) */
uint32_t area4u_where(uint32_t en)
{
    return where_now(en);
}

static void put3(uint32_t out, const uint8_t *src)
{
    FIELD(float, out, 0) = FIELD(float, src, 0);
    FIELD(float, out, 4) = FIELD(float, src, 4);
    FIELD(float, out, 8) = FIELD(float, src, 8);
}

int area4u_exit_c(uint32_t *regs)
{
    uint32_t en = regs[R0], out = regs[R1], var = regs[SP0];
    struct pick *p;
    if (s_inside || !en || !out || (var != 0 && var != 2)) return 0;
    p = cached(en, regs[R2], regs[R3]);
    if (!p || !p->e || !(p->e[6] & AR_EXIT)) return 0;
    s_inside = 1;
    regs[R0] = ((fn5_t)MAIN(FN_EXIT))(en, out, regs[R2], regs[R3], var);
    s_inside = 0;
    if (var == 0 && p->type == 9 && p->e[AR_WAY] == WAY_DIG_START && FIELD(const uint8_t *, en, EN_RECORD))
        put3(out, FIELD(const uint8_t *, en, EN_RECORD) + REC_POS_X);    /* type 9 digs at its walk target: here, as 4U at its route's start (S: 4U's one
                                       * walk action before the dig, 2/24, is not walked) */
    else
        put3(out, p->e + 16);
    return 1;
}

int area4u_entry_c(uint32_t *regs)
{
    uint32_t en = regs[R0], out = regs[R3];
    struct pick *p;
    if (s_inside || !en || !out) return 0;
    p = cached(en, regs[R1], regs[R2]);
    if (!p || !p->e || !(p->e[6] & AR_ENTRY)) return 0;
    s_inside = 1;
    regs[R0] = ((fn5_t)MAIN(FN_ENTRY))(en, regs[R1], regs[R2], out, regs[SP0]);
    s_inside = 0;
    put3(out, p->e + 28);
    if (regs[SP0] && FIELD(uint16_t, p->e, AR_YAW) != YAW_NONE)  /* 4U's facing on arrival (route w10 -> W+0x1ac,
                                       * 0x930264, C; GU writes this u16 to rec+0x54 at 0x8f774 / 0x96278, C) */
        *(uint16_t *)(uintptr_t)regs[SP0] = FIELD(uint16_t, p->e, AR_YAW);
    return 1;
}

/* the AR4S / AR4D record of this move of en (0 = none): its reason, start area `origin`, for AR4S the stay area
 * `area` it ends in (AR4D: area 16 = not tested), the class condition */
static const uint8_t *by_start(const char *tag, uint32_t en, uint32_t origin, uint32_t area)
{
    uint32_t id = FIELD(uint16_t, en, EN_ID), where = where_now(en), r = FIELD(uint8_t, en, EN_REASON), size;
    if (area > 16 || origin > 15) return 0;
    for (int k = 0; k < PORT_DATA_N; k++)
        for (int nth = 0; ; nth++) {
            const uint8_t *sec = port_section(k, tag, nth, &size), *e;
            uint32_t n;
            if (!sec) break;
            n = size >= 4 ? PORT_U32(sec, 0) : 0;
            if (4 + n * AS_SIZE > size) continue;
            for (uint32_t i = 0; i < n; i++) {
                e = sec + 4 + i * AS_SIZE;
                if (FIELD(uint16_t, e, 0) != id || e[2] != where || e[3] != r || !(FIELD(uint16_t, e, 4) >> origin & 1)
                    || (area < 16 && !(FIELD(uint16_t, e, 6) >> area & 1)))
                    continue;
                if (cond_ok(en, e, 8, 12)) return e;
            }
        }
    return 0;
}

static const uint8_t *stop_at(uint32_t en, const struct move *m, uint32_t area)
{
    return area > 15 ? 0 : by_start("AR4S", en, m->origin, area);
}

/* GU's move setup at 0x8f15c (r4 = the enemy, r5 = the destination +0x73f6, r0 = its vptr), before it asks vt+0x470
 * whether the destination is the next area: 1 = yes (the direct path 0x8f170, MID_EXIT), 0 = GU's own question */
int area4u_direct_c(uint32_t *regs)
{
    uint32_t en = regs[R4], dest = regs[R5], area, r;
    struct move *m;
    if (!en || dest > 15) return 0;
    area = FIELD(uint8_t, en, EN_AREA_NOW);
    r = FIELD(uint8_t, en, EN_REASON);
    if (area > 15 || area == dest) return 0;
    m = move_of(en, 0);
    if (m && m->passing && m->dest == dest && m->reason == r) return 0;     /* a move passing this area */
    if (!by_start("AR4D", en, area, 16)) return 0;
    if (log_ok())
        logf("area4u: em %x (reason %u) goes from area %u straight to area %u (4U op 03 kind 6)",
             FIELD(uint16_t, en, EN_ID), r, area, dest);
    return 1;
}

/* GU's transfer at 0xb5e74 (r4 = the enemy, r5 = its area byte, already the area entered): 1 = the move ends here
 * (GU's "arrived" path, MID_EXIT), 0 = GU's own test (the move goes on while +0x73f9 is not this area) */
int area4u_keep_c(uint32_t *regs)
{
    uint32_t en = regs[R4], area, keep;
    struct move *m;
    if (!en || !regs[R5]) return 0;
    area = *(const uint8_t *)(uintptr_t)regs[R5];
    keep = FIELD(uint8_t, en, EN_KEEP);
    if (keep == 255 || keep == area) return 0;                  /* GU ends the move here anyway */
    m = move_of(en, 0);
    if (m && m->reason == FIELD(uint8_t, en, EN_REASON) && m->dest == FIELD(uint8_t, en, EN_DEST) &&
        stop_at(en, m, area)) {
        m->passing = 0;
        if (log_ok())
            logf("area4u: em %x (reason %u, from %u to %u) stops in area %u, a stay area on the way (4U op 03 kind 2)",
                 FIELD(uint16_t, en, EN_ID), m->reason, m->origin, m->dest, area);
        return 1;
    }
    if (m) m->passing = 1;                                       /* the next setup goes on with this move */
    return 0;
}

/* Round 2 (2026-12-08; side-session notes gu-hooks-round2.md, C unless marked): GU's own steps after the exit that
 * 4U does not take. 4U's route end (0x930264) stands the monster on its entry own point facing w10, changes the area
 * (0x918a30) and plays no action in the new area (0x918454). */

/* the pick of the move that just changed area (the area left -> the area now), 0 = none with a 4U entry */
static const uint8_t *arrived(uint32_t en)
{
    struct pick *p = cached(en, FIELD(uint8_t, en, EN_LEFT), FIELD(uint8_t, en, EN_AREA_NOW));
    return p && p->e && (p->e[6] & AR_ENTRY) ? p->e : 0;
}

/* type 2 after the transfer (0x8f7c0, r4 = the enemy): GU walks in to its own walk-in record (0xb4808 + kind 1 = 2/32
 * turn + walk); on a 4U entry it stands at 4U's point: GU's own phase-2 finish 0x8f71c at once (MID_EXIT) */
int area4u_arrive_c(uint32_t *regs)
{
    uint32_t en = regs[R4];
    const uint8_t *e;
    if (!en || !(e = arrived(en))) return 0;
    if (log_ok())
        logf("area4u: em %x arrived in area %u at 4U's point, no walk-in (4U 0x930264)", FIELD(uint16_t, en, EN_ID),
             FIELD(uint8_t, en, EN_AREA_NOW));
    return 1;
}

/* type 4 at the dig (0x906c4, r4 = the enemy): GU's burrowed walk-out to its variant-2 far point; on a 4U exit (route
 * step 0) 4U changes the area there: GU's own "no far point" path 0x90854 (phase 64 -> 0x96208, MID_EXIT) */
int area4u_dig_far_c(uint32_t *regs)
{
    uint32_t en = regs[R4];
    if (!en || !area4u_walk_exit(en)) return 0;
    if (log_ok())
        logf("area4u: em %x area %u -> %u: no burrowed walk-out, changes area at 4U's exit", FIELD(uint16_t, en, EN_ID),
             FIELD(uint8_t, en, EN_AREA_NOW), FIELD(uint8_t, en, EN_NEXT));
    return 1;
}

/* type 9 after its dive (0x91d58, r4 = the enemy): GU places it from its own entry record and adds two burrowed legs;
 * on a 4U entry GU's own "no entry record" branch 0x91e80 (phase 64 -> 0x96208: 4U's entry, kind 5 emerge, MID_EXIT) */
int area4u_dig9_c(uint32_t *regs)
{
    uint32_t en = regs[R4];
    struct pick *p;
    if (!en) return 0;
    p = cached(en, FIELD(uint8_t, en, EN_AREA_NOW), FIELD(uint8_t, en, EN_NEXT));
    if (!p || !p->e || !(p->e[6] & AR_ENTRY) || p->type != 9) return 0;
    if (log_ok())
        logf("area4u: em %x area %u -> %u: emerges at 4U's entry point (no GU entry legs)", p->id, p->from, p->to);
    return 1;
}

/* type 3 at the dig (0x8fbf4, r4 = the enemy; always 0 = GU's code goes on): GU aims the dig along its exit record's
 * angle +0xba20 (vt+0x404); 4U digs on its route toward the next step below the dig step (branch rule as step_next) */
int area4u_dig_aim_c(uint32_t *regs)
{
    uint32_t en = regs[R4], x, tag;
    struct pick *p;
    const uint8_t *r, *rec, *st;
    int j;
    if (!en || !(rec = FIELD(const uint8_t *, en, EN_RECORD))) return 0;
    p = cached(en, FIELD(uint8_t, en, EN_AREA_NOW), FIELD(uint8_t, en, EN_NEXT));
    if (!p || !p->e || p->e[AR_WAY] != WAY_DIG_AT || !(r = walk_rec(p->e)) || !(x = r[8])) return 0;
    tag = (r + AW_HEAD + x * AW_STEP)[17];
    for (j = (int)x - 1; j > 0; j--) {
        uint32_t t = (r + AW_HEAD + (uint32_t)j * AW_STEP)[17];
        if (!t || t == tag) break;
    }
    st = r + AW_HEAD + (uint32_t)j * AW_STEP;
    FIELD(float, en, EN_ANGLE_TO) = spots4u_atan2_deg(FIELD(float, st, 0) - FIELD(float, rec, REC_POS_X),
                                                      FIELD(float, st, 8) - FIELD(float, rec, REC_POS_X + 8)) *
                                    0.017453292f;
    if (log_ok())
        logf("area4u: em %x area %u -> %u digs toward 4U's route step %d", p->id, p->from, p->to, j);
    return 0;
}

/* types 5 / 6 after the transfer, before the landing (0x95fb0, r4 = the enemy): GU lands it from above at 4U's point
 * (kind 16); it faces 4U's arrival direction (S: the landing does not turn; GU has no way to skip the landing) */
int area4u_leap_yaw_c(uint32_t *regs)
{
    uint32_t en = regs[R4];
    const uint8_t *e, *rec;
    if (!en || !(e = arrived(en)) || FIELD(uint16_t, e, AR_YAW) == YAW_NONE ||
        !(rec = FIELD(const uint8_t *, en, EN_RECORD)))
        return 0;
    FIELD(uint32_t, rec, REC_YAW) = FIELD(uint16_t, e, AR_YAW);
    return 0;
}
