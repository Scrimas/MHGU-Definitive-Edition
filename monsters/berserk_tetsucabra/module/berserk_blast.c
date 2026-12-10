/* berserk_blast.c: Berserk Tetsucabra's blasts = 4U uShell003 subtypes 196 / 197 / 198. C = read in code, S = strong,
 * G = guess.
 *
 * 4U (C): uShell003 (0xc544d0 init, 0xc54b04 per frame; monsters/dalamadur/module/dala_shell003.c has the reading): its
 * attack = record 0x101f230 + 40 sub armed with 0x101ddcc [2 sub + 1] / [2 sub], effect table 0x101dfcc[sub] at the
 * shell with scale 0x1021a08[sub], sound 0x101e7c4[sub] (kind 2: at the shell, 0x312484); it ends when the record's
 * window is over (or at age 200). Its subtypes:
 *   196: the hot rock's hit blasts (0x75a490, ten frames after a hit on part 7) and the rolling boulder's (4U uShell033
 *        0xc80680, berserk_boulder.c): power 40, window 0 + 12, sphere r 200, arm 5 / 8, qe011_000 mask 1 scale 1.0,
 *        sound 217;
 *   197: the rolling boulder kind 2's end (0xc80470 -> 0x663220) and the lava lump's burst 27 (uShell013 0xc665b8): power
 *        80, window 0 + 12, r 800, arm 31 / 2, no effect (table entry -1), sound 222 and then 240 (0xc54fe4..0xc55010,
 *        same point); its attack scale starts at 0x1021a08[197] 1.0 x 0.25 (0xc549f8) and grows by dt x 0.075 to 1.0;
 *   198: kind 3's end (0xc804a0) and burst 28 (0xc665e8): power 80, window 0 + 12, r 400, arm 31 / 2, NO effect
 *        (0x101dfcc[198] = 0xffff; until 0.3.6 the port posted qe011_000 at 0.5 there, which 4U does not), sound 217;
 *        scale 0.5 grown by dt x 0.05 to 1.0 (0xc548e8, 0xc54d68).
 *   254: the lying rock's blast (4U uShell033 kind 6 0xc8044c -> 0x663220, from 0.3.6): power 60, window 0 + 12, type 31,
 *        volume 137 = sphere r 400, arm 31 / 2 (0x101ddcc [509] / [508]), no effect (0x101dfcc[254] = 0xffff), sound 217
 *        (0x101e7c4[254]); its attack scale +0x17c = 0x1021a08[254] = 0.5, grown in the frame (0xc54d68..0xc54dc4, C):
 *        age up to 2 kept, then + dt * 0.05 up to 1.0, from age 12 1.0. GU (S): the same float is attack slot +0x14, the
 *        last argument of slot 80 (bt_arm), read as the volume's size factor.
 *   (status byte 9 in all of them, as its blast attacks 50..55.)
 * GU (C): no uShell003: a class of berserk_shell.c (Dalamadur's way), HDS entries BT_HDS_003_* of its family.
 * The hot rock's hits (berserk_rock.c): GU's four hit functions (the twins of 4U's 0xbe9c64; tools/match4u.py did not
 * pair them) hold the contact point at hit info +0x20 and call the monster's slot 190 right before the damage receiver
 * 0x9d6f8; hooks there note the point, part 7's damage counter (rec+0x488 + 14) tells the part. One blast per hit at
 * the contact point, as 4U; 4U's skip of hit byte +0x66 = 2 without +0x8 bit 3 is kept (S: the hit info has 4U's
 * layout). A counter rise without a noted hit (GU's fifth damage path 0x175300) takes the rock's glowing spot.
 * Multiplayer: each machine posts the blasts of its own monster's frames, as GU's own shells (no net send).
 * All addresses through MAIN / FN. Logs: "btport: blast". */
#include <stdint.h>
#include "game.h"
#include "util.h"
#include "alloc.h"
#include "berserk_shell.h"

