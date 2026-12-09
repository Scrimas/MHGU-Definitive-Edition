/*
 * spots4u.c: 4U's own sleep / eat spots and 4U's area change at the exit (2026-12-08, the user's Stygian Zinogre report
 * on Heaven's Mount: "lies down right at the entrance", "turns strangely at the exit"; side-session notes
 * stygian-sleep-turn.md, spots4u-build.md). C unless marked.
 *
 * Sleep: GU's patrol think (0x8a7fc, move type 129) finds the sleep spot by 0xb29bc(enemy, out): the area's point_pos
 * record with flags 0x40 in the monster's point group (enemy+0x7630, mask +0x30), variant bit +0x2f & 1 = the second
 * spot when the record's +0x361 is 1; it writes the position to out (+0xb9e0) and the point's angle (s16 degrees *
 * pi / 180) to enemy+0xba20, which the arrival sets as the facing (0x8c04c) before kind 2 (6b, 2/32, 1/14 lie down).
 * No record: nothing is written, the stale walk target (the entry's walk-in point) stays: he lies down at the entrance.
 * Our 4U maps (Heaven's Mount, the Sunken Hollow's 4U areas) ship no 0x40 / 0x80 points; GU's maps have GU's spots.
 * spots4u_sleep @0xb29bc (entry): an SP4U record (tools/spots4u.py: 4U's own spot of that monster, map and area, from
 * its 4U sleep script) answers instead; none = GU's search.
 *
 * Eat: 0xb3088(enemy, area, flags 0x80, variant 0) from 0x8ac4c returns the eat point object; the caller puts the walk
 * target d behind it along its angle a: (x - f1(a) d, y, z - f2(a) d) with f1 / f2 = 0x13efde8 / 0x13efdf4 and d =
 * [enemy+0x7628]+0x10 * 0xbecf0(enemy) (0x8ac7c..0x8ad1c). spots4u_eat @0xb3088 (entry): for flags 0x80 / variant 0
 * and an SP4U eat record it returns a point object of ours placed so that the walk target is 4U's spot itself.
 *
 * Exit: GU's type-2 walker (0x8f460) on reaching the exit edge runs a walk-out (0x8f7f4: the far point, kind 1 = 2/32
 * turn + walk, phase 1) before its transfer 0x8f73c (entry point 0xb3e4c, 0xb5d6c). 4U changes the area on reaching
 * route step 0 with no action (0x954058 -> 0x930264 -> 0x918a30). Our AR4U exits give the far point the edge's own
 * coordinates, so the walk-out turned him toward a spot beside or behind him. spots4u_exit @0x8f7f4 (MID_EXIT
 * 0x8f73c): a move on an AR4U exit (area4u_walk_exit) goes straight to GU's own transfer path, as GU does itself in
 * phase 1 (0x8f5f4); r4 = the enemy, r7 = enemy+0xba44, r6 = enemy+0xba50 there as on that path.
 */
#include <stdint.h>
#include "util.h"
#include "game.h"
#include "port.h"

enum { R0, R1, R2, R3, R4, R5, R12, LR, SP0 };

#define EN_AREA_NOW   0x1054      /* u8 the area it is in */
#define EN_RECORD     0x1428      /* its record (u8 +0x361: the second sleep spot, 0xb88e0) */
#define EN_ANGLE_TO   0xba20      /* f32 radians: the facing set on arrival (0xb2ab8 -> 0x8c04c) */
#define EN_AAT        0x7628      /* its area_act_tbl record object (+0x10 f32: the eat distance factor) */
#define REC_SECOND    0x361
#define REC_POS       0x40        /* its record's position, area-local (f32 x, y, z) */
#define SP_TAG        "SP4U"
#define SP_SIZE       24          /* '<HBBBBH3fI': em ID, map, area, kind, variant, yaw (0xffff none), x y z, 0 */
#define KIND_SLEEP    0
#define KIND_EAT      1
#define FLAG_EAT      0x80
#define YAW_NONE      0xffff
#define DEG2RAD       0.017453292f
#define FN_F1         0x13efde8u  /* sinf, S (the eat target's x term) */
#define FN_F2         0x13efdf4u  /* cosf, S (its z term) */
#define FN_EAT_DIST   0xbecf0u    /* the class's eat distance (vdiv of record +428 * +432 by 0x71244) */
#define SPOTS4U_LOGS  32

typedef float (*fn_ff_t)(float);
typedef float (*fn_fen_t)(uint32_t);

static uint32_t s_quest, s_run, s_logs;
static uint8_t s_point[0x40] __attribute__((aligned(8)));   /* the eat point object handed to 0x8ac4c */

static int log_ok(void)
{
    if (port_quest_id() != s_quest || port_quest_run() != s_run) {
        s_quest = port_quest_id();
        s_run = port_quest_run();
        s_logs = 0;
    }
    return ++s_logs <= SPOTS4U_LOGS;
}

/* the SP4U record of (en's ID, its map, area, kind, variant), 0 = none */
static const uint8_t *spot(uint32_t en, uint32_t area, uint32_t kind, uint32_t variant)
{
    uint32_t id = FIELD(uint16_t, en, EN_ID), where = area4u_where(en), size;
    for (int k = 0; k < PORT_DATA_N; k++)
        for (int nth = 0; ; nth++) {
            const uint8_t *sec = port_section(k, SP_TAG, nth, &size), *e;
            uint32_t n;
            if (!sec) break;
            n = size >= 4 ? PORT_U32(sec, 0) : 0;
            if (4 + n * SP_SIZE > size) continue;
            for (uint32_t i = 0; i < n; i++) {
                e = sec + 4 + i * SP_SIZE;
                if (FIELD(uint16_t, e, 0) == id && e[2] == where && e[3] == area && e[4] == kind && e[5] == variant)
                    return e;
            }
        }
    return 0;
}

