/* berserk.c: Berserk Tetsucabra (GU Tetsucabra variant 1, ID 0x142): GU's own class uEm066_00 runs it (package.toml gu_classes;
 * notes/plan.md). Its moves come from its own 4U AI table (tools/build_berserk_arc.py cmdtbl). 4U runs it in uEm022 with the Tetsucabra,
 * the Zamtrios and the Tigerstripe Zamtrios: of 4U's 32 tests of em 91 (C), 9 are family tests (21 / 22 / 91 / 92: it takes the
 * Tetsucabra's branch, as in GU's class, which runs the Tetsucabra only), 17 test it alone in the class and 6 in the shells uShell029..033;
 * GU's class keeps 15 tests of variant 1 (C), all one pattern after a motion start. The class branches GU dropped are listed in
 * notes/plan.md ("Classes"). This file holds the AI condition 15 (berserk_cond_c, below) and the test log (C unless marked):
 *  - each unit's first dispatch, its actions (with area, AI script, HP %, rage) and motions, on its slot 125 (the action dispatcher, every frame);
 *  - its part counters (rec+0x3bc + 12 * part, GU 0x9d428), a line at each change, so that a test log shows the breaks;
 *  - its HP in steps of 10 % and at 0, with the action.
 * Multiplayer: log only, it changes nothing. All addresses go through MAIN / FN; no fixed ranges.
 * Logs: prefix "btport:". */
#include <stdint.h>
#include "game.h"
#include "util.h"
#include "alloc.h"
#include "port.h"

enum { R0, R1, R2, R3, R4, R5, R12, LR };

#define EN_VARIANT (EN_ID + 5)      /* u8, set by setup 0x6fb14 from ID bits 8-11 */
#define EN_AREA    0x1054           /* u8 current area */
#define EN_SCRIPT  0x72fc           /* u8 group, u8 script of the running AI script */
#define MAX_LINES  3000u            /* a few minutes of fight */
#define IS_BT(p)   ((p) && FIELD(uint16_t, (p), EN_ID) == BERSERK_TETSUCABRA_EM_ID)
#define RAGE_ON(p) (FN(int (*)(void *), 0x8172c)(p))
#define N_UNITS    4                /* one diag state per unit (one Berserk Tetsucabra per quest; spare slots for a quest change) */

static int unit_gone(void *u) { return !u || !FIELD(uint32_t, u, EN_ID); }

static void part_watch(void *self)
{
    static struct { void *self; uint8_t count[8]; } s_p[N_UNITS];
    uint8_t *rec = FIELD(uint8_t *, self, EN_RECORD);
    __typeof__(&s_p[0]) u = 0;
    if (!rec) return;
    for (int i = 0; i < N_UNITS && !u; i++) if (s_p[i].self == self) u = &s_p[i];
    if (!u) {
        for (int i = 0; i < N_UNITS && !u; i++) if (unit_gone(s_p[i].self)) u = &s_p[i];
        if (!u) u = &s_p[0];
        u->self = self;
        for (int p = 0; p < 8; p++) u->count[p] = rec[0x3bc + 12 * p];
        return;
    }
    for (int p = 0; p < 8; p++) {
        uint8_t c = rec[0x3bc + 12 * p];
        if (c == u->count[p]) continue;
        u->count[p] = c;
        logf("btport: %x part %d count %u (action %u/%u, area %u)", FIELD(uint16_t, self, EN_ID), p, c,
             FIELD(uint8_t, self, EN_ACT_CAT), FIELD(uint8_t, self, EN_ACT_NUM), FIELD(uint8_t, self, EN_AREA));
    }
}

