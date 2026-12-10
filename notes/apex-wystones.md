# Apex and Wystones (4U) -> GU

Builds on notes/frenzy-apex.md (the 4U state fields, the frenzy engine module/frenzy.c, the 17 Apex quests). The Apex
part is a design (not built here); the Wystones are built (module/wystone.c, module/wystone_ui.c) and work in game
(item window display, states, pulse, sounds, use effect). Facts are read in code or data unless marked "inferred"
(strong) or "not verified". Addresses: 4U = MH4U v1.1 (dump/exefs_v11/mem.bin, base 0x100000), GU = MHGU v1.4 main
offsets. W = the 4U enemy work `[enemy + 0xe28]`; rec = the GU enemy record.

## A. Apex

### A1. The 8 species

| Apex | 4U em | 4U base em | 4U class | GU em (ID) | GU registry variants now | 4U base HP Apex / base |
|---|---|---|---|---|---|---|
| Rajang | 112 | 19 | uEm019 | 23 (0x17) | 0, 5 | 5000 / 4500 |
| Deviljho | 113 | 42 | uEm042 | 43 (0x2b) | 0, 5 (Savage) | 6600 / 6600 |
| Zinogre | 114 | 48 | uEm048 | 57 (0x39) | 0, 4 (Thunderlord) | 5300 / 5300 |
| Gravios | 115 | 40 | uEm038 | 5 (0x05) | 0 | 4800 / 4400 |
| Diablos | 119 | 99 | uEm099 | 7 (0x07) | 0, 4 (Bloodbath) | 4000 / 4300 |
| Tidal Najarala | 120 | 93 | uEm023 | 68 (0x44) | 0, 1 (the port's Tidal) | 4850 / 4850 |
| Tigrex | 121 | 11 | uEm011 | 32 (0x20) | 0, 4 (Grimclaw) | 5200 / 5000 |
| Seregios | 122 | 88 | uEm088 | 77 (0x4d) | 0 | 4700 / 4200 |

- GU registry: the pair table 0x1597ea4 (scan). **Variant 3 is free for all 8**, and it is the variant GU's leftover
  Apex gates test (A3): proposed Apex IDs 0x317, 0x32b, 0x339, 0x305, 0x307, 0x344, 0x320, 0x34d.
- HP = 4U etd +0x10; the Apex Diablos really has less base HP than Diablos.
- **Names**: 4U names every Apex like its base (emName 112..122 = the base's string, as Savage Deviljho). So no new
  monsterName entry is needed: each Apex uses its base's GU name entry. Only 2 entries are left in the pool (109,
  222), so this matters. Hunter's Notes: none (as G-rank Crimson Fatalis, `notes = false`; inferred: 4U gives them no
  own page).
- **4U data per Apex** (byte diff of em_data.arc Apex vs base):
  - AI table: byte-identical to the base's (Tidal's and Apex Tidal's table is em120_cmd in both arcs). Apex AI = the
    shared table's op 0x91 blocks. Naive count of `91 00` block starts (not tokenised): Rajang 1 in 1 script,
    Deviljho 7 / 7, Zinogre 9 / 9, Gravios 18 / 11, Diablos 41 / 23, Tidal 5 / 3, Tigrex 13 / 12, Seregios 5 / 3. GU's
    tables hold no op 0x91 block for these species (frenzy-apex.md).
  - etd: HP (+0x10) and one 12-byte record at etd header word 24 (inferred: a per-em tuning block; meaning open)
    differ; Tidal also differs in 4 more regions (73 bytes), Seregios in word 10's region (20 bytes). Everything else is
    the base's.
  - emd: 5..92 bytes differ, all in the last sections (header words 43..45; inferred: the hitzone / part tables). Apex
    Gravios' emd is identical to Gravios'. So the hardness hitzones (flag 4) are probably in the base data already and
    only read while Apex.
  - Frenzy block (etd word 32): the base's (frenzy-apex.md). Lv2 look: the MRL VirusLv2 entries (frenzy_arc.py --lv2).
    Apex EFLs: MEF ids 1027, 1028, 1030 are group 120, in the Apex arcs, not the base's
    (monsters/tidal_najarala/notes/plan.md).

### A2. 4U Apex mechanics
- **Spawn states** (frenzy-apex.md): 9 = Apex at spawn, cyclic; 10..19 = countdown 60 / 120 / 180 / 300 s or an HP
  rule; 20 / 21 = rerolled at spawn from tables 0xe080b8 (9..19) / 0xe06eb8 (10..13, 0); 22 = 600 s or HP <= 75 %;
  23 = needs frenzy first; 24 = 60 s. The 17 quests use 9 and 22 (1028, 60246); the intruders of the port quests use
  20 (10805 Apex Rajang, 10923 Apex Seregios).
- **Becoming Apex**: AI request 0x94ca24 -> action kind 21 (`[W+0xb04] + 0x54`). The class runs its roar helper with
  argument 5. Tigrex (0x708140(5)): roar motion 0x1a (setMotionEx flags 0x11), both roar flags, at the frame test
  0x941dbc: 0x939c00(this, 0x20) = Apex bit on, 0x94c980 = W+0x540 window (60 s; other values only for 4U quests
  22005 / 22006 / 61110 / 61206 / 61207, none of the ported ones), sound 0x2fff1c(mgr, 432, 2, this, area), MEF 1028
  through 0x390f9c (its timer W+0xc78). Argument 3 (the later frenzy) posts 1026 and the sting 0x2fd110 instead. The
  other 7 classes: the apx column of frenzy-apex.md (Rajang 1/95, Gravios 1/43, Deviljho ?/55, Zinogre 1/41 1/43,
  Seregios 1/36, Najarala ?/25, Diablos ?/25; inferred that each is the roar helper with argument 5).
- **While Apex**: the frenzy effects (block flags), area stay 3600 f, Lv2 material state, **hardness** (hits on flag-4
  hitzone records bounce: 0xbe9c64 / 0x68ea10, unless a type 4 / 5 Wystone is active, 0xb485f8).
- **Weakening** (cyclic): the per-hit value (the overcome value, A4) into W+0x7aea; threshold 0x94c878: rank class
  (0x69ae70) 2 -> 115 flat; else table 0xffeea4[em], or 0xfff27c[em] when the quest predicate 0x6b3970 holds (and
  0x6a22fc / 0x6ae2ec do not; meanings open, possibly event / special quests); + 140 per earlier weakening.
  Values (default / alt): Rajang 155 / 155, Deviljho 165 / 100, Zinogre 225 / 140, Gravios 255 / 255, Diablos
  185 / 185, Tidal 235 / 235, Tigrex 215 / 235, Seregios 175 / 175 (the frenzy overcome table for comparison: 195..265).
  Then reaction 8 (the topple), bit cleared, normal for 130 s - a player-count term (table 0x10b87d0, bss, not
  verified) - 15 s per earlier weakening (at least 60 s), SE 0x1ae, the 0x8000 subquest counter; then Apex again
  (state 9 cyclic).
- **Apex states in W**: +0x7ae0 mPerfectVirusWaitTimer, +0x7e80 bit 0x20 Apex now, +0x545 Apex once, +0x7ae6 /
  0x7ae8 / 0x7aea times / threshold / counter.

### A3. GU side
- **Apex bit**: 4U's bit = GU rec+0x5e08 & 0x20. The test helper 0xa1fc8(rec, mask) is a generic status-bit test
  (93 callers, masks 1, 2, 4, 8, 9, 12, 16, 24, 29, 32, 127, 253), not an Apex-only test. **Mask 0x20 = Apex: 47
  sites**, never true in GU:
  - framework (12): 0x82a68 (AI, uEnemy slot 255), 0x85c44, 0x87cc0, 0x998f0 / 0x9999c / 0x99a70 (status), 0xbd370,
    0xc0a64 / 0xc0b20 / 0xc0bdc / 0xc0c98, 0x4e44f4 (sound);
  - Rajang uEm023_00 (3): 0xde5784 (slot 130), 0xde5bcc (slot 132), 0xdefd30 (slot 133);
  - Deviljho uEm043_00 (13): 0xe75f80 0xe75fa8 0xe75fcc 0xe76130 (slot 127, action remap: Apex picks action 21 /
    142), 0xe7a7fc 0xe7aafc 0xe7b1c8 0xe7bcc4 0xe7bd84 0xe7e0cc (slot 119), 0xe82214 (slot 130), 0xe83490 0xe834d0;
    most are "variant != 5 (Savage) and Apex", so they need no variant;
  - Najarala uEm068_00 (4): 0xf7cd0c (slot 127), 0xf7dfdc (slot 119), 0xf7fe5c (slot 247), 0xf8af5c (slot 130);
  - Seregios uEm077_00 (15): 0xfdd414 (slot 118), 0xfdde0c (slot 129), 0xfe116c (slot 130), 0xfe4258 0xfe43a4
    0xfebc94 0xfece38 0xfed208 0xfedddc 0xfee384 0xfee3e8 0xfee4cc 0xfeeb3c 0xfeef98 0xfef1e8 (slot 19).
  Tigrex, Zinogre, Gravios, Diablos: none (their Apex code is gone).
