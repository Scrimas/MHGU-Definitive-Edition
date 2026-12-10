/* wystone_ui.c: the Wystone selection as an entry of GU's Item Box menu (notes/apex-wystones.md "Wystone selection UI"
 * and "The Item Box menu"). C = read in code / data, S = strong, G = guess. GU = MHGU 1.4 main offsets.
 *
 * GU's Item Box menu (C): uUIItemBox (ctor 0x712584, update vt9 0x713db8) owns a cUIOLeftMenu (object 0, a
 * cUIOListWindow) of type 0 (+0x98, set by 0x5c3fac from 0x713b74: the village box; type 1 is the 5-entry box of
 * mode +0x3c = 1). Its 9 rows are the GUI elements 3, 4, 5, 6, 9, 10, 11, 13, 31 (0x16328f0) with the Lb_ItemBoxMsg
 * strings 1, 2, 3, 4, 8, 5, 7, 6, 225 (byte table 0x1632974), set each frame by the loop at 0x5c20b0 (row r4,
 * element r5, highlight where r9 = the cursor row). The entry count is 9, 8 while Provision Division is locked
 * (0x191688), at the cursor setup 0x714598 and the menu setup 0x713b74 / 0x5c3fac (+0x5c). The cursor is
 * uUIItemBox+0x12c (row +0x139 = cursor+0xd); confirm (pad +0x6bfc & 0x2000) stores the row at +0x74 (0x714170) and
 * runs case 0..8 (0x7141b4): case 5 (Manage Equipment) = 0x714b20: the sub-cursor +0x150 (6 rows), the sub-list
 * 0x5c4108(menu, subtype 3, 6) (+0x9c, rows of the child +0xb4), state +0x40 = 3, whose update 0x718084 reads the
 * sub-cursor (+0x84) until B (0x4000) closes it (0x714598, state 1). The sub-list rows are the menu's elements 18,
 * 19, 20, 21, 29, 30, texts by subtype at 0x5c22d8 (0x56fc58(menu, element, 1, 1, 22, string): 22 = Lb_ItemBoxMsg's
 * slot, 0x55bac0 resolves it to the char * that 0x547564 sets, 0x545630 shows the element). The sub-list window
 * (element 15) and the cursor frame (cUIOListWindow 0x5c56e8) sit at the cursor row x the row spacing.
 *
 * Ours: the 7th of ten rows (after Manage Equipment), all on screen, only while the frenzy package is installed (its
 * first frenzy arc, the package that brings the stones) and menu_left.gui has GU's layout (else GU's rows as
 * shipped, no entry). menu_left has 9 row instances: gui_patch adds a tenth (a copy of Anm_mesM_08, one row spacing
 * lower) and a tenth separator line (a copy of the Anm_line instance, which plays the one-line sequence 0, nine
 * rows lower) to the loaded file before GU's fixup, in a larger copy from the resource's allocator (notes "1. Ten
 * rows at once"). wui_init gives such a menu ten rows (its list descriptor), wui_menu_setup one more entry in the
 * village menu, GU's 8 lines and our line with ten rows only; the window background grows by GU's own rule (its
 * instance 1 +0xa4 = base + (count - 1) x 1.8, cUIOListWindow 0x5c5500, C). The box keeps the ENTRY in +0x70
 * (row 6 = ours = 9, rows 7..9 = GU's 6..8; wui_entry, wui_restore_a / _b map it back to the cursor row), so GU's
 * confirm, greyed-entry refusal and help line see GU's entries; wui_grey moves GU's greyed rows, wui_row writes our
 * label and GU's labels one row lower and draws the tenth row the loop (fixed 0..8) leaves out. Confirming ours
 * opens a sub-list (subtype 6, which GU's text switch skips) of two rows, one per slot, showing the slot's stone; A
 * on a slot opens a picker in the same window, twice as wide (its SclX x 2) and moved up: the 2 x 8 grid below,
 * column 0 on GU's six sub rows and two copies, column 1 on gui_patch's copies; left / right change the column; A
 * picks (a type the other slot holds is refused with GU's refusal SE 3: 4U never equips one type twice), B goes
 * back to the slots, B there back to the top list. The bottom help line shows the highlighted stone's item
 * description (our own text on the entry and on "No Wystone"): GU's help object (the UI manager
 * [0x1899458] -> 0x55d2b4(_, 0) -> object 4, 0x65e5bc) takes it through its text setter vt+0x64 (0x6429a4's), and its
 * cache (+0x54 / +0x56) is cleared so GU's next help text is set again. Names and descriptions are the appended
 * items' itemData strings (items.c wystone_ui_items). Each change is written to the character at once (saved with
 * it, like gear). Village box (mode 0) only.
 *
 * The selection (sUserInfo reserved block, notes/save-store.md): +0x3694 / +0x3695 the slot types (4U types 1..4),
 * +0x3696 / +0x3697 their levels (1 / 2) before the Wystone rework (WYSTONES.md: no levels; now unread); a type of 0 =
 * no stone. Types 5..15 are the rework's stones (4U's Proto Drive, type 5, was never offered: 4U, C).
 *
 * The rework's picker (the maintainer's choice after the 4 x 4 grid's playtest, 2026-12-10: 4 x 4 covered the screen):
 * 2 columns x 8 rows, No Wystone then the 15 stones column by column (s_order). Column 0 is GU's six sub rows
 * (Anm_mesS_00..05, 36 px apart) and two copies of Anm_mesS_05 one and two rows lower; column 1 is eight copies one
 * window width further right; the lines past GU's five are copies of Anm_line_s five rows lower. Up / down are ours
 * (GU's sub-cursor never reached a fifth row in an earlier build, notes "Not settled"), and the sub window (Null_sub,
 * element 15) sits six rows higher while the picker is open, its top on the menu's first row (wui_subpos). */
#include <stdint.h>
#include "util.h"
#include "game.h"
#include "frenzy.h"      /* HI_ENTRY */
#include "wystone.h"
#include "wystone_ui.h"

enum { R0, R1, R2, R3, R4, R5, R12, LR };

