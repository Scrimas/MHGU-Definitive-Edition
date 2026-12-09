# Apex package (Phase 5d / 5b)

Design: notes/apex-wystones.md (decisions at its end). State: IDs claimed, 8 arcs built
(`python3 monsters/apex/build.py`), alias code written but not wired, nothing verified in game.

Unless a line says otherwise, facts below are read in the code or data. "Inferred" marks a strong reading not proven
in code; "guess" marks an unverified assumption.

## IDs (allocations.toml, the 8 apex_* entries, package "apex")
| entry | ID | index | donor (class) | name entry | file IDs | arc |
|---|---|---|---|---|---|---|
| apex_rajang | 0x317 | 151 | 21 (uEm023_00) | 21 | 0x10ac0.. | em023_03.arc |
| apex_deviljho | 0x32b | 152 | 34 (uEm043_00) | 34 | 0x10b00.. | em043_03.arc |
| apex_zinogre | 0x339 | 153 | 44 (uEm057_00) | 44 | 0x10b40.. | em057_03.arc |
| apex_gravios | 0x305 | 154 | 113 (uEm005_00) | 113 | 0x10b80.. | em005_03.arc |
| apex_diablos | 0x307 | 155 | 114 (uEm007_00) | 114 | 0x10bc0.. | em007_03.arc |
| apex_tidal_najarala | 0x344 | 156 | 57 (uEm068_00) | 227 (Tidal's) | 0x10c00.. | em068_03.arc |
| apex_tigrex | 0x320 | 157 | 27 (uEm032_00) | 27 | 0x10c40.. | em032_03.arc |
| apex_seregios | 0x34d | 158 | 62 (uEm077_00) | 62 | 0x10c80.. | em077_03.arc |

- Each has `variant_alias` = its parent's ID (tools/alloc.py: same em, another variant). Its name entry is the
  parent's: GU's entry k = registry index k (module/main.c name_index_c), or the parent entry's. alloc.h gives
  `<ENTRY>_ALIAS_ID` / `_ALIAS_VARIANT`. save = "lease", notes = false; quests: "Quests" below.
- Arc path: GU's loader builds "enemy\\em%03d_%02d" from the ID (registry.md), so 0x3NN loads emNNN_03.arc. This is
  also the core's installed test (module/port.c port_installed).

## Arcs (tools/build_apex_arc.py)
Parent arc + frenzy layer + Apex look (frenzy_arc.build --lv2) + the Apex MEF records 1027 / 1028 / 1030 (group = the
4U Apex em, files 100..102 of the 4U Apex arc) as PEL u list-2 records 4027 / 4028 / 4030 + the AI graft + tuning.
- Own files (own paths emNNN_03, own IDs): MOD + MRL + XFS, PEL u, dttune, cmdtbl; area files 40..43 where frenzy_arc
  puts Heaven's Mount data in (Rajang, Zinogre, Seregios).
- Apex Tidal: PEL u, dtbase, dttune, cmdtbl only (the Tidal port's model already has all six Virus entries and the
  aura).
- Everything else keeps the parent's paths and file IDs. The Tidal port's IDs resolve through its data file, which
  always ships (module/port.c file_id_c).
- The parent's PEL u stays in the arc too: the parent's shell def names it by path.
- 8 arcs, 14.5..17.4 MB, 123 MB in all.
- 4U's Apex arcs equal the base arcs in every shared file. They add renamed motion / sound copies and the group-120
  EFLs. 4U's MEF also has 1031 / 1032 (the base em's files 102 / 103) in every species: purpose not traced, not added.

## em_data (4U Apex vs base, per field)
- HP (etd +0x10 = dttune +0x64): parent x 4U Apex / 4U base: Rajang 4500 -> 5000, Gravios 4400 -> 4800, Diablos
  4500 -> 4186 (4U 4300 -> 4000: the Apex has less), Tigrex 5000 -> 5200, Seregios 4200 -> 4700. Deviljho, Zinogre,
  Tidal unchanged (4U equal).
