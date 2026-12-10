/* em021_01_shots.c: Emerald Congalala's own 4U shots on GU Congalala's shell family 161 (em021_00_shell00). C = read
 * in code / data, S = strong, G = guess. 4U = MH4U v1.1, GU = MHGU 1.4. The study: the side-session notes'
 * emerald-shells.md (section numbers below), the data: tools/shots_em021_01.py.
 *
 * 4U (C): Congalala's class uEm017 posts the gas clouds through 0x72d7f4(this, kind, flag, s0, s1) -> uShell036 and
 * the dung through 0x72a314(this, mode) -> uShell001; for em 18 it posts gas kinds GU's family 161 lacks (2: 7/23; 4:
 * 7/62, 7/64, 7/65; 5: 7/63; 6: the death gas with work+1 == 4; 1 / 4 at s0 0.65 / s1 0.7: 7/20 / 7/65), the blobs
 * uShell003 77 / 78 with gas 2 / 5, two side balls (yaw +-spread) with every dung ball and a 3-ball fan (mode 2) at
 * frame 33 of 7/0 / 7/1 (work+0x19 == 1). GU's class (C): family 161 kinds 0, 1, 3 (dung modes 0 / 1 / 3), 10 (4U
 * gas 1), 11 (gas 3), 14 (gas 9); dd2cc0 preloads 161..163 for every variant; GU posts kind 10 only in 7/4 / 7/61's
 * twin dd7a78 for r5 0 and 7/18's dd81e8 for r2 1, the death gas dd2b44 never for variant 1.
 * Here:
 *  0. The swap (core module/shellswap.c): every family-161 request whose owner is he takes his copy (GU's 15 kinds
 *     byte for byte + kinds 15..23, tools/shots_em021_01.py; found by file ID), so GU's own posts of his keep their
 *     kinds and the posts below name the new ones. A Congalala next to him keeps GU's family.
 *  1. 7/20 / 7/65 (GU dd7f84 = 4U 0x7287c4(1 / 2), which GU calls with no mode, C): at its step change after the
 *     first motion (dd8180, `mov r0, r4; movw r1, #0x209`, r4 = this) 4U posts gas 1 / 4 at s0 0.65, s1 0.7: kinds
 *     20 / 21 (the scaled copies; S: 4U's s0 scales speed and hit size, s1 the effect, C for speed / effect).
 *  2. 7/64 (GU dd81e8(1, 2) = 4U 0x728ae8(1, 2)): GU posts for r2 1 only (dd834c); at dd8340 (`mov r0, r4; movw
 *     r1, #0x20b`; r5 = r2) his r2 2 posts gas 4 = kind 17.
 *  3. 7/23 / 7/62 / 7/63 (GU dd7a78 = 4U 0x72855c): GU's frame-110 gate (dd7b3c `cmp r5, #1; cmpne r6, #2`) posts
 *     kind 10 for (0, 0) / (1, 0) only. dd7ad0 (`movw r0, #0x1428; mov r7, r4`; r4 = this, r5 = r2, r6 = mode; r5 is
 *     read only by that gate once the step byte is 2, C): his r5 := 0 at step 2, so GU's post runs; dd7b7c (`ldr r0,
 *     [pc, #0xe0]; str r4, [r1, #0xc]`, r1 = the request with its kind already stored) rewrites the kind: 7/23 gas 2
 *     (16), 7/62 gas 4 (17), 7/63 gas 5 (18); 7/4 keeps 10. With gas 2 / 5 the blob 22 / 23 (4U's uShell003 77 / 78
 *     at 10 frames of the cloud's flight ahead: the kind's own offset, tools/shots_em021_01.py).
 *  4. The death gas (GU dd2b44, slot 168 = 4U's, C): GU's variant test at dd2b88 (`movw r0, #0xb5f5; ldrb r0, [r4,
 *     r0]`, r4 = this, r5 = &[this+0xcac0]) ends it for variant 1. For him the rest of GU's variant-0 path: at the
 *     motion end work+0x1a++ and kind 11 (4U gas 3), or 19 (gas 6) when work+1 == 4; MID_EXIT dd2c5c. (4U also asks
 *     for motion 0x30f, which GU's variant-0 path does not: GU's, kept, S.)
 *  5. The dung: GU's dd8418 posts kind {0, 1, -, 3}[mode] at dd8538 (mode by action: 7/10 0, 7/11 1, 7/73 3); at
 *     dd853c (`mov r0, r4; mov r1, #0`, r4 = this) his two side balls of the same kind with yaw +-45 / +-45 / +-10
 *     degrees. The yaw: the shell's float +0x15f0 (degrees, added to the owner's yaw by vtable slot 91 0x3fa930 at its
 *     setup, C), which Congalala's param reader (ddbf34) never writes: hook at ddc1f4 (`movw r6, #0x161c; str r0,
 *     [r4, r6]`, r4 = the new shell) writes the pending yaw of our own post (S: the reader runs inside 0x48c4f0).
 *  6. The fan: 4U 0x7281a0 (7/0, 7/1; GU dd7890) at frame 33 of step 2 for em 18, flag 0, work+0x19 == 1: three
 *     kind-15 balls (mode 2: elevation 30, yaw 0 / +-30). GU has no frame-33 block: hook at dd79e4 (`vmov.f32 s0,
 *     #30; mov r0, r4`; r4 = this; the flag r6 is not in regs: 4U's flag 0 = 7/0 / 7/1, by action; d0..d7
 *     saved by the trampoline).
 * Sounds: GU's gas / dung sounds are tied to its PEL records (S); his tied SE list (sound\pts\em\em021_01u,
 * tools/effects_em021_01.py) maps the new gas effects to 4U's entries 201 / 207 / 210 (= GU 143 / 146 kept, S). The
 * side balls sound like the centre ball and the blobs (22 / 23) have no sound (DEVIATION). Multiplayer: every machine runs
 * GU's handlers and posts its own shells, as 4U (no net test in its posts, C) and GU. Logs: "ecport:". */
