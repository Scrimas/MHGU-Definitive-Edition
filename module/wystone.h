/* wystone.h: 4U's Wystones (AntiVirus stones) for GU hunters (module/wystone.c, notes/apex-wystones.md "Wystones in
 * the module") */
#pragma once
#include <stdint.h>

/* 4U's AntiVirus types 1..4 (4U item table 0xf029e4, C), then the Wystone rework's (WYSTONES.md, not 4U; 5 was 4U's
 * Proto Drive, never choosable, so no saved selection holds it) */
#define WYSTONE_BRACE 1
#define WYSTONE_ELEMENT 2
#define WYSTONE_FORCE 3
#define WYSTONE_DRIVE 4
#define WYSTONE_FOCUS 5
#define WYSTONE_SIPHON 6
#define WYSTONE_BREAKER 7
#define WYSTONE_EVADE 8
#define WYSTONE_BULWARK 9
#define WYSTONE_WARD 10
#define WYSTONE_STATUS 11
#define WYSTONE_IMPACT 12
#define WYSTONE_RALLY 13
#define WYSTONE_RIDER 14
#define WYSTONE_OVERDRIVE 15
#define WYSTONE_TYPES 15

/* the character's chosen stone of a slot (0 / 1): nonzero with *type 1..WYSTONE_TYPES when one is chosen
 * (module/wystone_ui.c, the Item Box menu's selection; weak here: no stones without it) */
int wystone_sel(int slot, int *type) __attribute__((weak, visibility("hidden")));

/* 1 = the hunter (GU player object) has a Wystone of that type active now [4U 0xb485b0 / 0xb4820c / 0xb46f90 /
 * 0xb485f8: pw+0x1f8 bit 0x100000 / 0x200000 (slot timer > 0) and the slot's type]; from the quest time of its use */
int wystone_active(void *hunter, uint32_t type);

/* 1 = a slot of the hunter is active, any type [4U 0xb21ee0 / 0xb327f4: pw+0x1f8 & 0x300000; the frenzy / Apex value
 * gate, frenzy_hit] */
int wystone_any_active(void *hunter);

/* the appended item of a stone: 4U's four are the frenzy entry's Lv1 items after its crystal, the others the
 * frenzy_stones entry's (allocations.toml) */
int wystone_item(int type);
/* the stone type of an item ID, 0 = no stone (4U's Lv2 items count as their type: older selections) */
int wystone_of(uint32_t item);

/* the overcome / weaken bonus of the hunter's best active slot (the rework's per-stone value; 4U 0xb46708: Lv1 0.16,
 * Lv2 0.28), 0 for none */
float wystone_overcome_bonus(void *hunter);
/* an Apex monster was weakened (frenzy.c apex_weaken, every machine): each active stone + 10 s, the recharge cuts'
 * per-knockout caps start over (WYSTONES.md) */
void wystone_knockout(void);

/* the hunter hit on that monster the damage hooks saw last (frenzy_hit's Wystone term): 1 with its hunter, motion
 * value (attack +56) and attack kind (+0x3a), then forgotten; 0 = none for that monster */
int wystone_hit_take(void *monster, void **hunter, int32_t *mv, uint32_t *kind);
/* a hit from another source than a hunter reached the monster damage add (frenzy.c's site marks): the Apex status
 * block of the last hunter hit ends */
void wystone_hit_other(void);

/* the quest starts (frenzy.c's objective-init hook): every hunter's stones are reset [4U 0xb69884 / 0xb3bc00] */
void wystone_quest_start(void);
