/* em004_01_moves.c: Ruby Basarios' per-frame move driver (em004_01_tick, from the class dispatcher hook in
 * monsters/black_gravios/module/em005_01_diag.c) and the hooks of his rock moves: the volley 7/75 7/76 7/82..7/85, the rock throw
 * 7/28 family (em004_01_rock_c), the charge rocks, 7/8 and 7/87, the action log. Each section names its 4U code; notes/plan.md. */
#include "em004_01.h"

/* ---- the rock volley 7/75 7/76 7/82..7/85 (0.4.4; notes/plan.md "0.4.4"). C = read in 4U code, S strong, G guess.
 * 4U (C): the cat-7 stubs 0x804f80..0x805074 call 0x803230(r1, r2): 7/75 (0, 1), 7/76 (0, 2), 7/82 (1, 1), 7/83 (1, 2), 7/84 (2, 1), 7/85 (2, 2).
 *   r1 = the turn of step 2 (+-0x2000, GU keeps it: d2d194); r2 = 1: three rocks of kind 33; r2 = 2: the rock whose number equals the action
 *   random % 3 (u16 W+0x1d2 = GU EN_ACT_SERIAL, dala_meteor.c) is kind 50. Steps (W+0x144 = GU rec+0x1a1): 0 motion 0x213; 1 when it ends:
 *   motion 532 + rock 0; 2: frame 120 of 532 rock 1; 3: motion 0x215, frame 20 rock 2. Each rock: 0x92d0d4(this, 0, slot) = GU wanderPoint
 *   (a random point +-60 degrees around him into target slot `slot`; slot 1 for rock 1, else 0), then 0x8081b0(this, kind, .., count).
 * GU (C): d2d194 runs 7/75 .. 7/85 with the same motions, steps, turn and the frame-100 attack 46, but has no r2 and no rocks (Black Gravios'
 *   dispatch check). This driver runs from the class dispatcher hook (em005_01_diag.c, d31128) before GU's handler each frame: rock 0 when
 *   step 2 is first seen (4U fires it in the frame the step turns 2: one frame later here, S).
 * Launcher 0x8081b0 (C): start = joint 0; target = slot 0 (rec+464), or slot 1 for rock number 1; flight 55 frames at acceleration (0, -2, 0):
 *   horizontal speed 14 within 800, distance / 55 below 3000, 54.2 beyond; vertical (dy + 55 * 55) / 55. It posts em039_201 at the start
 *   (on the monster at that offset; here a world record placed once, S) and the uShell012 shell, whose init case 0xc617a8 (kinds 33 / 50)
 *   keeps the world-space velocity (kind 14's init 0xc618f8 turns it by the owner's yaw). Sound 210 at joint 2: row 0x1027b00[33 / 50] =
 *   kind 14's. Multiplayer (S): every machine runs the handler and draws its own wander points, so the rocks may land apart (4U the same). */
#define VOLLEY_JOINT 0u
#define VOLLEY_TIME  55.0f
#define REC_STEP     0x1a1

static void volley_rock(void *self, uint32_t kind, uint32_t count)
{
    float p[4] = {0, 0, 0, 0}, vel[3], acc[3] = {0.0f, -2.0f, 0.0f}, dx, dy, dz, h, sp;
    const float *t;
    void *shell;
    wanderPoint(self, 0, count == 1 ? 1u : 0u);              /* 0x92d0d4(this, 0, 0 / 1) */
    t = (const float *)(FIELD(uint8_t *, self, EN_RECORD) + REC_TARGET + (count == 1 ? 16 : 0));
    jointPos(self, VOLLEY_JOINT, p);
    dx = t[0] - p[0];
    dy = t[1] - p[1];
    dz = t[2] - p[2];
    h = em004_01_vsqrt(dx * dx + dz * dz);
    sp = h <= 800.0f ? 14.0f : h >= 3000.0f ? 54.2f : h / VOLLEY_TIME;
    vel[0] = h > 0.001f ? dx / h * sp : 0.0f;
    vel[2] = h > 0.001f ? dz / h * sp : 0.0f;
    vel[1] = (dy + VOLLEY_TIME * VOLLEY_TIME) / VOLLEY_TIME;    /* dy - (a t)(t / 2), a = -2 */
    em004_01_efx_world(self, FX_LAUNCH, p);
    shell = em004_01_post_shell(self, kind, p, vel, acc, GROUP_NEW);
    if (shell) em004_01_snd_pos_joint(self);
    if (em004_01_line_ok())
        logf("rbport: volley rock %u kind %u from %d %d %d to %d %d %d (h %d): %s", count, kind, (int32_t)p[0], (int32_t)p[1], (int32_t)p[2],
             (int32_t)t[0], (int32_t)t[1], (int32_t)t[2], (int32_t)h, shell ? "posted" : "not posted");
}