#define B_SUB    (BT_F_CLASS + 0x00)   /* u16 subtype */
#define B_STATE  (BT_F_CLASS + 0x02)   /* u8 1 active, 2 done */
#define B_ARMED  (BT_F_CLASS + 0x03)   /* u8 1: GU armed its hit (attack +5 tells the window) */
#define B_AGE    (BT_F_CLASS + 0x04)
#define B_EFX    (BT_F_CLASS + 0x08)
#define B_FULL   (BT_F_CLASS + 0x0c)   /* float: GU's attack scale after arming (4U's 1.0) */
#define B_SIZE   (BT_F_CLASS + 0x10)

/* scale = 4U +0x17c at init (0: untouched, no growth), rate = its growth per frame (0xc54e3c 0.075 / 0xc54e40 0.05) */
typedef struct { uint16_t sub; uint8_t hds, arm_a, arm_b; uint16_t efx, snd, snd2; float end, scale, rate; } blast_t;
static const blast_t k_blast[] = {
    {196, BT_HDS_003_196, 5, 8, 9101, 217, 0, 12.0f, 0.0f, 0.0f},      /* CODE_FX 9101: qe011_000 mask 1, scale 1.0 */
    {197, BT_HDS_003_197, 31, 2, 0, 222, 240, 12.0f, 0.25f, 0.075f},
    {198, BT_HDS_003_198, 31, 2, 0, 217, 0, 12.0f, 0.5f, 0.05f},
    {254, BT_HDS_003_254, 31, 2, 0, 217, 0, 12.0f, 0.5f, 0.05f},
};
#define ATK_SCALE (BT_SH_ATK0 + 0x14)   /* 4U +0x17c */

static const blast_t *blast_of(uint32_t sub)
{
    for (uint32_t i = 0; i < sizeof k_blast / sizeof k_blast[0]; i++)
        if (k_blast[i].sub == sub) return &k_blast[i];
    return 0;
}

static int b_setup(void *self)
{
    const blast_t *b = blast_of(FIELD(uint16_t, self, B_SUB));
    if (!b) return 0;
    for (int i = 0; i < 3; i++) FIELD(uint32_t, self, BT_SH_ANGLES + 4 * i) = 0;   /* 4U: the request's zero angles */
    FIELD(uint8_t, self, B_STATE) = 1;
    FIELD(float, self, B_AGE) = 0.0f;
    void *owner = bt_owner(self);
    const float *pos = &FIELD(float, self, BT_SH_POS);
    int armed = bt_arm(self, b->hds, b->arm_a, b->arm_b);
    FIELD(uint8_t, self, B_ARMED) = armed ? 1 : 0;
    /* 0xc548e8: +0x17c = 0x1021a08[sub]. GU's arm (slot 80 0x43b51c -> 0x4a2790, 0x4a28dc..) writes attack +0x14 from
     * its resource and ignores the float argument (C, the reviewer 2026-12-07): times the value GU leaves there, after
     * arming, as Dalamadur's dala_shell005.c */
    FIELD(float, self, B_FULL) = FIELD(float, self, ATK_SCALE);
    if (b->scale > 0.0f) FIELD(float, self, ATK_SCALE) *= b->scale;
    if (b->efx) FIELD(void *, self, B_EFX) = bt_efx_on(owner, b->efx, self);
    bt_snd(owner, b->snd, pos, FIELD(uint8_t, self, BT_SH_AREA));
    if (b->snd2) bt_snd(owner, b->snd2, pos, FIELD(uint8_t, self, BT_SH_AREA));   /* 4U 0xc55000: 197's second sound */
    static uint32_t s_n;
    if (++s_n <= 40)
        logf("btport: blast %u (uShell003 %u) at %d %d %d area %u: hit %s, efx %x, scale %d/1000 (GU %d/1000), grow %d/1000, sound %u+%u",
             FIELD(uint32_t, self, BT_F_SERIAL), b->sub, (int32_t)pos[0], (int32_t)pos[1], (int32_t)pos[2],
             FIELD(uint8_t, self, BT_SH_AREA), armed ? "armed" : "none", (uint32_t)FIELD(void *, self, B_EFX),
             (int32_t)(FIELD(float, self, ATK_SCALE) * 1000.0f), (int32_t)(FIELD(float, self, B_FULL) * 1000.0f),
             (int32_t)(b->rate * 1000.0f), b->snd, b->snd2);
    return 1;
}

