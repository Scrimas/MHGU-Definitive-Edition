# Berserk Tetsucabra port: plan (from 2026-11-10)

One package (`monsters/berserk_tetsucabra`), one allocations.toml entry (`berserk_tetsucabra`). Facts: C = read in code / data,
S = strong, G = guess. 4U addresses: the v1.1 exe (dump/exefs_v11), read 2026-11-10.

## Phase 0: identification (C)
- 4U: Berserk Tetsucabra = em 91 (emName 91), arc em091.arc, run by 4U's uEm022 (code block 0x747024..0x75db40) with the
  Tetsucabra (em 21), the Zamtrios (22) and the Tigerstripe Zamtrios (92).
- GU: Tetsucabra 0x42 (em066, registry 54), Drilltusk Tetsucabra 0x442 (variant 4, registry 55); GU ships em066_00 and the
  Drilltusk only, 0x142 is free.
- Port ID 0x142 (Tetsucabra variant 1, registry 150). GU's class uEm066_00 runs it (package.toml gu_classes): vtable
  0x17e32bc, slot 125 0xf662f8 (the action dispatcher: rage / weak checks, then the switch on the action category
  +0x73e0), slot 132 0xf6681c (parts states, state 0 first).

## Classes and species tests (C unless marked)
- 4U's 32 tests of em 91 (`ldrb [W+0x1c0]; cmp #91`): 9 are family tests (21 / 22 / 91 / 92 chains: it takes the
  Tetsucabra's branch; GU's class runs the Tetsucabra family only); 17 test it alone inside uEm022 (functions 0x74a024,
  0x74a70c x2, 0x74acac, 0x74b0dc, 0x753d78 x2, 0x754398, 0x758880, 0x7591b4, 0x759dbc, 0x75a16c, 0x75a490, 0x75a858,
  0x75a9b4 x2, 0x75b448); 6 sit outside: 5 in uShell033 (0xc7f9dc, 0xc7fad8, 0xc7fff0, 0xc801e4, 0xc80658; CORRECTED
  2026-12-07: not "uShell029..033"; 0xc7f8e4 tests #21, not #91) and 1 in 0xbe9c64 (class not identified). Also em 91
  only: 0x74f4fc (missing from this list until 2026-12-07).
- GU's uEm066_00 reads the variant byte (this+0xb5f5) 31 times in 23 functions: 11 test variant 4 (the Drilltusk), 5
  variant 0, 15 variant 1 (CORRECTED 2026-12-07: the 15 "variant 1" tests belong to the next class after uEm066_00 in
  the binary, not to uEm066_00; the pattern after a motion start (0xaff40, [[this+0xcac0]+0x10] = 1 for categories 1, 2,
  3, 7) is that class's, G for what it does).
- 4U's dispatcher tail (0x758b44) clears the same kind of flag ([this+0x8d88]+0x10) and then calls 0x922c78(this,
  [W+0x410] x 0.95); who sets it in 4U and what that call does is not traced (G).
- The AI comparison of 0.1.1 (C unless marked). 4U uEm022 slot 44 = its dispatcher 0x758880 (GU slot 125 0xf662f8), slot 51 =
  its AI condition switch 0x759dbc (GU slot 133 0xf660bc, which answers conditions 13..17 only). Pairs by the attack and
  motion IDs both start (the same numbers in both games): 4U 0x74acac = GU 0xf61038 (motions 0x407 / 0x420, attacks 12 /
  36), 4U 0x75a16c = GU 0xf615e0 (attacks 16 / 18 / 20 / 22), 4U 0x754398 = GU 0xf63184 (0x41c / 0x41d, attacks 30 / 33 /
  48 / 49), 4U 0x753d78 = GU 0xf62840 (0x411). Where GU's twin has a variant test, it is the Drilltusk's (variant 4).
  - AI condition 15 (4U 0x75a088): "is it em 91". GU's slot 133 returns 0 for 15. The 4U table (its and the Tetsucabra's,
    the same 9 places, `6f 00 0f`) branches on it to actions 7/88..7/90, which GU's class runs: without a fix it always
    took the Tetsucabra's way. PORTED 0.1.1 (module/berserk.c berserk_cond_c, hook 0xf660bc): 1 for it.
  - AI condition 14 (4U 0x75a014): the tusk level from part 0's count, its thresholds 2 / 3 (the Tetsucabra's 1 / 2). GU
    reads both thresholds from shared data (enemy+0x75f0, per rank band). PORTED 0.1.1 in the same hook: 4U's 2 / 3.
  - Its tusk hits (4U 0x75a16c): PORTED 0.2.0 (module/berserk.c berserk_tusk_pick 0xf615e0, berserk_tusk_swing1 / 2 0xf61038 /
    0xf62840): below tusk count 3 attack 50 on slot 0 at frame 158 / 116 and attack 51 on slot 1 at frame 170 / 128, from 3 on
    attack 52 on slot 0 only. The earlier note here ("4U 46 records of 40 B vs GU 57 of 32 B, numbering differs") was WRONG:
    4U em021's table has 57 records too, and as GU's 32-B form (emdata4u.attackdata) records 50..55 equal GU em066_00's byte
    for byte (C), so GU keeps them under 4U's numbers. GU's own k = 1 / 2 calls (frames 162 / 166, 120 / 124) are the
    Drilltusk's (style [[this+0xcac0]+0x30] = 2) and are skipped for it.
  - The dispatcher's flags (4U 0x7589b0: [this+0xca8] |= 4 from tusk count 3, else 2, em 91 only): [this+0xca8] is the
    MEF condition word (bits 1 / 2 = values 2 / 4), DONE 0.2.0 by the core b0gate (module/berserk_fx.c bt_bits; see "On
    core 3.0.0"). The older note "GU stores a level 1..4 at +0xb5f8, open" is closed by that.
  - Its other 4U branches, all PORTED 0.2.0 (2026-11-22): 0x74a024 slot 39 + 0x75b448 (the red-hot glow), 0x74a70c (1/85),
    0x74b0dc (its rocks), 0x753d78's frame calls (tusk hit k = 1 at 128), 0x754398 (rank bits 7 / 8, and its em-91 turn
    0x754548: module/berserk.c tusk_turn), 0x7591b4 / 0x75a490 / 0x75a858 (the hot rock), 0x75a9b4 (its charged
    boulders). Sections below.
  - Actions 1/69 and 1/77: in its appended 4U script g16 s0 only; GU's category-1 switch (0xf5dad0) ends both at once (its
    default case). Whether GU's engine asks for group 16 is open; no freeze either way.
- Its AI table: 4U em091_cmd (its own) in GU's language where the engine needs it (tools/build_berserk_arc.py cmdtbl():
  g0 s0 / s1 / s9, g20 s0, g4 s0); 4U scripts past GU's count of a group appended (g7 s0, g16 s0, g18 s0..s2); g18 s3
  (4U op 0x8c, no GU twin) left out. Whether GU's class asks for groups 7 / 16 / 18 is open. Every action the table names is
  one of GU's class but 1/69 and 1/77 (above).
