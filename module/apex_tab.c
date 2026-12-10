/* apex_tab.c: the Hub counter's Frenzy row, a non-4U addition (notes/apex-deviants.md "Counter category"). C = read
 * in code / data, S = strong, G = guess. GU = MHGU 1.4 main offsets.
 *
 * GU's category menu (C): the builder 0x783074 fills 5 slots (enabled +0x11a8, kind +0x11ad: 0 Low Rank, 1 High
 * Rank, 2 G Rank, 3 Special Permit, 4 the village submenu, 5 Hunt of the Day, 6 empty) and sets the cursor
 * (+0x134c) to its row count. The input 0x7838c0, the confirm 0x781ffc and the draw 0x616164 read both arrays by the
 * cursor row; the arrays touch (kind follows enabled, the confirmed row +0x11b2 follows kind), so a sixth row has no
 * room in them. Ours: rows of our own (s_slot: row -> GU's slot), the Frenzy row before Special Permit (after G Rank,
 * or High Rank before G), a cursor of one more row; while they are on, the input and the draw are ours (GU's
 * code per row, the Frenzy row with Special Permit's flow, the red sequence and our label), and the confirm
 * hands GU the row's slot. Confirming the Frenzy row turns Apex mode on (quest.c apex_dev_mode: GU's Special Permit
 * screens then list the Apex quests); the menu's draw turns it off, so do the accept and GU's release or rebuild
 * of the boards (quest.c).
 *
 * The rows are counter.gui's tabs Anm_list_v00..v07 (elements 8..13, 14, 24), 50 px apart, which the quest list
 * fills up to 8 (C): the sixth row is Anm_list_v05 (13), no window to grow. Rows only with the package's quests
 * installed and GU's counter.gui (63 instances; HD UI 2.4.5 ships it unchanged): another layout keeps GU's menu. */
#include <stdint.h>
#include "util.h"
#include "game.h"
#include "port.h"
#include "apex_dev.h"
#include "wystone_ui.h"

enum { R0, R1, R2, R3, R4, R5, R12, LR };

#define GU_EN        0x11a8      /* menu: enabled[5] */
#define GU_KIND      0x11ad      /* menu: kind[5] */
#define CURSOR       0x134c      /* menu: the category cursor; its row = +0x135a x +0x135c + +0x1359 */
#define ALERT        0x2440      /* menu: a notice 0x7838c0 plays once (0x65dd68(0, 107, 0)) */
#define KIND_PERMIT  3
#define KIND_NONE    6
#define ROWS_MAX     6
#define ROW0_ELEM    8           /* Anm_list_v00; GU's rows 8..12 (0x163525c), the sixth 13 (Anm_list_v05) */
#define COUNTER_INSTS 63         /* counter.gui's instances */
#define GUI_INST_N   0x298       /* cGUI: its instance count (0x5460ec) */
#define SEQ_RED      0xf4243     /* counter.gui's own "Red", in list_L's tab colours, used by no GU category row
                                    (C: 0x1635270); its "Purple" is the Events tab's (the maintainer, 2026-12-10) */
#define SEQ_LOCKED   0xf426e     /* GU's not-enabled row */
#define SEQ_KIND     0x1635270   /* u32 per kind: the row's sequence */
#define TEXT_SLOT    0x1635288   /* 2 B per kind: the label's text slot, a part hidden */
#define TEXT_SRC     0x1635294   /* 2 B per kind: 0 / 1 = message getter 0x55bc4c / 0x55bc7c, its table */
#define TEXT_ID      0x16352a0   /* u32 per kind: the message */
#define HELP_MSG     0x1650a14   /* u16 per kind x (enabled, not): the help line's message (0x783920) */
#define PAD          0x188c670u  /* +0x6bfc pressed, +0x6c34 repeated */
#define BTN_OK       0x2000
#define BTN_BACK     0x4000
#define FLAGS        0x18979f0u  /* 0x508924's object (GOT 0x1838fc0) */
#define MSG_MGR      0x1899220u  /* the message getters' object (GOT 0x1838bd4) */
#define BOARDS       0x188ae38u  /* the quest boards (GOT 0x1838d74) */