static void b_end(void *self, const char *why)
{
    static uint32_t s_n;
    if (++s_n <= 40) logf("btport: blast %u end: %s", FIELD(uint32_t, self, BT_F_SERIAL), why);
    FIELD(uint8_t, self, B_STATE) = 2;
    bt_end(self);
}

static void b_frame(void *self)          /* 4U 0xc54b04 */
{
    if (FIELD(void *, self, B_EFX) && !bt_efx_alive(FIELD(void *, self, B_EFX))) FIELD(void *, self, B_EFX) = 0;
    if (FIELD(uint8_t, self, B_STATE) != 1) return;
    const blast_t *b = blast_of(FIELD(uint16_t, self, B_SUB));
    float *age = &FIELD(float, self, B_AGE);
    float dt = FIELD(float, self, BT_SH_DT);
    if (!bt_owner(self)) { b_end(self, "owner gone"); return; }     /* 4U base move 0x9aae58, before the frame */
    *age += dt;                                                       /* 0xc54b20 */
    if (FIELD(uint8_t, self, B_ARMED) ? !bt_window_on(self) : (b && *age >= b->end)) {   /* 0xc54b88: attack +0x16d */
        b_end(self, "attack window over");
        return;
    }
    if (*age >= 200.0f) { b_end(self, "age 200"); return; }
    if (b && b->scale > 0.0f) {                  /* 0xc54d68: grows to 1.0 (= GU's value after arming) */
        float *k = &FIELD(float, self, ATK_SCALE), full = FIELD(float, self, B_FULL);
        if (*age > 12.0f) *k = full;
        else if (*age > 2.0f) *k += dt * b->rate * full;
        if (*k > full) *k = full;
    }
}

static void b_kill(void *self)           /* 4U 0xc5598c: the effect goes */
{
    bt_efx_stop(FIELD(void *, self, B_EFX));
    FIELD(void *, self, B_EFX) = 0;
}

static bt_cls_t s_cls = {.name = "uShellBerserk003", .size = B_SIZE, .setup = b_setup, .frame = b_frame, .kill = b_kill};

/* posted by a shell (4U 0xc80440 / 0xc80680: the posting shell's own area +0x130, not the monster's: a lying rock
 * blows up 8 s after landing, when the monster may be elsewhere) */
int berserk_blast3_area(void *owner, const float *pos, uint32_t sub, uint32_t area)
{
    if (!BT_IS(owner) || !pos || !blast_of(sub)) return 0;
    void *shell = bt_shell_new(&s_cls);
    if (!shell) return 0;
    FIELD(uint16_t, shell, B_SUB) = (uint16_t)sub;
    return bt_shell_start(shell, owner, pos, 0, area, "blast");
}

int berserk_blast3(void *owner, const float *pos, uint32_t sub)
{
    if (!BT_IS(owner) || !pos || !blast_of(sub)) return 0;
    void *shell = bt_shell_new(&s_cls);
    if (!shell) return 0;
    FIELD(uint16_t, shell, B_SUB) = (uint16_t)sub;
    return bt_shell_start(shell, owner, pos, 0, FIELD(uint8_t, owner, BT_SH_AREA), "blast");
}

/* the hot rock's (berserk_rock.c): 4U 0x661c5c(mgr, this, 1, 196, pos, ..) from 0x75a490 */
int berserk_blast_post(void *self, const float *pos) { return berserk_blast3(self, pos, 196); }