- Shots: PORTED 0.2.0 (its thrown rocks: a family copy with its 4U effects; its charged boulders: its own classes for 4U
  uShell033 kinds 2..5 and uShell013 27 / 28; sections below). 0xbe9c64 -> 0x759378 (hits on the hot rock): GU's twin
  not found, done by part 7's damage counter (DEVIATION, "Hit blasts").

## Assets (C)
- tools/build_berserk_arc.py: em066_01.arc (683 entries, own file IDs 0x10a80..0x10a97), GU's own variant layout
  (em001_02.arc): its own files under em066_01, the files shared with variant 0 under em066_00's paths and IDs (a normal
  Tetsucabra meets it in 11141, so no file under a GU path may differ from GU's).
- Model: 4U MOD + MRL from GU templates, albedo + GU specular maps; its 4U normal map left out (no place in GU's
  templates, a DEVIATION). Parts states: GU's layout; 4U group 50 (its frenzy look) hidden in GU's base state 0.
- Motions: its 4U lists (LMT 67, banks 0 / 2 / 3 / 4) with GU's finer tracks where GU has the motion, only where the
  frames agree.
- Data: its 4U dttune values (base HP 4200, the Tetsucabra's 4000) + GU's retunes of the species where its bytes equal
  the species'; its 4U attack / hit / body / camera / dtbase records equal the Tetsucabra's (asserted): GU's shared files.
- Carves (tools/hagi_berserk.py): 4U G body / shiny tables in s4, GU's filler in s0..s3. Sound: its 4U call / waves /
  bank / request (tools/snd4u2gu.py).

## Effects
- tools/efl4u2gu.py effect_set: its EFLs and the qe families its MEF names, PEL u list 1 from the MEF, list 2 = GU's.
  GU's common effects on the motions GU shares with it, and there GU's dust instead of its 4U sand (the rule on
  environment effects); its 4U common dust and own sand at 1x (the Desert Seltas' lesson).
- 23 4U ground-flag records as world records on its ground (module/berserk_fx.c, called from Tidal Najarala's two PSL
  hook sites); the ground kind by 4U's bit rule, 0x1040 (lava) keeps kind 2. Area colour: the median of the Sunken Hollow
  and Volcanic Hollow soils (GU bakes one colour per file, a DEVIATION).

## Routes (C)
- The Sunken Hollow (map 13 while 11141 runs): the Sunken Hollow package's rebuilt Tetsucabra files (map_com m31). Its
  4U stage data and routing equal the Tetsucabra's on stages 2 and 15 (one sleep / eat function, uEm022 slot 66).
- GU's Volcanic Hollow (map 12, 11254): GU's own Tetsucabra records, compared 2026-11-22 after the user's test (C): 4U em091 on
  stage 15 (tools/routes4u.py em091 15) has areas [1, 2, 3, 8, 9] and the stay timers 1: 120/120/240, 2: 90/60/300, 3:
  30/60/150, 8: 150/60/240, 9: 90/120/300 = GU's em066_00 map_info block 12 to the second; sleep 9 / eat 8 = 4U's uEm022
  slot 66 0x75d138 for stage 15 (sleep 0x75d1d4 mov 9, hunger 0x75d234 mov 8) = GU's block 12 words 2 / 1. Spawns: area 8 in
  both quests = 4U's spawn records (tools/build_berserk_quest.py spawns_4u).

## Quests (C, tools/build_berserk_quest.py docstring for every source)
| GU | 4U | where | what |
|---|---|---|---|
| 11141 | m10803 guild G1 | hub G1, Sunken Hollow (the alias, [[stage]] monster_quests) | hunt it (standin_alt 0x442); intruders Tetsucabra 80 % (slot 2) / Rajang 20 % (slot 3); sub: wound its jaw |
| 11254 | m10916 guild G2 | hub G2, Volcanic Hollow | hunt all: it, then a Rathalos (round 1), then a Gravios (round 2); sub: deliver 1 Large Wyvern Tear |
- Not ported: m10917 (an Azure Rathalos hunt with it as one of three intruders: GU has no Azure Rathalos).
- GU intruders: boss slots 2..4 with one share byte each at +0xD2..+0xD4 (S, GU data rule over its 417 intruder quests:
  they sum to 100 on the slots that hold a boss) = 4U's chances; +0xCC..+0xD1 = q11124's (GU's always-an-intruder bytes,
  meaning not traced, G); +0x16F bit 3; one intruder icon 106.
- Hunt all: GU objective type 3, category 5 (every GU type-3 quest), template q11235 (GU has no G2 hunt-all on a field
  map) re-staged 6 -> 12; GU's G hunt-alls also hold +0x55 = 1 / +0xB2 = 8 (not traced, the template's 0 kept, G).
- Rows: 11141 GU's G1 Tetsucabra (q11110: 60 / 81 / 84; the intruder Tetsucabra HP by 4U's block 2 over block 0: row
  54), Rajang GU's G1 intruder record (q11108); 11254 all three GU's G2 Tetsucabra record (q11235 slot 2: 56 / 86 / 85):
  GU has no G2 Rathalos or Gravios.
- Small monsters: 4U's first set as a GU emSetList. Box: 11141 q11107's; 11254 GU's G3 Volcanic Hollow hunt q11309
  (Cool Drinks; its slots 0..15 equal GU's G2 box).
- Frenzy: 4U spawn byte +0xF on 11141's intruders dropped (GU has none).

## Hitzones, parts, breaks (C)
- Its hitzones and break groups are 4U's. Break rewards (tools/items_berserk.py): 4U's G groups 0 / 2 / 3 / 4 on GU's
  Tetsucabra record conds 10 / 20 / 30 / 40; 4U group 1 (frenzy crystals) has no GU part.

## Items, armor, weapons
- Materials: 4U 1348..1351 -> 3063..3066; Vicious Visage, Massive Bone, Paddock Cream, Large Toad Tear are GU items of
  the same name. Quest rewards: Strong Armor Sphere -> King Armor Sphere (Gogmazios' rule), the two nectars left out (GU
  has none).
- Armor (tools/gear_berserk.py): 4U Tetsucabra Z, models 428 / 429, template GU Tetsucabra X (817 / 818), defense 80 /
  43 -> 105 / 62 (Tetsucabra X's GU / 4U ratio), the template's 6 level rows with Hyper Tetsu. Shard -> B.Tetsucabra
  Shard; FreeElemnt dropped (GU has no hidden elements); Rhenoplos Bone -> Large Herbivore Bone; colour 4U's 0x10. The
  20 model arcs with --opaque-tint: 2 tinted materials (female helm and arms 428) had FTransparencyAlpha and now take
  plain FTransparency (the build log), the others had it already. Not yet seen in the smithy.
- Weapons (tools/gear_weapons_berserk.py): GS Rampage Blade -> Temperline, HBG Tetsu Pyrotechnus -> Pyropinnacle, LS
  Rampage Edge -> Ironsong, GL Rampage Cannonlance -> Firebelcher; own models 105 / 48 / 89 / 91; blast (GS, LS), fire
  (GL); raw / element on GU's balance; three keep their 4U sharpness rows (KIRX). Left out (less than half its
  materials): LBG Ballista Demolisher, DB Alated Insect+ / Salamanders / Savortooths, HH Naja Warning.
- Names: none of the 18 (8 weapons, 10 armor pieces) is a GU weapon / armor name in any of the 5 languages (C,
  2026-11-10), so none carries Monoblos' " (4U)" label.

## Notes, names, icons
- Hunter's Notes entry 134, threat 6 (tools/notes_berserk.py); name = 4U emName 91 in monsterName's dummy3
  (tools/name_berserk.py); board / quest icons: its cell (ui_icon 210, icon_4u 100).

## Core change: monster quests on a stage map
- allocations.toml [[stage]] `monster_quests`: quests of monster entries that play on a stage package's map (the
  alias, its routes and board name while they run). module/port.c port_stage_guest_owner / port_stage_running, module/
  stage_alias.c stage_name_swap, module/build.py stages_c (PORT_STAGE_MQ 16), tools/alloc.py checks them. 11141 needs the
  Sunken Hollow in the core.

