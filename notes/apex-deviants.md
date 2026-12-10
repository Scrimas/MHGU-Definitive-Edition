# Apex Deviants

A non-4U addition: GU's 18 Deviants in 4U's Apex state, in quests of their own under a red "Apex Deviants" category
of the Hub quest counter (between G Rank and Special Permit). Three levels per Deviant, matching its Special Permit G2,
G4 and EX quests: each unlocked once that permit quest is cleared, with that quest's rewards. Each is a new quest
(own text, map, time limit and conditions) with one Apex Deviant alone, free of permit tickets.
Nothing here is 4U behaviour; the frenzy engine (module/frenzy.c, notes/frenzy-apex.md) supplies the Apex state.

C = read in code / data, S = strong, G = guess. GU = MHGU 1.4 main offsets.

## Quest IDs

ID = 2000000 + the matching permit quest's ID: Redhelm Arzuros' G2 quest (matching 40112) is 2040112
(q2040112.arc, questData_2040112). Every digit GU reads gives the source quest's line, level and category:
- Millions digit (C): 0x3b9870 `id / 1000000 % 10 == 1` = event quest; the other millions-digit tests compare with 1
  too. 2 is no event.
- 0x3ae634(flags *, star *, id) (C): bit 1 = id < 1000000, bit 2 = id in [1000000, 2000000), bit 4 = id % 1000000 <
  100000 (hunter), bit 8 = Prowler; category flags from table 0x162a820[(id % 100000 / 10000) ^ 8] (mask 0x1f03), 0x100
  for digit 4. An Apex ID gets bit 4 and the permit flag, neither bit 1 nor bit 2; the callers test bits 2, 4, 8 only.
- The category table's other readers are the star counters 0x3b1b90 / 0x3b1e24 / 0x3b1fd0 (flags 0x20, bit 2, 0x40
  with bit 1 clear): none counts permit quests (C).
- Loader filter 0x3b8090 (C): digit 4 passes with line <= 18, level <= 16, the millions digit != 1 and 0x3b9e50 == 0;
  0x3b9e50 is the hub G-rank test (digit 1 only), 0 for any permit ID.
- Constants (S): the 104 uses of 1000000 are GUI sequence IDs (0xf4240 + n, passed to 0x56e538 / 0x56e530),
  microsecond conversions and 0x3ae634; the 18 of 40000 / 50000 are value clamps, structure inits and time maths. None
  compares a quest ID.
- File names take 7 digits (module/port.c questData_%07d, tools/board_order.py q%07d.arc, C).
- Not 5DDLL: the loader filter drops digit 5 and the category table has no entry for it (C).

The mod's own code treats IDs from 20000 on as GU's events (module/quest.c REGULAR_MAX: our_quest(), tour_board_c):
an Apex ID needs its own test before those lines. Their quest_group entries go after every entry of the appended
block (registry order, indexes never move, quest_group_append). 1509 GU entries plus the mod's stay far below the
4096 bits of the cleared / failed maps (C).

## Permit lists (board_put)

0x3bb318's permit case (0x3bb614.., C): line = ID / 100 % 100, level = ID % 100; the line's list is the quest manager
+0x1b4 + 64 x (line - 1) (16 u32), its count the u16 at +0x1b8 + 2 x (line - 1); an ID already listed is skipped, a new
one appended while the count is <= 15. An Apex ID differs from its source, so GU would append it: dropped on lines
01..12 (16 quests each), listed on lines 13..18 (6 each), in GU's own Special Permit screens.

So tour_board_c (board_put's entry hook; a nonzero return goes back to GU's caller, build.py trampoline `bxne lr`, C)
files an Apex ID into a table of its own (18 x 16 IDs, 18 counts, compact per line: G2, G4, EX) and returns 1, before
its `id >= REGULAR_MAX` line.

## Permit screens

- Readers (C): the list accessor 0x3bc9e0 (+0x1b4 + 64 x line, 0 for line >= 18) is called by the quest list
  0x54c130, 0x54cb3c, 0x54cf10, 0x54d030, 0x54d7b8, 0x54d9ec, 0x54db40 and the counter's 0x783074, 0x783fb0; the counts
  +0x1b8 (u16[18] inside the manager, no pointer) by 0x54d9ec, 0x783074, 0x783fb0 and board_put.
- Apex mode (quest.c apex_dev_mode): +0x1b4 points at our table and the 36 count bytes hold ours; off puts GU's back.
  On when the Frenzy row is confirmed; off when the counter's category menu draws (0x616164), at the accept right
  after the ticket cost is read (0x784fd0), when a board pass puts its first quest (tour_board_c), and before each
  of GU's frees of the list block (C: 0x3b63cc in 0x3b62d8, 0x3b6710 in 0x3b651c, the pass 0x3ba8fc (hook 0x3ba900),
  `ldr r1, [r4, #0x1b4]` then the allocator's vtable +0x34). Without the last two, a quest accepted from an Apex list
  left it on, the departure's release 0x3b651c freed our static table and the "Resource" heap's lock word became
  0x41848000: the game froze at departure (C: gdb on the frozen MHGU Recomp, 2026-12-09).