static void diag(void *self)
{
    static struct { void *self; uint32_t act, mot; int32_t hp10; } s_u[N_UNITS];
    static uint32_t s_lines, s_quest;
    if (port_quest_id() != s_quest) {                      /* each quest logs its own lines */
        s_quest = port_quest_id();
        for (int i = 0; i < N_UNITS; i++) s_u[i].self = 0;
        s_lines = 0;
    }
#ifdef BT_TEST_HP_PCT
    {   /* test builds (GOG_DEFINES=BT_TEST_HP_PCT=n): each unit starts at n % of its max HP once (short kill / capture tests) */
        static void *s_hp_set[N_UNITS];
        uint8_t *r = FIELD(uint8_t *, self, EN_RECORD);
        int32_t hp = r ? FIELD(int32_t, r, REC_HP) : 0, mx = r ? FIELD(int32_t, r, REC_HP + 4) : 0;
        int seen = 0;
        for (int i = 0; i < N_UNITS; i++) seen |= s_hp_set[i] == self;
        if (!seen && mx > 0 && hp == mx) {
            for (int i = 0; i < N_UNITS; i++) if (!s_hp_set[i] || i == N_UNITS - 1) { s_hp_set[i] = self; break; }
            FIELD(int32_t, r, REC_HP) = mx * BT_TEST_HP_PCT / 100;
        }
    }
#endif
    if (s_lines >= MAX_LINES) return;
    __typeof__(&s_u[0]) u = 0;
    for (int i = 0; i < N_UNITS && !u; i++) if (s_u[i].self == self) u = &s_u[i];
    if (!u) {                                              /* a new unit: a free or gone slot */
        for (int i = 0; i < N_UNITS && !u; i++) if (unit_gone(s_u[i].self)) u = &s_u[i];
        if (!u) u = &s_u[0];
        u->self = self;
        u->act = u->mot = ~0u;
        u->hp10 = -1;
        s_lines++;
        logf("btport: bt %u = %x first dispatch, ID %x variant %u, index %u, quest %u", (uint32_t)(u - s_u), (uint32_t)(uintptr_t)self,
             FIELD(uint16_t, self, EN_ID), FIELD(uint8_t, self, EN_VARIANT), FIELD(uint8_t, self, EN_ID + 6), port_quest_id());
    }
    uint32_t act = (uint32_t)FIELD(uint8_t, self, EN_ACT_CAT) << 8 | FIELD(uint8_t, self, EN_ACT_NUM);
    uint32_t mot = curMotion(self);
    if (act != u->act) {
        uint8_t *r = FIELD(uint8_t *, self, EN_RECORD);
        int32_t mx = r ? FIELD(int32_t, r, REC_HP + 4) : 0;
        s_lines++;
        logf("btport: bt %u action %u/%u (motion %x) area %u script %u/%u hp %d%% rage %u", (uint32_t)(u - s_u), act >> 8, act & 0xff, mot,
             FIELD(uint8_t, self, EN_AREA), FIELD(uint8_t, self, EN_SCRIPT), FIELD(uint8_t, self, EN_SCRIPT + 1),
             mx > 0 ? FIELD(int32_t, r, REC_HP) * 100 / mx : -1, (uint32_t)RAGE_ON(self));
    } else if (mot != u->mot) {
        s_lines++;
        logf("btport: bt %u motion %x (action %u/%u)", (uint32_t)(u - s_u), mot, act >> 8, act & 0xff);
    }
    u->act = act;
    u->mot = mot;
    {   /* HP in steps of 10 % and at 0 */
        uint8_t *r = FIELD(uint8_t *, self, EN_RECORD);
        int32_t mx = r ? FIELD(int32_t, r, REC_HP + 4) : 0, hp = r ? FIELD(int32_t, r, REC_HP) : 0;
        int32_t s = mx > 0 ? (hp <= 0 ? 0 : 1 + hp * 10 / mx) : -1;
        if (s != u->hp10 && s >= 0 && s_lines < MAX_LINES) {
            if (u->hp10 >= 0) {
                s_lines++;
                logf("btport: bt %u hp %d%% (%d of %d) in action %u/%u", (uint32_t)(u - s_u), hp * 100 / mx, hp, mx, act >> 8, act & 0xff);
            }
            u->hp10 = s;
        }
    }
}

