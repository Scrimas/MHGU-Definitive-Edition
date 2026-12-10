/* wystone.c: 4U's Wystones (AntiVirus stones) for GU hunters (notes/apex-wystones.md "Wystones in the module"). C =
 * read in code / data, S = strong, G = guess.
 *
 * The Wystone rework (WYSTONES.md, the maintainer's design of 2026-12-10, NOT 4U; every frenzied / Apex monster, no
 * switch): every active stone prevents the Apex bounce; on an Apex monster element and status deal 50 % with any
 * stone (Element: element 100 % and x1.2), none without; one item per stone (the Lv2 items stay allocated, unused;
 * Proto Drive unused); the timers drain at 1/3 while the weapon is sheathed (player +0x2505: GU's own drawn flag, the
 * Whetstone end's 0x2b6e94 argument, S); a weakening adds 10 s to each active stone (wystone_knockout, from frenzy.c's
 * apex_weaken, which runs on every machine: the overcome action); each hit on an Apex monster knocked out of Apex cuts
 * 1 s off the hitting hunter's recharges, capped per knockout by the quest's level (G2 none, G4 30 s, EX 0). The
 * numbers are s_stone and the RULE_ constants below. What follows is 4U's behaviour as ported first.
 *
 * 4U (C unless marked): the hunter work pw = [player + 0xa29c] keeps two slots: types u16 +0x2c0 / +0x2c2, levels
 * +0x2c4 / +0x2c6 (one level for both, from the save), active timers f32 +0x2c8 / +0x2cc, recharge timers +0x2d0 /
 * +0x2d4; the player update 0xb17260 sets pw+0x1f8 bit 0x100000 / 0x200000 while a slot's active timer is > 0
 * (0xb22d28) and runs the timers (0xb18490: active 0 -> recharge by type, recharge 0 -> SE 431). Use: the Whetstone's
 * motion 525 (0xb5acc4, the Whetstone action 0xb580dc plays the same motion) jumping from frame 96 to 238, at frame
 * 260 0xb3cacc: the used item -> type, the slot holding it, active timer = the type's duration. A stone is usable
 * when both its timers are 0 (0xb3e0d8). Durations / recharges in frames (0xb3cbf4 / 0xb184e8 jump tables): below.
 * At quest start 0xb3bc00 the chosen stones become fixed item-bar entries {item, 99} (the pouch copies removed).
 *
 * The stones are the appended items STONE_FIRST + (level - 1) * 4 + type - 1, right after the Pure Frenzy Crystal in
 * the frenzy package's items (allocations.toml [[shared]] frenzy, shared/frenzy/tools/items_frenzy.py: 4U's
 * 1237..1240 / 1813..1816 with their own records
 * and text), never in the pouch or box. GU sites (C as read unless marked):
 *  - the use goes through GU's own item use: the item bar's request handler 0x2e9d54 takes the selected slot
 *    (0x287fec, 0x2eb424), asks vt+0x5b8 = 0x2f80f8(pl, u16 *kind, u16 *action, flags, _, item, ..) (items 56 / 252 /
 *    362: kind 1, action 90 = the Whetstone, gunners only with skill 89), gates the use by the hunter's state like a
 *    Whetstone, writes player+0x2520 = the item and starts action 90 (0x2ab670, with GU's network action message,
 *    S). wyb_classify (0x2f80f8's entry): a stone -> kind 1 / action 90 while its slot is ready, else 255 (GU's
 *    "cannot use"); the pouch count, vt+0x5bc and the skill-89 test are skipped (every weapon class uses stones).
 *  - in the Whetstone action 0x2d6634 (common action 90; 4U 0xb580dc, W), when player+0x2520 is a stone (on every
 *    machine: GU's action message carries +0x2520, nFestaNetwork::netPlActionVariableProcedure 0x2092a8, S):
 *    - wystone_whet_jump 0x2d6700 (step 1's head): -> 0x2d674c, the frame-96 -> 238 jump GU takes with Speed
 *      Sharpening (4U 0xb5acfc takes it always);
 *    - wystone_whet_use 0x2d67a8 (frame 260, past the 0x3a5ed0(mgr, 5, 1) test = 4U 0x6b4014(mgr, 5)): the stone
 *      activates (4U 0xb3cacc), no item use / sharpness / Protective Polish -> 0x2d68b8; a remote hunter's stone
 *      becomes known here;
 *    - wystone_whet_se 0x2d68cc (frame 274): no weapon-class sound (4U has no frame 274) -> 0x2d69b4.
 *  - timers: no per-frame hook. Each query advances a hunter's timers by the quest time since its last one (tick; quest
 *    time = the
 *    quest manager [0x188ad90]: limit +0xcc minutes, remaining +0x1c in units of 1 / [[0x2126764]+56] s, as the
 *    intruder scheduler 0x3a0f64 reads them (C: its elapsed minutes at 0x3a0ed4); it stands still while the quest
 *    clock does, S). 4U's timers count 60 units a second (0xb0709c subtracts the frame step: Brace's 6600 = 110 s).
 *  - effect and sounds (C): the activation ends in 0xb37294(pl, 0), and while a stone is active 4U's player update
 *    calls 0xb37294(pl, 1) every 60 units (0xb362ac): SE 425 (se4u.c, 4U's quest bank) and the effect group 1 file 118
 *    of 4U's flat EFL table 0xef895c = qe008_024 on the hunter, element mask 1 << the argument. The effect is the PEL u
 *    list-2 record WYSTONE_PEL + element of the frenzy / Apex arcs (tools/frenzy_arc.py), posted through a loaded
 *    monster with a frenzy state (frenzy_monster; none: no effect, the stones act on no other). SE 431 at a recharge
 *    end, the local hunter's only (0xb18560); nothing at the active end (0xb184b8..0xb18524). 425, 431 and the pulses
 *    come from the item window's update (bar_frame from wyb_window, every HUD frame of a quest), the hunter's area for
 *    the gate: unit +0x1054 as for monsters (S).
 *  - damage dealt (4U 0xbe9c64's factors, which GU dropped): the hunter melee handler 0x176ad0 at 0x1774f8 (raw s16 +
 *    element s20, after the raw product attack+56 x .. and GU's skill / weapon factors; kind 29's fixed damage skips
 *    it) and the shot handler 0x173a24 at 0x173f9c (raw s18 + element s20); r6 = the attack record, r9 = the monster,
 *    the hunter = attack +0xc (+0x70 for a shell record, both handlers' own rule). Callee-saved VFP registers: the
 *    naked wystone_dmg_m_c / _s_c multiply them after wystone_factors. vs a frenzied / Apex monster (frenzy_active):
 *    Force raw x1.2 (4U's s25, all three hit branches); Element element x1.2 (0xbeb1f0); an Apex hit without Element:
 *    element 0 (0xbeb220) and no status build-up (wystone_status); 4U's Drive / Proto raw x1.16 vs a frenzied (not
 *    Apex) monster (0xbea348) is gone with the rework (Drive: knockout contribution instead).
 *  - wystone_status 0x9d8c0 (0x9d8b4 = uFestaEnemy vt+0x40c, the status build-up add that both handlers call per
 *    attack+0x40 status bit after the damage; C): skipped for the monster of the last hunter hit while that hit was
 *    Apex without Element (4U skips its status blocks 0xbeb52c / 0xbeba2c / 0xbec6d8); a hit from another source ends
 *    it (frenzy.c's site marks, S: the other handlers add statuses after their 0x9d6f8 call, as 0x176ad0). The
 *    rework scales it (50 % on Apex with a stone, Status x1.5): the value is its first stack argument, plus r3 for
 *    ids 0..10 (C); until the rework only r3 was scaled, which no build-up uses, so only the skip worked.
 *  - wystone_brace 0x1793f8 (the hunter damage-taken calc 0x178b00 = 4U 0xbe8dfc, W, at its float -> int of the
 *    damage, where both its attack-kind paths meet; r4 = the attack kind, r9 = the hunter, sp+0x54 = its r0, the
 *    attacker S, stored at 0x178c3c and reloaded into r10 at 0x1793f4; sp+0x44 holds the attack's motion value,
 *    0x178b54, which the hook read until the rework: Brace never applied, C): 4U 0xbe9550 x0.75 (0xbe96dc) when the
 *    attacker is frenzied or Apex and the kind is not 29. The rework's Element malus there too: the attack's element
 *    index at sp+0x18 (0x179280..0x1792cc from attack +0x40's first element bit: 0..4 fire, water, thunder, ice,
 *    dragon, S; 5 = none, C), s0 already past the hunter's resistance.
 *  - the rework's maluses, each on the hunter's own machine only (the functions return unless 0x27bcd0(player), C):
 *    wystone_sharp 0x178418 (the blade hit helper 0x178030 before its only per-hit call of the sharpness change
 *    0x2ad288(player, r1 = sxth r6, flag): r6 = the cost, < 0 a loss, r5 the hunter; HI_ENTRY's hi[0] is r6, popped
 *    back: Force x2); wystone_blight 0x2f37f0 (the shared exit of the blight apply 0x2f331c, its one caller the hit
 *    reaction 0x2f0f20, r9 the player: requests s16 player+0x3238 + 2 i, state 2 bits per element at +0x2850, timers
 *    f32 +0x28ec / +0x28f4 / +0x28f8 / +0x28fc / +0x2900 set to 900, 3600, 5400 or 7200, C / S: Element x1.25 on a
 *    timer just set); wystone_heal 0x2a4804 (the heal with recovery skills (player, amount), an item's when its
 *    return address is in the item-effect function 0x2fafc4..0x2fd2c4, C: Brace x0.5).
 *  - frenzy.c's Apex bounce hooks ask wystone_any_active (the rework; 4U: Drive / Proto); the overcome term: frenzy_hit
 *    asks wystone_hit_take / wystone_overcome_bonus.
 * LDN (S): each machine computes the hits of its own hunter (the handlers run on the attacker's machine) and the
 * damage its own hunter takes, so those effects need only the local hunter's slots; a remote hunter's stone becomes
 * known on a machine when its copy of action 90 reaches frame 260 with the stone in +0x2520 (the overcome bonus of
 * its hits on a machine that counts them); nothing is consumed there either, its effect and sounds play there too.
 * Not ported: 4U's Wystone HUD widget 0xb8f58c (a stone icon per slot while active, another object while recharging,
 * a flash when ready again); the item window's icon shows the states (wyb_window).
 *
 * The item bar. GU (C): the bar's selection is the local player's u16 +0x3298, an index into the pouch manager's 50
 * slots {u16 item, s16 count} at mgr+26 (mgr = [0x183a828]): 0..23 the pouch, 32..49 more stacks, 24..31 only while
 * 0x27c7ec(player, 1); the slot getter 0x19b670(mgr, index, mode) returns 0 past 49. The bar steps with 0x19bfcc(mgr,
 * index, back) (forward order 0..23, 32..39, 40..49, 24..31 (gated), wrapping to 0; the quest starts on 40, the
 * fixed quest items 40..49), skipping slots with count < 1 or an item 0x194250 refuses. Ours: virtual indices 50 / 51
 * (BAR_IDX + slot), never pouch slots (not stolen, not consumed, not saved), answered at the bar's own readers, not
 * in GU's generic slot getter (notes "Load times"):
 *  - wyb_slot 0x287fec (the local player's slot by index, 0x19b670 behind 0x27bcd0: the request handler 0x2eb424, the
 *    bar's 0x2d9818 / 0x120fb14), wyb_sel 0x650f04 and wyb_near 0x650fac (cUIOCPanelItemSelector vt39 0x650d20: the
 *    selected entry, then its neighbours; the L / S selectors' vt39 0x651494 / 0x651b20 branch to it), wyb_hud
 *    0x60f34c (the HUD 0x60ebc0), wyb_form 0x563290 and wyb_form_near 0x563350 (cUIOFormItemWindow 0x562f60): our
 *    index -> a static slot {stone, 1} ({0, 0} for a slot without a stone; GU reads the slot unchecked, so never null);
 *  - wyb_next 0x19bfcc: the stones between GU's entries before 40 and 40 (the end of the bar the player scrolls to);
 *  - wyb_window 0x562f34: the quest's item display is cUIOFormItemWindow (hud1_item.gui; the CPanel selectors are
 *    touch panels that never drew in a quest, playtest 3), its vt19 0x562e2c, after its 0x54e96c calls of its 6
 *    cItemIconForHud entries (window +0x84 + 0x20 k: 0 the selected box, 1..5 the scroll list; +4 item, +8 instance,
 *    +0xc rect kind, +0x10 the icon, +0x14 a second sprite on the same atlas (Txt_itemicon_a: GU shows it only for
 *    marked items, never for a stone), +0x18 the red cross (shown by 0x54eb44 for an item not in the pouch)); r4 =
 *    the window. A stone draws 4U's icon of its type from our item atlas (icons.c icons_item_own, tools/ui_icons.py
 *    ITEM_ATLASES; no atlas: the record's Whetstone icon) on both sprites, each showing one part of the cell. 4U's bar
 *    icon 0xb9ed80 (C): active = a glow (255, 210, 0, alpha 80 + 50 (1 + cos(timer / 20))) over the top 2 + 22 f of
 *    the cell's 24 texels, f = time left / duration (0xb45014), and black alpha 200 over the rest below (its v starts
 *    past the glow's); recharging = black alpha 200 over the top 2 + 22 f, f = recharge left / recharge (0xb480cc),
 *    and the "cannot use" object; ready = a white flash, alpha 20 per unit for 12.5 units then back down (0xb9f418..),
 *    then plain. Both 4U overlays are the icon's own cell tinted, so ours tint the parts: the glow mixed in by its
 *    alpha, the black as base x 55 / 255. The cross only while recharging (the maintainer's "non-usable state", as
 *    4U's object). The texture objects (C: no sequence overrides or tracks on them) keep what we write, so GU's
 *    values are saved at a sprite's first stone and given back when its entry shows another item. */