#define USERINFO    0x1897f78u   /* sUserInfo: the loaded character (save.c, items.c) */
#define SEL_TYPE    0x3694u      /* + slot */
#define PAD         0x188c670u   /* the pad object pointer (0x713db8 reads +0x6bfc through GOT 0x183931c) */
#define PAD_TRIG    0x6bfc
#define PAD_REPEAT  0x6c34
#define BTN_OK      0x2000       /* 0x718084: confirm */
#define BTN_BACK    0x4000       /* 0x718084: back */
#define PROVISION   0x18581c8u   /* the object 0x191688 asks (GOT 0x1838d98): 1 = Provision Division unlocked */
#define MSG_SLOT    22           /* Lb_ItemBoxMsg's message slot (0x5c20c4) */
#define SE_REFUSE   3            /* GU's refusal of a greyed Item Box entry (0x7141a8 -> 0x714060) */
#define OUR_ROW     6            /* ours: the 7th of 10 rows, after Manage Equipment */
#define OUR_ENTRY   9            /* box +0x70 on our row: past GU's entries 0..8 (their cases skip it) */
#define LIST_LINES  0x60         /* cUIOListWindow: the separator lines it shows / hides (0x5c5578) */
#define GUI_LIST_N  0x298        /* cGUI: its instance count (0x5460ec) */
#define RES_ALLOC   0x50         /* rGUI vt: allocate (0xb81274), free (0xb812a4), as rGUI_vt15 0xb7f77c frees */
#define RES_FREE    0x54
#define GUI_MAGIC   0x495547u    /* "GUI" */
#define GUI_NEXT_ID 0x18         /* raw rGUI header (rGUI_vt16 0xb7f988): the next free instance ID */
#define GUI_N_TRACK 0x3c
#define GUI_N_PARAM 0x38
#define GUI_N_KEY   0x40
#define GUI_N_INST  0x44
#define GUI_N_ITRACK 0x8c        /* the instance tracks, from track index GUI_IDX_TRACK on (cGUI build 0x91aec0) */
#define GUI_OFF_FIRST 0xa4       /* section offsets 0xa4..0x120, except the track index at 0x11c */
#define GUI_OFF_LAST  0x120
#define GUI_IDX_TRACK 0x11c
#define GUI_PARAMS  0xb4         /* 20 B: +4 type, +0xc name, +0x10 value / pool offset */
#define GUI_TRACKS  0xb8         /* 24 B: +8 the target ID, +0x10 first key, +0x14 value offset */
#define GUI_INSTS   0xbc         /* 36 B: id, 0, sibling, child, params, name, class, first param, extra */
#define GUI_STRINGS 0x104
#define GUI_KEYS    0x108        /* 8 B */
#define GUI_FLOATS  0x110
#define GUI_PARAM_SIZE 20
#define GUI_TRACK_SIZE 24
#define GUI_KEY_SIZE   8
#define GUI_INST_SIZE  36
#define GUI_FLOAT   2
#define GU_INSTS    32           /* menu_left's instances (GU's, HD UI v4's) */
#define LINE_INST   12           /* Anm_line, the separator lines' animation (list +0x7c) */
#define NONE        0xffffffffu
#define OUR_CASE    9            /* +0x74 while our sub-list is open: past GU's cases 0..8 (their bhi skips it) */
#define OUR_SUBTYPE 6            /* +0x9c: GU's subtypes are 1..5 (0x5c22d8) */
#define GRID_ROWS   8            /* the picker's grid (header) */
#define GRID_COLS   2
#define SUB_ROWS    6            /* GU's sub rows */
#define LINE_ROWS   5            /* a line copy's offset: GU's lines end between rows 4 and 5 */
#define ADD_N       15           /* the instances gui_patch adds (s_add) */
#define ROW9_INST   GU_INSTS          /* its copies: the tenth row, */
#define LINE9_INST  (GU_INSTS + 1)    /* the tenth line, */
#define COL0_INST   (GU_INSTS + 2)    /* column 0's rows 6, 7, */
#define COL1_INST   (GU_INSTS + 4)    /* column 1's rows 0..7, */
#define COL0_LINE   (GU_INSTS + 12)   /* column 0's lines past GU's, */
#define COL1_LINE   (GU_INSTS + 13)   /* column 1's lines (GU's five, then the rest) */
#define BTN_UP      0x10010u     /* d-pad / stick up (the cursor table 0x162d0c0 row 1) */
#define BTN_DOWN    0x40040u
#define WINDOW_UNIT 20.0f        /* window_main.gui: Pol_Bg's Size 20 x 20, scaled by the instance's SclX / SclY */
#define LIST_WINDOW 0x6c         /* cUIOListWindow: its window instance (setCount 0x5c5518), */
#define LIST_LINE   0x7c         /* its lines' instance, */
#define LIST_LINE_OBJ 0x80       /* their animation objects (0x5c5578), */
#define LIST_N      0x64         /* the rows shown (0x5c550c), */
#define LIST_CURSOR 0x88         /* its cursor frame instance (0x5c56e8: only its PosY is set) */
#define BTN_LEFT    0x80080u     /* d-pad / stick left (the cursor table 0x162d0c0 rows 2 / 6) */
#define BTN_RIGHT   0x20020u     /* d-pad / stick right */
#define UI_MGR      0x1899458u   /* the UI manager (0x65e5e0's GOT 0x1838bd8) */
#define HELP_OBJ    4            /* the help line's object (0x65e5f4) */
#define HELP_TEXT   0x64         /* its text setter (0x642a54) */
#define HELP_CACHE  0x54         /* u8 slot, u16 string, u16 at +0x56: the last text 0x6429a4 set */
#define FRENZY_ARC  "app:/nativeNX/arc/enemy/em001_15.arc"

typedef uint32_t (*provision_t)(void *);
typedef void (*cursor_setup_t)(void *cursor, uint32_t rows, uint32_t cols, uint32_t z);
typedef void (*cursor_mode_t)(void *cursor, uint32_t mode);
typedef void (*cursor_move_t)(void *cursor, uint32_t buttons);
typedef void *(*ui_obj_t)(void *unit, uint32_t index);
typedef void (*menu_sub_t)(void *menu, uint32_t subtype, uint32_t rows);
typedef void (*menu_sub_flags_t)(void *menu, uint32_t on);
typedef void (*se_t)(uint32_t z, uint32_t se);
typedef void (*box_top_t)(void *box);
typedef void (*msg_set_t)(void *menu, uint32_t elem, uint32_t a, uint32_t b, uint32_t slot, uint32_t str);
typedef void (*gui_text_t)(void *gui, uint32_t elem, uint32_t a, const char *text);
typedef void (*gui_show_t)(void *gui, uint32_t elem, uint32_t a, uint32_t on);
typedef void *(*ui_mgr_t)(void *mgr, uint32_t a);
typedef void (*help_text_t)(void *help, const char *text, uint32_t a);
typedef uint32_t (*fs_entry_type_t)(uint32_t *type, const char *path);
typedef void (*gui_setf_t)(void *gui, uint32_t elem, float v);
typedef float (*gui_getf_t)(void *gui, uint32_t elem);
#define gui_set_x      FN(gui_setf_t, 0x545a40)          /* instance PosX, +0x90 (0xa3682c) */
#define gui_get_x      FN(gui_getf_t, 0x545a78)
#define gui_set_sclx   FN(gui_setf_t, 0x54606c)          /* SclX, +0xa0 (0xa368b0); GU never calls it in its menus */
#define gui_get_sclx   FN(gui_getf_t, 0x5460a4)
#define provision_open FN(provision_t, 0x191688)
#define ui_mgr         FN(ui_mgr_t, 0x55d2b4)
#define fs_entry_type  FN(fs_entry_type_t, 0x13f049c)   /* nn::fs::GetEntryType (port.c) */
typedef void (*row_show_t)(void *gui, uint32_t elem, uint32_t on);
typedef uint32_t (*row_colour_t)(uint32_t grey, uint32_t highlighted, uint32_t a, uint32_t b);
typedef void (*ui_colour_t)(void *menu, uint32_t elem, uint32_t a, uint32_t colour);
#define row_show       FN(row_show_t, 0x54533c)          /* cUIOListWindow setCount 0x5c5554 */
#define row_colour     FN(row_colour_t, 0x550354)        /* the row loop 0x5c2110 */
#define ui_colour      FN(ui_colour_t, 0x56e6fc)
#define cursor_setup   FN(cursor_setup_t, 0x54edec)
#define cursor_mode    FN(cursor_mode_t, 0x54ecc0)   /* cCursorBase vt6 */
#define cursor_move    FN(cursor_move_t, 0x54ee98)
#define ui_obj         FN(ui_obj_t, 0x65cb3c)
#define menu_sub       FN(menu_sub_t, 0x5c4108)
#define menu_sub_flags FN(menu_sub_flags_t, 0x5c4160)
#define play_se        FN(se_t, 0x54f260)
#define box_top        FN(box_top_t, 0x714598)
#define msg_set        FN(msg_set_t, 0x56fc58)
#define gui_text       FN(gui_text_t, 0x547564)
#define gui_show       FN(gui_show_t, 0x545630)