/* the class dispatcher hook (em005_01_diag.c em005_01_act_c), every frame for ID 0x104, before GU's handler */
static void charge_tick(void *self);
#define questRank FN(uint32_t (*)(void), 0x49938)   /* GU 0x3a8d68(*quest mgr): tier 1 / 3 / 5 (G) (dala_ai.c) */

/* 0.5.7: a log line each time he starts an action (category / number / serial change), its own budget so a long hunt keeps the move
 * lines (`rbport: act c/n`); the quest rank tier once per quest (7/87's rocks need 5) */
#define ACT_LINES 400u
static void act_log(void *self)
{
    static void *s_self;
    static uint8_t s_cat = 0xff, s_num = 0xff;
    static uint16_t s_serial;
    static uint32_t s_lines;
    uint8_t cat = FIELD(uint8_t, self, EN_ACT_CAT), num = FIELD(uint8_t, self, EN_ACT_NUM);
    uint16_t serial = FIELD(uint16_t, self, EN_ACT_SERIAL);
    if (self == s_self && cat == s_cat && num == s_num && serial == s_serial) return;
    if (self != s_self && s_lines < ACT_LINES) {
        s_lines++;
        logf("rbport: act log for %x: quest rank tier %u", (uint32_t)self, questRank());
    }
    s_self = self, s_cat = cat, s_num = num, s_serial = serial;
    if (s_lines >= ACT_LINES) return;
    s_lines++;
    logf("rbport: act %u/%u (serial %u)", cat, num, serial);
}

void em004_01_tick(void *self)
{
    static struct { void *self; uint16_t serial; uint8_t fired, count, last; } s_v[2];
    static const uint8_t k_num[6] = {75, 76, 82, 83, 84, 85};
    uint32_t num = FIELD(uint8_t, self, EN_ACT_NUM), i, r2, step;
    uint16_t serial;
    act_log(self);                                          /* 0.5.7: one line per action he starts */
    if (FIELD(uint8_t, self, EN_ACT_CAT) != 7) return;
    charge_tick(self);                                      /* 0.5.4: the rocks of his charges (throw section below) */
    for (i = 0; i < 6 && k_num[i] != num; i++) {}
    if (i == 6) return;
    r2 = (i & 1) ? 2u : 1u;
    serial = FIELD(uint16_t, self, EN_ACT_SERIAL);
    for (i = 0; i < 2 && s_v[i].self != self; i++) {}
    if (i == 2) {                                           /* a new instance takes the slot not used last */
        i = s_v[0].self ? 1u : 0u;
        s_v[i].self = self;
        s_v[i].serial = (uint16_t)~serial;
    }
    if (s_v[i].serial != serial) {
        s_v[i].serial = serial;
        s_v[i].fired = s_v[i].count = 0;
        s_v[i].last = r2 == 2 ? (uint8_t)(serial % 3u) : 0xffu;
        if (em004_01_line_ok()) logf("rbport: volley 7/%u (r2 %u, marked rock %u)", num, r2, s_v[i].last);
    }
    step = FIELD(uint8_t *, self, EN_RECORD)[REC_STEP];
    if (step >= 2 && !(s_v[i].fired & 1)) s_v[i].fired |= 1;
    else if (step == 2 && !(s_v[i].fired & 2) && atFrame(self, 120.0f)) s_v[i].fired |= 2;
    else if (step == 3 && !(s_v[i].fired & 4) && atFrame(self, 20.0f)) s_v[i].fired |= 4;
    else return;
    volley_rock(self, s_v[i].count == s_v[i].last ? KIND_LAST : KIND_VOLLEY, s_v[i].count);
    s_v[i].count++;
}

