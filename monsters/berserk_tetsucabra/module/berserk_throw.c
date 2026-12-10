/* berserk_throw.c: Berserk Tetsucabra's thrown rocks as 4U throws them (from 0.3.6): 4U uShell001 kinds 98 / 99 (the
 * flying rock) which, landing, becomes 4U uShell033 kind 6 (the rock lying on the ground, berserk_boulder.c) and blows
 * up 240 frames later as 4U uShell003 254 (berserk_blast.c). C = read in code, S = strong, G = guess.
 *
 * Until 0.3.5 its rocks were GU's shell 0x11a (uShellEmBase00: a fixed arc that bursts at its first contact) with its
 * 4U effects swapped in (berserk_shots.c em066_01_shellswap): the look of 4U, GU's behaviour. The user's test
 * 2026-12-07: "he should throw rocks that stay on the ground and explode; never seen in MHGU". This file is 4U's.
 *
 * The throw (C, 4U 0x74b0dc step 1 frame 124 = GU 0xf61a1c's posts 0xf61ac4..0xf61fe8, every other step the same in
 * both games: motions 0x401 / 0x402, attack 13, shake at 118, turn 120..152):
 *   count n = part 0's (0x94741c(this, 0) = GU 0x9d428): n < 2 two rocks (yaw offsets 0x1000 then 0xf000), n == 2 one
 *   (0), n >= 3 none (0x74b26c..0x74b378, em 91's thresholds 2 / 3);
 *   kind = 99 for the "far" throws 7/133 / 7/134 (4U passes r2 = 1), else 98 (7/85, 7/86, 7/131, 7/132). GU passes no
 *   r2 (its callers 0xf64a1c / 0xf64a28 give r1 only): the action number this+0x73e1 tells it (C, table 0xf64634).
 *   side (r1) = 1 for 86 / 132 / 134 (GU's r9, not in the hook's registers: from the action too);
 *   start = the owner's world matrix (owner +0xb0..0xec, GU = 4U) times the local offset (side ? 343 : -343, 227, 408)
 *   (0xc4cce0 with +0x270 = 255);
 *   pitch = atan2(hand.y - target.y, horizontal) (0x568c8c), hand = rec+0x40 + rotZ rotX rotY of the offset times the
 *   size factor (0x911cb4 = GU speedFactor), target = 4U W+0x218 = GU rec+464; the request carries pitch - x angle and
 *   the ctor adds the x angle back (W+0x1c8 == 5: not added) -> the shell's x angle; yaw = rec yaw + the offset.
 * uShell001 98 / 99 (C: init 0xc4c54c case 0xc4cce0 + tail 0xc4d720, frame 0xc4d940, kill 0xc4fcf0):
 *   v0 (0, 20, 40), a (0, -0.8, 1.0) (bss 0x10ba5ec / 0x10babbc, emulated static init 0xd34794);
 *   aim point A = target + rotY(owner model yaw)(0, 0, -500 (98) / +250 (99)); d = |A - start| clamped 500..2000;
 *   h = d / 4; T = frames until 40 + 1.0 t summed covers d; g = 2h / -(T/2)^2; vy0 = -g T / 2;
 *   v = v0 (vy0 in y) turned by the pitch (x), then the yaw; a = (0, g, 1.0) turned by the yaw (a.y kept);
 *   life 144; record 55 (power 55, sphere r 200 on the shell) armed 31 / 2 and kept active (attack +0x60 = 100 every
 *   frame, 0xc4df90); trail em091_016 on the shell (CODE_FX 9102); sound 215 on it every 16 frames from frame 0.
 *   Every frame, in 4U's order: owner gone -> end; life -= dt (out: done, life 10, the frame goes on); prev = pos;
 *   floor probe (x, y - 150, z) -> (x, y + 150, z) mask 16 while falling (vy < 0) -> post the lying rock (kind 6) at
 *   its position with its angles, end (no effect, no sound: 4U posts none here); else a hunter hit (attack hit byte
 *   != 255) -> impact at its position; else move (pos += v dt + a dt^2 / 2, v += a dt) and the wall segment new -> prev
 *   mask 48, & 0x22 -> impact at the hit point; impact = em091_017 once at the point (CODE_FX 9120, world tail) +
 *   sound 218, end; the angles follow the velocity. No hurt volume (hunters cannot hit it in flight).
 *   Its kill (4U): the trail is released only for kinds 110..113, so 4U's trail runs out by itself (S); here it is
 *   stopped (GU's own rock stops its flight effect too, 0x43bcc4): a shell-attached effect must not outlive the shell.
 * Multiplayer: GU's throw runs on every machine (the action handlers are replayed) and posts locally, as GU's rocks;
 * the aim reads the local target slot, as 4U (S: small differences between machines are possible).
 * All addresses through MAIN / FN. Logs: "btport: throw". */
