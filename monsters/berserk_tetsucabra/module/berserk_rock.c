/* berserk_rock.c: Berserk Tetsucabra's hot shield rock and its blast (4U uEm022, em 91 only; GU's uEm066_00 has
 * neither). C = read in 4U code, S = strong, G = guess (monsters/berserk_tetsucabra/notes/plan.md, "The rest of its 4U
 * branches"; the user's 4U video: the lifted rock glows red, 15:40).
 *
 * 4U (C): 0x75a490 runs every frame (from the family switch 0x759bec). In motion 0x407 or 0x412 at frame 35 (0x94a50c =
 * the frame test with flag 1) 0x7591b4 posts uEffect002 51 = em091_005 at joint 131, offset (0, -230, 140), scale 1,
 * mask -1, and sets the rock state [this+0x8d88]: +0x40 = 600.0 (its fuse), +0x44 = 1 (hot); nothing when already hot.
 * 0x7591b4 also runs in the step 0 of the actions that start with the rock in its mouth (carry_motion below; for the
 * Tetsucabra it posts em021_005, the rock in its mouth).
 * While hot, 0x75a858 answers: 3 when the motion is none of 0x421..0x423 and the fuse is at or below 0.0; else by the
 * motion (table 0x75a8f8, frame = this+0x28c): 0x407 frames 35..148 keep, 0x40b..0x410, 0x421..0x423 keep, 0x411 keep
 * below frame 108, 0x412 keep from frame 35, every other motion ends it. Kept: the four hit-blast slots (+0x48.. timers,
 * +0x58 + 16 k positions, filled by hits on part 7, 0x759378) tick and post a blast at 0 (berserk_blast.c), then the fuse
 * runs down (timerDown). Ended: hot = 0, the four timers cleared; answer 3 -> action 1/85 (setActionNext).
 * Action 1/85 (0x74a70c, category-1 table 0x75536c): every frame 0x922cd8 / 0x93c6c8; step 0: setTargetMode(0), motion 0x409
 * (blend 4.0, start 0.0), the rock bits W+0x1c9 &= ~5, the post-action think 0x9399c0, its blast effect em091_006 (act_1_85 below);
 * step 1: frame 1 W+0x1c9 |= 8 (the red-hot glow, below), frame 8 camera shake (-1, 1), frame 12: tusk count below
 * 3 -> attacks 53 (slot 0) + 54 (slot 1), else 55 (slot 0), and the joint-3 sounds 224 / 241; motion end -> action end.
 * GU (C): category 1 ends at 1/83 (0xf5dad0 default 0xf5dce8 -> the unknown-action thunk 0xca10c, LR = the engine's
 * slot-125 call, blx at 0xa5cbc, + 4 = 0xa5cc0); module/.. Tigerstripe's em067_01_moves.c owns the thunk's hook and asks
 * berserk_move_c first. The effect: a PEL list-2 code record (tools/build_berserk_arc.py CODE_FX, id ROCK_EFX). 4U
 * keeps no handle (its effect watches the hot flag, S); here the handle is kept and killed when the rock cools (G: 4U's
 * EFL ends by itself; stopped, ours left its lumps in the air). GU's own held rock is not posted for it (berserk_rockfx_c).
 * The red-hot glow (C): its type-4 material 'XfB_0__m04_sekinetu' (a constant-colour additive overlay, the only one
 * with a 'Face_Light' animation: 360 frames, fMaterialConstantBase (1, 1, 1, 0) -> up to (2, 2, 2, 1) at frame 10 ->
 * back to (1, 1, 1, 0) at 360, no loop). 4U slot 39 0x74a2f4 (spawn, em 91): plays it on slot 0 and puts its frame at
 * the end (off); 0x75b448 (every frame, em 91): W+0x1c9 bit 8 (set at 1/85 frame 1) -> plays it from frame 0, then
 * clears the bit; both then call 0x1a64c0 (releases this+0x18c..0x194). GU: tools/build_berserk_arc.py puts the
 * material on Capcom's constant template with the animation's track (ADD_CONST, as the Desert Seltas'); helpers as
 * monoblos/module/em007_01_mat.c (material = 0x890adc(this, i), i < this+0xfc, type (obj+0x18 >> 22) & 0xff, set
 * obj+0x74, find 0xb0bb0c, play 0xb0cab0 = index at obj+0x50, frame 0 at obj+0x54). GU's step 0xb0ea4c (C): a slot
 * with bit 15 is off (the load state: no autoplay flag on it), a non-looping one stops at its last frame and stays.
 * The spawn step runs while slot 0 is still off (so also for a monster built later at the same address). 0x1a64c0
 * is left out (S: Monoblos' rage material plays without it).
 * Multiplayer: as GU's own actions, every machine runs its monster's frames; setActionNext is the class's own chain call.
 * All addresses through MAIN / FN. Logs: "btport: rock", "btport: glow". */
