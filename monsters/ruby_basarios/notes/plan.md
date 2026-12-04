# Ruby Basarios port: plan (first version 0.1.0, 2026-11-10; static checks only, not played yet)

Source: MH4U em039 (class uEm038, shared with Basarios em038, Gravios em040 and Black Gravios em041). Target: GU's
Basarios / Gravios class uEm004_00, **variant 1** of Basarios (GU ID 0x104, arc `nativeNX/arc/enemy/em004_01.arc`),
the same route as Black Gravios (monsters/black_gravios/notes/plan.md). Process: notes/porting-guide.md.
Confidence: **C** confirmed in code / data, **S** strong, **G** guess.

## What this version is
Models, tuning, carves, break rewards, materials, name, Hunter's Notes entry and ONE test quest. Everything else is GU
Basarios' (AI, effects, motions, shells, area data). NOT in (see "Open"): gear, 4U's own AI and effects, normal maps,
4U quests (there are none in the dump).

## Phase 0: identification
- 4U em numbers (C, emName): 38 Basarios, 39 Ruby Basarios, 40 Gravios, 41 Black Gravios. Class uEm038 holds every
  em-38..41 test (Black Gravios' plan.md, C).
- GU (C): Basarios = em 0x4, registry index 112, class uEm004_00 (DTI 0x18518f8, shared with Gravios 113); GU ships
  em004_00 only. ID 0x104 is free (tools/alloc.py checks the registry pairs; no em004_01 arc in the v1.4 RomFS).
- **4U quests with em039 (C): none.** Scan of every spawn list (+0x28, up to 4 lists, 0x28 B records) of the 508 quests
  in dump/romfs/loc/data/quest00 / 01.arc (the scan finds em041 in the 9 quests Black Gravios' plan lists): em039 is in
  no quest. Basarios em038 is in one (m01350 "Research: Basarios", stage 13). So Ruby Basarios' 4U quests, if any, are
  event / DLC quests (dump/extdata_4u is not in this dump; G that they exist). No 4U stage, quest rank or reward row
  comes from em039: the stages below are GU Basarios' own.
- Name text (C, 4U emName[39]): Ruby Basarios / Basarios rubis / Rubin-Basarios / Basarios vermiglio / Basarios bermejo.
  Description 4U emExp[39] (used for the Hunter's Notes entry).
- Size record (C, 4U 0xf32008 + 16 x 39): 1426.5 cm, 0.9 / 1.17 / 1.23 (Basarios em038: 1426.5, 0.9, 1.15, 1.23;
  package.toml [size]).
- Rank (C, 4U carve record of em039): High and G (low null), as Black Gravios.
- Materials (C, 4U item names): 558 R.Basarios Wing, 559 R.Basarios Carapace, 1463 R.Basarios Cortex, 1464
  R.Basarios Fellwing -> GU 3055..3058 appended (tools/items_em004_01.py). Carves: body 15 Toxin Sac / 25 Carbalite /
  33 Carapace / 12 Keenbone / 5 Tears / 7 Wing / 3 Wyvern Gem (High; G: Cortex / Fellwing set), tail Carapace 40 / Dragonite
  20 / Carbalite 40, shiny Wyvern Tear 38 / Large 37 / Tears 5 / Carbalite 20; GU names all map by English name (C).
- Break rewards (C): 4U em039 groups 0 / 2 / 3 = em038's with R. materials; GU Basarios' own bui record (result.arc
  bui_s2 / bui_s4, em 0x4) has conds 10 / 20 / 30 with the same three item mixes (wing / carapace / tears, wing / tears
  / keenbone, ore / sac), so 4U group 0 / 2 / 3 -> cond 10 / 20 / 30. 4U groups 1 / 5 (Frenzy shards) have no GU part;
  groups 4 / 6 / 7 hold Gravios items (quest-only tables, G): left out.
- 4U files (C, em039.arc vs em038.arc): 85 of 104 files are em038.arc's byte for byte (motions em040_0..3, camera, AI
  em038_cmd, sound call + sounds, em038 effects, MEF em038_0). Its own: models (em039, em039_tail, 01_BM, 02_BM,
  03_BM, 04_BM, *_NM_MIRROR), effects em039_* (EFL 000 001 003..006 200 201 204 205, ef_em039) and MEF em039_1.
  attackdata / hitsize / bodydata of em038 and em039 are equal (asserted in the arc tool, C).
- 4U data em038 vs em039 (C): emd 3 bytes, etd 55 bytes; 45 of them are in the part of the dttune the conversion
  covers (+0x92..+0x12b), the rest lie in blocks dt_convert does not convert (G: roles unknown, not ported; check
  against `unconverted_blocks` of Black Gravios' arc tool when they matter).
- Mesh groups (C): em039 model has 23 meshes in groups 0..9, 50, 100, 101; group 50 = the Frenzy eye + virus overlay
  (materials `XfB__m01_eye`, `XfB__m02_virus`), which GU Basarios has no state for: hidden at spawn (as Black Gravios'
  group 50). The 4U body has an extra material `m00_body_koseki` (ruby crystals, with a sphere map).
- 4U stages: no quest, so none. GU Basarios' own stages (GU quests with Basarios, C): 7, 8, 9, 10, 24 (q10545 HR5 on 8).
- Gear that uses his materials (C, scan of the 4U create recipes 0xf3f000..0xf55400, 24 B, +4 type, +6 id; armor types
  1 body, 2 arms, 3 waist, 4 legs, 5 head): armor ids 171..178 (High, Carapace / Wing) and 702..723 (G, Cortex /
  Fellwing) over all five parts = one High and one G set built mostly from him; waist 369..372 and legs 231 / 232 /
  722 / 723 only take a Wing / Fellwing as one of four materials (other monsters' sets). Weapons (type -> class not
  yet mapped): type 9 id 77, type 18 id 64, type 10 id 176. Not ported: the set names, models and weapon lines are
  still to read (gear4u.armor_recipe_4u / weapons4u.recipes_4u).

## IDs (allocations.toml)
| what | value | note |
|---|---|---|
| GU ID | 0x104 | em 4, variant 1 |
| registry index | 148 | after Shrouded Nerscylla 147 |
| save slot / name entry | lease / 225 | `dummy5` of monsterName's second list (alloc.py NAME_DUMMY) |
| Notes entry | 132 | past the save map, no save bit (module/notes.c) |
| UI icon | 208 (4U icon 41, **G**) | 4U board icons: Basarios 40 (m01350), Gravios 42 (m00505), Black Gravios 43 (m00902): 41 is the gap, no quest lists it |
| file IDs | 0x10a00..0x10a3f (9 used) | |
| quests | 10547 | TEST quest, see below |
| items | 3055..3058 | |

## Arc (tools/build_em004_01_arc.py, C unless marked)
Own: both models (MOD + MRL on GU templates, textures BC3 + a specular map from the BM alpha), parts XFS (GU em004_00's
9 states over em039's groups), dttune (GU em004_00's with 4U's em038 -> em039 differences: 45 bytes, no GU-retuned byte
among them), carves hagi s2 / s4. Shared with GU em004_00 (494 files, GU's file IDs): everything else. Verified at build:
manifest and file table, every own file parses, no duplicate entries.

## Test quest 10547 (tools/build_em004_01_quest.py)
GU's Hub HR5 single Basarios hunt q10545 (stage 8) with the boss swapped: boss record Basarios 0x4 (the loader-visible
stand-in), objective target 0x104, board icon cell 208, English text in every language. **G** throughout: HR5 and the
rows (34 / 46) are GU's own for that quest, rewards / supply box / subquest (deliver, item 0x851) the template's. It is
only a way to meet the monster; replace it when a real 4U quest is found.
ID 10547 = the first free 105NN (q0010540..46 exist; the ID's digits decide the hub, notes/porting-guide.md Phase 5b).
Not checked: GU's quest_group list for an entry with that ID (no file exists).

## Build (Windows)
`python monsters/ruby_basarios/build.py` (7 steps, 14 s in total) and `python module/build.py`: 0 compiler warnings;
7 `WARNING` lines = every monster's missing optional dump/gu_main/dti.pkl (the donor-class check), none of them new.
`module/build.py run()` needed a fix on Windows: `subprocess` with `ld.lld` found no file (no .exe is added to a name
with an extension); it now resolves the tool through `shutil.which`. The first mod build on this machine.

## 0.2.0 (2026-11-10, same day): AI selectors, gear, normal maps, hidden Frenzy mesh
- **AI (C, tokens compared in tools/build_em004_01_arc.py cmdtbl()).** 4U em038_cmd has 23 op-0x46 em-switch blocks (cases
  38 / 39 / 41 / 115). Reduced to em 38 and em 39, the tables differ in two scripts only: g0 s2 (the top selector) picks 0x13 / 0x11 /
  0x0b where Basarios picks 0x12 / 0x10 / 0x03 (the rank branches: op 0x6a case 6 / 5 / 2 and the else), and g1 s7 runs 7/81 at rank 5
  (G) where Basarios runs 7/6. GU's g0 s3 s11 s16..s19 equal 4U's (asserted), so his table = GU em004_00's with exactly those two
  scripts changed (manifest field 37, own file 0x10a09). GU's attack dispatcher (d2fa94) sends 7/81 to the same handler as 7/6
  (d2fc54 -> d2fdf4(this, 0)): the roar / bite of 4U 0x802124 with r2 = 0.
  **Not ported:** 4U's 7/81 is that handler with r2 = 1, which for em 39 adds (4U 0x802280..0x8022e8) two shells of type 14 through
  0x806c94 (offset 4096 / 140) when a condition (0x941dbc(this, s0)) holds. GU dropped r2 and the shells (as for 7/75 in Black Gravios'
  notes), so at G rank he repeats Basarios' move without them (G: the condition, the shell class and GU's twin are unread).
- **Gear (C 4U data, S/G mappings below).** A scan of every 4U create and upgrade recipe for his four materials: armor Basarios U
  (HR, rarity 6: head 176, body 177, arms 172, waist 171, legs 173) and Basarios Z (G, rarity 8: 714, 718, 702, 702, 710), Gunner = ID + 1,
  both on 4U models 177 / 178 (unused in GU; GU's Basarios are 147 / 148 and 424 / 425), templates GU Basarios (724 / 725) and Basarios X
  (847 / 848), defense scaled by 4U Basarios S / X over GU's (45 / 23 and 111 / 65 from 4U 53 / 27 and 88 / 47). Weapons: Hammer Oregalore
  (77) > Gemgalore > Gemgalore+ > Meteorgalore (stand-in GU 119 Basarios Blow, model 60) and Hunting Horn Beating Gunrock (64) > Fleeting
  Gunrock > Heavy Facemelter > Lullaby Facemelter (stand-in GU 101 Basarios Rock, model 41), element Sleep (4U 3 -> GU 8, S: the +5 rule
  of the other ports). Five weapons of other monsters' lines take one of his items: left out. Sharpness: the table is full, so the 4U bars
  come through KIRX on GU's nearest rows (as Shrouded Nerscylla). Recipe items GU lacks (G, DEVIATIONS): Blue Kut-Ku Shard -> Kut-Ku Shard,
  Velocidrome Hardclaw -> Velocidrome Talon, Gendrome Tail -> Gendrome Hide+, Tough Bird Wyv Hide -> Velocidrome Hide+, B.Gravios Scalp /
  Crown -> Gravios Scalp / Crown, Blue Kut-Ku Cortex -> Kut-Ku Cortex, Yoldspar / Cosmicite Ore -> Fucium / Meldspar Ore (Dalamadur's rule).
  The armor level rows are GU Basarios' (their materials are not swapped for R. ones).
- **Normal maps (S).** The body, tail and wing materials take the 4U normal map (BC5) and the specular mask from its left half (4U
  specular mask type 2), on the 'solid_nm' template, as Monoblos' and Stygian's; the eye, the koseki crystals and the virus overlay keep
  their albedo + alpha specular. The eye / koseki and the body share albedo 01_BM with different masks: the body has its own copy.
- **Frenzy overlay (G).** 4U group 50 (a second eye and the black-and-red virus overlay, `XfB__m02_virus`) was drawn in the first game
  test as black jagged patches on the neck and belly: the XFS base state did not hide it. Its two meshes now have visible = 0 in the model.
  Not confirmed that GU's drawer honours the bit.
- **Test quest 10547:** built with `--test-hp 0` (boss HP row 0 = x0.1) for the maintainer's tests; the repo's `build.py quest` builds
  GU's HR5 row. First game test (2026-11-10, screenshots): he spawns on Volcano, ruby crystals and golden wing look right.

## 0.3.0 effects (2026-11-10; static checks only, not played)
Method = Black Gravios' (monsters/black_gravios/notes/plan.md "His own AI and effects"; tools/build_em004_01_arc.py effects()):
- **4U (C).** em039.arc loads MEF em038_0 (60 records, ids 0..1032) and its own em039_1 (28 records, ids 2004..3001). em039_1's records
  sit on em038's EFL files (group 38: 2, 13, 15, 200, 201, 203, 204) with other parameters and one of his own (id 3001 = em039_000). The
  motions are em038's, byte for byte, and name the 20xx ids in their event group 2: only Ruby Basarios plays them. 26 of the 28 records
  carry a condition bit in MEF byte 0 (4U's component 0x391a18 posts a record only while that bit is set in this+0xca8).
- **Bits (C, 4U code).** Handler 0x801d94 (table 0x802084, code 0x8020bc..0x802110) sets bit [r1 -> 8 7 6 14 11 15 10 9]: 7/5 -> 8, 7/7 -> 7,
  7/10 -> 6, 7/21 -> 14, 7/15 -> 11, 7/16 -> 15, 7/59 -> 10, 7/60 -> 9. Handler 0x805c40: 7/78 -> 18, 7/88 -> 19 (0x805c70). The bits 1 / 2 /
  16 / 17 and the beam, spit and roar handlers are Black Gravios' (same 4U class, same handlers).
- **Built.** PEL u list 1 = GU em004_00u's 15 records + the 88 converted 4U records (all with an EFL), list 2 = GU's. PSL banks 0..4: GU's
  entries kept wherever GU's Basarios has an effect for the motion (GU first, the user's rule for Black Gravios); 4U's slots in the 14 motions GU
  gives none (bank 0: 23 26 29; bank 2: 1 4 13 16 21 22 24 33; bank 3: 112; bank 4: 25 26; frame counts equal 4U's, asserted by psl_4u). Bank 4
  is em038_4's motion list (em039.arc ships no em040_4). 72 4U effect files converted (rock chunk models hidden as Stygian's, the area colour
  baked from the Volcanic Hollow soil median: G for his test stage). The gate: module/em004_01_fx.c (table asserted against the MEFs by the arc
  tool), called from Black Gravios' hook on uFestaEnemy's PSL post (0x70050) for ID 0x104. Log lines `rbport: effect <id> (4U bit n) in action c/n:
  posted | skipped`.
- **Not in (G):** the 4U ground bits 30 / 31 (ids 500 / 501): his test stage has no known 4U twin, so both skip; 4U's own code-posted effects of
  his shells (em039_200 201 204 205, ef_em039: the 7/81 shells are not ported either); the roars keep GU's.

## 7/81 shells: what was found (2026-11-10, study only, nothing built)
- **4U (C).** 7/81 = 0x802124(r1 0, r2 1), the roar / bite handler Basarios runs as 7/6 (r2 0). Step 1, every frame after 0x937298: `cmp r6, #1`
  (r2), em == 39, then 0x941dbc(this, 50.0) (a frame test on the current motion, 0xb06b9c) and, once it holds, two calls of the shot launcher
  0x806c94(this, 14, table 0xfe70d4, i = 0 / 1, stack {4096, 140}). The table rows are {0, 13} and {0, 14}: the launcher reads the joint 140
  position (0x93093c), adds a yaw of 4096 * (1 + 13) / 4096 * (1 + 14) (0xaad5b0: 315 deg and 337.5 deg, S) and a row of the shot table 0xfe7104
  {12.6, 20.0, -0.8}, then posts uShell012 subtype 14 through 0x661f6c (the shell manager 0xef3cf0 + class index 12). Subtype 14 is the same
  shot Basarios' own 7/28 fires (0x8036f0: one 0x806c94 call, kind 14, or 16 for the last shot).
- **GU (C).** 7/81 reaches d28aa8(this, 0, 0), GU's twin of 0x802124; it does not use its third argument and has no em-39 branch (its `cmp r0, #4`
  tests are 4U's `38 || 39` for em 4, so Ruby gets Basarios' motion 524 there). GU's class posts a shell message (0x3fc428 + 0x48c4f0) at only four
  sites: d2bb9c, d2c6d0 (the spit), d2d92c (a heat burst, attack 26 / 57) and d2df70 (7/57 laser). **None is a subtype-14 shot**, and the 7/28 twin
  d2d3a0 posts none either: GU cut Basarios' shot shells altogether (as it cut Najarala's spit, monsters/tidal_najarala/notes/plan.md). So there is
  no GU shell to post: the port needs 4U uShell012 subtype 14's data (life, scale, hit record, effect) built as a new kind of GU's em004 shell13
  family (the Tidal Najarala technique: new ShellInfo + sh files + hit data in the family def, only the request hooked) and then a hook in d28aa8
  at the motion frame 50 posting two of them at 4U's angles. That is a project of its own, not a patch; a guessed stand-in (GU's burst shell at
  those angles) would hit differently and look different, so none was put in.

## 0.4.0: the two rock shots of 7/81 (2026-11-10; built, installed, NOT played)
Module `module/em004_01_shot.c` (hook `em004_01_shot` at GU 0xd28bc8, module/build.py HOOKS), data in `tools/build_em004_01_arc.py`
(`shell_data`, `effects()` extra2). Header of the C file holds the full 4U trace; summary (C = read in code, S strong, G guess):
- **4U shot (C).** 7/81 step 1: em 39 and `0x941dbc(this, 50.0)` -> launcher `0x806c94` twice (table rows {0,13} {0,14}, joint 140). Shot = uShell012
  subtype 14: velocity (0, 12.6, 20) (row 0 of 0xfe7104) turned about Y by 4096 * (1 + 13 / 14) then by the OWNER's yaw (shell init 0xc618f8, owner
  +0x114), acceleration (0, -0.8, 0), start = joint 140, life 100 frames (0x10291c8[14]), attack record 13 of 0x1028958 (power 40, volume 10 = bone
  1001 capsule r 130, the previous position -> position each frame, window 100), a new hit group per shot (message group 0xffff), flight effect
  (49, 29) = em039_006 riding the shell. Per frame 0xc61b80: position += v dt + a dt^2/2, v += a dt, ground test 0x2b96e4 (mask 16). It ends (a) at the
  ground / a wall, (b) when life runs out: impact effect (49, 25) = em039_001 + sound 211 at the point, and the **blast** (0xc62918 mode 1 -> uShell003
  subtype 90 at the point, the shot's hit group); (c) when it hurt a hunter (hit byte +0x16e != 255): impact effect, no blast.
- **4U blast (C).** uShell003 subtype 90: attack record 90 of 0x101f230 (power 30, volume 71 = a sphere r 220 on the shell, bone 255), no effect, no
  sound, no motion; ends when the attack's active byte (+0x16d) is 0 or after 200 frames (0xc54e20).
- **GU build.** GU's `em004_00_shell01` family (4U uShell003, 2 entries; shell row 107 = owner slot 0xcac8 of d316b0 for em 4, def file 0x89b9, DTI
  0x1892f08) gets HDS entries 2 (shot) / 3 (blast) and HTS groups 2 / 3 appended to its hitdata / hitsize files (the Tidal Najarala jet's technique;
  byte 0x1c of the shot's entry = 6 by the earlier ports' rule (S), of the blast's = 7: GU's own entry 0 is 4U uShell003 record 59 converted with 7
  and record 90 has the same 4U byte 0x1d, asserted at build). PEL list 2 gets records 4300 (em039_006, rides the shell) and 4301 (em039_001, placed
  once). The module registers its own shell class `uShellEm004RubyShot` (derived from uShellEnemy, as Tidal's jet) on the first post, posts through
  GU's request tail, and its slot 9 / 79 / 16 replace the 4U per-frame, init and kill code above.
- **Hook (C).** GU d28aa8 = the twin of 0x802124 (r5 = r2 stays 0 there); its step-1 path for the motion not yet ended is at 0xd28bc8 (one branch
  targets it). The hook fires for EN_ID 0x104, action 7/81, and `0xb0a30(this, 50.0)` (the twin of 0x941dbc), once per action serial.
- **Deviations / not verified.** (1) Sounds 210 (flight) and 211 (impact) are 4U ids of Basarios' bank: not ported (G: no GU id known). (2) The impact
  effect's row parameter (4U 2 / 1 by ground or wall, table 0x10278d8 / 0x10276b0) is not read: one record. (3) The blast ends by GU's attack byte
  +5 (S: = 4U +0x16d; logged by the first frames of a blast) or after 200 frames; one hit per hunter either way (shared group). (4) 4U posts kinds
  25 / 26 instead of 14 when the quest rank (0x69ae70) is 4; GU's tiers are 1 / 3 / 5 and the AI picks 7/81 only at G (5): never reached (S). (5)
  The compass side of the 315 / 337.5 degree turns, the flight look of em039_006 and the blast's reach are unseen: static checks only. (6) GU's own
  Basarios in the same quest would read the shell01 files from whichever arc loaded first (same path hash, as Tidal's family changes): not tested.
- **Test quest.** 7/81 is chosen only at quest class 5 (G): the HR5 test quest (q10545, class 3) never picks it. `build_em004_01_quest.py --g-rank
  --test-hp 0` builds 10547 on GU's G-rank q11328 (13 stars, class 5, stage 24, one Basarios; boss HP x0.1). That is what is installed in 0.4.0; the
  repo's own `build.py quest` still builds the HR5 version.
- **Log lines (budget 160, prefix `rbport:`).** `7/81 frame 50: two rock shots (motion, owner shell slot)`, `shot N kind K at x y z vel ... armed group efx`,
  `shot N impact at ... efx, blast`, `blast N frame: active byte, hit byte` (3 frames), `shot N (kind K) end: why`, `owner shell01 slot is X`.

## 0.4.1: test quest ID (2026-11-10)
The G-rank test quest moved from 10547 to Hub G3 ID 11372 (allocations.toml): a G-rank quest under an HR ID did not show on the board.

## 0.4.2: the shots' sounds 210 / 211 (2026-11-25; built and installed, NOT played)
- **4U (C).** uShell012's init 0xc618f8 reads the 8-B record table 0x1027b00 by kind: kind 14 = {2, joint 2, 210}. A joint other than 255 calls
  0x304c34(mgr, 210, owner +0x134, joint 2, area +0x130, -2), which takes the OWNER's joint-2 position (0xb054ac; W+0x198 if absent) and posts a
  one-shot request there through 0x312100: a launch sound at his mouth area, not on the shell and not followed. The impact 0xc62588 reads the 24-B
  records at 0x1027d28 (3 modes x {type, id}): kind 14 = 211 in all three modes (ground / life out / hunter hit), posted through 0x312484(mgr, 211,
  owner, shell position +0x100, area, ..) at the shot's position.
- **IDs (C).** GU em004_00's SRQR has requests 210 and 211, and their bank words equal 4U em038's (w0 0x7f0a00d2 / 0x7f0100d3, same group-0 entry
  list em004_se_* = em038_se_*, same w2 w6 w7): Capcom kept the numbers when it converted Basarios, and Ruby's arc uses GU em004_00's sound files.
  So the ids post as they are; the earlier note "GU's bank has other ids" was a guess and wrong.
- **Built.** module/em004_01_shot.c: 210 through GU 0x4efb98 (= 4U 0x312484, Dalamadur's dala_snd_pos) at his joint 2 after each shot posts (two
  per 7/81), 211 at every impact (with or without the blast). Log lines `rbport: shot sound 210 at joint 2: posted` and `... impact ... sound 211 posted`.
- **Not verified:** what they sound like and how loud (no 4U / GU listening test); GU's joint 2 being 4U's joint 2 (S: Black Gravios' check found GU
  em005_00's skeleton equal to the converted one, not re-checked for em004).
- Installed 2026-11-25 into Windows-MHGURecomp mods `20 MHGU Definitive Edition` (subsdk1, ruby_basarios.bin, q0011372 arc / ext; the quest is now
  the repo's full-HP G-rank build, not 0.4.0's x0.1 HP). Backup + restore.ps1: mhgu-mods/backup-ruby-installed-0.4.1-2026-11-25.

## 0.4.3: test quest on the Hub G1 board (2026-11-26; built and installed, NOT played)
The user's save is not at G4 yet, so the test quest moved from Hub G3 11372 to **Hub G1 11131** (the first free 111NN, no q0011131.arc in
the v1.4 RomFS, C). GU has no G1 Basarios quest, so q11328 stays the template (single Basarios, stage 24) with GU's G1 values written in
(tools/build_em004_01_quest.py STARS_G1 / ROWS_G1): stars 13 -> 11, class 5 kept (every G1 hub quest q11101..q11130 is class 5, C: so the
7/81 roar is still picked), boss HP / attack / defense rows 102 / 108 / 96 -> 60 / 81 / 84 (the majority of GU's 19 single-boss G1 hunts:
7 of them, C). Rewards, supply box, subquest and record byte +8 are the template's (G). The core appends it after GU's quests
(module/quest.c quest_group_append), so it should be the last entry of the Hub G★1 list (S: not seen in game). Installed into the recomp's
mods folder (the 8 q0011372 files removed); backup + restore.ps1: mhgu-mods/backup-ruby-installed-0.4.2-2026-11-26.

## 0.4.4: the rock volley 7/75 7/76 7/82..7/85 and its four effects (2026-11-26; built and installed, NOT played)
The four code-posted em039 EFLs the earlier versions left out (group 49 of the 4U flat table 0xef895c: elements 30..33 = em039_200 / 201 / 204
/ 205, C) all belong to one 4U attack GU cut from Basarios. C unless marked; module/em004_01_shot.c (volley section), tools/build_em004_01_arc.py
(cmdtbl g1 s59, SHOT_FX).
- **AI.** 4U em038_cmd g1 s59 (the same for em 38 and 39) picks, at rank 5, 7/75 / 7/76 (front), 7/82 / 7/83, 7/84 / 7/85 by op 0x6f conditions;
  at rank 2 7/27 / 7/40 / 7/41, else 7/27. GU's g0 s17 / s19 are 4U's and call s59, but GU emptied s59 (`a6 ff`). His table now takes 4U's s59:
  every op is one GU's em004_00 table uses, every native but the six volley actions is one GU's table names (asserted).
- **Handler.** 4U stubs 0x804f80..0x805074 -> 0x803230(r1, r2): 7/75 (0, 1), 7/76 (0, 2), 7/82 (1, 1), 7/83 (1, 2), 7/84 (2, 1), 7/85 (2, 2). r1
  = step 2's turn (+-0x2000); r2 = 1 three rocks of kind 33, 2: the rock numbered (action random u16 W+0x1d2 = GU EN_ACT_SERIAL) % 3 is kind 50.
  Steps: 0 motion 0x213; 1 at its end motion 532 + rock 0; 2 frame 120 rock 1 (frame 100 attack 46 + effect (48, 21): GU keeps both); 3 motion
  0x215, frame 20 rock 2. Before each rock 0x92d0d4(this, 0, slot) = GU wanderPoint (a random point around him into target slot 1 for rock 1,
  else 0). GU's d2d194 keeps motions, steps, turn and the frame-100 attack, with no r2 and no rocks: a driver on the class dispatcher hook d31128
  (em005_01_diag.c) fires them (rock 0 when step 2 is first seen: one frame after 4U, S).
- **Launcher 0x8081b0.** From joint 0 to target slot 0 (slot 1 for rock 1) in 55 frames at acceleration (0, -2, 0): horizontal speed 14 within 800,
  distance / 55 below 3000, 54.2 beyond; vy = (dy + 55^2) / 55. Posts (49, 31) = em039_201 at the start, then uShell012 kind 33 / 50; their init
  case 0xc617a8 keeps the world-space velocity (kind 14's 0xc618f8 turns it by the owner's yaw).
- **Rocks 33 / 50.** Life 100 and attack record 13 = kind 14's (0x10291c8 / 0x10290b0, asserted), so they share HDS entry 2; flight em039_006
  (0x1027488 rows 33 / 50); landing em039_200 (33) / em039_205 (50) (0x10278d8); blast uShell003 subtype 90 on ground / life-out (0x10287f0 /
  0x10286dc); sounds 210 / 211 as kind 14 (0x1027b00, 0x1027d28); the frame code is kind 14's (case 0xc61de8 and the ground test).
- **The ruby crystal.** A kind 50 landing on the ground (mode 1, 0xc61f8c) posts uShell032 subtype 1 at the point (0xc6246c -> 0x662544 ->
  0x660e88 class 32; Basarios' own 7/28 last rock, kind 16, posts subtype 0 at 0xc6245c). uShell032 (vtable 0xe6e08c): init 0xc7f2c0 posts
  (49, 26) = em039_003 on it, x (1.2, 1.0, 1.2) for subtype 1, and a sound object (0x9357ec: an em-number sound table + random, distances
  150 / 200); slot 23 counts +316 = 600 down (or ends when the sound object is gone); slot 25 0xc7f4bc posts (49, 27) = em039_004, element 32
  = em039_204 for subtype 1 (0xc08628 resolves by group / element: C). No hit of its own.
- **Built.** PEL list-2 records 4302 em039_201, 4303 em039_200, 4304 em039_205 (placed once), 4305 em039_003 (rides the crystal, scale 1.2 / 1.0 /
  1.2), 4306 em039_204 (placed once); the crystal is a kind of the module's own shell class (132), no hit entry.
- **Deviations / not verified.** (1) The crystal's sound object (0x9357ec) is not ported (G: no GU equivalent identified), so it lasts its 600
  frames only; it also ends early when its owner's HP is 0 (port guard: its effects post through the owner). (2) em039_201 is a world record at
  the start point; 4U posts it on the monster with that offset (S: short-lived, so it does not matter). (3) Rock 0 fires one frame after 4U's. (4)
  Basarios' own 7/28 rocks (kinds 14 / 16, and his crystal subtype 0 with em039_003 / em039_004) are still not ported: GU's d2d3a0 posts none
  (earlier notes), and Ruby runs 7/28 at rank 5 in 4U too (follow-up). (5) GU's em004_00 has an unused shell00 family (11 entries, ef / hit /
  snd / sh each) no GU code posts: whether it is Capcom's leftover conversion of these uShell012 kinds was not checked (G). (6) Multiplayer: every
  machine draws its own wander points, so the rocks may land apart (S: 4U does the same). Log lines: `rbport: volley 7/N (r2 .., marked rock
  ..)`, `volley rock N kind K from .. to .. (h ..)`, `shot N (kind K) impact ..`, `crystal (uShell032 subtype 1) at ..`, `crystal N shatters`.

## 0.5.0: on upstream core 3.1.1 (2026-11-28; built and installed, NOT played)
Rebased from 2.0.0 (local branch ruby-basarios, kept) onto upstream v3.1.1 (branch ruby-basarios-3.1.1). No 4U behaviour changed.
- **New IDs (allocations.toml, C: `tools/alloc.py` OK).** Desert Seltas (3.0.0) took every slot 0.4.x had claimed, so: registry index
  148 -> 151, file IDs 0x10a00.. -> 0x10ac0..0x10aff, name entry 225 -> 222 ('dummy2', the last free dummy), UI icon 208 -> 210,
  Notes entry 132 -> 134, items 3055..3058 -> 3063..3066 (after the Desert Seltas Queen's 3058..3062). em_id 0x104 and quest 11131
  kept (free in 3.1.1). Built output against 0.4.4 (C, entry by entry): the arc differs only in the two carve tables (item IDs + 8),
  the quest only in its board icon byte; sounds 210 / 211, the 7/81 shots and the volley data are byte for byte 0.4.4's.
- **Effect gate.** Core 3.1.0 moved the PSL gate at 0x70050 from Black Gravios' em005_01_fx.c to module/b0gate.c: his tables are now
  `em004_01_b0port` (struct b0rec / b0act, no extra bits) in b0gate's port list; em004_01_pslgate_c and its call are gone. Same
  result: his action pairs are unique, so b0gate's OR of every matching row equals the old first-match mask.
- **actions.toml** (tools/actions.py init, check OK) with the documented moves named; 7/81 added by hand (the EMC scan does not
  list it: it is picked inside g1 s7's rank branch).
- Kept from 0.4.x outside the package: the em004_01_shot hook (0xd28bc8), the volley tick in em005_01_diag.c, the Windows `run`
  fix in module/build.py and tools/test_save.py. Core touch-up: savefile.c's write-only `s_merged_k` marked unused (clang 23
  -Wunused-but-set-global; upstream's clang does not warn).

## 0.5.1 / 0.5.2: core 3.2.0, IDs clear of #58, HD textures (2026-11-30; local, not upstream)
- **0.5.1 IDs** (allocations.toml): registry 153, file IDs 0x10d40..0x10d7f, name entry 109, UI icon 212, Notes 136, items
  [3070, 3089] = 16 DUMMY fillers then his 4 at 3086..3089 (items are positional: tools/items_em004_01.py PAD). First play
  (the user, 2026-11-30): works, the crystal attacks seen.
- **Black grass (C).** 4U's wing / grass material (42556506, map 02) is alpha-tested: MRL w7 bit 24, reference 128 (4U 0x859a8000,
  GU Basarios' own 0x8d958000). The arc tool put it on 'solid_nm' (opaque), so the cutout's clear texels (black RGB in the 4U map)
  drew black. Now on GU em004_00 mat 2 itself ('solid_nm_at', local template), reference 128 (w7 0x8d9a8000).
- **HD textures (0.5.2).** GU em004_00_01 / 02_BM are 4U em038's layout at 4x (C: downscaled, per-channel correlation 0.93 / 0.87
  with em038's). tools/hdtex_em004_01.py (step hdtex, dump/converted/em039/hd/, game data) takes GU's HD texel where 4U Ruby
  equals 4U Basarios (65% of map 01, 84% of 02, all the grass) and a Real-ESRGAN x4plus of his 4U map where he differs (red
  crystals, his eye, his rock tone, the wing gems; GU's blue gem texels always his). Alpha: map 01 = his 4U alpha upscaled (the
  koseki specular mask), map 02 = GU's cutout where shared. Body, wing and tail take GU's HD normal map and its '+A' specular map
  byte for byte (DEVIATION: under his red crystals the normals are Basarios' rock). The user approved the previews.

## 0.5.3: Basarios' rock throw, the 7/28 family (2026-11-30; built and installed, NOT played)
C unless marked; module/em004_01_shot.c (throw section, hook `em004_01_rock` at GU 0xd2d500), tools/build_em004_01_arc.py (cmdtbl g1 s35 s44
s45, SHOT_FX 4307..4309, rock_tables()).
- **Correction.** Earlier notes called the marked rock "Basarios' own 7/28 last rock". 4U's cat-7 jump table 0x804500 sends eight actions to
  0x8036f0(variant, mode): 7/28 (0, 0), 7/31 (1, 0), 7/32 (0, 1), 7/33 (1, 1), 7/42 (2, 0), 7/43 (2, 1), 7/44 (3, 0), 7/45 (3, 1). Mode 1
  marks rock 3 + action random % (n - 3) as kind 16; mode 0 throws kind 14 only.
- **AI.** 4U em038_cmd g1 s35 (7/28 7/32 7/31 7/33), s44 (7/42 7/43), s45 (7/44 7/45, with 7/24 7/25 2/3) are the same for em 38 and 39:
  Basarios' behaviour, cut by GU (`a6 ff`, its g0 s11 s12 s17 s19 still call them; s59's case). s35: under 0x6f condition 2 case 0 a 50/50
  of plain / marked per variant, else plain only (G: what condition 2 tests). Ruby's table takes 4U's three scripts (ops and natives asserted).
- **Handler.** Step 0 motion 0x419, timer 110; step 1 one rock each time the timer holds (then 50) while count < n = 10 / 10 / 6 / 5; the
  motion's end with count >= n -> motion 0x41a; its end ends the action. GU's d2d3a0 (via d300d0 / d300e4) is the exact twin without the
  post: the hook at d2d500 fires each rock (r4 this, r5 variant, r1 count; the marked index is GU's own rec+0x1a2).
- **Launcher 0x806c94** (yaw base 0, joint 0): start = joint 0 + (0, 300, 0); row {a, b} of 0xfe70f4[variant]: velocity (0, vy, vz) and
  acceleration (0, ay, 0) from 0xfe7104 row a ({12.6, 20 / 12 / 7, -0.8}: far / mid / near), turned by b x 22.5 degrees and by his yaw
  (init 0xc618f8, kinds 14 and 16). Quest rank 4 (kinds 25 / 26) is never a G quest (S).
- **Kind 16** = kind 14 but: landing (49, 28) = em039_005, sound 212 (GU's SRQR 212 = 4U's, C), no blast against a wall (0x10287f0 mode 0;
  DEVIATION: the port treats every map hit as ground), and on the ground uShell032 subtype 0 = em039_003 unscaled, em039_004 after 600 frames
  (PEL 4307 / 4308 / 4309; the module's crystal kind 133).
- **Log lines:** `rbport: throw 7/N (variant v, mode m) rock i of n kind k row a dir b`, then the usual `shot` / `impact` / `crystal` lines.

## 0.5.4: his charge rocks, not Hyper, his own rewards (2026-11-30; built and installed, NOT played)
The user (2026-11-30): "add the crystal attacks", "why is it hyper", "give it the same drops it had in mh4u and the weapons and armor".
- **Charge rocks (C).** The em-39 tests of 4U's Basarios class (`cmp #39` without an em-38 twin, 0x800000..0x80a000) hold, besides 7/81's
  shots, the same two-rock post in both charge handlers: 0x801458(r1, r2, r3) = 7/1 7/2 7/34..7/37 7/62..7/67 and 0x80184c(r1, r2) = 7/3
  7/38 7/39 7/68..7/70. In steps 1 and 3 (W+0x144), after the attack window (frame 210 on, 300 off), at frame 300: two kind-14 rocks from
  joint 0 + 300 up, shot row 1 (mid range), directions {3, 5} x 22.5 deg (0x80184c; 0x801458 r1 0) or {13, 11} (0x801458 r1 1). GU's twins
  d2afa0 / d2b2a8 keep steps and frames with no em-39 branch. Fired from the class dispatcher hook (em004_01_shot.c charge_tick), once
  per action serial and step. 7/1 7/2 7/3 7/37 7/68 are in GU's own AI table: he uses them often. Log: `rbport: charge 7/N step s frame 300`.
- **7/8 (C):** inline in the cat-7 dispatcher (case 0x8047a8), step 1, frame 80: two kind-14 rocks, yaw base 12288, rows 0xfe70e4 {3, 13} {3, 14}; ported (charge_tick).
- **7/87 at G (0.5.5, C):** 0x80622c (stub 0x80509c), 8 steps; step 4 turns (angle - his yaw < 0x8000: side 1, motion 0x41c, else side 0, 0x41d);
  step 7 at G only (0x69ae70 >= 5) and em 39 only (0x80681c): at frame 174 two kind-14 far rocks (shot row 0), rows 0xfe6a24[side] {0, 13} {0, 11} /
  {0, 3} {0, 5}. GU d2f144 keeps steps and motions; the driver reads the side back from step 4's motion and gates on GU's rank tier (0x49938 = 5).
- **Eating cost (0.5.5, C):** 0x800e54 sends em 39 down em 41's path: 1/18 costs 20 (Basarios 30). Black Gravios' hooks d27d58 / d27d64
  (em005_01_fx.c) now also apply it to ID 0x104. With this, every em-39 test of 4U's Basarios class is read and ported.
- **Not Hyper.** q11328 (the G template) is a Hyper quest: boss record +3 = 1 (as Black Gravios' issue #53). Now 0; its reward rows were
  GU Hyper Basarios' (Hyper Cortex, Hyper sacs / extracts, Hyper Hunter tickets, Horns Coins).
- **Rewards (CONSTRUCTED, no 4U quest of his exists).** Row A and the subquest row = his 4U G body carve table (items and odds), row B =
  his 4U G break group 0, slots 3 / 4 = GU's empty row: the layout of GU's regular single-boss G hunts (q11240, q11107). Carves (body,
  tail, shiny) and breaks were 4U's already.
- **Gear.** His 4U gear is in since 0.2.0: Basarios U / Z armor (20 pieces) and the Hammer Oregalore and Hunting Horn Beating Gunrock
  lines (8 weapons). The 4U weapons / armor of OTHER sets that take one of his items (SnS Mortal Heart, Lance Watery Trishula+, Bow Kelbi
  Strongshot / Gigacles, DB Verdant Slashers, the Kirin legs, the Guild Knight waists) stay out: GU has its own recipes for those lines
  (additions only). His gear lists in the smithy once one of his materials is owned.

## 0.5.6: crystal mining points, move audit, gear / breaks / materials audit (2026-11-30; built and installed, NOT played)
- **Crystals (C, correction).** What 0.4.4 called the crystal's "sound object" (uShell032 init 0xc7f2c0 -> 0x9357ec) is a GATHERING POINT:
  record 0x102e5a4 {radius 150, height 200, type 29, 1 gather, list 1} with 4U em 39 list 1 (High: Heavenly Crystal 25 / Carbalite 50 /
  Dragonite 20 / Basarios Tears 5; G: Meteor Crystal 25 / Eltalite 47 / Carbalite 20 / Basarios Tears 8). Record 0x102e5b4 (list 2,
  G: three eggs) when the owner's W+0x797e is 1: not ported (G: a special state). Ported with Dalamadur's technique (dala_gather.c):
  GU point manager, type 2 (mining), icon 0, items from GPTS (tools/gather_em004_01.py, step gather) by the quest's GU rank; freed when
  the crystal ends (a mined point frees itself). Heavenly / Meteor Crystal have no GU item: Novacrystal / Purecrystal (same rarity 6 / 8,
  DEVIATION). Log: `rbport: crystal mining point N ...`.
- **Move audit (C; scratch moveaudit.py / reach.py).** Natives 4U's AI picks for em 39 (112) against his built table (108): missing
  only 1/38 1/41 (4U g16 s0; GU deleted group 16, its cat-1 table d28594 sends both to the default handler), 7/57 7/58 (g1 s39 via s42:
  the beam plays motion 0x43c, absent from 4U em038_4 and GU em004_00_4 alike: Basarios and Ruby never beam), 7/79 7/80 (g1 s60 s61:
  no script reaches them for em 39). 3/7 (4U g6 s0 and the head of g0 s2, `01 00 05 08 00` then 3/7 before 3/1; GU cut it, its handler
  d29e6c and motion 0x165 remain) is back. Every em-39 branch of 4U's class code is ported (0.5.3 .. 0.5.5).
- **Gear (C, data file).** armorSeriesData 4 (Basarios U / Z, Blademaster + Gunner), armorCreateA00..A04 2 each (a GU create record
  lists up to 4 armor IDs: Blademaster and Gunner share it), armorProcessA00 17; Hammer and Hunting Horn base / level / msg 4 + 4,
  create 1 + 1, process 4 + 4, KIRX sharpness. Every recipe, break and item record names 3086..3089; none the old IDs.
- **Breaks (C, data file).** BUI2 / BUI4 conditions 10 / 20 / 30 = 4U groups 0 / 2 / 3 (Frenzy group 1: no GU part), e.g. G cond 10:
  Eltalite 36, Carbalite 14, Basarios Tears 12, Fellwing 10, Cortex 28.
- **Log budget.** The 2026-11-30 hunt used up the 160 `rbport` lines (blasts logged 3 frames each): budget 240, blasts 1 line.

## 0.5.8: HR and G quests, his armor's skill points (2026-11-30; built and installed)
- **Why (C, the user's save and log 2026-11-30):** his Basarios Z armor listed in the smithy (head record 583, `smithy part 1 record 583
  listed`) but nothing else: Basarios U and both weapon lines (Oregalore, Beating Gunrock: their first weapons) have his High Rank
  materials (Wing 3086 / Carapace 3087) as their key items (armorCreate item flag 2 / weaponCreate), and his only quest was G rank.
- **Quests (ADDITIONS, no 4U originals).** 10549 Hub HR5 "Jewel of the Volcano" on GU q10545 (regular Basarios, stage 8, aura 0; its
  own delivery subquest and text), rewards from his 4U High tables (row A body carves, row B break group 0). 11131 Hub G1 renamed "The
  Crimson Rock Wyvern" (no "(Test)"). tools/build_em004_01_quest.py QUESTS builds both; allocations.toml quests [11131, 10549].
- **Skills (DEVIATION, the user's request "a decent armor set").** gear_em004_01.py SKILLS (tools/gear4u.py spec 'skills' override):
  U Blademaster Guard 10 / Guard Up 10 / Attack 10; U Gunner Normal Up 10 / Attack 10 / Destroyer 10; Z Blademaster Guard 15 / Guard Up
  10 / Attack 15 / Destroyer 10; Z Gunner Normal Up 10 / Attack 15 / Expert 10 / Destroyer 10. 4U's were Guard or Normal Up, Heat Res,
  Poison, Paralysis -10 (+ Destroyer, Nimbleness on Z). Slots and defense unchanged.

## 0.5.9: gear textures x4, the quest cards, the save fix (2026-12-01; built, installed and played)
- **Skills (the user, 2026-12-03: "use the vanilla 4U armor skills").** 0.5.8's own points are gone (gear_em004_01.py SKILLS and
  tools/gear4u.py's override): each piece has its 4U points again (Guard / Normal Up, Heat Res, Poison, Paralysis -10; Z adds
  Destroyer and Nimbleness), as Codex's 0.6.0.
- **Textures (the user, 2026-12-03: "pack up the textures into what the mod uses").** Built with the repo's own tools and
  dependencies only, as every port: the HD body maps' own parts a Lanczos x4 (hdtex, as Codex's 0.6.0; was Real-ESRGAN, an
  external GPU tool), the armor / weapon maps at 4U's size through tools/armor4u2gu.py / weapon4u2gu.py (BC3 with full mips,
  the BM+A in BC4). A Real-ESRGAN gear upscale was tried and dropped in this version.
- **Quest cards (C, the user's G card 2026-12-01).** "Main Monsters" showed "-" and the summary ran in one squeezed line: GU's
  summaries are hard-wrapped (`\r\n`, up to 7 lines; C, every v1.4 quest) and its "Main Monsters" field lists the stage's small
  monsters. QUESTS text None = the template's own string per language (failure, small monsters, the HR subquest);
  tools/quest4u.py gu_wrap breaks the summary.
- **Helm face (C, the user's screenshot 2026-12-01: no face or neck under the visor).** The helms' XFS came from GU 354,
  whose male face flags 0x01ff hide the face; build.py XFS_FROM now takes GU's Basarios helms 147 / 148 (byte for byte), as
  Blue Yian Kut-Ku's fix.
- **Save (core 3.2.1, not a Ruby change).** A hunter saved in his armor hung on load: the split wrote the slot header's copy of
  an unworn added piece as zeros where GU writes the kind word with ID 0 (notes/mod-save-format.md). Fixed in the three
  implementations, tools/test_modsave.py covers it; the slot select shows the worn added gear again (ms_view).

## 0.6.0 .. 0.6.3: on core 4.0.0, skills, the G quest on G3 (2026-12-03 / 04; built, installed, loaded in game)
- **Core 4.0.0 (0.6.0).** Every ID after Azure Rathalos': registry 165 (the pool grows to 165), items 3101..3104 (no
  fillers: plain items4u.Materials, as Azure Rathalos'), name entry 272 appended (name_em004_01.py as Azure Rathalos'),
  UI icon 216, Notes 140, file IDs 0x10e40..0x10e7f, HR quest 10551 (10549 is Red Khezu's). 0.5.x saves do not carry
  over. Chinese for his name, items, gear, Notes and both quests (lang/zh_TW, zh_CN).
- **Skills (DEVIATION, 0.6.1 / 0.6.2; the user's call, issue #63).** 4U's Heat Res points go to Guard Up on the
  Blademaster pieces and to Reload Speed on the Gunner pieces, same values (gear_em004_01.py CLASS_TREE; tools/gear4u.py
  takes a (Blademaster, Gunner) pair of tree mappings; other ports' output unchanged, checked byte for byte).
- **G quest on Hub G3 (0.6.3).** 11369 keeps q11328's own G3 stars (13) and rows (102 / 108 / 96), as GU's Basarios hunt;
  11131 (Hub G1 with GU's G1 values) was a test placement. C: 64 of GU's 66 Hub G3 quests have stars 13, class 5.

## Known deviations from 4U (listed for review)
- AI: GU Basarios' table with his two 4U differences; his 4U stamina / other em-39 tests in the class code were not read (only EMC tables).
  The 7/81 shots are in since 0.4.0, their sounds 210 / 211 since 0.4.2 (above).
- Effects: 4U's em038_0 / em039_1 records where GU's Basarios has none (0.3.0); GU's elsewhere. The 7/81 shot's em039_006 / 001 are in (0.4.0);
  the volley's em039_201 / 200 / 205 and the crystal's em039_003 / 204 since 0.4.4 (ef_em039 is the effects' model, not an effect). em039_004
  is Basarios' 7/28 crystal's (subtype 0), not ported (7/28's rocks are not).
- The 4U emd word-32 colour table and the unconverted etd blocks: not ported.
- 4U-only recipe items replaced (list above). No 4U quest (none exists in the dump). Test quest on GU's HR5 rows. Hunter's Notes: no
  tips page, threat 5 (S).

## Open (next steps, in order)
1. **Play again**: the black patches, the normal-mapped body, the AI picks (log the actions), the armor / weapons in the smithy (a
   piece lists once its first material is owned: carve him first), carves and break rewards.
2. Play the Hub G1 test quest 11131: the 7/81 shots at frame 50 (look, direction, ground / hunter hits, blast) and their sounds 210 / 211
   (0.4.2: heard at launch and at impact?); the 0.4.4 volley (three rocks arcing around him, the launch flash, the two landing looks, the ruby
   crystal and its shatter about 10 s later at 60 fps); the log's `volley` lines show each pick.
3. Basarios' 7/28 rock throw: ported in 0.5.3 (see "0.5.3").
3. Find 4U's real Ruby Basarios quests (event / DLC extdata) and port them in place of the test quest.
4. Read the em-39 tests of class uEm038 (`cmp #39` in 0x7ff000..0x93a000) the way Black Gravios' plan does for 41.