/* our text: items.c LANGS order: the menu entry, the empty choice and their help lines (ours, built from 4U's words:
 * its text has Wystones / Wyvpierres / Wysteine / Wypietre / wypiedras). Chinese (4U has none): ours, 抗龍石 / 抗龙石
 * after 4G's 抗竜石; every character occurs in GU's own chT / chS text. */
static const struct { const char *entry, *none, *entry_help, *none_help; } s_text[7] = {
    { "Manage Wystones", "No Wystone", "Choose the Wystones you take on quests.", "Take no Wystone in this slot." },
    { "Wyvpierres", "Aucune Wyvpierre", "Choisissez les Wyvpierres emportées en quête.",
      "Aucune Wyvpierre dans cet emplacement." },
    { "Wysteine verwalten", "Kein Wystein", "Wähle die Wysteine für deine Quests.", "Kein Wystein in diesem Platz." },
    { "Wypietre", "Nessuna Wypietra", "Scegli le Wypietre da portare in missione.",
      "Nessuna Wypietra in questo spazio." },
    { "Gestionar wypiedras", "Sin wypiedra", "Elige las wypiedras que llevas a las misiones.",
      "Ninguna wypiedra en esta ranura." },
    { "管理抗龍石", "無抗龍石", "選擇出發狩獵時攜帶的抗龍石。", "此欄位不攜帶抗龍石。" },
    { "管理抗龙石", "无抗龙石", "选择出发狩猎时携带的抗龙石。", "此栏位不携带抗龙石。" },
};

/* the picker's cells after "No Wystone", column by column: 4U's four in the maintainer's order, then the rework's */
static const uint8_t s_order[WYSTONE_TYPES] = {
    WYSTONE_BRACE, WYSTONE_FORCE, WYSTONE_ELEMENT, WYSTONE_DRIVE, WYSTONE_FOCUS, WYSTONE_SIPHON, WYSTONE_BREAKER,
    WYSTONE_EVADE, WYSTONE_BULWARK, WYSTONE_WARD, WYSTONE_STATUS, WYSTONE_IMPACT, WYSTONE_RALLY, WYSTONE_RIDER,
    WYSTONE_OVERDRIVE,
};
_Static_assert(GRID_ROWS * GRID_COLS == WYSTONE_TYPES + 1, "a cell per stone and No Wystone");
static const uint8_t s_sub_elem[SUB_ROWS] = { 18, 19, 20, 21, 29, 30 };   /* the sub-list rows (0x5c22d8) */

static uint32_t s_lang;          /* items.c LANGS index */
static uint32_t s_count;         /* menu entries with ours (GU's count + 1), 0 = no entry */
static uint32_t s_gui_n;         /* menu_left's instances once patched (gui_patch), 0 = not patched */
static int s_pick = -1;          /* the slot the picker edits, -1 = the slot list */
static int s_row, s_col;         /* the picker's cursor cell */
static int s_wide;               /* the window is the picker's (x GRID_COLS), s_sclx / s_curx GU's values to put back */
static float s_sclx, s_curx;
static const uint8_t *s_items;   /* the itemData rGUIMessage (items.c) */
static const char *s_help;       /* the help text we set last */

void wystone_ui_lang(uint32_t lang) { s_lang = lang < 7 ? lang : 0; }
uint32_t wui_lang(void) { return s_lang; }
void wystone_ui_items(const uint8_t *msg) { s_items = msg; }

static uint8_t *userinfo(void) { return *(uint8_t **)MAIN(USERINFO); }

static int str_eq(const char *a, const char *b)
{
    while (*a && *a == *b) a++, b++;
    return *a == *b;
}

/* the frenzy package (the stones' items and use come with it): its first frenzy arc (tools/frenzy_arc.py SPECIES) */
static int frenzy_installed(void)
{
    static uint8_t s_state;      /* 0 not checked, 1 yes, 2 no */
    uint32_t type = 0;
    if (!s_state) {
        s_state = !fs_entry_type(&type, FRENZY_ARC) && type == 1 ? 1 : 2;
        logf("wystone ui: frenzy package %s: the Item Box entry %s", s_state == 1 ? "installed" : "missing",
             s_state == 1 ? "shown" : "hidden");
    }
    return s_state == 1;
}

int wystone_sel(int slot, int *type)
{
    const uint8_t *u = userinfo();
    if (!u || slot < 0 || slot > 1) return 0;
    uint8_t t = u[SEL_TYPE + slot];
    if (t < 1 || t > WYSTONE_TYPES) return 0;
    *type = t;
    return 1;
}

/* a stone's itemData string: k = 0 its name, 1 its description; 0 = no text loaded */
static const char *item_text(int type, int k)
{
    uint32_t i = 2 * (uint32_t)wystone_item(type) + (uint32_t)k;
    if (!s_items || i >= FIELD(uint32_t, s_items, 0x88)) return 0;
    return FIELD(const char **, s_items, 0x98)[i];
}