/* 0xf660bc = uEm066_00 slot 133, the class's AI condition switch (the AI table's op 0x6f asks it, r1 = the condition; GU answers 13, 14,
 * 16 and 17 and returns 0 for 15). 4U uEm022 slot 51 (0x759dbc), C:
 *  - case 15 (0x75a088) answers "is it em 91": 1 for Berserk Tetsucabra, 0 for the Tetsucabra. Its 4U table asks it 9 times (`6f 00 0f`,
 *    the same 9 as the Tetsucabra's 4U table; the branches hold actions 7/88..7/90, which GU's class runs), so without this hook it always
 *    took the Tetsucabra's way there.
 *  - case 14 (0x75a014) answers the tusk level from part 0's count (4U 0x94741c(this, 0)): for em 91 below 2 -> 1, 3 and more -> 3, else 2
 *    (the Tetsucabra: 0 -> 1, 2 and more -> 3, else 2). GU's 0xf66114 compares the count (0x9d428(this, 0)) with thresholds from its shared
 *    data (enemy+0x75f0, two per rank band), the same for both: Berserk Tetsucabra gets 4U's 2 / 3 here. Its table asks it 6 times.
 *  - case 17: 4U's (W+0x544 != 0) is asked only in its g16 s0, which GU never runs; GU's (rec+0x1bb bit 3, set by GU motion
 *    events 253 / 254 and action 71) is asked in GU's own patrol script 1/171 (`6f 11 CASE 01 ACT 7/249`), whose 7/249
 *    (GU 0xf63e4c(0)) has no 4U twin: it answers 0 for it, so that GU-only branch never runs (0.3.6, C for the reads).
 * Entry hook: conditions 14, 15 and 17 of Berserk Tetsucabra answer as 4U's, everything else runs GU's code. Multiplayer: an AI answer, on the
 * machine that runs its AI, as GU's own. */
#define PART_COUNT(p, k) (FN(uint32_t (*)(void *, uint32_t), 0x9d428)((p), (k)))
int berserk_cond_c(uint32_t *regs)
{
    void *self = (void *)regs[R0];
    static uint32_t s_n[2];
    uint32_t c = regs[R1], v;
    if ((c != 14u && c != 15u && c != 17u) || !IS_BT(self)) return 0;
    if (c == 17u) {     /* see the note above the function */
        static uint32_t s_17;
        if (++s_17 <= 10u)
            logf("btport: bt AI condition 17 -> 0 (GU's rock-swing bit not asked in its 4U table), in action %u/%u",
                 FIELD(uint8_t, self, EN_ACT_CAT), FIELD(uint8_t, self, EN_ACT_NUM));
        regs[R0] = 0u;
        return 1;
    }
    if (c == 15u) v = 1u;
    else {
        uint32_t n = PART_COUNT(self, 0u) & 0xffu;
        v = n < 2u ? 1u : n >= 3u ? 3u : 2u;
    }
    if (s_n[c - 14u] < 30u) {
        s_n[c - 14u]++;
        logf("btport: bt AI condition %u -> %u (4U's answer for it), in action %u/%u area %u", c, v, FIELD(uint8_t, self, EN_ACT_CAT),
             FIELD(uint8_t, self, EN_ACT_NUM), FIELD(uint8_t, self, EN_AREA));
    }
    regs[R0] = v;
    return 1;
}

/* 0x816f0: GU's "tired" for the AI table, op 0x24 (0x87068 -> 0x87090, its only caller, C). 4U 0x92e998: 0 if Apex now
 * (W+0x7e80 bit 5 = GU rec+0x5e08 bit 5), else stamina state W+0x51c (= rec+0x505) 2 or 3; no rage test. GU: state 1, 2 or 3
 * and not enraged (rec+0x518 != 1). So GU picked from its tired rows one think early (state 1 = stamina just ran out, 4U
 * promotes it to 2 at the next action start when not enraged) and never while enraged. Entry hook; every other monster runs
 * GU's test. Multiplayer: the AI's machine, as GU. */