- Screens with the Frenzy look (module/apex_tab.c s_look, from the Frenzy row to the category menu): red
  "Apex Deviants" headers on the Deviant and quest lists, their ticket parts hidden, "Apex Deviants" on the quest
  card; the parts and hook sites are listed there.
- Deviant rows (C): 0x783fb0 lists a line when its first listed quest is available, 0x54af8c(ID, 0xff, 0): not an
  event (0x3b9870), then 0x3b2174(ID) == 1, then the pair table 0x162cde4 with save bits +0x35d4 (an ID not listed
  there is available). 0x3b2174 = the mod's quest_unlocked_c (mid hook 0x3b2194): for an Apex ID, cleared
  (0x523da4(save + 0x42c, source ID)) (S). A Deviant's row shows once its G2 permit quest is cleared.
- Permit tickets (S): the save byte +0x51 + line (0x525e38, signed, capped at 99). The list greys a quest whose cost is
  above it (0x54cb3c, +0x114c); accepting from the permit list (0x784e94, list mode +7 == 0x11) takes the cost
  (0x525e98) and keeps line and cost at manager +0xd78 / +0xd76; 0x3c1244 and 0x3c7234 give it back on some quest
  endings (0x525e44). The cost is record +0xdf (0x54cf10 through 0x3b9fd4 = 0x39b848(res, 0); the list screens
  0x54c778 / 0x54cd28 / 0x54d570 / 0x54d8e4 / 0x54dbc0 read the same byte) = file byte +0xD5 (C: the quest list's
  "Req." column showed 8 / 9 / 10 on the Apex quests built from 41812 / 41814 / 41816, their +0xD5; 0 on regular
  quests; 1, 3, 5, 8, 8, 9, 10 on permit levels 1, 5, 10, 11, 12, 14, 16). The builder sets it to 0 (decision 8).
- Index mismatch (C): the list functions (0x54cb3c, 0x54d030) read a line by compact position, the accept / refund
  cost 0x54cf10(line, ID % 100 - 1) by level (minus 10 on lines 13..18). GU's lists keep both the same; a compact Apex
  line does not: 2040112 reads index 11 (lines 01..12) or 1 (lines 13..18), not 0. Ways out:
  a. Apex quests take no tickets: cost 0 in their questData; the wrong slot then holds cost 0 as well.
  b. They take their source's tickets: an Apex-mode hook on 0x54cf10 (level 12 / 14 / 16 -> position 0 / 1 / 2).
  c. IDs whose last two digits give the position (01..03, 11..13 on lines 13..18): no hook, but the ID no longer
     names its source.
  Chosen: a (the maintainer, 2026-12-09). Apex quests take no tickets: their +0xD5 is 0 (build_quests.py), so
  whichever slot the accept reads holds 0 too.

## Counter category

- GUI (C): GUI\05_meeting_p\count\counter (village\common_<lang>.arc, 63 instances; HD UI 2.4.5 ships the same
  bytes). The category menu's draw 0x616164(panel, cursor, enabled[5], kind[5]) fills elements 8..12 (0x163525c) =
  Anm_list_v00..v04. The rows are self-contained tabs Anm_list_v00..v07 (elements 8..14, 24), PosY 0, 50 .. 350,
  which the quest list fills up to 8: a sixth category row is Anm_list_v05 (element 13), no window to grow. A kind
  0..5 (builder below) picks the row's colour sequence (0x1635270: blue, blue, navy, Yellow, Green, pink; DISable
  0xf426e when not enabled) and its label (GU's message tables, 0x1635294 / 0x16352a0); kind 6 hides the row. The
  cursor's row is moved by -32.0 (0x545a40). The same draw hides elements 13, 14, 24 (Anm_list_v05..v07), 26 and 35.
- Red: the file's own sequence 0xf4243 "Red", one of list_L's 9 (blue, Red, Yellow, Purple, Green, DISable, Olive,
  navy, pink; C: its animation record), used by no GU category row. Purple 0xf4247 until 2026-12-10: the Events
  tab's colour (the maintainer).
- Builder 0x783074 (C): 5 slots (enabled +0x11a8, kind +0x11ad: 0 Low Rank, 1 High Rank, 2 G Rank, 3 Special
  Permit, 4 the village submenu, 5 Hunt of the Day, 6 empty; the confirmed row +0x11b2), the cursor +0x134c set to
  the row count (0x54edec at 0x78381c; row = +0x135a x +0x135c + +0x1359). The Hub's slots: Low, High, G (once
  unlocked), Special Permit, Hunt of the Day; the village's have no Special Permit.
- Readers by cursor row (C): the input 0x7838c0(menu, menu + 0x3c) (help line 0x65e5bc(4, 1, 1, u16 0x1650a14[kind]
  [!enabled], 0, 0) on entry and on each move; confirm (pad 0x2000): not enabled = SE 3, else by kind +0x59 = 0 / 1:
  0x508924 / 2: 4, +7 = 3: 17, 4: 14, 5: 19, SE 154; back 0x4000 = SE 2), the confirm 0x781ffc (+0x11b2 = row, then
  the case by kind[row]: 3 = state 10, 0x783fb0) and the draw. The arrays touch (kind follows enabled, +0x11b2
  follows kind): no room for a sixth row in them.
