/* berserk_boulder.c: Berserk Tetsucabra's charged boulders = 4U uShell033 kinds 2..5 and their explosion 4U uShell013
 * subtypes 27 / 28 (em 91 only). C = read in code, S = strong, G = guess (monsters/berserk_tetsucabra/notes/plan.md).
 *
 * The posts (C): 4U slot 47 0x75a9b4, event kind 7: ids 119 / 137 (0x75ad8c) for em 91: kind 5 when the tusk count
 * (0x94741c(this, 0) = GU 0x9d428) is 3 or more, else kind 4, at its position + (0, 0, 675 / 900) * its scale
 * (0x911cb4 = GU speedFactor) turned by its x, z and yaw angles (0xaad560 / 0xaad5fc / 0xaad5b0, W+0x1a8 / 0x1b0 /
 * 0x1ac = GU rec+0x50 / 0x58 / 0x54), then the held rock state 0x759b84 (= GU 0xf5be3c: rec+0x1bb |= 2, W+4 = 60,
 * 0xbabb8(this, 5, 5), W+8 = 1); id 139 (0x75b0c0, em 91 only): kind 2 (count below 3, 900) or 3 (675), turned by the
 * yaw only, then the same rock state (0x75b1c8 -> 0x75b28c -> 0x759b84). 118 / 135 / 136 / 138 (0x75b28c): the rock
 * state alone; the id tables 0x75acec (116..123) and 0x75ad28 (125..139) (C, read 2026-12-07). The request (0x662594 -> class 33): owner, kind, position, its angles (W+0x1a8..).
 * GU (C): slot 129 0xf5b104, kind 7: ids 80..255 by table 0xf5b2ec; 118, 119, 135..139 all go to 0xf5be3c (the rock state),
 * then 0xf5be78 (GU's version of 4U's every-event rock check, sound 213), then 0xf5bf48: 137 / 119 post GU's shell16
 * (this+0xcad0), 139 nothing. Here: the entry hook berserk_ev (0xF5B104) notes (this, kind, id); berserk_ev_state
 * (0xF5BE3C) posts 139's boulder and lets GU's rock state run, which GU's table 0xf5b2ec gives 118, 119, 135..139 as 4U
 * does (until 0.3.4 it was skipped for 136 / 138 / 139 on a misreading of 0x75b28c); berserk_ev_post
 * (0xF5BF48, exit 0xF5C094) posts 119 / 137's instead of GU's shell16. A normal Tetsucabra keeps GU's code.
 *
 * uShell033 for kinds 2..5 (C: set-up 0xc7f76c, frame 0xc7fb70, kill 0xc808e0; 4U shell base 0x9aae2c runs the attack
 * update before the state function):
 *   set-up: timer T (+316) = 59 (kinds 2, 4) / 60 (3, 5), stage +0xf3 = 1, phase +0xf2 = 0; the ground under it
 *     (0x2bad24 from y + 400 to y - 400) or it ends at once; y = ground + kind record +16 (350 / 200) * 0.25; T2 (+624)
 *     = 310 for kinds 2 / 3; its effect (group 67 = its own em091 EFLs) 10 (kinds 2 / 4) / 11 (3 / 5), mask 1, on the
 *     shell (+0x26c); sound 220 (em 91; 208 for the Tetsucabra's kinds).
 *   every frame: its effect gone -> end; owner gone -> end.
 *   phase 0, stage 1: T runs out -> stage 0, T = 11, effect 10 / 11 again on the shell with mask 2 (kinds 2 / 3) or 4
 *     (kinds 4 / 5), not kept. stage 0: T runs out -> phase 1, T = 0x102e9cc[kind] (290 / 290 / 43 / 43), its attack
 *     (records 0x102e7d0 + 40 * {8, 10, 4, 5}, volumes 0x102e79c, arm 23 / 2), its hurt volume (0xbdc1f8 with the
 *     kind record, below), camera shake 5 at it (0xbfd568, in the player's area); kinds 4 / 5: the hurt volume off
 *     again and the end (+0xf1 = 2: the attack is checked on the next frame, then the kill); kinds 2 / 3: its effect
 *     replaced by 10 / 11 mask 8 with offset (0, 253.5, -166.5) / (0, 125, -35).
 *   phase 1 (em 91): phase 2 at once.
 *   phase 2 (kinds 2 / 3): T runs out -> phase 3, its hurt volume off, effect 20 / 21 (mask -1) at its effect's position, its effect killed,
 *     uShell003 197 / 198 at it (berserk_blast.c), camera shake 1. Else it rolls: speed along its yaw (the T left of 290:
 *     kind 2 7.3654 for 26 frames, 2.9412 to 43, then 0; kind 3 2.7778 for 27, 2.1875 to 43, then 0), position += speed
 *     * dt, on the ground (y + 0.25 * radius); a hit on its hurt volume -> a hit-blast slot (0xc80680: timer 10, the hit
 *     point; uShell003 196 there); T2 runs out (stage 0) -> stage 1, sound 221 (its fuse).
 *   phase 3: ends when its attack's time (+448) is over (here: attack slot 0 inactive, S).
 *   kill: kinds 4 / 5 post uShell013 27 / 28 (0x663d18) at it + (0, 253.5, -166.5) / (0, 125, -35) turned by its z,
 *     x and yaw angles; its effect killed.
 * uShell013 27 / 28 (C: set-up 0xc63c10, frame 0xc646d4, ctor 0xc669f0): resource (67, 26 / 27) = em091_026 / 027,
 *   the effect on the shell (mode 1); its y snapped to the ground first (0xc63e70..0xc63ef8: 0x2b96e4 from y + 500 down
 *   to y - 500, +0x104 = the ground found; C, constants 0xc63ff0 = 500.0), then y + 341 / 175 (0xc64094; C); timer +624 = 120 (x 0.6 when W+0x1cc / 0x1cd = 7 / 136: left
 *   out, G); its attack: records 0x102a3a8 - 800 + 40 * {16, 17} (power 60 / 40, window 0 + 99, sphere r 400 / 200,
 *   arm 31 / 2); angles the boulder's; no joint (+0x274 = 255); per frame: owner gone or dead -> end, the timer out ->
 *   end; its velocity step 0xc64e3c (C): speed +320.. = table 0x10bb61c + 12 * sub (filled at 0xd371dc..0xd371f8:
 *   27 = (0, 0, 6.25), 28 = (0, 0, 3.75)), factors +336.. = table 0x10bb7fc + 12 * sub (0xd373cc..0xd373e8: (0, 0, 1.01) /
 *   (0, 0, 1.008)); per frame position += its yaw (+0x114) turn of (0, 0, v * dt * f^(dt^2 / 2)), then v *= f^dt: it
 *   rolls straight ahead, a little faster every frame; the ground (0xc65298..0xc6553c: from y + 400 to y - 400, then
 *   y = ground + 341 / 175), none found: y kept; a wall between the last and the new point, both + 50 (0xc65590, mask
 *   32) -> x / z at the hit, end. Its end 0xc66394 (C, at the timer's end and at a wall): effect (67, 20 / 21) =
 *   em091_020 / 021 at its point (table 0x102a53c + 8 * sub) and uShell003 197 / 198 there (0xc665ac / 0xc665dc,
 *   0x663220), the rolling boulder's burst. Until 0.3.4 it stood still and ended without both (the user's test
 *   2026-12-07, tusks broken: "it only spins very fast where it was dug up and vanishes, no hit, no blast").
 * Its hurt volume (C): 4U 0xbdc1f8(this + 0x200, 0x102e780[kind], 2, this, 0) = GU 0x169b08 (the same stores: +5, +0xc,
 *   +0x10, +0x30.., +0x36, +0x3c), which GU's uShell base calls in 0x4a2240(this, i, flag) with the def's bodydata i;
 *   GU's shells hold it at +0x1518 (ctor 0x1699bc: +6 = 255, +0x20 a point) and test +0x151e != 255 for a hit (GU
 *   0x41af40, 0x426f5c, 0x46096c, ...), as 4U tests +0x206. Its family is GU's boulder shell16's with 4U's kind records
 *   as bodydata 00 / 01 (tools/build_berserk_arc.py blast_family). S: the hit point at +0x20 (4U +544 = its +0x20).
 * The 4U camera shake 0xbfd568(mgr, id, pos) is GU 0x49eac(owner, id, pos, 0) (S).
 * Multiplayer: every machine runs its monster's events and posts its own boulders, as GU's shell16 (no net send).
 * All addresses through MAIN / FN. Logs: "btport: boulder". */