int berserk_tired_c(uint32_t *regs)
{
    void *self = (void *)regs[R0];
    if (!IS_BT(self)) return 0;
    uint8_t *rec = FIELD(uint8_t *, self, EN_RECORD);
    if (!rec) return 0;
    uint32_t s = FIELD(uint8_t, rec, 0x505), rage = FIELD(uint8_t, rec, 0x518);
    uint32_t v = !(FIELD(uint8_t, rec, 0x5e08) & 0x20u) && (s & 0xfeu) == 2u;     /* 4U 0x92e998 */
    uint32_t g = rage != 1u && ((s & 0xfeu) == 2u || s == 1u);                     /* GU 0x816f0 */
    if (v != g) {
        static uint32_t s_n;
        if (++s_n <= 30u)
            logf("btport: AI tired test (op 0x24): stamina state %u rage %u -> %s (4U 0x92e998; GU would say %s), in action %u/%u",
                 s, rage, v ? "tired" : "not tired", g ? "tired" : "not tired", FIELD(uint8_t, self, EN_ACT_CAT),
                 FIELD(uint8_t, self, EN_ACT_NUM));
    }
    regs[R0] = v;
    return 1;
}

/* Its 1/26 (motion 0x31a): 4U 0x74c10c arms its records 41 / 42 for em 21 / 91 (0x74c1d4: r5 = 41, r6 = 42, the same
 * frames and order as GU's five calls 0xf5ce18..0xf5cea8), power 10 / 20; GU's 41 / 42 are other records (power 50). Its
 * own attack data carries 4U's 41 / 42 as 57 / 58 (tools/build_berserk_arc.py attack_data, ATK_41_42). Called from the
 * attackEx entry hook 0x7dc2c (monsters/stygian_zinogre/module/em057_01_fix.c em057_01_atk_c: one hook per site). */
#define BT_ATK_41 57u
#define BT_ATK_42 58u
void berserk_atk(uint32_t *regs)
{
    void *self = (void *)regs[R0];
    if (!IS_BT(self) || FIELD(uint8_t, self, EN_ACT_CAT) != 1 || FIELD(uint8_t, self, EN_ACT_NUM) != 26) return;
    if (regs[R1] != 0u || (regs[R2] != 41u && regs[R2] != 42u)) return;
    uint32_t to = regs[R2] == 41u ? BT_ATK_41 : BT_ATK_42;
    static uint32_t s_n;
    if (++s_n <= 20u) logf("btport: 1/26 attack %u -> its 4U record (%u) (4U 0x74c10c)", regs[R2], to);
    regs[R2] = to;
}

/* Its turn in 7/121 / 7/122 (C): 4U 0x754398 (the two actions: 0x756464[1 / 2] -> r1 = 0 / 1), its em-91 part 0x754548: in step 1
 * (W+0x144 = rec+0x1a1), when the quest rank is 5 or more (0x69ae70 = GU 0x3a8d68) or byte +0xa1 of [this+0x8d88] is set, between
 * frames 68 and 78 (0x91ab1c(this, 3, 0, 68.0, 78.0) = GU motionCheck kind 3) it turns toward its target slot with the offset 0xb555
 * (7/121) / 0x4aab (7/122), at most 0x222 per frame (0x91db84 = GU turnToTarget 0x76cc4, the same body). GU's twin of the action
 * (the Tetsucabra's) has no such turn. The +0xa1 flag: 4U's only store is 0 at its init (0x74a2e4; 0x7add60 is another
 * class), so the test is "rank 5 or more" alone (C for the stores, 2026-12-07; until then noted as a deviation). Run from the
 * slot-125 entry, before GU's step code of the same frame (S: the yaw is set within the frame as in 4U). */
typedef uint32_t (*quest_rank_t)(void *mgr);
#define questRank    FN(quest_rank_t, 0x3a8d68)
#define QUEST_MGR    (*(void **)MAIN(0x188ad90))
static void tusk_turn(void *self)
{
    uint32_t n = FIELD(uint8_t, self, EN_ACT_NUM);
    if (FIELD(uint8_t, self, EN_ACT_CAT) != 7 || (n != 121 && n != 122)) return;
    if (FIELD(uint8_t, FIELD(uint8_t *, self, EN_RECORD), REC_STEP0) != 1 || questRank(QUEST_MGR) < 5) return;
    if (!motionCheck(self, 3, 0, 68.0f, 78.0f)) return;
    int faced = turnToTarget(self, 0x222, n == 121 ? 0xb555u : 0x4aabu);
    static uint32_t s_n;
    if (++s_n <= 20) logf("btport: bt turn in 7/%u frame %d (4U em-91 G-rank turn)%s", n, (int32_t)motionFrame(self), faced ? ": facing" : "");
}