- **Variant-3 gates** (`ldrb +0xb5f5; cmp #3`, then the mask-0x20 test): Rajang 0xde5774, 0xdefd20; Deviljho
  0xe82204; Najarala 0xf7ccfc, 0xf7dfcc (its else tests variant 1 = Tidal), 0xf8af4c; Seregios 0xfdddfc, 0xfe115c,
  0xfebcd0. 9 sites.
- **AI**: GU's EMC op 0x91 exists (GU's first 146 ops = 4U's) and its tables hold no 0x91 block; inferred: its handler
  tests rec+0x5e08 & 0x20 like 4U's (to confirm: the handler next to frenzy_op80 0xc9b58).
- **Leftover Apex content**: GU's variant-3 AI cases (Zinogre op 0x92 cases 3 in g0 s12 s13, g8 s0, g1 s18 s19 s20 s31
  s57 s74 s80; Najarala g0 s18, g1 s18 s63) are 4U's op 0x46 em switch relabelled (Zinogre 114 -> 3, Najarala 120 ->
  3) with every 4U Apex block (op 0x91) cut to its ELSE body: GU's variant 3 runs exactly as variant 0 (Zinogre) / 1
  (Najarala) in every script. The other 6 tables hold no variant-3 case (Tigrex's and Diablos' else bodies are Brute /
  Bloodbath leftovers: keep the alias at the parent's variant). No `_03` arcs, no VirusLv1 / Lv2 MRL entries, no Apex
  PEL 1027 / 1028 (GU's 1030 is its own cm202_060), no variant-3 registry ID or names in GU. The only Apex leftovers
  with value are the class-code gates (frenzy_gate_1..9) and the bit-0x20 tests, already used. Unlike G-rank Crimson
  Fatalis, nothing to reuse: the 4U graft stays.
- **Arcs**: GU's arcs of the 8 species carry no VirusLv2 MRL entries (inferred by frenzy_arc.py: only Tigrex keeps a
  1-frame 'Virus' entry); the Lv2 layer comes from 4U (frenzy_arc.py --lv2) as the Lv1 one does.
- **Bounce**: GU's own sharpness bounce exists; GU's pair of 4U's flag-4 path (0xbe9c64 / 0x68ea10) is not traced
  (match4u has no pair). To find: GU's hitzone read in the hunter calc (the hit handlers 0x176ad0 / 0x173a24 that
  frenzy_hit marks) and its bounce decision (the Mind's Eye skill test sits there, inferred).

### A4. Proposed implementation
**State in the engine (module/frenzy.c)**: the Apex is a frenzy state of the same table (s_frz), plus:
- `apex` = 4U W+0x7e80 bit 0x20, written to GU's own rec+0x5e08 bit 0x20. That one write turns on the 47 GU leftover
  sites (framework, AI op 0x91 if the inference holds, Rajang / Deviljho / Najarala / Seregios), so most Apex code
  comes free. Nothing else in GU sets that bit (inferred), so only the ported Apex monsters see it. It is not in GU's
  sync: byte 19 of the action message gets bit 0x8 = Apex (frenzy_pack / frenzy_unpack, as frenzied).
- spawn states 9..24 (frenzy.c's TODO): 9 at spawn; the countdown / HP rules for 10..19, 22..24; 20 / 21 rerolled at
  spawn from 4U's tables (copied into frenzy_data.h by frenzy4u.py).
- the Apex start: ACT_START with a per-species `apex` chain (one step: the roar motion of argument 5, the Apex bit at
  the frame, the 60-s window, MEF 1028, the Apex sting request 0x14 / SE 432 when the sound is found); Deviljho's GU
  slot 127 already remaps an Apex pick to 21 / 142, which must not fight the pick hook.
- weakening: the same per-hit value (frenzy_hit) into a second counter while Apex; thresholds 0xffeea4 / 0xfff27c
  (+140), the topple (ACT_OVERCOME), then the 130-s rule (player count from GU's quest member count; table 0x10b87d0
  is bss: who fills it is not traced), SE 0x1ae (a converted 4U sound: GU has 415 requests), table B, Apex again.
- hardness: one hook on GU's hitzone read: a flag-4 record on an Apex monster forces the bounce unless the hunter's
  Wystone of type 4 / 5 is active (the Drive no-bounce part is ported, frenzy.c).
- crystals: Apex species always add the crystal entry (4U 0x6aaaa8's Apex test), at G rank the Pure Frenzy Crystal
  row of the species' group 1.
- subquest 0x8000 "weaken the Apex N times": already designed (target | 0x8000 into subq_overcome). None of the 17
  quests uses it (dump/frenzy_quests.csv suppress column empty): build it only if a quest needs it.

**Variant alias**: each Apex record gets its parent's variant in the variant byte rec+0xb5f5 (0 for 7, 1 for Apex
Tidal) right after GU's setup 0x6fb14; the full ID rec+0xb5f0 and the index +0xb5f6 keep 0x3NN, so the registry,
files and saves see the Apex. Then:
- the 9 variant-3 gates take a hook each: "full ID variant == 3" instead of the byte (not "Apex now": 4U tests em 120
  there, weakened or not, and lets the bit test choose; 0xf7dfcc's shape verified);
- every user of rec+0xb5f0 in the 8 classes and the framework paths they reach needs listing (an ID compare to the
  base ID would fail for 0x3NN);
- Apex Tidal: every Tidal port hook that checks `EN_ID == 0x144` (module em068_01) must accept 0x344 too.

**Registry entries** (allocations.toml): 8 [[monster]] entries, registry_index 151..158 (the pool ends at 160: 2
left after this), em_id 0x3NN, donor = the base species, name_entry = the base's GU entry (needs alloc.py to accept a
GU entry outside the pool), save = "lease", no notes entry, file_ids 64 each, `gu_class` = the base's class. The
shared packages cannot own a registry index (allocations.toml rule), so one package **monsters/apex** holds all 8
entries (precedent: dalamadur + dalamadur_tail are two entries; alloc.py must accept 8 in one package).

**Arcs** (per Apex, em0NN_03.arc in the apex package): GU's base arc + 4U's Lv1 and Lv2 frenzy layers
(frenzy_arc.py --lv2) + the Apex AI (GU's table with 4U's op 0x91 blocks grafted in where the GU script equals 4U's
around the block, as the op 0x87 fix did; a script that differs elsewhere is listed, not guessed) + 4U's Apex em_data
differences (HP, word-24 block, the hitzone sections, converted by emdata4u.py) + group 120 (MEF 1027 / 1028 / 1030,
efl4u2gu.py) + the weaken SE. Size: 8 arcs of about 15 MB each (the _15 frenzy arcs average ~15 MB, 450 MB for 29).
Alternative to save space: the Apex entry's manifest points at the frenzy package's em0NN_15 arc resources plus a
small Apex arc (AI, dttune, group 120 only); needs the apex package to require frenzy. Recommended: full arcs (one
load, no cross-package dependency).

**Quests** (17 in 4U):
- build now (14): 1028 (caravan, Arena: Apex Diablos + Apex Seregios state 22, Apex Deviljho intruder 100 %),
  11017 (Heaven's Mount: requires heavens_mount + area data for Zinogre on m30), 11019 / 11028 / 11032
  (Battlequarters: requires the battlequarters map), 11020, 11021, 11027, 11031, 11037 (Arena, 4 waves: Tigrex,
  Zinogre, Brachydios frenzied, Gore Magala, Apex Seregios), 60225, 60244 (subquest 0x2004 = GU type 9), 60246
  (state 22), 60247 (subquest deliver 826).
- later: 1001 (Everwood: GU has no Everwood: needs a map package), 11018 (Sunken Hollow, after its map package).
- 11022 is Tidal's shipped 11453 (hub G4): its ID stays in the Tidal package (IDs never move); its boss becomes Apex
  Tidal 0x344 when the apex package is installed, else it runs as today (plain Tidal with the stat step).
- ranks: 4U G★10 guild -> GU hub G4 (no free 114NN ID is left: 113NN IDs with questData G4, as 11377); caravan 1001 /
  1028 -> village ★10 (10NN); DLC events -> hub G4. IDs from the usual free check (no q%07d.arc, no quest_group entry,
  not in the catalog 0x1595e98). Stat rows by the multi-vs-multi rule; Apex rows as the Tidal note's r step.
- package: the 14 in monsters/apex (they need its registry entries), requiring frenzy (11037's frenzied bosses) and
  their maps. Board icons: base species' icons (4U shows the base's, inferred).
- the port quests' Apex intruders: 10805 (Desert Seltas: Apex Rajang 20) and 10923 (Apex Seregios 20) become real
  Apex rows (frenzy.c rows by slot); a cross-package guest (the apex package) as Tigerstripe in 11370: same rule.

### A5. Design decisions (recommended answer first)
1. Apex IDs: variant 3 of each base (0x317 .. 0x34d), the variant GU's leftover gates test.
2. Names: each Apex shows its base's name (4U does the same) and gets no Hunter's Notes page (2 name entries left in
   the pool otherwise).
3. Package: one "apex" package (8 registry entries, 8 arcs, the 14 Apex quests), requiring frenzy and the maps. Or Apex
   arcs / quests in the frenzy package (needs a shared package to own registry entries: an alloc.py rule change).
4. 11453 (Tidal's 4U m11022): stays in the Tidal package and spawns Apex Tidal when the apex package is installed,
   plain Tidal otherwise. Or move the quest (its ID stays) to the apex package.
5. Arcs: full Apex arcs (~15 MB each, ~120 MB) rather than a small Apex arc on top of the frenzy arc.
6. 1001 (Everwood) and 11018 (Sunken Hollow) wait for their map packages (as 609 / 10837).
7. Apex AI: graft 4U's op 0x91 blocks into GU's scripts, list scripts where GU differs around a block for review (not
   4U's whole table: it would drop GU's own AI changes).

### A6. Plan
| step | what | size | parallel |
|---|---|---|---|
| 5a | static research: 7 Apex start chains (kind 21 per class), rec+0xb5f0 users in the 8 classes, GU op 0x91 handler, the 4U flag-4 record + GU's hitzone / bounce path, the weaken SE and group-120 effects per species | M | yes, with 5b |
| 5b | tools: frenzy_arc.py --lv2 for the 8, Apex AI graft (emc.py), Apex em_data diffs (emdata4u.py), group 120 EFLs, SE 0x1ae | M | yes |
| 5c | core: Apex states 9..24, the Apex bit, Apex start chain rows, weakening, hardness hook, LDN bit, crystals | M | after 5a's GU sites |
| 5d | alias + the 9 gate hooks + Tidal's 0x344 checks, registry entries / package monsters/apex / alloc | M | after 5b |
| 5e | quests: 14 + 11453 switch + the 2 port intruders | M | after 5d |
| 5g | one playtest (solo + LDN): one Apex of each GU-gated class (Seregios, Deviljho) and one gate-less (Tigrex), weaken cycle, bounce + Drive, 11037 waves | - | last |

Needs a human: the Lv2 look and the Apex effects (visual), the Apex roar sound; the rest is read from the log (state,
weaken counts, bounces). To watch: the slot-130 Apex flags, the slot-119 / 129 floats (Najarala 0.91 / 0.89,
Seregios 0.90 / 0.85), Seregios' slot-19 turn constants, Najarala's slot-127 action remap vs the pick hook.

## B. Wystones

Part B is 4U's behaviour as first ported. The Wystone rework (WYSTONES.md, the maintainer's design of 2026-12-10,
not 4U) replaces its rules on every frenzied / Apex monster: one item per stone (no levels), every stone prevents the
Apex bounce, element / status 50 % on an Apex monster with any stone, the drain at 1/3 while sheathed, + 10 s per
weakening, recharge cuts by hits while the monster is knocked out of Apex (module/wystone.c header).

### B1. 4U behaviour (from play)
- Not pouch items: chosen at the Wyceum (Dundorma) before a quest and linked to the hunter like equipment; not in the
  item pouch or box, cannot be stolen.
- Used like a Whetstone (unsheathe, kneel, one swipe; much shorter than the Whetstone), by every weapon class including
  bows / bowguns. Lasts its duration, then recharges before it can be used again; reusable during the quest.
- Effects only against frenzied / Apex monsters (not Gore / Shagaru / Chaotic Gore), and they knock the frenzy / Apex
  state out faster (Lv2 faster than Lv1; the buffs are the same at both levels):
  | stone | effect | duration | cooldown | unlock |
  |---|---|---|---|---|
  | Brace | defense up | 110 s | 90 s | Lv1: caravan 9★ "Forge Ahead"; Lv2: request "In the Name of Science!" |
  | Force | attack x1.20 | 70 s | 110 s | Lv1: "Forge Ahead"; Lv2: "In the Name of Science!" |
  | Element | element x1.20, statuses work on Apex | 80 s | 90 s | Lv1: request "Improve the Wyceum"; Lv2: "In the Name of Science!" |
  | Drive | Mind's Eye (attack x1.16), lets you hit Apex | 65 s | 130 s | Lv1: "Improve the Wyceum"; Lv2: "In the Name of Science!" |
- "Improve the Wyceum" unlocks after the G-rank Guild Quests "Advanced: Tiger Sharq" and "Advanced: Spider Study";
  "In the Name of Science!" after "Advanced: Escaped Convicts" and "Advanced: Lab Partners", and it also unlocks
  carrying two Wystones at once. Two at once stack their buffs but don't knock the frenzy out any faster.
- Ruled out: the earlier reading of Wystones as pouch items (item level = the stone held, two at once = two stones in
  the pouch).

### B2. 4U code
- Items (4U item table 0xf029e4): type 1 Brace, 2 Element, 3 Force, 4 Drive, 5 Proto Drive; Lv1 1237..1240, Lv2
  1813..1816, Proto 1725.
- Hunter work pw = [player + 0xa29c]: slot types u16 +0x2c0 / +0x2c2, levels +0x2c4 / +0x2c6 (both from one save
  level, 0xb3bc24; save +0xd80 level, +0xd82 types), active timers f32 +0x2c8 / +0x2cc, recharge +0x2d0 / +0x2d4;
  pw+0x1f8 bit 0x100000 / 0x200000 = slot 0 / 1 active (timer > 0, 0xb22d28). Getters: Brace 0xb485b0, Element
  0xb4820c, Force 0xb46f90, Drive / Proto 0xb485f8.
- Durations (0xb3cbf4 table, frames): Brace 6600, Element 4800, Force 4200, Drive 3900, Proto 4800. Recharge
  (0xb184e8): 5400, 5400, 6600, 7800, 3600. 4U's timers count 60 units a second (0xb0709c subtracts the frame step);
  the tables / 60 = the seconds above. At recharge end SE 431 (0xb18558).
- Quest start 0xb3bc00: types 1..4 become fixed item-bar entries {item, 99} at [player+0xe30]+0x2d6 / +0x2da / +0x2de
  / +0x2e2 (Lv1 1237..1240, Lv2 1813..1816 by the level), pouch copies of those 8 items removed. Type 5 gets no entry
  and item 1725 is not removed: Proto Drive is a pouch item that only works when a slot holds type 5 (0xb3cacc maps
  1725 to type 5); no writer of type 5 traced (not offered by the Wyceum, not verified).
- Use: action 0xb5acc4 = the Whetstone's motion 525 (the Whetstone action 0xb580dc plays it too), a jump from frame
  96 to 238 (the shortened swipe), at frame 260 0xb3cacc (unless 0x6b4014(mgr, 5)): item -> type, the slot with that
  type, active = the duration (no recharge test there; the item bar refuses a stone with either timer > 0, 0xb3e0d8).
- Effects, hunter damage calc 0xbe9c64 / damage taken 0xbe8dfc, each only when the monster is Apex (0x936418(m, 0x20))
  or frenzied (0x93731c = W+0x53a):
  - Brace: damage taken x0.75 (0xbe9550, attack kind != 29).
  - Force: raw factor s25 = 1.2 (0xbea590 / 0xbea804 / 0xbeaaf0, three hit branches); total = raw x .. x s25 +
    element (0xbeb6a8).
  - Element: element x1.2 (0xbeb1f0); **on an Apex without Element the element is 0** (0xbeb220) and the status
    blocks are skipped (0xbeb52c, 0xbeba2c, 0xbec6d8): "statuses work on Apex" = only with Element.
  - Drive / Proto: no Apex bounce (0xbea0dc, 0xbea51c, 0xbeacd4; ported, frenzy.c); a factor x1.16 (0xbea378, hits
    with attack +0x44 bit 0) and +0.05 to the same factor on another branch (0xbeab14, inferred: the shot branch).
  - Overcome / weaken bonus 0xb46708: the best active slot: Lv1 0.16, Lv2 0.28, **Proto 0.36**; value = 0.035 x
    damage + MV x k x bonus (0xbec478; MV = 0xbe9c64's r2, k = 0.5 for some attack kinds 0xbec44c, else 1; attack
    kinds 25..29 get no bonus). **Only with a stone active** (C): 0xbec264 skips the value block (0x930518 case 16
    at 0xbec4c8, the overcome / weaken counter's only feed) unless attack +0x44 bit 0 is set, which the hunter attack
    builders 0xb21ee0 (0xb2249c) and 0xb327f4 (0xb32bc4) set only while [pl+0x29c]+0x1f8 & 0x300000 (the slot-active
    bits 0xb46708 reads): without a stone, hits never frenzy-overcome or weaken. A boot-time template table 0xae13cc
    sets the bit on one template (use not traced). The port (frenzy_hit, wystone_any_active) tests the slots at the
    hit; 4U latches them when the attack is built.
- Effect and sounds: the activation ends in 0xb37294(pl, 0), and while a stone is active 4U's player update calls
  0xb37294(pl, 1) every 60 units (0xb362ac): SE 425 and 0xc088d8 group 1 file 118 of the flat EFL table 0xef895c =
  effect\efl\qe\qe008\qe008_024 on the hunter, element mask 1 << the argument (0xb372d0: 0 the use, 1 the pulse). SE
  431 (2D, local hunter) at a recharge end (0xb18560); nothing at the active end (0xb184b8..0xb18524).
- HUD: 4U's Wystone widget (0xb8f58c) has three objects per slot: the stone icon while active (cell 66 + type - 1),
  another object while recharging (no UV set), a fading flash when ready again (alpha from its +436 timer); it reads
  no timer ratio. The progress is on 4U's bar icon itself, 0xb9ed80: a vertical split of icon-shaped tints (both
  overlays draw the item cell, UV from 0xc0de18): active, f = time left / duration (0xb45014): the glow (255, 210, 0),
  alpha 80 + 50 (1 + cos(timer / 20)) over the top 2 + 22 f of the cell's 24 texels, black (alpha 200) over the rest
  (the bottom, growing upward); recharging, f = recharge left (0xb480cc): black over the top 2 + 22 f (the icon comes
  back from the bottom), the cannot-use object shown; ready: a white flash, alpha (25 - t) 20, then plain.
- Icons: 4U's stones use icons 104..107 (four shapes, a weapon piece and a swirled stone: Brace a shield, Element a
  blade with a ring, Force a cleaver, Drive a blade with a star; the Proto Drive Wystone 1725 = 107), grey art tinted
  by the record colour as GU's. 4U draws item icons from core_common.arc cmn_icon_GSM_NOMIP (256 x 512, a byte = 4 bit
  grey + 4 bit alpha) at 16 units (0xc118f4: icon % 10 * 16, icon / 10 * 16) or 24 units (0xc117d8: icon % 10 * 24,
  208 + icon / 10 * 24); the 16-unit grid puts 104..107 on the weapon icon row, so the 16-unit stones are the cells at
  (96.., 144) next to it (inferred: same shapes as the 24-unit ones).

### B3. Decisions for GU
- Chosen like Hunter Arts: a Wystone selection linked to the hunter like gear, in a new Item Box menu entry "Manage
  Wystones" (not inside GU's Hunter Arts screen). Proto Drive is left out (not choosable in 4U). A level per slot
  (each slot picks its own Lv1 / Lv2; 4U shared one level).
- Used from the item bar: the chosen stone(s) sit after the last pouch item, before the quest's fixed items (where the
  bar starts), never in the pouch, never consumed; a use plays the Whetstone motion (shortened), then the entry shows
  its recharge.