/* the slot list's row k (k = 0 name, 1 help) */
static const char *slot_text(int slot, int k)
{
    int t;
    const char *s = wystone_sel(slot, &t) ? item_text(t, k) : 0;
    return s ? s : k ? s_text[s_lang].none_help : s_text[s_lang].none;
}

/* the stone of the picker's cell (row r, column c): 0 = No Wystone */
static int cell_type(int r, int c) { return c * GRID_ROWS + r ? s_order[c * GRID_ROWS + r - 1] : 0; }

/* the GUI instance of the picker's cell (r, c) */
static uint32_t cell_inst(int r, int c)
{
    return c ? COL1_INST + (uint32_t)r : r < SUB_ROWS ? s_sub_elem[r] : COL0_INST + (uint32_t)(r - SUB_ROWS);
}

/* the picker's cell (r, c) (k as slot_text) */
static const char *pick_text(int r, int c, int k)
{
    int t = cell_type(r, c);
    const char *s = t ? item_text(t, k) : 0;
    return s ? s : k ? s_text[s_lang].none_help : s_text[s_lang].none;
}

/* the bottom help line (header): set only when it changes */
static void help(const char *text)
{
    uint8_t *mgr, *h;
    if (!text || text == s_help) return;
    mgr = ui_mgr(*(void **)MAIN(UI_MGR), 0);
    h = mgr ? ui_obj(mgr, HELP_OBJ) : 0;
    if (!h) return;
    ((help_text_t)(*(uint32_t **)h)[HELP_TEXT / 4])(h, text, 0);
    h[HELP_CACHE] = 0xff;
    FIELD(uint16_t, h, HELP_CACHE + 2) = 0xffff;
    s_help = text;
}

void wui_help(const char *text)
{
    s_help = 0;                               /* GU's text may have replaced ours since */
    help(text);
}

static void set_text(uint8_t *menu, uint32_t elem, const char *text)
{
    void *gui = FIELD(void *, menu, 0x24);
    gui_text(gui, elem, 1, text);
    gui_show(gui, elem, 1, 1);
}

/* ---- ten rows (header): the menu GUI patch and the row <-> entry map ---- */

/* the raw rGUI file (before rGUI_vt16's fixup): u32 at offset o */
#define G32(f, o) FIELD(uint32_t, f, o)

static const char *gui_name(const uint8_t *f, uint32_t off)
{
    return (const char *)f + G32(f, GUI_STRINGS) + off;
}

static uint8_t *gui_inst(uint8_t *f, uint32_t i)
{
    return f + G32(f, GUI_INSTS) + GUI_INST_SIZE * i;
}

/* the float value index of an instance's PosY param, -1 = none */
static int gui_posy(uint8_t *f, const uint8_t *inst)
{
    for (uint32_t p = G32(inst, 28); p < G32(inst, 28) + G32(inst, 16); p++) {
        const uint8_t *q = f + G32(f, GUI_PARAMS) + GUI_PARAM_SIZE * p;
        if (q[4] == GUI_FLOAT && str_eq(gui_name(f, G32(q, 12)), "PosY")) return (int)p;
    }
    return -1;
}

/* an instance's own track (its "Execute" key), 0 = none */
static uint8_t *gui_itrack(uint8_t *f, uint32_t id)
{
    for (uint32_t k = G32(f, GUI_IDX_TRACK); k < G32(f, GUI_IDX_TRACK) + G32(f, GUI_N_ITRACK); k++) {
        uint8_t *t = f + G32(f, GUI_TRACKS) + GUI_TRACK_SIZE * k;
        if (G32(t, 8) == id) return t;
    }
    return 0;
}

static float gui_float(uint8_t *f, int p)
{
    return FIELD(float, f, G32(f, GUI_FLOATS) + G32(f + G32(f, GUI_PARAMS) + GUI_PARAM_SIZE * p, 16));
}

/* insert len bytes at file offset at; every section offset at or past it moves (out has room) */
static void gui_insert(uint8_t *out, uint32_t *size, uint32_t at, const uint8_t *src, uint32_t len)
{
    for (uint32_t i = *size; i-- > at;) out[i + len] = out[i];
    for (uint32_t i = 0; i < len; i++) out[at + i] = src ? src[i] : 0;
    *size += len;
    for (uint32_t o = GUI_OFF_FIRST; o <= GUI_OFF_LAST; o += 4)
        if (o != GUI_IDX_TRACK && G32(out, o) && G32(out, o) >= at) G32(out, o) += len;
}

/* the instances gui_patch adds, index GU_INSTS + k: a copy of instance src (params, instance track and key, own
 * name), its sibling link from instance link (a copy's index when that one is a copy), its PosY rows main-menu rows
 * lower (0: its own); the picker columns' PosX is set at run time (wui_subtext, the window's width) */
static const struct { uint8_t src, link, rows; char name[12]; } s_add[ADD_N] = {
    { 31, 31, 1, "Anm_mesM_09" },                 /* the tenth row (Anm_mesM_08's copy) */
    { LINE_INST, LINE_INST, 9, "Anm_line_09" },   /* the tenth line (Anm_line plays the one-line sequence 0) */
    /* the picker's rows: column 0's 6 and 7 (Anm_mesS_05 one and two rows lower), column 1's 0..7, chained after
     * mesS_05 */
    { 30, 30, 1, "Anm_mesS_06" }, { 30, COL0_INST, 2, "Anm_mesS_07" },
    { 18, COL0_INST + 1, 0, "Anm_mesS_08" }, { 19, COL1_INST, 0, "Anm_mesS_09" },
    { 20, COL1_INST + 1, 0, "Anm_mesS_10" }, { 21, COL1_INST + 2, 0, "Anm_mesS_11" },
    { 29, COL1_INST + 3, 0, "Anm_mesS_12" }, { 30, COL1_INST + 4, 0, "Anm_mesS_13" },
    { 30, COL1_INST + 5, 1, "Anm_mesS_14" }, { 30, COL1_INST + 6, 2, "Anm_mesS_15" },
    /* their lines (Anm_line_s), chained after it: column 0's past GU's, column 1's GU's and the rest */
    { 24, 24, LINE_ROWS, "Anm_line_s2" }, { 24, COL0_LINE, 0, "Anm_line_s3" },
    { 24, COL1_LINE, LINE_ROWS, "Anm_line_s4" },
};
/* GU's layout (GU's and HD UI v4's menu_left) */
static const struct { uint8_t i; char name[12]; } s_layout[] = {
    { 3, "Anm_mesM_00" }, { LINE_INST, "Anm_line" }, { 13, "Anm_mesM_07" }, { 18, "Anm_mesS_00" },
    { 19, "Anm_mesS_01" }, { 20, "Anm_mesS_02" }, { 21, "Anm_mesS_03" }, { 24, "Anm_line_s" },
    { 30, "Anm_mesS_05" }, { 31, "Anm_mesM_08" },
};