/* Its frame-81 sound in 7/121 / 7/122 (C): 4U 0x754398 step 1, 0x7545b4..0x7546a0 (every em of the family, no em test): at
 * frame 81 request 242 (0x312484 = GU 0x4efb98, bt_snd) at its position W+0x198 + its yaw W+0x1ac turning (+270 for 7/121,
 * -270 for 7/122, 0, 200) x speedFactor (0x911cb4), area W+0x14c, -2. GU's twin 0xf63184 has no post there. 242 is a request
 * of its own bank (4U em091's, tools/snd4u2gu.py; S that GU's motion data for 0x41c / 0x41d plays no 242: check by ear). */
void bt_snd(void *owner, uint32_t id, const float *pos, uint32_t area);   /* berserk_shell.c */
static void tusk_snd(void *self)
{
    uint32_t n = FIELD(uint8_t, self, EN_ACT_NUM);
    if (FIELD(uint8_t, self, EN_ACT_CAT) != 7 || (n != 121 && n != 122)) return;
    uint8_t *rec = FIELD(uint8_t *, self, EN_RECORD);
    if (FIELD(uint8_t, rec, REC_STEP0) != 1 || !motionCheck(self, 0, 0, 81.0f, 0.0f)) return;
    float k = speedFactor(self), x = (n == 121 ? 270.0f : -270.0f) * k, z = 200.0f * k, p[3];
    float r = (float)(FIELD(uint32_t, rec, REC_YAW) & 0xffff) * 0x1.921fb6p-14f, sn = sinf_gu(r), cs = cosf_gu(r);
    p[0] = FIELD(float, rec, REC_POS_X) + cs * x + sn * z;
    p[1] = FIELD(float, rec, REC_POS_X + 4);
    p[2] = FIELD(float, rec, REC_POS_Z) + cs * z - sn * x;
    bt_snd(self, 242u, p, FIELD(uint8_t, self, EN_AREA));
    static uint32_t s_n;
    if (++s_n <= 20u) logf("btport: tusk 7/%u frame 81: sound 242 (4U 0x7546a0)", n);
}

/* Its snore (C for 4U, wf2/m1-m3.md): 4U's per-frame 0x75c850 (em 21 / 91, from 0x75a3a8) counts work+0x9c down
 * (0xb0709c) while the action is 10/100 or 11/18 (0x94d788; its sleep / rest, S); at 0 it sets 98.0, flips work+0x98 and
 * requests 137 / 138 (137 first) at joint 3 (0x2fcc50(mgr, id, this, 3, area W+0x14c, -2) = GU 0x4efd74). The start
 * callback 0x75a9b4 sets the timer 0 for 10/100 (0x75b2e4) and 410.0 for 11/18 (0x75b3bc). GU's class has none of it
 * (0xf665e8, no 98 / 410 literal, no 137 / 138 in 0xf5ae48..0xf68df4). 137 / 138 are requests of its own 4U bank. G: GU's
 * shared motion sound data (PTS) plays no snore of its own on these motions: if a test hears two, this goes. Each
 * machine runs it for its own monster, as 4U. */
