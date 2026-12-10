/* berserk_fx.c: Berserk Tetsucabra's motion effects on the ground (Desert Seltas' way, monsters/desert_seltas/module/seltas_fx.c, after Tidal
 * Najarala's: monsters/tidal_najarala/module/em068_01_fx.c has the code reading; C unless marked).
 * 4U: its MEF records with the ground flag (bit 1) are placed every frame at x, z = the joint + the record offset turned by its yaw, y = its ground
 * (4U 0x391b50 copies the flags into the effect; joint -1 = its own place), the scale x its size (bit 5), and keep the elements whose ground word
 * meets (2 << kind) | 1 of the ground under it (0xc08060). GU's records have no such tail: tools/build_berserk_arc.py pel_ground_records makes them
 * world records, and this hook on the PSL post names the point, the size and the ground set. GU's common effects (PEL c) of its GU motions take the
 * same set. The ground kind comes from the ground word under it by 4U's bit rule (0xc09908: 0x800000 -> 5, 0x200 -> 3, 6 -> 1, 0x1040 -> 2,
 * 8 -> 4, else 0) on GU's word (Tidal Najarala's ray; S that GU's word means what 4U's does: the log line below shows the words met). Unlike the
 * Seltas' and Tidal's maps, its Volcanic Hollow has lava, so 0x1040 keeps 4U's kind 2 here (no guard).
 * The two hook sites are Tidal Najarala's (0x700d4 PEL u, 0x70068 PEL c; one hook per site): her handlers call these, which answer 1 only for
 * Berserk Tetsucabra, so nothing of hers or of the Desert Seltas changes.
 * Multiplayer: every machine plays its own motions and posts its own effects, as GU's PSL player. All addresses through MAIN / FN.
 * Logs: "btport: ground word", "btport: ground post", "btport: common post". */
#include <stdint.h>
#include "game.h"
#include "util.h"
#include "alloc.h"
#include "port.h"
#include "b0gate.h"

enum { R0, R1, R2, R3, R4, R5, R12, LR };
#define ARG5_AT_SITE (8 + 8)        /* regs[8] = sp[0] at the site; 0x70028 pushed 6 registers and took 8 bytes: its fifth argument is 8 words up */

#define IS_BT(p)     ((p) && FIELD(uint16_t, (p), EN_ID) == BERSERK_TETSUCABRA_EM_ID)
#define EN_AREA      0x1054

typedef float (*ground_ray_t)(void *mgr, const float *from, const float *to, uint32_t area, uint8_t *hit, void *out, uint32_t mask);
#define groundRay    FN(ground_ray_t, 0x183ad0)     /* [0x2bad24] */
#define COLL_MGR     (*(void **)MAIN(0x21270e0))
#define REC_GROUND_Y 0x5b4
#define REQ_FIELDS   0x14
#define REQ_SCALE    0x40           /* float[4], bit 30 */
#define REQ_GROUND   0x6c           /* u32, bit 19 */
#define REQ_FLAGS    0x1c           /* bit 0: world position */
#define REQ_POS      0xc0
#define BIT_SCALE    0x40000000u
#define BIT_GROUND   0x80000u
#define GROUND_LINES 24u
#define POST_LINES   60u
#define COMMON_LINES 30u

struct ground { uint16_t id; int16_t joint, x, z; };
/* its MEF records with the ground flag {id, joint (-1: its own place), offset x, offset z}, in MEF order; tools/build_berserk_arc.py
 * pel_ground_records asserts the table against 4U's file */
static const struct ground k_ground_em066_01[] = {
    {9, -1, 0, 0}, {10, -1, 0, 0}, {13, -1, -250, -240}, {15, -1, 250, -240}, {17, -1, 0, 0}, {30, 2, 0, 200}, {35, -1, 180, 0}, {36, -1, -180, 0},
    {37, -1, 100, 80}, {40, -1, 180, 0}, {41, -1, -180, 0}, {502, -1, 0, 270}, {503, -1, 0, 200}, {504, 17, -200, 30}, {505, -1, 0, 250},
    {506, -1, 0, 150}, {507, 1, 0, -200}, {511, -1, 250, 150}, {512, -1, -250, 150}, {513, -1, 120, 120}, {514, -1, 0, 150}, {515, -1, -90, -150},
    {517, -1, 0, 0},
};
#define N_OF(t) (sizeof (t) / sizeof (t)[0])