- Built (module/apex_tab.c): with the package's quests installed, GU's counter.gui and a Special Permit slot, the
  builder's cursor setup (0x78381c) gets one more row and a row -> slot table of our own, the Frenzy row before
  Special Permit (after G Rank; after High Rank before G is unlocked). The input and the draw are ours while those
  rows are on (GU's code per row; the Frenzy row is Special Permit's flow, 0xf4243 / 0xf426e and our label and help
  line); the confirm (0x782018) hands GU the row's slot, and on the Frenzy row turns Apex mode on. Its row is
  enabled when a Deviant's list has its first quest available (GU's test for a permit line).
- Not covered: a builder run in Apex mode (going back from the lists, if GU rebuilds there) counts Special Permit's
  lines from ours. A Deviant's Apex list opens with its G2 permit quest cleared, so GU's Special Permit is enabled
  either way (S).

## Solo stats

The boss records of the permit quests (questData +0x64, 13 bytes each: vital / attack / other table at +5..+7,
difficulty +8; tools/quest4u.py) for levels 11..16 (C):
- Solo quests below EX take difficulty 1 and climb one ladder of vital / attack / other rows: 65/85/86, 67/92/86,
  71/97/87, 74/102/88, 78/107/92, 81/110/93, 83/114/94, 100/114/97 (line 11's G4).
- A quest with two or three bosses takes difficulty 0 and lower rows (G2 pairs of the same Deviant: 50..57 / 58..68
  vital).
- EX (level 16) is solo everywhere, difficulty 0, vital 95..135.
- Time limit 50 minutes on every one of them.

The 54 matching quests: 34 solo, 20 with more bosses (rebalanced as solo quests): G2 of lines 01..07 and 11..15, G4
of lines 04, 08..10 and 15..18. A rebalanced quest's rows can come from the line's own ladder (the step after its
previous solo level): to be settled with each quest's setup.

## Quest setup (shared/apex_deviants/quests.toml)

The maintainer's choices of 2026-12-09: a new map, title, client and description per quest; time limit 50 / 40 / 30
minutes and carts 3 / 2 / 1 at G2 / G4 / EX. GU facts behind the setup (C):
- Carts (+0x17) in GU: 3 on 1771 quests, 9 on 60, 1 on 18: exactly one per Deviant, its solo G quest (G2, G3 or G4).
  No GU quest has 2.
- Time limits: 50 minutes on 1788 quests, 35 on GU's "Advanced" village quests and a few key quests, 30 on 3, 15 on
  the challenge quests.
- Start (+0x15): 0 on every arena; 0 or 1 on field maps, where GU's multi-boss permit quests take 1 and its solo ones
  0. Every Apex quest takes 0, as GU's solo permit quests (base camp: S).
- Maps: on a field map the Deviant's own arc has area data (its map_info block and area_link records, without which
  a monster cannot move between areas: tools/routes_hm.py; C, checked for all 36 field-map quests). Arena-type maps
  (one area) have none for any monster, the permit EX quests' arenas included. Elderfrost's covers maps 3 and 14
  only: its G4 is on the Arctic Ridge by day, not on the Ruined Pinnacle of GU's challenge quest 90032 (the
  maintainer, 2026-12-09), and its EX on the Forlorn Arena (base Gammoth's start there): no Apex quest goes to Castle
  Schrade (the maintainer). Crystalbeard's EX is on the V. Slayground, an arena only base Uragaan uses in GU (S).
- Solo rows for the 20 multi-boss sources: vital on GU's solo ladder at the line's level (between its two solo
  quests, one step per level past the last, at most 83), attack / other of the source's stronger Deviant record,
  difficulty 1 as every GU solo quest below EX. Their HP: 2.23 .. 2.65 x against 1.6 .. 2.4 x per boss in the source.
- Objective, failure, subquest and small-monster lines come from GU's own quests (7 languages); only title, client
  and description are new text (lang/<code>.toml [quests] for the other 6 languages, keyed on the built English).

Built by shared/apex_deviants/tools/build_quests.py (its docstring: every byte's source). GU facts it rests on (C):
- GU's failure line follows the objective type and the carts: one line on its 3-cart hunts (1023 quests, no count
  named), one on its 1-cart hunts (17, one faint named), one on its 3-cart captures (77). A 2-cart quest takes the
  3-cart line.
- The 8 sources with a second species carry a subquest on that species (a break, type 8): dropped with it, as GU's
  solo G4 / EX permit quests have none. The two-Deviant G2 sources' "topple it while mounted" (type 9) stays.
- Every EX permit quest has an empty supply box and questPlus 0000. GU's Castle Schrade quests (Fatalis only, outside
  the challenge quests) turn the Dragonator on (questPlus 0034 / 0035: mIsGekiryu 1, reuse 600 s).