## Limits (notes/porting-guide.md)
- Save: it leases a slot per quest (save = "lease"); its armor create record is past the save's 576 listed bits: the
  mod's store (module/gear.c). Removal leaves the save as GU's.

## Deviations
- Normal map left out; area colour one median for two maps; frenzy of 11141's intruders left out; FreeElemnt dropped;
  Rhenoplos Bone -> Large Herbivore Bone; Strong Armor Sphere -> King Armor Sphere; nectars left out; raw / element on
  GU's balance.

## The user's first test (2026-11-22, log Ryujinx_2026.1008.52_2026-11-22_15-14-34, 11141 then 11254)
- 11141's normal Tetsucabra: 4U m10803's intruder list (80 % Tetsucabra / 20 % Rajang, both frenzied in 4U: dropped), so it is
  4U's (C). Its AI ran 4U actions (7/82, 7/116, 7/119 / 135..137 boulders, 7/120 / 122 with the G-rank turn, 7/80 / 83 /
  87 / 88 / 129 / 55 / 6, conditions 14 / 15 answered), no action stuck (the short ones are rage / flinch breaks). Both
  quests: it stayed in area 8 (short fights), so no route, sleep or eat was seen; the data are 4U's (Routes).
- "Looks oiled": its 4U body keeps the gloss mask in its normal map's alpha (BM alpha 255), the old BM-alpha specular map
  was white: FIXED by TETSU_BODY (build_berserk_arc.py: GU em066_00 mat 0 with GU's normal map and gloss map of the same
  4U data, its own albedo; asserted: its 4U normal map = the Tetsucabra's, r 0.99). Before that its normal map was left out.
- "A turning lava lump stays in the air next to its head" (11254, after boulders 5 / 7, kind 4, placed on ground found 460 /
  600 above its floor): the effects posted on a boulder outlived it (the second look was not kept, the others only stopped,
  not killed): FIXED (berserk_boulder.c K_EFX2, bt_efx_kill). The ground search is 4U's (0x2bad24 = GU 0x183ad0: start =
  the upper point + max(lower - upper, 100), C both): a rock in front of it takes the boulder as in 4U; the log now prints
  the point before the search and its angles.
- "The normal rock and the lava rock in its mouth look wrong": not decided by the log; S: its rock is drawn with
  the body material too (oiled the same way); asked the user to look again after the fix.

## The user's second test (2026-11-22, log Ryujinx_2026.1008.52_2026-11-22_15-59-03, 11141; screenshot: half brown, half lava rock)
- "Two textures in its mouth, the lava rock and the normal Tetsucabra's": GU's own held rock (C): uEm066_00 slot 116 0xf67384
  posts PEL list-2 effects by index 1000 + k (table 0x16a780c: 1001 -> 10 = em066_00_004 at joint 131, 1002 -> 12, 1003 /
  1004 -> 50 / 60), from its action-set callback 0xf5b104 (2/83..2/86, 2/253 / 254, 1/83, ...: 0xf5b25c / 0xf5b5e4 /
  0xf5b768) and 0xf5c3fc (0x412 / 0x901 frame 35 / 115), handle this+0xcad4 (every reader tests it for 0; its rock crumble
  1003 / 1004 only while it is set, 0xf5c300). 4U 0x7591b4 posts uEffect002 40 (em021_005) for the Tetsucabra and 51
  (em091_005) INSTEAD for em 91; uEm022's only uEffect002 posts are those two (0x759248 / 0x75927c). FIXED: hook
  berserk_rockfx (0xF67384): 1001 / 1002 not posted for it (module/berserk_rock.c berserk_rockfx_c); the Tetsucabra and the
  Drilltusk keep GU's.
- "The stones still float in the air, in the move where it sets the rock down": its rock effect (9100) was only stopped
  (mode 0) when the rock cools (0x407 frame 148 = state 1, the log: "rock cools (state 1, motion 407 frame 148)" five
  times; 0x411 frame 108): its lava lumps stayed where its mouth was, as the boulders' effects did in the first test (so
  the first test's "lump next to its head" was most likely this one too, S). FIXED: killed (mode 1). GU ends its own rock
  at the same frames (0xf5c19c: 0x407 from frame 148). G: 4U's EFL ends by itself (no handle in 4U).
- "Its head should glow red when the lava lump in its mouth explodes": 1/85 never ran: "1/85 ended by a5cc0" (the log, at
  the one blast, state 3 in 0x40f frame 77): the check of the engine's slot-125 return address was 0xa5cb8, the blx is at
  0xa5cbc (C), so LR = 0xa5cc0. FIXED (berserk_rock.c THUNK_RET). With it the glow (frame 1), shake (8), attacks 53 + 54
  / 55 and sounds 224 / 241 (12) run.
- 4U posts the rock in its mouth in seven places, not one (C): the frame-35 test of 0x407 / 0x412 (0x75a4d4) and the step
  0 of 1/83 (0x40b), 2/83 (0x40c), 2/84 (0x40e / 0x40f, seqStart1 record 0xe0a734), 2/86 (0x410), 7/116 (0x411), 7/128 /
  7/129 (0x421) (0x7561b4, 0x7485e4, 0x753c00, 0x753cc8, 0x753eb8, 0x74b584; tables 0x75536c / 0x7533f4 / 0x75626c).
  PORTED (berserk_rock.c carry_motion): once per action when its motion runs, when no rock is there.
- "It does not run around with the rock in its mouth": its AI is 4U's (em091_cmd); the log shows 2/84 (0x40f, the run with
  the rock) once and 2/86 (0x410) once after 1/82, the others go 7/129 -> 7/116 (C: the log). Not changed.
- "The normal Tetsucabra spawns at once in its area": 11141's intruder timing was GU q11124's (+0xCC 64 00 64 = 100 %,
  minute 0, 100 %). 4U m10803 (tools/tour4u.py intrude_4u, C): 30 %, from minute 10 at 10 % (a miss retries 3 minutes
  later at +10 %), area 8 (its spawn record). FIXED (build_berserk_quest.py): 4U's three bytes.
- Boulder placement checked (C both): y = the ground found + its radius x 0.25 (350 / 200: 87.5 / 50 above the ground).