#include <stdint.h>
#include "game.h"
#include "util.h"
#include "alloc.h"
#include "port.h"

enum { R0, R1, R2, R3, R4, R5, R12, LR };

#define IS_BT(p)      ((p) && FIELD(uint16_t, (p), EN_ID) == BERSERK_TETSUCABRA_EM_ID)
#define REC(self)     FIELD(uint8_t *, self, EN_RECORD)
#define EN_AREA       0x1054
#define EN_WORK       0xcac0         /* uEm066_00 work block: +0x10 = the variant-1 motion flag GU sets after its motions */
#define ROCK_EFX      9100u          /* tools/build_berserk_arc.py CODE_FX: em091_005, joint 131, (0, -230, 140), scale 1 */
#define FUSE          600.0f         /* 4U 0x7592b0 */
#define BLAST_DELAY   10.0f          /* 4U 0x759484 */
#define N_UNITS       4u
#define THUNK_RET     0xa5cc0u       /* after the engine's slot-125 call (blx at 0xa5cbc; the user's test 2026-11-22: "1/85 ended by
                                      * a5cc0" every time with the old 0xa5cb8, so 1/85 never ran: no red head, no blast) */

typedef int (*frameCore_t)(void *self, uint32_t kind, uint32_t flag, float *out, float s0, float s1);
#define frameCore     FN(frameCore_t, 0x727d0)    /* GU motionCheck's body; 4U 0x94a50c = (0, 1, 0, f, 0) */
typedef void (*attack_t)(void *self, uint32_t slot, uint32_t index);
#define attack        FN(attack_t, 0x7df94)       /* [0x914dfc] */
typedef void (*camShake_t)(void *self, int32_t joint, uint32_t id, uint32_t zero);
#define camShakeJoint FN(camShake_t, 0xc24d8)     /* [0x910c6c] */
typedef void *(*efx_post_t)(void *self, uint32_t mode, uint32_t id, void *req);
#define efx_post_u    FN(efx_post_t, 0x6ff74)     /* PEL u list 2 (monsters/black_gravios/module/em005_01_beam.c) */
typedef void (*efx_req_t)(void *req);
#define efx_req_ctor  FN(efx_req_t, 0x40b10)
#define efx_req_dtor  FN(efx_req_t, 0x40b50)
typedef void (*efx_stop_t)(void *eff, uint32_t now);
#define efx_stop      FN(efx_stop_t, 0x32a400)
#define SND_MGR       (*(void **)MAIN(0x1896f5c))
typedef void *(*snd_pos_t)(void *mgr, uint32_t id, void *owner, const float *pos, uint32_t area, int32_t m2);
#define snd_req_pos   FN(snd_pos_t, 0x4efb98)     /* [0x304c34] (monsters/dalamadur/module/dala_shell.c) */
#define PART_COUNT(p, k) (FN(uint32_t (*)(void *, uint32_t), 0x9d428)((p), (k)))
typedef void *(*matGet_t)(void *self, uint32_t i);
#define matGet        FN(matGet_t, 0x890adc)
typedef int (*animFind_t)(void *set, const char *name);
#define animFind      FN(animFind_t, 0xb0bb0c)
typedef void (*animPlay_t)(void *mat, uint32_t slot, uint32_t index);
#define animPlay      FN(animPlay_t, 0xb0cab0)
#define GLOW_TYPE     4u             /* 'XfB_0__m04_sekinetu': the 'mNN' of the name, MRL w6 bits 21-28 */
#define GLOW_ANIM     "Face_Light"
typedef void (*jointMtx_t)(void *self, uint32_t joint, float *out16);
#define jointMtx      FN(jointMtx_t, 0xc1660)     /* = 4U 0x930894 (monsters/dalamadur/module/dala_psl.c) */
#define REC_PARTDMG   0x488          /* part damage counters, 8 x 16 bit, summed by GU's damage receiver 0x9d6f8 (dala_body.c) */
#define ROCK_PART     7u             /* 4U's part 7 = the shield rock (its hitzones and parts are 4U's, plan.md) */
#define ROCK_JOINT    131u
static const float k_rock_off[3] = {0.0f, -230.0f, 140.0f};   /* 4U 0x7591b4: where its effect em091_005 sits */