static uint32_t pad16(uint32_t n) { return (n + 15) & ~15u; }

/* rGUI_vt16 0xb7f988 (the file fixup; res+0x64 the loaded raw file), before GU's code: menu_left gets s_add's
 * instances, in a larger copy from the resource's own allocator that res+0x64 then holds (the fixup reads it from
 * there); any other layout is left alone. Each insertion is a multiple of 16 bytes (zero padded), the floats and
 * names go at the file's end (pool / string offsets: unbounded) */
static void gui_patch(uint8_t *res)
{
    uint8_t *f = FIELD(uint8_t *, res, 0x64), *out, *trk[ADD_N];
    uint32_t n = GU_INSTS, size, nid, P, K, T, np = 0, at, first[ADD_N];
    int pp[ADD_N], p13, p31, ok;
    if (!f || G32(f, 0) != GUI_MAGIC || G32(f, GUI_N_INST) != n) return;
    if (!str_eq(gui_name(f, G32(gui_inst(f, n - 1), 20)), "Anm_mesM_08")) return;     /* not menu_left */
    if (!frenzy_installed()) return;
    /* one instance track per instance, the last tracks of the file */
    ok = G32(f, GUI_N_ITRACK) == n && G32(f, GUI_IDX_TRACK) + n == G32(f, GUI_N_TRACK) &&
         (p13 = gui_posy(f, gui_inst(f, 13))) >= 0 && (p31 = gui_posy(f, gui_inst(f, 31))) >= 0;
    for (uint32_t i = 0; ok && i < sizeof s_layout / sizeof *s_layout; i++)
        ok = str_eq(gui_name(f, G32(gui_inst(f, s_layout[i].i), 20)), s_layout[i].name);
    for (int k = 0; ok && k < ADD_N; k++) {
        uint8_t *s = gui_inst(f, s_add[k].src);
        pp[k] = gui_posy(f, s);
        trk[k] = gui_itrack(f, G32(s, 0));
        ok = pp[k] >= 0 && trk[k] && G32(s, 12) == NONE &&
             (s_add[k].link >= n || G32(gui_inst(f, s_add[k].link), 8) == NONE);
        np += G32(s, 16);
    }
    if (!ok) {
        logf("wystone ui: menu_left has another layout (%u instances): left alone, no Wystone entry", n);
        return;
    }
    float sp = gui_float(f, p31) - gui_float(f, p13);
    size = G32(f, 8);
    out = ((void *(*)(void *, uint32_t))(*(uint32_t **)res)[RES_ALLOC / 4])(res, size + pad16(GUI_PARAM_SIZE * np) +
          pad16(GUI_INST_SIZE * ADD_N) + pad16(GUI_TRACK_SIZE * ADD_N) + pad16(GUI_KEY_SIZE * ADD_N) + 4 * ADD_N +
          12 * ADD_N + 16);
    if (!out) return;
    for (uint32_t i = 0; i < size; i++) out[i] = f[i];
    P = G32(out, GUI_N_PARAM), K = G32(out, GUI_N_KEY), T = G32(out, GUI_N_TRACK), nid = G32(out, GUI_NEXT_ID);
    /* the params after the last param (no existing index moves) */
    at = G32(out, GUI_PARAMS) + GUI_PARAM_SIZE * P;
    gui_insert(out, &size, at, 0, pad16(GUI_PARAM_SIZE * np));
    for (uint32_t k = 0, q = P; k < ADD_N; k++) {
        const uint8_t *s = gui_inst(f, s_add[k].src);
        for (uint32_t i = 0; i < GUI_PARAM_SIZE * G32(s, 16); i++)
            out[at + GUI_PARAM_SIZE * (q - P) + i] = f[G32(f, GUI_PARAMS) + GUI_PARAM_SIZE * G32(s, 28) + i];
        first[k] = q;
        q += G32(s, 16);
    }
    /* the instances after the last one, then the sibling links */
    at = G32(out, GUI_INSTS) + GUI_INST_SIZE * n;
    gui_insert(out, &size, at, 0, pad16(GUI_INST_SIZE * ADD_N));
    for (uint32_t k = 0; k < ADD_N; k++) {
        uint8_t *c = out + at + GUI_INST_SIZE * k;
        for (uint32_t i = 0; i < GUI_INST_SIZE; i++) c[i] = gui_inst(f, s_add[k].src)[i];
        G32(c, 0) = nid + k, G32(c, 8) = NONE, G32(c, 28) = first[k];
    }
    for (uint32_t k = 0; k < ADD_N; k++) G32(gui_inst(out, s_add[k].link), 8) = n + k;
    /* their instance tracks and keys, copies of the originals' after the last ones: the track sets the instance's
     * Execute (0xa33b5c) at the flow's start (0x91bb58), as GU's code sets it on the instances it creates
     * (0x91b718); an instance without one never runs (issue #67: the tenth row drew no text) */
    at = G32(out, GUI_TRACKS) + GUI_TRACK_SIZE * T;
    gui_insert(out, &size, at, 0, pad16(GUI_TRACK_SIZE * ADD_N));
    for (uint32_t k = 0; k < ADD_N; k++) {
        uint8_t *c = out + at + GUI_TRACK_SIZE * k;
        for (uint32_t i = 0; i < GUI_TRACK_SIZE; i++) c[i] = trk[k][i];
        G32(c, 8) = nid + k, G32(c, 16) = K + k;
    }
    at = G32(out, GUI_KEYS) + GUI_KEY_SIZE * K;
    gui_insert(out, &size, at, 0, pad16(GUI_KEY_SIZE * ADD_N));
    for (uint32_t k = 0; k < ADD_N; k++)
        for (uint32_t i = 0; i < GUI_KEY_SIZE; i++)
            out[at + GUI_KEY_SIZE * k + i] = f[G32(f, GUI_KEYS) + GUI_KEY_SIZE * G32(trk[k], 16) + i];
    G32(out, GUI_N_TRACK) += ADD_N, G32(out, GUI_N_KEY) += ADD_N, G32(out, GUI_N_ITRACK) += ADD_N;
    /* the moved PosY values and the names at the file's end */
    for (uint32_t k = 0; k < ADD_N; k++) {
        if (!s_add[k].rows) continue;
        FIELD(float, out, size) = gui_float(f, pp[k]) + s_add[k].rows * sp;
        G32(out + G32(out, GUI_PARAMS) + GUI_PARAM_SIZE * (first[k] + (uint32_t)pp[k] -
            G32(gui_inst(f, s_add[k].src), 28)), 16) = size - G32(out, GUI_FLOATS);
        size += 4;
    }
    for (uint32_t k = 0; k < ADD_N; k++) {
        for (int c = 0; c < 12; c++) out[size + c] = (uint8_t)s_add[k].name[c];
        G32(gui_inst(out, n + k), 20) = size - G32(out, GUI_STRINGS);
        size += 12;
    }
    size = pad16(size);
    G32(out, GUI_N_PARAM) = P + np;
    G32(out, GUI_N_INST) = n + ADD_N;
    G32(out, GUI_NEXT_ID) = nid + ADD_N;
    G32(out, 8) = size;
    ((void (*)(void *, void *))(*(uint32_t **)res)[RES_FREE / 4])(res, f);
    FIELD(uint8_t *, res, 0x64) = out;
    s_gui_n = n + ADD_N;
    logf("wystone ui: menu_left patched: %u -> %u instances, %u -> %u params, row %u, line %u, picker rows %u..%u, "
         "lines %u..%u, %u -> %u bytes", n, n + ADD_N, P, P + np, ROW9_INST, LINE9_INST, COL0_INST, COL1_INST + 7,
         COL0_LINE, COL1_LINE + 1, G32(f, 8), size);
}