- Unlocks: everything unlocked from the start (every stone, both levels, two slots): no Forge Ahead / request mapping.
- Usable on every quest against any frenzied / Apex monster; every weapon class (no skill-89 gunner test).
- Available only while the frenzy package is installed (its first arc nativeNX/arc/enemy/em001_15.arc, checked once;
  the stones' items and use effect come with it).
- No hook in GU's generic item code (see B7).

### B4. Items
- The 8 stones are appended items 3071..3078 (Lv1 Brace, Element, Force, Drive, then Lv2), right after the Pure Frenzy
  Crystal in the frenzy package's own block (allocations.toml [[shared]] frenzy items [3070, 3078], frenzy.bin,
  shared/frenzy/tools/items_frenzy.py; the unreleased Apex items moved to 3079..3081). Each from GU's Whetstone record
  56 (type, carry, flags byte +9, category; icon 42) with 4U's rarity (5 / 6) and colour (7 / 6 / 1 / 5), price 0,
  4U's names and descriptions (3 lines of ~28 characters, no markup: the shape of GU's item descriptions), Chinese in
  lang/zh_*.toml itemData.6142..6157. GU's record getter, names and descriptions work unhooked.

### B5. Selection menu (module/wystone_ui.c)
- GU: uUIItemBox (ctor 0x712584, update vt9 0x713db8, state +0x40) owns a cUIOLeftMenu (object 0, a
  cUIOListWindow). Type 0 (+0x98, 0x5c3fac from 0x713b74) is the village box (mode +0x3c = 0); type 1 is the 5-entry
  box of mode 1 (entries mapped by 0x16502f4: 0, 1, 2, 3, 8). Type 0 has 9 rows, the GUI elements 3, 4, 5, 6, 9, 10,
  11, 13, 31 (0x16328f0), texts Lb_ItemBoxMsg 1, 2, 3, 4, 8, 5, 7, 6, 225 (bytes 0x1632974), written each frame by the
  loop at 0x5c20b0 (`0x56fc58(menu, element, 1, 1, 22, string)`: slot 22 = Lb_ItemBoxMsg, 0x55bac0 -> 0xb84114 gives
  the char *, 0x547564 sets it, 0x545630 shows the element). Entries: 9, 8 while Provision Division is locked
  (0x191688), at 0x714598 (the cursor +0x12c, row = cursor+0xd) and 0x713b74 (menu +0x5c). Confirm (pad
  [0x188c670]+0x6bfc & 0x2000) stores the entry at +0x74 (0x714170), cases 0..8 at 0x7141b4; Manage Equipment (case
  5, 0x714b20) opens the sub-list: sub-cursor +0x150, 0x5c4108(menu, subtype 3, 6 rows), state 3, update 0x718084
  (+0x58 = 1 input, +0x84 the row; B = 0x4000 closes: 0x714598, state 1). Sub-list rows = the menu's elements 18, 19,
  20, 21, 29, 30, texts per subtype 1..5 at 0x5c22d8 (Manage Equipment: 17, 18, 19, 222, 20, 21). The sub-list window
  (element 15, 0x5c2610) and the cursor frame (cUIOListWindow 0x5c56e8) sit at the cursor row x the row spacing. The
  bottom help line: 0x714e34 -> 0x65e5bc(4, 1, 22, string) -> 0x6429a4 (cached by slot / string at help+0x54..0x5a),
  not for entries past 8.