typedef struct {
    void *unit;
    uint8_t hot;
    float fuse;
    void *efx;
    float slot_t[4], slot_pos[4][4];
    uint16_t dmg;                    /* part 7's counter as far as hits explain it */
    uint8_t dmg_seen;
    uint8_t pend;                    /* a noted hit (berserk_hit_*) whose part is not known yet */
    uint16_t pend_cnt;               /* part 7's counter at its note (before its damage) */
    float pend_pos[3];               /* its contact point */
    uint16_t act;                    /* the action (category << 8 | number) last seen */
    uint8_t act_done;                /* its start post (carry_motion) ran */
} rock_t;
static rock_t s_rock[N_UNITS];

int berserk_blast_post(void *self, const float *pos);   /* berserk_blast.c: 4U uShell003 196 at pos */
static void berserk_rock_hit(void *self, uint32_t part, const float *pos);

static rock_t *rock_of(void *self, int make)
{
    rock_t *free_ = 0;
    for (uint32_t i = 0; i < N_UNITS; i++) {
        if (s_rock[i].unit == self) return &s_rock[i];
        if (!free_ && (!s_rock[i].unit || !FIELD(uint32_t, s_rock[i].unit, EN_ID))) free_ = &s_rock[i];
    }
    if (!make || !free_) return 0;
    for (uint32_t i = 0; i < sizeof *free_; i++) ((uint8_t *)free_)[i] = 0;
    free_->unit = self;
    return free_;
}

static int efx_alive(void *eff) { return eff && (FIELD(uint32_t, eff, 0xc) & 7) - 1 < 2; }

static void rock_cool(rock_t *r)
{
    r->hot = 0;
    for (uint32_t k = 0; k < 4; k++) r->slot_t[k] = 0.0f;
    /* killed (mode 1), not stopped: stopped (mode 0) its lava lumps stayed turning in the air where its mouth was (the
     * user's tests 2026-11-22, "in the move where it sets the rock down" = 0x407 frame 148, state 1), as the boulders'
     * effects did before (berserk_boulder.c). GU ends its own rock at the same frames (0xf5c19c: 0x407 from 148, mode 0
     * on its own EFL; 0x412 / 0x901 re-post with mode 1). */
    if (efx_alive(r->efx)) efx_stop(r->efx, 1);
    r->efx = 0;
}

/* 4U 0x75a858 for em 91 */
static uint32_t rock_state(void *self, const rock_t *r)
{
    uint32_t m = curMotion(self);
    float f = motionFrame(self);
    if (m != 0x421 && m != 0x422 && m != 0x423 && r->fuse <= 0.0f) return 3;
    if (m == 0x407) return f >= 148.0f ? 1 : f >= 35.0f ? 0 : 2;
    if ((m >= 0x40b && m <= 0x410) || (m >= 0x421 && m <= 0x423)) return 0;
    if (m == 0x411) return f < 108.0f ? 0 : 1;
    if (m == 0x412) return f < 35.0f ? 2 : 0;
    return 2;
}

