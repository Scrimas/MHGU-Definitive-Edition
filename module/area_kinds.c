/* A port's own area-move record (2026-12-08, first user: Desert Seltas 0x14c, his 4U dig on every area move,
 * monsters/desert_seltas/notes/plan.md "Area moves by digging"). C unless marked.
 *
 * GU's enemy init 0x70c5c reads the monster's area_act_tbl record: index = byte enemy+0xb5f6 (0x70c7c, EN_ID + 6),
 * `bl 0x69c258(res [[g]+0x2590], index)` at 0x70c88 (its only caller; a port's index is turned into its donor's by
 * em_record_c, module/main.c), the result -> enemy+0x7628 (0x70c94), its byte +0xc -> enemy+0x7630 (0x70c9c). The
 * record is an object of 0x34 bytes (its factory 0x69c2d8 allocates 52 and clears +4..+0x33; that vtable's slot 4 is
 * the property list 0x69c4e0): +4 a string, +8..+0xb the move types [normal main, weakened main, normal sub, weakened
 * sub], +0xc group, +0xd, +0xe u16, +0x10 f32, +0x14..+0x2d the kind scripts 0..25. Its readers all go through
 * enemy+0x7628: the move type at 0x8f374..0x8f380 (obj[+8 + i]), the kind script at 0xb4ec8 -> 0x69c1c8 (obj[+0x14 +
 * kind]), and 0x8ac7c / 0x8cf50 / 0xf81ca0 / 0x8f2e4 (recipe notes; S that no reader compares the pointer itself).
 *
 * Hook aat_record @0x70C8C (right after the bl; r0 = the record object, r4 = the enemy; the displaced `movw r1,
 * #0x7628` / `cmp r0, #0` are replayed with our r0): for a port whose data file carries section AATO with an entry of
 * its em ID, r0 = a copy of the donor's object with that entry's types and kinds, so enemy+0x7628 points at the copy
 * (one copy per port, made again if GU's record object moves). Generic: any port may carry AATO.
 *
 * AATO: u32 n, n x {u16 em_id, u8 types[4] (0xff = keep the donor's), u8 kinds[26] (0 = keep the donor's)} = 32 B
 * (monsters/desert_seltas/tools/build_seltas_arc.py area_kinds). The donor's +4 string pointer is copied as it is
 * (S: the resident record outlives every quest; the copy is never destroyed, so no reference is taken or dropped). */
#include <stdint.h>
#include "util.h"
#include "game.h"
#include "port.h"

enum { R0, R1, R2, R3, R4, R5, R12, LR, SP0 };

#define AAT_TAG      "AATO"
#define AAT_ENTRY    32
#define AAT_TYPES    2            /* entry offset of types[4] */
#define AAT_KINDS    6            /* entry offset of kinds[26] */
#define REC_SIZE     0x34         /* 0x69c2d8: the factory's allocation */
#define REC_TYPES    0x08         /* 0x8f380: ldrb [obj + i + 8] */
#define REC_KINDS    0x14         /* 0x69c1cc: ldrb [obj + kind + 0x14] */
#define KINDS        26
#define KEEP_TYPE    0xff
#define EN_INDEX     0xb5f6       /* u8 the registry index 0x70c7c reads (EN_ID + 6) */

static uint8_t s_rec[PORT_N][REC_SIZE] __attribute__((aligned(8)));
static uint32_t s_from[PORT_N];   /* the donor object the copy was made from, 0 = none yet */
static uint8_t s_none[PORT_N];    /* 1 = looked: no AATO entry for this port */

static const uint8_t *entry_of(int m)
{
    uint32_t id = port_monsters[m].em_id, size;
    for (int nth = 0; ; nth++) {
        const uint8_t *sec = port_section(m, AAT_TAG, nth, &size);
        uint32_t n;
        if (!sec) return 0;
        n = size >= 4 ? PORT_U32(sec, 0) : 0;
        if (4 + n * AAT_ENTRY > size) continue;
        for (uint32_t i = 0; i < n; i++)
            if (FIELD(uint16_t, sec + 4 + i * AAT_ENTRY, 0) == id) return sec + 4 + i * AAT_ENTRY;
    }
}

int aat_record_c(uint32_t *regs)
{
    uint32_t en = regs[R4], obj = regs[R0];
    const uint8_t *e;
    int m;
    if (!en || !obj) return 0;
    m = port_by_index(FIELD(uint8_t, en, EN_INDEX));
    if (m < 0 || s_none[m]) return 0;
    if (s_from[m] != obj) {
        e = entry_of(m);
        if (!e) {
            s_none[m] = 1;
            return 0;
        }
        for (int i = 0; i < REC_SIZE; i++) s_rec[m][i] = FIELD(uint8_t, obj, i);
        for (int i = 0; i < 4; i++)
            if (e[AAT_TYPES + i] != KEEP_TYPE) s_rec[m][REC_TYPES + i] = e[AAT_TYPES + i];
        for (int k = 0; k < KINDS; k++)
            if (e[AAT_KINDS + k]) s_rec[m][REC_KINDS + k] = e[AAT_KINDS + k];
        s_from[m] = obj;
        logf("area_kinds: em %x: own area-move record, types %u %u %u %u -> %u %u %u %u, kinds 1 / 4 / 5 / 6 "
             "%u %u %u %u -> %u %u %u %u", port_monsters[m].em_id, FIELD(uint8_t, obj, REC_TYPES),
             FIELD(uint8_t, obj, REC_TYPES + 1), FIELD(uint8_t, obj, REC_TYPES + 2), FIELD(uint8_t, obj, REC_TYPES + 3),
             s_rec[m][REC_TYPES], s_rec[m][REC_TYPES + 1], s_rec[m][REC_TYPES + 2], s_rec[m][REC_TYPES + 3],
             FIELD(uint8_t, obj, REC_KINDS + 1), FIELD(uint8_t, obj, REC_KINDS + 4), FIELD(uint8_t, obj, REC_KINDS + 5),
             FIELD(uint8_t, obj, REC_KINDS + 6), s_rec[m][REC_KINDS + 1], s_rec[m][REC_KINDS + 4],
             s_rec[m][REC_KINDS + 5], s_rec[m][REC_KINDS + 6]);
    }
    regs[R0] = (uint32_t)(uintptr_t)s_rec[m];
    return 0;
}