#include <stdint.h>
#include "util.h"
#include "game.h"
#include "port.h"        /* alloc.h: SHARED_FRENZY_ITEM_FIRST */
#include "frenzy.h"
#include "wystone.h"
#include "se4u.h"
#include "icons.h"
#include "efx.h"

enum { R0, R1, R2, R3, R4, R5, R12, LR };
#define STACK(regs) ((uint8_t *)&(regs)[8])   /* the hooked function's sp: the trampoline pushed 8 words */

#define BRACE_RATE 0.75f        /* 4U 0xbe96dc */
/* the rework's maluses (header, WYSTONES.md; the maintainer tunes them) */
#define FORCE_SHARP    2        /* sharpness loss per blade hit */
#define ELEMENT_TAKEN  1.25f    /* damage of the monster's elemental attacks */
#define ELEMENT_BLIGHT 1.25f    /* blight length */
#define BRACE_HEAL     0.5f     /* healing items */
#define EVADE_TAKEN    1.2f     /* damage taken */
/* the rework's bonuses beyond 4U's (vs a frenzied / Apex monster, as 4U's stones) */
#define STATUS_RATE    1.5f     /* status build-up (on an Apex monster: from 100 %) */
#define OVERDRIVE_RATE 1.25f    /* raw and element */
#define PL_VIRUS       0x2984   /* s16 virus gauge: 0 clean, 1..99 infected, 100 the virus (frenzy.c) */
#define VIRUS_FULL     100
#define FOCUS_ARTS     1.5f     /* Hunter Arts gauge fill */
#define FOCUS_REGEN    0.5f     /* stamina recovery */
#define SIPHON_HEAL    0.03f    /* of the damage dealt */
#define BULWARK_GUARD  0.5f     /* guard stamina cost */
#define WARD_HP        0.8f     /* of max health */
#define IMPACT_COST    1.5f     /* dash and action stamina costs */
#define RALLY_BELOW    0.3f     /* of max health: heal to RALLY_TO */
#define RALLY_TO       0.6f
#define RALLY_STAMINA  150.0f   /* max stamina -25 (GU's internal unit is 6 per displayed point, S) */
#define OVERDRIVE_HP   4.0f     /* per second */
#define BREAKER_PART   1.3f     /* part damage */
#define IMPACT_RATE    1.5f     /* stun and exhaust */
#define RIDER_RATE     1.5f     /* mount build-up and the hunter's ride gauge */
#define EVADE_IFRAMES  1.5f     /* a dodge's invulnerability */
#define BULWARK_IFRAMES 0.5f
#define STATUS_AILMENT 1.5f     /* the hunter's poison, paralysis and sleep */
/* the hunter (C unless marked): s16 health +0x13d6, its max +0x13d8, the red health top +0x13da; f32 stamina +0x13e0,
 * its max +0x13e4, which GU keeps in [150, 900] */
#define PL_HP          0x13d6
#define PL_HP_MAX      0x13d8
#define PL_HP_RED      0x13da
#define PL_STAM        0x13e0
#define PL_STAM_MAX    0x13e4
#define STAM_MIN       150.0f
#define STAM_MAX       900.0f
typedef void (*hp_add_t)(void *pl, int32_t n, int32_t mode);
#define hpAdd          FN(hp_add_t, 0x2a451c)   /* vt+0x4f0: + n health up to max, local hunter only (C) */
typedef int (*hp_hurt_t)(void *pl, int32_t n);
#define hpHurt         FN(hp_hurt_t, 0x2f4930)  /* poison's tick: - health, carts at 0 (C) */
#define KIND_NO_BRACE 29        /* 4U 0xbe9480: this attack kind skips the multiplier */
#define FORCE_RATE 1.2f         /* 4U s25 / s27 (0xbea590) */
#define ELEMENT_RATE 1.2f       /* 4U 0xbeb1f8 */
/* the rework's rules (header, WYSTONES.md) */
#define RULE_APEX_ELEMENT 0.5f  /* element on an Apex monster with a stone other than Element */
#define RULE_APEX_STATUS  0.5f  /* status build-up on an Apex monster with any stone */
#define RULE_SHEATHED     (1.0f / 3.0f)   /* the active drain while the weapon is sheathed */
#define RULE_KNOCKOUT_S   10.0f /* added to each active stone per weakening */
#define RULE_CUT_S        1.0f  /* recharge cut per hit on an Apex monster knocked out of Apex */
static const float s_cut_cap[3] = { 1e9f, 30.0f, 0.0f };   /* by quest level G2 / G4 / EX, per knockout */
#define PL_ITEM   0x2520        /* u16: the item in use (the Whetstone action's, 0x2d67b8) */
#define PL_DRAWN  0x2505        /* u8: 1 = weapon drawn (header) */
#define ACT_WHETSTONE 90
#define KIND_COMMON 1           /* 0x2f8a58: the Whetstone's kind */
#define KIND_NONE 255           /* 0x2f810c: nothing to use */
#define STONE_FIRST (SHARED_FRENZY_ITEM_FIRST + 1)   /* the frenzy package's items: the crystal, then the stones */
#define FPS_4U 60.0f            /* 4U's timers count 60 units a second (header) */
#define AURA_SEC 1.0f           /* 4U 0xb35fe0: 60 units */
#define WYSTONE_PEL 2900        /* tools/frenzy_arc.py WYSTONE_PEL: + the element, 0 the use, 1 the pulse */
#define QUEST_MGR  0x188ad90u   /* the quest manager (quest.c, frenzy.c) */
#define QM_LIMIT   0xcc         /* int: the quest's minutes */
#define QM_LEFT    0x1c         /* the quest time left (0x3a0f80) */
#define TIME_UNIT  0x2126764u   /* [x]+56: f32 units of QM_LEFT per second (0x3a0f78) */

