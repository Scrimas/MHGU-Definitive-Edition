/* wystone_ui.h: the Wystone selection, an entry of GU's Item Box menu (module/wystone_ui.c, notes/apex-wystones.md
 * "Wystone selection UI") */
#pragma once
#include <stdint.h>

/* the loaded character's stone in slot 0 / 1: 1 and *type (WYSTONE_BRACE .. WYSTONE_DRIVE), *level (1 / 2); 0 = no
 * stone (no character, an empty slot, or bytes that are no valid selection) */
int wystone_sel(int slot, int *type, int *level);

/* items.c: the language index (items.c LANGS) of the Lb_ItemBoxMsg GMD the game loaded */
void wystone_ui_lang(uint32_t lang);
/* items.c: the itemData rGUIMessage the game loaded, its strings appended (the stones' names and descriptions) */
void wystone_ui_items(const uint8_t *msg);

/* the language index of wystone_ui_lang (apex_tab.c's texts) */
uint32_t wui_lang(void);
/* the bottom help line shows text until GU sets its own (apex_tab.c) */
void wui_help(const char *text);
