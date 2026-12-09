/* The ported monsters' quests on GU's boards (monsters/gogmazios/notes/stage.md section 8; for Gogmazios quests
 * 11491 / 11492, monsters/gogmazios/tools/build_gog_quest.py). Two ways (allocations.toml): quest_slots = each
 * installed monster's quests take unused DUMMY entries of the quest list (a monster that is not installed keeps them
 * DUMMY); quest_append = its quests are new entries after GU's (quest_group_append, monsters/stygian_zinogre/notes/
 * quests.md 3). quest_group (loc/arc/village/common.arc) in memory: [[0x188ad90]+0xb4], count +0x64, entries +0x6c
 * (12 B: +4 quest ID, +8 group byte, +9, +10 name colour row). The loader step 0x3b7de8 walks it and loads loose
 * questData_%07d.ext for Hub G-rank IDs, then 0x3bb318 sorts them onto the star boards. Nothing real is replaced.
 * A map's Harvest Tours (port_tours: allocations.toml [[map]], maps/<map>/package.toml [[tour]]) are appended too, right
 * after the quests of their append_after monster. A tour's intruders are GU's own (questData +0xCC.., tools/tour4u.py):
 * GU rolls them, online as in its own quests. A shared package's quests (the frenzy quests: allocations.toml [[shared]])
 * are port_tours rows too (tour 0): listed the same way, but anchored on their boards and unlocked with them as the
 * monsters' quests. */
#include <stdint.h>
#include "util.h"
#include "game.h"
#include "port.h"
#include "frenzy.h"      /* HI_ENTRY */
#include "apex_dev.h"

enum { R0, R1, R2, R3, R4, R5, R12, LR };

/* entry byte +10 = the row of the quest name's colours on the boards (C: 0x3b22dc returns it, 1 for an ID not listed;
 * the board rows 0x6173c4 / 0x618644 index table 0x1635230 {unselected, selected} with it: 0 -> colours 0x13 / 0x0b,
 * 1 -> 0x11 / 0x12, 2 -> 0x09 / 0x14). GU's list (C, v1.0): Hub IDs 10101..10774 0 (300 of 313, the 13 others are
 * special quests), Hub G-rank IDs 11101..11457 1 (all), village IDs 0..641 0, 701..1055 1 (all) */
static uint8_t qg_colour(uint32_t id)
{
    return id < 700 || (id >= 10000 && id < 11000) ? 0 : 1;
}

static void quest_group_rename(uint32_t grp)
{
    uint32_t n, e, i, j, np = 0, lo = ~0u, hi = 0;
    uint16_t pair[PORT_N * PORT_QUESTS];       /* m * PORT_QUESTS + k */
    if (!grp) return;
    n = FIELD(uint32_t, grp, 0x64);
    e = FIELD(uint32_t, grp, 0x6c);
    if (!e) return;
    /* The slots, gathered before the list instead of checked for every entry: every entry against every monster's
     * slots cost ~2 M instructions a call, which MHGURecomp runs in its interpreter (issue #30; its docs/STATUS.md).
     * Same order as the per-entry loops it replaces. */
    for (int m = 0; m < PORT_N; m++)
        for (uint32_t k = 0; k < PORT_QUESTS; k++) {
            uint32_t s = port_monsters[m].quest_slots[k];
            /* slot 0 = none (a quest_append entry has no slots): GU's own quest 0 is entry 0 */
            if (!s || !port_monsters[m].quests[k]) continue;
            pair[np++] = (uint16_t)(m * PORT_QUESTS + k);
            if (s < lo) lo = s;
            if (s > hi) hi = s;
        }
    for (i = 0; i < n; i++) {
        volatile uint8_t *p = (volatile uint8_t *)(uintptr_t)(e + 12 * i);
        uint32_t id = *(volatile uint32_t *)(p + 4);
        if (id < lo || id > hi) continue;
        for (j = 0; j < np; j++) {
            int m = pair[j] / PORT_QUESTS;
            uint32_t k = pair[j] % PORT_QUESTS;
            const struct port_monster *pm = &port_monsters[m];
            if (id != pm->quest_slots[k] || !port_installed(m)) continue;
            *(volatile uint32_t *)(p + 4) = pm->quests[k];
            p[8] = 0;                              /* group: regular */
            p[10] = qg_colour(pm->quests[k]);      /* the DUMMY slot's 1 -> GU's row for the quest's rank */
            logf("mhgu-de: quest_group entry %u: %u -> %u (%s)", i, pm->quest_slots[k], pm->quests[k], pm->name);
        }
    }
}

/* 0x388d40(this): the results scene's clear write (results state machine 0x384848 -> 0x384af0 -> 0x384f8c): looks
 * the running quest [mgr+0xe0] up in the quest list and sets its bit in the cleared map [0x1897f78]+0x42c (0x523f30;
 * failed map +0x62c via 0x526b98 on state 4). The results scene loads its own fresh list (0x6a1f64 -> 0x3b190c) that
 * a loader-step rename never saw, so 11491 was not found and the clear went to bit 0 (quest-clear helper, C).
 * Renamed, it is at its slot's index (11491 at 1412, 11492 at 1407), the bit the board and the Notes read. Every list
 * is renamed at its parse now (quest_group_append); this rename only finds nothing left to do.
 * Logged for a ported quest: the list index it is found at = the bit the write sets (an appended quest: 1509..). */
int quest_clear_fix_c(uint32_t *regs)
{
    uint32_t mgr = *(volatile uint32_t *)MAIN(0x188ad90u), grp = mgr ? FIELD(uint32_t, mgr, 0xb4) : 0,
             id = port_quest_id(), n, e, i;
    int t = port_tour_of(id);
    (void)regs;
    quest_group_rename(grp);
    if (grp && (port_quest_owner(id, 0) >= 0 || t >= 0)) {
        n = FIELD(uint32_t, grp, 0x64);
        e = FIELD(uint32_t, grp, 0x6c);
        for (i = 0; e && i < n && *(volatile uint32_t *)(uintptr_t)(e + 12 * i + 4) != id; i++) ;
        logf("mhgu-de: clear write for quest %u: list index %u of %u", id, i, n);
    }
    return 0;
}

typedef void *(*qg_new_t)(uint32_t size, uint32_t align);
typedef void *(*qg_entry_t)(void *e);
typedef void (*qg_delete_t)(void *block);
#define qg_new FN(qg_new_t, 0x37a5ec)        /* new[](size, 16): the parser's allocator */
#define qg_ctor FN(qg_entry_t, 0x37a654)     /* entry ctor: vtable, +4 / +8..+10 = 0 */
#define qg_dtor FN(qg_entry_t, 0x37a684)     /* entry dtor */
#define qg_delete FN(qg_delete_t, 0x37a628)  /* delete[](entries - 8) */
#define QG_MAX (PORT_N * PORT_QUESTS + PORT_TOUR_N)
#define QG_PLACEHOLDER 1111010u              /* a vanilla DUMMY entry (index 1460, group 127, +10 = 1): in no
                                                quest_slots list (tools/alloc.py QUEST_PLACEHOLDER) */