/* by type (WYSTONES.md, the maintainer tunes them): seconds active / recharging, the knockout contribution of the
 * hunter's hits. 4U's were active 110 / 80 / 70 / 65 s (frames 0xb3cc50..0xb3cc60), recharge 90 / 90 / 110 / 130 s
 * (0xb185b8..0xb185d0), contribution Lv1 0.16 / Lv2 0.28 (0xb46708) */
static const struct { float active, recharge, ko; } s_stone[] = {
    [WYSTONE_BRACE] = { 110, 90, 0.28f }, [WYSTONE_ELEMENT] = { 80, 90, 0.28f },
    [WYSTONE_FORCE] = { 70, 110, 0.28f }, [WYSTONE_DRIVE] = { 65, 260, 0.60f },
    [WYSTONE_FOCUS] = { 80, 90, 0.28f }, [WYSTONE_SIPHON] = { 70, 110, 0.28f },
    [WYSTONE_BREAKER] = { 80, 90, 0.0f }, [WYSTONE_EVADE] = { 80, 90, 0.28f },
    [WYSTONE_BULWARK] = { 90, 90, 0.28f }, [WYSTONE_WARD] = { 90, 100, 0.28f },
    [WYSTONE_STATUS] = { 80, 90, 0.28f }, [WYSTONE_IMPACT] = { 80, 90, 0.28f },
    [WYSTONE_RALLY] = { 90, 120, 0.28f }, [WYSTONE_RIDER] = { 80, 90, 0.28f },
    [WYSTONE_OVERDRIVE] = { 45, 150, 0.28f },
};
_Static_assert(sizeof s_stone / sizeof s_stone[0] == WYSTONE_TYPES + 1, "a row per stone");

enum { READY, ACTIVE, RECHARGING };
struct hunter {
    void *pl;
    uint8_t type[2];
    uint8_t st[2];
    float left[2];              /* seconds left of the slot's state (ACTIVE / RECHARGING) */
    float cut[2];               /* recharge cut since the last knockout */
    float ready_at[2];          /* quest time the slot got ready again, < 0 = not since its last use */
    float last;                 /* quest time of the last tick, < 0 = none yet */
    float aura;                 /* quest time of the next SE 425 */
    uint8_t rallied[2];         /* Rally's heal used in this activation */
    float stam_cut;             /* Rally's max stamina cut now applied */
    float drain, siphon;        /* Overdrive / Siphon HP not yet whole */
};
#define HUNTERS 4
static struct hunter s_h[HUNTERS];

/* the item window's sprites a stone was drawn on (entry k: [2k] its icon, [2k + 1] its second sprite) with GU's values
 * to give back; spr 0 = GU's own (header "The item bar") */
#define WIN_ENTRIES 6
static struct { uint8_t *spr; float size[2], y, rect[4]; uint32_t colour; uint8_t cp; } s_gu[2 * WIN_ENTRIES];
static uint8_t s_seen[2];       /* the state + 1 the window last logged per local slot, 0 = none yet this quest */

/* the last hunter hit the damage hooks saw (frenzy_hit's term) and the monster whose statuses it blocks */
static struct { void *monster, *hunter, *target; int32_t mv; uint32_t kind; } s_hit;   /* target: not taken */
static struct { void *monster; float k; } s_status;   /* the status factor of the last hunter hit on that monster */

int wystone_item(int type)
{
    return type <= WYSTONE_DRIVE ? STONE_FIRST + type - 1 : SHARED_FRENZY_STONES_ITEM_FIRST + type - WYSTONE_FOCUS;
}

int wystone_of(uint32_t item)
{
    uint32_t k = item - STONE_FIRST, n = item - SHARED_FRENZY_STONES_ITEM_FIRST;
    if (k < 8) return (int)(k % 4) + WYSTONE_BRACE;
    return n <= WYSTONE_TYPES - WYSTONE_FOCUS ? (int)n + WYSTONE_FOCUS : 0;
}

/* the quest time in seconds (header), < 0 without a quest clock */
static float quest_time(void)
{
    uint8_t *qm = *(uint8_t **)MAIN(QUEST_MGR), *u = *(uint8_t **)MAIN(TIME_UNIT);
    if (!qm || !u) return -1;
    int32_t limit = FIELD(int32_t, qm, QM_LIMIT), full = limit * (int32_t)FIELD(float, u, 56) * 60;
    if (full <= 0) return -1;
    return (float)(full - (int32_t)FIELD(uint32_t, qm, QM_LEFT)) * (float)(limit * 60) / (float)full;
}

static struct hunter *find(void *pl)
{
    for (int i = 0; pl && i < HUNTERS; i++) if (s_h[i].pl == pl) return &s_h[i];
    return 0;
}

/* a free entry (find(0) finds none: its loop stops at a null pointer) */
static struct hunter *add(void *pl)
{
    for (int i = 0; i < HUNTERS; i++)
        if (!s_h[i].pl) {
            s_h[i] = (struct hunter){ .pl = pl, .ready_at = { -1, -1 }, .last = -1 };
            return &s_h[i];
        }
    return 0;
}

static void *local_hunter(void)
{
    uint8_t *root = *(uint8_t **)PLAYER_ROOT;
    return root ? *(void **)(root + 0x58) : 0;
}

void wystone_quest_start(void)
{
    for (int i = 0; i < HUNTERS; i++) s_h[i].pl = 0;      /* add() sets up the rest */
    s_hit.monster = s_hit.target = s_hit.hunter = s_status.monster = 0;
    s_seen[0] = s_seen[1] = 0;
}

/* the local hunter's entry, its slots from the character's selection at its first use in a quest: two different
 * types (the level is dropped: header) */
static struct hunter *local(void)
{
    void *pl = local_hunter();
    struct hunter *h = find(pl);
    if (h || !pl || !(h = add(pl))) return h;
    for (int k = 0; k < 2; k++) {
        int t = 0;
#ifdef TEST_WYSTONE
        t = k ? WYSTONE_ELEMENT : WYSTONE_FORCE;             /* test: Force, Element */
#else
        if (!wystone_sel || !wystone_sel(k, &t)) continue;
#endif
        if (t < 1 || t > WYSTONE_TYPES || (k && t == h->type[0])) continue;
        h->type[k] = (uint8_t)t;
    }
    logf("wystone: hunter %x: stones %u / %u", (uint32_t)(uintptr_t)pl, h->type[0], h->type[1]);
    return h;
}

#ifdef TEST_FRENZY
/* test: an effect's first n applications, so one playtest log shows each stone at work */
#define TLOG(n, ...) do { static uint8_t s_c; if (s_c < (n)) { s_c++; logf(__VA_ARGS__); } } while (0)
#else
#define TLOG(n, ...) do { } while (0)
#endif

static int slot_of(const struct hunter *h, uint32_t type)
{
    for (int k = 0; k < 2; k++) if (h->type[k] == type && h->st[k] == ACTIVE) return k;
    return -1;
}

/* the stones' effects on the local hunter's own fields, which only its machine writes (GU's health / stamina /
 * virus functions return for another machine's hunter, 0x27bcd0, C); dt = 0 on a second tick in a frame */
static void local_frame(struct hunter *h, float dt)
{
    uint8_t *pl = h->pl;
    int16_t *hp = &FIELD(int16_t, pl, PL_HP), max = FIELD(int16_t, pl, PL_HP_MAX);
    float *smax = &FIELD(float, pl, PL_STAM_MAX);
    int k;
#ifdef TEST_FRENZY
    {   /* playtest 3: stones drained at the sheathed rate while the maintainer fought, so PL_DRAWN's meaning is in
         * doubt; the bytes around it, logged on each change, name the drawn state */
        static uint32_t s_w[2];
        static uint16_t s_n;
        uint32_t w0 = FIELD(uint32_t, pl, 0x2504), w1 = FIELD(uint32_t, pl, 0x2508);
        if ((w0 != s_w[0] || w1 != s_w[1]) && s_n < 300) {
            s_n++;
            s_w[0] = w0, s_w[1] = w1;
            logf("wywatch: weapon state +2504 %08x +2508 %08x at %d.%d s", w0, w1, (int)h->last,
                 (int)(h->last * 10) % 10);
        }
    }
#endif
    /* Ward: an infection is cleared before it turns into the virus (frenzy.c "Infection"); health stays under 80 %
     * of its max, red health included */
    if (slot_of(h, WYSTONE_WARD) >= 0) {
        int16_t *g = &FIELD(int16_t, pl, PL_VIRUS), cap = (int16_t)((float)max * WARD_HP);
        if (*g > 0 && *g < VIRUS_FULL) {
            logf("wystone: Ward: infection %d cleared", *g);
            *g = 0;
        }
        if (*hp > cap) *hp = cap;
        if (FIELD(int16_t, pl, PL_HP_RED) > cap) FIELD(int16_t, pl, PL_HP_RED) = cap;
    }
    /* Siphon: no red health, a hit takes all it removes */
    if (slot_of(h, WYSTONE_SIPHON) >= 0) {
        if (FIELD(int16_t, pl, PL_HP_RED) > *hp)
            TLOG(4, "wystone: Siphon malus: red health %d cleared", FIELD(int16_t, pl, PL_HP_RED) - *hp);
        FIELD(int16_t, pl, PL_HP_RED) = *hp;
    }
    /* Rally: once per activation, under 30 % health back to 60 %; max stamina -25 while active */
    if ((k = slot_of(h, WYSTONE_RALLY)) >= 0) {
        if (!h->rallied[k] && *hp > 0 && *hp < (int16_t)((float)max * RALLY_BELOW)) {
            int32_t n = (int32_t)((float)max * RALLY_TO) - *hp;
            h->rallied[k] = 1;
            logf("wystone: Rally: health %d +%d", *hp, n);
            hpAdd(pl, n, 0);
        }
        if (h->stam_cut == 0.0f) {
            h->stam_cut = *smax - STAM_MIN < RALLY_STAMINA ? *smax - STAM_MIN : RALLY_STAMINA;
            *smax -= h->stam_cut;
            if (FIELD(float, pl, PL_STAM) > *smax) FIELD(float, pl, PL_STAM) = *smax;
        }
    } else if (h->stam_cut != 0.0f) {                   /* food may have raised the max meanwhile: GU's cap */
        *smax = *smax + h->stam_cut > STAM_MAX ? STAM_MAX : *smax + h->stam_cut;
        h->stam_cut = 0.0f;
    }
    /* Overdrive: -4 health a second through poison's own tick, so 0 carts */
    if (slot_of(h, WYSTONE_OVERDRIVE) >= 0 && *hp > 0) {
        int32_t n;
        h->drain += dt * OVERDRIVE_HP;
        if ((n = (int32_t)h->drain) > 0) {
            h->drain -= (float)n;
            TLOG(4, "wystone: Overdrive malus: health %d -%d", *hp, n);
            hpHurt(pl, -n);
        }
    }
}