/* ---- Basarios' rock throw 7/28 7/31 7/32 7/33 7/42 7/43 7/44 7/45 (0.5.3; notes/plan.md "0.5.3"). C = read in code, S strong, G guess.
 * 4U (C): the cat-7 jump table 0x804500 sends them to 0x8036f0(r1 variant, r2 mode): 7/28 (0, 0), 7/31 (1, 0), 7/32 (0, 1), 7/33 (1, 1),
 *   7/42 (2, 0), 7/43 (2, 1), 7/44 (3, 0), 7/45 (3, 1). Step 0: motion 0x419, count W+0x146 = 0, timer W+468 = 110; mode 1 marks rock
 *   W+0x145 = 3 + action random (W+0x1d2) % (n - 3). Step 1: each time the timer test 0xb0709c holds and count < n (n = 0xfe6a10[variant]:
 *   10 10 6 5): 0x806c94(this, kind, rows 0xfe70f4[variant], count, yaw base 0, joint 0), kind 16 for the marked rock else 14, count + 1, timer
 *   = 50; the motion's end with count >= n -> step 2, motion 0x41a; its end ends the action. The AI picks them in g1 s35 / s44 / s45 (the same
 *   for em 38 and 39), which GU emptied (`a6 ff`) like s59: the arc tool puts 4U's back (build_em004_01_arc.py cmdtbl).
 * Launcher 0x806c94 with joint 0: start = joint 0 + (0, 300, 0) (turned by W+0x1ac about Y: vertical, unchanged); row {a, b}: velocity
 *   (0, vy, vz) and acceleration (0, ay, 0) from the shot table 0xfe7104 row a = {vy, vz, ay}, turned by b << 12 (16 directions); the shell
 *   init 0xc618f8 (kinds 14 and 16) turns it again by the owner's yaw. Quest rank 4 would post kinds 25 / 26: no G quest has it (S, 4U ranks
 *   2 / 3 / 5).
 * Kind 16 = kind 14 (life 100, record 13, em039_006, sound 210) but lands with (49, 28) = em039_005, sound 212, no blast against a wall
 *   (0x10287f0[16] byte 2 = 255: mode 0; here every map hit is the ground, S) and on the ground leaves uShell032 subtype 0: em039_003 at
 *   scale 1, em039_004 when its 600 frames end.
 * GU (C): d300d0 (mode 0) / d300e4 (mode 1) -> d2d3a0, 4U's twin with the same steps, motions, counts (0x162b878 = 10 10 6 5), timers and
 *   marked index (rec+0x1a2), with no shell post. Hook at d2d500 (count < n, before `add r1, r1, #1`): r4 = this, r5 = variant, r0 = rec,
 *   r1 = count. GU's own Basarios never reaches it (its scripts are empty): ID 0x104 only. */
#define ROCK_JOINT   0u
#define ROCK_LIFT    300.0f
#define REC_MARKED   0x1a2      /* u8 [W+0x145] */

static const float k_rock_vel[3][3] = {{12.6f, 20.0f, -0.8f}, {12.6f, 12.0f, -0.8f}, {12.6f, 7.0f, -0.8f}};   /* 0xfe7104 rows 0..2 */
static const uint8_t k_rock_n[4] = {10, 10, 6, 5};                                                   /* 0xfe6a10 */
static const uint8_t k_rock_rows[4][10][2] = {                                                         /* 0xfe70f4 -> {row, yaw} */
    {{0, 0}, {1, 1}, {2, 1}, {1, 15}, {1, 0}, {0, 1}, {1, 13}, {1, 3}, {0, 15}, {2, 14}},
    {{0, 8}, {2, 10}, {0, 7}, {1, 11}, {1, 8}, {1, 5}, {1, 9}, {2, 6}, {0, 9}, {1, 6}},
    {{2, 2}, {2, 12}, {2, 4}, {2, 10}, {2, 14}, {2, 6}},
    {{2, 9}, {1, 9}, {2, 7}, {1, 7}, {1, 8}},
};

/* 0x806c94(this, kind, rows, i, yaw base 0, joint 0): from joint 0 + (0, 300, 0), velocity / acceleration of shot row a, turned by
 * b << 12 and by his yaw (shell init 0xc618f8, kinds 14 / 16) */
static void em004_01_launch_row_yaw(void *self, uint32_t kind, uint32_t a, uint32_t b, uint32_t yaw0);
static void em004_01_launch_row(void *self, uint32_t kind, uint32_t a, uint32_t b) { em004_01_launch_row_yaw(self, kind, a, b, 0); }

static void em004_01_launch_row_yaw(void *self, uint32_t kind, uint32_t a, uint32_t b, uint32_t yaw0)
{
    float p[4] = {0, 0, 0, 0}, vel[3], acc[3] = {0.0f, 0.0f, 0.0f};
    jointPos(self, ROCK_JOINT, p);
    p[1] += ROCK_LIFT;
    vel[0] = 0.0f;
    vel[1] = k_rock_vel[a][0];
    vel[2] = k_rock_vel[a][1];
    acc[1] = k_rock_vel[a][2];
    em004_01_rot_y(vel, yaw0 + (b << 12));                          /* the launcher's turn: yaw base (stack) + b << 12 */
    em004_01_rot_y(vel, FIELD(uint32_t, self, SH_ANGLES + 4));
    if (em004_01_post_shell(self, kind, p, vel, acc, GROUP_NEW)) em004_01_snd_pos_joint(self);
}