typedef void *(*snd_joint_t)(void *mgr, uint32_t id, void *owner, uint32_t joint, uint32_t area, int32_t m2);
#define sndJoint   FN(snd_joint_t, 0x4efd74)
#define SND_MGR    (*(void **)MAIN(0x1896f5c))
static void snore(void *self)
{
    static struct { void *self; uint16_t serial; uint8_t tog; float t; } s_s[N_UNITS];
    __typeof__(&s_s[0]) u = 0;
    for (int i = 0; i < N_UNITS && !u; i++) if (s_s[i].self == self) u = &s_s[i];
    for (int i = 0; i < N_UNITS && !u; i++) if (unit_gone(s_s[i].self)) { u = &s_s[i]; u->self = self; u->serial = 0xffff; }
    if (!u) return;
    uint32_t c = FIELD(uint8_t, self, EN_ACT_CAT), n = FIELD(uint8_t, self, EN_ACT_NUM);
    int sleep = (c == 10 && n == 100) || (c == 11 && n == 18);
    uint16_t serial = FIELD(uint16_t, self, EN_ACT_SERIAL);
    if (serial != u->serial) {                  /* an action start: 4U 0x75b2e4 / 0x75b3bc */
        u->serial = serial;
        if (sleep) { u->t = c == 10 ? 0.0f : 410.0f; u->tog = 0; }
    }
    if (!sleep) return;
    u->t -= FIELD(float, self, EN_DT);
    if (u->t > 0.0f) return;
    u->t = 98.0f;
    u->tog ^= 1u;
    uint32_t id = u->tog ? 137u : 138u;
    void *m = SND_MGR;
    if (m) sndJoint(m, id, self, 3u, FIELD(uint8_t, self, EN_AREA), -2);
    static uint32_t s_n;
    if (++s_n <= 20u) logf("btport: snore %u in %u/%u (4U 0x75c850)", id, c, n);
}

/* 0xf662f8 = uEm066_00 slot 125 (the Tetsucabra's action dispatcher, every frame: its switch on the action category +0x73e0 after the
 * rage / weak checks): Berserk Tetsucabra's log */
void berserk_rock_frame(void *self);   /* berserk_rock.c */
int berserk_act_c(uint32_t *regs)
{
    void *self = (void *)regs[R0];
    if (!IS_BT(self)) return 0;
    diag(self);
    part_watch(self);
    berserk_rock_frame(self);       /* its hot shield rock (berserk_rock.c) */
    tusk_turn(self);                /* 4U 0x754548 */
    tusk_snd(self);                 /* 4U 0x7545b4 */
    snore(self);                    /* 4U 0x75c850 */
    return 0;
}

/* Its tusk hits (C unless marked; 4U uEm022, GU uEm066_00). 4U 0x75a16c(this, k) picks the tusk attack of the two tusk swings 0x74acac
 * (motions 0x407 / 0x420) and 0x753d78 (0x411): the Tetsucabra takes 16 / 18 by its count (20 / 22 on stage 4), and em 91 by part 0's count
 * 0x94741c(this, 0): below 3, k = 0 -> attack 50 on slot 0 and k = 1 -> attack 51 on slot 1; 3 and more, k = 0 -> attack 52 on slot 0,
 * k = 1 -> none. Set through 0x914dfc(this, slot, attack) (GU 0x7df94). 4U calls k = 0 at frame 158 / 116 (both species) and k = 1 at
 * frame 170 / 128 for em 91 only (0x74af14 / 0x753edc). GU's twin 0xf615e0 (from 0xf61038 / 0xf62840) has the Tetsucabra's choice by its
 * shared thresholds plus the Drilltusk's style branches, and calls k = 1 / 2 at 162 / 166 and 120 / 124 only for style 2 (the Drilltusk,
 * [[this+0xcac0]+0x30]). GU's attack records 50 / 51 / 52 equal 4U's byte for byte (4U em021's table as GU's 32-B form,
 * emdata4u.attackdata, against GU em066_00_attackdata: 57 records each, records 50..55 equal), so GU keeps them under 4U's numbers.
 *   berserk_tusk_pick @0xf615e0 (entry): for it, k = 0 takes 4U's choice; GU's own k = 1 / 2 calls are the Drilltusk's and do nothing here.
 *   berserk_tusk_swing1 @0xf61038, berserk_tusk_swing2 @0xf62840 (entry, each frame of the swing): at 4U's frame 170 / 128 its k = 1 (GU's frame test
 *   0xb0a30 = 4U 0x941dbc). S: GU runs the swing's step there as 4U does (the entry runs before GU's step code).
 * Multiplayer: attacks are set by the machine that runs its actions, as GU's own. */
typedef int (*atFrame_t)(void *self, float f);
#define atFrame   FN(atFrame_t, 0xb0a30)      /* [4U 0x941dbc] */
#define setAttack FN(void (*)(void *, uint32_t, uint32_t), 0x7df94)   /* [4U 0x914dfc] (this, slot, attack) */