## Open (a test log tells)
- In-game: none of it is played yet. The log lines `btport:` show its actions, motions, HP and part counters, and each
  answer of conditions 14 / 15 (0.1.1).
- Every 4U em-91 branch is ported (0.2.0); a log shows whether they run: `btport: rock` / `blast` / `glow` / `boulder` /
  `shell` / `bt turn`. Whether GU's engine asks for script groups 7 / 16 / 18 (1/69, 1/77) only a log tells.
- 11141: whether an intruder comes and which (80 / 20); 11254: whether the Rathalos comes after it and the Gravios after
  the Rathalos, and the quest ends with the Gravios.
- Its routes on GU's Volcanic Hollow; Tetsucabra Z in the smithy (colour, the user's eyes); the weapons' looks.

## On core 3.0.0 (2026-11-22, 0.2.0)
- With the Sunken Hollow map package 0.4.1 (maps/sunken_hollow notes section 23): allocations.toml stage_alias = [13,
  31] and package.toml requires = ["sunken_hollow"] replace the 1.9.0 [[stage]] monster_quests; 11254 on GU's Volcanic
  Hollow keeps GU's area data (module/port.c port_running_alias). package.toml kind / class "Amphibian" (GU's class of
  Tetsucabra) / requires_core 3.0.0.
- Chinese text (zh_CN / zh_TW, 54 strings): GU's own terms (鬼蛙 Tetsucabra, its X armor names as 鬼蛙Z.., item forms
  的厚鳞 / 的重壳 / 的超规格牙 / 的刚爪, 火药岩, 地底火山, GU quest texts q101 / q303 / q521, 大颗龙泪); its name 狂暴鬼蛙 is
  this project's (no Chinese release names it). Added by hand: translate.py apply is not run in a checkout where the
  other monsters are not built (porting guide). translate.py check: 0 missing, 0 unseen glyphs.
- MEF b0 (tools/gate4u.py berserk_tetsucabra, added to PORTS: em091 runs on uEm022 like Tigerstripe): 9 conditioned
  records its PSLs post, all GATED since 0.2.0 (module/berserk_fx.c s_b0_em066_01 / em066_01_b0port in module/b0gate.c,
  the 4U reading in its comment, C): bits 1 / 2 by the tusk count every frame (4U dispatcher 0x7589b0, em 91 only: 3 and
  more -> 2), records 7 / 11 vs 20 / 21; bit 6 only in 7/56 (0x74f1b0 r3 = 1), record 1; bits 7 / 8 by the quest rank in
  7/121 / 7/122 (0x754398), records 35 / 36 vs 40 / 41 (its +0xa1 flag of [this+0x8d88] is only ever written 0 (0.3.6, C); G rank
  takes bit 8 anyway). gate4u's "outside" stores of bits 2 / 6 test em 22 / 92 (Zamtrios): never for it. Its MEF's other
  b0 records 0 / 517 / 518 / 519 are posted by no motion. build_berserk_arc.py asserts the table against the MEF.