/* 0x39bb6c: quest_group's parser 0x39bb30 (f32 4.0, u32 count, count x {u32 ID, u8 group, u8, u8}) at its common exit
 * `mov r0, r8` (r4 = this). Every load passes here (the boards' list and the results scene's fresh list, both via
 * 0x3b190c), so both get the appended block without a rename. The entries are rebuilt the parser's way (new[] with
 * the cookie {12, n + N} before them, ctor each), GU's copied and ours after; the old block is freed as the release
 * 0x39b9a8 frees it (dtor from the last, delete[]), and the game frees ours later the same way. The block = every
 * quest_append entry's quests in registry order, installed or not: a quest whose monster or questData file is missing
 * takes the placeholder, so no quest's index (its cleared / failed bit) ever moves. A map's tours follow the quests
 * of their append_after monster (a tour not present takes the placeholder too). */
static void quest_group_append(uint8_t *grp)
{
    static uint32_t s_logged;
    uint8_t g[QG_MAX], c[QG_MAX], *e, *blk, *ne;
    uint32_t id[QG_MAX], n, N = 0, i;
    for (int m = 0; m < PORT_N; m++) {
        for (int k = 0; port_monsters[m].quest_append && k < PORT_QUESTS; k++) {
            uint32_t q = port_monsters[m].quests[k];
            if (!q) continue;
            int on = port_installed(m) && port_quest_present(m, k);
            id[N] = on ? q : QG_PLACEHOLDER;
            g[N] = on ? 0 : 127;                       /* group: regular / DUMMY */
            c[N++] = on ? qg_colour(q) : 1;
        }
        for (int t = 0; t < PORT_TOUR_N; t++) {        /* the tours listed after this monster's quests */
            if (port_tours[t].after != m) continue;
            int on = port_tour_present(t);
            id[N] = on ? port_tours[t].quest : QG_PLACEHOLDER;
            g[N] = on ? 0 : 127;
            c[N++] = on ? qg_colour(port_tours[t].quest) : 1;
        }
    }
    n = FIELD(uint32_t, grp, 0x64);
    e = (uint8_t *)(uintptr_t)FIELD(uint32_t, grp, 0x6c);
    if (!N || !n || !e) return;
    for (i = 0; n >= N && i < N; i++)                  /* already there (a failed parse keeps the list it had) */
        if (FIELD(uint32_t, e, 12 * (n - N + i) + 4) != id[i] || e[12 * (n - N + i) + 8] != g[i]) break;
    if (n >= N && i == N) return;
    blk = qg_new(12 * (n + N) + 8, 16);
    if (!blk) {
        logf("mhgu-de: quest_group: new[] failed, %u quests not appended", N);
        return;
    }
    FIELD(uint32_t, blk, 0) = 12;
    FIELD(uint32_t, blk, 4) = n + N;
    ne = blk + 8;
    for (i = 0; i < n + N; i++) {
        uint8_t *p = ne + 12 * i;
        qg_ctor(p);
        if (i < n) {
            FIELD(uint32_t, p, 4) = FIELD(uint32_t, e, 12 * i + 4);
            p[8] = e[12 * i + 8], p[9] = e[12 * i + 9], p[10] = e[12 * i + 10];
        } else {
            FIELD(uint32_t, p, 4) = id[i - n];
            p[8] = g[i - n], p[9] = 0, p[10] = c[i - n];
        }
    }
    for (i = n; i-- > 0;) qg_dtor(e + 12 * i);
    qg_delete(e - 8);
    FIELD(uint32_t, grp, 0x6c) = (uint32_t)(uintptr_t)ne;
    FIELD(uint32_t, grp, 0x64) = n + N;
    if (s_logged++ < 4) logf("mhgu-de: quest_group: %u entries + %u appended (indexes %u..%u)", n, N, n, n + N - 1);
}

/* The quest_slots renames run here too, once per parsed list: they ran in the loader step 0x3b7de8, which the loader
 * thread 0x3b7cf8 calls in a loop while it waits for the questData files, a rename each time (~250 M instructions a
 * hub load in MHGU Recomp's interpreter, MHGU_INTERP_STATS 2026-12-06), and the step reads the IDs only after the
 * parse. */
int quest_group_append_c(uint32_t *regs)
{
    quest_group_append((uint8_t *)(uintptr_t)regs[R4]);
    quest_group_rename(regs[R4]);
    return 0;
}

/* The counter's quest lists (C): 0x3bc96c(mgr, i) -> u32 quest IDs, 0x3bc9f8(mgr, i) -> their count, mgr =
 * [0x188ae38]. List i = a regular quest's star (village 1..10, Hub 1..7, G 11..14; slot map 0x1753ff4 by counter
 * mode) holds that star board's quests, locked ones too (its builder 0x3bab28 has no unlock check); list 23 is the
 * Hunt of the Day, the day's monster at every rank. */
typedef const uint32_t *(*qlist_t)(void *mgr, uint32_t i);
typedef uint16_t (*qlist_count_t)(void *mgr, uint32_t i);
typedef uint8_t (*quest_check_t)(void *unused, uint32_t id);
#define qlist FN(qlist_t, 0x3bc96c)
#define qlist_count FN(qlist_count_t, 0x3bc9f8)
#define quest_check FN(quest_check_t, 0x3b2174)
#define QLIST_STAR_LAST 14u
#define QLIST_DAILY 23u

static int qlist_find(void *mgr, uint32_t i, uint32_t id, const uint32_t **l, uint32_t *n)
{
    uint32_t k;
    *l = qlist(mgr, i);
    *n = *l ? qlist_count(mgr, i) : 0;
    for (k = 0; k < *n && (*l)[k] != id; k++) ;
    return k < *n;
}

/* a ported quest is unlocked when its star board is open: when that board holds an unlocked GU quest (the counter's
 * own test for a star tab, 0x783074, next to its progress flag). On the Hunt of the Day alone, its rank has no board
 * here yet; on no list (none built, or the other hall's quest): unlocked, as before. */
static int star_board_open(uint32_t id)
{
    void *mgr = *(void *volatile *)MAIN(0x188ae38u);
    const uint32_t *l;
    uint32_t n;
    if (!mgr) return 1;
    for (uint32_t i = 1; i <= QLIST_STAR_LAST; i++) {
        if (!qlist_find(mgr, i, id, &l, &n)) continue;
        for (uint32_t k = 0; k < n; k++)
            if (port_quest_owner(l[k], 0) < 0 && port_tour_of(l[k]) < 0 && quest_check(0, l[k])) return 1;
        return 0;
    }
    return !qlist_find(mgr, QLIST_DAILY, id, &l, &n);
}