#include <stdint.h>
#include "game.h"
#include "util.h"
#include "alloc.h"
#include "berserk_shell.h"

enum { R0, R1, R2, R3, R4, R5, R12, LR };

#define REC(self)        FIELD(uint8_t *, self, EN_RECORD)
#define EN_WORK          0xcac0
#define PART_COUNT(p, k) (FN(uint32_t (*)(void *, uint32_t), 0x9d428)((p), (k)))
typedef void (*rock_state_t)(void *self, uint32_t a, uint32_t b);

/* ---- uShellBerserk033 (4U uShell033 kinds 2..5) ---- */
#define K_KIND   (BT_F_CLASS + 0x00)   /* u8 [+0xfd] */
#define K_PHASE  (BT_F_CLASS + 0x01)   /* u8 [+0xf2] */
#define K_STAGE  (BT_F_CLASS + 0x02)   /* u8 [+0xf3] */
#define K_DONE   (BT_F_CLASS + 0x03)   /* u8: 1 ending, 2 end on the next frame (after GU's move checked its attack) */
#define K_T      (BT_F_CLASS + 0x04)   /* float [+316] */
#define K_T2     (BT_F_CLASS + 0x08)   /* float [+624] */
#define K_EFX    (BT_F_CLASS + 0x0c)   /* its effect [+0x26c] */
#define K_PLACED (BT_F_CLASS + 0x10)   /* u8: its set-up ran through [4U +0xf3 != 2] */
#define K_SLOT_T (BT_F_CLASS + 0x14)   /* float[4]: hit-blast timers [+632] */
#define K_SLOT_P (BT_F_CLASS + 0x24)   /* float[4][3]: their points [+648, 16 B each] */
#define K_EFX2   (BT_F_CLASS + 0x54)   /* the second look (mask 2 / 4), 4U: not kept but on the shell */
#define K_SIZE   (BT_F_CLASS + 0x58)