## The rest of its 4U branches (inventory 2026-11-22, C unless marked; user: finish all before the test)
Of 4U's 32 em-91 tests, the family tests (21 and 91 take one branch: 0x74a074, 0x74a49c, 0x7594b0, 0x75960c, 0x759bec,
0x759d28, 0x759da0, 0x75a380, 0x75a444 / 0x75a470, 0x75a820) need nothing: GU's class runs the Tetsucabra's branch.
Done: 0x758880 (MEF bits, b0gate), 0x759dbc (AI conditions 14 / 15), 0x75a16c + 0x74af18 / 0x753ee0 (tusk hits), 0x754398's
bits 7 / 8. Open, in GU nowhere (no twin):
(Read 2026-11-22 for the port; all PORTED 0.2.0, see the sections below. The readings as they were:)
- Its "hot body" mechanic: 0x75a490 (every frame, from the family switch 0x759bec): in motions 0x407 / 0x40b at a frame test
  (0x94a50c) 0x7591b4 spawns uEffect002 51 (table 0xfd0b94: group 67 element 5 = em091_005; the Tetsucabra's 40 = em021_005)
  and sets the flag [this+0x8d88]+0x44; for em 91, while set, 0x75a858 (motions other than 0x422 / 0x423) steps a state;
  at state 3 it clears four floats (+0x48..+0x54) and requests action 1/85 (0x94ef9c(this, 1, 85)). 1/85 (category-1
  table 0x75536c, index 85 -> 0x74a70c) sets attacks 54 (slot 1) and 55 (slot 0) and, for em 91, joint sounds 224 / 241
  (0x304c34). GU's category-1 switch 0xf5dad0 ends at 1/83 (1/84, 1/85 take its default): the whole action is missing.
- The mechanic read in full (C; the user's 4U video, Notivago Hunter "G-Rank Berserk Tetsucabra is Insane!", 15:40: the
  lifted shield rock glows red; 13:58: two thrown rocks explode): while it holds the shield rock (motions 0x407 / 0x40b,
  0x75a4b0 + frame test 0x94a50c) 0x7591b4 posts uEffect002 51 (em091_005) and sets [this+0x8d88]+0x40 = 600.0 and the
  flag +0x44. Every frame (0x75a490, em 91): up to four timers +0x48..+0x54 each post a shell (0x661c5c, kind 196, at
  +0x58 + 16 k) when they run out; then timerDown(+0x40). 0x75a858: in motions other than 0x421 / 0x422 / 0x423 a value
  at or below 0.0 answers 3 -> the four timers cleared, action 1/85; else by motion (0x407..0x40f table, 0x410, 0x411,
  0x421.., frame this+0x28c against 0x75a9a8 / ac / b0) 0 / 1 (the flag cleared: no explosion) or 2 (keep). Action 1/85
  (0x74a70c): step 0 starts its motion; step 1 at frame A sets W+0x1c9 bit 8 (0x75b448's material walk), frame B
  0x910c6c, frame C tusk count < 3 -> attacks 53 (slot 0) + 54 (slot 1), else 55 (slot 0); em 91: joint sounds 224 / 241
  (0x304c34). Records 50..55 are its blast attacks (status byte 9, the others 1).
- Details for the port (C): 0x7591b4 for em 91 = 0xc0a9d4(mgr, 51, area, this, s0 1.0, [sp] joint 131, &offset (0, -230,
  140), mask -1, 0) -> em091_005 at joint 131, scale 1; the timer 600.0 at +0x40 counts down 1.0 per frame (timerDown
  0xb0709c). The hot-rock frame test is frame 35 of 0x407 / 0x40b. Hits on it: 4U's hit handling 0xbe9c64 (0xbebf00)
  calls 0x759378(this, part, hit position) for em 91 (skipped when hit byte +0x66 = 2 without +0x8 bit 3): part 7 while
  hot fills the first free of four slots (+0x48.. timer 10.0, +0x58 + 16 k position); 10 frames later 0x75a490 posts a
  shell (0x661c5c, kind 196) there: a small blast at each hit on the hot rock. Action 1/85 (0x74a70c): motion 0x409
  (blend 4.0), frame 1 W+0x1c9 |= 8, frame 8 camera shake 0x910c6c(this, -1, 1) (GU 0xc24d8), frame 12 attacks
  (53 + 54 below tusk count 3, else 55) and em 91's joint sounds 224 / 241, motion end -> slot 0x164 (action end).
  GU plan: a ported move like Tigerstripe's (em067_01_moves.c: GU's unknown-action thunk 0xca10c, reached from the
  category-1 default 0xf5dce8 with LR 0xa5cc0 = after the engine's slot-125 blx at 0xa5cbc; 0xa5cb8 was WRONG, the second test), the hot-rock state in the
  slot-125 hook (berserk_act), em091_005 as a PEL code record (Dalamadur's dala_efx.c way), the hit hook on GU's damage
  path, shells 196 / 98 / 99 as the Desert Seltas' family copies.
- Its rocks (REDONE 0.3.6, module/berserk_throw.c has the full reading, C): 0x74b0dc posts uShell001 kinds 98 / 99 (99
  for 7/133 / 7/134 by the throw's r2) where the Tetsucabra posts 61 / 62; two rocks below count 2, one at 2, none from
  3. 98 / 99 fly an AIMED arc (a point 500 short of / 250 beyond the target, distance clamped 500..2000, apex a quarter
  of it, life 144); a hunter or a wall in flight: em091_017 + sound 218, gone; reaching the floor while falling: a NEW
  shell uShell033 kind 6 = the rock LYING on the ground (em091_028, sound 218, shake 5, hurt sphere r 200 whose hits give
  196 blasts, fuse sound 221 at 44 frames, after 240 frames em091_017 + uShell003 254 (power 60, r 400 growing from x 0.5)
  + shake 1). The Tetsucabra's 61 / 62 burst where they land (GU's behaviour). Until 0.3.5 the port used GU's shell
  0x11a (burst at first contact) with em091 effects swapped in: the look only. The user's test 2026-12-07: "he should
  throw rocks that stay on the ground and explode". The 5 em-91 tests in uShell033 are kind 6's (and 2..5's) branches.
- Materials: slot 39 0x74a024 (spawn, 0x74a2f4) and 0x75b448 (0x75b620, W+0x1c9 bit 8) walk the model's type-4
  materials (0x1a4814: GU counterpart unknown, Dalamadur's note) for em 91 only.
- 0x75a9b4 (0x75adb4 / 0x75b0c8): its charged boulders, read and PORTED ("Charged boulders" below).
- 0x754398's em-91 path 0x754548: PORTED (module/berserk.c tusk_turn): in step 1 of 7/121 / 7/122 at rank 5+, frames 68..78,
  turnToTarget(0x222, 0xb555 / 0x4aab) (0x91ab1c = GU motionCheck kind 3, 0x91db84 = GU turnToTarget 0x76cc4).

## Hot rock and 1/85: PORTED 0.2.0 (2026-11-22; module/berserk_rock.c, not played)
- Hot rock: berserk_act_c (slot-125 entry) runs 4U 0x75a490's em-91 part every frame: at frame 35 of 0x407 / 0x412
  (GU 0x727d0 with flag 1 = 4U 0x94a50c) the code effect 9100 (em091_005, joint 131, (0, -230, 140), PEL list 2 after
  GU's 37: build_berserk_arc.py CODE_FX) and the 600-frame fuse; 0x75a858's motion table and the fuse decide keep /
  cool / blast (3 -> setActionNext(1, 85)). CORRECTION: the frame-35 motions are 0x407 and 0x412 (0x75a4b0: 7 or 18),
  not 0x40b. 4U keeps no effect handle; here it is stopped (let fade) when the rock cools (S: 4U's effect watches the
  hot flag). Its PSL has no effect events on 0x409 (C) and the blast's look is NOT the rock effect's end: WRONG until
  0.3.5, see below.
- 1/85 as a ported move (GU's category 1 ends at 1/83): Tigerstripe's hook on the unknown-action thunk 0xca10c
  (monsters/tigerstripe_zamtrios/module/em067_01_moves.c em067_01_end7_c) asks berserk_move_c first (LR = 0xa5cc0, the
  engine's slot-125 call): 4U 0x74a70c step by step with Tigerstripe's GU callee table (notes/missing-actions.md 2a).
  The frame-1 body-glow flag is kept for berserk_glow (open below).
- 1/85's step 0 in full, CORRECTED 2026-12-07 (0.3.5, C; the reading of 2026-11-22 had "step 0 starts its motion" only):
  every frame first 0x922cd8 / 0x93c6c8 (GU sleepFlagA / B 0x7fcbc / 0xc0410; GU's own actions of the class call them
  the same way). Step 0 (0x74a7fc..0x74a9d4): step 1, setTargetMode(0), motion 0x409 (4.0, 0.0), then W+0x1c9 &= ~5
  (0x74a830; = GU rec+0x1bb, REC_MODE: bit 0 = the rock in its mouth, the AI condition 13 of both games: GU 0xf660f4,
  4U 0x75a000), then 0x9399c0 = 0x945e60(this, 1), the post-action think list (GU 0x82d8c(self, _, 0) -> 0x8282c(self,
  1), as GU's class calls it at 0xf5d168 / 0xf5e2ec: it sets the next script list at this+0x72f8 / 0x72fc, the action
  runs on to its end), then 0xc08628 with group 67 element 6 = em091_006 (the MEF names it as ids 7 / 11 k 0, 20 / 21 k
  1) at its position this+0x40, turned by its angles this+0x8d20 / 24 / 28 (radians: x 2 pi / 65536, consts 0x74aa98 /
  9c), scaled by its model scale this+0x60.., mask 1 below tusk count 3 (0x94741c), else 2. PORTED 0.3.5 (berserk_rock.c
  act_1_85; berserk_shell.c bt_efx_at_rs: GU req+0x14 bit 1 rotation in degrees at +0x30, bit 30 scale at +0x40; code
  records 9117 / 9118 = em091_006 k 0 / 1 with the world tail; the position GU's rec+0x40 as GU's class reads it, the
  scale GU speedFactor = 4U 0x911cb4, the model scale (S)). The user's test 2026-12-07 11:19 showed what was missing: the
  fuse ran 9.95 s both times (4U's 600 at 1.0 a 60th: C), the blast came during 2/84 of the carry script 1/133 / 1/131,
  and its next queued action (7/129 / 2/83) put a new rock in its mouth at once (the step-0 post of 4U's carry actions),
  because the rock bit stayed set and no new think came; the blast had no look of its own.
- Thrown rocks PORTED 0.2.0 (module/berserk_shots.c; build_berserk_arc.py ROCK_FAMILY / rock_family): GU's throw
  0xf61a1c posts shell 0x11a (shell00, 12 kinds, GU's common dust cm202_200 / cm202_250 on em066_00u list-2 ids 20..25);
  its copy em066_01_shell00 (file 0x10a98) on PEL em066_01c: ids 20 / 21 em091_016, 22..25 em091_017 (4U kinds 98 / 99:
  flight / explosion; the record is the Tetsucabra's 55, hit data GU's), swapped in through the Desert Seltas'
  shell-request hooks (seltas_shots.c asks berserk_shot_owner / berserk_shot_fid). 4U's rock counts (two below tusk
  count 2, one at 2, none from 3): hooks after GU's two count reads 0xf61ad0 / 0xf61b60 hand GU's thresholds a count
  that gives them. (Its boulders: see "Charged boulders" below; the 0.2.0 interim of GU's shell16 with the hooks
  0xf5bf58 / 0xf5bf64 / 0xf5bfb0 is gone.)
- Hit blasts PORTED 0.2.0 (module/berserk_blast.c, berserk_rock.c; build_berserk_arc.py blast_family): 4U posts
  uShell003 196 ten frames after each hit on part 7 of the hot rock (0x759378 slots, 0x75a490). GU has no uShell003:
  its class uShellBerserk003 is Dalamadur's dala_shell003.c way (a uShellEnemy subclass, armed through slot 80 with
  4U's 5 / 8, effect = code record 9101 qe011_000 on the shell, sound 217 at it, ends after record 196's 12-frame
  window); its family (file 0x10a99; em066_01_shell13 at first, em066_01_shell16 since the boulders) has record 196 as an HDS entry and
  4U's sphere (bone 255, r 200) as the HTS group. The hits: GU's counterpart of 4U's hit handling 0xbe9c64 not found
  (tools/match4u.py: no partner for it or its caller 0xbee32c; GU has no copy of its Chameleos test pattern, `ldrb
  [r4,#0x66]; cmp #2; cmpne #8; .. #10 #11 #13 #3`), and GU's damage receiver 0x9d6f8 is the Damage Numbers plugin's
  (no hook). DEVIATION (S): berserk_rock_frame watches part 7's damage counter (rec+0x488 + 14) and takes a rise while
  hot as a hit; the point is joint 131's matrix * (0, -230, 140) (where the rock effect sits), not the contact point;
  several hits in one frame fill one slot; 4U's skip of one hit kind (hit byte +0x66 = 2 without +0x8 bit 3) is not
  known in GU. SOLVED the same evening (the user: "Erst Abweichungen klären", "Ja, Spuren suchen"): GU's four hit
  functions 0x171350 / 0x172bf0 / 0x173a24 / 0x176ad0 (callers of 0x9d6f8; the twins of 4U 0xbe9c64) store the contact
  point (their 4th argument) at hit info +0x20 and the hit record at +0xac, and call the monster's slot 190 (GU 0x6c0c0,
  empty, shared by 92 classes) with the hit info right before the damage: the place of 4U's per-species calls (em 91:
  0x759378 after 0x921f74). Hooks berserk_hit_a..d (0x171B4C / 0x173398 / 0x1741E8 / 0x17775C, r1 = the hit info) note
  the point; part 7's counter risen since the note = that hit was on the rock (the damage follows at once). One blast
  per hit at its contact point; the +0x66 / +0x8 skip kept (S: the hit info has 4U's layout, +0x38 / +0x3a / +0x50 as
  4U's). The joint point stays only for a rise without a note (GU's fifth damage path 0x175300 has no slot-190 call).
- Red-hot glow PORTED 0.2.0 (module/berserk_rock.c glow; build_berserk_arc.py ADD_CONST): the material walk 0x75b448 /
  slot 39 0x74a2f4 acts on its type-4 material 'XfB_0__m04_sekinetu' (C: the only one with an animation 'Face_Light',
  360 frames, fMaterialConstantBase (1, 1, 1, 0) -> (2, 2, 2, 1) at 10 -> (1, 1, 1, 0) at 360, no loop): spawn = play it
  with the frame at its end (off), 1/85 frame 1 = play it from 0. 0x1a4814(this, i) = GU 0x890adc (as Monoblos'
  em007_01_mat.c, C there). Its two constant-colour additive materials (m04_sekinetu, m03_Virs) were on the lit 'add'
  with the animation's track dropped (the Desert Seltas' 0.1.19 lesson): now on 'add_const' with mrl_anim.CONSTANT_MAP,
  mrl_check OK (with 'add_const' registered). GU's step 0xb0ea4c (C): a slot with bit 15 is off, a non-looping one stops
  at its last frame and stays.
- Charged boulders PORTED 0.2.0 (2026-11-22, the user: "Komplett wie 4U"; module/berserk_boulder.c, berserk_shell.c,
  berserk_blast.c; build_berserk_arc.py blast_family / _boulder_fx; not played). CORRECTION of the first reading: em 91
  never posts uShell033 kinds 0 / 1 (the Tetsucabra's rolling rock). 4U slot 47 0x75a9b4, event kind 7 (C):
  - ids 119 / 137 (0x75ad8c): kind 5 (tusk count 3+, 675 ahead) or 4 (900), turned by its x, z and yaw angles, then the
    rock state 0x759b84 (= GU 0xf5be3c, which GU runs for 119 and 136..139 before its post 0xf5bf48);
  - id 139 (0x75b0c0, em 91 only): kind 2 (count below 3, 900) or 3 (675), yaw only, then the rock state too (0x75b1c8
    -> 0x75b28c -> 0x759b84). 118 / 135 / 136 / 138 go to 0x75b28c: the rock state alone (id tables 0x75acec /
    0x75ad28, C). GU's table 0xf5b2ec sends 118, 119, 135..139 to its rock state 0xf5be3c: the same. GU posts nothing
    for 139. CORRECTED 2026-12-07 (0.3.4): the first reading had "no rock state for 136 / 138 / 139".
  - Kinds 4 / 5 = a boulder set down that blows up: on the ground, its own effect em091_010 / 011 (mask 1), sound 220;
    after 59 / 60 frames the effect again with mask 4, 11 frames later its attack (records 4 / 5: power 40, window 0 +
    10, sphere r 400 / 200), camera shake 5, end; its kill posts uShell013 27 / 28 (em091_026 / 027 on the shell, y +
    341 / 175, attack records 16 / 17: power 60 / 40, window 0 + 99, r 400 / 200, 120 frames).
  - Kinds 2 / 3 = a rolling boulder: as above with mask 2, then its attack (records 8 / 10, window 0 + 10) and the
    effect with mask 8 at an offset; it rolls along its yaw on the ground (kind 2: 7.37 / frame for 26 frames, 2.94 to
    43; kind 3: 2.78 for 27, 2.19 to 43), lies still, sound 221 at frame 310 of its life; at 290 frames after the charge:
    effect 20 / 21 (mask -1) at the effect's point, uShell003 197 / 198 (power 80, r 800 / 400; 197 no effect, sound
    222; 198 no effect, sound 217; both grow (0.3.6)), camera shake 1, end after its attack.
  GU: hooks berserk_ev 0xF5B104 (notes this / kind / id), berserk_ev_state 0xF5BE3C (139's post, then GU's rock state
  runs; until 0.3.4 it was skipped for 136 / 138 / 139), berserk_ev_post 0xF5BF48 (exit 0xF5C094: 119 / 137's post instead of GU's
  shell16). Classes uShellBerserk033 / uShellBerserk013 / uShellBerserk003 on GU's uShellEnemy (berserk_shell.c,
  Dalamadur's way), one family em066_01_shell16 (file 0x10a99, GU shell16's copy) with 9 HDS entries / HTS groups in BT_HDS_* order
  (asserted), code effects 9104..9115, 9117..9120 (CODE_FX, asserted against the module). Ground = GU 0x183ad0 (= 4U 0x2bad24),
  scale = speedFactor (= 4U 0x911cb4), sin / cos = GU's sinf / cosf (4U's u16 tables).
  Its hurt volume: 4U 0xbdc1f8(this+0x200, kind record, 2, this, 0) at the charge; a hit on it fills one of four slots
  (+632 timer 10, +648 the hit point from +544) and each posts uShell003 196 there (0xc80680). PORTED the same evening
  (first noted as a DEVIATION, that was wrong): GU's twin is 0x169b08 (same stores; 4U 0x1d3128 uKowareObj_ctor = GU
  0x51155c showed it), called by GU's uShell base 0x4a2240(this, bodydata i, flag) as GU's own boulder shell16 does
  (0x409084); GU's shells keep it at +0x1518 (ctor 0x1699bc) and test +0x151e != 255 for a hit (0x41af40, 0x426f5c,
  0x46096c). Its family is now GU's shell16 copy (21 files) with 4U's kind records 0x102e674 / 0x102e6cc as its
  bodydata 00 / 01 (a GU BDD record = 4U's, tools/emdata4u.py); berserk_boulder.c k_slots. S: the hit point at +0x20.
  (S) the
  camera shake 4U 0xbfd568(mgr, id, pos) as GU 0x49eac(owner, id, pos, 0) (Gogmazios' 0xbfe98c twin); the end
  effect's point = its point + the mask-8 record's offset (4U reads the effect's own position 0xd00cc0); phase 3 ends
  when attack slot 0 is inactive (4U: its +448 time); uShell013's x 0.6 timer for W+0x1cc / 0x1cd = 7 / 136 left out.

## History
- 0.3.6 (2026-12-07, after the user's test 12:08, "rocks that stay on the ground and explode are missing"; not played):
  its thrown rocks are 4U's (see "Its rocks"): hook berserk_throw at GU 0xf61ac4 (exit 0xf61fec) posts uShellBerserk001
  98 / 99 (berserk_throw.c) instead of GU's shell 0x11a; uShellBerserk033 kind 6 (berserk_boulder.c), uShellBerserk003
  254 (berserk_blast.c, scale x 0.5 after GU's arm, grown to 1.0 by 4U's rule 0xc54d68); family: HDS 001_55 / 003_254,
  bodydata 02 = 4U 0x102e724 in the def's slot 2 (XFS edit), CODE_FX 9119 em091_028 (NEW look: the lying rock, 4U's
  effect) and 9120 em091_017 as a world record. Blasts posted by a shell take that shell's area (4U +0x130). Deviations:
  the trail is stopped at the rock's end (4U lets it run out: a shell-attached effect must not outlive the shell); the
  owner-gone test is Dalamadur's stand-in (S). A second review (adversarial) re-read the asm: frame order, set-up math,
  the hook's registers, the XFS slot. Open (S): em091_028 must last 241 frames (the log line "its effect ended" would
  show a silent end).
  The rest of 0.3.6 (same day, user "suche die offenen Punkte gründlich im Code"; specs + adversarial verify, scratch
  wf2/*.md; all C unless marked; not played):
  - 7/121 / 7/122 at rank 5+: 4U's second tusk hit 48 / 49 on slot 1 (0x754398 step 0; hooks berserk_tusk_g121 / g122 at
    0xf632e4 / 0xf631fc, exit 0xf63324); the [this+0x8d88]+0xa1 flag is only ever written 0, so "rank 5+" alone decides
    (the old DEVIATION note was wrong); frame 81 sound 242 at its side point (0x7545b4..0x7546a0, tusk_snd; S that GU's
    motion data plays none: check by ear).
  - 1/82 / 7/117 (0x74a590): attack 25 always (berserk_pick_atk 0xf5d16c), the 7/117 wait in motion 0x40b while its area
    is not the one this machine runs (pick_end 0xf5d234 / pick_wait 0xf5d11c -> 7/116); the three only in 1/82 / 7/117
    (GU's 1/255 and 7/254 use the same function).
  - 7/13 frame 26: 4U's tremor uShell005 kind 5 (r 600, power 0, type 18) as uShellBerserk005 (berserk_slam 0xf60ba8).
  - Its mud ball's splash (GU child shell 0x11b): own copy with 4U's radius 300 in group 2 (GU 250; SPLASH_FID).
    Its mud ball's LOOK stays GU's (4U kind 44 em091 look not ported: user rule, looks only when told; asked).
  - Blasts 197 / 198 (boulder ends, lava lump bursts 27 / 28): grow as 4U (197 0.25 -> 1.0 by 0.075, 198 0.5 -> 1.0 by
    0.05, 0xc54d68), 197 plays 222 then 240 (0xc54fe4), 198 has NO effect (0x101dfcc[198] = none: CODE_FX 9116 qe011_000
    removed, a look change told to the user), they end with the attack window (attack +5, 4U +0x16d).
  - 1/26: 4U's records 41 / 42 (power 10 / 20, frames 0..16) where GU arms its own 41 / 42 (power 50): its own attack data
    (GU's 57 + 4U 41 / 42 as 57 / 58, file 0x10edb, GU's retunes 5, 20..23 kept) and berserk_atk (chained from the attackEx
    hook em057_01_atk 0x7dc2c).
  - AI: op 0x24 "tired" = 4U 0x92e998 (state 2 / 3, no rage test; berserk_tired entry hook 0x816f0, its only caller is op
    0x24); condition 17 answers 0 (GU's patrol 1/171 -> 7/249 is GU-only).
  - Core frenzy (module/frenzy.c): a frenzied 7/13 runs at its rage speed (4U 0x75ad64 -> 0x94c7cc, no speed pick);
    START_ROW(0x142, em022) (its re-frenzy plays 4U's 1/77 roar; no MEF 1016 in its effects, 1019 / 1026 present).
  - Its snore (4U 0x75c850, em 21 / 91): in 10/100 / 11/18 (start timer 0 / 410, then every 98 frames) requests 137 /
    138 alternately at joint 3; GU's class has none (berserk.c snore; G that GU's motion sound data has none: a test
    that hears two drops it).
  - The rock state's end runs before the action's own start as in 4U 0x75aa1c (GU 0xf5be78 runs it after the switch, so
    an expired state followed by a new start lost sound 213): berserk_boulder.c rock_end_first in berserk_ev.
  - Checked equal, nothing to do: drop at cat 10 (100 %, rock bit), 1/2 (GU 0xf5bf24 b 0xc2660), 1/20 (+600 stamina in
    GU's action 0xf5de9c, dtbparts kind 3 = 600), op 0x80 / 0x1c, g18 s3 (never run), 2/82's re-pick, 0x75b758 is
    Zamtrios' / Tigerstripe's callback (not its).
- 0.3.5 (2026-12-07, after the user's test 11:19, "he does not behave as in 4U, check it in full"; not played): the AI
  check (C unless marked; scratch listings of 4U em091_cmd's em-91 body, GU em066_00's variant-1 body and ours):
  - Its scripts are 4U's em-91 bodies everywhere but g0 s0 / s1 / s7 / s9, g20 s0 and g4 s0 (GU's, cmdtbl emc_gu). g0 s0
    differs from 4U's only in its area-move branches (4U `61 -> 1/141`, `3f -> 0/9`, `54 -> 1/141`; GU `61 -> 9e`, `3f ->
    0/7`): GU's area move, which the core's area4u.c gives 4U's points. g0 s1 is GU's patrol (`96` / `97`: the area-act
    table's kind scripts, here GU's 1/170 / 1/171, the twins of 4U's g18 s0..s2, S); 4U's patrol holds its area moves
    (op 06, a no-op in GU). No 4U-bodied script uses an op GU runs as a no-op, but 06 in 1/141 / 1/142 / 1/149, which
    nothing calls in ours.
  - Its AI conditions (op 0x6f -> slot 133; GU's base answers 0, uEm066_00 0xf660bc answers 13..17): its 4U scripts ask
    13 (x3), 14 (x6), 15 (x9), 17 (x1, g16 s0). 13 = rec+0x1bb bit 0 in GU and W+0x1c9 bit 0 in 4U (0x75a000), the same
    byte (both rock states set its bit 1: 0x759b98 / 0xf5be44): equal. 14 / 15: 4U's answers (berserk_cond_c, 0.1.1). 17:
    4U W+0x544 != 0, GU rec+0x1bb bit 3: they differ, but both branches of g16 s0 (1/69 / 1/77) end at once in GU's class
    (category-1 default): no effect. 4U's switch 0x759dbc (jump table 0x759dd0, 18 cases) read in full.
  - Its fuse: 600 at 1.0 a 60th (4U 0x7592b0, timerDown), 9.95 s in the log both times: 4U's.
  - FOUND: 1/85's step 0 (the section "Hot rock and 1/85"): rock bits, the post-action think, its blast effect, the two
    flags every frame. PORTED (berserk_rock.c, berserk_shell.c bt_efx_at_rs, CODE_FX 9117 / 9118).
  Also in 0.3.5: the lava lump's look ends with its burst (4U's uShell013 kill calls vt+0x40 at once for 27 / 28,
  0xc669d4; ours stopped it with mode 0 and it spun there about 5 s, the test 11:19).
- 0.3.4 (2026-12-07, after the user's test with broken tusks; not played): the lava lump (uShell013 27 / 28) rolls
  straight ahead as in 4U (speed tables 0x10bb61c / 0x10bb7fc, 0xc64e3c), on the ground, bursts at its end or a wall;
  the set-down boulder's mask-4 burst plays out (0xc7fd68); GU's rock state runs for 136 / 138 / 139 (see above).
- 0.1.0 (2026-11-10): first build: the arc, AI table, routes, effects, data, carves, items, name, Notes, 2 quests,
  Tetsucabra Z, 8 weapons; core: [[stage]] monster_quests, its log hook. Not played.
- 0.1.1 (2026-11-10, the user: "erst AI vergleichen"): the AI comparison above; its 4U AI conditions 14 / 15 (hook 0xf660bc,
  log lines `btport: bt AI condition`). Data file: only its version; arc, quests and gear unchanged. Not played.
- 0.2.0, second test round (2026-11-22, not played): GU's held rock not posted for it (hook 0xF67384), its rock effect
  killed when it cools, 1/85 runs (THUNK_RET 0xa5cc0), the rock in its mouth at the start of 4U's six carry actions,
  11141's intruder at 4U's timing (30 %, from minute 10).
- 0.3.2 (2026-12-06, not played): the floating lava lump. The user's tests (2026-11-22 and 2026-12-06, 11141, tusks
  broken) saw it hang in the air. 4U's uShell013 set-up for kinds 27 / 28 (0xc63e70..0xc63ef8, C) first casts a
  ground ray from y + 500 down to y - 500 (0x2b96e4, 500.0 at 0xc63ff0) and puts y on the ground found, THEN adds
  341 / 175 (0xc64094; 0xc6434c / 0xc64350). Ours skipped the snap: the blast and its effect em091_026 / 027 sat
  340 / 175 above where 4U puts them (log 2026-12-06: blast 15 at y 448, ground 240 lower). Now berserk_boulder.c
  u_setup snaps first (bt_ground_w, window 500) and logs `boulder blast` with the posted y and the ground. The 0.3.1
  try (lava effect em091_006 entry 15 with the w64 ground bit of entry 4, build_berserk_arc.py) is removed: the test
  showed it changed nothing.
- 0.3.3 (2026-12-06, not played): the user's next test (log cut off after Ryujinx's start, screenshot): "the big
  rock it sets down appears far from its mouth, tusks whole or not", "the blast comes from its body after it moved
  5 m, not from the rock", "with broken tusks it spins on the ground and vanishes instead of exploding". Checked in
  4U (C): the place (0x75ad8c: 675 / 900 ahead at 0x75b0b8 / 0x75b0bc, 630 for the Tetsucabra at 0x75b0ac), the size
  factor (4U 0x911cb4 W+440 * W+444 = GU 0xbe5d4 rec+428 * rec+432, the one function of that shape in GU, 543 / 737
  calls), the turns (0xaad560 / 0xaad5fc / 0xaad5b0 = x / z / yaw, sin / cos from the table 0xe36ec8: entry +0 sin, +4
  cos) are ours. 4U's model (em091 MOD bind pose): its mouth joint 131 is 352 ahead of the centre, the rock in its
  mouth at +(0, -230, 140): the boulder's near edge (900 - 350 / 675 - 200) is at its mouth in 4U (S: the pose of
  7/119 / 137 / 139). So the place is 4U's unless GU's size factor differs from the drawn size: a log line
  (`boulder 7/n kind k: centre, mouth, size factor, ... from the mouth`) tells in the next test. FOUND (C, the core's
  efx.h and efl4u2gu PEL_TAIL_WORLD, Stygian Zinogre's test 5): the rolling boulder's burst em091_020 / 021 (9112 /
  9113, posted at a point with no target) went through 0x6ff74, which attaches such a post to the monster's model, with
  the placed tail: drawn at its body, not at the rock. Now the world tail through the core's efx_world
  (berserk_shell.c bt_efx_at). The rolling boulder's other parts (its roll along its yaw, 290-frame fuse, uShell003
  197 / 198) are 4U's (C, 0xc804ec, 0xc801a0).
- 0.3.0 (2026-12-05, core 4.0.1, issue #75, not played): its IDs of issue #75; its rock through the core shell swap
  (module/shellswap.c); its PSL / PEL c motion effects through the shared PSL sites (berserk_psl / berserk_pslc beside
  Desert Seltas' in em068_01_fx.c, berserk_move_c beside Tigerstripe's in em067_01_moves.c: a site has one hook); its
  body albedo at GU's 1024 with GU Tetsucabra's detail on its 4U colours; Tetsucabra Z helm XFS from Tetsucabra X and
  4U's alpha test on its gear; its Chinese texts (lang/zh_*.toml). Still open from the user's test 2: the rock in its
  mouth and its run with the rock (a test or 4U footage tells).