/* GU's boss-demo manager [0x18570d0] (124 B, made at boot with the other game singletons: 0x3d8b10 -> 0x14c370). Bit
 * k of its words +0x64.. = boss demo k of table 0x15a06fc has played: tested before it plays (0x14c7b8 / 0x14cad8),
 * set after it played (0x14e4b8), saved with the character (0x14c5c8) and loaded with it (0x14c628: +0x64 / +0x68 /
 * +0x6c, so demos k < 96 only; tools/quest_gates.py) */
#define DEMO_MGR 0x18570d0u
#define DEMO_SAVED 96u
static int gu_demo_seen(uint32_t k)
{
    const uint8_t *mgr = *(const uint8_t *volatile *)MAIN(DEMO_MGR);
    return mgr && k < DEMO_SAVED && FIELD(uint32_t, mgr, 0x64 + 4 * (k >> 5)) >> (k & 31) & 1;
}

/* sUserInfo [0x1897f78] +0x72c: u16 hunts[137], then u16 captures[137] (+0x112), by GU registry index (save.c) */
#define GU_INDEXES 137u
static int gu_hunted(uint32_t index)
{
    const uint8_t *save = *(const uint8_t *volatile *)MAIN(0x1897f78u);
    return save && index < GU_INDEXES &&
           (FIELD(uint16_t, save, 0x72c + 2 * index) || FIELD(uint16_t, save, 0x72c + 0x112 + 2 * index));
}

/* A ported village quest with GU monsters waits until the player has met each of them in GU: section QGAT of its
 * monster's data file (tools/quest_gates.py; Sunken Hollow's rule, user 2026-11-08 / 2026-11-10): GU's own
 * "cutscene seen" bit of its intro cutscene, else slain or captured once in any quest. Hub quests and tours have no
 * record (they open with their star, as GU's own: GU plays these cutscenes in village quests only). Record {u32
 * quest, u32 n, QGAT_CONDS x {u32 kind, u32 value}}: open when every condition holds (QG_DEMO: demo k seen; QG_HUNT:
 * registry index slain or captured once; any other kind never holds). Returns the first condition not met (bit 31 |
 * kind << 24 | value; 0 = open; no section or no record = open, as an older data file). */
#define QGAT_CONDS 8
#define QGAT_RECORD (8 + 8 * QGAT_CONDS)
enum { QG_DEMO = 1, QG_HUNT = 2 };
static uint32_t gate_wait(int m, uint32_t id)
{
    uint32_t size = 0;
    const uint8_t *g = port_section(m, "QGAT", 0, &size);
    if (!g || size < 4) return 0;
    for (uint32_t i = 0, n = PORT_U32(g, 0); i < n && 4 + QGAT_RECORD * (i + 1) <= size; i++) {
        const uint8_t *r = g + 4 + QGAT_RECORD * i;
        if (PORT_U32(r, 0) != id) continue;
        for (uint32_t k = 0; k < PORT_U32(r, 4) && k < QGAT_CONDS; k++) {
            uint32_t kind = PORT_U32(r, 8 + 8 * k), v = PORT_U32(r, 12 + 8 * k);
            if (!(kind == QG_DEMO ? gu_demo_seen(v) : kind == QG_HUNT ? gu_hunted(v) : 0))
                return 1u << 31 | (kind & 0x7fu) << 24 | (v & 0xffffffu);
        }
        return 0;
    }
    return 0;
}

/* gate_wait, logged on every change of a quest's state (the boards ask often) */
static int gate_open(int m, uint32_t id)
{
    static uint32_t s_wait[PORT_N][PORT_QUESTS];      /* 0 not asked, 1 open, else what it waited for */
    uint32_t w = gate_wait(m, id), now = w ? w : 1, kind = w >> 24 & 0x7fu, v = w & 0xffffffu;
    for (int k = 0; k < PORT_QUESTS; k++) {
        if (port_monsters[m].quests[k] != id) continue;
        if (s_wait[m][k] != now) {
            if (w && kind == QG_DEMO)
                logf("mhgu-de: %s quest %u waits: GU intro cutscene %u not seen yet", port_monsters[m].name, id, v);
            else if (w && kind == QG_HUNT)
                logf("mhgu-de: %s quest %u waits: GU monster (registry index %u) not slain or captured yet",
                     port_monsters[m].name, id, v);
            else if (w)
                logf("mhgu-de: %s quest %u waits: unknown condition kind %u", port_monsters[m].name, id, kind);
            else if (s_wait[m][k] > 1)
                logf("mhgu-de: %s quest %u open: its GU monsters are met", port_monsters[m].name, id);
            s_wait[m][k] = now;
        }
        break;
    }
    return !w;
}

/* 0x3b2174(_, id) -> bool: "quest unlocked?" (script check_quest_unlocked has no rule for our IDs). Mid hook 0x3b2194,
 * before its check call 0x3d7e90: r1 = &result byte, r2 = id; nonzero -> 0x3b219c returns the byte (build.py
 * MID_EXIT). Not at the entry: the Forge plugin Key Quest Markers checks its first 0x20 bytes (issue #10). A ported
 * quest follows its star board (star_board_open): answering 1 let the Hunt of the Day list ported quests of ranks
 * not reached yet, and the village take them (issue #46); a village quest with a QGAT record also waits for its GU
 * monsters (gate_open). Tours stay unlocked; a shared package's quest follows its board as a monster's. An Apex
 * Deviant quest (apex_dev.h) opens once its matching Special Permit quest is cleared (GU's cleared map). */
int quest_unlocked_c(uint32_t *regs)
{
    int m = port_quest_owner(regs[R2], 0), t = port_tour_of(regs[R2]);
    uint32_t src = apex_dev_source(regs[R2]);
    if (m >= 0 ? !port_installed(m) : !port_tour_present(t)) return 0;
    if (src) {                                /* an Apex Deviant quest: once its matching permit quest is cleared */
        static uint8_t s_open[APEX_DEV_LINES][3];      /* 0 not asked, 1 locked, 2 open (logged on a change) */
        uint8_t *save = *(uint8_t *volatile *)MAIN(0x1897f78u), *o = &s_open[src / 100 % 100 - 1][apex_dev_level(src)];
        uint8_t open = (uint8_t)(save && questCleared(save + 0x42c, src));
        if (*o != open + 1) {
            if (open) logf("apex-dev: quest %u unlocked (%u cleared)", regs[R2], src);
            *o = (uint8_t)(open + 1);
        }
        *(uint8_t *)(uintptr_t)regs[R1] = open;
        return 1;
    }
    *(uint8_t *)(uintptr_t)regs[R1] = (uint8_t)((m < 0 && port_tours[t].tour) ||
                                                 (star_board_open(regs[R2]) && (m < 0 || gate_open(m, regs[R2]))));
    return 1;
}