typedef void *(*ui_obj_t)(void *unit, uint32_t index);
typedef uint32_t (*seq_now_t)(void *gui);
typedef void (*panel_seq_t)(void *panel, uint32_t seq);
typedef void (*elem_on_t)(void *panel, uint32_t elem, uint32_t on);
typedef void (*elem_seq_t)(void *panel, uint32_t elem, uint32_t seq);
typedef void (*part_on_t)(void *panel, uint32_t elem, uint32_t part, uint32_t on);
typedef void (*label_t)(void *panel, uint32_t elem, uint32_t slot, const char *text);
typedef const char *(*msg_t)(void *mgr, uint32_t table, uint32_t id);
typedef void (*gui_setf_t)(void *gui, uint32_t elem, float v);
typedef uint32_t (*board_head_t)(void *boards);
typedef void (*board_title_t)(void *panel, uint32_t v);
typedef void (*help_msg_t)(uint32_t obj, uint32_t a, uint32_t b, uint32_t msg, uint32_t c, uint32_t d);
typedef void (*notice_t)(uint32_t a, uint32_t b, uint32_t c);
typedef void (*se_t)(uint32_t z, uint32_t se);
typedef uint32_t (*cursor_move_t)(void *cursor, uint32_t buttons);
typedef uint32_t (*flag_t)(void *obj, uint32_t a);
#define ui_obj      FN(ui_obj_t, 0x65cb3c)
#define seq_now     FN(seq_now_t, 0x546f28)
#define panel_seq   FN(panel_seq_t, 0x56e61c)
#define elem_on     FN(elem_on_t, 0x56e528)
#define elem_seq    FN(elem_seq_t, 0x56e538)
#define part_on     FN(part_on_t, 0x56e530)
#define label       FN(label_t, 0x56ea08)
#define gui_set_x   FN(gui_setf_t, 0x545a40)
#define play_se     FN(se_t, 0x54f260)
#define cursor_move FN(cursor_move_t, 0x54ee98)

/* our texts (wystone_ui.c's language order): the label, the help line while open / locked. 4U's Apex word, GU's
 * Deviant words (exotiques, Devianz, devianti, mutados, 別名) */
static const struct { const char *tab, *open, *locked; } s_text[7] = {
    { "Apex Deviants", "Hunt Deviants in the Apex state.", "Opens once you clear a Deviant's G2 quest." },
    { "Exotiques Apex", "Chassez des monstres exotiques en état Apex.", "S'ouvre après une quête G2 d'un monstre exotique." },
    { "Apex-Devianz", "Jage Devianz-Monster im Apex-Zustand.", "Öffnet sich nach einer G2-Quest eines Devianz-Monsters." },
    { "Devianti Apex", "Caccia mostri devianti nello stato Apex.", "Si apre dopo una missione G2 di un mostro deviante." },
    { "Mutados Apex", "Caza monstruos mutados en estado Apex.", "Se abre tras una misión G2 de un monstruo mutado." },
    { "極限別名", "狩獵極限個體狀態的別名怪物。", "完成別名怪物的G2任務後開放。" },
    { "极限别名", "狩猎极限个体状态的别名怪物。", "完成别名怪物的G2任务后开放。" },
};

static uint8_t *s_menu;          /* the menu our rows belong to, 0 = GU's menu as shipped */
static uint8_t s_n;              /* rows */
static uint8_t s_frenzy;         /* the Frenzy row */
static uint8_t s_open;           /* it is enabled */
static uint8_t s_slot[ROWS_MAX]; /* row -> GU's slot (the Frenzy row: Special Permit's) */

static int rows_on(const uint8_t *menu) { return s_menu && menu == s_menu; }

static uint32_t cursor_row(const uint8_t *menu)
{
    return menu[CURSOR + 0xe] * FIELD(uint16_t, menu, CURSOR + 0x10) + menu[CURSOR + 0xd];
}

static uint32_t row_kind(const uint8_t *menu, uint32_t row)
{
    return row == s_frenzy ? KIND_PERMIT : menu[GU_KIND + s_slot[row]];
}