#include <stdint.h>
#include "game.h"
#include "util.h"
#include "alloc.h"
#include "berserk_shell.h"

enum { R0, R1, R2, R3, R4, R5, R12, LR };

void shell_snd_obj(void *owner, uint32_t id, void *obj, uint32_t area);   /* module/shell.c: 4U 0x304d3c = GU 0x4efe58 */
int berserk_rock_lie(void *owner, const float *pos, const uint32_t *ang, uint32_t area);   /* berserk_boulder.c */

#define REC(self)        FIELD(uint8_t *, self, EN_RECORD)
#define PART_COUNT(p, k) (FN(uint32_t (*)(void *, uint32_t), 0x9d428)((p), (k)))
#define REC_STATE_ID     0x1ba      /* u8 state class [4U W+0x1c8] (dala_shell001.c) */
#define UNIT_MTX         0xb0       /* float[16] world matrix, rows x / y / z / position (4U owner +0xb0..0xec) */
#define UNIT_YAW         0xfec      /* u32 the unit's model yaw (GU's twin of 4U owner +0x8d24, S) */
#define ATK_TIME         0x60       /* attack slot float: the window left [4U +0x1c0] */
#define ATK_HIT          6          /* attack slot u8: 255 = no hit [4U +0x16e] */
typedef uint32_t (*map_segment_t)(void *mgr, const float *from, const float *to, uint32_t area, float *out,
                                  void *info, uint32_t mask, uint32_t flags);
#define mapSegment       FN(map_segment_t, 0x1838fc)   /* = 4U 0x2b96e4 */
typedef uint32_t (*shell_flags_t)(void *self);
#define uShell_colFlags  FN(shell_flags_t, 0x4a2a8c)   /* = 4U 0x9aad8c */
#define COL_MGR          (*(void **)MAIN(0x21270e0))

#define F_KIND   (BT_F_CLASS + 0x00)   /* u8 98 / 99 [+0xfd] */
#define F_DONE   (BT_F_CLASS + 0x01)   /* u8 [+0xf1 == 2] */
#define F_LIFE   (BT_F_CLASS + 0x04)   /* float [+0x26c] */
#define F_SND_T  (BT_F_CLASS + 0x08)   /* float [+0x28c] */
#define F_VEL    (BT_F_CLASS + 0x0c)   /* float[3] [+0x140] */
#define F_ACC    (BT_F_CLASS + 0x18)   /* float[3] [+0x150] */
#define F_PREV   (BT_F_CLASS + 0x24)   /* float[3] [+0x120] */
#define F_EFX    (BT_F_CLASS + 0x30)   /* the trail [+0x290] */
#define F_SIZE   (BT_F_CLASS + 0x38)

static uint32_t rad_ang(float r) { return (uint32_t)(int32_t)(r * (65536.0f / 6.28318531f)) & 0xffffu; }
static float sqrt_f(float x)
{
    float r;
    __asm__("vsqrt.f32 %0, %1" : "=t"(r) : "t"(x));
    return r;
}