/* 0x3bb318(boards, quest ID, star, record) -> void: puts a quest on its star board, appended, unless the board already
 * holds that ID (C). Callers: the regular boards' builder 0x3bab28.. (per loaded quest, in quest-list order: record
 * = 0x39b848(0x3ba50c(boards, ID), 0), star = s8 record +14 = questData +0x12, C) and the event boards' 0x3bc234 /
 * 0x3bc458. A board shows its quests in the order they are put, so a quest put early keeps that place: the builder's
 * own call later finds it there.
 * - GU's tours lead their boards (the maintainer, 2026-11-10): before a board's first quest that is no tour (record
 *   +0x0c = questData +0x10 type, 3 = Harvest Tour), our tours of that board go in first.
 * - Each ported quest follows its anchor, a GU quest of its board (port_boards, tools/board_order.py: GU's own block
 *   order, NEWSAVE_MAPREWORK.md C10): before the builder puts the first regular quest listed after the anchor, the
 *   ported quests anchored before it go in, in anchor order. That quest can be on another board: board_put puts each
 *   on its own (record +14), which holds its quests listed up to the anchor at that point. Waiting for the next quest
 *   of the same board instead left a quest anchored on its board's last regular quest (Red Khezu's 11256 / 11259 after
 *   11246 on hub G2) to its own list entry at the list's end, behind GU's later quests of that board with IDs from
 *   20000 on (the Prowler quest 111201), which this hook skips. A locked anchor or a locked next quest doesn't matter:
 *   list indexes decide. A ported quest whose anchor is not in the list keeps its place at the end. */
typedef void *(*qres_find_t)(void *boards, uint32_t id);
typedef uint8_t *(*qres_record_t)(void *res, uint32_t k);
typedef void (*board_put_t)(void *boards, uint32_t id, uint32_t star, void *record);
#define qres_find FN(qres_find_t, 0x3ba50c)
#define qres_record FN(qres_record_t, 0x39b848)
#define board_put FN(board_put_t, 0x3bb318)
#define QD_TYPE_TOUR 3
#define REGULAR_MAX 20000u                    /* board quest IDs: village < 10000, hub 10000..19999 */
#define BOARD_MAX 128                         /* port_board_n: 49 monsters' quests + 28 frenzy quests (2026-11-29) */

/* the quest list's entries (quest_group in memory): count, entry k's ID */
static uint32_t qg_list(uint32_t *e)
{
    uint32_t mgr = *(volatile uint32_t *)MAIN(0x188ad90u), grp;
    if (!mgr || !(grp = FIELD(uint32_t, mgr, 0xb4)) || !(*e = FIELD(uint32_t, grp, 0x6c))) return 0;
    return FIELD(uint32_t, grp, 0x64);
}
#define QG_ID(e, k) (*(volatile uint32_t *)(uintptr_t)((e) + 12 * (k) + 4))

/* the ported quest b's board record in this pass (looked up once per pass: 0 = not on any board here, i.e. not
 * installed, not present or not loaded) */
static uint8_t *s_brec[BOARD_MAX];
static uint8_t s_bseen[BOARD_MAX];
static uint8_t *board_rec(void *boards, int b)
{
    const struct port_board *pb = &port_boards[b];
    if (!s_bseen[b]) {
        s_bseen[b] = 1;
        s_brec[b] = 0;
        if (pb->monster == PORT_BOARD_PKG ? port_tour_present(pb->k)
                                          : port_installed(pb->monster) && port_quest_present(pb->monster, pb->k)) {
            void *res = qres_find(boards, pb->quest);
            uint8_t *r = res ? qres_record(res, 0) : 0;
            if (r && FIELD(uint32_t, r, 8) == pb->quest) s_brec[b] = r;
        }
    }
    return s_brec[b];
}

static void board_place_ported(void *boards, uint32_t id, uint32_t star)
{
    static uint32_t s_e, s_n, s_cur, s_last;  /* the list the anchors were found in; cursor; last call's index */
    static uint32_t s_aidx[BOARD_MAX];        /* each anchor's list index (0xffffffff = not listed) */
    static uint8_t s_order[BOARD_MAX];        /* port_boards rows by anchor index */
    static uint8_t s_done[BOARD_MAX], s_logged[BOARD_MAX];
    static void *s_boards;
    uint32_t e, n = qg_list(&e), idx, k;
    int nb = port_board_n < BOARD_MAX ? port_board_n : BOARD_MAX;
    if (!n || !nb) return;
    if (e != s_e || n != s_n) {               /* a new list: find the anchors (60k reads, once per load) */
        s_e = e, s_n = n, s_cur = 0, s_last = 0xffffffffu;
        for (int b = 0; b < nb; b++) {
            s_aidx[b] = 0xffffffffu;
            for (k = 0; k < n; k++)
                if (QG_ID(e, k) == port_boards[b].after) { s_aidx[b] = k; break; }
            if (s_aidx[b] == 0xffffffffu)
                logf("mhgu-de: board: quest %u's anchor %u is not listed (stays last)", port_boards[b].quest,
                     port_boards[b].after);
            int j = b;                        /* insertion by anchor index, ties in table order */
            while (j > 0 && s_aidx[s_order[j - 1]] > s_aidx[b]) { s_order[j] = s_order[j - 1]; j--; }
            s_order[j] = (uint8_t)b;
        }
    }
    for (k = 0; k < n; k++) {                 /* this quest's index: the builder walks the list in order */
        uint32_t c = (s_cur + k) % n;
        if (QG_ID(e, c) == id) break;
    }
    if (k == n) return;                       /* not listed (an event board's quest) */
    idx = (s_cur + k) % n;
    s_cur = idx;
    /* the raised caps (build.py QUEST_LIMIT_SITES): the fullest star board of a pass. board_put 0x3bb318 counts per
     * board slot (u16 at L+0x38 + 2 * slot, slots 0..23, C) and the pass starts on cleared counts (playtest 2 logged
     * 0 there), so the top is kept while the pass runs and logged when the next one starts */
    static uint32_t s_top, s_top_slot;
    if (boards != s_boards || idx < s_last || s_last == 0xffffffffu) {      /* a new pass */
        static uint32_t s_n;
        if (++s_n <= 8)
            logf("mhgu-de: board pass: %u quests loaded (list %u), previous pass's fullest board slot %u: %u quests",
                 FIELD(uint32_t, boards, 0x28), n, s_top_slot, s_top);
        s_top = s_top_slot = 0;
        for (k = 0; k < BOARD_MAX; k++) s_done[k] = s_bseen[k] = 0;
    }
    for (k = 0; k < 24; k++)
        if (FIELD(uint16_t, boards, 0x38 + 2 * k) > s_top) s_top = FIELD(uint16_t, boards, 0x38 + 2 * k), s_top_slot = k;
    s_boards = boards, s_last = idx;
    for (int o = 0; o < nb; o++) {
        int b = s_order[o];
        if (s_aidx[b] >= idx) break;          /* anchors in order: the rest come later */
        if (s_done[b] || (port_boards[b].quest < 10000u) != (id < 10000u)) continue;
        uint8_t *r = board_rec(boards, b);
        s_done[b] = 1;
        if (!r) continue;
        board_put(boards, port_boards[b].quest, (uint16_t)(int16_t)(int8_t)r[14], r);
        if (!s_logged[b]) {
            s_logged[b] = 1;
            logf("mhgu-de: board: quest %u put after %u (list %u), before quest %u (list %u, star %u)",
                 port_boards[b].quest, port_boards[b].after, s_aidx[b], id, idx, star);
        }
    }
}