/* The fixup runs once per .gui load, and a hook inside it kept the whole 4.7 KB function in MHGU Recomp's interpreter:
 * ~82000 instructions a load, ~60 a Hub arrival (MHGU_INTERP_STATS, 2026-12-06). So each new rGUI gets a copy of the
 * vtable in which slot 16 runs gui_patch, then GU's fixup; GU's vtable is not written (items.c, rGUIMessage, says
 * why), and 0xb7f988's own bytes, whose first 0x10 Switch Axe Amped checks (issue #70), stay GU's. Slots 0..21, then
 * the next vtable's header. Mid hook at the factory 0xb7f1d4's only vptr store 0xb7f218 (`str r1, [r0]`, r1 = GU's
 * vptr): r1 becomes the copy's. The destructors (0xb7f260, 0xb7f2e0) store GU's vptr again before they run. */
#define RGUI_VT 0x1794c9cu
#define RGUI_VT_SLOTS 22
#define RGUI_FIXUP 0xb7f988u
typedef uint32_t (*gui_fixup_t)(void *self, uint32_t a1, uint32_t a2, uint32_t a3);
static uint32_t gui_fixup(void *self, uint32_t a1, uint32_t a2, uint32_t a3)
{
    gui_patch((uint8_t *)self);
    return FN(gui_fixup_t, RGUI_FIXUP)(self, a1, a2, a3);
}

static uint32_t s_rgui_vt[2 + RGUI_VT_SLOTS];  /* offset-to-top, RTTI, the slots */
static int s_rgui_vt_ok;

/* module_init, before any rGUI exists (no thread can see a half-built copy) */
void wystone_ui_init(void)
{
    const uint32_t *gu = (const uint32_t *)MAIN(RGUI_VT - 8);
    for (int k = 0; k < 2 + RGUI_VT_SLOTS; k++) s_rgui_vt[k] = gu[k];
    s_rgui_vt_ok = s_rgui_vt[2 + 16] == MAIN(RGUI_FIXUP);
    s_rgui_vt[2 + 16] = (uint32_t)(uintptr_t)gui_fixup;
    logf("mhgu-de: rGUI vtable copy at %x: %s", (uint32_t)(uintptr_t)&s_rgui_vt[2],
         s_rgui_vt_ok ? "ok" : "NOT used (GU's slot 16 is not its fixup: no Wystone entry)");
}

int gui_new_c(uint32_t *regs)
{
    if (s_rgui_vt_ok && regs[R1] == MAIN(RGUI_VT)) regs[R1] = (uint32_t)(uintptr_t)&s_rgui_vt[2];
    return 0;
}

static int row2entry(uint32_t r) { return r < OUR_ROW ? (int)r : r == OUR_ROW ? OUR_ENTRY : (int)r - 1; }
static uint32_t entry2row(uint32_t e) { return e == OUR_ENTRY ? OUR_ROW : e < OUR_ROW ? e : e + 1; }

/* the menu's GUI got our two instances (gui_patch) */
static int ten(const uint8_t *menu)
{
    const uint8_t *gui = FIELD(const uint8_t *, menu, 0x24);
    return s_gui_n && gui && FIELD(uint32_t, gui, GUI_LIST_N) == s_gui_n;
}

/* 0x5c1d7c (cUIOLeftMenu init 0x5c1ce0 at its list descriptor 0x5c4cb4(desc, 9 rows, .., [sp] rows, [sp+0xc]
 * lines), r4 the menu): a patched GUI gets ten rows */
int wui_init_c(uint32_t *regs)
{
    static uint32_t s_rows[10];
    static const uint32_t s_lines[9] = { 3, 4, 5, 6, 7, 8, 9, 10, 10 };   /* GU's 8 (0x1632914); list+0x60 = 8 */
    if (!ten((uint8_t *)regs[R4])) return 0;
    const uint32_t *gu = (const uint32_t *)regs[8];
    for (int i = 0; i < 9; i++) s_rows[i] = gu[i];
    s_rows[9] = ROW9_INST;
    regs[R1] = 10;
    regs[8] = (uint32_t)(uintptr_t)s_rows;
    regs[8 + 3] = (uint32_t)(uintptr_t)s_lines;
    return 0;
}

/* 0x5c3fac (cUIOLeftMenu setup: r0 menu, r1 type, r2 entries): our entry in the village menu; GU's 8 lines; the
 * tenth line shown with ten village rows only */
int wui_menu_setup_c(uint32_t *regs)
{
    uint8_t *menu = (uint8_t *)regs[R0];
    if (!ten(menu)) return 0;
    FIELD(uint32_t, menu, LIST_LINES) = 8;
    if (regs[R1] == 0) {
        s_count = regs[R2] + 1;
        regs[R2] = s_count;
    }
    row_show(FIELD(void *, menu, 0x24), LINE9_INST, regs[R1] == 0 && regs[R2] >= 10);
    return 0;
}

/* 0x7145d4 (0x714598, the box's top cursor, r4 the box, r5 GU's entry count): one more entry */
int wui_count_c(uint32_t *regs)
{
    if (FIELD(uint32_t, regs[R4], 0x3c) != 0 || !s_count) return 0;
    s_count = regs[R5] + 1;
    regs[R5]++;
    return 0;
}

/* 0x714040 (the box's state 1 after the cursor moved: r0 the cursor row, stored to +0x70): +0x70 keeps the entry */
int wui_entry_c(uint32_t *regs)
{
    if (s_count && FIELD(uint32_t, regs[R4], 0x3c) == 0) regs[R0] = (uint32_t)row2entry(regs[R0]);
    return 0;
}

/* the cursor row back from +0x70 (0x713be8 in the box setup, r5 the box; 0x7145dc in 0x714598, r4 the box): GU's
 * two loads, the entry mapped to its row (MID_EXIT past them) */