/* 4U 0x917620 (0xc4d9b0): gone when W+0x140 == 0 or W+0x143 >= 2 (dead / captured / leaving): the rock vanishes with
 * no lying rock. GU's stand-in, as Dalamadur's dala_shell038.c owner_ok: unit state 1 / 2 and not in actions 11/x
 * (death), 14/x (capture) or 12/255 (S) */
static int owner_ok(void *owner)
{
    if (!owner || (FIELD(uint32_t, owner, 0xc) & 7) - 1 >= 2) return 0;
    uint32_t cat = FIELD(uint8_t, owner, EN_ACT_CAT), num = FIELD(uint8_t, owner, EN_ACT_NUM);
    return !(cat == 11 || cat == 14 || (cat == 12 && num == 255));
}

static uint32_t serial(void *self) { return FIELD(uint32_t, self, BT_F_SERIAL); }

static uint8_t s_in_setup;   /* the set-up's own first frame: an end waits for the next frame (the shell is not added yet) */

static void f_end(void *self, const char *why)
{
    static uint32_t s_n;
    if (++s_n <= 40) logf("btport: throw rock %u end: %s%s", serial(self), why, s_in_setup ? " (on its next frame)" : "");
    if (s_in_setup) {                    /* its attack off now, as 4U's state change (0xc4d9c0: +0x16d 0, +0x16e 255) */
        FIELD(uint8_t, self, F_DONE) = 2;
        FIELD(uint8_t, self, BT_SH_ATK0 + 5) = 0;
        FIELD(uint8_t, self, BT_SH_ATK0 + ATK_HIT) = 255;
        return;
    }
    FIELD(uint8_t, self, F_DONE) = 1;
    bt_end(self);
}

/* 0xc4eb1c: the angles follow the velocity */
static void f_angles(void *self)
{
    const float *v = &FIELD(float, self, F_VEL);
    FIELD(uint32_t, self, BT_SH_ANGLES) = rad_ang(atan2f_gu(-v[1], sqrt_f(v[0] * v[0] + v[2] * v[2])));
    FIELD(uint32_t, self, BT_SH_ANGLES + 4) = rad_ang(atan2f_gu(v[0], v[2]));
    FIELD(uint32_t, self, BT_SH_ANGLES + 8) = rad_ang(atan2f_gu(-v[0], v[1]));
}

/* 0xc4e4c4 + 0xc4eb80 for 98 / 99 (wall or hunter): em091_017 at the point, sound 218; no follow-up (0x1019c60[k] =
 * 0xffffff00: none, no shake) */
static void f_impact(void *self, void *owner, const float *p, const char *why)
{
    bt_efx_at(owner, 9120, p);
    bt_snd(owner, 218, p, FIELD(uint8_t, self, BT_SH_AREA));
    static uint32_t s_n;
    if (++s_n <= 40) logf("btport: throw rock %u kind %u bursts (%s) at %d %d %d: em091_017, sound 218", serial(self),
                          FIELD(uint8_t, self, F_KIND), why, (int32_t)p[0], (int32_t)p[1], (int32_t)p[2]);
    f_end(self, why);
}

