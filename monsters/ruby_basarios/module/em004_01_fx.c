/* em004_01_fx.c: Ruby Basarios' motion-effect conditions (notes/plan.md "0.3.0 effects"). C = confirmed in code, S = strong,
 * G = guess. 4U = MH4U v1.1, GU = MHGU 1.4. The scheme is Black Gravios' (monsters/black_gravios/module/em005_01_fx.c): both
 * run on GU's uEm004_00, and 4U runs both on class uEm038 with the same action handlers.
 *
 * Effect conditions (C): every record of his MEF em039_1 (and five of em038_0) has a condition bit in byte 0: 4U's motion-effect
 * component (this+0xc78; 0x391a18 / 0x391b04) posts a record only when bit b0 of its mask (this+0xca8) is set, and the handlers
 * set that mask for the variant they run (r1 = the dispatcher's first parameter), cleared after each frame (0x393524).
 * Handler 0x801d94 sets bit [r1 -> 8 7 6 14 11 15 10 9] (code at the table 0x802084: 0x8020bc ... 0x802110, each an `orr` of
 * 1 << bit into [this+0xca8]): 7/5 (r1 0) -> 8, 7/7 (1) -> 7, 7/10 (2) -> 6, 7/21 (3) -> 14, 7/15 (4) -> 11, 7/16 (5) -> 15, 7/59 (6)
 * -> 10, 7/60 (7) -> 9. Handler 0x805c40 (7/78 r1 0, 7/88 r1 1; code 0x805c70 `orreq #0x40000 / orrne #0x80000`) -> 18 / 19. The
 * rest as Black Gravios' (beam 0x8050e0, 0x805eec, 0x803e6c, 0x803c90, 0x802768, 0x802498: bits 1 / 2; 0x802e8c 7/26 7/29 -> 16;
 * 0x80774c 6/3 -> 17). GU's PSLs have no per-slot condition, so his records (PEL u list 1, PSL slot kind 4, build_em004_01_arc.py
 * effects()) are gated by core's mid hook at 0x70050 in uFestaEnemy's PSL post (module/b0gate.c, which lists
 * em004_01_b0port since 0.5.0, core 3.1.1; 0.5.1 on core 3.2.0): the post is skipped when his record's bit is not in the 4U mask of the current
 * action.
 * GU's own records (other ids) are never touched. The 4U ground bits 30 / 31 (records 500 / 501) are 0 here: his test quest's GU
 * stage has no known 4U twin (G: those two ground records are skipped). */
#include <stdint.h>
#include "game.h"
#include "util.h"
#include "alloc.h"
#include "b0gate.h"

/* the conditioned records of MEF em038_0 (Basarios') and em039_1 (his): record id -> condition bit b0, in MEF order
 * (build_em004_01_arc.py asserts this table against the MEFs) */
static const struct b0rec s_b0[] = {
    {31, 16}, {32, 16}, {33, 17}, {500, 30}, {501, 31},
    {2004, 6}, {2005, 6}, {2006, 7}, {2007, 7}, {2008, 8}, {2009, 8}, {2010, 14}, {2011, 14}, {2013, 9}, {2014, 9},
    {2015, 10}, {2016, 10}, {2017, 11}, {2018, 11}, {2019, 15}, {2020, 15}, {2030, 1}, {2031, 1}, {2032, 1}, {2033, 2},
    {2034, 2}, {2035, 2}, {2041, 1}, {2042, 2}, {2051, 18}, {2052, 19},
};

/* 4U mask bit of the current action (category 7 unless noted), 0 = none of his bits */
static const struct b0act s_mask[] = {
    {7, 73, 1}, {7, 89, 1}, {7, 74, 2}, {7, 79, 1}, {7, 80, 2}, {7, 57, 1}, {7, 71, 1}, {7, 58, 2}, {7, 52, 1},
    {7, 56, 2}, {7, 14, 1}, {7, 50, 1}, {7, 13, 2}, {7, 17, 1}, {7, 12, 2}, {13, 1, 1}, {7, 10, 6}, {7, 7, 7},
    {7, 60, 9}, {7, 59, 10}, {7, 5, 8}, {7, 21, 14}, {7, 15, 11}, {7, 16, 15}, {7, 78, 18}, {7, 88, 19},
    {7, 26, 16}, {7, 29, 16}, {6, 3, 17},
};

/* no extra bits: 4U's ground bits 30 / 31 (records 500 / 501) stay 0, his test quest's GU stage has no known 4U twin (G) */
const struct b0port em004_01_b0port = {
    RUBY_BASARIOS_EM_ID, "rbport", s_b0, sizeof s_b0 / sizeof s_b0[0], s_mask, sizeof s_mask / sizeof s_mask[0], 0,
};