- etd word 10 (AI distance ranges, dttune +0x7c): Seregios, 20 bytes, applied (dt_convert's mapping).
- Tidal: 4 dttune bytes and 5 dtbase bytes (emd word 20 = dtbase +0x84) applied.
- etd word 24 (12 bytes): dttune +0xb4 by dt_convert.ABSENT's pairing. This pairing is inferred only: GU's block
  matches 4U's in 3..10 of 12 bytes over 11 species, so GU reshaped or retuned it. Bytes applied only where GU still
  holds the 4U base's value: Rajang 2, Deviljho 4, Zinogre 6, Tidal 2; the rest keep GU's.
- Not converted: emd sections differing outside dt_convert's blocks: Rajang word 43 (82 bytes), Deviljho 45 (92),
  Zinogre 45 (14), Diablos 44 (20), Tigrex 45 (24), Seregios 45 (50); Gravios none. Inferred to be part / hitzone
  tables. GU's place for them is not decoded (Phase 5a). The flag-4 hardness records are bodydata's (emd word 8):
  "Hardness" below.
- Gravios / Diablos: dt_convert's output size differs from GU's file, so the HP goes in through GU's loader / writer
  (no other converted byte differs Apex / base there).

## Hardness (bodydata, manifest field 30; build_apex_arc.py hard_bodydata)
4U's Apex bounce reads the hit record's +12 flag 4 (module/frenzy.c header, hardness). GU rebuilt these bodydata files
(new record order, some volumes merged or dropped) and kept the flags only for Gravios, Diablos and Rajang. 4U marks
hardness per volume, not per part, so each GU record takes the flag of the 4U Apex em's record with the same volume in
the bind pose (model space; GU's and 4U's twins match to 0 units, Zinogre's three lower-leg records to 5 units).
Skeletons: Rajang, Tigrex, Seregios, Gravios, Diablos identical bone for bone (ID, parent, local position); Deviljho
(20 of 36) and Zinogre (16 of 44) differ in local positions only, the records' model-space volumes still match.
| Apex | 4U hard records | GU records flagged | own file | 4U hard volume GU dropped |
|---|---|---|---|---|
| Rajang | 4 (arm / leg capsules, parts 5 / 6) | 12..15 (GU's own flag on 11, the body, cleared) | em023_03 | - |
| Deviljho | 18 | 0..4, 6..9, 11..17, 28, 29 (GU had none) | em043_03 | - |
| Zinogre | 11 | 0, 1, 6..12 (GU had none) | em057_03 | 4U 5, 8 (b16-17, b20-21) |
| Tigrex | 24 | 24 (GU had none) | em032_03 | - |
| Seregios | 16 | 16 (GU had none) | em077_03 | - |
| Gravios | 21 | 20, as GU's | none | 4U 3 |
| Diablos | 12 | 12, as GU's | none | - |
| Tidal Najarala | 18 | 4U's: the port ships 4U em093's file, the same 18 as em120's | none | - |
The exact record lists are in each emNNN_03_manifest.json's notes.

## AI (tools/apex_ai.py, list: notes/ai-review.md)
- 4U Apex = the base's table read for the Apex em: op 0x91 blocks `91 00 BODY 91 02 ELSE 91 ff` (no case, never
  nested) and op 0x46 cases of the Apex em itself (112, 114, 115, 119, 120, 121, counted).
- GU's op 0x91 is an em switch (black_gravios notes; module/frenzy.c frenzy_op91). A grafted 4U block is a switch
  without a case, so GU runs ELSE until the core's op 0x91 hook answers the Apex test.
- Result: same 41 scripts (GU = 4U base: the Apex view taken whole), grafted 7 (GU changed the script, the blocks
  placed by unique anchors), by hand 4 (Zinogre), placed 7 (anchored in GU's normalised script: one-sided or
  whole-block anchors, the Apex em cases of Zinogre g0 s0 / Gravios g0 s2; among them the combat selectors Diablos
  g0 s3 and Tigrex g0 s6, whose Apex branches were unreachable before), module 4 (g21 s0 of Zinogre, Gravios,
  Diablos, Tigrex: 4U's group 21 = the Apex action, absent from GU's 21-group tables, run by module/frenzy.c
  ACT_APEX), review 12 (GU's body kept: 10 scripts GU emptied to `a6 ff`, Rajang's area script g0 s8, Seregios'
  rewritten selector g0 s13; reasons in the list). Diablos' Apex blocks call g1 s50 (15 scripts), which GU emptied
  (`a6 ff`): with it she never dived and 7/50 (= 7/16, the emerge) started on the surface, sinking into the ground
  (retest 2026-12-08). 4U s50 = s11 (the dive) byte for byte but 6/31 / 6/30 for 6/20 / 6/0 (0x8d04cc's second
  argument, which only gates the 0x8d607c sand burst, not ported: module/apex_acts.c), so her Apex parts call s11
  (build_apex_arc.py STAND_IN). Her g5 s1 block calls s21, which GU changed, as its ELSE does: no difference.

## Engine side (module/frenzy.c, module/build.py)
1. Wire `apex_alias_setup` (monsters/apex/module/apex_alias.c: mid hook at 0x6FB48, returns 0; r5 = this, the ID
   already at +0xb5f0): rec+0xb5f5 = the parent's variant for the 8 IDs.
2. Done in the AI build: GU Gravios' table em005_00 holds GU 0x91 em switches (g0 s2: case 5 = Gravios; g1 s0 s6 s8
   s65 s74 s75 s78 s79: case 4 = Basarios; all with an else, scanned). They are resolved to em 5 in Apex Gravios'
   table (apex_ai.gu_em_resolved). GU's semantics from 0x852bc -> 0x8e144 kind 0 / 0x8e044: cases in order, value
   byte == em, else the else body. The build asserts that every op 0x91 left in the 8 Apex tables is a 4U Apex block
   (no case). The other 7 parent tables hold no 0x91. GU's 0x92 (variant) switches stay: they read the alias variant.
   Open decision: Zinogre's em057_00 holds `92 01 03` variant-3 cases (GU's Apex Zinogre leftovers, in g0 s12 s13,
   g1 s18 s19 s20 s31 s57 s74 s80, g8 s0; g1 s18 s19 s74 are replaced by 4U's Apex view, the rest stay GU's) that
   the alias (variant byte 0) never takes. Whether to resolve them to variant 3 in the Apex table is not decided.