static int restore(uint32_t *regs, const uint8_t *box)
{
    uint32_t e = FIELD(uint16_t, box, 0x70);
    regs[R0] = box[0x13a];
    regs[R1] = s_count && FIELD(uint32_t, box, 0x3c) == 0 ? entry2row(e) : e;
    return 1;
}
int wui_restore_a_c(uint32_t *regs) { return restore(regs, (const uint8_t *)regs[R5]); }   /* -> 0x713bf0 */
int wui_restore_b_c(uint32_t *regs) { return restore(regs, (const uint8_t *)regs[R4]); }   /* -> 0x7145e4 */

/* 0x713cac (the box setup's greyed rows, menu +0xa4.. one byte per row; r4 = menu +0xa8): GU's two stores, then our
 * row 6 enabled and GU's rows 6..8 one lower (MID_EXIT 0x713cb4) */
int wui_grey_c(uint32_t *regs)
{
    uint8_t *g = (uint8_t *)regs[R4] - 4;
    g[5] = (uint8_t)regs[R1], g[8] = (uint8_t)regs[R0];
    if (s_count)
        for (int r = 9; r >= (int)OUR_ROW; r--) g[r] = r == (int)OUR_ROW ? 1 : g[r - 1];
    return 1;
}

/* 0x5c20f8 (the menu's row loop 0..8 past a row's text, r4 row, r5 element, r6 GU's 9 rows 0x16328f0, r7 the greyed
 * bytes, r8 menu, r9 the highlighted row, r10 the message slot, r11 the labels): our row 6, GU's rows 6..8 one lower,
 * the tenth row (past the loop's fixed 9), the help line on our row */
HI_ENTRY(wui_row)
{
    uint8_t *menu = (uint8_t *)hi[2];
    const uint8_t *labels = (const uint8_t *)hi[5], *grey = (const uint8_t *)hi[1];
    uint32_t row = regs[R4], hl = hi[3];
    if (!s_count || FIELD(uint32_t, menu, 0x98) != 0) return 0;
    if (row == OUR_ROW && row < s_count) set_text(menu, regs[R5], s_text[s_lang].entry);
    else if (row > OUR_ROW && row < s_count) msg_set(menu, regs[R5], 1, 1, hi[4], labels[row - 1]);
    if (row == 8 && s_count > 9) {
        uint32_t e9 = ROW9_INST;        /* our row instance (wui_init); r6's table has 9 rows, its [9] is row 0's 3 */
        msg_set(menu, e9, 1, 1, hi[4], labels[8]);
        ui_colour(menu, e9, 1, row_colour(grey[9], hl == 9, 0, 0));
    }
    if (row == 0) {
        if (hl == OUR_ROW && !FIELD(uint32_t, menu, 0x9c)) help(s_text[s_lang].entry_help);   /* no sub-list open */
        else if (s_help == s_text[s_lang].entry_help) s_help = 0;                          /* GU's again */
    }
    return 0;
}

/* the line copy l (COL0_LINE.., its base row b): line k between rows b + k and b + k + 1, as GU shows its own */
static void line_show(void *gui, const uint8_t *list, uint32_t l, uint32_t b, int on)
{
    for (uint32_t k = 0; k < FIELD(uint32_t, list, LIST_LINES); k++)
        gui_show(gui, l, FIELD(uint32_t *, list, LIST_LINE_OBJ)[k], on && b + k + 1 < GRID_ROWS);
}

/* 0x5c25cc (the menu's sub-list texts done, r8 the menu; every frame, any sub-list or none): our sub-list's rows; the
 * picker's window GRID_COLS wide with its cells (GU's sub rows and gui_patch's copies, column 1 one window width to
 * the right, the lines past GU's, the cursor frame on the cursor's column, each cell coloured by the cursor cell);
 * any other time GU's width and cursor frame back and the copies hidden */
HI_ENTRY(wui_subtext)
{
    uint8_t *menu = (uint8_t *)hi[2], *list = FIELD(uint8_t *, menu, 0xb4);
    void *gui = FIELD(void *, menu, 0x24);
    int ours = FIELD(uint32_t, menu, 0x98) == 0 && FIELD(uint32_t, menu, 0x9c) == OUR_SUBTYPE;
    (void)regs;
    if (!ten(menu) || !list) return 0;
    if (!ours || s_pick < 0) {
        if (s_wide) {
            gui_set_sclx(gui, FIELD(uint32_t, list, LIST_WINDOW), s_sclx);
            gui_set_x(gui, FIELD(uint32_t, list, LIST_CURSOR), s_curx);
            s_wide = 0;
        }
        for (uint32_t i = COL0_INST; i <= COL1_LINE + 1; i++) row_show(gui, i, 0);
        if (ours)
            for (int r = 0; r < 2; r++) set_text(menu, s_sub_elem[r], slot_text(r, 0));
        return 0;
    }
    if (!s_wide) {
        s_sclx = gui_get_sclx(gui, FIELD(uint32_t, list, LIST_WINDOW));
        s_curx = gui_get_x(gui, FIELD(uint32_t, list, LIST_CURSOR));
        s_wide = 1;
        logf("wystone ui: picker window %u SclX %d/10, cursor %u x %d, list gui %x menu gui %x",
             FIELD(uint32_t, list, LIST_WINDOW), (int)(s_sclx * 10), FIELD(uint32_t, list, LIST_CURSOR), (int)s_curx,
             (uint32_t)(uintptr_t)FIELD(void *, list, 0x24), (uint32_t)(uintptr_t)gui);
    }
    float w = WINDOW_UNIT * s_sclx;
    gui_set_sclx(gui, FIELD(uint32_t, list, LIST_WINDOW), GRID_COLS * s_sclx);
    gui_set_x(gui, FIELD(uint32_t, list, LIST_CURSOR), s_curx + (float)s_col * w);
    for (int c = 0; c < GRID_COLS; c++)
        for (int r = 0; r < GRID_ROWS; r++) {
            uint32_t i = cell_inst(r, c);
            if (i >= COL0_INST) {
                gui_set_x(gui, i, (float)c * w);
                row_show(gui, i, 1);
            }
            set_text(menu, i, pick_text(r, c, 0));
            /* 0x5c4160 gives GU's six sub rows one flag (+0xad..), so the copies take row 0's */
            ui_colour(menu, i, 1, row_colour(menu[0xad], s_col == c && r == s_row, 0, 0));
        }
    gui_set_x(gui, COL1_LINE, w);
    gui_set_x(gui, COL1_LINE + 1, w);
    for (uint32_t l = COL0_LINE; l <= COL1_LINE + 1; l++) {
        row_show(gui, l, 1);
        line_show(gui, list, l, l == COL1_LINE ? 0 : LINE_ROWS, 1);
    }
    return 0;
}