static uint32_t row_open(const uint8_t *menu, uint32_t row)
{
    return row == s_frenzy ? s_open : menu[GU_EN + s_slot[row]];
}

/* the help line of a row (0x7838c0: GU's message by kind and enabled) */
static void row_help(const uint8_t *menu, uint32_t row)
{
    uint32_t kind = row_kind(menu, row), open = row_open(menu, row);
    if (row == s_frenzy) wui_help(open ? s_text[wui_lang()].open : s_text[wui_lang()].locked);
    else if (kind <= 5)
        FN(help_msg_t, 0x65e5bc)(4, 1, 1, *(const uint16_t *)MAIN(HELP_MSG + 4 * kind + 2 * !open), 0, 0);
}

/* 0x78381c, the builder's cursor setup (r0 = the cursor, r1 = GU's row count): our rows */
int apex_tab_rows_c(uint32_t *regs)
{
    static int s_logged;
    uint8_t *menu = (uint8_t *)(uintptr_t)(regs[R0] - CURSOR), *panel;
    uint32_t n = regs[R1], p, k;
    void *gui;
    s_menu = 0;
    for (p = 0; p < n && menu[GU_KIND + p] != KIND_PERMIT; p++) ;
    if (p == n || n >= ROWS_MAX || !port_tour_present(port_tour_of(APEX_DEV_BASE + 40112))) return 0;
    panel = ui_obj(menu, 2);
    gui = panel ? FIELD(void *, panel, 0x24) : 0;
    /* no GUI yet: the draw (the same panel) finds it, as GU's own does */
    if (gui && FIELD(uint32_t, gui, GUI_INST_N) != COUNTER_INSTS) {
        if (!s_logged) logf("apex-dev: counter.gui has %u instances, not GU's %u: no Frenzy tab",
                            FIELD(uint32_t, gui, GUI_INST_N), COUNTER_INSTS);
        s_logged = 1;
        return 0;
    }
    for (k = 0; k <= n; k++) s_slot[k] = (uint8_t)(k <= p ? k : k - 1);
    s_frenzy = (uint8_t)p;
    s_n = (uint8_t)(n + 1);
    s_open = (uint8_t)apex_dev_listed();
    s_menu = menu;
    regs[R1] = n + 1;
    return 0;
}

/* 0x7838c0(menu, sub) -> 0 stay, 1 confirmed, 2 back: GU's, by our rows (sub +1 its state: 0 entering) */
int apex_tab_input_c(uint32_t *regs)
{
    uint8_t *menu = (uint8_t *)(uintptr_t)regs[R0], *sub = (uint8_t *)(uintptr_t)regs[R1], *pad;
    uint32_t pressed, row, kind;
    if (!rows_on(menu)) return 0;
    regs[R0] = 0;
    if (sub[1] == 0) {
        row_help(menu, cursor_row(menu));
        sub[1] = 1;
        return 1;
    }
    if (sub[1] != 1) {
        regs[R0] = 2;
        return 1;
    }
    pad = *(uint8_t **)MAIN(PAD);
    pressed = FIELD(uint32_t, pad, 0x6bfc);
    if (menu[ALERT]) {
        FN(notice_t, 0x65dd68)(0, 107, 0);
        menu[ALERT] = 0;
    }
    if (pressed & BTN_OK) {
        row = cursor_row(menu);
        if (!row_open(menu, row)) {
            play_se(0, 3);
            return 1;
        }
        kind = row_kind(menu, row);
        void *flags = *(void **)MAIN(FLAGS);
        if (kind == 0) sub[0x59] = (uint8_t)FN(flag_t, 0x508924)(flags, 2);
        else if (kind == 1) sub[0x59] = FN(flag_t, 0x508924)(flags, 2) ? 3 : 2;
        else if (kind == 2) sub[0x59] = 4;
        else if (kind == 3) sub[7] = 17;
        else if (kind == 4) sub[7] = 14;
        else if (kind == 5) sub[7] = 19;
        play_se(1, 154);
        regs[R0] = 1;
        return 1;
    }
    if (pressed & BTN_BACK) {
        play_se(0, 2);
        regs[R0] = 2;
        return 1;
    }
    if (cursor_move(menu + CURSOR, FIELD(uint32_t, pad, 0x6c34) | pressed)) row_help(menu, cursor_row(menu));
    return 1;
}