/* by kind 2..5 (index kind - 2) */
static const float k_t0[4] = {59.0f, 60.0f, 59.0f, 60.0f};            /* 0xc7fa60 / 0xc7fa64 */
static const float k_t1[4] = {290.0f, 290.0f, 43.0f, 43.0f};          /* 0x102e9cc */
static const float k_rad[4] = {350.0f, 200.0f, 350.0f, 200.0f};       /* 0x102e780 -> +16 */
static const uint8_t k_hds[4] = {BT_HDS_033_2, BT_HDS_033_3, BT_HDS_033_4, BT_HDS_033_5};
static const uint16_t k_efx_start[4] = {9104, 9108, 9104, 9108};      /* CODE_FX: em091_010 / 011, mask 1 */
static const uint16_t k_efx_lit[4] = {9105, 9109, 9106, 9110};        /* mask 2 (kinds 2 / 3), 4 (4 / 5) */
static const uint16_t k_efx_roll[2] = {9107, 9111};                   /* mask 8 with its offset (kinds 2 / 3) */
static const uint16_t k_efx_end[2] = {9112, 9113};                    /* em091_020 / 021, mask -1, at a point */
static const float k_kill_off[2][3] = {{0.0f, 253.5f, -166.5f}, {0.0f, 125.0f, -35.0f}};   /* 0xc80b9c.. (kinds 4 / 5) */
static const float k_roll_off[2][3] = {{0.0f, 253.5f, -166.5f}, {0.0f, 125.0f, -35.0f}};   /* 0xc80298.. (kinds 2 / 3) */

/* pos + off turned by its z, x and yaw angles (4U 0xc80948..0xc80a24) */
static void at_offset(void *self, const float *o, float *out)
{
    float off[3] = {o[0], o[1], o[2]};
    const uint32_t *ang = &FIELD(uint32_t, self, BT_F_ANG);
    bt_rot_z(off, ang[2]);
    bt_rot_x(off, ang[0]);
    bt_rot_y(off, ang[1]);
    for (int c = 0; c < 3; c++) out[c] = FIELD(float, self, BT_SH_POS + 4 * c) + off[c];
}

static int berserk013_post(void *owner, uint32_t sub, const float *pos, const uint32_t *ang);

static void k_end(void *self, const char *why)
{
    static uint32_t s_n;
    if (++s_n <= 40) logf("btport: boulder %u kind %u end: %s", FIELD(uint32_t, self, BT_F_SERIAL), FIELD(uint8_t, self, K_KIND), why);
    FIELD(uint8_t, self, K_DONE) = 1;
    bt_end(self);
}

/* kind 6, its thrown rock lying on the ground (berserk_throw.c posts it where the flying rock lands; 4U 0xc7f76c, C):
 * the ground from y + 400 down to y - 400 or nothing; y = ground + 200 * 0.25; em091_028 on it (CODE_FX 9119: offset
 * (0, 50, 0), mask -1); T2 = 44; sound 218; T = 54 (phase 0 sets 240) */
static void k_frame(void *self);

static int k6_setup(void *self)
{
    void *owner = bt_owner(self);
    float *pos = &FIELD(float, self, BT_SH_POS);
    uint8_t hit = 0;
    float y0 = pos[1], y = bt_ground(self, pos, &hit);
    if (!hit) {
        static uint32_t s_n;
        if (++s_n <= 10) logf("btport: boulder kind 6: no ground under %d %d %d, not placed", (int32_t)pos[0], (int32_t)pos[1], (int32_t)pos[2]);
        return 0;
    }
    pos[1] = FIELD(float, self, BT_SH_POS2 + 4) = y + 200.0f * 0.25f;
    /* 4U's shell keeps the request's angles (+0x110.., the flight's at landing, ctor 0xc80bac): its look on it and the
     * end burst's point (its effect's offset turned by them) use the same angles */
    for (int c = 0; c < 3; c++) FIELD(uint32_t, self, BT_SH_ANGLES + 4 * c) = FIELD(uint32_t, self, BT_F_ANG + 4 * c) & 0xffffu;
    FIELD(float, self, K_T) = 54.0f;
    FIELD(uint8_t, self, K_STAGE) = 0;
    FIELD(uint8_t, self, K_PHASE) = 0;
    FIELD(float, self, K_T2) = 44.0f;
    FIELD(void *, self, K_EFX) = bt_efx_on(owner, 9119, self);
    bt_snd(owner, 218, pos, FIELD(uint8_t, self, BT_SH_AREA));
    FIELD(uint8_t, self, K_PLACED) = 1;
    static uint32_t s_n;
    if (++s_n <= 30)
        logf("btport: boulder %u kind 6 (lying rock) at %d %d %d (landed at y %d, ground %d) area %u, efx %x, sound 218",
             FIELD(uint32_t, self, BT_F_SERIAL), (int32_t)pos[0], (int32_t)pos[1], (int32_t)pos[2], (int32_t)y0, (int32_t)y,
             FIELD(uint8_t, self, BT_SH_AREA), (uint32_t)FIELD(void *, self, K_EFX));
    k_frame(self);                       /* 4U: the frame runs at once (phase 0: T 240, shake 5 in the set-up's frame) */
    return 1;
}