- The GUI is menu_left.gui (eng\GUI\04_lobby\common\menu_left in village\common_<lang>.arc). Its row objects 3, 4, 5,
  6, 9, 10, 11, 13, 31 are Anm_mesM_00..08 (32 instances; 31 is the last, probably added for the ninth row when GU
  added Provision Division), the sub rows 18..21, 29, 30 are Anm_mesS_00..05; 9 separator instances Pol_line00..08 at
  36 px steps. No tenth row object exists. The row capacity is the descriptor 0x5c4cb4(desc, 9, 0, 1, rows table
  0x16328f0, 1, 12, table, 27) in the cUIOLeftMenu init 0x5c1ce0 (0x5c1d48), for every left menu; 0x5c519c copies the
  IDs. HD UI v4 replaces village\common_eng.arc, so shipping a GUI file conflicts: the loaded copy is patched instead.
  GU's and HD UI v4's menu_left.gui have the same layout.
- rGUI fixup: the file is fixed up in memory by rGUI_vt16 0xb7f988 (vtable 0x1794c9c slot 16; the buffer = rGUI+0x64):
  the header's section offsets at file +0xa4..+0x120 become pointers, the counts sit at +0x18..+0x90 (+0x18 the next
  free instance ID, 0xf1 here). It runs once per GUI load, called only through that slot (its one reference); the
  factory 0xb7f1d4 stores the vptr once (0xb7f218), the destructors 0xb7f260 / 0xb7f2e0 again. A patched copy goes
  in through the resource's own allocator vt+0x50 (0xb81274, align 16) and the old buffer out through vt+0x54 (0xb812a4), as
  rGUI_vt15 0xb7f77c frees it.