/* the Frenzy look of GU's Special Permit screens (below): from the Frenzy row's confirm to the category menu's next
 * draw. Apex mode itself ends earlier, at the quest's accept (quest.c), and the screens draw on until they close:
 * tied to it, the header turned yellow for those frames (playtest 2026-12-09) */
static int s_look;

/* 0x782018 in the confirm (r0 = the cursor row, r4 = the menu): GU's slot for the row; the Frenzy row is Special
 * Permit's in Apex mode */
int apex_tab_pick_c(uint32_t *regs)
{
    uint8_t *menu = (uint8_t *)(uintptr_t)regs[R4];
    uint32_t row = regs[R0] & 0xff;
    if (!rows_on(menu) || row >= s_n) return 0;
    if (row == s_frenzy) apex_dev_mode(1), s_look = 1;
    regs[R0] = s_slot[row];
    return 0;
}

/* 0x616164(panel, cursor row, enabled, kind): the category menu's draw, every frame. Apex mode ends here; with our
 * rows GU's draw per row (its colour, parts, label, the cursor's row 32 px to the left) */
int apex_tab_draw_c(uint32_t *regs)
{
    static const uint8_t s_hide[] = { 0x1a, 0x23, 13, 14, 0x18 };
    uint8_t *panel = (uint8_t *)(uintptr_t)regs[R0], *menu = (uint8_t *)(uintptr_t)(regs[R2] - GU_EN);
    uint32_t cursor = regs[R1];
    void *gui, *msg;
    apex_dev_mode(0);
    s_look = 0;
    if (!rows_on(menu)) return 0;
    gui = FIELD(void *, panel, 0x24);
    msg = *(void **)MAIN(MSG_MGR);
    if (seq_now(gui) != 4) panel_seq(panel, 4);
    elem_on(panel, 0, 1);
    for (uint32_t k = 0; k < sizeof s_hide; k++) elem_on(panel, s_hide[k], 0);
    FN(board_title_t, 0x616484)(panel, FN(board_head_t, 0x3bb9bc)(*(void **)MAIN(BOARDS)));
    for (uint32_t row = 0; row < s_n; row++) {
        uint32_t elem = ROW0_ELEM + row, kind = row_kind(menu, row), fr = row == s_frenzy;
        const uint8_t *slot = (const uint8_t *)MAIN(TEXT_SLOT + 2 * kind);
        const uint8_t *src = (const uint8_t *)MAIN(TEXT_SRC + 2 * kind);
        const char *text = 0;
        if (kind == KIND_NONE) {
            elem_on(panel, elem, 0);
            continue;
        }
        elem_seq(panel, elem, !row_open(menu, row) ? SEQ_LOCKED
                              : fr ? SEQ_RED : *(const uint32_t *)MAIN(SEQ_KIND + 4 * kind));
        elem_on(panel, elem, 1);
        part_on(panel, elem, 2, 0);
        part_on(panel, elem, slot[1], 0);
        part_on(panel, elem, 9, 0);
        part_on(panel, elem, 0xe, 0);
        if (fr) text = s_text[wui_lang()].tab;
        else if (src[0] <= 1)
            text = FN(msg_t, src[0] ? 0x55bc7c : 0x55bc4c)(msg, src[1], *(const uint32_t *)MAIN(TEXT_ID + 4 * kind));
        if (text) label(panel, elem, slot[0], text);
        part_on(panel, elem, 7, row != cursor);
        gui_set_x(gui, elem, row == cursor ? -32.0f : 0.0f);
    }
    return 1;
}