static int k_setup(void *self)           /* 0xc7f76c */
{
    uint32_t kind = FIELD(uint8_t, self, K_KIND), i = kind - 2;
    if (kind == 6) return k6_setup(self);
    if (i > 3) return 0;
    void *owner = bt_owner(self);
    float *pos = &FIELD(float, self, BT_SH_POS);
    uint8_t hit = 0;
    float y0 = pos[1], y = bt_ground(self, pos, &hit);
    if (!hit) {
        static uint32_t s_n;
        if (++s_n <= 10) logf("btport: boulder kind %u: no ground under %d %d %d, not placed", kind, (int32_t)pos[0], (int32_t)pos[1], (int32_t)pos[2]);
        return 0;
    }
    pos[1] = FIELD(float, self, BT_SH_POS2 + 4) = y + k_rad[i] * 0.25f;
    FIELD(float, self, K_T) = k_t0[i];
    FIELD(uint8_t, self, K_STAGE) = 1;
    FIELD(uint8_t, self, K_PHASE) = 0;
    FIELD(float, self, K_T2) = kind <= 3 ? 310.0f : 0.0f;
    FIELD(void *, self, K_EFX) = bt_efx_on(owner, k_efx_start[i], self);
    bt_snd(owner, 220, pos, FIELD(uint8_t, self, BT_SH_AREA));
    FIELD(uint8_t, self, K_PLACED) = 1;
    static uint32_t s_n;
    if (++s_n <= 30)
        logf("btport: boulder %u kind %u placed at %d %d %d (point y %d, ground %d, angles %x %x %x) area %u, efx %x, sound 220",
             FIELD(uint32_t, self, BT_F_SERIAL), kind, (int32_t)pos[0], (int32_t)pos[1], (int32_t)pos[2], (int32_t)y0, (int32_t)y,
             FIELD(uint32_t, self, BT_F_ANG), FIELD(uint32_t, self, BT_F_ANG + 4), FIELD(uint32_t, self, BT_F_ANG + 8),
             FIELD(uint8_t, self, BT_SH_AREA), (uint32_t)FIELD(void *, self, K_EFX));
    return 1;
}

static int tdown(void *self, float *t)      /* 4U 0x9aad4c: 1 once it is at or below 0 */
{
    if (*t > 0.0f) {
        *t -= FIELD(float, self, BT_SH_DT);
        if (*t > 0.0f) return 0;
    }
    *t = 0.0f;
    return 1;
}

static void k_roll(void *self, uint32_t kind)   /* 0xc804ec..0xc8064c: kinds 2 / 3 while T runs */
{
    float t = FIELD(float, self, K_T), v = 0.0f;
    if (kind == 2) { if (t >= 290.0f - 43.0f) v = t < 290.0f - 26.0f ? 2.9412f : 7.3654f; }
    else if (t > 290.0f - 43.0f) v = t <= 290.0f - 27.0f ? 2.1875f : 2.7778f;
    float vel[3] = {0.0f, 0.0f, v};
    bt_rot_y(vel, FIELD(uint32_t, self, BT_F_ANG + 4));
    float *pos = &FIELD(float, self, BT_SH_POS), dt = FIELD(float, self, BT_SH_DT);
    for (int c = 0; c < 3; c++) {
        FIELD(float, self, BT_SH_POS2 + 4 * c) = pos[c];
        pos[c] += vel[c] * dt;
    }
    pos[1] = bt_ground(self, pos, 0) + k_rad[kind - 2] * 0.25f;
}

/* 0xc80680 (em 91, phase 2): a hit on its hurt volume (+0x206 not 255) takes the first free of four slots (timer 10, the
 * hit point +544); each slot at its end posts uShell003 196 there (0x661c5c, scale 1.0), the hot rock's blast */
static void k_slots(void *self, void *owner)
{
    float *t = &FIELD(float, self, K_SLOT_T), *p = &FIELD(float, self, K_SLOT_P);
    if (FIELD(uint8_t, self, BT_SH_HURT + 6) != 255) {
        for (uint32_t k = 0; k < 4; k++)
            if (t[k] == 0.0f) {
                t[k] = 10.0f;
                for (int c = 0; c < 3; c++) p[3 * k + c] = FIELD(float, self, BT_SH_HURT + 0x20 + 4 * c);
                static uint32_t s_n;
                if (++s_n <= 30) logf("btport: boulder %u hit (by %u): blast slot %u at %d %d %d", FIELD(uint32_t, self, BT_F_SERIAL),
                                      FIELD(uint8_t, self, BT_SH_HURT + 6), k, (int32_t)p[3 * k], (int32_t)p[3 * k + 1],
                                      (int32_t)p[3 * k + 2]);
                break;
            }
    }
    for (uint32_t k = 0; k < 4; k++)
        if (t[k] > 0.0f && tdown(self, &t[k])) berserk_blast3_area(owner, &p[3 * k], 196, FIELD(uint8_t, self, BT_SH_AREA));
}

