/* apex_dev.h: the Apex Deviant quests, a non-4U addition (notes/apex-deviants.md): GU's 18 Deviants in 4U's Apex
 * state. Quest ID = APEX_DEV_BASE + its matching Special Permit quest 4DDLL (DD = permit line 01..18, LL = level 12 /
 * 14 / 16 = G2 / G4 / EX), so every digit GU reads gives the permit quest's line, level and category (notes: "Quest
 * IDs"). One Apex Deviant per quest: the line's Deviant. */
#pragma once
#include <stdint.h>

#define APEX_DEV_BASE  2000000u
#define APEX_DEV_LINES 18

/* the Deviant (GU registry ID, variant 4) of each permit line 01..18 (GU's permit order, C) */
static const uint16_t apex_dev_em[APEX_DEV_LINES] = {
    0x43c, 0x43d, 0x413, 0x401, 0x442, 0x425, 0x42d, 0x412, 0x402,   /* Redhelm .. Dreadking */
    0x439, 0x420, 0x450, 0x44f, 0x414, 0x452, 0x451, 0x453, 0x407,                   /* Thunderlord .. Bloodbath */
};

/* the matching permit quest 4DDLL of an Apex Deviant quest ID, 0 for any other ID */
static inline uint32_t apex_dev_source(uint32_t id)
{
    uint32_t s = id - APEX_DEV_BASE, line = s / 100 % 100, level = s % 100;
    if (id <= APEX_DEV_BASE || s / 10000 != 4 || line < 1 || line > APEX_DEV_LINES) return 0;
    return level == 12 || level == 14 || level == 16 ? s : 0;
}

/* a source's level 0 = G2, 1 = G4, 2 = EX, and its Deviant */
static inline uint32_t apex_dev_level(uint32_t source) { return (source % 100 - 12) / 2; }
static inline uint16_t apex_dev_monster(uint32_t source) { return apex_dev_em[source / 100 % 100 - 1]; }

/* quest.c: a Deviant's Frenzy list has its first quest available; Apex mode on / off (GU's Special Permit screens
 * list the Apex quests) */
int apex_dev_listed(void);
void apex_dev_mode(int on);