/* 4U slot 23 0xc4d940 for 98 / 99 */
static void f_frame(void *self)
{
    if (FIELD(uint8_t, self, F_DONE) == 2) { FIELD(uint8_t, self, F_DONE) = 1; bt_end(self); return; }
    if (FIELD(uint8_t, self, F_DONE)) return;
    void *owner = bt_owner(self);
    if (!owner_ok(owner)) { f_end(self, "owner gone, dead or captured"); return; }
    float *pos = &FIELD(float, self, BT_SH_POS), *prev = &FIELD(float, self, F_PREV);
    float *v = &FIELD(float, self, F_VEL), *a = &FIELD(float, self, F_ACC), dt = FIELD(float, self, BT_SH_DT);
    uint32_t area = FIELD(uint8_t, self, BT_SH_AREA), kind = FIELD(uint8_t, self, F_KIND);
    int timed_out = 0;
    float *life = &FIELD(float, self, F_LIFE);
    *life -= dt;
    if (*life <= 0.0f) { *life = 10.0f; timed_out = 1; }    /* 0xc4da10: state 2, the frame goes on */
    for (int c = 0; c < 3; c++) prev[c] = pos[c];            /* 0xc4df70 */
    FIELD(float, self, BT_SH_ATK0 + ATK_TIME) = 100.0f;      /* 0xc4df90 */
    void *col = COL_MGR;
    uint32_t flags = uShell_colFlags(self);
    /* 0xc4e1b8: the floor probe at its position, before this frame's move */
    float lo[4] = {pos[0], pos[1] - 150.0f, pos[2], 0.0f}, hi[4] = {pos[0], pos[1] + 150.0f, pos[2], 0.0f}, o[4] = {0, 0, 0, 0};
    if (col && mapSegment(col, lo, hi, area, o, 0, 16, flags) && v[1] < 0.0f) {
        int ok = berserk_rock_lie(owner, pos, &FIELD(uint32_t, self, BT_SH_ANGLES), area);
        static uint32_t s_n;
        if (++s_n <= 40) logf("btport: throw rock %u kind %u lands at %d %d %d -> lying rock (uShell033 kind 6)%s", serial(self),
                              kind, (int32_t)pos[0], (int32_t)pos[1], (int32_t)pos[2], ok ? "" : ": not placed");
        f_end(self, "landed");
        return;
    }
    if (FIELD(uint8_t, self, BT_SH_ATK0 + ATK_HIT) != 255) {   /* 0xc4e2fc: at its own position */
        float p[3] = {pos[0], pos[1], pos[2]};
        f_impact(self, owner, p, "hit a hunter");
        return;
    }
    float h = dt * dt * 0.5f;                                 /* 0x9ab0a0 / 0x9a94f4 */
    for (int c = 0; c < 3; c++) { pos[c] += v[c] * dt + a[c] * h; v[c] += a[c] * dt; }
    for (int c = 0; c < 3; c++) FIELD(float, self, BT_SH_POS2 + 4 * c) = prev[c];
    float np[4] = {pos[0], pos[1], pos[2], 0.0f}, pp[4] = {prev[0], prev[1], prev[2], 0.0f}, w[4] = {0, 0, 0, 0};
    uint32_t r = col ? mapSegment(col, np, pp, area, w, 0, 48, flags) : 0;
    if (r & 0x22u) {                                          /* 0xc4e2f0: a wall */
        for (int c = 0; c < 3; c++) pos[c] = w[c];
        f_impact(self, owner, pos, "hit a wall");
        return;
    }
    float *st = &FIELD(float, self, F_SND_T);                 /* 0xc4f9bc: 215 every 16 frames, from frame 0 */
    *st -= dt;
    if (*st <= 0.0f) {
        *st = 16.0f;
        shell_snd_obj(owner, 215, self, area);
    }
    f_angles(self);
    if (timed_out) f_end(self, "its 144 frames are over");
}