/* the hunter's timers advanced to now: the active drain slowed while sheathed, SE 431 when a local stone gets ready
 * (4U 0xb18560: 2D) */
static void tick(struct hunter *h, float now)
{
    float dt;
    if (now < 0) return;
    dt = h->last >= 0 && now > h->last ? now - h->last : 0.0f;
    h->last = now;
    for (int k = 0; k < 2; k++) {
        float d = dt;
        if (h->st[k] == ACTIVE) {
            h->left[k] -= FIELD(uint8_t, h->pl, PL_DRAWN) ? d : d * RULE_SHEATHED;
            if (h->left[k] > 0) continue;
            h->st[k] = RECHARGING;
            h->left[k] += s_stone[h->type[k]].recharge; /* the active overshoot already counts toward it */
            d = 0;
            if (h->pl == local_hunter())
                logf("wystone: stone %u (slot %u) recharging at %d s", h->type[k], k, (int)now);
        }
        if (h->st[k] == RECHARGING && (h->left[k] -= d) <= 0) {
            h->st[k] = READY;
            h->ready_at[k] = now;
            if (h->pl == local_hunter()) {
                logf("wystone: stone %u (slot %u) ready", h->type[k], k);
                se4u_play(0, 431);
            }
        }
    }
    if (h->pl == local_hunter()) local_frame(h, dt);
}

/* the hunter's entry with its timers up to date, 0 = none */
static struct hunter *get(void *pl)
{
    struct hunter *h = find(pl);
    if (h) tick(h, quest_time());
    return h;
}

int wystone_active(void *hunter, uint32_t type)
{
    struct hunter *h = get(hunter);
    for (int k = 0; h && k < 2; k++) if (h->type[k] == type && h->st[k] == ACTIVE) return 1;
    return 0;
}

int wystone_any_active(void *hunter)
{
    struct hunter *h = get(hunter);
    for (int k = 0; h && k < 2; k++) if (h->st[k] == ACTIVE) return 1;
    return 0;
}

float wystone_overcome_bonus(void *hunter)
{
    struct hunter *h = get(hunter);
    float b = 0;
    for (int k = 0; h && k < 2; k++) {
        if (h->st[k] != ACTIVE) continue;
        if (s_stone[h->type[k]].ko <= 0) return 0;      /* Breaker's malus: the other slot can't make it up */
        if (s_stone[h->type[k]].ko > b) b = s_stone[h->type[k]].ko;
    }
    return b;
}

void wystone_knockout(void)
{
    for (int i = 0; i < HUNTERS; i++) {
        struct hunter *h = get(s_h[i].pl);
        for (int k = 0; h && k < 2; k++) {
            h->cut[k] = 0;
            if (h->st[k] != ACTIVE) continue;
            h->left[k] += RULE_KNOCKOUT_S;
            logf("wystone: hunter %x stone %u: knockout, +%d s, %d s left", (uint32_t)(uintptr_t)h->pl, h->type[k],
                 (int)RULE_KNOCKOUT_S, (int)h->left[k]);
        }
    }
}

/* a hunter hit on an Apex monster knocked out of Apex: each recharging stone 1 s sooner, up to the level's cap */
static void recharge_cut(void *hunter, int level)
{
    struct hunter *h = get(hunter);
    for (int k = 0; h && k < 2; k++) {
        float c = s_cut_cap[level] - h->cut[k];
        if (h->st[k] != RECHARGING || c <= 0) continue;
        if (c > RULE_CUT_S) c = RULE_CUT_S;
        h->cut[k] += c;
        h->left[k] -= c;
#ifdef TEST_FRENZY
        logf("wystone: stone %u recharge -%d s (%d s cut this knockout), %d s left", h->type[k], (int)c,
             (int)h->cut[k], (int)h->left[k]);
#endif
    }
    if (h) tick(h, h->last);                            /* a cut to 0 gets ready now */
}

int wystone_hit_take(void *monster, void **hunter, int32_t *mv, uint32_t *kind)
{
    if (!monster || s_hit.monster != monster) return 0;
    *hunter = s_hit.hunter, *mv = s_hit.mv, *kind = s_hit.kind;
    s_hit.monster = 0;
    return 1;
}

void wystone_hit_other(void)
{
    s_status.monster = s_hit.monster = 0;
}

/* 0x2f80f8 (pl, u16 *kind, u16 *action, flags; stack: _, item, ..) at its entry: a stone of the local hunter's
 * slots -> the Whetstone's action while that slot is ready, else nothing to use (header) */
int wyb_classify_c(uint32_t *regs)
{
    int t = wystone_of(regs[8 + 1] & 0xffff), ok = 0;
    struct hunter *h;
    if (!t) return 0;
    if ((void *)regs[R0] == local_hunter() && local() && (h = get(local_hunter())) != 0)
        for (int k = 0; k < 2; k++)
            if (h->type[k] == t) ok = h->st[k] == READY;
    *(uint16_t *)regs[R1] = ok ? KIND_COMMON : KIND_NONE;
    *(uint16_t *)regs[R2] = ok ? ACT_WHETSTONE : KIND_NONE;
    regs[R0] = (uint32_t)ok;
    return 1;
}

static int stone_in_use(void *pl)
{
    return wystone_of(FIELD(uint16_t, pl, PL_ITEM));
}

int wystone_whet_jump_c(uint32_t *regs)
{
    return stone_in_use((void *)regs[R4]);              /* MID_EXIT 0x2d674c: the frame-96 -> 238 jump */
}

/* 4U 0xb37294(pl, element): SE 425 and the effect's element on the hunter (header) */
static void stone_fx(void *pl, uint32_t element)
{
    static uint32_t s_n;
    void *owner = frenzy_monster();
    se4u_play(pl, 425);
    if (owner) efx_on(owner, WYSTONE_PEL + element, pl);
    else if (++s_n <= 5) logf("wystone: no monster with a frenzy state loaded: no effect");
}

int wystone_whet_use_c(uint32_t *regs)
{
    void *pl = (void *)regs[R4];
    int t = wystone_of(FIELD(uint16_t, pl, PL_ITEM)), k;
    struct hunter *h;
    if (!t) return 0;
    h = pl == local_hunter() ? local() : find(pl) ? find(pl) : add(pl);
    if (h) tick(h, quest_time());
    if (!h) return 1;
    k = h->type[0] == t ? 0 : h->type[1] == t ? 1 : -1;
    if (k < 0 && pl != local_hunter()) {                /* a remote hunter's stone: its slot from the use */
        k = !h->type[0] ? 0 : 1;
        h->type[k] = (uint8_t)t;
    }
    if (k >= 0) {
        h->st[k] = ACTIVE;
        h->left[k] = s_stone[t].active;
        h->ready_at[k] = -1;
        h->rallied[k] = 0;
        logf("wystone: hunter %x stone %u (slot %u) active %u s at %d s", (uint32_t)(uintptr_t)pl, t, k,
             (uint32_t)s_stone[t].active, (int)h->last);
        stone_fx(pl, 0);
    }
    return 1;                                           /* MID_EXIT 0x2d68b8: no item use, no sharpness */
}

int wystone_whet_se_c(uint32_t *regs)
{
    return stone_in_use((void *)regs[R4]);              /* MID_EXIT 0x2d69b4: no weapon sound at frame 274 */
}