static void k_frame(void *self)          /* 0xc7fb70 */
{
    if (FIELD(uint8_t, self, K_DONE) == 2) { k_end(self, "explodes (uShell013)"); return; }
    if (FIELD(uint8_t, self, K_DONE)) return;
    uint32_t kind = FIELD(uint8_t, self, K_KIND), i = kind - 2;
    void *owner = bt_owner(self), *eff = FIELD(void *, self, K_EFX);
    float *pos = &FIELD(float, self, BT_SH_POS);
    uint32_t area = FIELD(uint8_t, self, BT_SH_AREA);
    if (eff && !bt_efx_alive(eff)) { FIELD(void *, self, K_EFX) = 0; k_end(self, "its effect ended"); return; }
    if (!owner) { k_end(self, "owner gone"); return; }
    switch (FIELD(uint8_t, self, K_PHASE)) {
    case 0:
        if (kind == 6) {                              /* 0xc7fc6c: T 240 (0x102e9cc[6]), shake 5 */
            FIELD(uint8_t, self, K_PHASE) = 1;
            FIELD(float, self, K_T) = 240.0f;
            bt_quake(owner, self, 5, pos);
            return;
        }
        if (FIELD(uint8_t, self, K_STAGE) == 1 && tdown(self, &FIELD(float, self, K_T))) {
            FIELD(uint8_t, self, K_STAGE) = 0;
            FIELD(float, self, K_T) = 11.0f;
            FIELD(void *, self, K_EFX2) = bt_efx_on(owner, k_efx_lit[i], self);
        }
        if (FIELD(uint8_t, self, K_STAGE) == 0 && tdown(self, &FIELD(float, self, K_T))) {
            FIELD(uint8_t, self, K_PHASE) = 1;
            FIELD(float, self, K_T) = k_t1[i];
            int armed = bt_arm(self, k_hds[i], 23, 2);
            bt_hurt_on(self, (kind - 2) & 1);       /* 0xbdc1f8(+0x200, 0x102e780[kind], 2, this, 0); +0x236 |= 1 */
            bt_quake(owner, self, 5, pos);
            static uint32_t s_n;
            if (++s_n <= 30) logf("btport: boulder %u kind %u charged: attack %s, shake 5", FIELD(uint32_t, self, BT_F_SERIAL), kind,
                                  armed ? "armed" : "none");
            if (kind >= 4) {                          /* 0xc7fe40: its hurt volume off at once, +0xf1 = 2: one more attack check */
                bt_hurt_off(self);
                FIELD(uint8_t, self, K_DONE) = 2;
                return;
            }
            void *roll = bt_efx_on(owner, k_efx_roll[i], self);
            bt_efx_kill(FIELD(void *, self, K_EFX));    /* 0xc7ff9c: 0xc470dc, then the new one */
            FIELD(void *, self, K_EFX) = roll;
        }
        return;
    case 1:
        FIELD(uint8_t, self, K_PHASE) = 2;
        if (kind == 6) bt_hurt_on(self, BT_BDD_ROCK);   /* 0xc80084: 0xbdc1f8(+0x200, 0x102e724, 2, this, 0) */
        return;
    case 2:
        if (tdown(self, &FIELD(float, self, K_T))) {
            FIELD(uint8_t, self, K_PHASE) = 3;
            bt_hurt_off(self);                        /* 0xc801c4 */
            void *e = FIELD(void *, self, K_EFX);
            static const float k6_off[3] = {0.0f, 50.0f, 0.0f};   /* kind 6: em091_028's offset (0xc7fa90) */
            if (e) {   /* 4U: at its effect's position (0xd00cc0) = its point + the record's offset (S) */
                float ep[3];
                at_offset(self, kind == 6 ? k6_off : k_roll_off[i], ep);
                bt_efx_at(owner, kind == 6 ? 9120 : k_efx_end[i], ep);   /* kind 6: (67, 17) = em091_017 (0xc8030c) */
                bt_efx_kill(e);
                FIELD(void *, self, K_EFX) = 0;
            }
            uint32_t sub = kind == 6 ? 254 : kind == 2 ? 197 : 198;   /* kind 6: 0xc8044c */
            berserk_blast3_area(owner, pos, sub, area);
            bt_quake(owner, self, 1, pos);
            static uint32_t s_n;
            if (++s_n <= 30) logf("btport: boulder %u kind %u bursts at %d %d %d (uShell003 %u, shake 1)",
                                  FIELD(uint32_t, self, BT_F_SERIAL), kind, (int32_t)pos[0], (int32_t)pos[1], (int32_t)pos[2], sub);
            return;
        }
        if (kind <= 3) k_roll(self, kind);
        k_slots(self, owner);
        if (FIELD(uint8_t, self, K_STAGE) == 0 && tdown(self, &FIELD(float, self, K_T2))) {
            FIELD(uint8_t, self, K_STAGE) = 1;
            bt_snd(owner, 221, pos, area);
        }
        return;
    default:
        if (!bt_window_on(self)) k_end(self, "done");
        return;
    }
}

static void k_kill(void *self)           /* 0xc808e0 */
{
    uint32_t kind = FIELD(uint8_t, self, K_KIND);
    if ((kind == 4 || kind == 5) && FIELD(uint8_t, self, K_PLACED)) {   /* 4U: kinds 4 / 5 at every kill after a set-up */
        float p[3];
        at_offset(self, k_kill_off[kind - 4], p);
        berserk013_post(bt_owner(self), kind == 4 ? 27 : 28, p, &FIELD(uint32_t, self, BT_F_ANG));
    }
    /* 4U kills only its own look (+0x26c, the mask-1 / mask-8 rock with the ef_em091 model). The second look (mask 2 / 4:
     * smoke, fire, chunks, no ef_em091 model) is posted at 0xc7fd68 and its handle dropped (C), so 4U cannot end it: it
     * plays out. Until 0.3.4 it was killed here too (the 2026-11-22 lump fix, S: "4U ends what it posts on it"); kinds 4 / 5
     * end one frame after their charge, so their burst was gone at once (the user's test 2026-12-07: "no explosion, the
     * rock just spins and vanishes"). The turning lump of 2026-11-22 is the main look's model, still killed here. */
    bt_efx_kill(FIELD(void *, self, K_EFX));
    FIELD(void *, self, K_EFX) = FIELD(void *, self, K_EFX2) = 0;
}