/* our IDs below REGULAR_MAX (port_monsters' quests, port_tours' rows): any other ID is GU's, so the builder's calls
 * for GU's quests skip port_tour_of's and port_quest_owner's walks of every table (~1000 instructions a call in MHGU
 * Recomp's interpreter, which runs board_put for the raised caps; MHGU_INTERP_STATS, 2026-12-06) */
static int our_quest(uint32_t id)
{
    static uint32_t s_ours[REGULAR_MAX / 32];
    static int s_ready;                       /* the board builder runs on one thread (tour_board_c's s_putting) */
    if (!s_ready) {
        for (int m = 0; m < PORT_N; m++)
            for (int k = 0; k < PORT_QUESTS; k++) {
                uint32_t q = port_monsters[m].quests[k];
                if (q < REGULAR_MAX) s_ours[q / 32] |= 1u << (q % 32);
            }
        for (int t = 0; t < PORT_TOUR_N; t++)
            if (port_tours[t].quest < REGULAR_MAX) s_ours[port_tours[t].quest / 32] |= 1u << (port_tours[t].quest % 32);
        s_ready = 1;
    }
    return id < REGULAR_MAX && (s_ours[id / 32] >> (id % 32) & 1);
}

/* The Apex Deviant quests' own permit lists (apex_dev.h). GU's permit case of board_put files a quest by its ID's line
 * and appends a new ID to that line's list (manager +0x1b4: 18 x 16 IDs, u16 counts at +0x1b8, at most 16; C), so it
 * would add an Apex ID to GU's own Special Permit lists (notes/apex-deviants.md "Permit lists"). Each goes into this
 * table of the same layout instead, in level order (G2, G4, EX: the screen 0x783fb0 lists a line from its first
 * quest), which the Frenzy category shows in place of GU's (Apex mode) */
#define BOARDS 0x188ae38u                     /* the quest boards: board_put's object, GU's list holder */
typedef uint32_t (*quest_avail_t)(uint32_t id, uint32_t a, uint32_t b);
static uint32_t s_apex_list[APEX_DEV_LINES][16];
static uint16_t s_apex_n[APEX_DEV_LINES];
static void apex_dev_put(uint32_t id, uint32_t src)
{
    uint32_t line = src / 100 % 100 - 1, *l = s_apex_list[line], n = s_apex_n[line], k;
    for (k = 0; k < n && l[k] < id; k++) ;
    if (k < n && l[k] == id) return;
    for (uint32_t j = n; j > k; j--) l[j] = l[j - 1];
    l[k] = id;
    s_apex_n[line] = (uint16_t)(n + 1);
    logf("apex-dev: quest %u filed in the Frenzy list of permit line %u", id, line + 1);
}

/* the counter's Frenzy row is open while a Deviant's list has its first quest available: GU's builder 0x783074 opens
 * Special Permit by the same test on its lines (0x54af8c(ID, 0xff, 0) == 1, C) */
int apex_dev_listed(void)
{
    for (int k = 0; k < APEX_DEV_LINES; k++)
        if (s_apex_n[k] && FN(quest_avail_t, 0x54af8c)(s_apex_list[k][0], 0xff, 0) == 1) return 1;
    return 0;
}

/* Apex mode (apex_tab.c): the boards' permit lists are ours, so GU's Special Permit screens list the Apex quests.
 * The boards hold a pointer to 18 x 16 IDs at +0x1b4 (the accessor 0x3bc9e0, C) and the u16 counts at +0x1b8; on
 * saves GU's and puts ours in, off puts GU's back in the boards it took them from */
static uint8_t *s_apex_b;     /* the boards in Apex mode, 0 = off */

void apex_dev_mode(int on)
{
    static uint32_t s_list;
    static uint16_t s_n[APEX_DEV_LINES];
    uint8_t *b = on ? *(uint8_t **)MAIN(BOARDS) : s_apex_b;
    if (!b || !on == !s_apex_b) return;
    if (on) {
        s_list = FIELD(uint32_t, b, 0x1b4);
        FIELD(uint32_t, b, 0x1b4) = (uint32_t)(uintptr_t)s_apex_list;
    } else FIELD(uint32_t, b, 0x1b4) = s_list;
    for (int k = 0; k < APEX_DEV_LINES; k++) {
        uint16_t *c = &FIELD(uint16_t, b, 0x1b8 + 2 * k);
        if (on) s_n[k] = *c, *c = s_apex_n[k];
        else *c = s_n[k];
    }
    s_apex_b = on ? b : 0;
    logf("apex-dev: Frenzy tab: Apex mode %s", on ? "on" : "off");
}

/* GU frees the boards' list block (+0x1b4, through its allocator's vtable +0x34) when it releases or rebuilds the
 * boards: 0x3b62d8 (all) at 0x3b63cc, 0x3b651c (incremental, at departure) at 0x3b6710, the board pass 0x3ba8fc at
 * 0x3ba930, each `ldr r1, [r4, #0x1b4]` with r4 = the boards (C). The pass's hook is at its `mov r4, r0` 0x3ba900
 * (r0 = the boards): 0x3ba930's hook window entry is em057_01_vparams', and 0x3ba90c branches to 0x3ba930. Apex mode
 * left on there handed it our static table: the "Resource" heap's lock word became 0x41848000 and the next
 * allocation waited on it forever (the game froze at departure, 2026-12-09: gdb on the frozen MHGU Recomp, the main
 * thread in svc_arbitrate_lock under 0x3b651c). Hooks before each read: GU's own block goes back first. */
static void apex_free_guard(uint32_t boards)
{
    if (s_apex_b && boards == (uint32_t)(uintptr_t)s_apex_b) apex_dev_mode(0);
}

int apex_free_all_c(uint32_t *regs)     { apex_free_guard(regs[R4]); return 0; }
int apex_free_release_c(uint32_t *regs) { apex_free_guard(regs[R4]); return 0; }
int apex_free_pass_c(uint32_t *regs)    { apex_free_guard(regs[R0]); return 0; }

/* the counter's accept 0x784e94, Special Permit mode, right after it read the ticket cost through the lists
 * (0x54cf10 at 0x784fcc: 0 in every Apex slot, decision 8): nothing reads the Apex lists after that */
int apex_accept_c(uint32_t *regs)
{
    (void)regs;
    apex_dev_mode(0);
    return 0;
}

/* the quests put on the 24 board slots so far (board_put's u16 counts at +0x38, cleared when a pass starts) */
static uint32_t board_total(void *boards)
{
    uint32_t n = 0;
    for (int k = 0; k < 24; k++) n += FIELD(uint16_t, boards, 0x38 + 2 * k);
    return n;
}