/* the hit's raw / element factors (out[0] / out[1]) for the attack record on the monster; remembers the hit */
void wystone_factors(const uint8_t *atk, void *monster, float *out) __attribute__((used));
void wystone_factors(const uint8_t *atk, void *monster, float *out)
{
    void *hunter = *(void **)(atk + (atk[0x10] && !atk[0x6e] ? 0x70 : 0xc));
    int f = frenzy_active(monster), level, any;
    out[0] = out[1] = 1.0f;
    s_hit.monster = s_hit.target = monster, s_hit.hunter = hunter, s_hit.mv = FIELD(int16_t, atk, 56);
    s_hit.kind = atk[0x3a];
    s_status.monster = 0;
    if (!hunter) return;
    if (frenzy_apex_state(monster, &level) == 2) recharge_cut(hunter, level);
    if (!f) return;
    any = wystone_any_active(hunter);
    if (wystone_active(hunter, WYSTONE_FORCE)) out[0] *= FORCE_RATE;
    if (wystone_active(hunter, WYSTONE_ELEMENT)) out[1] *= ELEMENT_RATE;
    else if (f == 2) out[1] *= any ? RULE_APEX_ELEMENT : 0.0f;
    if (wystone_active(hunter, WYSTONE_OVERDRIVE)) out[0] *= OVERDRIVE_RATE, out[1] *= OVERDRIVE_RATE;
    s_status.k = wystone_active(hunter, WYSTONE_STATUS) ? STATUS_RATE : f != 2 ? 1.0f : any ? RULE_APEX_STATUS : 0.0f;
    if (s_status.k != 1.0f) s_status.monster = monster;
#ifdef TEST_FRENZY
    if (out[0] != 1.0f || out[1] != 1.0f || s_status.monster)
        logf("wystone: hit kind %u: raw x%d%% element x%d%% status x%d%%", atk[0x3a], (int)(out[0] * 100),
             (int)(out[1] * 100), s_status.monster ? (int)(s_status.k * 100) : 100);
#endif
}

/* Siphon: 3 % of the hit's damage (raw + element, as the handler adds them next) back as health; the heal does
 * nothing for another machine's hunter (C) */
void wystone_dealt(float dmg) __attribute__((used));
void wystone_dealt(float dmg)
{
    struct hunter *h = s_hit.hunter ? find(s_hit.hunter) : 0;
    int32_t n;
    if (!h || dmg <= 0 || !wystone_active(h->pl, WYSTONE_SIPHON)) return;
    h->siphon += dmg * SIPHON_HEAL;
    if ((n = (int32_t)h->siphon) > 0) {
        h->siphon -= (float)n;
        TLOG(6, "wystone: Siphon: hit %d heals %d", (int)dmg, n);
        hpAdd(h->pl, n, 0);
    }
}

/* melee 0x1774f8 (vadd s0, s20, s16): raw s16, element s20; shots 0x173f9c (vadd s0, s20, s18): raw s18 */
__attribute__((naked)) int wystone_dmg_m_c(uint32_t *r)
{
    __asm__ volatile("push {r4, lr}\n sub sp, sp, #8\n mov r0, r6\n mov r1, r9\n mov r2, sp\n bl wystone_factors\n"
                     "vldr s0, [sp]\n vldr s1, [sp, #4]\n vmul.f32 s16, s16, s0\n vmul.f32 s20, s20, s1\n"
                     "vadd.f32 s0, s16, s20\n bl wystone_dealt\n add sp, sp, #8\n mov r0, #0\n pop {r4, pc}");
}

__attribute__((naked)) int wystone_dmg_s_c(uint32_t *r)
{
    __asm__ volatile("push {r4, lr}\n sub sp, sp, #8\n mov r0, r6\n mov r1, r9\n mov r2, sp\n bl wystone_factors\n"
                     "vldr s0, [sp]\n vldr s1, [sp, #4]\n vmul.f32 s18, s18, s0\n vmul.f32 s20, s20, s1\n"
                     "vadd.f32 s0, s18, s20\n bl wystone_dealt\n add sp, sp, #8\n mov r0, #0\n pop {r4, pc}");
}

/* 0x9d8b4 (monster, part, status, r3, value on the stack, ..) at 0x9d8c0, before 0x9d8c4 keeps r3 (C) */
int wystone_status_c(uint32_t *regs)
{
    /* the value is the first stack argument (+ r3 for ids 0..10, 0x9d9a0); r3 alone reached none of the build-ups
     * (ids 11..15 add only the stack one, 0x9d970, C) */
    int32_t *arg = &FIELD(int32_t, STACK(regs), 0x30), v = (int32_t)regs[R3];
    if (!s_status.monster || (void *)regs[R0] != s_status.monster) return 0;
#ifdef TEST_FRENZY
    logf("wystone: hit: status %u +%d +%d x%d%%", regs[R2], *arg, v, (int)(s_status.k * 100));
#endif
    if (s_status.k <= 0.0f) return 1;                   /* MID_EXIT 0x9db10: its epilogue */
    regs[R3] = (uint32_t)(int32_t)((float)v * s_status.k);
    *arg = (int32_t)((float)*arg * s_status.k);
    return 0;
}

HI_ENTRY(wystone_brace)
{
    float *fp = (float *)(void *)(regs - 16);           /* the trampoline's d0..d7: s0 = the damage */
    void *hunter = (void *)hi[3], *attacker = *(void **)(STACK(regs) + 0x54);
    if (regs[R4] == KIND_NO_BRACE) return 0;
    if (FIELD(uint32_t, STACK(regs), 0x18) < 5 && wystone_active(hunter, WYSTONE_ELEMENT)) {
#ifdef TEST_FRENZY
        logf("wystone: Element malus: elemental damage taken %d -> %d", (int32_t)fp[0],
             (int32_t)(fp[0] * ELEMENT_TAKEN));
#endif
        fp[0] *= ELEMENT_TAKEN;
    }
    if (wystone_active(hunter, WYSTONE_EVADE)) fp[0] *= EVADE_TAKEN;
    if (!wystone_active(hunter, WYSTONE_BRACE) || !frenzy_active(attacker)) return 0;
#ifdef TEST_FRENZY
    logf("wystone: Brace: damage taken %d -> %d", (int32_t)fp[0], (int32_t)(fp[0] * BRACE_RATE));
#endif
    fp[0] *= BRACE_RATE;
    return 0;
}

HI_ENTRY(wystone_sharp)
{
    int32_t cost = (int32_t)hi[0];
    if (cost >= 0 || !wystone_active((void *)regs[R5], WYSTONE_FORCE)) return 0;
    TLOG(4, "wystone: Force malus: sharpness %d -> %d", cost, cost * FORCE_SHARP);
    ((uint32_t *)hi)[0] = (uint32_t)(cost * FORCE_SHARP);
    return 0;
}

HI_ENTRY(wystone_blight)
{
    static const uint16_t s_timer[5] = { 0x28ec, 0x28f4, 0x28f8, 0x28fc, 0x2900 };
    uint8_t *pl = (uint8_t *)hi[3];
    (void)regs;
    if (!wystone_active(pl, WYSTONE_ELEMENT)) return 0;
    for (int i = 0; i < 5; i++) {
        float *t = &FIELD(float, pl, s_timer[i]);
        if (FIELD(int16_t, pl, 0x3238 + 2 * i) < 1 || !(FIELD(uint32_t, pl, 0x2850) >> 2 * i & 3) ||
            (*t != 900.0f && *t != 3600.0f && *t != 5400.0f && *t != 7200.0f))
            continue;                                   /* no blight set by this hit */
        logf("wystone: Element malus: blight %d lasts %d -> %d f", i, (int)*t, (int)(*t * ELEMENT_BLIGHT));
        *t *= ELEMENT_BLIGHT;
    }
    return 0;
}

/* a bonus of the stone type for the hunter of the last hunter hit, on a frenzied or Apex monster (as 4U's stones) */
static int hit_bonus(uint32_t type)
{
    return s_hit.hunter && frenzy_active(s_hit.target) && wystone_active(s_hit.hunter, type);
}

/* Breaker: 0x9d6f8 (monster r5, part, value, mode) at its float value s0, the part damage before the monster's rate
 * (C); s_hit.monster is this hit's only while it is a hunter's (wystone_hit_other) */
int wystone_part_c(uint32_t *regs)
{
    float *s0 = (float *)(void *)(regs - 16);
    if ((void *)regs[R5] != s_hit.monster || !hit_bonus(WYSTONE_BREAKER)) return 0;
    TLOG(4, "wystone: Breaker: part %u damage %d -> %d", regs[R1], (int)s0[0], (int)(s0[0] * BREAKER_PART));
    s0[0] *= BREAKER_PART;
    return 0;
}

static uint32_t scaled(uint32_t v, float k)
{
    return (uint32_t)(int32_t)((float)(int32_t)v * k);
}

/* Impact: stun 0x9db54 (monster, part, _, r3 = value) and exhaust 0x9dbcc (its add at 0x9dbe4: r3 = value) from the
 * two hunter handlers, by return address (melee 0x177d20 / 0x177da0, shot 0x174750 / 0x174770, C) */
int wystone_ko_c(uint32_t *regs)
{
    uint32_t from = regs[LR] - MAIN_BASE;
    if ((from == 0x177d20 || from == 0x174750) && (void *)regs[R0] == s_hit.target && hit_bonus(WYSTONE_IMPACT)) {
        TLOG(4, "wystone: Impact: stun %u -> %u", regs[R3], scaled(regs[R3], IMPACT_RATE));
        regs[R3] = scaled(regs[R3], IMPACT_RATE);
        if (regs[R3] > 0xff) regs[R3] = 0xff;           /* a u8 argument (S) */
    }
    return 0;
}

int wystone_exhaust_c(uint32_t *regs)
{
    uint32_t from = regs[LR] - MAIN_BASE;
    if ((from != 0x177da0 && from != 0x174770) || !hit_bonus(WYSTONE_IMPACT)) return 0;
    TLOG(4, "wystone: Impact: exhaust %u -> %u", regs[R3], scaled(regs[R3], IMPACT_RATE));
    regs[R3] = scaled(regs[R3], IMPACT_RATE);
    return 0;
}

/* Rider: the mount build-up 0x9dbf8 (monster, hit, r2 = value, hunter index) from the two hunter handlers (melee
 * 0x178000, shot 0x174888, C); the hunter's ride gauge 0x2f6778(player, r1 = points), after nothing: its Mounting
 * skills come inside (C) */
