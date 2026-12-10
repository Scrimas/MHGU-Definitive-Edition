/*
 * flyin4u.c: 4U's walk-over plane for a 4U fly-in (2026-12-08, the night Dunes' flyers; tools/flyin4u.py, side-session
 * notes flyers-arrival-recipe.md / flyers-arrival-build.md). C unless marked.
 *
 * 4U (MH4U v1.1) moves a flying monster into the next area in mid-flight: its walk-over 0x927748 fires when
 * (position - mid) . (origin of the next area - mid) >= 0 in x / z, mid = half way between the two areas' origins
 * (0x6c40e0 of the zero vector; both origins have y 0), then maps the position into the next area (world x / z kept),
 * y = the next area's base height, and changes the area (0x918a30). GU has the same walk-over, 0xa4e88 (per frame
 * through a vtable pointer, S), with the same mapping, height and transfer (0xa4fe4..0xa509c: 0x4974c / 0x49770, both
 * target slots shifted by the same delta, 0x49794, 0xb5d6c(this, 0)), but its plane lies half way between its two
 * target slots (slot 0 rec+0x1d0 / +0x1d8 = the landing point, slot 1 rec+0x1e0 / +0x1e8 = the take-off position;
 * 0xa4ef4..0xa4fe0).
 *
 * flyin4u_plane @0xa4ef4 (mid hook of 0xa4e88, MID_EXIT 0xa4fe0 `blt 0xa50a0`): GU's own tests before it have passed
 * (+0x73f0 set, area now +0x1054 != next +0x73f8, +0xba44 bit 4); r4 = the enemy, r0 = its record (enemy+0x1428).
 * When the move just picked is a 4U fly-in that GU flies (area4u_fly_in: AR4U way WAY_FLY_IN, GU type 0 / 1 / 5 / 6)
 * the plane is 4U's: returns +1 = it crossed (the trampoline's `cmp r0, #0` leaves N clear: `blt` falls through to
 * GU's mapping and transfer at 0xa4fe4), -1 = not yet (N set: `blt` to the function's end 0xa50a0). Every other move:
 * 0 = GU's own plane test (the displaced vldr s0 / s4 run, unchanged).
 * The landing target is the AR4U entry point (4U's fly-in own point of the next area, module/area4u.c
 * area4u_entry_c); where 4U's flight motion touches down short of it is not traced (motion data).
 */
#include <stdint.h>
#include "util.h"
#include "game.h"
#include "port.h"

enum { R0, R1, R2, R3, R4, R5, R12, LR, SP0 };

#define EN_AREA_NOW  0x1054   /* u8 the area it is in (0xa4eb0) */
#define EN_NEXT      0x73f8   /* u8 the move's next area (0xa4eb8: r5 + 0x63a4) */
#define REC_POS      0x40     /* its record's position, area-local (0xa4f04 / 0xa4ff0) */
#define FN_TO_WORLD  0x4974cu /* (out vec4, in vec3, area): in + the area record's x / z (int, 0x50089c), y kept */
#define FLYIN4U_LOGS 24

typedef void (*to_world_t)(float *out, const float *in, uint32_t area);

static uint32_t s_quest, s_run, s_logs;

int flyin4u_plane_c(uint32_t *regs)
{
    uint32_t en = regs[R4], rec = regs[R0], now, next;
    float zero[4] = {0.0f, 0.0f, 0.0f, 0.0f}, on[4], ox[4], p[4], mx, mz;
    to_world_t to_world = (to_world_t)MAIN(FN_TO_WORLD);
    if (!en || !rec || !area4u_fly_in(en)) return 0;
    now = FIELD(uint8_t, en, EN_AREA_NOW);
    next = FIELD(uint8_t, en, EN_NEXT);
    to_world(on, zero, now);
    to_world(ox, zero, next);
    to_world(p, (const float *)(rec + REC_POS), now);
    mx = 0.5f * (on[0] + ox[0]);
    mz = 0.5f * (on[2] + ox[2]);
    if ((p[0] - mx) * (ox[0] - mx) + (p[2] - mz) * (ox[2] - mz) < 0.0f) return -1;
    if (port_quest_id() != s_quest || port_quest_run() != s_run) {
        s_quest = port_quest_id();
        s_run = port_quest_run();
        s_logs = 0;
    }
    if (++s_logs <= FLYIN4U_LOGS)
        logf("flyin4u: em %x area %u -> %u crosses 4U's half-way plane: it flies in", FIELD(uint16_t, en, EN_ID),
             now, next);
    return 1;
}