static bt_cls_t s_cls033 = {.name = "uShellBerserk033", .size = K_SIZE, .setup = k_setup, .frame = k_frame, .kill = k_kill};

static int berserk033_post(void *self, uint32_t kind, const float *pos)
{
    void *shell = bt_shell_new(&s_cls033);
    if (!shell) return 0;
    FIELD(uint8_t, shell, K_KIND) = (uint8_t)kind;
    return bt_shell_start(shell, self, pos, &FIELD(uint32_t, REC(self), REC_ANGLES), FIELD(uint8_t, self, BT_SH_AREA), "boulder");
}

/* berserk_throw.c: its thrown rock landed (4U uShell001 0xc4e1b8 -> 0x662594(mgr, owner, 6, &pos, &its angles, 0xffff)) */
int berserk_rock_lie(void *owner, const float *pos, const uint32_t *ang, uint32_t area)
{
    if (!BT_IS(owner)) return 0;
    void *shell = bt_shell_new(&s_cls033);
    if (!shell) return 0;
    FIELD(uint8_t, shell, K_KIND) = 6;
    return bt_shell_start(shell, owner, pos, ang, area, "lying rock");
}

/* ---- uShellBerserk013 (4U uShell013 subtypes 27 / 28) ---- */
#define U_SUB    (BT_F_CLASS + 0x00)
#define U_DONE   (BT_F_CLASS + 0x01)
#define U_T      (BT_F_CLASS + 0x04)
#define U_EFX    (BT_F_CLASS + 0x08)
#define U_V      (BT_F_CLASS + 0x10)   /* float [+328]: its forward speed */
#define U_SIZE   (BT_F_CLASS + 0x18)

/* f^x for f near 1 (ln f given): e^y by its series, |y| stays below 0.05 here */
static float u_pow(float lnf, float x)
{
    float y = lnf * x;
    return 1.0f + y * (1.0f + y * (0.5f + y * (1.0f / 6.0f)));
}

static void u_end(void *self, const char *why)
{
    static uint32_t s_n;
    if (++s_n <= 30) logf("btport: boulder blast %u end: %s", FIELD(uint32_t, self, BT_F_SERIAL), why);
    FIELD(uint8_t, self, U_DONE) = 1;
    bt_end(self);
}

/* 0xc66394: em091_020 / 021 at its point (9112 / 9113) and uShell003 197 / 198 there */
static void u_burst(void *self, const char *why)
{
    uint32_t sub = FIELD(uint8_t, self, U_SUB);
    void *owner = bt_owner(self);
    float *pos = &FIELD(float, self, BT_SH_POS);
    if (owner) {
        bt_efx_at(owner, sub == 27 ? 9112 : 9113, pos);
        berserk_blast3_area(owner, pos, sub == 27 ? 197 : 198, FIELD(uint8_t, self, BT_SH_AREA));
    }
    static uint32_t s_n;
    if (++s_n <= 30) logf("btport: boulder blast %u bursts at %d %d %d (uShell003 %u)", FIELD(uint32_t, self, BT_F_SERIAL),
                          (int32_t)pos[0], (int32_t)pos[1], (int32_t)pos[2], sub == 27 ? 197 : 198);
    u_end(self, why);
}

/* 0xc64e3c + 0xc65230.. for 27 / 28: one roll step; 1 when it hit a wall */
static int u_roll(void *self)
{
    uint32_t sub = FIELD(uint8_t, self, U_SUB);
    float lnf = sub == 27 ? 0.00995033f : 0.00796817f;   /* ln 1.01 / ln 1.008 */
    float *pos = &FIELD(float, self, BT_SH_POS), dt = FIELD(float, self, BT_SH_DT), v = FIELD(float, self, U_V);
    float step[3] = {0.0f, 0.0f, v * dt * u_pow(lnf, dt * dt * 0.5f)};
    bt_rot_y(step, FIELD(uint32_t, self, BT_F_ANG + 4));
    float prev[3] = {pos[0], pos[1], pos[2]};
    for (int c = 0; c < 3; c++) { FIELD(float, self, BT_SH_POS2 + 4 * c) = pos[c]; pos[c] += step[c]; }
    FIELD(float, self, U_V) = v * u_pow(lnf, dt);
    uint8_t hit = 0;
    float g = bt_ground(self, pos, &hit);
    if (hit) pos[1] = g + (sub == 27 ? 341.0f : 175.0f);
    float a[3] = {pos[0], pos[1] + 50.0f, pos[2]}, b[3] = {prev[0], prev[1] + 50.0f, prev[2]}, w[3];
    if (bt_wall(self, a, b, w)) { pos[0] = w[0]; pos[2] = w[2]; return 1; }
    return 0;
}