/* The actions that start with the rock in its mouth (C): 4U calls 0x7591b4 in their step 0 right after their motion
 * starts: 1/83 (0x75536c case 83, 0x7561b4: 0x40b), 2/83 (0x7533f4 case 83 -> 0x74850c, 0x7485e4: 0x40c, both paths),
 * 2/84 (0x753c00: seqStart1 0x911c44 with record 0xe0a734 = 0x40e / 0x40f), 2/86 (0x753cc8: 0x410), 7/116 (0x75626c case
 * 110 -> 0x753d78, 0x753eb8: 0x411), 7/128 / 7/129 (0x74b42c with r1 = 2, 0x74b584: 0x421). 0x7591b4 posts nothing when
 * the rock is already there (+0x44). Here: once per action, when its motion runs (GU's twin starts the same motion,
 * the log; 1/83's and 2/83's are S). GU posts its own rock on its action-set callback instead (2/83..2/86, 1/83, ...:
 * berserk_rockfx_c). 1 when m is the motion such an action starts. */
static uint32_t carry_motion(uint32_t cat, uint32_t num, uint32_t m)
{
    if (cat == 1 && num == 83) return m == 0x40b;
    if (cat == 2 && num == 83) return m == 0x40c;
    if (cat == 2 && num == 84) return m == 0x40e || m == 0x40f;
    if (cat == 2 && num == 86) return m == 0x410;
    if (cat == 7 && num == 116) return m == 0x411;
    if (cat == 7 && (num == 128 || num == 129)) return m == 0x421;
    return 0;
}

/* 4U 0x7591b4 for em 91 */
static void rock_heat(void *self, rock_t *r)
{
    if (r->hot) return;
    uint32_t buf[0x100 / 4 + 4];
    void *req = (void *)(((uint32_t)buf + 15u) & ~15u);
    efx_req_ctor(req);
    r->efx = efx_post_u(self, 2, ROCK_EFX, req);
    efx_req_dtor(req);
    r->fuse = FUSE;
    r->hot = 1;
    static uint32_t s_n;
    if (++s_n <= 20) logf("btport: rock hot (motion %x, fuse %d, efx %x)", curMotion(self), (int32_t)r->fuse, (uint32_t)r->efx);
}

/* GU's own held rock (C): uEm066_00 slot 116 0xf67384 (this, index, request) posts PEL list-2 effects by index, 1000 + k
 * -> the table 0x16a780c [k]: 1001 -> 10 (em066_00_004 at joint 131) or, when [this+0xcac0]+0x30 is 3, 1002 -> 12 (request this+0xb640); 1003 /
 * 1004 -> 50 / 60. GU posts 1001 / 1002 from its event callback 0xf5b104 (0xf5b25c, 0xf5b5e4, 0xf5b768) and 0xf5c3fc and keeps
 * the handle at this+0xcad4; every reader of that handle tests it for 0 first (0xf5b238.., 0xf5c1a4, 0xf5c754), and 0xf5c19c
 * posts its rock crumble 1003 / 1004 only while it is set (0xf5c300). 4U 0x7591b4 posts uEffect002 40 (em021_005) for the
 * Tetsucabra and 51 (em091_005) INSTEAD for em 91 (the branch at 0x759228), and 4U's uEm022 posts no other uEffect002 (its only
 * 0xc0a9d4 calls are 0x759248 / 0x75927c): for it GU's rock (and with it GU's crumble) is not posted, ROCK_EFX alone is (the
 * user's test 2026-11-22: a brown and a lava rock in its mouth at once). The Tetsucabra and the Drilltusk keep GU's. */