- rGUI records and index fields (raw indexes / pool offsets before the fixup): animations +0xa4 (24 B: +4 objects u16 /
  sequences u16, +0xc first animation object, +0x10 name, +0x14 first sequence), sequences +0xa8 (12 B: id, 0, name),
  animation objects +0xac (36 B: id, param count, sibling, child, name, class hash, first param, first
  object-sequence, extra), object-sequences +0xb0 (16 B, one per animation object x sequence: byte 2 = param
  overrides, byte 3 = keyframe tracks, +8 first param, +0xc first track), params +0xb4 (20 B: +4 type, +0xc name,
  +0x10 value or pool offset: 2 floats +0x110, 3 bytes +0x10c, 4 vectors +0x114), tracks +0xb8 (24 B, keys at +0x108),
  instances +0xbc (36 B: id, 0, sibling, child, param count, name, class hash, first param, extra), flows +0xc0..,
  strings +0x104. The rows Anm_mesM_00..08 have 22 params each, the last ones in the file (0x435..0x44a), placed by
  their own PosY param (0, 36, .., 288), no keyframes. Pol_line00..08 are animation objects of the animation 'line'
  (11 objects, 9 sequences) that the instance Anm_line (12) plays.
- gui_patch adds 7 instances (index 32 + k, s_add): the tenth row and line below, then the picker's right column
  (four copies of Anm_mesS_00..03 chained after Anm_mesS_05, a copy of Anm_line_s after it), each insertion zero
  padded to 16 bytes. Checked offline (host build of the module's gui_patch on GU's 7 languages and HD UI v4's
  English): GU's instances, the tenth row and line decode as the one-row patch made them, the copies' params, tracks
  and keys equal their sources'.
- gui_patch (slot 16 of each rGUI's own copy of the vtable, before GU's fixup: the hook gui_new at the factory's
  vptr store 0xb7f218 gives it; 0xb7f988's bytes, whose first 0x10 Switch Axe Amped checks (issue #70), stay GU's;
  once per .gui load: a name test on the last instance first): menu_left with GU's
  layout (32 instances, Anm_mesM_00 / 07 / 08 at 3 / 13 / 31, Anm_line at 12, 22 params each, PosY floats) gets
  instance 32 = a copy of Anm_mesM_08 at PosY + 36 (the 08 - 07 spacing) and instance 33 = a copy of Anm_line at PosY
  + 9 x 36: Anm_line plays 'line' sequence 0 (its SequenceId value 0xf4263 = line01), which shows Pol_line00 alone, so
  the copy draws the line at the top of row 9; GU toggles Pol_line01..08 of Anm_line itself by code (cUIOListWindow
  setCount 0x5c5500: list+0x80 = local object indexes 3..10 (0x1632914), shown while index < count), so no tenth
  sequence or animation object is needed. Params go after the last param and instances after the last instance (no
  existing index moves), the two PosY floats and names at the file's end (pool / string offsets are unbounded),
  sibling links 31 -> 32 and 12 -> 33, the next ID + 2, every section offset past an insertion moved. Each new
  instance also gets an instance track and its key, copies of its original's after the last track / key (counts
  +0x3c, +0x40, +0x8c + 2). Every GU GUI file (394 checked) has exactly one instance track per instance (+0x8c of them
  from track index +0x11c; in menu_left the 32 tracks of the file, keys 0..31): the cGUI build binds each to its
  instance by ID (0x91aec0, 0xa34570) and the flow's start applies it (0x91bb58 -> 0xb349c0), setting the instance's
  Execute (bit 3 of +0x54, setter 0xa33b5c, property "Execute", value 1); GU's code sets Execute on the instances it
  creates itself (0x91b718). Issue #67 (4.0.0): without these tracks the tenth row stayed non-executing and drew no
  text (cursor, help line and window right). Checked offline:
  the same patch in Python and the module's C (host build) give identical bytes on GU's 7 languages and HD UI v4's
  English, and every index of the patched file stays in its table. Another layout: a log line, the file untouched, no
  entry.
- The window background: list+0x6c = the descriptor's r3 = instance 1 Anm_Window_main (window_main.gui); setCount
  0x5c5500 -> 0x570468 -> 0x5460ec writes its +0xa4 (0xa368dc) = base + (count - 1) x 1.8, base its own value at init
  (0x546124), so it grows linearly with ten rows (inferred: window_main.gui has no keyframed geometry, 2 bool tracks
  only). Rows >= count are hidden (0x54533c).
- wui_init (0x5c1d7c): a menu whose GUI has 34 instances gets 10 rows (rows table + instance 32) and a 9-entry line
  table; wui_menu_setup puts list+0x60 back to GU's 8 lines, adds the entry to the village menu and shows instance 33
  with ten village rows only.
- uUIItemBox: the entry is the 7th of ten rows, all on screen. +0x70 keeps the ENTRY (wui_entry 0x714040: rows 0..5 ->
  0..5, row 6 -> 9 = the Wystone entry, rows 7..9 -> GU's 6..8; wui_restore_a 0x713be8 / _b 0x7145dc map it back to
  the cursor row), so GU's confirm (0x714154), its refusal of greyed entries 4..7 (0x7141a8, SE 3) and its help line
  (0x714e34) see GU's entries; wui_grey (0x713cac) moves GU's greyed-row bytes menu+0xa4.. one row down from row 6
  (the Wystone row enabled); wui_row writes the label on row 6, GU's labels one row lower and draws row 9's text and
  colour itself (the loop 0x5c20b0 stops at a fixed 9 rows, 0x5c212c) using the element wui_init stores in s_rows[9]
  (s_gui_n - 2). Pitfall: GU's fixed 9-entry row table 0x16328f0 read at [9] gives the next table 0x1632914's first
  word 3 = row 0's instance (row 9's label landed on row 0). `grey[9]` / `g[9]` are menu+0xad, also the sub-list's
  first row flag (0x5c4160 writes +0xad..+0xb2): harmless while row 9 exists only with Provision Division unlocked
  (inferred). With Provision Division locked: 9 entries, rows 0..8.
- Sub-list: confirm opens a 2-row sub-list (wui_open 0x71416c, MID_EXIT 0x714298; subtype 6, which GU's text switch
  skips; texts wui_subtext 0x5c25cc; update wui_sub 0x7140fc in state 3 with +0x74 = 9, past GU's cases), one row per
  slot with its stone's item name. A slot opens the picker in the same window (0x5c4108 with 5 rows, the cursor reset
  by 0x54edec), two columns: left No Wystone, Lv1 Brace, Force, Element, Drive (GU's sub rows), right Lv2 Brace ..
  Drive beside the first four rows; the fifth right cell is empty and never reached (the cursor is set up with 4 rows
  in the right column). Left / right (pad 0x80 / 0x20, stick 0x80000 / 0x20000: the cursor's direction table
  0x162d0c0, inferred) change the column (row 4 goes to the right column's row 3); confirm picks (the other slot's type is refused with GU's refusal SE 3, a greyed entry's, 0x7141a8 -> 0x714060,
  and a log line), back returns to the slots, then to the top list. GU's cursor has no 4-row clamp (setup 0x54edec:
  +0xe = +0x14 = n, +0x12 = 1; move 0x54ee98 wraps at vt+0x2c = 0x54f2e8 -> 0x557d58, +0x14 % +0xe else +0xe = 5; GU
  opens its own 5-row sub-list the same way at 0x7144bc). No code in 0x712000..0x72c000 writes the sub-cursor
  box+0x15d..0x164. Not settled: one build could not reach the fifth row; wui_sub logs the cursor fields after
  cursor_move on each change.