/* 4U init 0xc4c54c case 0xc4cce0 + tail 0xc4d720; the position and angles are the post's (the framework's set-up) */
static int f_setup(void *self)
{
    uint32_t kind = FIELD(uint8_t, self, F_KIND);
    if (kind != 98 && kind != 99) return 0;
    void *owner = bt_owner(self);
    uint8_t *rec = REC(owner);
    float *pos = &FIELD(float, self, BT_SH_POS), *v = &FIELD(float, self, F_VEL), *a = &FIELD(float, self, F_ACC);
    for (int c = 0; c < 3; c++) FIELD(float, self, F_PREV + 4 * c) = pos[c];
    const float *tg = (const float *)(rec + REC_TARGET);
    float aim[3] = {0.0f, 0.0f, kind == 98 ? -500.0f : 250.0f};      /* 0xc4d178 / 0xc4d17c */
    bt_rot_y(aim, FIELD(uint32_t, owner, UNIT_YAW));
    for (int c = 0; c < 3; c++) aim[c] += tg[c];
    float dx = aim[0] - pos[0], dy = aim[1] - pos[1], dz = aim[2] - pos[2], d = sqrt_f(dx * dx + dy * dy + dz * dz);
    if (d < 500.0f) d = 500.0f;
    if (d > 2000.0f) d = 2000.0f;
    float hgt = d * 0.25f, t = 0.0f, rest = d;
    for (int k = 0; k < 1000; k++) {                          /* 0xc4ce44 */
        rest -= 40.0f + 1.0f * t;
        if (rest < 0.0f) break;
        t += 1.0f;
    }
    float half = t * 0.5f, g = half > 0.0f ? (hgt * 2.0f) / -(half * half) : -0.8f, vy0 = -(g * half);
    v[0] = 0.0f; v[1] = vy0; v[2] = 40.0f;
    a[0] = 0.0f; a[1] = g; a[2] = 1.0f;
    const uint32_t *ang = &FIELD(uint32_t, self, BT_F_ANG);  /* x (the pitch), yaw, z = 0 */
    bt_rot_z(v, ang[2]);                                      /* 0xc4d720: roll, pitch, then yaw; a by the yaw, a.y kept */
    bt_rot_x(v, ang[0]);
    bt_rot_y(v, ang[1]);
    bt_rot_y(a, ang[1]);
    a[1] = g;
    for (int c = 0; c < 3; c++) FIELD(uint32_t, self, BT_SH_ANGLES + 4 * c) = ang[c] & 0xffffu;
    FIELD(float, self, F_LIFE) = 144.0f;                     /* 0x101b024[98 / 99] */
    FIELD(float, self, F_SND_T) = 0.0f;
    int armed = bt_arm(self, BT_HDS_001_55, 31, 2);          /* 0x9ab120(.., 0x101ae30[k] = 55, 31, 2) */
    FIELD(void *, self, F_EFX) = bt_efx_on(owner, 9102, self);   /* 0x1017980[k] = (67, 16) mask -1 = em091_016 */
    static uint32_t s_n;
    if (++s_n <= 40)
        logf("btport: throw rock %u kind %u from %d %d %d, aim %d %d %d (target %d %d %d): distance %d, %d frames, "
             "v %d %d %d /100, g %d/1000, angles %x %x, hit %s, trail %x", serial(self), kind, (int32_t)pos[0], (int32_t)pos[1],
             (int32_t)pos[2], (int32_t)aim[0], (int32_t)aim[1], (int32_t)aim[2], (int32_t)tg[0], (int32_t)tg[1], (int32_t)tg[2],
             (int32_t)d, (int32_t)t, (int32_t)(v[0] * 100.0f), (int32_t)(v[1] * 100.0f), (int32_t)(v[2] * 100.0f),
             (int32_t)(g * 1000.0f), ang[0] & 0xffffu, ang[1] & 0xffffu, armed ? "armed" : "none",
             (uint32_t)FIELD(void *, self, F_EFX));
    s_in_setup = 1;
    f_frame(self);                                            /* the init's tail call of slot 23 */
    s_in_setup = 0;
    return 1;
}

static void f_kill(void *self)
{
    bt_efx_stop(FIELD(void *, self, F_EFX));
    FIELD(void *, self, F_EFX) = 0;
}

static bt_cls_t s_cls001 = {.name = "uShellBerserk001", .size = F_SIZE, .setup = f_setup, .frame = f_frame, .kill = f_kill};