int berserk_rockfx_c(uint32_t *regs)
{
    void *self = (void *)regs[R0];
    uint32_t k = regs[R1];
    if ((k != 1001u && k != 1002u) || !IS_BT(self)) return 0;
    static uint32_t s_n;
    if (++s_n <= 20) logf("btport: GU's held rock %u not posted (4U: em091_005 only), motion %x frame %d", k, curMotion(self),
                          (int32_t)motionFrame(self));
    regs[R0] = 0;
    return 1;
}

/* 4U 0x74a2f4 (start = 0: spawn, only while slot 0 is off) / 0x75b448 bit 8 (start = 1): 'Face_Light' on its type-4
 * material, at its end (off) or from frame 0 */
static uint32_t glow(void *self, int start)
{
    uint32_t n = FIELD(uint32_t, self, 0xfc), done = 0;
    for (uint32_t i = 0; i < n; i++) {
        void *m = matGet(self, i), *set;
        if (!m || ((FIELD(uint32_t, m, 0x18) >> 22) & 0xff) != GLOW_TYPE || !(set = FIELD(void *, m, 0x74))) continue;
        if (!start && !(FIELD(uint16_t, m, 0x50) & 0x8000u)) continue;
        int k = animFind(set, GLOW_ANIM);
        if (k < 0) continue;
        animPlay(m, 0, (uint32_t)k);
        if (!start) {
            const uint32_t *list = FIELD(const uint32_t *, set, 0x10);
            FIELD(float, m, 0x54) = (float)*(const uint32_t *)list[1 + k];
        }
        done++;
        static uint32_t s_n;
        if (++s_n <= 20) logf("btport: glow %s: material %u, animation %d%s", GLOW_ANIM, i, k,
                              start ? " from frame 0 (1/85)" : " at its end (spawn: off)");
    }
    return done;
}

/* The hits with their contact point (C): GU's four hit functions 0x171350 / 0x172bf0 / 0x173a24 / 0x176ad0 (the
 * twins of 4U's hit handling 0xbe9c64, the matcher did not pair them) store the contact point (their 4th argument) at
 * hit info +0x20 and the hit record at +0xac, then call the monster's slot 190 (hit info, damage; GU's empty 0x6c0c0
 * for every class) right before the damage receiver 0x9d6f8 (monster, [record + 8] = part, damage). 4U calls its
 * per-species hook there instead, for em 91 0x759378(this, part, the contact point) unless hit byte +0x66 = 2 without
 * bit 3 of +0x8 (0xbebf08; the hit info has 4U's layout: +0x38 power, +0x3a kind, +0x50 as 4U's, S). Hooks just
 * before the four slot-190 calls (berserk_hit_a..d: r1 = the hit info) note the contact point; the part comes from
 * part 7's counter: risen since the note -> that hit was on the rock (the damage follows the note at once, C). */
static void resolve(void *self, rock_t *r, uint16_t cnt)
{
    if (!r->pend) return;
    r->pend = 0;
    if ((int16_t)(uint16_t)(cnt - r->pend_cnt) <= 0) return;
    r->dmg = cnt;
    berserk_rock_hit(self, ROCK_PART, r->pend_pos);
}