int wystone_mount_c(uint32_t *regs)
{
    uint32_t from = regs[LR] - MAIN_BASE;
    if ((from != 0x178000 && from != 0x174888) || (void *)regs[R0] != s_hit.target || !hit_bonus(WYSTONE_RIDER))
        return 0;
    TLOG(4, "wystone: Rider: mount %u -> %u", regs[R2], scaled(regs[R2], RIDER_RATE));
    regs[R2] = scaled(regs[R2], RIDER_RATE);
    return 0;
}

int wystone_ride_c(uint32_t *regs)
{
    if ((int32_t)regs[R1] <= 0 || !wystone_active((void *)regs[R0], WYSTONE_RIDER)) return 0;
    TLOG(4, "wystone: Rider: ride gauge %d -> %d", (int32_t)regs[R1], (int32_t)scaled(regs[R1], RIDER_RATE));
    regs[R1] = scaled(regs[R1], RIDER_RATE);
    return 0;
}

/* Evade x1.5 / Bulwark x0.5: a dodge's invulnerability, 0x2a6844 (player vt+0x514, every dodge kind) storing s0
 * (frames, from the player's parameters and Evasion) to the timer +0x2b40 at 0x2a69d0; r4 = the player (C). Other
 * invulnerability (Hunter Arts, class moves: 0x2a6760) is left alone */
int wystone_dodge_c(uint32_t *regs)
{
    float *s0 = (float *)(void *)(regs - 16);
    void *pl = (void *)regs[R4];
    float was = s0[0];
    if (wystone_active(pl, WYSTONE_EVADE)) s0[0] *= EVADE_IFRAMES;
    if (wystone_active(pl, WYSTONE_BULWARK)) s0[0] *= BULWARK_IFRAMES;
    if (s0[0] != was) TLOG(6, "wystone: dodge kind %u i-frames %d -> %d", regs[R5], (int)was, (int)s0[0]);
    return 0;
}

/* Evade: the plain roll (0x2cf8a4) pushes on as with Evade Distance (skill 166, its first test at 0x2cfa6c; r4 = the
 * player): MID_EXIT 0x2cfabc, the skill's branch (C) */
int wystone_roll_c(uint32_t *regs)
{
    if (!wystone_active((void *)regs[R4], WYSTONE_EVADE)) return 0;
    TLOG(4, "wystone: Evade: roll pushes on");
    return 1;
}

/* Bulwark: the hunter's damage action 0x2f22e8(player, angle, r2 / r3 = front / back motion, ..) one level lower:
 * knocked down (4..7) -> thrown, landing on the feet (0x19 / 0x24, GU's own step for a skill), that -> big flinch
 * (2 / 3), that -> small flinch (0 / 1) (S: GU's own reductions in 0x2f22e8); its hit path runs for the local hunter
 * only (0x2ee56c, C), the other callers are checked here */
static uint32_t reaction_down(uint32_t m)
{
    return m >= 4 && m <= 7 ? (m & 1 ? 0x24 : 0x19) : m == 0x19 ? 2 : m == 0x24 ? 3 : m == 2 || m == 3 ? m - 2 : m;
}

int wystone_react_c(uint32_t *regs)
{
    void *pl = (void *)regs[R0];
    if (pl != local_hunter() || !wystone_active(pl, WYSTONE_BULWARK)) return 0;
    TLOG(6, "wystone: Bulwark: reaction %x / %x -> %x / %x", regs[R2], regs[R3], reaction_down(regs[R2]),
         reaction_down(regs[R3]));
    regs[R2] = reaction_down(regs[R2]);
    regs[R3] = reaction_down(regs[R3]);
    return 0;
}

/* Bulwark: the guard's knockback level r8 (0 small, 1 medium, 2 large, from the guard strength and weapon class)
 * one lower, at 0x2f0828 before 0x2f0670 passes it to vt+0x58c; r4 = the player (C) */
HI_ENTRY(wystone_guard_lv)
{
    if (hi[2] == 0 || !wystone_active((void *)regs[R4], WYSTONE_BULWARK)) return 0;
    TLOG(4, "wystone: Bulwark: guard level %u -> %u", hi[2], hi[2] - 1);
    ((uint32_t *)hi)[2] = hi[2] - 1;
    return 0;
}

/* Rider malus, as Double Stun (skill 9): the hunter's stun action 0x2bcfd0 ends after a number of escape inputs
 * that has-skill(9) at 0x2bd1f4 doubles (cmp r2, r6, lsl r0: C); here r0 = that answer, r4 = the player */
int wystone_stun_c(uint32_t *regs)
{
    if ((void *)regs[R4] != local_hunter() || !wystone_active((void *)regs[R4], WYSTONE_RIDER)) return 0;
    TLOG(2, "wystone: Rider malus: stun escape as Double Stun (was %u)", regs[R0]);
    regs[R0] = 1;
    return 0;
}

#ifdef TEST_GUNNER_WATCH
/* test: Force's gunner malus has no site yet (coatings x2): each distinct caller of the pouch remove
 * 0x19b7fc(mgr, item, count, ..) once (the recoil getters 0x10767c / 0x10f28c are ldrb + bx lr: no hook fits) */
static int seen_from(uint32_t from)
{
    static uint32_t s_from[48];
    static unsigned s_n;
    for (unsigned i = 0; i < s_n; i++) if (s_from[i] == from) return 1;
    if (s_n < sizeof s_from / sizeof s_from[0]) s_from[s_n++] = from;
    return 0;
}

int wywatch_remove_c(uint32_t *regs)
{
    uint32_t from = regs[LR] - MAIN_BASE;
    if (!seen_from(from)) logf("wywatch: pouch remove item %u count %d from %x", regs[R1], (int32_t)regs[R2], from);
    return 0;
}

/* the item use 0x3015e0(_, item, count, ..), whose count the cheat "Inf Use Carry Item" patches (0x3015f8):
 * playtest 3 logged no coating or ammo removal with it on. Its first 80 calls */
int wywatch_use_c(uint32_t *regs)
{
    static unsigned s_n;
    if (s_n++ < 80)
        logf("wywatch: item use item %u count %d from %x", regs[R1], (int32_t)regs[R2], regs[LR] - MAIN_BASE);
    return 0;
}
#endif

/* Status malus: the hunter's ailment apply 0x2f38f8(player) at its entry, local only (its one caller, the hit
 * reaction, C): the hit's requests for poison (s16 +0x321e / +0x3220 / +0x3222: ticks), paralysis (+0x3224) and
 * sleep (+0x3228) x1.5 before they apply (S for which ailment each is: their negate skills); build-ups are left */
int wystone_ailment_c(uint32_t *regs)
{
    static const uint16_t s_req[] = { 0x321e, 0x3220, 0x3222, 0x3224, 0x3228 };
    uint8_t *pl = (uint8_t *)regs[R0];
    if (!wystone_active(pl, WYSTONE_STATUS)) return 0;
    for (unsigned i = 0; i < sizeof s_req / sizeof s_req[0]; i++) {
        int16_t *r = &FIELD(int16_t, pl, s_req[i]);
        float v = (float)*r * STATUS_AILMENT;
        if (*r <= 0) continue;
        logf("wystone: Status malus: ailment %x %d -> %d", s_req[i], *r, (int)(v > 32767.0f ? 32767.0f : v));
        *r = (int16_t)(v > 32767.0f ? 32767.0f : v);
    }
    return 0;
}

/* Focus: the Hunter Arts gauge fills x1.5 (0x2a2720(player, points) adds to all three slots, local only, C) */
int wystone_arts_c(uint32_t *regs)
{
    if (!wystone_active((void *)regs[R0], WYSTONE_FOCUS)) return 0;
    TLOG(4, "wystone: Focus: arts gauge %d -> %d", (int32_t)regs[R1], (int32_t)scaled(regs[R1], FOCUS_ARTS));
    regs[R1] = scaled(regs[R1], FOCUS_ARTS);
    return 0;
}

/* every stamina change 0x2a3e50(player, per-frame flag, s0 = delta), local only (C), told apart by its return
 * address: the recovery (0x29de60), the dash (0x2a6224) and the action costs after the Constitution skills
 * (0x2a5e20, which also carries gains: the roll's own caller was not found, so every action cost, S) */
int wystone_stamina_c(uint32_t *regs)
{
    float *s0 = (float *)(void *)(regs - 16);
    uint32_t from = regs[LR] - MAIN_BASE;
    void *pl = (void *)regs[R0];
    if (from == 0x29de64 && s0[0] > 0 && wystone_active(pl, WYSTONE_FOCUS)) {
        TLOG(2, "wystone: Focus malus: stamina recovery %d%% -> %d%%", (int)(s0[0] * 100),
             (int)(s0[0] * FOCUS_REGEN * 100));
        s0[0] *= FOCUS_REGEN;
    } else if ((from == 0x2a6228 || from == 0x2a5e24) && s0[0] < 0 && wystone_active(pl, WYSTONE_IMPACT)) {
        TLOG(4, "wystone: Impact malus: stamina cost %d%% from %x", (int)(s0[0] * 100), from);
        s0[0] *= IMPACT_COST;
    }
    return 0;
}

/* Bulwark: the guard's stamina cost 0x2a5ebc(player, r1, s0 = cost) before its Guard skills, local only (C) */
int wystone_guard_c(uint32_t *regs)
{
    float *s0 = (float *)(void *)(regs - 16);
    if (!wystone_active((void *)regs[R0], WYSTONE_BULWARK)) return 0;
    TLOG(4, "wystone: Bulwark: guard stamina %d%% -> %d%%", (int)(s0[0] * 100), (int)(s0[0] * BULWARK_GUARD * 100));
    s0[0] *= BULWARK_GUARD;
    return 0;
}