- A quest resource name (setEmMain, emSetList, rem, supp) holds one content over all of GU's quest arcs, so the
  builder reuses GU's names. GU's challenge quests 900NN use set names of other stages (90032 on the Ruined
  Pinnacle: b_m09em001_00) and are left out of every search.

## Music

The maintainer's rule (2026-12-09): 4U's Apex theme while the Deviant is Apex, GU's Deviant theme while it is
weakened. The engine gives it as is (C, module/frenzy.c): frenzy_bgm answers bgm_Perfect for pose 8 / 9 (Apex) and
nothing for pose 0, which apex_weaken sets, so GU's own theme pick runs again (0x4e60d4, every frame), and for a
variant-4 monster that is the Deviant theme bgm_em_Named (notes/frenzy-apex.md "Music"). The Apex theme is in the
frenzy package's STQR, so the package requires frenzy (and with it frenzy's maps): a shared package requiring another
is installed with that one's own requires (installer manifest.rs closure). Untested in game.

## Per-Deviant data

Registry pair table 0x1597ea4, DTI 0x1731e2c, files manifest 0x1732a68 (C). Motion numbers are GU's (bank << 8 |
index).

### Classes and files

No Deviant has a class of its own (C): each runs its base's class, which tests the variant byte this+0xb5f5.
Rustrazor's uEm020 constructor calls uEm019's (0xdb7070), so Ceanataur's class derives from Daimyo's (C). Registry
flags equal the base's except Thunderlord (0x4c0201, base 0x440241) and Hellblade (0x4c0001, base 0x440041) (C).