3. Apex rows (frenzy_apex) for 0x317 .. 0x34d; MEF 1028 = PEL u record 4028 in every Apex arc (1027 / 1030 too).
4. The rec+0xb5f0 users of the 8 classes (scan of every load of the full ID): uEm004_00 slots 123 / 124 (0xd317c4 /
   0xd317f4: ID 5 -> Gravios' per-frame slots 288 / 289, 4 -> Basarios', else nothing) is the only compare with a
   parent's ID; apex_alias.c apex_gravios_s123 / _s124 send 0x305 to Gravios' (MID_EXIT). Others: Deviljho 0xe869b8
   compares with 0x2c (not its own ID). Framework paths the classes call: 0x9d4f4 / 0xac0ec pass the ID to the break
   list / item drop (rewards keyed by 0x3NN), 0xabe08 / 0xac0ec compare with 0x439 / 0x43c / 0x44f (other species).
5. Apex Rajang's boulder (7/77 -> 7/78 -> 1/60..1/62, none in the 2026-12-08 retest): a shell, not an EFL unit (C).
   4U slot 47 0x73825c: 1/60's start sets the rock kind W+0x15 = 3, 1/61's posts the rock shell of that kind
   (0x66238c -> 0x660e88 message 27, ctor 0xc7b230) at joint 8 + (62, -135, -378). GU's slot 129 0xde5384 kept only
   1/57's post (row 170) and stores kinds 0..3 at 1/54 / 1/55 / 1/56 / 1/63, so nothing posted it. 4U's kind 3 is
   em112_003, a plain rock; GU's kind 3 is GU's own lava rock, which GU's AI (g1 s28) starts as 1/63 on the Volcano
   (stage 8) areas 4 / 5 / 7 only, 1/54 (kind 0, 4U's base rock) elsewhere (dump/efxpreview/rajang_rock_kinds.png).
   apex_shells.c apex_rajang_rock starts his 1/60 as that same pick and 1/61 as 1/57, marked so the post takes his
   copy of em023_00_shell22 (tools/rock_apex.py, file 0x10ad1) held at 4U's joint 8 (left wrist) instead of GU's
   1/57 joint 12 + (10, -90, -15). The offset is joint-local (C: 0x40be20 / 4U 0xc79b04): 4U's (62, -135, -378) fits
   em112_003, about twice GU's rock, which floated about 130 units off his hand there (2026-12-08 retest;
   dump/efxpreview/rajang_rock_hold.png, tools/study/rockhold.py), so his is (30, -113, -160): 4U's line, the hand as
   deep in the rock as GU's own 1/57 hold (S). Deviation (S): em112_003's own model (no GU file) is drawn as GU's
   kind-0 rock. em112_000's grey model is not the boulder (4U preview: dust): issue #6's rule hides it again.

