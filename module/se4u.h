/* se4u.h: 4U sounds GU has no request for (se4u.c, tools/se4u.py) */
#pragma once
#include <stdint.h>

/* 4U request se of 4U's quest bank (239 overcome, 424 / 425 / 426 Wystone swipe / active / activation, 430 Apex
 * weakening, 431 Wystone ready, 432 Apex start roar; 231 the frenzy start, GU's own) or jingle bank (19 frenzy start,
 * 20 Apex start): only while a hunter is in the unit's area when unit != 0 (as 4U); at the unit's 4U joint, a jingle,
 * or 2D (231, any without a unit) */
void se4u_play(void *unit, uint32_t se);
/* se4u_play at a point of the map area `area` instead of the unit's joint (208: Gore's virus area hum); quiet: no
 * log line when it plays (a loop's repeats) */
void se4u_play_at(void *unit, uint32_t se, const float *pos, uint32_t area, int quiet);
/* 4U 0x2fd110, the frenzy (apex 0) / Apex (apex 1) start sting of the monster: SE 231 + jingle 19 / jingle 20 */
void se4u_sting(void *monster, int apex);