#include <stdint.h>
#include "game.h"
#include "util.h"
#include "alloc.h"
#include "port.h"
#include "shellswap.h"
#include "em021_01.h"

enum { R0, R1, R2, R3, R4, R5, R12, LR };

#define FAM00        161u        /* GU family em021_00_shell00 (dd2cc0, C) */
#define FID_00       EC_SHELL00_FILE   /* his copy's def (em021_01.h; asserted by tools/shots_em021_01.py) */
enum { K_GAS1 = 10, K_DEATH = 11, K_DUNG2 = 15, K_GAS2 = 16, K_GAS4 = 17, K_GAS5 = 18, K_GAS6 = 19,
       K_GAS1_S = 20, K_GAS4_S = 21, K_BLOB77 = 22, K_BLOB78 = 23 };

typedef int (*at_frame_t)(void *self, float frame);
#define atFrame        FN(at_frame_t, 0xb0a30)          /* [4U 0x941dbc] */

/* ---- 0. the swap */
static uint32_t ec_fid(uint32_t id) { return id == FAM00 ? FID_00 : 0; }
static int ec_any(uint32_t id) { return id == FAM00; }
const struct shellswap em021_01_shellswap = { EMERALD_CONGALALA_EM_ID, "ec", ec_fid, ec_any };

/* GU's family-161 request as dd8418 / dd2b44 build it (C): cSetupParamEmBase00 (48 B, 0x3f94a8(48, 16)), +4 161, +8
 * the kind, +0xc the owner, +0x10 the zero vector, +0x1c 0, +0x20 the vector at 0x1627640, +0x2c 0, +0x2e 0xffff;
 * 0x48c4f0(*0x1892550, param, 0, 0) (Red Khezu's post00) */