## 11453 (Tidal package) as Apex Tidal when the apex package is installed
Built: allocations.toml upgrade_in, main.c. 11453 names Najarala 0x44, swapped to Tidal 0x144 at spawn (main.c
standin_swap, allocations standin_id), then:
- allocations.toml, apex_tidal_najarala: `upgrade_in = [11453]` = quests of the alias parent's entry (another
  package) whose boss of the alias ID becomes this entry while it is installed (checked by tools/alloc.py; its header
  emits PORT_UPGRADES {quest, alias ID, upgraded ID}).
- main.c standin_swap: after the swap to 0x144 in 11453, 0x344 if the apex entry is installed (port_installed: its
  arc). em_arc_request also requests em068_03.arc when 0x144's arc is requested in 11453 (the quest is known at
  every GU arc request: main.c em_arc_request_c). hunt_all_slot counts it through the same swap.
- The frenzy row of 11453: { 11453, 0x344, 9, 0 } (4U m11022: Apex Tidal state 9, its only boss, per
  dump/frenzy_quests.csv), only met while 0x344 runs (quest_state matches the ID); to add in module/frenzy.c.
- The Tidal package: its module's `IS_HER` tests (em068_01.c, em068_01_fx.c: EN_ID == 0x144) accept 0x344 too, so
  her 4U code runs for the Apex (done, with a second b0gate port em068_03_b0port). No quest file change (the stand-in
  stays 0x44); the package's 11453 text may stay.
- Stat rows: 4U's Apex Tidal HP = Tidal's (4850 both), so 11453's rows stand.

## Quests (tools/build_apex_quest.py; built, not verified in game)
15 quests (1001 Everwood waits for its map), built by the frenzy package's builder
(shared/frenzy/tools/build_frenzy_quest.py build) with the Apex additions.
- Each is in the `quests` of its first Apex boss' entry (quest_append); a second Apex boss / Apex intruder is
  guest_in (1065: Apex Seregios, Apex Deviljho).