static void hit_noted(void *self, const uint8_t *hit, const char *where)
{
    if (!IS_BT(self) || !hit) return;
    rock_t *r = rock_of(self, 1);
    if (!r) return;
    uint16_t d = FIELD(uint16_t, REC(self), REC_PARTDMG + 2 * ROCK_PART);
    if (!r->dmg_seen) { r->dmg = d; r->dmg_seen = 1; }
    resolve(self, r, d);
    if (hit[0x66] == 2 && !(hit[0x8] & 8)) {   /* 4U 0xbebf08: this kind of hit gives no blast */
        static uint32_t s_k;
        if (++s_k <= 10) logf("btport: rock hit (%s): kind +0x66 = 2 without +0x8 bit 3, no blast (4U)", where);
        return;
    }
    r->pend = 1;
    r->pend_cnt = d;
    for (int c = 0; c < 3; c++) r->pend_pos[c] = FIELD(float, hit, 0x20 + 4 * c);
    static uint32_t s_n;
    if (r->hot && ++s_n <= 30) logf("btport: rock hot, hit noted (%s) at %d %d %d", where, (int32_t)r->pend_pos[0],
                                    (int32_t)r->pend_pos[1], (int32_t)r->pend_pos[2]);
}
int berserk_hit_a_c(uint32_t *regs) { hit_noted((void *)regs[R4], (const uint8_t *)regs[R1], "a"); return 0; }   /* 0x171b4c */
int berserk_hit_b_c(uint32_t *regs) { hit_noted((void *)regs[R0], (const uint8_t *)regs[R1], "b"); return 0; }   /* 0x173398 */
int berserk_hit_c_c(uint32_t *regs) { hit_noted((void *)regs[R0], (const uint8_t *)regs[R1], "c"); return 0; }   /* 0x1741e8 */
int berserk_hit_d_c(uint32_t *regs) { hit_noted((void *)regs[R5], (const uint8_t *)regs[R1], "d"); return 0; }   /* 0x17775c */

/* every frame, from berserk_act_c (the slot-125 entry, before GU's action code): 4U 0x75a490's em-91 part */
void berserk_rock_frame(void *self)
{
    glow(self, 0);
    rock_t *r = rock_of(self, 1);
    if (!r) return;
    uint16_t d = FIELD(uint16_t, REC(self), REC_PARTDMG + 2 * ROCK_PART);
    if (!r->dmg_seen) { r->dmg = d; r->dmg_seen = 1; }
    resolve(self, r, d);                                      /* the last noted hit */
    int hit = (int16_t)(uint16_t)(d - r->dmg) > 0;            /* a rise no noted hit explains (GU's fifth damage path 0x175300) */
    r->dmg = d;
    uint32_t m = curMotion(self);
    if ((m == 0x407 || m == 0x412) && frameCore(self, 0, 1, 0, 35.0f, 0.0f)) rock_heat(self, r);
    uint32_t cat = FIELD(uint8_t, self, EN_ACT_CAT), num = FIELD(uint8_t, self, EN_ACT_NUM);
    if ((cat << 8 | num) != r->act) { r->act = (uint16_t)(cat << 8 | num); r->act_done = 0; }
    if (!r->act_done && carry_motion(cat, num, m)) {
        r->act_done = 1;
        if (!r->hot) {
            static uint32_t s_n;
            if (++s_n <= 20) logf("btport: rock in its mouth at the start of %u/%u (4U's step-0 post)", cat, num);
            rock_heat(self, r);
        }
    }
    if (!r->hot) return;
    uint32_t st = rock_state(self, r);
    if (st) {
        rock_cool(r);
        static uint32_t s_n;
        if (++s_n <= 20) logf("btport: rock cools (state %u, motion %x frame %d)%s", st, m, (int32_t)motionFrame(self),
                              st == 3 ? ": blast, action 1/85" : "");
        if (st == 3) setActionNext(self, 1, 85);
        return;
    }
    if (hit) {   /* DEVIATION (S): a hit without a noted contact point: the rock's glowing spot */
        float mt[16], p[3];
        jointMtx(self, ROCK_JOINT, mt);
        for (int c = 0; c < 3; c++)
            p[c] = mt[c] * k_rock_off[0] + mt[4 + c] * k_rock_off[1] + mt[8 + c] * k_rock_off[2] + mt[12 + c];
        berserk_rock_hit(self, ROCK_PART, p);
    }
    for (uint32_t k = 0; k < 4; k++)
        if (r->slot_t[k] > 0.0f && timerDown(self, &r->slot_t[k], 1.0f)) berserk_blast_post(self, r->slot_pos[k]);
    timerDown(self, &r->fuse, 1.0f);
}