/* Its 4U condition bits (MEF byte 0) for the core PSL gate (module/b0gate.c; tools/gate4u.py berserk_tetsucabra and the 4U code of uEm022,
 * 2026-11-22, C unless marked). GU plays every record of a motion; 4U posts these only while the bit is set:
 *  - bits 1 / 2: 4U's dispatcher 0x758880 (every frame, before the category switch, 0x7589b0..0x7589ec) sets, for em 91 only, bit 2 when
 *    part 0's count 0x94741c(this, 0) is 3 or more (its charged tusks, the AI condition 14 level 3 of module/berserk.c), else bit 1.
 *    Motion 0x407 holds record 7 (b0 1) and 20 (b0 2), motion 0x411 records 11 (b0 1) and 21 (b0 2): one of each pair plays, by the tusks.
 *    GU's count is 0x9d428(this, 0) (= 4U 0x94741c, module/berserk.c PART_COUNT). The other stores of bits 1 / 2 / 5 / 6 in uEm022
 *    (0x74cdc0, 0x74de20, 0x74ed8c, 0x7505xx, 0x750930: the "outside" stores gate4u names) test em 22 / 92 first (Zamtrios, Tigerstripe):
 *    never for it.
 *  - bit 6: record 1 (motion 0x20c). 0x74f1b0(this, r1, r2, r3) sets bit 6 for r3 = 1, else bit 5, from its first frame on; the
 *    category-7 switch (0x756240, table 0x75626c = number - 6) calls it with r3 = 1 only for 7/56 (0x756754), with 0 for 7/33, 7/34, 7/54,
 *    7/55 (0x756640 / 0x756658 / 0x756724 / 0x75673c), the other actions of motion 0x20c. GU runs 7/56 under the same number (its switch
 *    0xf64608, table 0xf64634 relative, number - 6).
 *  - bits 7 / 8: records 35 / 36 (b0 7) and 40 / 41 (b0 8), motions 0x41c / 0x41d of 7/121 / 7/122 (0x756b6c / 0x756b7c -> 0x754398, r1
 *    0 / 1; GU 0xf64e44 / 0xf64e54 -> 0xf63184, the same numbers). From its first frame 0x754398 sets bit 8 when the quest rank
 *    0x69ae70 (GU 0x3a8d68: 1 / 3 / 5) is 5 or more, or when byte +0xa1 of [this+0x8d88] is set, else bit 7. The +0xa1 flag is only
 *    ever written 0 (4U 0x74a2e4, its init; C 2026-12-07): rank alone decides, as here.
 * tools/build_berserk_arc.py asserts s_b0_em066_01 against its MEF. */
static const struct b0rec s_b0_em066_01[] = {
    {1, 6}, {7, 1}, {11, 1}, {20, 2}, {21, 2}, {35, 7}, {36, 7}, {40, 8}, {41, 8},
};
static const struct b0act s_mask_em066_01[] = { {7, 56, 6} };
typedef uint32_t (*quest_rank_t)(void *mgr);
#define questRank    FN(quest_rank_t, 0x3a8d68)     /* [4U 0x69ae70(*0xfbeffc)]: rank tier 1 / 3 / 5 (G) */
#define QUEST_MGR    (*(void **)MAIN(0x188ad90))
#define PART_COUNT(p, k) (FN(uint32_t (*)(const void *, uint32_t), 0x9d428)((p), (k)))

static uint32_t bt_bits(const void *self)
{
    uint32_t m = (PART_COUNT(self, 0u) & 0xffu) >= 3u ? 1u << 2 : 1u << 1;
    uint8_t num = FIELD(uint8_t, self, EN_ACT_NUM);
    if (FIELD(uint8_t, self, EN_ACT_CAT) == 7 && (num == 121 || num == 122))
        m |= questRank(QUEST_MGR) >= 5 ? 1u << 8 : 1u << 7;
    return m;
}

const struct b0port em066_01_b0port = {
    BERSERK_TETSUCABRA_EM_ID, "btport", s_b0_em066_01, N_OF(s_b0_em066_01), s_mask_em066_01, N_OF(s_mask_em066_01), bt_bits,
};

/* 4U's ground kind rule on the word under it -> the set of elements to draw ((2 << kind) | 1) */
static uint32_t ground_flags(void *self, const uint8_t *rec)
{
    static uint32_t s_word = ~0u, s_n;
    uint32_t out[16] = { 0 }, w, kind;
    uint8_t hit = 0;
    float gy = FIELD(float, rec, REC_GROUND_Y);
    float from[4] = { FIELD(float, rec, REC_POS_X), gy + 100.0f, FIELD(float, rec, REC_POS_Z), 0.0f };
    float to[4] = { from[0], gy - 300.0f, from[2], 0.0f };
    void *mgr = COLL_MGR;
    if (mgr) groundRay(mgr, from, to, FIELD(uint8_t, self, EN_AREA), &hit, out, 64);
    w = hit ? out[2] : 0;
    if (w & 0x800000) kind = 5;
    else if (w & 0x200) kind = 3;
    else if (w & 6) kind = 1;
    else if (w & 0x1040) kind = 2;     /* 4U's lava (its Volcanic Hollow has some) */
    else kind = (w & 8) ? 4 : 0;
    if (w != s_word && s_n < GROUND_LINES) {
        s_word = w;
        s_n++;
        logf("btport: ground word %x (%s) -> kind %u at %d %d %d, area %u, quest %u", w, hit ? "hit" : "no ground", kind, (int32_t)from[0],
             (int32_t)gy, (int32_t)from[2], FIELD(uint8_t, self, EN_AREA), port_quest_id());
    }
    return (2u << kind) | 1u;
}