/* atan2 in degrees (|error| < 0.3), for the heading of the walk to a spot (also area4u.c's dig aim) */
float spots4u_atan2_deg(float y, float x)
{
    float ax = x < 0 ? -x : x, ay = y < 0 ? -y : y, a, r, s;
    if (ax < 1e-6f && ay < 1e-6f) return 0.0f;
    a = ax > ay ? ay / ax : ax / ay;
    s = a * a;
    r = ((-0.0464964749f * s + 0.15931422f) * s - 0.327622764f) * s * a + a;
    if (ay > ax) r = 1.57079637f - r;
    if (x < 0) r = 3.14159274f - r;
    if (y < 0) r = -r;
    return r * 57.2957795f;
}

/* the yaw 4U gives the spot; none (0xffff: no walked leg known) = the heading of the walk from where en stands to
 * the spot (atan2(dx, dz), the point files' sense, S: 4U's lie-down / eat does not turn, he faces the way he came) */
static int spot_deg(uint32_t en, const uint8_t *e);

/* 4U yaw (u16, 65536 = a turn) -> GU degrees in -180..180, as the point files' s16 angle */
static int yaw_deg(uint32_t yaw)
{
    int d = (int)((yaw * 360u + 32768u) >> 16) % 360;
    return (d + 180) % 360 - 180;
}

static int spot_deg(uint32_t en, const uint8_t *e)
{
    const uint8_t *rec = FIELD(const uint8_t *, en, EN_RECORD);
    uint32_t yaw = FIELD(uint16_t, e, 6);
    if (yaw != YAW_NONE) return yaw_deg(yaw);
    if (!rec) return 0;
    return (int)spots4u_atan2_deg(FIELD(float, e, 8) - FIELD(float, rec, REC_POS), FIELD(float, e, 16) - FIELD(float, rec, REC_POS + 8));
}

int spots4u_sleep_c(uint32_t *regs)
{
    uint32_t en = regs[R0], out = regs[R1], area, second;
    const uint8_t *e, *rec;
    if (!en || !out) return 0;
    area = FIELD(uint8_t, en, EN_AREA_NOW);
    rec = FIELD(const uint8_t *, en, EN_RECORD);
    second = rec && FIELD(uint8_t, rec, REC_SECOND) == 1;
    e = spot(en, area, KIND_SLEEP, second);
    if (!e && second) e = spot(en, area, KIND_SLEEP, 0);   /* S: 4U has one spot per area unless its script names two */
    if (!e) return 0;
    FIELD(float, out, 0) = FIELD(float, e, 8);
    FIELD(float, out, 4) = FIELD(float, e, 12);
    FIELD(float, out, 8) = FIELD(float, e, 16);
    FIELD(float, out, 12) = 0.0f;
    FIELD(float, en, EN_ANGLE_TO) = (float)spot_deg(en, e) * DEG2RAD;
    if (log_ok())
        logf("spots4u: em %x map %u area %u sleeps at 4U's spot (%d, %d, %d)%s", FIELD(uint16_t, en, EN_ID),
             area4u_where(en), area, (int)FIELD(float, e, 8), (int)FIELD(float, e, 12), (int)FIELD(float, e, 16),
             second ? " (second spot asked)" : "");
    return 1;
}

int spots4u_eat_c(uint32_t *regs)
{
    uint32_t en = regs[R0], area = regs[R1] & 0xff;
    const uint8_t *e, *aat;
    float a, d;
    int deg;
    if (!en || regs[R2] != FLAG_EAT || regs[R3] != 0) return 0;
    e = spot(en, area, KIND_EAT, 0);
    aat = FIELD(const uint8_t *, en, EN_AAT);
    if (!e || !aat) return 0;
    deg = spot_deg(en, e);
    a = (float)deg * DEG2RAD;
    d = FIELD(float, aat, 16) * ((fn_fen_t)MAIN(FN_EAT_DIST))(en);
    for (unsigned k = 0; k < sizeof s_point; k++) s_point[k] = 0;
    FIELD(float, s_point, 0x10) = FIELD(float, e, 8) + ((fn_ff_t)MAIN(FN_F1))(a) * d;
    FIELD(float, s_point, 0x14) = FIELD(float, e, 12);
    FIELD(float, s_point, 0x18) = FIELD(float, e, 16) + ((fn_ff_t)MAIN(FN_F2))(a) * d;
    FIELD(int16_t, s_point, 0x20) = (int16_t)deg;
    FIELD(uint8_t, s_point, 0x22) = (uint8_t)area;
    FIELD(float, s_point, 0x24) = 300.0f;
    FIELD(uint16_t, s_point, 0x28) = FLAG_EAT;
    FIELD(uint32_t, s_point, 0x30) = 0xffffffffu;
    regs[R0] = (uint32_t)(uintptr_t)s_point;
    if (log_ok())
        logf("spots4u: em %x map %u area %u eats at 4U's spot (%d, %d, %d)", FIELD(uint16_t, en, EN_ID),
             area4u_where(en), area, (int)FIELD(float, e, 8), (int)FIELD(float, e, 12), (int)FIELD(float, e, 16));
    return 1;
}

int spots4u_exit_c(uint32_t *regs)
{
    uint32_t en = regs[R4];
    if (!en || !area4u_walk_exit(en)) return 0;
    if (log_ok())
        logf("spots4u: em %x area %u -> %u reached 4U's exit: changes area now (no walk-out)", FIELD(uint16_t, en, EN_ID),
             FIELD(uint8_t, en, EN_AREA_NOW), FIELD(uint8_t, en, 0x73f8));
    return 1;
}