- Picker width (C): the sub window Anm_Window_sub is window_main.gui, a 9-slice whose background Pol_Bg is 20 x 20
  scaled by the instance's SclX / SclY (corners and edges keep their size: ReferenceScale 1), so the window is
  20 x SclX wide (11.5: 230 px) and the row height 20 x 1.8 = 36 px is its SclY step (setCount 0x5c5500 -> 0x570468:
  +0xa4 is SclY). Instance fields and setters / getters: PosX +0x90 (0x545a40 / 0x545a78), PosY +0x94 (0x545ac0 /
  0x545af8), SclX +0xa0 (0x54606c / 0x5460a4), SclY +0xa4 (0x5460ec / 0x546124). No code of the left menu or the
  Item Box sets SclX (the setter's 13 callers are elsewhere), and the cursor frame (0x5c56e8, list +0x88) only gets
  its PosY (row x list +0x58), so wui_subtext doubles SclX while the picker is open, puts the right column (gui_patch
  copies of Anm_mesS_00..03 and Anm_line_s, PosX = one column width at run time) beside it, the cursor frame's PosX
  one column right in the right column, and every other frame (any sub-list or none; 0x5c25cc runs each frame, the
  subtype switch 0x5c22d8 skips to it for subtype 0) restores GU's SclX / PosX and hides the copies. The sub lines
  (Anm_line_s, 'line_s' Pol_line00..04, 226 px) and the cursor (Anm_cursor_s, 225 px) fit one column. The copies'
  lines follow GU's rule for the left column (line k shown while k < the row count), limited to the 4 right rows.
  Each cell's colour is set after GU's (0x5c21c0..0x5c22d4 colour the sub rows by the cursor row through 0x54700c,
  a plain store): highlighted only in the cursor's column.
- Help line: the highlighted stone's item description, own text on the entry and on "No Wystone": GU's help object =
  object 4 of 0x55d2b4([0x1899458], 0) (0x65e5bc), its text setter vt+0x64 (0x6429a4's), its cache +0x54 (u8) /
  +0x56 (u16) cleared so GU's next help text goes through (inferred).
- Storage: each change goes straight into sUserInfo +0x3694 / +0x3695 (types) and +0x3696 / +0x3697 (levels), saved
  with the character (notes/save-store.md); `wystone_sel(slot, &type, &level)` reads it. Texts: the appended items'
  itemData names / descriptions (items.c hands wystone_ui.c the loaded itemData GMD); "Manage Wystones", "No
  Wystone", both help lines and every Chinese string are the mod's own.
- Options not taken: GU's item window (i_box.gui list + detail pane, data source not traced) and the Hunter Arts screen
  (menu_style.gui; many accessors, style-dependent slot counts); a scrolling 9-row menu (the scroll hooks wui_panel
  0x5c2610 / wui_frame 0x5c5700 are gone).
- Open (inferred / not verified): that the menu's open animation leaves instance 33's visibility as wui_menu_setup set
  it; that cGUI+0x298 is the instance count (icons.c reads it so).

### B6. Item bar, use and timers (module/wystone.c)
#### GU's item bar
- The bar's selection is the local player's u16 +0x3298, an index into the pouch manager's 50 slots {u16 item, s16
  count} at mgr+26 (mgr = [0x183a828]; 0..23 the pouch, 32..49 more stacks, 24..31 only while 0x27c7ec(player, 1)).
  Slot getter 0x19b670(mgr, index, mode): 0 past 49. Step 0x19bfcc(mgr, index, back): forward 0..23, 32..39, 40..49,
  24..31 (gated), wrapping to 0 (back table 0x1625bb0), skipping count < 1 and items 0x194250 refuses; callers the
  player's left / right 0x2f7f38, cUIOCPanelItemSelector vt39 0x650d20 (the neighbour chain), cUIOFormItemWindow
  0x562f60, the pouch add 0x19b7fc and removal 0x19d354 (both leave an index past 49 alone). The capacities
  (0x159f710: 50 / 32 / 40 by the mode of 0x3f8634 / 0x3f8678) make 0..31 the pouch and gunner pouch, 32..39 extra
  pouch slots of some modes.
- The local hunter's setup 0x29a498 (inferred: run at the quest start) sets the selection +0x3298 = 40 (0x29aac8) and
  fills the fixed quest entries: slots 40 / 41 / 47 / 49 (0x19cd8c via 0x2f7e5c) and 42..46 (the weapon's items,
  0x2f7e8c; item 74 = none); 48 is not written (inferred). Seen from the start index 40 the bar runs 40..49 (fixed
  items), 24..31, 0..23 (pouch), 32..39, then 40 again: its visible end is after 39, its start 40.
- Drawing: icon cell record +0x18 and colour +0x19 (0x54e96c, called by the selectors' vt38), the name 0x550744 (record
  +0x08 x 2 -> itemData text, cached per panel), the count 0x55080c.
- Use: the request handler 0x2e9d54 (local players, 0x27bcd0), commands 238 / 255: slot 0x287fec(player, +0x3298, 2)
  (0x2eb414) or by item 0x28802c (0x2eb9cc), both at 0x2eb9e0; the item goes to vt+0x5b8 = 0x2f80f8(pl, &kind,
  &action, &flags, .., item) (item use classifier: items 56 Whetstone / 252 Alchemy Whetstone / 362 Whetfish -> case
  0x2f8a2c: kind 1, action 90; gunners only with skill 89) -> the state checks (+0x2506, the current action +0x250a,
  the input windows 0x2eb1f8..) -> 0x2ea230 `+0x2520 = the item`, +0x2500 |= 16 -> 0x2ea654 vt+0x2f8 = 0x2ab670(pl,
  kind, action, flags) (the real action start, with GU's network action message: 0x283090 inside it, inferred).
  0x2f80f8 refuses an item before its switch when 0x28813c(pl, item) (the pouch count) < 1 or vt+0x5bc refuses it,
  and returns `*kind != 255`. The handler's return value is unused (0x29be2c). The radial / shortcut menu lists items
  by their ID (configured sets), not the selection: no stone there (inferred).
- The Whetstone action 0x2d6634 (4U 0xb580dc) = common action 90 (the player action switch 0x2cbfcc on player+0x250a,
  its case 0x2cce08): motion 0x1487, its own frame-96 -> 238 jump (Speed Sharpening), the item use at frame 260
  (vt+0x360 with the item at player+0x2520, unless 0x3a5ed0(mgr, 5, 1)), sharpness / Protective Polish there too
  (0x2ad288, skill 89), a weapon-class sound at frame 274, idle 0x2b6e94 at the end. It runs to 0x2d6a90 (literal
  pool 0x2d6a94..0x2d6abc): step 0 at 0x2d6658 (motion 0x1487), step 1 at 0x2d6700, the frame-260 item use 0x2d67a8
  (`movw r0, #0x2520` just before vt+0x360), the frame-274 sound 0x2d68cc (`movw r0, #0x13c4`), the end 0x2d69b4 /
  0x2d69e0. Ghidra has no function there (reached only through the action switch's case, gap 0x2d5a24..0x2d6e20).
- Pitfall: 0x2b6e94(pl, x, action, 0, 0) is not an action start. It is only `vt+0x68c` = 0x2b6f68 for the hunter
  classes (vtables 0x1746ff0 / 0x17491bc / 0x1749a88), GU's "back to neutral": r1 = weapon drawn (1) / sheathed (0)
  picks 0x2ded64 / 0x2de618, whose r2 / r3 are motion frame / blend numbers converted to floats, then it tail-calls
  0x2831e0 -> vt+0x2f8(pl, 1, 0 or 24, flags) = the sheathed / drawn idle. The Whetstone's own end calls it so:
  0x2d69e0 `0x2b6e94(pl, [pl+0x2505], 4, 0, 0)`. Calling it to start action 90 only set the idle (a stone never
  activated).

#### Port
- Bar slots: the virtual indices 50 / 51 (no pouch slot: never stolen, consumed or saved) hold {stone, 1}, answered at
  the bar's own readers, each MID_EXIT past its 0x19b670 call (GU reads the slot unchecked: never null): wyb_slot
  0x287fec (entry; the local player's slot by index, behind which GU calls 0x19b670: the request handler 0x2eb424 and
  the bar's 0x2d9818 / 0x120fb14; 0x2eb424 itself cannot carry a hook, its next instruction is a branch), wyb_sel
  0x650f04 and wyb_near 0x650fac (selector vt39: the selected entry, then its neighbours; the L / S selectors' vt39
  branch to it), wyb_hud 0x60f34c (HUD), wyb_form 0x563290 and wyb_form_near 0x563350 (form window). Pitfall: the
  neighbour loops at 0x650fac / 0x563350 call 0x19b670 with index 50 / 51, get 0 and read `ldrh r1, [r0]` at address 0
  unless answered.
- Order: wyb_next 0x19bfcc puts the stones between GU's entries before 40 and 40 (forward: after GU's last entry
  before 40, then 40's; back from 40's first entry: the stones), by cyclic distance in GU's order. Ruled out: the
  stones at GU's wrap point (after 31, before 0), which put them right after the fixed items, at the start of what the
  player scrolls through.
- Use: the stone is an item of its own (3071..3078); the classifier hook wyb_classify (0x2f80f8's entry, runs only
  when an item is used) answers kind 1 / action 90 while its slot is ready, else GU's "cannot use" path, and skips the
  pouch-count, vt+0x5bc and skill-89 tests. GU's handler gates the use like a Whetstone's, writes player+0x2520 = the
  stone and starts action 90 with its own network message (+0x2520 travels with it: netPlActionVariableProcedure
  0x2092a8, inferred). Hooks 0x2d6700 (jump), 0x2d67a8 (activate, no item use), 0x2d68cc (no frame-274 sound) test
  "+0x2520 is a stone".
- Damage: damage taken 0x178b00 (4U 0xbe8dfc): wystone_brace at 0x1793f8 (both kind paths meet; r4 kind, r9 hunter,
  sp+0x44 the attacker, inferred). Damage dealt: the hunter handlers 0x176ad0 (melee) / 0x173a24 (shots): attack
  record r6 (+56 the motion value, +0x3a the kind, +0x40 the status bits, the hunter +0xc / +0x70), monster r9; raw =
  attack+56 x .. (blade helpers 0x178030 / 0x178660 / 0x1784d8 fill sp+84 / 88, element 0x17885c sp+76), total raw +
  element at 0x1774f8 (s16 + s20) / 0x173f9c (s18 + s20): Force / Element / Drive and the Apex element rule hook there
  (wystone_dmg_m 0x1769f8 / _s 0x17394c); statuses = monster vt+0x40c (uFestaEnemy 0x9d8b4) per attack+0x40 bit after
  the damage (hook 0x9d8c0).
- Timers: no per-frame hook. The activation stores the quest time; active / recharging are computed when asked from the
  quest manager [0x188ad90]: seconds = (full - left) x limit x 60 / full, full = limit x (int)[[0x2126764]+56] x 60,
  limit +0xcc, left +0x1c (the intruder scheduler 0x3a0f64's own formula; that the clock stands still in the pause menu
  is inferred). FPS_4U is 60 (ruled out: 30, which doubled every duration).
- Effect and sounds (stone_fx): SE 425 and PEL u list-2 record 2900 + element posted on the hunter (efx_on: its attach
  model vt+0x130) through a loaded monster with a frenzy state (frenzy.c frenzy_monster; none loaded: no effect,
  logged); the records are in the frenzy arcs and the Apex arcs built on them (tools/frenzy_arc.py WYSTONE_RECS:
  qe008_024 converted, follow tail, playing once per post). The 1-s pulses (SE 425, PEL 2901) and SE 431 at ready come
  from the quest item window's update (bar_frame from wyb_window, every HUD frame; inferred: the window is in every
  quest, a HUD hidden in a cutscene may pause them). SE 424 / 426 are not played (no 4U request found).

### B7. Item display and icons
- What draws it: cUIOFormItemWindow (GUI/01_quest/hud/hud1_item.gui): its vt19 0x562e2c calls 0x562f60 every frame
  (the selected item via 0x19b670 at 0x563290 = wyb_form, neighbours by 0x19bfcc then 0x19b670 at 0x563350 =
  wyb_form_near; order: 1 forward of 0, 2 back of 0, 3 forward of 1, 4 back of 2, 5 forward of 3), then
  0x54e96c(entry, window, player) for its 6 cItemIconForHud entries at window+0x84 + 0x20 k (k 0 = the selected box,
  1..5 the scroll list; calls 0x562ee0..0x562f30). Entry +4 item, +8 instance, +0xc rect kind, +0x10 icon object,
  +0x14 a second object (`Txt_itemicon_a`, same atlas), +0x18 the cross (`_b`, rect (240, 848)-(288, 896), vertex
  colour (255, 10, 0)), +0x1c cross enable; objects (6, 7, 8), (15, 16, 17), (21, 22, 23), (27, 28, 29), (33, 34, 35),
  (39, 40, 41) from vt18 0x562c48 (table 0x162f1c8), = the .gui's item_wind animation objects. None of them has
  sequence overrides or key tracks: values written stay. 0x54e96c shows `_a` only for items with record +0x14 or the
  skill items, so a stone's `_a` is hidden every frame. The cross (0x54eb44): 0x3f8634(mgr) == 1, +0x1c set, and
  vt+0x5bc refuses or the pouch count 0x19c21c is 0, always 0 for a stone.
- Ruled out: hooks on the cUIOCPanelItemSelector family (base 0x650d04 and the L / S copies of the vt38 icon loop,
  L 0x651434 / vtable 0x17798cc, S 0x651ac0 / vtable 0x1779988): the 3DS-era touch panels, never drawn in a quest.
- wyb_window (0x562f34 `ldr r0, [r4, #0x4c]`, after the window's six 0x54e96c calls; r4 the window, r5 the player):
  a stone entry's icon and its second sprite `Txt_itemicon_a` both take the mod's atlas and the type's cell and each
  draws one part of it, as 4U's 0xb9ed80 splits it: active, f = time left / duration: the top 2 + 22 f of the cell's
  24 texels in the item colour (record +0x19 through 0x560d3c) mixed with the glow (255, 210, 0) by alpha 80 + 50 (1 +
  cos(timer / 20)), the rest below at 55 / 255 of it (4U's black alpha 200 over the icon); recharging, f = recharge
  left / recharge: the top 2 + 22 f at 55 / 255, the rest below plain; ready: plain, after 4U's white flash (alpha 20
  a unit for 12.5 of 4U's 1/60 s units, then back down to 0 at 25: mixed towards white). A part = its sprite's Size
  (cGUIObjTexture vt28 0xa4fbf4) and rect (0x56eec8) cut to it, anchored at the whole icon's top / bottom edge through
  GU's ControlPoint setter 0xa4a9f4 (the vertex build 0xa4e7b4 reads +0xa0 bits 0..3), so only its size and texture
  rect follow the timer. Ruled out: moving each part's centre every frame (PosY +0x84 with +0x54 |= 0x20000 as
  0x545cb0; the sprites are centred, ControlPoint 5): it flickered. GU's values of each sprite (including ControlPoint
  5) are saved at its first stone and given back when its entry shows another item. GU's red cross (entry +0x18
  through 0x56e530(panel, ent+8, ent+0x18, show); GU's own test 0x54eb44: ent+0x18 != [0x163e3d4]) only while
  recharging.
- Atlas: GU's item atlas is resident_eng.arc HD_cmn_icon_GSM_NOMIP (rgba8 512 x 1024 = 2x the 256 x 512 units; HD UI
  v4: 1024 x 2048), rect 0x560918 kind 0 (16 units) / 1 (24 units): ids < 95 on a 10-column grid, 95..106 a position
  list; GU's 104 / 106 hold its own icons, no Wystone shape. No GU icon or file is replaced: the record keeps the
  Whetstone's icon 42, and wyb_window points a stone's sprites at the mod's item atlas (core files
  nativeNX/mhgu_de/itemicon_sd / _hd.tex, tools/ui_icons.py ITEM_ATLASES, GU's / HD UI's size, 4U's art at its own
  spots, 2x / 4x nearest) through icons.c's entry copy (icons_item_own) and sets the rect to 4U's spot of the type;
  any other item drawn on that sprite gets its texture back. No atlas for the texture's size: the Whetstone's icon
  stays.

