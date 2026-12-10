/* em021_01_moves.c: Emerald Congalala's own 4U actions on GU's Congalala class uEm021_00 (variant 1, ID 0x115). C =
 * read in code, S = strong, G = guess. 4U = MH4U v1.1, GU = MHGU 1.4. The site map: the side-session notes'
 * emerald-4u-sites.md (4U uEm017 runs Congalala (em 17) and Emerald (em 18); GU dropped every em-18 line).
 *
 * 1. The remapper (4U 0x72c0e8(this, &cat, &act), vtable entry 0xe66544; GU twin dd1f88, C: the same table and order,
 *    GU kept the tired (0x816d0 = 4U 0x92e998) lines and the work+1 table of 7/5 / 7/88, dropped every em-18 line and
 *    4U's 7/19 / 7/20 tired lines). Entry hook at dd1f88 (`push {r4, r5, r11, lr}; ldrb r1, [r1]`; r0 = this, r1 =
 *    &cat, r2 = &act, bytes): for him, 4U's lines GU dropped (C, 4U 0x72c1d4 / 0x72c2d8 / 0x72c3c8 / 0x72c404):
 *      1/3, 1/10  not tired, work+1 == 4 -> 1/58          (tired -> 1/59: GU's line, left to GU)
 *      7/4, 7/23  not tired, work+1 == 4 -> 7/62 / 7/63   (tired -> 7/61: GU's line)
 *      7/19       tired -> 7/18; work+1 == 4 -> 7/64
 *      7/20       tired -> 7/7;  work+1 == 4 -> 7/65
 *    work = [this+0xcac0] (4U's W+0x... record, the same fields +0x01 / +0x19 / +0x1a: the site map, C). A line of
 *    his handled here returns 1 (the hook returns to the caller with the action written, as GU's own `strb r0, [r4]`
 *    at dd2148 would); anything else returns 0 and GU's remapper runs unchanged.
 * 2. The category-7 dispatcher (4U 0x72b1a0 table; GU twin dd95b0, its one caller slot 125's case 7; the action
 *    number byte this+0x73e1): GU sends 7/19..23 and 7/62..65 to the "no case" thunk dd99dc -> 0xca10c (the action
 *    would end the same frame, C). Entry hook at dd95b0 (`push {r4, r5, r6, lr}; mov r4, r0`; Crimson Fatalis'
 *    em013_06_act7 pattern): for him these actions run GU's twin of 4U's handler with 4U's arguments (C, 4U table
 *    0x72b1a0) and the hook returns 1 (back to slot 125, which goes on with its own post-step):
 *      7/19 = 4U 0x728ae8(1, 1), 7/64 = (1, 2)        -> GU dd81e8 (twin, C: 7/18 = dd81e8(1, 0))
 *      7/20 = 4U 0x7287c4(1), 7/65 = (2)              -> GU dd7f84 (twin, C: 7/7 = dd7f84(0)) + 4U's gas post
 *      7/23 = 4U 0x72855c(0, 1), 7/62 = (1, 0), 7/63 = (1, 1)   -> GU dd7a78 (twin, C: 7/4 = (0, 0), 7/61 = (2, 0))
 *    7/21 / 7/22 never come: his AI table maps them to 7/10 / 7/11 (tools/ai_em021_01.py ACT_MAP: 4U's jump table
 *    sends them to the same handler entries, C).
 * Multiplayer: the remapper runs on the machine that picks the action (the action reaches the others in the action
 * message), the dispatcher on every machine, as GU's own. All addresses through FN / MAIN. Logs: "ecport:". */
#include <stdint.h>
#include "game.h"
#include "util.h"
#include "alloc.h"
#include "port.h"
#include "em021_01.h"

enum { R0, R1, R2, R3, R4, R5, R12, LR };

#define TIRED(self)  (FN(int (*)(void *), 0x816D0)(self) == 1)

static uint8_t work1(void *self)
{
    uint8_t *w = FIELD(uint8_t *, self, EC_WORK);
    return w ? w[1] : 0;
}

/* ---- 1. the remapper (hook em021_01_remap 0xDD1F88) */
int em021_01_remap_c(uint32_t *regs)
{
    static uint32_t s_n;
    void *self = (void *)regs[R0];
    uint8_t *cat = (uint8_t *)regs[R1], *act = (uint8_t *)regs[R2];
    uint8_t c, a, to = 0;
    if (!ec_ours(self)) return 0;
    c = *cat;
    a = *act;
    if (c == 1 && (a == 3 || a == 10)) {
        if (!TIRED(self) && work1(self) == 4) to = 58;
    } else if (c == 7 && (a == 4 || a == 23)) {
        if (!TIRED(self) && work1(self) == 4) to = a == 4 ? 62 : 63;
    } else if (c == 7 && a == 19) {
        to = TIRED(self) ? 18 : work1(self) == 4 ? 64 : 0;
    } else if (c == 7 && a == 20) {
        to = TIRED(self) ? 7 : work1(self) == 4 ? 65 : 0;
    }
    if (!to) return 0;                  /* GU's remapper: its own lines, or the action as picked */
    if (++s_n <= 40) logf("ecport: remap %u/%u -> %u/%u (work+1 %u)", c, a, c, to, work1(self));
    *act = to;
    return 1;
}

/* ---- 2. the category-7 dispatcher (hook em021_01_act7 0xDD95B0) */
typedef void (*act2_t)(void *, uint32_t, uint32_t);
typedef void (*act0_t)(void *);
#define GU_7_18   0xDD81E8      /* 4U 0x728ae8 twin */
#define GU_7_7    0xDD7F84      /* 4U 0x7287c4 twin */
#define GU_7_4    0xDD7A78      /* 4U 0x72855c twin */

int em021_01_act7_c(uint32_t *regs)
{
    static uint32_t s_n;
    void *self = (void *)regs[R0];
    uint8_t a;
    if (!ec_ours(self)) return 0;
    a = FIELD(uint8_t, self, EN_ACT_NUM);
    switch (a) {
    case 19: case 64:
        FN(act2_t, GU_7_18)(self, 1, a == 19 ? 1 : 2);
        break;
    case 20: case 65:
        ec_fart(self, a == 20 ? 1 : 2);
        break;
    case 23: case 62: case 63:
        FN(act2_t, GU_7_4)(self, a == 23 ? 0 : 1, a == 62 ? 0 : 1);
        break;
    default:
        return 0;
    }
    if (++s_n <= 40) logf("ecport: 7/%u (frame, step %u)", a, ec_step(self));
    return 1;
}