typedef void *(*param00_alloc_t)(uint32_t size, uint32_t align);
#define param00Alloc   FN(param00_alloc_t, 0x3f94a8)
typedef void (*shell_request_t)(void *mgr, void *param, uint32_t a, uint32_t b);
#define shellRequest   FN(shell_request_t, 0x48c4f0)
#define GU_SHELL_MGR   (*(void **)MAIN(0x1892550))
#define VT_PARAM00     MAIN(0x17554e8)
#define VEC_ZERO       MAIN(0x191e850)
#define VEC_PARAM20    MAIN(0x1627640)

static int s_yaw_set;            /* 5: the pending side-ball yaw of our own post */
static float s_yaw;

static void post161(void *self, uint32_t kind, int yaw_set, float yaw, const char *what)
{
    void *mgr = GU_SHELL_MGR;
    uint8_t *p = mgr ? param00Alloc(48, 16) : 0;
    if (!p) return;
    const uint32_t *zv = (const uint32_t *)VEC_ZERO, *v20 = (const uint32_t *)VEC_PARAM20;
    FIELD(uint32_t, p, 0x0) = VT_PARAM00;
    FIELD(uint32_t, p, 0x4) = FAM00;
    FIELD(uint32_t, p, 0x8) = kind;
    FIELD(void *, p, 0xc) = self;
    for (int i = 0; i < 3; i++) FIELD(uint32_t, p, 0x10 + 4 * i) = zv[i];
    FIELD(uint32_t, p, 0x1c) = 0;
    for (int i = 0; i < 3; i++) FIELD(uint32_t, p, 0x20 + 4 * i) = v20[i];
    FIELD(uint8_t, p, 0x2c) = 0;
    FIELD(uint16_t, p, 0x2e) = 0xffff;
    s_yaw_set = yaw_set;
    s_yaw = yaw;
    shellRequest(mgr, p, 0, 0);
    s_yaw_set = 0;
    static uint32_t s_n;
    if (++s_n <= 60) logf("ecport: %s: family %u kind %u%s", what, FAM00, kind, yaw_set ? " (side ball)" : "");
}

/* ---- 1. 7/20 / 7/65: GU's dd7f84 for both (em021_01_moves.c), 4U's post at its step change (hook em021_01_fart
 * 0xDD8180) */
void ec_fart(void *self, uint32_t mode)
{
    (void)mode;                 /* the post comes from the hook below, by action number */
    FN(void (*)(void *), 0xDD7F84)(self);
}

int em021_01_fart_c(uint32_t *regs)
{
    void *self = (void *)regs[R4];
    if (!ec_ours(self) || FIELD(uint8_t, self, EN_ACT_CAT) != 7) return 0;
    uint8_t a = FIELD(uint8_t, self, EN_ACT_NUM);
    if (a == 20) post161(self, K_GAS1_S, 0, 0.0f, "7/20 step change (4U gas 1 x0.65)");
    else if (a == 65) post161(self, K_GAS4_S, 0, 0.0f, "7/65 step change (4U gas 4 x0.65)");
    return 0;
}

/* ---- 2. 7/64 (hook em021_01_gas64 0xDD8340) */
int em021_01_gas64_c(uint32_t *regs)
{
    void *self = (void *)regs[R4];
    if (!ec_ours(self) || regs[R5] != 2) return 0;
    post161(self, K_GAS4, 0, 0.0f, "7/64 step change (4U gas 4)");
    return 0;
}

/* ---- 3. 7/23 / 7/62 / 7/63 (hooks em021_01_gas23 0xDD7AD0, em021_01_gaskind 0xDD7B7C) */
int em021_01_gas23_c(uint32_t *regs)
{
    void *self = (void *)regs[R4];
    if (!ec_ours(self) || FIELD(uint8_t, self, EN_ACT_CAT) != 7 || ec_step(self) != 2) return 0;
    uint8_t a = FIELD(uint8_t, self, EN_ACT_NUM);
    if (a == 23 || a == 63) regs[R5] = 0;
    return 0;
}