/* 4U 0x759378(this, part, pos), from its hit handling (0xbe9c64): part 7 while hot takes the first free slot. Here from
 * resolve (a noted hit: its contact point, one slot per hit as in 4U) or from berserk_rock_frame (a counter rise
 * without a noted hit, from GU's fifth damage path: the rock's glowing spot = joint 131's matrix * 4U's effect offset) */
static void berserk_rock_hit(void *self, uint32_t part, const float *pos)
{
    rock_t *r = rock_of(self, 0);
    if (!r || !r->hot || part != 7 || !pos) return;
    for (uint32_t k = 0; k < 4; k++)
        if (r->slot_t[k] == 0.0f) {
            r->slot_t[k] = BLAST_DELAY;
            for (int i = 0; i < 3; i++) r->slot_pos[k][i] = pos[i];
            r->slot_pos[k][3] = 0.0f;
            static uint32_t s_n;
            if (++s_n <= 30) logf("btport: rock hit part 7: blast slot %u at %d %d %d", k, (int32_t)pos[0], (int32_t)pos[1], (int32_t)pos[2]);
            return;
        }
}

static void snd_joint(void *self, uint32_t id, uint32_t joint)
{
    void *m = SND_MGR;
    if (!m) return;
    float p[4];
    jointPos(self, joint, p);
    snd_req_pos(m, id, self, p, FIELD(uint8_t, self, EN_AREA), -2);
}

/* action 1/85 = 4U 0x74a70c (C). Every frame first 0x922cd8 / 0x93c6c8 (GU sleepFlagA / B: rec+0x36b = 1, rec+0x3a2 = 2; GU's own
 * actions of the class call them the same way, 82 / 35 sites). Step 0 (0x74a7fc..0x74a9d4), in 4U's order: step 1, setTargetMode(0),
 * motion 0x409 (blend 4.0, start 0.0), the rock bits cleared (W+0x1c9 &= ~5 = GU rec+0x1bb, REC_MODE: bit 0 = the rock in its mouth,
 * AI condition 13 in both games), 0x9399c0 = the post-action think (GU's twin 0x82d8c(self, _, 0) -> 0x8282c(self, 1), as GU's own
 * class calls it at 0xf5d168: it picks the next script list; the action runs on to its end), then its blast effect: 0xc08628 with
 * group 67 element 6 = em091_006 at its position (this+0x40), turned by its angles (this+0x8d20 / 24 / 28 = the W+0x1a8 triple, GU
 * rec+0x50, Tigerstripe's blast.md 3a), scaled by its model scale (this+0x60.. = GU speedFactor, S), mask 1 below tusk count 3, else 2
 * (code records 9117 / 9118 = em091_006 k 0 / 1, build_berserk_arc.py CODE_FX). Until 0.3.5 none of the four ran: the rock bit stayed
 * set and the old script went on (7/129 / 2/83 put a new rock in its mouth at once: the user's test 2026-12-07 11:19), and the blast
 * had no look of its own. The position: GU's rec+0x40 (REC_POS_X), where GU's own class reads its position (0xf50254) */