static void tusk_hit(void *self, uint32_t k)
{
    static uint32_t s_n;
    uint32_t n = PART_COUNT(self, 0u) & 0xffu, slot, atk;
    if (n < 3u) slot = k, atk = k ? 51u : 50u;
    else if (!k) slot = 0u, atk = 52u;
    else return;
    setAttack(self, slot, atk);
    if (++s_n <= 40u)
        logf("btport: tusk hit k %u: attack %u on slot %u (tusk count %u) in action %u/%u motion %x", k, atk, slot, n,
             FIELD(uint8_t, self, EN_ACT_CAT), FIELD(uint8_t, self, EN_ACT_NUM), curMotion(self));
}

int berserk_tusk_pick_c(uint32_t *regs)
{
    void *self = (void *)regs[R0];
    if (!IS_BT(self)) return 0;
    if (!regs[R1]) tusk_hit(self, 0u);
    return 1;                            /* GU's choice skipped (back to the caller) */
}

/* Both only in the smash motion of 4U's path (C): 0x74acac's glow (147) and em-91 k = 1 (170) are in its motion-0x407 step
 * (4U r5 = 0; GU's 0xf61038 also runs 0x420, where 4U has neither), 0x753d78's (108 / 128) in motion 0x411. Until 0.3.0 the
 * k = 1 hit came in any motion of the swing and the glow never (user test 2026-12-06: one glow in a fight of 18 smashes). */
void berserk_smash_glow(void *self, uint32_t motion);   /* berserk_rock.c */
static int tusk_swing(uint32_t *regs, uint32_t motion, float glow_f, float second)
{
    void *self = (void *)regs[R0];
    if (!IS_BT(self) || curMotion(self) != motion) return 0;
    if (atFrame(self, glow_f) == 1) berserk_smash_glow(self, motion);
    if (atFrame(self, second) == 1) tusk_hit(self, 1u);
    return 0;
}

int berserk_tusk_swing1_c(uint32_t *regs) { return tusk_swing(regs, 0x407u, 147.0f, 170.0f); }   /* 4U 0x74af74 = 147.0, 0x74af84 = 170.0 */
int berserk_tusk_swing2_c(uint32_t *regs) { return tusk_swing(regs, 0x411u, 108.0f, 128.0f); }   /* 4U 0x753f48 = 108.0, 0x753f64 = 128.0 */

/* 7/121 / 7/122's second hit (from 0.3.6, C): 4U 0x754398 step 0 arms slot 0 with 30 / 33 and, at rank 5 or more (the
 * same test as the turn above), slot 1 with 48 (7/121, 0x75453c) / 49 (7/122, 0x7544f0), param 16 (0x933144 = GU 0x7dc2c).
 * GU 0xf63184 gives slot 1 only to variant 0 (its G copies 41 / 42 with GU's frenzy mark and hit groups) and variant 4;
 * variant 1 ends at 0xf63324 without it. GU's attack file holds 4U's 48 / 49 byte for byte and no GU code uses them.
 * Hooks at the variant reads 0xf631fc (7/122) / 0xf632e4 (7/121), exit 0xf63324 (the function's pop). Until 0.3.5 its
 * G-rank swing-around had one hit only. */
static int tusk_g(uint32_t *regs, uint32_t n, uint32_t atk)
{
    void *self = (void *)regs[R4];
    if (!IS_BT(self)) return 0;
    uint32_t rank = questRank(QUEST_MGR);
    if (rank >= 5u) attackEx(self, 1u, atk, 16u);
    static uint32_t s_n;
    if (++s_n <= 20u) logf("btport: tusk 7/%u rank %u: %s (4U 0x754398 step 0)", n, rank,
                           rank >= 5u ? (atk == 48u ? "attack 48 on slot 1" : "attack 49 on slot 1") : "no second hit");
    return 1;
}
int berserk_tusk_g121_c(uint32_t *regs) { return tusk_g(regs, 121u, 48u); }
int berserk_tusk_g122_c(uint32_t *regs) { return tusk_g(regs, 122u, 49u); }