int em021_01_gaskind_c(uint32_t *regs)
{
    void *self = (void *)regs[R4];
    uint8_t *p = (uint8_t *)regs[R1];
    if (!ec_ours(self) || !p || FIELD(uint8_t, self, EN_ACT_CAT) != 7) return 0;
    uint8_t a = FIELD(uint8_t, self, EN_ACT_NUM);
    uint32_t k = a == 23 ? K_GAS2 : a == 62 ? K_GAS4 : a == 63 ? K_GAS5 : K_GAS1;
    FIELD(uint32_t, p, 0x8) = k;
    static uint32_t s_n;
    if (++s_n <= 40) logf("ecport: 7/%u frame 110: kind %u", a, k);
    if (k == K_GAS2 || k == K_GAS5)     /* the blob with it (4U 0x663c58, the same frame) */
        post161(self, k == K_GAS2 ? K_BLOB77 : K_BLOB78, 0, 0.0f, "blob with gas 2 / 5");
    return 0;
}

/* ---- 4. the death gas (hook em021_01_death 0xDD2B88, MID_EXIT 0xDD2C5C) */
int em021_01_death_c(uint32_t *regs)
{
    void *self = (void *)regs[R4];
    if (!ec_ours(self)) return 0;
    uint8_t *w = FIELD(uint8_t *, self, EC_WORK);
    if (w && isMotionEnd(self) == 1) {
        w[0x1a]++;
        post161(self, w[1] == 4 ? K_GAS6 : K_DEATH, 0, 0.0f, "death gas");
    }
    return 1;
}

/* ---- 5. the side balls (hooks em021_01_dung 0xDD853C, em021_01_yaw 0xDDC1F4) */
int em021_01_dung_c(uint32_t *regs)
{
    void *self = (void *)regs[R4];
    if (!ec_ours(self) || FIELD(uint8_t, self, EN_ACT_CAT) != 7) return 0;
    uint8_t a = FIELD(uint8_t, self, EN_ACT_NUM);
    uint32_t kind;
    float spread;
    if (a == 10) { kind = 0; spread = 45.0f; }
    else if (a == 11) { kind = 1; spread = 45.0f; }
    else if (a == 73) { kind = 3; spread = 10.0f; }
    else return 0;
    post161(self, kind, 1, spread, "dung side ball +");
    post161(self, kind, 1, -spread, "dung side ball -");
    return 0;
}

#define SH_YAW   0x15f0          /* float degrees: slot 91 0x3fa930's answer (flag bit 2 clear), C */
int em021_01_yaw_c(uint32_t *regs)
{
    if (!s_yaw_set) return 0;
    uint8_t *sh = (uint8_t *)regs[R4];
    FIELD(float, sh, SH_YAW) = s_yaw;
    return 0;
}

/* ---- 6. the fan at frame 33 of 7/0 / 7/1 (hook em021_01_fan 0xDD79E4) */
int em021_01_fan_c(uint32_t *regs)
{
    void *self = (void *)regs[R4];
    if (!ec_ours(self) || FIELD(uint8_t, self, EN_ACT_CAT) != 7) return 0;
    uint8_t a = FIELD(uint8_t, self, EN_ACT_NUM);
    if (a != 0 && a != 1) return 0;     /* flag 0: 7/0, 7/1; 7/69 = (0, 1) has none (4U 0x72b1a0, C) */
    uint8_t *w = FIELD(uint8_t *, self, EC_WORK);
    if (!w || w[0x19] != 1 || !atFrame(self, 33.0f)) return 0;
    post161(self, K_DUNG2, 0, 0.0f, "fan centre (mode 2)");
    post161(self, K_DUNG2, 1, 30.0f, "fan +30");
    post161(self, K_DUNG2, 1, -30.0f, "fan -30");
    return 0;
}