A Deviant owns (C): its models (body, tail, the head of Uragaan and Diablos), XFS, motion bank 9 (emNNN_04_9), sound,
effect lists, psl _9, shell arc, attackdata (records from 1000), hitsize, bodydata / cambodydata, dtbase / dttune /
dtbparts, area files and hagi. It shares with its base (C): motion banks 0..5 (except Stonefist's own bank 3, the
Dread Raths' own bank 4 and psl 22; Nargacuga's bank 1 is Tigrex's for base and Deviant alike) and the AI table
(cmdtbl), except Glavenus, Malfestio, Mizutsune and Astalos, which have their own. Both Raths, all variants, use
em001_00_cmdtbl.

### AI

No Deviant's AI table holds a 4U-style Apex block (C), so an Apex Deviant runs GU's own AI with the Apex state (aura,
hardness, the Apex roar), without Apex-only moves. em001_00_cmdtbl holds 21 GU op 0x91 em switches (cases 1, 2; C), and
frenzy_op91 enters any `91 00` while the monster is Apex (C): on an Apex Dreadqueen or Dreadking it would skip the
Rath branches (S). The hook must leave Deviants to GU's switch (or test as monsters/apex/tools/apex_ai.py blocks()
does: a `91 00` followed by `91 01` is GU's). No other Deviant table has op 0x91 (C). Every table has op 0x92 variant
switches (1..43); Snowbaron, Stonefist and Deadeye have no case 4 and take the else branch (C).

### Roar (the Apex roar row)

Bank 0 is the base's in every Deviant (C), so a base's existing row carries over motion for motion: Grimclaw =
s_apx_tigrex, Thunderlord = s_apx_zinogre, Bloodbath = s_apx_diablos, and the base rows of the 4U species. GU's roar
per class (motion, flags, blend, frame; frame = the roar record's attack frame, S):

| Deviant | GU roar | motion / flags / blend / frame | variant-4 code in it | mark |
|---|---|---|---|---|
| Grimclaw | 0xe26174 | 0x1a / 0x11 / 12 / 132 | none | C |
| Thunderlord | 0xef45e0 | 0x314 / 0 / 4 / 66 | attack record 1004 | C |
| Bloodbath | 0xd3a748 | 0x4 / 0 / 10 / 110 | a motion speed from actiontune (value not resolved) | C |
| Dreadqueen, Dreadking | 0xcf5f64 | 0x4 / 0 / 10 / 110 | none | C / S |
| Deadeye | 0xdaa59c | 0x435 / 0 / 4 / 60 | attack(1, 1060) | C |
| Drilltusk | 0xf5c9dc | 0x4 / 0 / 6 / 73 | none | C / S |
| Snowbaron | 0xf2854c | 0x2 / 0 / 0 / 64 | attackEx(0, 1049, 1) | C |
| Stonefist | (emulated) | 0x2 loop / 0 / 8 / 72 (4U's frame) | none | C / S |
| Redhelm | 0xf1e498 | 0xd / 0 / 4 / ? | record 1022 (its own roar) | S |
| Silverwind | 0xe4db70 | 0x1a / 0 / 6 / ? | none | S / G |
| Crystalbeard | 0xe94c28 | 0xb / 0 / 6 / 100 | | S |
| Hellblade | 0x10042b8 | 0x5 / 0 / 10 / 100 | | S |
| Nightcloak | 0xffc2a4 | 0x4 / 0 / 10 / 110 | | S |
| Rustrazor | no roar record (C) | 0x3 / 0 / 4 / ? | | G |
| Soulseer | 0x103d150 | 0x3 / 0 / 6 / 88 | attack(0, 1032) | C |
| Boltreaver | 0x101e97c | 0x4 / 0 / 10 / 110 | | C |
| Elderfrost | 0x1058424 | 0x3 / 0 / 6 / 150 | its own roar 0x10586ac (S) | C / S |

Flags 0 where GU calls setMotion, not setMotionEx (C). Where the class does variant-4 work in its roar, the row
should run the Deviant's real roar, not only the base's motion (S). Open: the frames marked ?, Bloodbath's speed.

### Topple (the weakening reaction)

- 4U overcome scripts on the Deviants (C): every motion of the base's 4U script is in the Deviant's list as the same
  animation (bank 3 shared; Stonefist's own bank 3 has the same tracks for entries 3, 5, 7, 9). GU's own 10/148 is
  4U's script for Rath, Diablos, Garuga and Tigrex (same motions, blends, waits, counts). Lagombi's 4U script is empty
  (tools/frenzy4u.py), so Snowbaron takes a GU one.
- GU topples for the Deviants without a 4U script (C for motions, blends, flags; the 240 wait and leaving out GU's
  trailing motion are G, 4U's overcome ending at the rise). {motion, blend b, start s, flags f, count c}:

| Deviant | GU source | script |
|---|---|---|
| Redhelm | 10/167 | 0x319 b2, 0x303 b0 s26, wait 240, 0x304 b4 c4, 0x305 b6 |
| Snowbaron | 10/210 | 0x302 b2, wait 240, 0x306 b4 c4, 0x308 b6 |
| Silverwind | 10/167 | 0x30a b2, wait 240, 0x30b c4, 0x30c b12 s12 |
| Crystalbeard | 10/167 | 0x306 b2, wait 240, 0x312 c4, 0x30d b6 |
| Hellblade | 10/167 | 0x304 b2, wait 240, 0x306 b2 c4, 0x308 b6 |
| Nightcloak | 10/167 | 0x303 b4, wait 240, 0x305 c4, 0x307 b4 |
| Rustrazor | 10/148 | 0x305 b4, wait 240, 0x307 b4 c4, 0x309 b4 |
| Soulseer | 10/167 | 0x303 b2 f0x11, wait 240, 0x304 b2 f0x11 c4, 0x305 b4 f0x11 |
| Boltreaver | 10/148 | 0x303 b4, wait 240, 0x305 c4, 0x307 b4 (GU's as is) |
| Elderfrost | 10/167 | 0x306 b6, wait 240, 0x307 c4, 0x308 b6 |

10/167 is GU's long topple (waits 420..600), in every class, the same for variants 0 and 4; the framework asks for it
on reaction kind 33 (0x9ad54; what kind 33 is in game: G). Uragaan's and Lagombi's GU scripts carry type 15 / 16 / 9
words left out above (meaning G).

### Donors (the maintainer, 2026-12-09: nearest body plan)

The frenzy block (4U overcome thresholds and timers, tools/frenzy4u.py SPECIES) and the Apex row (weakening
thresholds 0xffeea4 / 0xfff27c, APEX) of each Deviant. Own = its base's 4U data (C); the others are picks by body plan
and model size (sphere radius, Deviant vs donor), G unless marked:

| Deviant | frenzy block | Apex row |
|---|---|---|
| Redhelm | Lagombi (S) | Rajang |
| Snowbaron | own | Rajang |
| Stonefist | own | Gravios |
| Dreadqueen | own | Seregios (or Tigrex) |
| Drilltusk | own | Diablos |
| Silverwind | Tigrex (S: shares Tigrex's bank 1) | Tigrex (S) |
| Crystalbeard | Deviljho | Deviljho (or Gravios) |
| Deadeye | own | Seregios |
| Dreadking | own | Seregios |
| Thunderlord | own | own |
| Grimclaw | own | own |
| Hellblade | Deviljho | Deviljho |
| Nightcloak | Yian Garuga | Seregios |
| Rustrazor | Daimyo (S: Daimyo's class) | Gravios |
| Soulseer | Zinogre | Zinogre (or Tidal Najarala) |
| Boltreaver | Seregios (or Rathalos) | Seregios |
| Elderfrost | Congalala | Rajang |
| Bloodbath | own | own |

### Look

- Every Deviant model has its base's bone IDs and bind joints (within 0.11 units), so joints, aura joints and the 4U
  overlay bone mapping carry over (C). Model sizes differ from the base by 0.989..1.083 (sphere radius; skeletons
  equal) (C).
- Overlay groups 50 / 51 are free in every Deviant model except Soulseer (uses 50..53) and Boltreaver (50..52) (C).
- Eye meshes (index, group) and the base's s_look hide group where one exists (C): Redhelm 19 g2, Snowbaron 2 g4 (=
  Lagombi's), Dreadqueen 37 g9 (= Rath's), Drilltusk 0 g1 (= Tetsucabra's), Silverwind 40 g8 / 41 g7, Crystalbeard 0
  g13, Deadeye 24 g11 (= Garuga's), Dreadking 31 g9, Thunderlord 14 g26 (= Zinogre's), Grimclaw 22 g1, Hellblade 54 g8,
  Nightcloak 63 g5, Boltreaver 58 g2 / 57 g52, Elderfrost 55 / 56 g2, Bloodbath 37 g5 (= Diablos'). Eye-material
  meshes in groups from 100 on are eye-texture atlas parts, not eyes (S).
- Silverwind's two eye meshes are one eye in two parts states (same place; states 4 / 5 show group 7, 6 / 7 group 8,
  never both), as are Boltreaver's (group 2 in state 2, 52 in states 32 / 43); Elderfrost's mesh 55 is the eye's
  outline (vertex format 0xb0983013, an edge format) (C). So one copy each: Silverwind 40, Boltreaver 58, Elderfrost 56.
- No eye mesh: Stonefist, Rustrazor, Soulseer (C). These three get the tint and the mouth smoke only (the maintainer,
  2026-12-09).

The look arcs (shared/apex_deviants/tools/look_arc.py: emNNN_14.arc = GU's emNNN_04.arc, paths kept):
- Tint: Normal_to_VirusLv2 / VirusLv2_to_Normal on every material that is opaque (first state BSSolid; a 5th BS*
  state is another kind), has meshes, is not the eye and whose GU animations leave fAlbedoColor / fSpecularColor alone
  (1..10 per Deviant). The entries are the Apex donor's 4U ones of its body material (the first with both entries on
  albedo and specular, from the donor's 4U base arc as tools/frenzy_arc.py --lv2), so the albedo goes to the donor's
  (Rajang 0.55 0.52 0.68, Gravios 0.61 0.58 0.72, Deviljho 0.53 0.48 0.72, Diablos 0.8 0.72 0.88, Zinogre 0.79 0.61
  0.79, Tigrex 0.6 0.48 0.72, Seregios 0.3 0.24 0.56) and the specular to the donor's change relative to the Deviant
  material's own (the maintainer's pick from offline previews of five tints, 2026-12-09). Only these two entries: a
  Deviant is Apex or normal (frenzy.c s_to).
- Red eye: the eye mesh copied into the first free group from 50 (50; Boltreaver 53) with the vertex and index data
  shared and its envelopes copied, on a copy of the eye material (its own vertex format and IA state) with
  fAlbedoColor (1, 0.12, 0.12) and fEmissionColor 1 (GU's eyes already have emission 0.5..1, C), hidden in every
  parts state; s_dev `eye` shows it and `hide` hides GU's eye groups (both state groups for Silverwind and Boltreaver)
  while Apex, and Deviants never show the frenzy groups 50 / 51 (Soulseer's 50..53 are its own). The copy has material
  type 0 (w6 bits 21-28; the eye's was 8 on Nightcloak, 2 on Grimclaw, nonzero on Dreadqueen and Drilltusk): classes
  find materials by type (C: Nightcloak's 0xff2a0c takes types 2 / 3 / 4 / 8 for its cloak fade, 8 the eye), and with
  the eye's type the copy replaced the eye there, its fade never ended (no fade_out entry) and he stayed cloaked.
- Nightcloak's cloak (mode this+0xcafc, 2 = cloaked, GU's test 0xff3b4c, C) swaps the body materials for stealth ones;
  the red eye and the aura are not part of it, so frenzy.c `cloaked` hides both while it holds.
- Aura: the donor's 4U Apex MEF 1013 / 1027 / 1028 / 1030 / 1031 (frenzy_arc.aura on the 4U Apex arc, which holds the
  base family's 1013 and 1031 EFLs too) as PEL 4013..4031, the joint-attached 1013 moved to the Deviant's head joint:
  the base's s_aura joint where it has one (C), else the bone the eye mesh is skinned to (every eye vertex on one bone,
  C: Redhelm 3, Silverwind 2, Crystalbeard 3, Hellblade 3, Nightcloak 3, Boltreaver 3, Elderfrost 2); Rustrazor 1
  (Daimyo's; Ceanataur's class derives from his and its PEL list 2 posts on 1, S), Soulseer 3 (its PEL list 1 posts on
  3, S). The s_aura rows post 1013 every 40 f (every 4U Apex MEF, C). Plus the Wystone, Apex bounce and virus patch
  records, as every frenzy / Apex arc.
- Aura size and place (look_arc.py aura_scale, AURA_SHIFT): the donor's records are sized for its own body, so on
  Elderfrost (Rajang's aura) it was barely visible (the maintainer, 2026-12-10). Each record's scale and offset are
  multiplied by the Deviant's body size over the donor's 4U Apex body (the diagonal of the box round the bodydata
  volumes in bind pose, bone 255 out; same-species pairs measure 0.99..1.05, so 4U and GU units agree, C): Redhelm
  0.73, Snowbaron 0.78, Stonefist 0.95, Dreadqueen 1.04, Drilltusk 0.76, Silverwind 1.04, Crystalbeard 1.18, Deadeye
  0.84, Dreadking 1.05, Thunderlord 0.99, Grimclaw 1.03, Hellblade 1.39, Nightcloak 0.58, Rustrazor 0.89, Soulseer
  1.36, Boltreaver 1.17, Elderfrost 3.82, Bloodbath 1.05. The records on no joint (1030 the body aura, 1027 / 1028 /
  1031) spawn at the monster's position, its root: side views of the hit volumes with the donor's body scaled at the
  origin line the legs up on every Deviant but Drilltusk, whose root is at his hind legs with his head and jaw ahead
  (his volume-weighted centre 460 units ahead of the donor's); his move 230 forward (offline renders of PEL 4030 at
  0 / 230 / 460, the maintainer's pick; 345 considered). Centring every Deviant on its volume-weighted centre was
  ruled out: heavy tails pull it back (Soulseer 656, Hellblade 397, Boltreaver 285) and the legs no longer line up.

### Hardness

Bodydata records, base -> Deviant (C): Arzuros 10 -> 10, Lagombi 10 -> 10, Daimyo 21 -> 23, Rathian 32 -> 34,
Tetsucabra 27 -> 32, Nargacuga 33 -> 33, Uragaan 26 -> 26, Garuga 35 -> 35, Rathalos 32 -> 34, Zinogre 27 -> 27,
Tigrex 44 -> 44, Glavenus 43 -> 43, Malfestio 21 -> 25 (adds bone 141), Ceanataur 31 -> 29, Mizutsune 43 -> 47, Astalos
45 -> 45, Gammoth 37 -> 37, Diablos 30 -> 40. GU flag 4 (+12) is set only on Diablos (12 records) and Bloodbath (16
records), in both exactly the twins of 4U Apex Diablos' hard volumes: 4U leftovers (C).

shared/apex_deviants/tools/look_arc.py "hard" sets each Deviant's (C for what the files hold):
- The three with a 4U Apex: monsters/apex/tools/build_apex_arc.py hard_bodydata's twin match. Grimclaw vs 4U em121:
  22 hard, 4U 22 / 29 without a GU twin, GU 0 / 1 without a 4U one; Thunderlord vs em114: 9 hard (0, 1, 6..12, as
  Apex Zinogre), 4U 5 / 8 (the thighs, which GU merged into the shins) without; Bloodbath vs em119: GU's own 16, so its
  bodydata stays GU's (its horns and tail club have no 4U twin and stay soft, as 4U Apex Diablos').
- The other 15: their donor's 4U Apex set by place: each volume (bone 255 left out: the whole-body spheres, soft in
  every 4U Apex set) takes the flag of the donor's volume nearest to it, both models' volumes scaled to one box. The
  maintainer kept it from renders (2026-12-09), except the parts by bone: Stonefist and Rustrazor take their head (bone
  1), claws (62 / 63, 72 / 73; the arms stay soft) and back shell (142 / 143) instead, and Snowbaron adds its lower
  back (bone 0: the hips-to-tail capsule and the belly). Hard records: Redhelm 2 of 10 (the hind legs, as Apex
  Rajang's), Snowbaron 4 of 10, Stonefist 10 of 23, Dreadqueen 17 of 34, Drilltusk 14 of 32, Silverwind 17 of 33,
  Crystalbeard 14 of 26, Deadeye 16 of 35, Dreadking 17 of 34, Hellblade 26 of 43, Nightcloak 11 of 25, Rustrazor 14
  of 29, Soulseer 18 of 47, Boltreaver 10 of 45, Elderfrost 15 of 37.

### Aggression while Apex (the maintainer's decision of 2026-12-09)

Non-4U. On top of the frenzy block's effects, an Apex Deviant fights harder by its quest's level (module/frenzy.c
s_dev_level: G2 / G4 / EX): shorter pauses, fewer idles (none at EX), longer rages (held the whole Apex time at EX, its
start silent so that one roar opens both), less tiredness (none at EX). A reworked AI (hand-made Apex blocks per
Deviant) is left for later. What GU gives to work with (C unless marked):
- The pause between two actions: an action ends through slot 247 / 248, which idles and requests a think; the next
  update's think 0x82ddc picks at once unless its wait, the float this+0x7300, is above 0 (counted down by 0x72128).
  Only EMC op 0x2f sets that wait (its u8 frames, 0x8418c); the 18 Deviant tables hold 47 of them, 46 in Bloodbath's
  (em007_00_cmdtbl), 1 in Crystalbeard's. So a GU fight's pauses are idle actions and other non-attack actions.
- Idle picks: `00 00 ff` (0x846b8) calls 0x76008(this, 0, arg): no setAction when arg != 0, else idle 0 / 1 (calm /
  in combat) on the ground, 2 / 4 / 5 tired, 3..9 by the state class rec+0x1ba (flying and other states). Counts of
  `00 00 ff` per table: Dread Raths 179, Stonefist 104, Boltreaver 81, Drilltusk 64, Deadeye 41, Hellblade 20,
  Nightcloak 19, Soulseer 18, Rustrazor 15, Crystalbeard 14, Silverwind 11, Grimclaw 7, Bloodbath 3, Redhelm /
  Thunderlord 1, Snowbaron / Elderfrost 0. Explicit category-0 picks: Deadeye 21, Snowbaron 18, Bloodbath 7, Raths 1.
  Most non-attack picks are category 1 (29..147 per table), which holds idles and displays next to state changes
  (Hellblade's tail heating, S): only a reviewed per-Deviant list may cut any of them.
- Idle lengths: the combat idle (0, 1) of all 17 Deviant classes plays its loop motion once (setMotionLoop 0xaffac,
  isMotionEnd 0xb0a84, slot 247) and reads no timer (C). The classes' action timer, the float rec+0x1bc (rec =
  this+0x1428, counted down with 0x72128 by the unit's time scale this+0x1c), holds only some calm idles (0/0: 300 in
  the Dread Raths, Nightcloak, Soulseer, Boltreaver, Elderfrost; Redhelm 0/7) and the crabs' 0/2 (60), C.
- Rage: rec+0x518 = 0, 1 enraged (rageOn 0x8172c), 2 tired (0x81774); rec+0x514 the time left of that state. 0xbce6c
  (this, state) sets both (state 1: s16 [[0x71078(this)]+0x28]+2 frames, else 3600; state 2: the table at +0x78) and
  0xc9818 counts it down, ending the state at 0 (rec+0x520 holds it at 1 f). The rage gauge 0xbcc04 (s16 rec+0x510,
  threshold from the +0x28 table) sets request bit 4 of the u16 rec+0x362 (0x7fc40) when full; the event pass
  0x7f8a8 runs it: the AI's group 6 (the rage roar script, the previous think entry kept) and 0xbce6c(this, 1).
  Some classes call 0xbce6c(this, 1) themselves, a rage without the roar (0xe5da18, 0xf4dc98).
- Tiredness: the tired gauge, s16 rec+0x51a, gains only through 0xbcfc0(this, amount): amount x the HP band's factor
  of the table at +0x78 (threshold its first s16, 600 without a table). Its callers: damage taken while enraged
  (0x98e3c, beside the rage gauge's 0xbcc04) and a timer (0xc8f18); the other 0x51a uses are resets (0xb8ed8,
  0xba8a4, 0xbd128) or motion IDs. Full while enraged, it sets request bit 16, which the event pass runs as AI group
  17 (the tired script) and 0xbce6c(this, 2); a full rage gauge with a full tired gauge requests tiredness instead of
  rage (0xbce5c). 0xbce6c(this, 2) is called elsewhere only by the network unpack (0xcc560).

How the engine uses it (module/frenzy.c, header "Apex Deviants"; only while Apex, on the machine that controls the
monster): op 0x2f's wait x 0.75 / 0.5 / 0.25 (hook 0x841a0); the ground idle in combat (0, 1) that an AI pick starts
ends at once with slot 247 (the next think picks again) 35 / 70 / 100 % of the time, at most 4 in a row (hook
0x846d4 for `00 00 ff`, frenzy_pick for the explicit picks), and so do the display-only category 0 / 1 picks of each
Deviant's s_dev `idle` list (the maintainer's choice from renders of all 98 candidates, 2026-12-09: all of them but
Grimclaw 1/2, 1/3, 1/5 + 1/27, Silverwind 1/26, 1/27, Boltreaver 1/34, the 1/10 of Boltreaver, Hellblade and
Nightcloak, and Stonefist's and Rustrazor's 1/27 + 1/30 + 1/31); each rage lasts 1.5 / 2 x at G2 / G4; at EX 0xbce6c(this, 1) runs in combat (alert 1) whenever the Deviant is not
enraged, so the Apex roar (or GU's discovery roar) opens the rage with no second roar, and the rage time never drops
below 600 f while Apex. The tired gauge gains 0.6 / 0.3 x, nothing at EX, for the whole quest (hook 0xbcfc0), so an EX
Deviant is never tired.

Weakening (the maintainer, 2026-12-09): an Apex Deviant's threshold is its Apex row donor's 4U number (155 Rajang,
165 Deviljho, 175 Seregios, 185 Diablos, 215 Tigrex, 225 Zinogre, 255 Gravios; + 140 per earlier weakening) x 1.25 /
1.5 / 2 by level (apex_threshold), and it stays normal 100 / 75 / 50 s after a weakening (4U: 130 s), - 15 s per
earlier one, at least 45 / 35 / 25 s (4U: 60 s; apex_weaken).

### What breaks on a variant-4 ID (engine work)

- frenzy_arc_path puts variant nibble 15 into any quest row's ID: 0x4NN would load the base's emNNN_15.arc under the
  Deviant's manifest (C; missing _04 files, S). Deviant arcs need their own nibble (14 is unused by GU) and
  arc_installed an (em, variant) key (it keys by em, C).
- Exact-ID or variant-3 tests (C): species_id, apex_gate, the crystal group's Apex branch, frenzy_species,
  s_apex_start, s_aura, s_look, s_head_light: rows of the Deviants' own.
- frenzy_op91 (AI above); overlay groups (Look above); Bloodbath's flag-4 records (Hardness above).
