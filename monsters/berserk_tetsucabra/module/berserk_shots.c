/* berserk_shots.c: Berserk Tetsucabra's thrown rocks until 0.3.5, and its tusk look counts (C = read in code, S = strong;
 * tools/build_berserk_arc.py ROCK_FAMILY has the readings).
 * FROM 0.3.6 its rocks are 4U's own (module/berserk_throw.c: the hook berserk_throw at 0xf61ac4 posts them and leaves
 * GU's posts out), so the swap and the two rock count hooks below are no longer reached for it: kept as they are (the
 * family file ID 0x10ed8 is allocated; a normal Tetsucabra never takes them). What follows describes the old way.
 * 4U 0x74b0dc: for em 91 uShell001 kinds 98 / 99 (its own effects: flight em091_016, explosion em091_017; the
 * Tetsucabra's record 55, the same damage), two rocks while part 0's count is below 2, one at 2, none from 3 (the
 * Tetsucabra: 0 / 1 / 2). GU 0xf61a1c: the unit's shell id this+0xcac8 = 0x11a (shell00) with GU's kinds and common
 * dust, two rocks below the first threshold (shared data, by rank: 0xf61b0c `cmp r10, r0`), one below the second
 * (0xf61b90 `cmp r6, r0`), each against its own read of the count.
 * Port: its rock family copy (def file ROCK_FID, GU's def on its own PEL em066_01c with 4U's effects) goes in through the
 * core's shell-request swap (module/shellswap.c: the request start 0x48c4f8 marks a request of 0x11a whose owner is it,
 * `any`, the def read 0x48c5e4 takes the copy, the exit 0x48c54c puts GU's back). berserk_rock_n1 / _n2 (mid hooks after
 * the two count reads, r4 = this) give 4U's rock counts for it. A normal Tetsucabra in the same quest (11141) keeps GU's
 * family and thresholds.
 * Multiplayer: every machine runs its own throw and posts its own rocks, as GU's. Logs: "btport: rocks", "mhgu-de: shell
 * swap bt". */
#include <stdint.h>
#include "game.h"
#include "util.h"
#include "alloc.h"
#include "shellswap.h"

enum { R0, R1, R2, R3, R4, R5, R12, LR };

#define IS_BT(p)      ((p) && FIELD(uint16_t, (p), EN_ID) == BERSERK_TETSUCABRA_EM_ID)
#define GU_ROCK_ID    0x11au         /* GU's shell00 of the Tetsucabra (0xf5ae60) */
#define FID_BT_ROCK   0x10ed8u       /* tools/build_berserk_arc.py ROCK_FID (asserted there) */

/* from 0.3.6 also its mud ball's splash (GU's child shell 0x11b, posted by the ball 0x11c and by its landings): its copy has
 * 4U's splash radius 300 (GU 250) in hit group 2, the splash's; the landings' groups and every look are GU's
 * (tools/build_berserk_arc.py SPLASH, asserted) */
#define GU_SPLASH_ID  0x11bu
#define FID_BT_SPLASH 0x10edau       /* tools/build_berserk_arc.py SPLASH_FID (asserted there) */
static uint32_t bt_fid(uint32_t id) { return id == GU_ROCK_ID ? FID_BT_ROCK : id == GU_SPLASH_ID ? FID_BT_SPLASH : 0; }
static int bt_any(uint32_t id) { return id == GU_ROCK_ID || id == GU_SPLASH_ID; }
const struct shellswap em066_01_shellswap = { BERSERK_TETSUCABRA_EM_ID, "bt", bt_fid, bt_any };

/* GU's thresholds of the throw (0xf61ad4..0xf61b0c / 0xf61b64..0xf61b90): the shared data [this+0x75f0]+0x64 bytes
 * 1 / 2 (two rocks below) and 5 / 6 (one rock below), the second of each pair from rank 5 (G) on (0x3a8d68). The hooks
 * sit right after the two count reads (0xf61ad0 `mov r10, r0`, 0xf61b60 `mov r6, r0`; the compares themselves are
 * followed by their branch, which cannot be displaced): for it r0 becomes a count that gives 4U's rocks with GU's
 * thresholds: below 2 -> 0 (two), 2 -> the first threshold (one), 3 and more -> the second (none). */
typedef uint32_t (*quest_rank_t)(void *mgr);
#define questRank    FN(quest_rank_t, 0x3a8d68)
#define QUEST_MGR    (*(void **)MAIN(0x188ad90))

static int fake_count(uint32_t *regs, const char *where, int look)
{
    void *self = (void *)regs[R4];
    if (!IS_BT(self)) return 0;
    const uint8_t *p = FIELD(const uint8_t *, FIELD(const uint8_t *, self, 0x75f0), 0x64);
    uint32_t g = questRank(QUEST_MGR) > 4, t1 = p[1 + g], t2 = p[5 + g], n = regs[R0] & 0xffu, v;
    v = n < 2u ? 0u : n == 2u ? t1 : (t2 > t1 ? t2 : t1 + 1u);
    static uint32_t s_n;
    if (++s_n <= 20)
        logf("btport: %s: tusk count %u -> %u for GU's thresholds %u / %u (4U: %s)", where, n, v, t1, t2,
             look ? (n < 2u ? "intact look" : n == 2u ? "one tusk broken look" : "both broken look")
                  : (n < 2u ? "two rocks" : n == 2u ? "one rock" : "none"));
    if (!t1 || t2 <= t1) {
        static uint32_t s_w;
        if (++s_w <= 5) logf("btport: %s: GU's thresholds %u / %u do not allow 4U's counts", where, t1, t2);
    }
    regs[R0] = v;
    return 0;
}
int berserk_rock_n1_c(uint32_t *regs) { return fake_count(regs, "rocks first read", 0); }    /* 0xf61ad0 */
int berserk_rock_n2_c(uint32_t *regs) { return fake_count(regs, "rocks second read", 0); }   /* 0xf61b60 */

/* Its tusk look (C): 4U 0x759af4 (from 0x75960c, `cmp #21`) sets em 91's look flags W+0x42c |= 0x8000 at part 0's count 2
 * ("one tusk broken") and |= 0x4000 from 3 ("both"), the Tetsucabra's at 1 / 2. GU's slot 132 0xf6681c picks part 0's parts
 * state by GU's thresholds, the same bytes as the rock throw's (enemy+0x75f0 -> +0x64: bytes 1 / 2, then 5 / 6 by rank):
 * count below the first -> state 3 (intact), else below the second -> 4 (one broken: group 4 shown, 101 hidden), else 5
 * (both: 4 / 6 shown, 101 / 102 hidden). Its two count reads (0x9d428(this, 0), r0 after each, before `mov r5, r0`) get
 * fake_count's 4U mapping, so the looks come at 4U's 2 / 3 (until 0.3.0 at GU's 1 / 2: the second-tusk look one break
 * before 4U's, user test 2026-12-06). Only these two reads: the attack picks and 0xf67138 keep GU's thresholds as before. */
int berserk_look_n1_c(uint32_t *regs) { return fake_count(regs, "tusk look first read", 1); }    /* 0xf66994 */
int berserk_look_n2_c(uint32_t *regs) { return fake_count(regs, "tusk look second read", 1); }   /* 0xf669ec */

/* Its charged boulders (4U uShell033 kinds 2..5, events 7/119, 137, 139): module/berserk_boulder.c. */