int tour_board_c(uint32_t *regs)
{
    static int s_putting;
    static uint32_t s_logged;                 /* bit k: tour k's first placement logged */
    /* per tour: its board star + 1 (its questData's, constant: read once, 0 = not read yet) and whether it is on its
     * board this pass, so its record is looked up and put once a pass, not for every quest of its board (each
     * board_put of a placed quest still ran GU's duplicate scans, interpreted). A pass starts on cleared counts: a
     * lower total than after our last puts, or other boards, is a new one */
    static uint8_t s_tstar[PORT_TOUR_N], s_tput[PORT_TOUR_N];
    static void *s_tboards;
    static uint32_t s_ttotal;
    void *boards = (void *)(uintptr_t)regs[R0];
    uint32_t id = regs[R1], star1 = (uint8_t)(regs[R2] + 1), src = apex_dev_source(id);
    apex_dev_mode(0);                         /* a pass fills GU's lists, never ours */
    if (src) {                                /* GU's body skipped: never on GU's own lists */
        apex_dev_put(id, src);
        return 1;
    }
    int our = our_quest(id);
    const uint8_t *rec = (const uint8_t *)(uintptr_t)regs[R3];
    if (our && port_tour_of(id) >= 0) return 0;
    if (s_putting || !rec || id >= REGULAR_MAX) return 0;          /* events */
    s_putting = 1;
    if (rec[0x0c] != QD_TYPE_TOUR) {                                   /* GU's tours lead, then ours */
        if (boards != s_tboards || board_total(boards) < s_ttotal)
            for (int k = 0; k < PORT_TOUR_N; k++) s_tput[k] = 0;
        s_tboards = boards;
        for (int k = 0; k < PORT_TOUR_N; k++) {
            const struct port_tour *pt = &port_tours[k];
            if (!pt->tour || s_tput[k] || (pt->quest < 10000u) != (id < 10000u) || (s_tstar[k] && s_tstar[k] != star1) ||
                !port_tour_present(k)) continue;
            void *res = qres_find(boards, pt->quest);
            uint8_t *r = res ? qres_record(res, 0) : 0;
            if (!r || FIELD(uint32_t, r, 8) != pt->quest) continue;
            s_tstar[k] = (uint8_t)(r[14] + 1);
            if (s_tstar[k] != star1) continue;
            board_put(boards, pt->quest, (uint16_t)(int16_t)(int8_t)r[14], r);
            s_tput[k] = 1;
            if (k < 32 && !(s_logged >> k & 1)) {
                s_logged |= 1u << k;
                logf("mhgu-de: tour %u put on star board %u before quest %u", pt->quest, regs[R2], id);
            }
        }
        s_ttotal = board_total(boards);
    }
    if (!our || port_quest_owner(id, 0) < 0) board_place_ported(boards, id, regs[R2]);
    s_putting = 0;
    return 0;
}

/* A ported hub G quest on another G star than its ID's digits (Black Diablos' 11378..11380: 113NN IDs, star byte 14,
 * because no 114NN ID is free; the user, 2026-11-29). GU puts every quest on its board, star tab, star list and Hunt of
 * the Day by the questData star (record +14, board_put above), and its ID tests only read the hub and the rank class
 * (is_G 0x3b9e50, the loader filter 0x3b8090: 113NN and 114NN are both hub G, C). The one place where ID star 13 and
 * 14 differ (C, two helpers' whole-binary scans) is the clear-award counter 0x3b85d8 (this = [0x188ae38], called from
 * 0x6c02c8 after the save update): per listed quest it takes r9 = (id / 100) % 100 and counts the uncleared quests of
 * each G star (slots star + 51 / + 55, 0x3b8f64..0x3b9024) for the "all G★N quests cleared" awards (save
 * [0x1897f78]+0xc70, 0x3f1950; S). Mid hook 0x3b87ec `rsb r9, r2, r1, lsr #5` (re-run after this, then `movw r2,
 * #0x5ac5`): r0 = id / 100 = r1 >> 5, r2 = (id / 10000) * 100, r4 = id % 100 (the mls at 0x3b87e8 ran), r8 = id (not
 * saved). regs[R2] = r0 - s makes r9 = s, the quest's board star. Every other quest, and a ported one whose record is
 * not loaded, keeps GU's counting. The loop runs once per listed quest (~1500 per call): one compare for GU's IDs.
 * The other ported hub quest with a mismatch, Tigerstripe Zamtrios' 11493 (ID star 14, on the G3 board), now counts
 * under G3 too (seen in the user's test log 2026-11-29). */
#define AWARD_G_FIRST 11u
#define AWARD_G_LAST 14u
int quest_award_star_c(uint32_t *regs)
{
    static uint32_t s_lo, s_hi, s_logged;
    uint32_t id = regs[R0] * 100u + regs[R4], star = regs[R0] % 100u;
    if (!s_hi) {                              /* the ported hub G IDs' range, once (none: an empty range) */
        s_lo = ~0u, s_hi = 1;
        for (int m = 0; m < PORT_N; m++)
            for (int k = 0; k < PORT_QUESTS; k++) {
                uint32_t q = port_monsters[m].quests[k];
                if (q / 10000u != 1u || (q / 100u) % 100u < AWARD_G_FIRST || (q / 100u) % 100u > AWARD_G_LAST) continue;
                if (q < s_lo) s_lo = q;
                if (q > s_hi) s_hi = q;
            }
    }
    if (id < s_lo || id > s_hi || star < AWARD_G_FIRST || star > AWARD_G_LAST) return 0;
    int m = port_quest_owner(id, 0);
    if (m < 0 || !port_installed(m)) return 0;
    void *mgr = *(void *volatile *)MAIN(0x188ae38u);
    void *res = mgr ? qres_find(mgr, id) : 0;
    uint8_t *r = res ? qres_record(res, 0) : 0;
    if (!r || FIELD(uint32_t, r, 8) != id) return 0;
    uint32_t s = (uint8_t)r[14];
    if (s < AWARD_G_FIRST || s > AWARD_G_LAST || s == star) return 0;
    regs[R2] = regs[R0] - s;
    if (s_logged++ < 4) logf("mhgu-de: award count: quest %u counts as G star %u (ID star %u)", id, s, star);
    return 0;
}

/* 0x3b85d8's duplicate test (0x3b9718..0x3b975c): a listed quest counts only if no later entry holds its ID, and GU
 * walks the rest of the list for it through the getter 0x39bd1c (entries + 12 * j below the count +0x64, else 0, C):
 * ~1.3 M getter calls over 1626 entries. quest_award_star keeps 0x3b85d8 in MHGU Recomp's interpreter, where each of
 * those calls crosses out of it: a ~150 ms stall at every quest departure, the one time 0x3b85d8 runs
 * (MHGU_INTERP_STATS and the log's timestamps, 2026-12-06). Each ID's last index, built once per call, answers the
 * same question; GU's walk still runs for an entry with a later twin. Mid hook at `add r4, r7, #1` (r7 = k, r8 = the
 * ID, never 0 here, r10 = the count, r11 = the list); nonzero -> 0x3b9770, the counting path (r4 is set again there
 * before any read). */