int wystone_heal_c(uint32_t *regs)
{
    uint32_t from = regs[LR] - MAIN_BASE;
    int32_t v = (int32_t)regs[R1];
    if (from < 0x2fafc4 || from >= 0x2fd2c4 || !wystone_active((void *)regs[R0], WYSTONE_BRACE)) return 0;
#ifdef TEST_FRENZY
    logf("wystone: Brace malus: item heal %d -> %d", v, (int32_t)((float)v * BRACE_HEAL));
#endif
    regs[R1] = (uint32_t)(int32_t)((float)v * BRACE_HEAL);
    return 0;
}

/* ---- the item bar (header: "The item bar") ---- */
#define BAR_IDX     50          /* our virtual indices 50 / 51: GU's slot indices end at 49 (0x19b670) */
#define GU_LAST_IDX 49
#define GU_BEFORE   39          /* the stones sit after this index's place in GU's order ... */
#define GU_AFTER    40          /* ... and before this one's (the quest's start entry, 0x29aac8) */
#define COLOURS     0x1899458u  /* the item colour table object (0x54ea1c's GOT 0x1838bd8) */
#define ITEM_MGR    0x18583a8u  /* the item data 0x194228 reads (0x54e9f8's GOT 0x1838bd0) */
#define NO_SPRITE   0x163e3d4u  /* an entry's sprite kind equal to this word is none (0x54eb44) */
#define GLOW        0x00d2ffu   /* 4U's glow (255, 210, 0) as GU's colour bytes R, G, B; byte 3 alpha (0x560d68, S) */
#define DIM         (200.0f / 255.0f)   /* 4U's black overlay, alpha 200 (0xb9f0b4, 0xb9f2d0) */
#define WHITE       0xffffffu   /* 4U's ready flash colour (0xb9ed80: alpha << 24 | 0xffffff) */
#define FLASH       25.0f       /* its length in 4U's units (0xb9f418): alpha 20 a unit up to 12.5, then back down */
#define WIN_ENTRY   0x84        /* cUIOFormItemWindow: its entries, 0x20 apart (vt19 0x562ed4..0x562f30) */
#define SPR_POSY    0x84        /* cGUIObjTexture: PosY; GU marks a move with +0x54 |= 0x20000 (0x545cb0) */
#define SPR_FLAGS   0x54
#define SPR_MOVED   0x20000u
#define SPR_SIZE    0xb4        /* Size x, y (getter 0xa4dc3c; set through spr_size, which redraws it) */
#define SPR_RECT    0x10c       /* mTextureRect x0, y0, x1, y1 (getter 0xa4fb4c) */
#define SPR_COLOUR  0xa4        /* VertexColor of the first of its 4 vertices (0xa4e0b8; 0x54700c sets all 4 alike) */
#define SPR_CP      0xa0        /* ControlPoint, bits 0..3: x in 0..1 (0 left, 1 middle, 2 right), y in 2..3 (0 top, 4
                                   middle, 8 bottom; the vertex build 0xa4e7b4, C; top / bottom as MT's enum, S) */
#define CP_TOP      0u
#define CP_BOTTOM   8u

typedef uint32_t (*bar_next_t)(void *mgr, uint32_t index, uint32_t back);
typedef uint32_t (*colour_t)(void *table, uint32_t colour, uint32_t a);
typedef void (*ui_colour_t)(void *panel, uint32_t a, uint32_t b, uint32_t colour);
typedef void (*ui_rect_t)(void *panel, uint32_t a, uint32_t b, const float *rect);
typedef void (*ui_show_t)(void *panel, uint32_t a, uint32_t b, uint32_t on);
typedef const uint8_t *(*item_record_t)(void *mgr, uint32_t id);
typedef void (*spr_size_t)(void *spr, const float *size);
typedef void (*spr_cp_t)(void *spr, uint32_t cp);
#define bar_next    FN(bar_next_t, 0x19bfcc)
#define spr_size    FN(spr_size_t, 0xa4fbf4)     /* cGUIObjTexture vt28: the Size property's setter (vt +0x70) */
#define spr_cp      FN(spr_cp_t, 0xa4a9f4)       /* the ControlPoint setter (bits 0..3, then the vertices' rebuild) */
#define colour_of   FN(colour_t, 0x560d3c)       /* 0x54ea5c */
#define ui_colour   FN(ui_colour_t, 0x56e6fc)    /* 0x54ea70 */
#define ui_rect     FN(ui_rect_t, 0x56eec8)      /* 0x54ea38 */
#define ui_show     FN(ui_show_t, 0x56e530)      /* 0x54ebd4 */
#define item_record FN(item_record_t, 0x194228)  /* 0x54ea00 */

static struct { uint16_t item; int16_t count; } s_bar[2];
static int s_nest;              /* wyb_next calling GU's own step */

/* the local hunter's stone of slot k as a bar slot ({0, 0}: none) */
static void *bar_slot(int k)
{
    struct hunter *h = local();
    int t = h ? h->type[k] : 0;
    s_bar[k].item = (uint16_t)(t ? wystone_item(t) : 0);
    s_bar[k].count = t ? 1 : 0;
    return &s_bar[k];
}

/* 0x287fec (pl, index, mode) at its entry: our indices -> our slot for the local hunter (GU's: 0 for another) */
int wyb_slot_c(uint32_t *regs)
{
    uint32_t k = regs[R1] - BAR_IDX;
    if (k > 1) return 0;
    regs[R0] = (void *)regs[R0] == local_hunter() ? (uint32_t)(uintptr_t)bar_slot((int)k) : 0;
    return 1;
}

/* the bar readers' 0x19b670(mgr, index, mode) calls: our indices -> our slot (never null: vt39 reads it unchecked);
 * nonzero = MID_EXIT past the call with r0 = the slot */
static int bar_call(uint32_t *regs)
{
    uint32_t k = regs[R1] - BAR_IDX;
    if (k > 1) return 0;
    regs[R0] = (uint32_t)(uintptr_t)bar_slot((int)k);
    return 1;
}
int wyb_sel_c(uint32_t *regs) { return bar_call(regs); }    /* 0x650f04 -> 0x650f08 */
int wyb_hud_c(uint32_t *regs) { return bar_call(regs); }    /* 0x60f34c -> 0x60f350 */
int wyb_form_c(uint32_t *regs) { return bar_call(regs); }   /* 0x563290 -> 0x563294 */
int wyb_near_c(uint32_t *regs) { return bar_call(regs); }   /* 0x650fac -> 0x650fb0 */
int wyb_form_near_c(uint32_t *regs) { return bar_call(regs); }   /* 0x563350 -> 0x563354 */

static uint32_t gu_step(void *mgr, uint32_t index, uint32_t back)
{
    s_nest = 1;
    uint32_t r = bar_next(mgr, index, back) & 0xffff;
    s_nest = 0;
    return r;
}

static int gu_has(const uint8_t *mgr, uint32_t i)
{
    return i <= GU_LAST_IDX && FIELD(int16_t, mgr, 28 + 4 * i) >= 1 && FIELD(uint16_t, mgr, 26 + 4 * i);
}

/* place in GU's forward order (0x19bfcc): 0..23, 32..39, 40..49, 24..31 -> 0..49 */
static uint32_t gu_pos(uint32_t i)
{
    return i < 24 ? i : i < 32 ? i + 18 : i - 8;
}

/* forward distance in GU's cycle from place p to place q (a full cycle for q == p) */
static uint32_t dist(uint32_t p, uint32_t q)
{
    return q > p ? q - p : q + 50 - p;
}

/* 0x19bfcc (mgr, index, back): GU's step with the stones between GU's entries before 40 and 40 (header) */
int wyb_next_c(uint32_t *regs)
{
    uint8_t *mgr = (uint8_t *)regs[R0];
    uint32_t idx = regs[R1] & 0xffff, back = regs[R2] != 0, v[2], n = 0, r, g, p, ps = gu_pos(GU_BEFORE);
    int j = -1;
    struct hunter *h;
    if (s_nest || !(h = local())) return 0;
    for (int k = 0; k < 2; k++) if (h->type[k]) v[n++] = BAR_IDX + k;
    if (!n) return 0;
    for (uint32_t i = 0; i < n; i++) if (v[i] == idx) j = (int)i;
    if (j >= 0) {                                       /* on a stone: the next stone, else GU's entry beyond */
        if (!back && (uint32_t)j + 1 < n) r = v[j + 1];
        else if (back && j > 0) r = v[j - 1];
        else {
            g = gu_step(mgr, back ? GU_AFTER : GU_BEFORE, back);
            r = gu_has(mgr, g) ? g : v[back ? n - 1 : 0];
        }
    } else if (idx > GU_LAST_IDX) {
        r = v[0];
    } else {                                            /* on GU's entry: the stones when they come first */
        g = gu_step(mgr, idx, back), p = gu_pos(idx);
        if (!gu_has(mgr, g)) r = v[back ? n - 1 : 0];
        else if (!back) r = dist(p, ps) < dist(p, gu_pos(g)) || (ps == p) ? v[0] : g;
        else r = dist(ps, p) <= dist(gu_pos(g), p) && ps != p ? v[n - 1] : g;
    }
    regs[R0] = r;
    return 1;
}

/* 4U's Wystone icons in our item atlas (tools/ui_icons.py ITEM_SPOTS, 256 x 512 units): Brace, Element, Force, Drive
 * (4U icons 104..107) at kind 0 (16 units) and kind 1 (24 units) of GU's rect 0x560918 */