### B8. Hook cost (MHGU Recomp)
On MHGU Recomp a function holding an IPS hook runs in the interpreter / JIT, and every call into it from native code
crosses into that engine; the cost scales with the call count, not with how little the C handler does (issue #30,
7137c04). Hooks inside GU's generic item code (wyb_rec on the item record getter 0x192530 with 261 call sites through
its wrapper 0x194228, wyb_slot on 0x19b670, wyb_find on 0x19b6e4, wyb_name 0x550744, wyb_icon in 0x54e96c, wyb_use
in the input handler 0x2e9d54, wystone_tick in the hunter status update 0x2a49c0) made every loading screen longer and
were replaced. Counts from dump/gu/ghidra/functions.tsv; runs per town load / frame inferred:

| hook | GU function (size, callers) | runs | town load | per frame |
|---|---|---|---|---|
| wyb_classify | 0x2f80f8 item-use classifier (2120 B, 16) | an item use (bar, radial, shortcut) | 0 | 0, a use |
| wyb_slot | 0x287fec local slot by index (60 B, 39) | the request handler, the bar's 0x2d9818 / 0x120fb14 | ~0 | a few in a quest |
| wyb_sel | 0x650d20 selector vt39 (1100 B, 3) | the bar's neighbour chain | 0 | 1 per drawn bar |
| wyb_hud | 0x60ebc0 HUD (1996 B, 1) | the HUD's selected item | 0 | <= 1 in a quest |
| wyb_form | 0x562f60 form window (1556 B, 1) | the item form window | 0 | while it is open |
| wyb_next | 0x19bfcc bar step (464 B, 5) | left / right, the neighbour chain | ~0 | a few in a quest |
| wyb_window | 0x562e2c item window vt19 (296 B, 0: vtable) | the quest item window's update | 0 | 1 in a quest |
| wystone_whet_* | the Whetstone action (case of 0x2cbfcc) | action 90 only | 0 | during a use |
| wystone_dmg_m / _s, brace, status | 0x1769f8 / 0x17394c (132 B), 0x178b00 (408 B), 0x9d8b4 (80 B, 94) | hits / damage | 0 | per hit |
| gui_new | 0xb7f218 in the rGUI factory 0xb7f1d4 (vptr store; gui_patch runs from the vtable copy) | each rGUI created | one per GUI loaded (a name test) | 0 |
| wui_init | 0x5c1ce0 cUIOLeftMenu init | a left menu's creation | 0 | 0 |
| wui_row / wui_subtext | 0x5c1fa4 left-menu draw (7840 B, 1) | rows / sub-list texts | 0 | 1 per open left menu |
| wui_menu_setup / count / entry / restore_* / grey / open / sub | 0x5c3fac, 0x714598, 0x713b74.., 0x713db8 | the box | 0 | box only |