#define DUP_SLOTS 4096u                       /* a power of two, at least twice the list */
static uint32_t s_dup_id[DUP_SLOTS];          /* 0 = empty */
static uint16_t s_dup_last[DUP_SLOTS];
static uint32_t dup_slot(uint32_t id)
{
    uint32_t s = (id * 2654435761u) >> 20 & (DUP_SLOTS - 1);
    while (s_dup_id[s] && s_dup_id[s] != id) s = (s + 1) & (DUP_SLOTS - 1);
    return s;
}

static void dup_index(uint32_t e, uint32_t n)
{
    for (uint32_t s = 0; s < DUP_SLOTS; s++) s_dup_id[s] = 0;
    for (uint32_t j = 0; j < n; j++) {
        uint32_t q = *(volatile uint32_t *)(uintptr_t)(e + 12 * j + 4), s;
        if (!q) continue;
        s = dup_slot(q);
        s_dup_id[s] = q;
        s_dup_last[s] = (uint16_t)j;
    }
}

HI_ENTRY(quest_award_dup)
{
    static uint32_t s_list, s_e, s_n, s_k;
    uint32_t k = hi[1], id = hi[2], n = hi[4], list = hi[5], e = list ? FIELD(uint32_t, list, 0x6c) : 0, s;
    (void)regs;
    if (!e || n > DUP_SLOTS / 2) return 0;                    /* GU's walk */
    if (list != s_list || e != s_e || n != s_n || k <= s_k) { /* a new call: index the list */
        dup_index(e, n);
        s_list = list, s_e = e, s_n = n;
    }
    s_k = k;
    s = dup_slot(id);
    if (s_dup_id[s] != id || s_dup_last[s] < k) {             /* entry k holds id: a table of an older list */
        dup_index(e, n);
        s = dup_slot(id);
    }
    return s_dup_last[s] <= k;
}

/* 0x7ca340(out, const char *s, n): UTF-8 helper (8 callers), strlen(s) first. Abandoning the Gogmazios quest crashed
 * here with s = NULL while the quest setup had been skipped (null questLink, fixed in the arc layout). Safety net: a
 * null string becomes "" (the helper's own length-0 path), logged with the caller so a remaining source can be
 * found. */
int utf8_null_guard_c(uint32_t *regs)
{
    static const char empty[1];
    static uint32_t s_n;
    if (regs[R1]) return 0;
    regs[R1] = (uint32_t)(uintptr_t)empty;
    if (++s_n <= 20) logf("mhgu-de: null string to 0x7ca340 from lr=%x (quest %u)", regs[LR] - MAIN_BASE,
                          port_quest_id());
    return 0;
}

/* MH4U's second intruder on our tours (D19; NEWSAVE_MAPREWORK.md C6c). GU keeps one intruder per quest (C): the
 * quest start rolls one index into the quest manager's +0x165d (0x3ab588: a weighted pick, or 0xff = none) and its
 * minute into +0x165f (minute +0xCD at the chance +0xCE, then +3 min and +10 % per miss, as MH4U), and the scheduler
 * 0x3a08e8 brings it while +0x165e (intruders that came) is 0 and fewer than 2 large monsters are out. MH4U also rolls
 * a second one from the remaining entries, whose checks start 5 minutes after the first came at 0 %, then every 3
 * minutes at +10 % (C, 4U 0x69e0cc / 0x6a6d2c). Online, the host's roll reaches the guests with two u16 the host draws
 * at quest start, +0x1550 / +0x1552 (0x3acb58, packet 0x3ad394 / 0x3ad71c): the second roll is a hash of them, so
 * every machine computes the same one. Hook 0x3a1808 (r1 = the manager), in the scheduler's state 6 after an
 * intruder slot's spawn, before GU counts it: our tours and the shared packages' quests (the frenzy quests with 4U
 * intruders, port_tours) get the second intruder armed in GU's own fields (+0x165d
 * the pick, +0x165f its minute, +0x165e left at 0); nonzero skips GU's count (build.py MID_EXIT -> 0x3a1814). */
#define QM_SEED 0x1550u         /* 2 x u16, host random, synced */
#define QM_INTR 0x165du         /* u8 intruder index 0..2 (boss slot 2..4), 0xff none */
#define QM_INTR_N 0x165eu       /* u8 intruders that came */
#define QM_INTR_MIN 0x165fu     /* u8 the quest minute it comes at */
#define QM_LIMIT 0xccu          /* int the quest's minutes */
#define QM_REC 0xa4u            /* the running quest's record: weights at +0xdc + index (questData +0xD2 + index) */

static uint32_t intr_rand(uint32_t *s)
{
    *s ^= *s << 13; *s ^= *s >> 17; *s ^= *s << 5;
    return *s;
}

int intruder_came_c(uint32_t *regs)
{
    static uint32_t s_done;     /* the seed of the quest whose second intruder was handled */
    uint8_t *m = (uint8_t *)(uintptr_t)regs[R1];
    uint32_t id = port_quest_id(), rec, seed, h = 2166136261u, i, pick = 3, r, minute, chance, limit;
    if (!m || port_tour_of(id) < 0 || m[QM_INTR_N] != 0 || m[QM_INTR] > 2) return 0;
    rec = FIELD(uint32_t, m, QM_REC);
    seed = FIELD(uint32_t, m, QM_SEED);
    if (!rec || seed == s_done) return 0;           /* the second intruder came (or there is none): GU counts it */
    s_done = seed;
    for (i = 0; i < 4; i++) h = (h ^ (id >> 8 * i & 0xffu)) * 16777619u;
    for (i = 0; i < 4; i++) h = (h ^ (seed >> 8 * i & 0xffu)) * 16777619u;
    h = (h ^ m[QM_INTR]) * 16777619u;
    h = (h ^ m[QM_INTR_MIN]) * 16777619u;
    if (!h) h = 1;
    r = intr_rand(&h) % 100;                        /* MH4U's walk: weight <= r goes on, so weight 0 never comes */
    for (i = 0; i < 3; i++) {
        uint32_t w = FIELD(uint8_t, rec, 0xdc + i);
        if (i == m[QM_INTR] || !w) continue;
        if (w <= r) { r -= w; continue; }
        pick = i;
        break;
    }
    if (pick > 2) {
        logf("mhgu-de: tour %u: intruder %u came at minute %u; no second intruder", id, m[QM_INTR] + 2u, m[QM_INTR_MIN]);
        return 0;
    }
    limit = FIELD(uint32_t, m, QM_LIMIT);
    for (minute = m[QM_INTR_MIN] + 5u, chance = 0; minute < limit; minute += 3, chance += 10)
        if (intr_rand(&h) % 100 < chance) break;
    if (minute >= limit || minute > 255) {
        logf("mhgu-de: tour %u: second intruder (slot %u) would come after the time limit: none", id, pick + 2);
        return 0;
    }
    logf("mhgu-de: tour %u: intruder %u came at minute %u; second intruder armed: slot %u at minute %u", id,
         m[QM_INTR] + 2u, m[QM_INTR_MIN], pick + 2, minute);
    m[QM_INTR] = (uint8_t)pick;
    m[QM_INTR_MIN] = (uint8_t)minute;
    return 1;                                       /* GU's count stays 0: its own check brings the second */
}