int em004_01_rock_c(uint32_t *regs)
{
    void *self = (void *)regs[R4];
    uint32_t v = regs[R5], i = regs[R1], num, mode, kind;
    const uint8_t *row;
    if (!self || FIELD(uint16_t, self, EN_ID) != RUBY_BASARIOS_EM_ID || v > 3 || i >= k_rock_n[v]) return 0;
    if (FIELD(uint8_t, self, EN_ACT_CAT) != 7) return 0;
    num = FIELD(uint8_t, self, EN_ACT_NUM);
    mode = num == 32 || num == 33 || num == 43 || num == 45;
    kind = mode && ((uint8_t *)regs[R0])[REC_MARKED] == i ? KIND_MARKED : KIND_SHOT;
    row = k_rock_rows[v][i];
    if (em004_01_line_ok())
        logf("rbport: throw 7/%u (variant %u, mode %u) rock %u of %u kind %u row %u dir %u", num, v, mode, i, k_rock_n[v], kind, row[0], row[1]);
    em004_01_launch_row(self, kind, row[0], row[1]);
    return 0;
}

/* ---- the rocks of his charges (0.5.4; notes/plan.md "0.5.4"). C = read in code, S strong, G guess.
 * 4U (C): two Basarios charge handlers have an em-39-only branch (`cmp r0, #39`, no em 38 twin) in their steps 1 and 3 (W+0x144): after
 *   the attack window's frame tests 210 (on, 0x910c6c(-1, 2)) and 300 (off, (-1, 7)), `0x941dbc(this, 300)` -> two 0x806c94(this, 14,
 *   rows, 0 / 1, yaw base 0, joint 0) = two kind-14 rocks from joint 0 + 300 up at mid range (shot row 1) to his sides.
 *   0x801458(r1, r2, r3) runs 7/1 7/2 7/34..7/37 7/62..7/67, rows 0xfe6a14[r1]: r1 0 {1, 3} {1, 5} (67.5 / 112.5 deg), r1 1 {1, 13} {1, 11};
 *   0x80184c(r1, r2) runs 7/3 7/38 7/39 7/68 7/69 7/70, rows 0xfe70b0 {1, 3} {1, 5} (both branches: 0x801650 / 0x8017c8, 0x801a44 / 0x801bd8).
 * GU (C): the twins d2afa0 (via d300a8 / d3022c) and d2b2a8 (via d300bc / d3024c) keep the steps, motions and both frame tests (210 / 300,
 *   step switch on rec+0x1a1 = W+0x144) with no em-39 branch. Driver: the class dispatcher hook (em005_01_diag.c, before GU's handler,
 *   every frame for ID 0x104), once per action serial and step, at atFrame 300 (one frame after 4U's, S, as the volley).
 * 7/8 (C): handled inline by the cat-7 dispatcher (case 0x8047a8): step 1, em 39 only (0x8047c0), at frame 80 (0x8049a4) two kind-14
 *   rocks, yaw base 12288 (stack 0x3000), joint 0, rows 0xfe70e4 {3, 13} {3, 14} (shot row 3: far lob 9 / 18 / -0.9; directions 0 and
 *   22.5 deg). GU's d2ff08 keeps the steps without it. */
#define CHARGE_FRAME 300.0f
#define LOB_NUM      8u
#define LOB_FRAME    80.0f
#define LOB_YAW0     12288u
static const uint8_t k_lob_rows[2][2] = {{3, 13}, {3, 14}};                                /* 0xfe70e4 */
/* 7/87 (C): 0x80622c (stub 0x80509c, no args), 8 steps on W+0x144. Step 4 turns toward a point: angle - his yaw (W+0x1ac) < 0x8000 ->
 *   side 1, motion 0x41c, else side 0, motion 0x41d, kept in [this+0x8d88]+0x60. Step 7 (0x8067fc): G rank only (0x69ae70 >= 5) and em 39
 *   only (0x80681c): at frame 174 (0x806948) two kind-14 rocks, yaw base 0, joint 0, rows 0xfe6a24[side]: side 0 {0, 13} {0, 11}, side 1
 *   {0, 3} {0, 5} (shot row 0: far). Then the motion's end ends the action. GU's d2f144 (stub d2fe94) keeps the steps and motions
 *   0x41c / 0x41d with no em-39 branch; the side is read back from step 4's motion. */