- Records name the parent (standin_id = the parent's GU ID), swapped to the Apex at spawn (main.c standin_swap). Hunt
  targets and subquests name the Apex ID (the tally compares the killed ID).
- Stage aliases: Apex Zinogre [24, 30] (Heaven's Mount), Apex Rajang / Tigrex / Seregios [26, 28] (Battlequarters).
  tools/alloc.py lets entries of several packages share one map's alias.
- The package requires frenzy, heavens_mount, battlequarters.

| GU | 4U | stage | board | boss (state) | rows HP / atk / other (base; 4U ratio over) | subquest |
|---|---|---|---|---|---|---|
| 1065 | 1028 caravan 10* | Arena 9 | village 10* G (5) | A.Diablos 22 + A.Seregios 22, A.Deviljho intruder 9 (100 %) | 40/106/83, 40/107/83 (q1044's two-boss rows; 0.63 / 1.17, 1.21 over 1024 / 1011, floored); Deviljho q1040 68/103/91 | hunt A.Deviljho |
| 11391 | 11017 G3 | Heaven's Mount 24 | G4 | A.Zinogre 9 | 85/107/87 (q11409's single rows; 1.19 / 1.22 over 10903) | wound front leg (3) |
| 11392 | 11019 G3 | Battlequarters 26 | G4 | A.Tigrex 9 | 90/111/87 (q11405; 1.11 / 1.44 over 60229) | sever tail (7) |
| 11393 | 11020 G3 | Dunes 5 | G4 | A.Diablos 9 | 85/106/87 (q11406; 1.19 / 1.19 over 10920) | sever tail (7) |
| 11381 | 11021 G3 | Primal Forest 13 | G4 | A.Gravios 9 | 85/107/87 (q11409's single rows; 1.19 / 1.22 over 10904) | wound chest (3) |
| 11382 | 11027 G3 | Dunes 5 | G4 | A.Seregios 9 | 96/107/87 (q11403; 1.19 / 1.22 over 10901) | leg claw (3) |
| 11383 | 11028 G3 | Battlequarters 26 | G4 | A.Seregios 9 | 98/107/87 (q11403; 1.22 / 1.22 over 10901) | horn (1) |
| 11384 | 11031 G3 | Ancestral Steppe 11 | G4 | A.Rajang 9 | 80/97/87 (q11409; 1.09 / 1.00 over 60204) | horns (1) |
| 11385 | 11032 G3 | Battlequarters 26 | G4 | A.Rajang 9 | 82/97/87 (q11409; 1.11 / 1.00 over 60204) | tail (2) |
| 11386 | 11037 G3 | Arena 9 | G4, type 5 waves 1/2/1/1 | Tigrex 1; Zinogre 1 + Brachydios 1; Gore Magala; A.Seregios 9 | 65/115/87 (Tigrex over 11016); every other boss the Tigrex's rows with its 4U attack ratio ('wave': 4U gives all five HP row 37 / other 87, attack 117 / 107 / 107 / 117 / 117): Zinogre, Brachydios 65/105/87, Gore Magala, A.Seregios 65/115/87, no floor at their own G4 records (decision) | none (hunt all) |
| 11387 | 60225 DLC | Arena 9 | G4 | A.Gravios 9 (size 50 %) | 87/107/87 (q11409's; 1.23 / 1.22 over 10904) | wound head (1) |
| 11388 | 60244 DLC | Arena 9 | G4 | A.Rajang 9 | 78/97/87 (q11409; 1.06 / 0.30 over 60204, attack floored) | topple while mounted (9) |
| 11389 | 60246 DLC | Arena 9 | G4 | A.Diablos 22 | 74/97/87 (q11406; 0.95 / 1.00, floored) | none |
| 11390 | 60247 DLC | Primal Forest 13 | G4 | A.Deviljho 9 | 112/120/91 (q11410; 1.92 / 1.75 over 60226, Deviljho's only plain G quest, a two-boss one) | deliver |
| 11394 | 11018 G3 | Sunken Hollow 13 (alias) | G4 | A.Tigrex 9 | 89/111/87 (q11405; 1.09 / 1.44 over 60229) | wound head (1) |

- 11394 is apex_tigrex's, on another map than its stage_alias (Battlequarters, 11392): allocations.toml quest_maps =
  [[11394, "sunken_hollow"]] (the package requires sunken_hollow), read by module/port.c port_quest_stage for
  port_running_stage, stage_alias.c's stage names and port_quest_present. Design decision: a per-quest map in the
  core instead of an owner-entry workaround.
- Engine rows: module/frenzy.c s_quests (the Apex IDs, 11386's frenzied GU-native bosses, 11453's Apex Tidal, the two
  intruder upgrades below).

### Apex intruders in other packages' quests (optional, like 11453)
allocations.toml upgrade_in also takes a GU-native alias parent (any quest of another package's entry naming it;
tools/alloc.py). main.c standin_swap upgrades that ID directly in a port's running quest (no stand-in), and requests
the arc only once the quest is known (a GU parent's arc is in GU quests too).
- 11138 (Desert Seltas, 4U m10805): its shipped GU Rajang intruder (slot 2, 71/94/86, GU's +0xCC timing) becomes Apex
  Rajang 0x317 while apex is installed, state 20 (s_quests { 11138, 0x317, 20, 3 }). No quest file change
  (byte-equal).
- 11430 (Black Gravios, 4U m10923: Iodrome 50 / Azure Rathalos 30 / Apex Seregios 20 at 30 %): slot 3 = Seregios 0x4d
  (GU G4 intruder rows of q11464 slot 2: 62/97/87), weight 20, chance 21 % (kept share 70 / 100); apex_seregios
  upgrade_in + upgrade_only [11430]. With apex: swapped to 0x34d, state 20 ({ 11430, 0x34d, 20, 4 }). Without it the
  core takes slot 3 out of the roll (main.c port_upgrade_strip from frenzy_subq_init, before GU's roll 0x3acaa0 in
  the objective init: weight 0, chance 21 -> 15 = the Iodrome-only build, asserted by the builder). Its record stays
  a GU Seregios and is never picked. Not checked: whether GU preloads its arc (GU's own, so no missing-arc risk) or
  shows it anywhere.

### To verify in game
Each Apex boss spawns as the Apex (em_create log 0x3NN); its state (9 / 22: the Apex at spawn / after the countdown);
the hunt / subquest clears on it; 1065's guests (Seregios, the Deviljho intruder); 11386's waves and its hunt-all
clear; 11138 / 11430 with and without apex (log line "intruder slot 3 (4d) out" without); the Battlequarters quests
(start area 0; Gogmazios' stage code on m28). Area moves there: none, a DEVIATION the user chose (2026-12-06, "die
map fassen wir nicht an"): 4U moves Apex Tigrex / Seregios / Rajang between its areas 2 and 3 on m19, but the alias
has 4U's areas 0, 1 and 3 only (maps/battlequarters), so 4U area 2 and its moves would need a map rebuild; their arcs
carry no map-26 area data, and a GU class without a map's area data never starts a move (C, the 11396 Tigrex log),
so they stay in the area they start in; Apex Zinogre on Heaven's Mount (area data from frenzy_arc).

## Rewards (tools/items_apex.py; static checks only)
- Items: 4U 1646 Zenith Wyvern Gem / 1647 Zenith Wyvern Gem L -> GU 3079 / 3080 (placed after the frenzy package's
  Wystones), appended by apex_rajang (the package's first entry; all 8 data files ship in core): DUMMY template + 4U
  rarity 8 / 9, icon 28, colours 5 / 10, sell 5000 / 6000, buy 50000 / 60000, GU category 9 (the same-icon
  materials' rule). Text: 4U's five; Chinese lang/zh_*.toml itemData.6128..6131 (this project's: GU's 龍玉 / 大龍玉
  + 極限).
- Gems = the 4U Apex ems' break group 1: the core's crystal entry of an Apex ID rolls it (frenzy.c
  frenzy_crystal_group, frenzy4u.py frenzy_apex crystal): Gravios / Tidal 85/15, Diablos / Tigrex / Zinogre 60/40,
  Rajang / Deviljho 10/90 (guess); Seregios 60/40 (guess), 100 % Gem at High.
- Breaks: BUI4 (G; guess) for all 8, BUI2 (High) for Seregios, from the 4U Apex em's groups mapped to the parent's GU
  conds (items_apex.py SPECIES; checked against the 4U base em's groups by item names, the Tidal port's layout for
  Apex Tidal). Capture = cond 10 (group 0) through GU's break list.
- Carves: hagi s4 (s2 for Seregios too) = the 4U Apex body / tail / shiny tables in the parent's layout (matched by
  items); s0..s3 GU's filler; Zinogre's GU-only kind-4 Fulgurbug table left out (as Stygian's). Own files under
  emNNN_03 paths (build_apex_arc.py OWN_ORDER 46..50).
- Other items: every other 4U item by its English name; T.Najarala Piel / Cortex / Splasher = the Tidal port's
  3048..3050. 4U 1538 Twisted Stouthorn (Apex Diablos' horn break, 82 %; GU has no item of that name) -> GU 3081,
  appended like the gems: 4U rarity 8, icon 10, colour 11, sell 7200 / buy 72000; text 4U's five, Chinese
  lang/zh_*.toml itemData.6132 / 6133 (this project's: GU's 彎曲角 + 剛角).
- 11453's Apex Tidal (0x344) gets these through its ID (items.c bui_record_c, the em068_03 arc's hagi).
- To verify in game: an Apex G quest's reward screen (break rewards per part, capture, a gem line), carving body /
  tail, shiny drops; 11453 with the apex package installed.

## Not verified in game
The Lv2 look and the Apex effects 4027 / 4028 / 4030 (visual); the alias (each class runs its parent's code: Diablos,
Gravios, Tidal first); the grafted AI (an Apex picks its Apex attacks only while Apex); HP; that GU's own monster of
the same species beside an Apex still looks and acts as GU's (own paths).
