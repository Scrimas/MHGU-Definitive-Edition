/* frenzy.h: 4U's frenzy on GU monsters (module/frenzy.c, notes/frenzy-apex.md). The per-species numbers come from the
 * 4U inputs at build time (tools/frenzy4u.py -> out/frenzy_data.h, never committed). */
#pragma once
#include <stdint.h>

/* a GU script-runner motion record (GU 0xa134c, 24 bytes: float blend / start where 4U stores ints, C) */
struct frenzy_mrec { uint32_t motion; float blend, start; uint32_t flags, count, last; };
struct frenzy_step { uint32_t type; const void *value; };   /* type 0 / 1: a record; 3: frames; 0xfe / 0xff: end */

/* a GU break reward group entry (GU 0x3828e8 reads {u8 chance, u8 count, u16 item}, closed by chance 255, C) */
struct frenzy_crystal { uint8_t chance, count; uint16_t item; };

/* one species: 4U's frenzy block (etd word 32), its two overcome thresholds, its overcome reaction script */
struct frenzy_species {
    uint16_t gu_id;
    uint8_t em4u;
    uint16_t flags;                 /* block +0: the effect flags (FRZ_*) */
    int8_t tired_s, hitzone;        /* +8, +0x10 */
    float rage_gain, rate;          /* +0xc, +0x14 */
    float cap_atk, cap_other;       /* +0x1c, +0x24 */
    int16_t thr, thr_g;             /* 4U 0xffecb8 / 0xffedae */
    uint8_t n_atk, n_other;
    int16_t atk[8][2], other[8][2]; /* (weight, speed %) */
    const struct frenzy_step *overcome;   /* 0 = not filled: the overcome runs without a motion */
    struct frenzy_crystal crystal[3][5];  /* 4U break group 1 at 4U rank 1 / 2 / 3 (LR / HR / G) as a GU reward group */
};

/* one Apex species (tools/frenzy4u.py APEX): its GU base ID, 4U Apex em, weaken thresholds (4U 0xffeea4 / 0xfff27c),
 * the seconds it stays normal after a weakening (0xffec86) and the Apex em's own break group 1 (the Zenith Wyvern Gems),
 * which its crystal entry rolls in place of the base's */
struct frenzy_apex { uint16_t gu_id; uint8_t em4u; int16_t thr, thr_alt, normal_s; struct frenzy_crystal crystal[3][5]; };

/* 4U 0x68e524's records (the u8 after the chance dropped) */
struct frenzy_timer { uint16_t step_s, chance, after_s, max_s, hp_pct; };

/* block flags (4U, C unless marked) */
#define FRZ_INFECT    0x1     /* attacks marked "can infect" infect (attackEx) */
#define FRZ_SPEED     0x8     /* motion speed x the picked factor, capped */
#define FRZ_SPEEDPICK 0x10    /* a factor picked per action start */
#define FRZ_TIRED     0x20    /* tired shorter (not ported: no GU site, frenzy.c) */
#define FRZ_RAGE_GAIN 0x40    /* the rage gauge's gain x +0xc (4U 0x933b30) */
#define FRZ_POWER     0x80    /* attack power class + 1 */
#define FRZ_HITZONE   0x100   /* hitzone values + (not ported: no GU site, frenzy.c) */

/* the 4U frenzy state a quest gives a GU monster at spawn (1..5 frenzy, 9..24 Apex; FRENZY_ARC_ONLY). slot:
 * the GU boss slot + 1 the row is for (1, 2 the quest's bosses, 3..5 its intruders), 0 = every monster of that ID in
 * the quest */
struct frenzy_quest { uint32_t quest; uint16_t em_id; uint8_t state, slot; };
/* a row state of our own (no 4U state): the quest loads the species' emNNN_15.arc for its Heaven's Mount area data
 * (tools/frenzy_arc.py AREA), the monster spawns without a frenzy state (no entry: no frenzy, aura, look, crystal) */
#define FRENZY_ARC_ONLY 0xff

/* 4U's frenzy fields of a monster as the engine keeps them: field 0x53a (frenzied), 0x544 (frenzied at spawn or once
 * overcome / started), 0x545 (Apex once); 0 for a monster without a frenzy state */
uint32_t frenzy_flag(void *self, uint32_t field);
/* the Wystone rework's view of a monster: 0 = not an Apex monster, 1 = Apex now, 2 = knocked out of Apex (weakened,
 * not Apex again yet); *level = its quest's level, 0 G2, 1 G4, 2 EX (G2 for every quest but the Apex Deviants') */
int frenzy_apex_state(void *self, int *level);

/* 1 = the monster is frenzied now, 2 = Apex now (4U's W+0x53a / Apex bit 0x20 tests), 0 = neither or no state (any
 * pointer: never dereferenced) */
int frenzy_active(void *self);

/* a loaded monster with a frenzy state (its frenzy / Apex arc carries wystone.c's effect records), 0 = none; its entry
 * goes at its destruction (frenzy_dtor) */
void *frenzy_monster(void);

/* bgm.c: the sequence of 4U's frenzy / Apex music for the monsters' poses (0 = none: the normal theme) and its STQR;
 * the STQR of one of those sequence ids (0 = not ours) */
uint32_t frenzy_bgm(void **stqr);
void *frenzy_bgm_stqr(uint32_t id);
/* bgm.c: 4U's spotted loop for the unit of key (rec+0x1b6) when it is one of our monsters, 0 = GU's own */
uint32_t frenzy_find_loop(uint32_t key);

/* 1 = every frenzy arc the quest's rows need is installed (port.c: a quest without them stays unavailable) */
int frenzy_quest_ready(uint32_t quest);

/* stage_alias.c's arc path hook passes kind-48 (enemy arc) requests here */
void frenzy_arc_path(uint32_t *regs);

/* a hook whose C side needs the hooked function's r6..r11 (the trampoline passes r0..r5 only): name_c keeps them in
 * a stack copy (hi[0] = r6 .. hi[5] = r11, before any C code can clobber them) for name_hi; r3 pads the push to 8
 * bytes */
#define HI_ENTRY(name) \
    int name##_hi(uint32_t *regs, const uint32_t *hi) __attribute__((used)); \
    __attribute__((naked)) int name##_c(uint32_t *r) \
    { __asm__ volatile("push {r3, r6-r11, lr}\n add r1, sp, #4\n bl " #name "_hi\n pop {r3, r6-r11, pc}"); } \
    int name##_hi(uint32_t *regs, const uint32_t *hi)