/* The rock pick-up 1/82 / 7/117 (from 0.3.6, C): 4U 0x74a590(this, r5 = 0 / 1).
 * Step 0 arms attack 25 always (0x74a610); GU 0xf5d0fc only when rec+0x1bb bit 0 and the work kind +0x30 == 1, which its
 * action-start callback 0xf5b104 sets for both actions (S that it runs first): berserk_pick_atk arms it for it always and
 * logs when GU's gate would have skipped it.
 * 7/117 at its motion's end: 4U goes on to 7/116 only when it is in the area this machine runs (W+0x1d9, GU's twin
 * this+0x7420: setAction 0x762a8 reads it where 4U's 0x90f014 does), else step 2 holds the rock in motion 0x40b (blend 4.0)
 * and goes on to 7/116 once it is (0x74a5c0). GU goes on to 7/116 at once (0xf5d234). berserk_pick_end / _wait add 4U's
 * step 2. Exits: 0xf5d278 (the function's epilogue). */
#define EN_IN_AREA 0x7420
/* 0xf5d0fc is also GU's 1/255 (r1 0) and 7/254 (r1 1), GU-only actions with their own attacks 0x3ea / 0x3eb (0xf5d284): the
 * three hooks act in 1/82 and 7/117 only (verify 2026-12-07) */
#define PICK_ACT(p, c, n) (FIELD(uint8_t, (p), EN_ACT_CAT) == (c) && FIELD(uint8_t, (p), EN_ACT_NUM) == (n))
int berserk_pick_atk_c(uint32_t *regs)            /* 0xf5d16c: after motion 0x412 and 0x82d8c */
{
    void *self = (void *)regs[R4];
    if (!IS_BT(self) || !PICK_ACT(self, 1u, 82u) && !PICK_ACT(self, 7u, 117u)) return 0;   /* 1/255, 7/254: GU's own */
    uint8_t *rec = FIELD(uint8_t *, self, EN_RECORD);
    uint32_t bit = FIELD(uint8_t, rec, 0x1bb) & 1u, kind = FIELD(uint32_t, FIELD(uint8_t *, self, 0xcac0), 0x30);
    FN(void (*)(void *, uint32_t, uint32_t), 0x7df94)(self, 0u, 25u);   /* 4U 0x914dfc(this, 0, 25) = GU 0x7df94 (GU's own call, 0xf5d1a8) */
    static uint32_t s_n;
    if (++s_n <= 20u) logf("btport: pickup %u/%u: attack 25 on slot 0 (4U 0x74a610)%s", FIELD(uint8_t, self, EN_ACT_CAT),
                           FIELD(uint8_t, self, EN_ACT_NUM), bit && kind == 1u ? "" : ", GU's gate would have skipped it");
    return 1;
}
int berserk_pick_end_c(uint32_t *regs)            /* 0xf5d234: 7/117's motion end */
{
    void *self = (void *)regs[R4];
    if (!IS_BT(self) || !PICK_ACT(self, 7u, 117u) || FIELD(uint8_t, self, EN_IN_AREA) == 1) return 0;   /* GU: on to 7/116, as 4U */
    FIELD(uint8_t, FIELD(uint8_t *, self, EN_RECORD), REC_STEP0) = 2;
    setMotion(self, 0x40bu, 4.0f, 0.0f);
    static uint32_t s_n;
    if (++s_n <= 20u) logf("btport: pickup 7/117 end: not in the area this machine runs: holds the rock in motion 40b (4U 0x74a690)");
    return 1;
}
int berserk_pick_wait_c(uint32_t *regs)           /* 0xf5d11c: every frame, after 0x7fcbc */
{
    void *self = (void *)regs[R4];
    if (!IS_BT(self) || regs[R5] != 1u || !PICK_ACT(self, 7u, 117u)
        || FIELD(uint8_t, FIELD(uint8_t *, self, EN_RECORD), REC_STEP0) != 2) return 0;
    if (FIELD(uint8_t, self, EN_IN_AREA) == 1) {
        setActionNext(self, 7u, 116u);
        static uint32_t s_n;
        if (++s_n <= 20u) logf("btport: pickup 7/117: back in the area -> 7/116 (4U 0x74a5e4)");
    }
    return 1;
}