static int u_setup(void *self)           /* 0xc63c10 for 27 / 28 */
{
    uint32_t sub = FIELD(uint8_t, self, U_SUB);
    if (sub != 27 && sub != 28) return 0;
    void *owner = bt_owner(self);
    float *pos = &FIELD(float, self, BT_SH_POS);
    /* 4U 0xc63e70: on the ground first (from y + 500 down to y - 500), kept where none is found. The user's tests
     * 2026-11-22 and 2026-12-06 (11141, tusks broken): the lava lump turned in the air for seconds; without this snap
     * the blast stood 253.5 + 87.5 (kind 4) / 125 + 50 (kind 5) higher than 4U's. The ground search is GU's 0x183ad0
     * (= 4U 0x2bad24, the boulder's); 4U's 0x2b96e4 here differs only by its info output (S) */
    uint8_t hit = 0;
    float y0 = pos[1], g = bt_ground_w(self, pos, 500.0f, &hit);
    if (hit) pos[1] = g;
    pos[1] += sub == 27 ? 341.0f : 175.0f;
    FIELD(float, self, BT_SH_POS2 + 4) = pos[1];
    FIELD(float, self, U_T) = 120.0f;
    FIELD(float, self, U_V) = sub == 27 ? 6.25f : 3.75f;
    FIELD(void *, self, U_EFX) = bt_efx_on(owner, sub == 27 ? 9114 : 9115, self);
    int armed = bt_arm(self, sub == 27 ? BT_HDS_013_27 : BT_HDS_013_28, 31, 2);
    static uint32_t s_n;
    if (++s_n <= 30) logf("btport: boulder blast %u (uShell013 %u) at %d %d %d (posted at y %d, ground %s), hit %s, efx %x",
                          FIELD(uint32_t, self, BT_F_SERIAL), sub, (int32_t)pos[0], (int32_t)pos[1], (int32_t)pos[2], (int32_t)y0,
                          hit ? "found" : "none: kept", armed ? "armed" : "none", (uint32_t)FIELD(void *, self, U_EFX));
    return 1;
}

static void u_frame(void *self)          /* 0xc646d4 */
{
    if (FIELD(uint8_t, self, U_DONE)) return;
    if (FIELD(void *, self, U_EFX) && !bt_efx_alive(FIELD(void *, self, U_EFX))) FIELD(void *, self, U_EFX) = 0;
    if (!bt_owner(self)) { u_end(self, "owner gone"); return; }
    if (u_roll(self)) { u_burst(self, "it hit a wall"); return; }
    if (tdown(self, &FIELD(float, self, U_T))) u_burst(self, "its 120 frames are over");
}

/* 4U's kill 0xc669a4 (C): for 27 / 28 it calls its effect's vtable +0x40 at once (0xc669d4..0xc669e4), the call 0xc470dc
 * makes for an effect that does not loop, not 0xc470dc's +0x70 (S: +0x40 ends it now, +0x70 lets it run out). GU's
 * stop with "now" = 1 is that (S). Until 0.3.4 it was stopped with 0: the user's test 2026-12-07 saw the lump keep
 * turning where it burst for about 5 s */
static void u_kill(void *self)
{
    bt_efx_kill(FIELD(void *, self, U_EFX));
    FIELD(void *, self, U_EFX) = 0;
}

static bt_cls_t s_cls013 = {.name = "uShellBerserk013", .size = U_SIZE, .setup = u_setup, .frame = u_frame, .kill = u_kill};

static int berserk013_post(void *owner, uint32_t sub, const float *pos, const uint32_t *ang)
{
    if (!BT_IS(owner)) return 0;
    void *shell = bt_shell_new(&s_cls013);
    if (!shell) return 0;
    FIELD(uint8_t, shell, U_SUB) = (uint8_t)sub;
    return bt_shell_start(shell, owner, pos, ang, FIELD(uint8_t, owner, BT_SH_AREA), "boulder blast");
}

/* ---- the event hooks ---- */
static struct { void *self; uint32_t kind, id; } s_ev;

/* entry of slot 129 0xf5b104 (r0 = this, r1 = event kind, r2 = id): noted for the two hooks below */
/* The rock state's end at an action start (C, wf2/m1-m3.md): 4U 0x75aa1c runs it BEFORE its category switch (work+0x1c
 * == 1 and (time work+0x18 <= 0 or category 11) -> W+0x1c9 &= ~2, 0x936ea8(this, 5), work+0x1c = 2, request 213), and
 * starts a new state after it (0x759b84). GU runs its twin at 0xf5be78 AFTER the switch, where a rock-state start
 * (0xf5be3c: time 60 / 1.0, state 1) falls into it: an expired state followed by a new start lost the end's sound 213.
 * For it GU's own end runs here first (the same fields and calls as 0xf5be9c..0xf5beec; the manager = the literal
 * 0x8dcd00 at 0xf5c178 -> GOT 0x1838be0 -> 0x1896f5c); GU's check after the switch then sees state 2 or a new time. */