/* GU's Special Permit screens with the Frenzy look (s_look; the maintainer, 2026-12-09: the Frenzy look on every screen
 * after the row). GU draws them every frame from the counter's draw 0x782af8 on counter.gui (C): its state 10 the
 * Deviant list 0x617dd8, states 5 / 7 / 11 the quest list 0x618324 (through 0x54d030), both then join at 0x782e04; the
 * quest card 0x6135fc is on counter_down.gui. The same code draws GU's own Special Permit, so each hook tests s_look
 * (the card: the quest ID).
 * - Header (element 15 Anm_list_title, C): its sequence is set at 0x617e94 / 0x618408 (r2 = Yellow 0xf4245; the
 *   list_L animation has Red 0xf4243 too), its title at 0x617ec0 / 0x618434 (r2 = part 4, r3 = "Special
 *   Permit"). Both are changed before GU's call: setting a sequence after GU's would switch it twice a frame.
 * - Tickets (C, S for the parts' meaning): the header's part 14 holds the [ Owned ] / [ Req. ] bracket, each row
 *   16..23's part 9 Null_ticket the count (part 10) and the ticket image (part 11), element 61 Anm_ticket the quest
 *   list's owned count. Apex quests are free (decision 8), so all of them are hidden after GU's draw shows them.
 *   The rows keep GU's yellow; part 2 is the row's own permit icon.
 * - Card (C): 0x613790 labels element 44's title part with "Special Permit" (r5 = the quest record, ID at +8; its
 *   decoration title07 has no red sequence in counter_down.gui, so only the text changes). */
#define SEQ_YELLOW   0xf4245u
#define HDR_ELEM     15
#define HDR_TITLE    4           /* part: Mes_other */
#define HDR_TICKET   14          /* part: Null_ticket (the bracket) */
#define ROW_FIRST    16          /* Anm_list_S00..07 */
#define ROW_TICKET   9           /* part: Null_ticket, holding 10 Mes_number and 11 Tex_img */
#define OWNED_ELEM   61          /* Anm_ticket */
#define CARD_ELEM    44

static void hdr_seq(uint32_t *regs)
{
    if (s_look && regs[R1] == HDR_ELEM && regs[R2] == SEQ_YELLOW) regs[R2] = SEQ_RED;
}

static void hdr_text(uint32_t *regs)
{
    if (s_look && regs[R1] == HDR_ELEM && regs[R2] == HDR_TITLE)
        regs[R3] = (uint32_t)(uintptr_t)s_text[wui_lang()].tab;
}

int apex_dev_hdr_seq_c(uint32_t *regs)   { hdr_seq(regs); return 0; }      /* 0x617e94, the Deviant list */
int apex_quest_hdr_seq_c(uint32_t *regs) { hdr_seq(regs); return 0; }      /* 0x618408, the quest list */
int apex_dev_hdr_text_c(uint32_t *regs)  { hdr_text(regs); return 0; }     /* 0x617ec0 */
int apex_quest_hdr_text_c(uint32_t *regs) { hdr_text(regs); return 0; }    /* 0x618434 */

/* 0x782e04, after the state's draw (r4 = the menu) */
int apex_list_tickets_c(uint32_t *regs)
{
    uint8_t *menu = (uint8_t *)(uintptr_t)regs[R4];
    uint32_t state = menu[0x3c];
    void *panel;
    if (!s_look || (state != 5 && state != 7 && state != 10 && state != 11)) return 0;
    panel = ui_obj(menu, 2);
    part_on(panel, HDR_ELEM, HDR_TICKET, 0);
    for (uint32_t e = ROW_FIRST; e < ROW_FIRST + 8; e++)
        for (uint32_t p = ROW_TICKET; p <= ROW_TICKET + 2; p++) part_on(panel, e, p, 0);
    if (state != 10) elem_on(panel, OWNED_ELEM, 0);
    return 0;
}

/* 0x613790, the card's category line */
int apex_card_text_c(uint32_t *regs)
{
    if (regs[R1] == CARD_ELEM && regs[R5] && apex_dev_source(FIELD(uint32_t, regs[R5], 8)))
        regs[R3] = (uint32_t)(uintptr_t)s_text[wui_lang()].tab;
    return 0;
}