/* the post of one rock (4U 0x74b0dc frame 124 -> 0x661bec -> the ctor 0xc4fd84) */
static int throw_one(void *self, uint32_t kind, uint32_t side, uint32_t yaw_off)
{
    uint8_t *rec = REC(self);
    const float *m = &FIELD(float, self, UNIT_MTX);
    const float off[3] = {side ? 343.0f : -343.0f, 227.0f, 408.0f};   /* 0x74b3f8 / 0x74b3f4, 0x74b3ec, 0x74b3f0 */
    float start[3], hand[3] = {off[0], off[1], off[2]};
    for (int c = 0; c < 3; c++) start[c] = m[12 + c] + off[0] * m[c] + off[1] * m[4 + c] + off[2] * m[8 + c];
    const uint32_t *ra = &FIELD(uint32_t, rec, REC_ANGLES);   /* x, yaw, z */
    bt_rot_z(hand, ra[2]);
    bt_rot_x(hand, ra[0]);
    bt_rot_y(hand, ra[1]);
    float sf = speedFactor(self);
    for (int c = 0; c < 3; c++) hand[c] = FIELD(float, rec, REC_POS_X + 4 * c) + hand[c] * sf;
    const float *tg = (const float *)(rec + REC_TARGET);
    float dx = tg[0] - hand[0], dz = tg[2] - hand[2];
    uint32_t pitch = rad_ang(atan2f_gu(hand[1] - tg[1], sqrt_f(dx * dx + dz * dz)));   /* 0x568c8c */
    /* the request's +0x1a = pitch - x angle; the ctor adds the x angle back unless the state class is 5 */
    uint32_t xa = FIELD(uint8_t, rec, REC_STATE_ID) == 5 ? (pitch - ra[0]) & 0xffffu : pitch;
    uint32_t ang[3] = {xa, (ra[1] + yaw_off) & 0xffffu, 0u};
    void *shell = bt_shell_new(&s_cls001);
    if (!shell) return 0;
    FIELD(uint8_t, shell, F_KIND) = (uint8_t)kind;
    static uint32_t s_n;
    if (++s_n <= 40)
        logf("btport: throw kind %u side %u yaw +%x: hand %d %d %d (start %d %d %d), target %d %d %d, pitch %x", kind, side,
             yaw_off, (int32_t)hand[0], (int32_t)hand[1], (int32_t)hand[2], (int32_t)start[0], (int32_t)start[1],
             (int32_t)start[2], (int32_t)tg[0], (int32_t)tg[1], (int32_t)tg[2], xa);
    return bt_shell_start(shell, self, start, ang, FIELD(uint8_t, self, BT_SH_AREA), "throw rock");
}

/* hook at GU 0xf61ac4 (the frame-124 posts of 0xf61a1c; r4 = this), exit 0xf61fec (the turn + motion-end tail).
 * Not em 91: 0, GU's code runs on (the Tetsucabra keeps GU's rocks). */
int berserk_throw_c(uint32_t *regs)
{
    void *self = (void *)regs[R4];
    if (!BT_IS(self)) return 0;
    uint32_t act = FIELD(uint8_t, self, EN_ACT_NUM), cat = FIELD(uint8_t, self, EN_ACT_CAT);
    uint32_t side = act == 86 || act == 132 || act == 134, far = act == 133 || act == 134, kind = far ? 99u : 98u;
    uint32_t n = PART_COUNT(self, 0u) & 0xffu, rocks = n < 2u ? 2u : n == 2u ? 1u : 0u, got = 0;
    if (rocks == 2) {
        got += throw_one(self, kind, side, 0x1000u);
        got += throw_one(self, kind, side, 0xf000u);
    } else if (rocks == 1) {
        got += throw_one(self, kind, side, 0u);
    }
    static uint32_t s_n;
    if (++s_n <= 30) logf("btport: throw %u/%u: side %u, kind %u, tusk count %u -> %u rocks (%u posted), GU's rocks skipped",
                          cat, act, side, kind, n, rocks, got);
    return 1;
}