static const uint16_t s_icon_at[2][4][2] = {
    { {96, 144}, {112, 144}, {128, 144}, {144, 144} },
    { {96, 448}, {120, 448}, {144, 448}, {168, 448} },
};
/* each stone's shape among those four (the rework's stones reuse them; the item colour tells them apart) */
static const uint8_t s_shape[WYSTONE_TYPES + 1] = {
    [WYSTONE_BRACE] = 0, [WYSTONE_ELEMENT] = 1, [WYSTONE_FORCE] = 2, [WYSTONE_DRIVE] = 3, [WYSTONE_FOCUS] = 3,
    [WYSTONE_SIPHON] = 2, [WYSTONE_BREAKER] = 2, [WYSTONE_EVADE] = 0, [WYSTONE_BULWARK] = 0, [WYSTONE_WARD] = 0,
    [WYSTONE_STATUS] = 1, [WYSTONE_IMPACT] = 2, [WYSTONE_RALLY] = 0, [WYSTONE_RIDER] = 3, [WYSTONE_OVERDRIVE] = 2,
};

/* the bar's work once per HUD frame: every hunter's timers (tick: SE 431); every second at each hunter with an active
 * stone 4U's pulse 0xb37294(pl, 1) (0xb362ac) */
static void bar_frame(void)
{
    float now = quest_time();
    if (now < 0) return;                                /* no quest clock: no stone runs, no hunter to set up */
    local();
    for (int i = 0; i < HUNTERS; i++) {
        struct hunter *h = &s_h[i];
        if (!h->pl) continue;
        tick(h, now);
        if ((h->st[0] == ACTIVE || h->st[1] == ACTIVE) && now >= h->aura) {
            stone_fx(h->pl, 1);
            h->aura = now + AURA_SEC;
        }
    }
}

/* colour word c with its bytes R, G, B mixed towards g's by t, then scaled by k (byte 3 kept) */
static uint32_t tint(uint32_t c, uint32_t g, float t, float k)
{
    uint32_t out = c & 0xff000000u;
    for (int s = 0; s < 24; s += 8) {
        float a = (float)(c >> s & 0xff), b = (float)(g >> s & 0xff);
        out |= (uint32_t)((a + (b - a) * t) * k) << s;
    }
    return out;
}

/* window sprite i (s_gu) shows fraction h of cell r: its top part (top) or its bottom part, anchored at the whole
 * icon's top / bottom edge (GU's sprites are centred, ControlPoint 5), so only its size and rect follow the timer and
 * it moves only when the state changes (playtest 4: re-centring it every frame flickered); PosY grows downwards as
 * menu_left's rows (S) */
static void part(uint8_t *win, uint32_t a, uint32_t obj, uint8_t *spr, int i, const float *r, int top, float h,
                 uint32_t colour)
{
    float size[2], q[4] = { r[0], r[1], r[2], r[3] }, y;
    if (s_gu[i].spr != spr) {
        s_gu[i].spr = spr;
        for (int j = 0; j < 4; j++) s_gu[i].rect[j] = FIELD(float, spr, SPR_RECT + 4 * j);
        s_gu[i].size[0] = FIELD(float, spr, SPR_SIZE), s_gu[i].size[1] = FIELD(float, spr, SPR_SIZE + 4);
        s_gu[i].y = FIELD(float, spr, SPR_POSY), s_gu[i].colour = FIELD(uint32_t, spr, SPR_COLOUR);
        s_gu[i].cp = (uint8_t)(FIELD(uint32_t, spr, SPR_CP) & 0xf);
    }
    size[0] = s_gu[i].size[0], size[1] = s_gu[i].size[1] * h;
    y = s_gu[i].y + (top ? -0.5f : 0.5f) * s_gu[i].size[1];
    if (top) q[3] = r[1] + (r[3] - r[1]) * h;
    else q[1] = r[3] - (r[3] - r[1]) * h;
    spr_cp(spr, (s_gu[i].cp & 3u) | (top ? CP_TOP : CP_BOTTOM));
    if (FIELD(float, spr, SPR_POSY) != y) FIELD(float, spr, SPR_POSY) = y, FIELD(uint32_t, spr, SPR_FLAGS) |= SPR_MOVED;
    spr_size(spr, size);
    ui_rect(win, a, obj, q);
    ui_colour(win, a, obj, colour);
    ui_show(win, a, obj, h > 0.0f);
}

/* window sprite i back to GU's values once its entry shows another item (GU sets the icon's rect and colour itself
 * every frame, never the second sprite's); a sprite of a former HUD is only forgotten */
static void restore(uint8_t *win, uint32_t a, uint32_t obj, uint8_t *spr, int i)
{
    if (!s_gu[i].spr) return;
    if (s_gu[i].spr == spr) {
        icons_item_own(spr, 0);
        spr_cp(spr, s_gu[i].cp);
        spr_size(spr, s_gu[i].size);
        FIELD(float, spr, SPR_POSY) = s_gu[i].y, FIELD(uint32_t, spr, SPR_FLAGS) |= SPR_MOVED;
        if (i & 1) ui_rect(win, a, obj, s_gu[i].rect), ui_colour(win, a, obj, s_gu[i].colour);
    }
    s_gu[i].spr = 0;
}

/* 0x562f34 in cUIOFormItemWindow vt19 0x562e2c, after its 0x54e96c calls of its 6 entries (r4 the window): the bar's
 * frame, then each entry's stone in its state as 4U's bar icon 0xb9ed80 draws it (header) */
int wyb_window_c(uint32_t *regs)
{
    static const char *const s_name[3] = { "ready", "active", "recharging" };
    uint8_t *win = (uint8_t *)regs[R4];
    float now = quest_time();
    bar_frame();
    for (int k = 0; k < WIN_ENTRIES; k++) {
        const uint8_t *ent = win + WIN_ENTRY + 0x20 * k;
        uint32_t item = FIELD(uint32_t, ent, 4) & 0xffff, a = FIELD(uint32_t, ent, 8), kind = FIELD(uint32_t, ent, 0xc);
        uint32_t obj[2] = { FIELD(uint32_t, ent, 0x10), FIELD(uint32_t, ent, 0x14) };
        uint32_t cross = FIELD(uint32_t, ent, 0x18);
        uint8_t *spr[2] = { icons_sprite((uint32_t)(uintptr_t)win, a, obj[0]),
                            icons_sprite((uint32_t)(uintptr_t)win, a, obj[1]) };
        int t = wystone_of(item), j = 0, st = 0, own;
        if (!t || !spr[0] || !spr[1]) {
            for (int i = 0; i < 2; i++) restore(win, a, obj[i], spr[i], 2 * k + i);
            continue;
        }
        struct hunter *h = local();
        const uint8_t *rec = item_record(*(void **)MAIN(ITEM_MGR), item);
        uint32_t base = rec ? colour_of(*(void **)MAIN(COLOURS), rec[0x19], 1) : 0xffffffffu;
        uint32_t dim = tint(base, 0, 0.0f, 1.0f - DIM);
        float r[4], run = s_stone[t].active, rech = s_stone[t].recharge, f = 1.0f, left = 0, top;
        for (int s = 0; h && s < 2; s++) if (h->type[s] == t) j = s, st = h->st[s], left = h->left[s];
        own = kind <= 1 && icons_item_own(spr[0], 1);
        icons_item_own(spr[1], own);
        if (own) {                                      /* our cell, in 2x units as 0x560918 writes GU's */
            const uint16_t *at = s_icon_at[kind][s_shape[t]];
            float c = kind ? 24.0f : 16.0f;
            r[0] = 2.0f * at[0], r[1] = 2.0f * at[1], r[2] = 2.0f * (at[0] + c), r[3] = 2.0f * (at[1] + c);
        } else {                                        /* no atlas: the Whetstone cell 0x54e96c set this frame */
            for (int i = 0; i < 4; i++) r[i] = FIELD(float, spr[0], SPR_RECT + 4 * i);
        }
        if (st == ACTIVE) f = left / run;
        else if (st == RECHARGING) f = left / rech;
        if (f > 1.0f) f = 1.0f;                         /* knockouts can push the active time past its length */
        top = (2.0f + 22.0f * f) / 24.0f;               /* 4U keeps a 2-texel edge of the 24 (0xb9f264, 0xb9f268) */
        if (st == 1) {                                  /* the glow pulses on the active timer left, in 4U's units */
            float glow = (80.0f + 50.0f * (1.0f + cosf_gu(left * FPS_4U / 20.0f))) / 255.0f;
            part(win, a, obj[0], spr[0], 2 * k, r, 1, top, tint(base, GLOW, glow, 1.0f));
            part(win, a, obj[1], spr[1], 2 * k + 1, r, 0, 1.0f - top, dim);
        } else if (st == 2) {
            part(win, a, obj[0], spr[0], 2 * k, r, 0, 1.0f - top, base);
            part(win, a, obj[1], spr[1], 2 * k + 1, r, 1, top, dim);
        } else {                                        /* 4U's white flash right after the recharge, then plain */
            float e = h && h->ready_at[j] >= 0 ? (now - h->ready_at[j]) * FPS_4U : FLASH;
            float w = e >= FLASH ? 0.0f : e < FLASH / 2 ? 20.0f * e : 480.0f - 20.0f * e;
            part(win, a, obj[0], spr[0], 2 * k, r, 1, 1.0f, tint(base, WHITE, w > 0.0f ? w / 255.0f : 0.0f, 1.0f));
        }
        if (cross != *(uint32_t *)MAIN(NO_SPRITE)) ui_show(win, a, cross, st == 2);
        if (h && s_seen[j] != st + 1) {
            s_seen[j] = (uint8_t)(st + 1);
            logf("wystone: item window entry %u: stone %u %s, %d%% left", k, t, s_name[st], (int)(f * 100.0f));
        }
    }
    return 0;
}