Also possibly costly at loads (another area): `quest_award_star` 0x3b87ec sits in a loop of ~1500 quests per call
(when it is called: not traced). Measure town -> town on the Recomp with MHGU_JIT=0 and MHGU_INTERP_STATS=1 against
main.

Measured 2026-12-06 (MHGU_INTERP_STATS=1, 5 s windows; the run needs `2>/dev/null` or log.txt is not written), three
quest hooks:
- quest_award_star keeps the clear-award counter 0x3b85d8 interpreted, and that counter runs once per quest departure
  (a ~150 ms stall after the confirm button): its duplicate test walks the rest of the 1626-entry list for every entry
  through the getter 0x39bd1c, ~1.3 M native calls a run. quest_award_star stays; the new mid hook quest_award_dup
  (0x3b9718, module/quest.c) answers the same test from a table of each ID's last index.
- quest_group_fix (the rename, on the loader step 0x3b7de8) ran on every poll of the loader thread 0x3b7cf8. The
  rename moved to the quest_group parser exit (quest_group_append), once per list. The thread and the step stay
  interpreted (QUEST_LIMIT_SITES words in both), and the thread's large count is a busy wait: it calls the step with
  no sleep until fewer than 32 questData loads are pending, so it costs no load time.
- rGUIMessage loads (~1300 a second in a hub load): calls from interpreted code to recompiled functions run natively
  (MHGURecomp's dispatch; the old dup loop counted ~11.5 instructions an iteration, its body without the getter), so
  GU's own parse was ~150 instructions a load. The ~16800 were gmd_text_loaded (module/gear.c) scanning every data
  file's TXTA for every GMD: it now keeps the names TXTA targets, gathered once, and returns for any other GMD. The
  exit hook item_text_loaded became gui_message_new (module/items.c: the factory's vptr store 0xb83798 gives each
  rGUIMessage a copy of GU's vtable whose slot 11 runs GU's load, then our texts; GU's vtable is not written).
- Recomp's `ms/s in the interpreter` includes the native code that interpreted runs call. After the fixes (test
  2026-12-06): quest launches lose 6-12 frames (27-36 before), with no interpreted work above the town level at
  the launch; hub loads still lose 12-23 frames, and no interpreted work in those windows is large enough to explain it.
- Paired runs, same route, the mod then GU without it (MHGU_LOG_FILES=1, 2026-12-06, after the name filter): lost frames
  with / without the mod: Hub arrival 13 / 8, quest launch 9 / 4, back to town 9 / 9. The ported quests are loose files
  (GU's hub quests come packed in loc/arc/quest/gq.arc, gq2.arc): 96 quests x 8 files at each Hub arrival and again on
  the way back, read in ~15 ms, so the reads cost nothing. gui_message_load is ~1600 instructions a GMD (16800 before),
  with the same text appends. A hunt: 600 frames both ways, ~0.5 ms less sleep a frame with the mod (gear_has_skill
  ~7000 calls/s, the Wystone window 0x562e2c, frenzy_frame).
- Next round (same stats run): gui_patch kept the whole .gui fixup 0xb7f988 (4720 B) interpreted, ~82000
  instructions a load, ~60 loads a Hub arrival: each rGUI now gets a vtable copy (gui_new at the factory's vptr store
  0xb7f218) whose slot 16 runs gui_patch, then GU's fixup natively. gear_has_skill (~280 instructions a call, ~200 k
  calls in the run) answers GU's test at once for a skill no SKIL entry grants (a mask built with the once-only
  table); hooking the skill builder 0xdf824 instead (the bitfield at +0x3dc from the 20 skill IDs at +0x3a0) would
  leave the check native, but the builder runs from 14 call sites and other readers of the bitfield would see the
  granted bits. board_put 0x3bb318 (~2800 instructions a put) was mostly tour_board: port_quest_owner /
  port_tour_of walks for every GU quest (now one bit of an ID bitmap) and, for every quest of a tour's board, the
  tour's lookup and a board_put that GU's duplicate scans refused (now once a pass: a tour's star is cached, its
  placement kept until GU's board counts fall, i.e. a new pass). The board functions stay interpreted (the
  QUEST_LIMIT_SITES words in them), and so does the clear-award counter (quest_award_star; ~1 M instructions once
  per departure, left as it is). Measured on the same route (2026-12-06): the fixup is gone from the stats,
  gear_has_skill ~57 instructions a call (283), board_put ~2100 a put (2800: GU's own loops are the rest), the same
  board and tour placements as before; the frames lost per 5 s window at loading screens stay within noise.

### B9. Expected behaviour and logs
- Item Box (village): ten rows on screen, "Manage Wystones" the 7th (after Manage Equipment), separator lines under
  every row; Equipment Set, Change Style/Arts and Provision Division one row lower, each opening its own screen; a
  greyed entry still greyed on its new row. Help line: "Choose the Wystones you take on quests." Log (once per
  menu_left load): `wystone ui: menu_left patched: 32 -> 34 instances, 1099 -> 1143 params, row 32 at y 324, line 33
  at y 324, 29808 -> 30864 bytes` and `wystone ui: frenzy package installed ...`. Without the frenzy package: GU's 9
  rows, no entry (`... missing: the Item Box entry hidden`); with another UI mod's layout: `menu_left has another
  layout ...`, GU's rows.
- Menu: `wystone ui: open (slots t0 / t1)`, `wystone ui: slot k = type t level l`, `... is the other slot's`, `wystone
  ui: picker row r: cursor rows 5, total 5, page 0 of 1, count 5`.
- Quest: `wystone: hunter X: stones t0 Lvl0 / t1 Lvl1`; the first time each stone is on screen and at each state change
  `wystone: item window entry k: stone t <ready / active / recharging>, N% left` (k 0 = the selected box, 1..5 the
  scroll list). A use: `wystone: hunter X stone t Lvl (slot k) active N s at T s` with N = 110 / 80 / 70 / 65 (Brace /
  Element / Force / Drive) and `mhgu-de: efx post id 2900 on a unit -> <not 0>`; without a frenzied monster
  `wystone: no monster with a frenzy state loaded: no effect`; every second `se4u: SE 425 at unit`, `efx post id 2901`;
  at the recharge end SE 431 and `wystone: stone t (slot k) ready`. Hits: `wystone: hit kind ..: raw x120% ..`
  (Force), `Brace: damage taken ..`.
- LDN: the other hunter's stone use plays the short swipe and 4U's effect on that hunter and logs its activation with
  its hunter address; nothing is consumed on either side.

### B10. Open
- LDN sync of a remote hunter's stones beyond the marked action.
- Drive's +0.05 branch; the overcome k = 0.5 cases (4U weapon / motion IDs).
- 4U Wystone use / HUD / recipes / unlock writers were not traced (writers of save +0xd80 / +0xd82 in dump/mh4u.asm;
  references to items 1237..1240 / 1725 / 1813..1816 in 4U's shop, combine and request tables): not needed with
  everything unlocked.