typedef void *(*snd_joint_t)(void *mgr, uint32_t id, void *owner, uint32_t joint, uint32_t area, int32_t m2);
static void rock_end_first(void *self, uint32_t cat)
{
    uint8_t *work = FIELD(uint8_t *, self, 0xcac0), *rec = REC(self);
    if (!work || !rec || FIELD(uint8_t, work, 0x8) != 1) return;
    if (cat != 11u && !(FIELD(float, work, 0x4) <= 0.0f)) return;
    FIELD(uint8_t, rec, 0x1bb) &= (uint8_t)~2u;
    FN(void (*)(void *, uint32_t), 0xbab88)(self, 5u);
    FIELD(uint8_t, work, 0x8) = 2;
    void *m = *(void **)MAIN(0x1896f5c);
    if (m) FN(snd_joint_t, 0x4efd74)(m, 213u, self, 142u, FIELD(uint8_t, self, 0x1054), -2);
    static uint32_t s_n;
    if (++s_n <= 20u) logf("btport: rock state ends before the start of %u/%u (4U 0x75aa1c order), sound 213", cat, (uint32_t)s_ev.id);
}
int berserk_ev_c(uint32_t *regs)
{
    s_ev.self = BT_IS((void *)regs[R0]) ? (void *)regs[R0] : 0;
    s_ev.kind = regs[R1];
    s_ev.id = regs[R2];
    if (s_ev.self) rock_end_first(s_ev.self, regs[R1]);
    return 0;
}

/* 4U 0x75ad8c / 0x75b0c0: position at its distance d in front, turned by its angles (all three or the yaw only) */
static void place(void *self, float d, int full, float *out)
{
    uint8_t *rec = REC(self);
    const uint32_t *ang = &FIELD(uint32_t, rec, REC_ANGLES);
    float v[3] = {0.0f, 0.0f, d * speedFactor(self)};
    if (full) { bt_rot_x(v, ang[0]); bt_rot_z(v, ang[2]); }
    bt_rot_y(v, ang[1]);
    for (int c = 0; c < 3; c++) out[c] = FIELD(float, rec, REC_POS_X + 4 * c) + v[c];
}

/* the test log's check of the place (the user's test 2026-12-06: "the rock appears far from its mouth"): its centre, its
 * mouth joint 131 (where 4U's rock in its mouth sits, 0x7591b4), the size factor and the rock's flat distance from the
 * mouth. 4U's model (em091 MOD, bind pose): joint 131 at 352 ahead of the centre, the held rock at its +(0, -230, 140),
 * so the boulder's 900 / 675 (radius 350 / 200) ahead put its near edge at about 550 / 475: at its mouth (C for the
 * numbers, S for the pose of 7/119 / 137 / 139) */
static inline float bt_sqrt(float x)
{
    float r;
    __asm__("vsqrt.f32 %0, %1" : "=t"(r) : "t"(x));
    return r;
}

static void place_log(void *self, uint32_t id, uint32_t kind, const float *p)
{
    static uint32_t s_n;
    if (++s_n > 20) return;
    uint8_t *rec = REC(self);
    float m[4] = {0.0f, 0.0f, 0.0f, 0.0f}, c[3];
    jointPos(self, 131, m);
    for (int i = 0; i < 3; i++) c[i] = FIELD(float, rec, REC_POS_X + 4 * i);
    float dx = p[0] - m[0], dz = p[2] - m[2], cx = m[0] - c[0], cz = m[2] - c[2];
    logf("btport: boulder 7/%u kind %u: centre %d %d %d, mouth %d %d %d (%d ahead), size factor %d/1000, rock at %d %d %d, "
         "%d from the mouth", id, kind, (int32_t)c[0], (int32_t)c[1], (int32_t)c[2], (int32_t)m[0], (int32_t)m[1], (int32_t)m[2],
         (int32_t)bt_sqrt(cx * cx + cz * cz), (int32_t)(speedFactor(self) * 1000.0f), (int32_t)p[0], (int32_t)p[1], (int32_t)p[2],
         (int32_t)bt_sqrt(dx * dx + dz * dz));
}

/* 0xf5be3c (GU's rock state for kind-7 ids 118, 119, 135..139): 139 posts the rolling boulder first (4U 0x75b0c0), then
 * GU's rock state runs for every id, as 4U's 0x759b84 after 0x75b28c (C). The hook's exit 0xf5be78 is no longer taken */
int berserk_ev_state_c(uint32_t *regs)
{
    (void)regs;
    void *self = s_ev.self;
    if (!self || s_ev.kind != 7 || s_ev.id != 139) return 0;
    {
        uint32_t n = PART_COUNT(self, 0u) & 0xffu, kind = n < 3u ? 2u : 3u;
        float p[3];
        place(self, kind == 2 ? 900.0f : 675.0f, 0, p);
        place_log(self, 139, kind, p);
        int ok = berserk033_post(self, kind, p);
        static uint32_t s_n;
        if (++s_n <= 20) logf("btport: boulder event 7/139: rolling kind %u (tusk count %u)%s, then GU's rock state", kind, n,
                              ok ? "" : ": not posted");
    }
    return 0;
}

/* 0xf5bf48 (GU's shell16 post for 137 / 119), exit 0xf5c094: its own boulder instead */
int berserk_ev_post_c(uint32_t *regs)
{
    (void)regs;
    void *self = s_ev.self;
    if (!self || s_ev.kind != 7 || (s_ev.id != 137 && s_ev.id != 119)) return 0;
    uint32_t n = PART_COUNT(self, 0u) & 0xffu, kind = n >= 3u ? 5u : 4u;
    float p[3];
    place(self, kind == 5 ? 675.0f : 900.0f, 1, p);
    place_log(self, s_ev.id, kind, p);
    int ok = berserk033_post(self, kind, p);
    static uint32_t s_n;
    if (++s_n <= 20) logf("btport: boulder event 7/%u: charged kind %u (tusk count %u)%s, GU's shell16 skipped", s_ev.id, kind, n,
                          ok ? "" : ": not posted");
    return 1;
}