/* 0x5c2640 (the sub window Null_sub's PosY in s0 = menu +0xc0 + the cursor row x the row spacing +0x58, before
 * 0x545ac0 sets it; r8 the menu): the picker's window OUR_ROW rows higher, its top on the menu's first row, so its
 * eight rows end inside the menu's ten */
HI_ENTRY(wui_subpos)
{
    const uint8_t *menu = (const uint8_t *)hi[2];
    if (s_pick < 0 || FIELD(uint32_t, menu, 0x98) != 0 || FIELD(uint32_t, menu, 0x9c) != OUR_SUBTYPE) return 0;
    ((float *)(regs - 16))[0] -= (float)OUR_ROW * FIELD(float, menu, 0x58);
    return 0;
}

/* our sub-list with n rows, the cursor on row r */
static void sub_open(uint8_t *box, uint32_t n, uint32_t r)
{
    cursor_setup(box + 0x150, n, 1, 0);
    cursor_mode(box + 0x150, 0);
    box[0x15d] = (uint8_t)r;                             /* the cursor row, as 0x718084 reads it back */
    FIELD(uint32_t, box, 0x84) = r;
    menu_sub(ui_obj(box, 0), OUR_SUBTYPE, n);
    s_help = 0;
}

/* 0x71416c (the box's confirm in state 1: r4 the box, r5 the entry): ours opens its sub-list like 0x714b20 (Manage
 * Equipment) and the frame ends at 0x714298, past GU's cases */
int wui_open_c(uint32_t *regs)
{
    uint8_t *box = (uint8_t *)regs[R4];
    if (FIELD(uint32_t, box, 0x3c) != 0 || !s_count || regs[R5] != OUR_ENTRY) return 0;
    FIELD(uint32_t, box, 0x74) = OUR_CASE;
    FIELD(uint32_t, box, 0x58) = 1;
    FIELD(uint32_t, box, 0x88) = 0;
    s_pick = -1;
    cursor_mode(box + 0x12c, 1);
    sub_open(box, 2, 0);
    menu_sub_flags(ui_obj(box, 0), 1);
    FIELD(uint32_t, box, 0x40) = 3;
    play_se(0, 1);
    logf("wystone ui: open (slots %u / %u)", userinfo() ? userinfo()[SEL_TYPE] : 0, userinfo() ? userinfo()[SEL_TYPE + 1] : 0);
    return 1;
}

/* the picker's cursor on cell (r, c): GU's cursor moves up / down in that column's rows */
static void pick_cursor(uint8_t *box, int c, int r)
{
    cursor_setup(box + 0x150, GRID_ROWS, 1, 0);
    cursor_mode(box + 0x150, 0);
    box[0x15d] = (uint8_t)r;
    FIELD(uint32_t, box, 0x84) = (uint32_t)r;
    s_row = r, s_col = c;
}

/* the picker opens on slot k, the cursor on the slot's stone (none: No Wystone) */
static void pick_open(uint8_t *box, int k)
{
    int t = 0, cell = 0;
    if (!wystone_sel(k, &t)) t = 0;
    for (int i = 0; i < WYSTONE_TYPES; i++)
        if (s_order[i] == t) cell = i + 1;
    s_pick = k;
    sub_open(box, GRID_ROWS, 0);
    pick_cursor(box, cell / GRID_ROWS, cell % GRID_ROWS);
}

/* A on the picker's cell (r, s_col): the slot takes that stone (No Wystone: none) unless the other slot holds its
 * type */
static int pick(int r)
{
    uint8_t *u = userinfo();
    int t = cell_type(r, s_col), ot;
    if (!u) return 0;
    if (t && wystone_sel(1 - s_pick, &ot) && ot == t) {
        logf("wystone ui: slot %u: type %u is the other slot's", s_pick, t);
        play_se(0, SE_REFUSE);
        return 0;
    }
    u[SEL_TYPE + s_pick] = (uint8_t)t;
    logf("wystone ui: slot %u = type %u", s_pick, u[SEL_TYPE + s_pick]);
    return 1;
}

/* 0x7140fc (the box's state 3 before its case switch, r4 the box): our sub-list's update, as 0x718084's: A opens
 * the picker / picks, left / right change the picker's column (no wrap), B goes
 * back (the slot list, then the top list: 0x713db8's path when the case returns 0), else the cursor moves; the help
 * line follows the cursor */
int wui_sub_c(uint32_t *regs)
{
    uint8_t *box = (uint8_t *)regs[R4], *pad = *(uint8_t **)MAIN(PAD);
    if (FIELD(uint32_t, box, 0x74) != OUR_CASE || FIELD(uint32_t, box, 0x58) != 1 || !pad) return 0;
    uint32_t in = FIELD(uint32_t, pad, PAD_TRIG), rep = FIELD(uint32_t, pad, PAD_REPEAT) | in;
    int r = (int)FIELD(uint32_t, box, 0x84);
    if (in & BTN_OK) {
        if (s_pick < 0) {
            pick_open(box, r & 1);
            play_se(0, 1);
        } else if (pick(r)) {
            int k = s_pick;
            s_pick = -1;
            sub_open(box, 2, (uint32_t)k);
            play_se(0, 6);
        }
    } else if (in & BTN_BACK) {
        play_se(0, 2);
        if (s_pick >= 0) {
            int k = s_pick;
            s_pick = -1;
            sub_open(box, 2, (uint32_t)k);
            return 0;
        }
        FIELD(uint32_t, box, 0x58) = 0;
        cursor_mode(box + 0x12c, 0);
        cursor_mode(box + 0x150, 2);
        box_top(box);
        FIELD(uint32_t, box, 0x40) = 1;
        s_help = 0;
        return 0;
    } else if (s_pick >= 0 && (rep & (BTN_LEFT | BTN_RIGHT))) {
        int c = s_col + (rep & BTN_RIGHT ? 1 : -1);
        if (c >= 0 && c < GRID_COLS) {
            pick_cursor(box, c, r);
            play_se(0, 6);
        }
    } else if (s_pick >= 0) {
        if (rep & (BTN_UP | BTN_DOWN)) {
            r = (r + (rep & BTN_DOWN ? 1 : GRID_ROWS - 1)) % GRID_ROWS;
            pick_cursor(box, s_col, r);
            play_se(0, 6);
        }
    } else {
        cursor_move(box + 0x150, rep);
        r = (box[0x15e] * FIELD(uint16_t, box, 0x160) + box[0x15d]) & 0xffff;
        FIELD(uint32_t, box, 0x84) = (uint32_t)r;
        s_row = r;
    }
    help(s_pick < 0 ? slot_text(r & 1, 1) : pick_text(r < GRID_ROWS ? r : 0, s_col, 1));
    return 0;
}