/* ---- 7/13's tremor (from 0.3.6, C): 4U 0x74de00 step 1 frame 26 posts uShell005 kind 5 at its position (W+0x198) with
 * scale 0.4 (0x661d18; em 92 excepted), then the camera shake; GU 0xf60ae4 has the shake only. uShell005 5 (ctor 0xc59944,
 * init 0xc59698, frame 0xc598d0): +0x270 = size factor (0x923fc8 = GU 0xbecf0) x 0.4; life 100; record 5 of 0x1025bc8
 * (window 0 + 10, power 0, attack type 18 = a tremor, sphere r 600 -> 240 x size) armed 5 / 2 (kinds 5 / 9 / 13), attack
 * scale +0x17c = +0x270; no effect, no sound; ends when its window ends, its life runs out or its owner is gone. Here: the
 * attack scale times GU's value after arming (as dala_shell005.c). Hook berserk_slam at 0xf60ba8 (the shake's call, frame
 * 26 crossed), returns 0: GU's shake follows, as 4U's post-then-shake. Until 0.3.5 only the camera shook. ---- */
typedef float (*size_factor_t)(void *self);
#define sizeFactor   FN(size_factor_t, 0xbecf0)
#define T_STATE  (BT_F_CLASS + 0x00)
#define T_LIFE   (BT_F_CLASS + 0x04)
#define T_SCALE  (BT_F_CLASS + 0x08)
#define T_SIZE   (BT_F_CLASS + 0x10)

static void t_end(void *self, const char *why)
{
    static uint32_t s_n;
    if (++s_n <= 30) logf("btport: tremor %u end: %s", FIELD(uint32_t, self, BT_F_SERIAL), why);
    FIELD(uint8_t, self, T_STATE) = 2;
    bt_end(self);
}

static int t_setup(void *self)           /* 0xc59698 */
{
    FIELD(uint8_t, self, T_STATE) = 1;
    FIELD(float, self, T_LIFE) = 100.0f;
    int armed = bt_arm(self, BT_HDS_005_5, 5, 2);
    FIELD(float, self, ATK_SCALE) *= FIELD(float, self, T_SCALE);
    const float *p = &FIELD(float, self, BT_SH_POS);
    static uint32_t s_n;
    if (++s_n <= 30) logf("btport: tremor %u (uShell005 5) at %d %d %d area %u: hit %s, scale %d/1000", FIELD(uint32_t, self, BT_F_SERIAL),
                          (int32_t)p[0], (int32_t)p[1], (int32_t)p[2], FIELD(uint8_t, self, BT_SH_AREA), armed ? "armed" : "none",
                          (int32_t)(FIELD(float, self, ATK_SCALE) * 1000.0f));
    return 1;
}

static void t_frame(void *self)          /* 0xc598d0 */
{
    if (FIELD(uint8_t, self, T_STATE) != 1) return;
    float *life = &FIELD(float, self, T_LIFE);
    *life -= FIELD(float, self, BT_SH_DT);
    if (!bt_owner(self)) { t_end(self, "owner gone"); return; }
    if (!bt_window_on(self)) { t_end(self, "attack window over"); return; }
    if (*life <= 0.0f) t_end(self, "life out");
}

static bt_cls_t s_cls005 = {.name = "uShellBerserk005", .size = T_SIZE, .setup = t_setup, .frame = t_frame, .kill = 0};

int berserk_slam_c(uint32_t *regs)
{
    void *self = (void *)regs[4];
    if (!BT_IS(self)) return 0;
    uint8_t *rec = FIELD(uint8_t *, self, EN_RECORD);
    void *shell = bt_shell_new(&s_cls005);
    if (!shell) return 0;
    FIELD(float, shell, T_SCALE) = sizeFactor(self) * 0.4f;   /* 0xc59a24..0xc59a30 */
    bt_shell_start(shell, self, &FIELD(float, rec, REC_POS_X), &FIELD(uint32_t, rec, REC_ANGLES), FIELD(uint8_t, self, BT_SH_AREA),
                   "tremor");
    return 0;
}