typedef void (*thinkAfter_t)(void *self, uint32_t unused, uint32_t force);
#define thinkAfter    FN(thinkAfter_t, 0x82d8c)   /* [0x9399c0] (monsters/stygian_zinogre/module/em057_01_mv_f.c) */
#define BLAST_EFX_S   9117u          /* em091_006 k 0 (mask 1): tusk count below 3 */
#define BLAST_EFX_L   9118u          /* em091_006 k 1 (mask 2): 3 and more */
void *bt_efx_at_rs(void *owner, uint32_t id, const float *pos, const uint32_t *ang, float scale);   /* berserk_shell.c */
static void act_1_85(void *self)
{
    uint8_t *rec = REC(self);
    sleepFlagA(self);
    sleepFlagB(self);
    if (rec[REC_STEP0] == 0) {
        rec[REC_STEP0] = 1;
        setTargetMode(self, 0);
        setMotion(self, 0x409, 4.0f, 0.0f);
        FIELD(uint8_t *, self, EN_WORK)[0x10] = 1;          /* GU's variant-1 pattern after a category-1 motion */
        uint8_t was = rec[REC_MODE];
        rec[REC_MODE] = (uint8_t)(was & ~5u);
        thinkAfter(self, 0, 0);
        {
            float pos[3];
            for (int i = 0; i < 3; i++) pos[i] = FIELD(float, rec, REC_POS_X + 4 * i);   /* as GU's class reads its position */
            uint32_t n = PART_COUNT(self, 0u) & 0xffu;
            void *eff = bt_efx_at_rs(self, n < 3u ? BLAST_EFX_S : BLAST_EFX_L, pos, &FIELD(uint32_t, rec, REC_ANGLES), speedFactor(self));
            static uint32_t s_n;
            if (++s_n <= 20)
                logf("btport: rock blast 1/85 step 0: rock bits %x -> %x, think list after (0x82d8c), blast em091_006 mask %u -> %x",
                     was, rec[REC_MODE], n < 3u ? 1u : 2u, (uint32_t)eff);
        }
        return;
    }
    if (motionCheck(self, 0, 0, 1.0f, 0.0f) && !glow(self, 1)) {   /* 4U W+0x1c9 |= 8 -> 0x75b448 */
        static uint32_t s_w;
        if (++s_w <= 5) logf("btport: glow: no type-%u material with %s", GLOW_TYPE, GLOW_ANIM);
    }
    if (motionCheck(self, 0, 0, 8.0f, 0.0f)) camShakeJoint(self, -1, 1, 0);
    if (motionCheck(self, 0, 0, 12.0f, 0.0f)) {
        uint32_t n = PART_COUNT(self, 0u) & 0xffu;
        if (n < 3u) { attack(self, 0, 53); attack(self, 1, 54); }
        else attack(self, 0, 55);
        snd_joint(self, 224, 3);
        snd_joint(self, 241, 3);
        static uint32_t s_n;
        if (++s_n <= 20) logf("btport: rock blast 1/85: attacks %s (tusk count %u), sounds 224 / 241", n < 3u ? "53 + 54" : "55", n);
    }
    if (isMotionEnd(self)) VCALL0(self, SLOT_ACTION_END);
}

/* The two rock smashes' glow (C, 4U uEm022, no species / heat / hit test): 0x74acac step 1 in motion 0x407 (the 7/82
 * smash, 4U's r5 = 0 path) at frame 147.0 (const 0x74af74, store 0x74ae84) and 0x753d78 step 1, motion 0x411 (7/116) at
 * 108.0 (const 0x753f48, store 0x753e04): W+0x1c9 |= 8 (-> 0x75b448: 'Face_Light' from frame 0) and sound 224 on joint
 * 3. GU's twins 0xf61038 / 0xf62840 have neither (the Tetsucabra does not glow): called from berserk.c tusk_swing. */
void berserk_smash_glow(void *self, uint32_t motion)
{
    uint32_t done = glow(self, 1);
    snd_joint(self, 224, 3);
    static uint32_t s_n;
    if (++s_n <= 20) logf("btport: glow: rock smash motion %x: %s, sound 224", motion, done ? "Face_Light from frame 0" : "no glow material");
}

/* asked first by monsters/tigerstripe_zamtrios/module/em067_01_moves.c em067_01_end7_c (the hook on 0xca10c) */
int berserk_move_c(uint32_t *regs)
{
    void *self = (void *)regs[R0];
    if (!IS_BT(self) || FIELD(uint8_t, self, EN_ACT_CAT) != 1 || FIELD(uint8_t, self, EN_ACT_NUM) != 85) return 0;
    if (regs[LR] - MAIN_BASE != THUNK_RET) {
        static uint32_t s_end;
        if (++s_end <= 10) logf("btport: 1/85 ended by %x", regs[LR] - MAIN_BASE);
        return 0;
    }
    act_1_85(self);
    return 1;
}