/* A guest added to another package's quest (allocations.toml guest_add, a guest_in quest; the quest file stays as
 * shipped): a 4U intruder that quest's builder left out because GU lacked it (Azure Rathalos in Black Gravios' 11430 =
 * 4U m10923, Pink Rathian in Tigerstripe Zamtrios' 11493 = m10821, Tigerstripe Zamtrios in Shrouded Nerscylla's 11370
 * = m10902). While the guest's package is installed, the
 * objective init (frenzy.c frenzy_subq_init, before port_intruder_strip and GU's roll) fills an empty intruder slot as
 * the quest's builder would have (tools/quest4u.py intruders_gu; the guest's quest builder asserts the row,
 * guest_add_check): the record (cQuestData, main.c port_intruder_strip's layout: mEmType_(slot + 1) +0x64 + 14 slot =
 * the guest's standin_id, swapped at spawn as any guest, main.c standin_swap; restore / vital / attack / other /
 * difficulty at +4..+8, size u16 +0xa, size table +0xc, stamina +0xd = a GU intruder record of the quest's rank, 4U's
 * size), its weight (+0xdc + slot - 2: 4U's), its hunter requirement (+0xd9 + slot - 2: 0) and the quest chance grown
 * by the added weight's share (+0xd6: c (all + w) / all, half up: the builder's kept-share rule backwards, so the quest
 * has 4U's chance with the guest; port_intruder_strip keeps it when it takes an absent upgrade's slot out). Its spawn:
 * GU's fill 0x3aadcc (called at 0x3ac814, after this hook, C) builds each boss slot's spawn record (quest + 0x1324 + 36
 * slot) from the record and the slot's set object (quest + 0x13dc + 4 slot, set by the quest setup 0x3ade34 from
 * questLink: 0x39d45c = element 0 of the rSetEmMain, 28 B: +4 round, +8 area, +0xc yaw in degrees (x 182.044 -> u16,
 * the fill's constant 0x3aaf5c), +0x10 x / y / z; an area of 0 skips the slot, which is why the shipped empty slot's
 * b_m00em000_00 adds nothing, C); the slot's pointer is set to the row's own set (4U's intruder area, yaw and
 * position, round 0 as quest4u.intruders_gu). Other readers of the pointer: +4 only (0x3a1f98, 0x3aa0dc, C);
 * 0x39e190 / 0x39f280 clear the array. The intruder's arc comes as any guest's (main.c em_arc_request: the stand-in's
 * request brings the guest's): GU's quest-start requests take boss slots 0 / 1 only (0x3adbcc, 0x3b50dc, C), an
 * intruder's comes from its spawn record when it arrives (S). A slot that is not empty (the owner's file changed) is
 * left alone and logged. The quest's texts and board icons stay the owner's: 4U names no intruder there either
 * (m10923 / m10821: +0xE8 icons 43 / 102 and DANGER 84, the "other monsters" line small monsters only, C). */
struct guest_add {
    uint16_t quest, id;                     /* the guest's em_id */
    uint8_t slot, weight;                   /* boss slot 2..4, 4U's weight */
    uint8_t restore, vital, attack, other, diff;
    uint16_t size;
    uint8_t size_tbl, stamina, area;
    float yaw, x, y, z;                     /* 4U's u16 angle in degrees (quest4u.degrees) */
};
static const struct guest_add s_guest_adds[PORT_GUEST_ADD_COUNT] = PORT_GUEST_ADDS;   /* alloc.h (tools/alloc.py) */
#define GUEST_ADDS PORT_GUEST_ADD_COUNT
static uint32_t s_guest_sets[GUEST_ADDS][7];   /* the rows' set objects: {0, round, area, yaw, x, y, z} */

#define QA_BOSS   0x64u
#define QA_CHANCE 0xd6u
#define QA_LIMIT  0xd9u
#define QA_WEIGHT 0xdcu
#define QA_SETS   0x13dcu

void port_guest_add(uint8_t *quest)
{
    uint8_t *rec = quest ? FIELD(uint8_t *, quest, 0xa4) : 0;
    uint32_t qid = quest ? FIELD(uint32_t, quest, 0xe0) : 0;
    for (uint32_t i = 0; rec && i < GUEST_ADDS; i++) {
        const struct guest_add *g = &s_guest_adds[i];
        int m = port_by_em(g->id);
        if (g->quest != qid || m < 0 || !port_installed(m) || port_guest_index(m, qid) < 0) continue;
        uint8_t *b = rec + QA_BOSS + 14 * g->slot, *w = rec + QA_WEIGHT + g->slot - 2;
        uint32_t *set = s_guest_sets[i], **ps = (uint32_t **)(quest + QA_SETS + 4 * g->slot);
        uint32_t all = rec[QA_WEIGHT] + rec[QA_WEIGHT + 1] + rec[QA_WEIGHT + 2], c = rec[QA_CHANCE];
        if (FIELD(uint16_t, b, 0) == port_monsters[m].standin_id && *w == g->weight && *ps == set)
            continue;   /* replay */
        if (FIELD(uint16_t, b, 0) || *w || !all || (*ps && (*ps)[2])) {
            logf("mhgu-de: quest %u: %s not added: intruder slot %u is not empty (%x, weight %u) or the quest has no "
                 "intruders", qid, port_monsters[m].name, g->slot, FIELD(uint16_t, b, 0), *w);
            continue;
        }
        FIELD(uint16_t, b, 0) = port_monsters[m].standin_id;
        b[2] = 0; b[3] = 0; b[4] = g->restore; b[5] = g->vital; b[6] = g->attack; b[7] = g->other; b[8] = g->diff;
        b[9] = 0;
        FIELD(uint16_t, b, 0xa) = g->size;
        b[0xc] = g->size_tbl; b[0xd] = g->stamina;
        rec[QA_LIMIT + g->slot - 2] = 0;
        *w = g->weight;
        rec[QA_CHANCE] = (uint8_t)((c * (all + g->weight) * 2 + all) / (2 * all));
        set[0] = 0; set[1] = 0; set[2] = g->area;
        FIELD(float, set, 0xc) = g->yaw; FIELD(float, set, 0x10) = g->x; FIELD(float, set, 0x14) = g->y;
        FIELD(float, set, 0x18) = g->z;
        *ps = set;
        logf("mhgu-de: quest %u: %s added as intruder slot %u (stand-in %x, weight %u, area %u), chance %u -> %u %%",
             qid, port_monsters[m].name, g->slot, port_monsters[m].standin_id, g->weight, g->area, c, rec[QA_CHANCE]);
    }
}
