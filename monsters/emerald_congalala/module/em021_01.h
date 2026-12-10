/* em021_01.h: Emerald Congalala's module code (GU Congalala uEm021_00 variant 1, ID 0x115): shared helpers. */
#ifndef EM021_01_H
#define EM021_01_H
#include <stdint.h>
#include "game.h"
#include "alloc.h"

#define EC_WORK      0xcac0     /* the class's work record pointer (4U's twin: fields +0x01 / +0x19 / +0x1a, C) */
#define EC_ACTREC    0x1428     /* the action record pointer; its +0x1a1 = the action's step byte (C: dd7f9c) */
#define EC_STEP      0x1a1
#define EC_SHELL00_FILE 0x10e89u  /* his copy of family 161's def (tools/shots_em021_01.py FID, asserted there) */

static inline int ec_ours(const void *self)
{
    return self && FIELD(uint16_t, self, EN_ID) == EMERALD_CONGALALA_EM_ID;
}

static inline uint8_t ec_step(void *self)
{
    uint8_t *r = FIELD(uint8_t *, self, EC_ACTREC);
    return r ? r[EC_STEP] : 0xff;
}

/* em021_01_shots.c */
void ec_fart(void *self, uint32_t mode);       /* 7/20 / 7/65: GU dd7f84 + 4U's gas post at its step change */

#endif