#define BIG_NUM      87u
#define BIG_STEP     7u
#define BIG_FRAME    174.0f
static const uint8_t k_big_rows[2][2][2] = {{{0, 13}, {0, 11}}, {{0, 3}, {0, 5}}};           /* 0xfe6a24[side] */

static const uint8_t k_charge_a[12][2] = {{1, 0}, {2, 1}, {34, 0}, {35, 0}, {36, 1}, {37, 1}, {62, 0}, {63, 1}, {64, 0}, {65, 0}, {66, 1},
                                          {67, 1}};                                     /* 7/N -> 0x801458's r1 (cat-7 stubs, C) */
static const uint8_t k_charge_b[6] = {3, 38, 39, 68, 69, 70};                              /* 7/N -> 0x80184c */
static const uint8_t k_charge_rows_a[2][2][2] = {{{1, 3}, {1, 5}}, {{1, 13}, {1, 11}}};   /* 0xfe6a14[r1] */
static const uint8_t k_charge_rows_b[2][2] = {{1, 3}, {1, 5}};                            /* 0xfe70b0 */

static void charge_tick(void *self)
{
    static void *s_self;
    static uint16_t s_serial;
    static uint8_t s_fired;                                 /* bit per step */
    static uint8_t s_side;                                  /* 7/87: 0 / 1 from step 4's motion */
    uint32_t num = FIELD(uint8_t, self, EN_ACT_NUM), i, step;
    const uint8_t (*rows)[2] = 0;
    uint16_t serial;
    uint32_t steps = (1u << 1) | (1u << 3), yaw0 = 0;
    float frame = CHARGE_FRAME;
    if (num == LOB_NUM) rows = k_lob_rows, steps = 1u << 1, frame = LOB_FRAME, yaw0 = LOB_YAW0;
    if (num == BIG_NUM) {
        serial = FIELD(uint16_t, self, EN_ACT_SERIAL);
        if (s_self != self || s_serial != serial) s_self = self, s_serial = serial, s_fired = 0, s_side = 0;
        step = FIELD(uint8_t *, self, EN_RECORD)[REC_STEP];
        if (step >= 4 && step < BIG_STEP) {
            uint32_t m = curMotion(self);
            if (m == 0x41c) s_side = 1;
            else if (m == 0x41d) s_side = 0;
        }
        if (step != BIG_STEP || (s_fired & (1u << BIG_STEP)) || questRank() < 5 || !atFrame(self, BIG_FRAME)) return;
        s_fired |= (uint8_t)(1u << BIG_STEP);
        if (em004_01_line_ok()) logf("rbport: 7/87 step 7 frame 174 (G): two far rocks, side %u", s_side);
        em004_01_launch_row(self, KIND_SHOT, k_big_rows[s_side][0][0], k_big_rows[s_side][0][1]);
        em004_01_launch_row(self, KIND_SHOT, k_big_rows[s_side][1][0], k_big_rows[s_side][1][1]);
        return;
    }
    for (i = 0; i < 12 && !rows; i++) if (k_charge_a[i][0] == num) rows = k_charge_rows_a[k_charge_a[i][1]];
    for (i = 0; i < 6 && !rows; i++) if (k_charge_b[i] == num) rows = k_charge_rows_b;
    if (!rows) return;
    serial = FIELD(uint16_t, self, EN_ACT_SERIAL);
    if (s_self != self || s_serial != serial) {
        s_self = self;
        s_serial = serial;
        s_fired = 0;
    }
    step = FIELD(uint8_t *, self, EN_RECORD)[REC_STEP];
    if (step > 7 || !(steps & (1u << step)) || (s_fired & (1u << step)) || !atFrame(self, frame)) return;
    s_fired |= (uint8_t)(1u << step);
    if (em004_01_line_ok()) logf("rbport: charge 7/%u step %u frame %d: two rocks (rows %u/%u %u/%u, yaw base %u)", num, step, (int32_t)frame,
                        rows[0][0], rows[0][1], rows[1][0], rows[1][1], yaw0);
    em004_01_launch_row_yaw(self, KIND_SHOT, rows[0][0], rows[0][1], yaw0);
    em004_01_launch_row_yaw(self, KIND_SHOT, rows[1][0], rows[1][1], yaw0);
}