/* from em068_01_pslc_c (the one hook of the site 0x70068, kind 3 = PEL c, GU's common effects): 1 = it was Berserk Tetsucabra */
int berserk_pslc(uint32_t *regs)
{
    static uint32_t s_n;
    void *self = (void *)regs[R5];
    uint8_t *req = (uint8_t *)regs[ARG5_AT_SITE], *rec;
    const uint8_t *data = (const uint8_t *)regs[R2];
    uint32_t slot = regs[R3];
    if (!IS_BT(self)) return 0;
    if (!req || !data || slot >= 32) return 1;
    rec = FIELD(uint8_t *, self, EN_RECORD);
    if (!rec) return 1;
    FIELD(uint32_t, req, REQ_FIELDS) |= BIT_GROUND;
    FIELD(uint32_t, req, REQ_GROUND) = ground_flags(self, rec);
    if (++s_n <= COMMON_LINES)
        logf("btport: common post %u motion %x frame %d set %x", FIELD(uint16_t, data, 4 + 2 * slot), curMotion(self), (int32_t)motionFrame(self),
             FIELD(uint32_t, req, REQ_GROUND));
    return 1;
}

/* from em068_01_psl_c (the one hook of the site 0x700d4, kind 4 = PEL u): 1 = it was Berserk Tetsucabra */
int berserk_psl(uint32_t *regs)
{
    static uint32_t s_n;
    void *self = (void *)regs[R5];
    uint8_t *req = (uint8_t *)regs[ARG5_AT_SITE], *rec;
    const uint8_t *data = (const uint8_t *)regs[R2];
    uint32_t slot = regs[R3], id;
    if (!IS_BT(self)) return 0;
    if (!req || !data || slot >= 32) return 1;
    rec = FIELD(uint8_t *, self, EN_RECORD);
    if (!rec) return 1;
    id = FIELD(uint16_t, data, 4 + 2 * slot);
    FIELD(uint32_t, req, REQ_FIELDS) |= BIT_GROUND;
    FIELD(uint32_t, req, REQ_GROUND) = ground_flags(self, rec);
    for (uint32_t i = 0; i < N_OF(k_ground_em066_01); i++) {
        const struct ground *t = &k_ground_em066_01[i];
        float p[4], size, r, s, c;
        if (t->id != id) continue;
        if (t->joint >= 0) jointPos(self, (uint32_t)t->joint, p);
        else {
            p[0] = FIELD(float, rec, REC_POS_X);
            p[1] = FIELD(float, rec, REC_POS_X + 4);
            p[2] = FIELD(float, rec, REC_POS_Z);
        }
        r = (float)(FIELD(uint32_t, rec, REC_YAW) & 0xffff) * 0x1.921fb6p-14f;
        s = sinf_gu(r);
        c = cosf_gu(r);
        FIELD(float, req, REQ_POS) = p[0] + c * (float)t->x + s * (float)t->z;
        FIELD(float, req, REQ_POS + 4) = FIELD(float, rec, REC_GROUND_Y);
        FIELD(float, req, REQ_POS + 8) = p[2] + c * (float)t->z - s * (float)t->x;
        FIELD(float, req, REQ_POS + 12) = 0.0f;
        FIELD(uint32_t, req, REQ_FLAGS) |= 1u;
        size = speedFactor(self);
        for (int k = 0; k < 3; k++) FIELD(float, req, REQ_SCALE + 4 * k) = size;
        FIELD(float, req, REQ_SCALE + 12) = 0.0f;
        FIELD(uint32_t, req, REQ_FIELDS) |= BIT_SCALE;
        if (++s_n <= POST_LINES)
            logf("btport: ground post %u joint %d motion %x frame %d at %d %d %d (joint y %d) set %x size %d%%", id, t->joint, curMotion(self),
                 (int32_t)motionFrame(self), (int32_t)FIELD(float, req, REQ_POS), (int32_t)FIELD(float, req, REQ_POS + 4),
                 (int32_t)FIELD(float, req, REQ_POS + 8), (int32_t)p[1], FIELD(uint32_t, req, REQ_GROUND), (int32_t)(size * 100.0f));
        break;
    }
    return 1;
}
