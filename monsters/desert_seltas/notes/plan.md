# Desert Seltas and Desert Seltas Queen port

One package (`monsters/desert_seltas`), two allocations.toml entries (`desert_seltas`, `desert_seltas_queen`), as
Dalamadur and Shah Dalamadur: the Queen's 4U quests always bring her Desert Seltas. 4U addresses: the v1.1 exe
(dump/exefs_v11). Facts are read in code or data unless marked "inferred" (strong reading, not proven) or "guess".
Current version 0.1.21 (core 3.0.0); version list at the end.

## Identification
- 4U: Desert Seltas = em 94 (emName 94), run by 4U's uEm025 with Seltas (slot 44 0x777b18); Desert Seltas Queen = em
  95, run by 4U's uEm026 with Seltas Queen (slot 44 0x7957c4). Arcs em094.arc / em095.arc.
- GU: Seltas 0x4c (em076, registry 61), Seltas Queen 0x45 (em069, registry 58); GU ships em076_00 / em069_00 only.
- Port IDs: Desert Seltas 0x14c (Seltas variant 1, registry 148), the Queen 0x145 (Seltas Queen variant 1, registry
  149). GU's classes uEm076_00 (vtable 0x17ecf54, slot 125 0xfdc074) and uEm069_00 (0x17e7f88, slot 125 0xf9c8b4) run
  them (package.toml gu_classes, one class per entry: module/build.py).

## Classes, species tests and AI
- GU kept 4U's species tests of em 94 / 95 as variant tests: the variant byte (this+0xb5f5) is read 31 times in
  uEm076_00 and 86 times in uEm069_00, where 4U tests em 94 / 95. GU's EMC tables keep their 4U bodies as op-0x92
  variant-1 blocks: in every such script the variant-1 body equals 4U's em-94 / 95 body.
- AI tables: 4U em025_cmd (em 94) / em095_cmd (em 95) in GU's language (tools/build_seltas_arc.py cmdtbl()), GU's
  variant-1 body where the engine needs GU's language. The Queen's group 14 script 0 is in 4U's em095_cmd only
  (em026's and GU's group 14 are empty; it runs 16/4) and is appended. GU's class asks for group 14 where 4U's does
  (GU f8c7c0 `mov r1, #14; strb r1, [r0, #0x18]` = 4U 0x798418), so it runs for her as in 4U (what sets that request
  is not traced further).
- Action closure: GU's dispatchers send every action of their tables to GU's twin of the 4U handler with 4U's
  parameters: Queen 1/31 -> 0xf92528 (motions 0x41c / 0x477 by variant), 6/0 6/4 -> 0xf954d0(0 / 1), 6/2 -> 0xf957a8,
  6/3 -> 0xf9590c, 7/1 -> 0xf964d0 (s0 -200), 7/26 7/30 -> 0xf9739c(0 / 1, 0), 7/35 7/39 -> 0xf9768c(0 / 1, 0),
  16/0..16/5 = 4U's 0x792224.. (4U 0x79a184). The twins keep 4U's species tests as variant tests: 4U's Queen class has
  97 (80 in handlers, 17 in its dispatchers), GU's class 86 variant reads plus GU's dispatch moving 4U's inline cases
  into functions (7/7 -> 0xf96954, 7/55 -> 0xf9852c, 7/63 -> 0xf99454, each with its variant test and her motions
  0x47b / 0x474 / 0x494); the 8 em-95 tests of 4U (1/31, 1/35 x2, 7/2, 7/11, 7/23 x2, 0x7915dc) each have their GU twin
  with the same attacks (58 + 61, 65 / 43, 62 / 23, 59 / 14, 68 / 56). Desert Seltas: a GU handler for each. Pitfall
  for dispatch readers: shared case tails are not stubs, GU has a cat-6 table, and GU's motion call is 0xb058c.
- The AI condition with the Desert test: 4U 0x788600 = GU 0xfc85bc.
- Other early variant returns in GU's Queen class (scan of every `ldrb [this+0xb5f5]`): 0xf8d0a8 (an AI condition,
  stage 9 / 10 only). 0xf8af44 is not hers: it is in uEm068_00 (Najarala) slot 130 0xf8ab20, variant read 0xf8af48,
  `cmp r0, #3` and a return for any other variant (tools/variants_gu.py uEm068_00, tools/sym.py gu 0xf8af44).
- Attacks: GU moved her 4U attacks 69 / 70 (7/26 7/30 16/0 / 7/35 7/39) to its records 47 / 51 (GU 47 / 51 = 4U 69 /
  70 but for GU's retune bytes 28 / 31; GU's 69 is an empty record) and its twins post 47 / 51 where 4U's post 69 / 70
  for her. So her attackdata is GU's 70 records.
- Her charge handler 7/26 / 7/30 (4U 0x78f0e8 = GU 0xf9739c) holds the same constants in both games (80, -60, 4, 60,
  -80, 1, -1, 30, 20, 104).

## Reactions (module/seltas_react.c, tables from tools/react_seltas.py)
- Category 10, requested by the engine, not by the AI. 4U 0x79463c tests the species (W+0x1c0 == 26 -> 0x7946a4, else
  em 95's switch 0x794660, 46 numbers, her own motions 0x33c..0x347); GU 0xf9be10 keeps the normal Queen's switch and
  returns at once for any variant (`popne` after the variant read). Without a port she froze in her first flinch
  (10/7 with her last attack's motion until her death).
- Port: an entry hook on 0xf9be10 runs em 95's switch. Her reactions 30 / 31 / 187 use their 4U tables (OWN_4U). The
  other numbers whose 4U table is the normal Queen's play GU's normal-Queen table; GU shortened 99..102 and 105 there
  (deviation: she does what GU's normal Queen does; their 4U op-0xfe data has another layout, not traced).
- Desert Seltas: 4U's Seltas class 0x785b58 has no species test in its reactions and GU's 0xfdb3b8 none either.

## Shots (tools/shots_seltas.py, module/seltas_shots.c)
### What GU drops
- GU kept the species tests around the Desert Seltas' shell posts but posts nothing for variant 1 in 0xfd5010
  0xfd5e58 (shell 0x13b) and the second shot of 0xfd7c78 (shell 0x139) (`ldrb [this+0xb5f5]; cmp #0; bne` past the
  post; 0xfd745c's test picks a follow-up action, 0xfd4b00's skips a block not read). 4U posts his own uShell012
  subtypes there (0x661f6c: 58 / 56 in 0x77f618 and 0x7802e0, 59 / 57 in 0x7819d4 and 0x781eb8; the Seltas' are 7 / 6
  and 24 / 13). More skipped sites: 0xfd7c78's mode-0 shot (7/52 7/60 7/63, 4U 0x787270: 117 / 118, its modes 1 / 2
  post the shared 90 / 91) and the Queen's 7/56 (0xf9866c, 4U 0x796928).
- The Queen: 4U 0x78e688 (7/9 7/79: modes 0 / 3 only) and 0x796928 (7/56) post subtype 92 for her where the normal
  Queen's is 1 (0x661bec); GU's twin 0xf96a38 posts the normal Queen's shell 0x127 kinds 0 / 1 / 2 for both. The
  Queen's 4U shell posts (0x661bec in 0x780000..0x7a0000) are 0x78e688 modes 0 / 3, 0x796928 (7/56) and the species'
  0x787270 (his).

### Their shots in 4U
They differ from the species' only in effects and some record bytes (asserted in the tool): uShell012 56..59 fly /
hit with (70, 10) / (70, 12) = em094_201 / 203, mask -1, records 38..41 (the Seltas' 6 / 7 / 13 / 24: (36, 1) / (36,
5), records 5 / 6 / 12 / 20); uShell001 117 / 118 with (70, 10) / (70, 12) / (70, 11), records 89 / 90 (36 / 74: (36,
1) / (36, 5) / (36, 2), 33 / 69); the Queen's 92 with (71, 16) / (71, 17) = em095_020 / 021, record 1 as her kind 1. 4U
posts (70, 10) = em094_201 with mask -1 for all four Desert subtypes 56..59 (standalone and from her back); the
species' 6 / 13 share mask 1 of em025_001. 4U plays request 201 of the owner's bank for every one of these subtypes
(whether his 201 sounds other than the Seltas' is not checked).

### Port: family copies swapped per post
- GU caches a family's def per shell id for every monster (0x48c388; the 412 ids are all taken), so new kinds or a
  changed def would reach a normal Seltas in the same quest (11140). Instead, copies of GU's defs under the port's
  paths (on its own PELs: GU's list-2 records of the ids the kinds post, 0 / 1 / 11 / 21 for shell37, 1 / 21 for
  shell00, 10 / 21 for hers, on their 4U EFLs; and hit data: GU's entries with the bytes where the Desert record
  differs from GU's source record) are swapped into the request's cache read for their posts only (0x48c5e4, back at
  the exit 0x48c54c). GU's kinds, directions and timing stay. Sound: the def's GU pts.
- GU's shell takes its effect lists from the def it is created with (0x4a2564..0x4a25fc: [def + 0x78 + 4 * i],
  0x48a8e0), inside the request (0x4a1c84 / slot 0x13c before the exit 0x48c54c), and posts list 2 record uniqueId of
  list listId (0x4a1e50). Every shell is created in the request (0x4a1c84 has one caller, 0x48c62c). The kinds' ef
  files: shell37 kinds 0-5 (0, 0) (0, 11) (0, 11), 6-8 (0, 1) (0, 21) (0, 21), shell00 every kind (0, 1) (0, 21) (0,
  21), shell01 0 (0, 10), 1 / 2 (0, 20), 3 none.
- Child posts: GU's ground splash, a second shell 0x13a that GU's Seltas shell callback 0xfc6a30 posts at a ground hit
  (requests 0xfc6c08 / 0xfc6df0, id = this+0xcac8; also from 0xfdca90). His copy of it uses em094_202, no tint (hook
  0xfdcbe4, file ID 0x10a1e; mid hooks 0xfc6c00 / 0xfc6de0). seltas_shot_any (hook 0x48C4F8, the request's start after
  Tigerstripe's entry hook) gives every 0x13a whose owner, found among the 10 monster slots, is the Desert Seltas the
  port's copy.
- The Queen's class posts a second family 0x128 (em069_00_shell01: kinds 0 / 1 nothing, 2 (u, 20) her ground splash,
  3-6 (c, 31..33) cm200_040) from nine places and from her shell class's ground hit (0xf9dd08, request 0xf9dda4). Her
  ground splash uses a copy (em069_01_shell01 on PEL em069_01b: ids 20 / 21 = em095_021, 4U kind 92's ground and wall
  effect, neutral; GU's hit data; file ID 0x10a5a; mid hook 0xf9dd9c).
- Still GU's: his PEL u list 2 holds GU's ids 1000 (cm202_060 in the normal Seltas' body green 5f7757, colour on: the
  part-break / hit chips GU's class posts) and the Queen's 1005..1035 likewise (her chips in the normal Queen's
  colours).
- Verified in game: his shots and their ground hits in his own colours, also from her back; her shots and splash on
  her copies; no GU 0x13a left.

### Colour and brightness
- The species' 4U shot EFLs em025_001 / 002 / 005 take a code colour (colour block); theirs (em094_201..203,
  em095_020 / 021) have none: 4U draws their shots in the EFLs' own colours. GU keeps the species' colours in its
  list-2 records (em076_00u ids 0 / 11 sand aa9650, 1 / 21 green 788c46, RGB lerp at factor 1.0; records 0 and 1
  differ only in id, mask and colour). The copies are white at factor 0 (shots_seltas.py NEUTRAL, check_colours
  asserts the 4U facts). That GU applies the record colour through the shell kinds is inferred (the record's +0x70 is
  0).
- Her two shots' EFLs carry 4U's Intensity 1 (em095_020 ff708c87 / ffb5fff0, em095_021 ff609e90 / ff7fb299), which the
  x2 bake makes nearly white; his em094_201 has none. build_seltas_arc.py SHOT_1X draws em095_020 / 021 at 1x
  (deviation, as the dust). Verified in game.

### Status bytes
- Paralysis = attack record +0x10 bit 2. Every hit of his shots paralyses, which matches 4U.
- GU's hit entry +0x14 is a second status bitfield (0x04 only on Malfestio's shells; copied, it caused confusion).
  In 4U only the Desert shot records and 4U Nerscylla's bite record 45 (em027 / em096) carry +0x14 = 4; GU's own
  Nerscylla and every GU paralysis record have 0 there (scan of GU's 137 enemy / ems arcs). What 4U's hunter code does
  with it is not found. It is not copied (shots_seltas.py GU_STATUS2).

### Her 7/15 / 7/34
- Both games send 7/15 / 7/34 to the shot function in modes 1 / 2 (4U 0x78e688 = GU 0xf96a38), which posts no shell
  there. 4U's dispatch 0x793b30 (table at 0x793b54, on +0x1cb): 7/9 -> shot mode 0, 7/15 -> 1, 7/34 -> 2, 7/79 -> 3;
  modes 1 / 2 set 0x426 and call attackEx 0x933144 (attacks 20 / 49 / 48), no shell. Anim 38's group-2 id 1100 is a
  marker (4U 0x39170c clears obj+0x11), not an effect.
- The motion effect of 0x426 is MEF id 1 = em095_005 element 0 on joint 1 at frame 100 (GU's own Queen: record 260
  em069_00_003): a close-range water burst in both 4U and GU (GU's own Seltas Queen shows no bullets either). The
  charge glow (id 8) and the burst (id 1) show in game.
- Design decision (deviation from 4U): 7/15 / 7/34 fire 7/9's three shots too, after the burst (seltas_shots.c
  seltas_shot_qm at GU 0xf96b14: modes 1 / 2 pass the gate as mode 0, at 0x426's frames 100 / 110 / 120). Not
  verified in game.
- PEL slot-0 records: 4U never stops a slot-0 effect (monsters/dalamadur/tools/build_dalamadur_arc.py pel_slot_end);
  the follow tail (efl4u2gu PEL_TAIL_PREV) carries GU end mode 1, which stops the effect at its run's falling edge.
  Every slot-0 record gets end mode 0 (pel_ground_records; 10 records in each PEL u, 10 bytes each). Posted ones, all
  1-frame runs: hers id 1 (0x426), qe006_007 ids 530..533 (0x18, 0x19, 0x5a); his em094_007 ids 1 / 3 (0x341, seven
  puffs then one), em094_204 id 14 (0x350, his impact burst).
- Ruled out (backed out): Capcom's bullets (GU em069_00u record 260), efl4u2gu blend_fill and 'opaque_chunks'.

### Left as GU's
7/63's two shots (GU shell 0x139 kind 3, 4U kinds 90 / 91 shared with the species: the species' em025 effects, green
for 90, uncoloured for 91; GU draws both green); his volley's element mask (GU's 2 for every shot, 4U picks 117 / 118 =
mask 1 / 2 by 0x93731c, what it tests not known); his shots of subtypes 58 / 59 take the hit bytes +0x08 / +0x18 of 56
/ 57 (GU has two hit entries).

### Trail from her back (open)
Capcom's em076_00_001 is rebuilt (8 entries): mask 1 for kinds 0-5, mask 2 for kinds 6-8 (on her back), the two sets
equal but for GU's tints and entry 6 (the 4U-derived 384-byte type-5 unit): node +0x70 = 150.0 (0 in set 1) and unit
+0x120 = 0 (0x12c000 in set 1). The port's copy posts em094_201 (all units) for both ids, as 4U. Meaning of node +0x70
not traced (a guess: an offset or a delay); not ported. Kinds 6-8 sh (FUP ints 144 200 0 -1, v1 (100, 0, 0), v2 (0,
275, 625)) differ from 0-5; 4U's subtype 57 motion not compared. Reported in game: the trail of his shots from her
back is often shifted instead of pointing to the abdomen.

## The pair (module/seltas_pair.c)
- 4U: a male of either species pairs with either Queen (0x77cdc4 / 0x784a80: em 26 or 95 into [W+0x8d88]+0x50; the
  Queen 0x78c008: em 25 or 94). Before an area move his slot 66 (0x788c64, no species test on that path) moves him to
  her area ([W+0x1f4] = her [W+0x14c]) or keeps him where she is.
- GU does it in its area-move engine: her slot 9 (0xf8c108, every 300 frames) and her call 0xf96230 (phase 0) hand her
  area to the monster with ID 0x4c (0xbe5ec: record +0x5dc4 bit 0, +0x5dc5 = area); his slot 152 (0xfc768c, asked by
  the requester 0xb8568) finds the Queen with ID 0x45, sets this+0x1404 bit 27 (no random move, 0xb83ec) and keeps him
  in her area. Both compare the full 16-bit ID (variant byte included): a Desert Queen calls a normal Seltas, her
  Desert Seltas never finds her. GU's other partner searches in the Seltas class (0xfc72bc, 0xfc7340, 0xfc75a0) compare
  the em byte and find her.
- Port: 0xbe5ec entry: at her two calls (lr 0xf8c17c / 0xf962dc) a Desert Queen calls 0x14c (her quests bring him; 4U
  would take either male). 0xfc768c entry: for the Desert Seltas GU's own code with the Queen found by her em number
  (either Queen, as 4U). The normal pair keeps GU's code.
- His jump out of the sand at her call: buried (6/3, GU 0xfd440c = 4U 0x784308) he waits for his partner's motion
  0x465 (her 7/72, 0xf99504) past frame 328, then 6/4 (motion 0x45c). 4U 0x784498 asks the partner's frame
  (0x91ab1c(partner, 1, 0, 328.0, 0.0)); GU 0xfd4590 asks his own (`mov r0, r4` before 0xb0a24), and his buried loop
  (motion 1, 301 frames) never reaches 328. A GU slip in code only a variant runs. Port: a mid hook at 0xfd4594 hands
  the test his partner.
- 6/3 digs him out when the pair's timer +0x54 runs out (timerDown 0x72128 = 4U 0xb0709c) before his partner's 7/72,
  after testing partner present, her rec+0x2c0 == 1 (GU 0xbcb9c: 0 / 1 / 2, set to 1 by the damage handlers, inferred:
  in combat) and the same area; only his dig-in sets the timer (GU 0xfd3ec4 at its motion end, 3600 frames).
- Log lines: `dsq calls her Desert Seltas to area N`, `ds stays with his Queen` / `ds may leave his area`.
- Verified in game: her calls every 300 frames, his rides (7/66 on her 7/73 and 16/x), the pull-out (her 7/72, his
  6/4).

## Launched flights and his burst
### The flight
- The Queen's launch (her 16/4 -> 16/5 -> 16/6, his 7/66 -> 7/67) is the Desert pair's own: of the four tables only
  4U's em095_cmd starts a 16/x action (g14 s0 `00 10 04`); em026_cmd and GU's em069_00 start none. GU kept the code but
  no GU table reaches it, so GU never ran it. Their scripts are 4U's byte for byte (her g14 s0, his g7 s18 `00 07 42`).
- His side: 7/66 (GU 0xfd9d94 = 4U 0x7835b4) rides on her; step 6 waits for her 16/5 and plays 0x44f, step 7 waits for
  her frame, step 8 sets 7/67 (GU 0x76984 = 4U 0x94ef9c). 7/67 = GU 0xfd9438(this, 1) = 4U 0x782da8(this, 1) (7/64 ->
  7/65: the same flight aimed at her target, mode 0). Steps (GU rec+0x1a1): 0 set up (motion 0x44f, attack 34, the
  probe vector rec+0x900), 2 the flight until a wall contact (rec+0x8f0, counted by GU's stage contact 0xa75f4 = 4U
  W+0x958) or its timer rec+0x1bc runs out (36 frames in mode 1, 60 in mode 0, counted down by this+0x1c), 3 the crash
  (velocity 0, attack 35), 4 nothing more. Neither game's handler ends the action, and 0x44f loops (61 frames, loop
  0, both games).
- Her 7/73 (GU 0xf995f8): wind-up 0x48f, take-off 0x4a5 / 0x4ab with attacks 55 / 56 / 68, then 0xc752c(this, 0) (a
  target player for whom 0x2c7d6c holds, inferred: paralysed) -> 8/0 (her flight, from which group 14 starts 16/x) or
  none -> 7/74 (land). The MH4U wiki: Beetle Cannon is "always performed while fused if her target is Paralyzed"
  (inferred to match).
- GU drops two 4U posts from it: the launch post 0x79a2c8(her, him, 2) and the crash blast (4U 0x663220 at joint 1:
  uShell003 subtype 240, init 0xc548c8 adds flag 0x800000; GU calls joint 1's getter and drops the result). The crash
  blast's effect is (2, 2) = lb000_002 (the init 0xc544d0 reads 2 bytes per subtype from 0x101ddcc; Zinogre's 129 /
  135 / 235 / 236 read (2, 31) = lb000_031): a hit spark, not the burst (inferred). The launch post 0x79a2c8 (at the
  start of his launched flight 0x78321c and at her 16/6) -> 0xc0a56c(mgr, 59, area, him, mode 2) -> 0xc0a614 ->
  0xc0765c(mgr, 2, ...) is a camera request (target him, offset (0, 500, 300), pitch -60 degrees as u16 angles, 1.0).
  Neither is ported.
- While in 7/64..7/67 he takes no new command from her (GU slot 119 0xfc8a88: `num & 0xfc == 64` skips 0x7fc5c).
  After 7/65 / 7/67 both games expect category 11 or 12: 11/8 (the fall; GU 0xfdbdb4 case 8 = 4U 0x77c91c, from
  message type 6) or 12 (his entry, inferred; GU slot 119 at 0xfc9104 = 4U 0x77cfdc), each setting the pair's +0x6a.
- GU's same-action watchdog (0xad7b4 = 4U 0x93f6e4): 7200 frames in one action (this+0x13f8) end it; its gate is byte
  +0x2a2c bit 1 of the object behind the pointer at MAIN 0x1838bc0. Without a port he stayed in 7/67 (motion 0x44f)
  until the quest ended.

### His burst (seltas.c launch_end)
- In 4U her "Beetle Cannon" fires him from her tail pincers and shatters him; her tail launch kills him "leaving behind
  no carvable remains", then she digs up a new one (monsterhunterwiki.org Desert_Seltas_Queen_(MH4U)), matching 4U
  play. So he dies at the end of the flight, which is why the handler ends no action.
- 4U's em message dispatcher 0x687998 has two death messages: type 5 = the death decision 0x92c0a4 (= GU 0x9b2bc, the
  same start), type 6 = 0x948614 (= GU 0x9c2b4: 0x921dfc(13) bits into W+0x7993, then 11/8; GU 0x667e0 -> 0x9c2b4 = 4U
  0x687b44 -> 0x948614). His 11/8 (4U 0x77c91c case 8 = GU 0xfdbdb4 case 8, kept by GU) runs after a launched flight
  its own script (4U 0xfdd684 = GU 0x17ee3e0: (b, 0) (4, 1) (2c, jump-arc data) (37, 2) (d, 0x8c) (0, motion 0x350)).
  Motion 0x350 is Desert-only (4U em094 bank 3 slot 0x50, 165 frames; GU's em076_00 bank 3 has 71 slots, the port's
  81) and posts MEF id 14 = em094_204 at frame 1 (PSL em076_01_3 entry 0x50 and PEL u list 1 id 14 carry it): the
  burst.
- 4U's Seltas reaction dispatcher 0x77c91c, on reason 8 ([W+0xe28]+0x1cb) while in 7/65 or 7/67, sets the pair's
  +0x6a, requests the reaction behind 0xfdd684 (category 11) and calls 0x78968c, which takes her target, skips it
  unless it is a live hunter and measures his distance to it against his size (inferred: the wiki's guaranteed stun at
  the impact). What sends reason 8 / the type-6 message at his crash is not traced (inferred: the crash blast GU
  dropped); what kills him in 4U's code is not found (his crash step's uShell003 240 has power 10, type 10; neither
  class writes his HP; the Queen's 16/5 helpers 0x798fe0 / 0x799e24 / 0x799cac / 0x7993dc aim and post effects).
- Corpse: in his death state (category 12) after a launched flight his corpse time rec+0x5cc4 (set at death from
  0xbd7e0, counted down at 0xc93e4; 4U W+0x798c) is zeroed: GU slot 119 0xfc9104..0xfc9168 once the pair's +0x6a is set
  (his crash step sets it), 4U 0x77cfdc..0x77d21c. No corpse, nothing to carve, in both games.
- Port: SHATTER_DELAY (10) frames after his crash step (rec+0x1a1 past 3, the pair's +0x6a set) in 7/65 or 7/67, on
  the controlling machine only (EN_CONTROLLED, Dalamadur's rule): setHP(-1) through GU's setHP 0x9a764 (a negative
  value = 0), then GU's type-6 reaction 0x9c2b4 (11/8 with that script). The delay keeps GU's crash attack 35 (frames
  0..10). Log line `ds shatters ...: 4U's death by impact`, then `ds 1 action 11/8`, `motion 350`. Verified in game:
  11/8 with motion 0x350 plays (138 frames), no corpse. Ruled out: the type-5 decision 0x9b2bc(this, 0) (a plain death
  in the air, 11/1).
- Not ported: 4U's stun check 0x78968c at the end of that 11/8 (GU's twin stores rec+0x2bd into the pair's +0x78), the
  camera request (id 59). Open: whether 4U counts him as hunted (here GU's death counts); multiplayer not tested.

### The new male (seltas.c buried_entry)
- 4U: the Seltas class's entry slot 54 (0x7890a8; GU's twin slot 137 0xfc96dc gives the category-12 action that GU's
  reset 0xb8c54 then sets) gives the Desert Seltas 12/1 (`[W+0x1c0] != 25` -> flag 1) and clears the pair's +0x6a;
  GU's slot 137 gives 12/0 to every variant (12/1 only on stage 15). His 12/1 (0x777c6c) = sleepFlagA, sleepFlagB,
  W+0x978 = 1, setTargetMode(4), vertSet(0x93e7b4), setActionNext(6, 3): he enters buried and waits for her pull (6/3);
  without a partner he digs out, 6/1. GU's 12/1 is only its stage 15's (4U's first three steps, then a fixed point).
- The restore comes as soon as the body is gone (no corpse after a launched flight in both games). The respawn delay
  (GU's death / restore state machine on rec+0x5cc1, 0xa66d4) is not traced in 4U.
- Port: on a Desert Seltas' first frame of 12/0 (HP > 0, never a corpse), the pair's +0x6a cleared and 4U's 12/1 body
  with GU's twins instead of the fly-in; every 12/0 entry is buried, his Queen found by the monster slots when the pair
  names none. His buried point = her position (inferred; what 4U holds in W+0x218 at an entry is not traced). His 6/3
  runs on the controlling machine only. 4U's 12/1 skips the dig-in, so the pair's timer would be 0 and he digs out at
  once: buried_entry sets it to the dig-in's 3600 frames (deviation until 4U's source is found; what fills it for a new
  male in 4U is not found, the other 4U writes to a +84 are timers of other states or of other objects). It also sets
  rec+0x5c8c = 1 (GU's restore-entry mark: GU's restore entry 12/0 (0xfcf3bc mode 2) sets it, as many classes' entries
  do; 0xaf3f8 reads it for this+0x10 bit 3; 4U's 12/1 does not).
- Alert state: rec+0x2c0 through 0xbcb9c(this, v); 0xa4444 plays the unit's request 22 only on 0 -> 2 (noticing,
  0x7eb28 / 0x7eee0), 23 on 2 -> 0; damage sets 1; the reset leaves 0. GU's perception 0x7f0cc looks and listens only
  at alert 0, so buried_entry does not write the alert state (writing 1 made the monster lose the hunter).
- Discovery sting: sSoundControl 0x4e4224 tracks the units' alert states (rec+0x2c0 reads at 0x4e4a7c / 0x4e4b40 /
  0x4e4cd8 / 0x4e4d28, unit slots at ctl+0x1b14 / +0x1b5a). Its unit scan raises ctl+0x1b9d at 0x4e4ef8 for a unit in
  battle whose slot mark +0x1b5c is 0 (and sets the mark), clears the mark while the unit's alert is 0 (0x4e4b18; his
  death sets 0 through 0x75c40); 0x4e51c8 posts it from the flag (0x4e5240..0x4e5288, stream ch 4 kind 6 id 10, 14
  for variant 4). Port: seltas.c seltas_sting (hook 0x4E5240) clears the flag before the post from his buried entry
  until 180 frames after he left the ground (QUIET_MAX 3600), deviation from GU's sound control; other discoveries
  stay. seltas.c seltas_mark (hook 0x4E4B18, MID_EXIT 0x4E4B20) skips the scan's clear of his announce mark while his
  Queen fights (inferred: then his restore is no new unit and nothing is announced). With both, the sting and the
  hunter's startle at a new male are gone (verified in game; the startle source itself is not traced, the announce
  flags are read only in sSoundControl 0x4e51c8).
- Verified in game: three launches, each ending in his burst; each new male entered buried under her (12/1 -> 6/3) and
  was pulled out (her 7/72, his 6/4) about 1.3 s later; the first rode her again and fired on his own shell families.

## Her pin (seltas_hold.c)
- Her 16/2 (GU 0xf9b250 = 4U 0x7924a8): from the attack frame (attack 57, GU's record in the port's file) while this
  machine controls her (this+0x7420 = EN_CONTROLLED, not a catch flag) the target check 0xc7318(3, rec+0x234,
  rec+0x230) = 0 -> 7/75; at the motion end = 1 -> 16/3. The check (kind 1): hunter [[0x1885c58]+0x1c+4i], vt+0x88, the
  area, hunter+0x3266 = her record +0x1b6 (+0x3266 = +0x321a at the hunter's reaction 0x2f6458 for cat 128 types 0 6 7
  16 19 / cat 64 type 38). The 8/0 before it is a wait (0xf94540 group: motions 0x487 / 0x48b fused).
- GU dropped 4U's hold-point writes 0x799e24 (modes 0..3 at 7/73, 16/2, 16/5), so the bar to break free was nearly
  empty. GU's twin of that array is dtbase +0x80 (em069_00: 4U's mode 0 with z -350). Ported in seltas_hold.c (hooks
  0xF9C8B4, 0xF9BAF4); log `dsport: dsq hold mode 1`. Not verified in game (no pin in the test runs since).

## Assets
- tools/build_seltas_arc.py: em076_01.arc (615 entries, file IDs 0x10a00..) and em069_01.arc (636 entries,
  0x10a40..): GU's own variant layout (em001_02.arc): their own files under emNNN_01, the files shared with variant 0
  under emNNN_00's paths and IDs (no file under a GU path may differ from GU's: m10818 has a real Seltas next to him).
  The shell family copies sit at the arcs' end (his defs 0x10a1c / 0x10a1d / 0x10a1e, hers 0x10a59 / 0x10a5a).
- Model: 4U MOD + MRL from GU templates, albedo + GU specular maps. Parts states: GU's layout; 4U group 50 (the frenzy
  look, 4U's part rows show it only in state 10) hidden in the base states GU's slot 132 applies every frame (Seltas
  0xfc95e8 states 0 / 8, Queen 0xf8d71c / 0xf8d728).
- Constant-colour additive materials: every one uses template 'add_const' = GU em076_00 mat 3 'XfB__m02_add' (its words
  and block equal em069_00's m03_add but the material type, and it has no animation block), with
  gu_entries(extra=mrl_anim.CONSTANT_MAP). On the lit 'add' they drew wrong (his abdomen fog growing with distance, her
  underside glow never going off).
  - Her 4U 'XfB__m03_add' (mesh 29, g14: 112 vertices on the underside of thorax and abdomen, 54 % of the normals down,
    90 on body vertices, bones 1 / 142..144) is a constant-colour additive overlay (CBMaterialConstant base (2, 2, 2,
    1), states BSAddAlpha + BSBlendBlendAddDestColor, RSMeshBias10); 4U em095 = em026 byte for byte, its 4 animations
    too. GU's em069_00 (Capcom's conversion) draws it on a constant shader (FAlbedoMapConstant,
    FConstantColorNoVertexColor, FConstantOutputLite, FTransparencyAlphaConstant) with the 4U keys 1:1 on
    $Globals.fConstantColor; the entry names are GU strings: 'Normal' (alpha 0 = off), 'Angry_Start' / 'Angry_Repeat'
    / 'Angry_End'. TRACK_MAP has no CBMaterialConstant, hence CONSTANT_MAP. The port's material = em069_00's but the
    texture index; its animation block = GU's byte for byte; mrl_check OK. Verified: the glow shows only in her anger.
  - His 'XfB__m02_add' (mesh group 9) is 4U em025's material byte for byte (CBMaterialConstant, no animation), which
    Capcom's em076_00 draws on the constant template. His and her 'XfB__m02_virus' use add_const too.
  - The other 4U materials with such tracks (em024 em040 em041 em042 em110 ...) keep their output (gu_entries
    unchanged without extra: 3734 animation sets compared, identical).
- Motions: their 4U lists (LMT 67) with GU's finer tracks where GU has the motion, only where the track keys are
  equal.
- Data: their 4U dttune values + GU's retunes of the species where theirs equal the species' (difflib-aligned: Desert
  Seltas' dttune is longer than GU's); Desert Seltas' dtbase (3 own bytes) and bodydata (21 records); the Queen's
  attackdata (GU's 70 records), hitsize (her 4U groups, GU's where equal) and bodydata. His dttune +0xc8 (etd word 29,
  24-byte records) has its sixth record, the 0xffffffff end: 1218 B, GU em076_00's size. tools/dt_convert.py's 'gap'
  reads only etd words 5..34, the block pointers (it had taken every header word inside the file for a block start,
  and his HP word 4 (2500) lies inside that block).
- Carves (tools/hagi_seltas.py): 4U G body / shiny tables in s4, GU's filler in s0..s3.
- Sound: their 4U call / waves / bank / request (tools/snd4u2gu.py). 4U has no battle music of theirs (sound/bgm/battle
  holds no em025 / 026 / 094 / 095 file; the selection code is not read).

## Effects
- tools/efl4u2gu.py effect_set: their EFLs and the qe families their MEF names under 4U paths, PEL u list 1 from the
  MEF, list 2 = GU's (the GU class posts its ids: shell and code effects stay GU's, a deviation where 4U's differ).
- GU's common effects on the motions GU shares with them; 4U's ground-flag records as world records on their ground
  (module/seltas_fx.c on Tidal Najarala's two PSL hook sites, which call it first); grey rock chunks hidden
  (hide_grey_models 'chunks', issue #6); 4U's common dust qe006_* at 1x (DUST_1X).
- Their sand at 1x (own_sand()): every own EFL whose units 4U multiplies by the soil (area colour block or mode-5
  units) had 4U's Intensity 1 baked x2 into the soil-multiplied grey, e.g. em095_000 (178, 178, 178) -> (255, 230,
  162), bright yellow in game. At 1x: (147, 115, 81), the brown of GU's Dunes dust (the built arcs read back). Files:
  his em094_006 / 007 / 008 / 010 / 011, hers em095_000 / 011..014 / 023 / 024 / 028 / 029 (each holds soil units
  only, asserted). Her pull (7/72, motion 0x465: em095_028 x4 + em095_029; then 0x477: em095_025 / 026, not
  soil-coloured) is included. Deviation from 4U's brightness, for GU's look.
- Where GU's motion has its own dust (cm202_*), their own ground sand is left out for it (the rule on environment
  effects): her walk 0x8 (517, every 15 frames next to GU's steps), 0x48 (7), 0x403 / 0x419 (501), 0x422 / 0x42b (522,
  523), 0x424 / 0x425 (21, 17); his 0x41, 0x21c, 0x21d (4). Their 4U sand stays (at 1x) where GU's motion has no dust
  or GU has no such motion: his hover sand (4) in 0x119 0x218 0x21b 0x21e 0x226, his dig in / out (his own em094_010 /
  011; GU has no effect for this move, so 4U's sand is used as long as it is not glaring yellow), her steps and slides
  in her own 4U motions (the arc log lists every one).
- Her rock units: her ground EFLs em095_000 / 011 / 012 / 013 / 014 draw grey model units with her own effect model
  ef_em095 (3 materials), which the shared 'chunks' rule (CHUNK_MODELS) does not name (4U ff333333 / 727272 / 828282 /
  999999 / cdcdcd / 787878 / 8e8e8e); GU draws them black. effects() runs hide_grey_models with {ef_em09N} on their own
  soil EFLs (9 units, her five files; issue #6's rule, deviation). His ef_em094: none. Verified: no black stones.

## Routes
tools/routes_seltas.py: their 4U maps on GU's maps (area_link / area_eat / map_info / area_select): Desert Seltas on
the Dunes (4U 17 -> GU 5: sleep 3, eat 10) and the Ancestral Steppe (4U 1 -> GU 11: sleep 9, eat 8; 4U slot 66, stage 1
sleep 9 for him), the Queen on the Dunes (sleep 5, eat 4). 4U's night Dunes (18) has one more 3 - 7 link than the day
one (the day map is used; the extra hop matters in 11374).

### Area moves by digging (2026-12-08, 0.1.26; not played)
C = read in code / data, S = strong inference, G = guess. Source: the side-session recipe desert-seltas-dig-recipe.md.
- 4U (C): on every hop he first walks on the surface (his in-area route, head 252; each step runs g2 s0: on the ground
  2/0, then 2/9 3/0 weakened or 2/10 3/0; burrowed 6/2), then g1 s34 digs in (3/0 or 3/40, s63, 6/0, 6/2), `05 ff`
  changes the area, and g20 s0 (event bit 16 of 0x918a30) targets his own point 0 of the new area, 6/2 under ground
  there, 6/1 out when condition 10 holds (S: his Queen is not there), then 3/30 (posture 1) or 6/3 (still burrowed).
- GU's Seltas record (donor index 61): move types [1, 1, 1, 1] (fly), kind 1 = s83 (its `9c` area-move branch flies
  3/0 3/1 3/36), no dig kinds (C, area_act_tbl). GU's type 3 has 4U's shape: walk (kind 1) -> at the exit dig (kind 4)
  -> transfer to the entry point -> surface (kind 5) (0x8fb90, 0x96208, C).
- The record object (C, GU code): 0x34 bytes (factory 0x69c2d8 allocates 52; that vtable's slot 4 = the property list
  0x69c4e0: +4 string, +8..+0xb types, +0xc group, +0xd, +0xe u16, +0x10 f32, +0x14..+0x2d kinds 0..25); type read
  at 0x8f380 (obj[+8 + i]), kind at 0x69c1cc (obj[+0x14 + kind]); enemy init 0x70c88 calls 0x69c258 with byte
  enemy+0xb5f6 (EN_ID + 6), stores r0 at enemy+0x7628 (0x70c94).
- Built: core hook aat_record @0x70C8C (module/area_kinds.c, generic): a port whose data file has section AATO for its
  em ID gets a copy of its donor's record object with that entry's types and kinds. His entry: types [3, 3, 3, 3],
  kind 1 = g1 s102, kind 4 = g1 s34 (unchanged: GU's variant-1 body = 4U's em-94 body, C), kind 5 = g1 s103.
  build_seltas_arc.py area_kinds() makes s102 / s103 from the tables (no byte written by hand, shapes asserted):
  s102 = GU's s83 with its `9c` IF body replaced by 4U g2 s0 (its ELSE body, GU's other uses of kind 1, kept); s103 =
  4U g20 s0's em-94 body for stages other than 13: `6f 0a` CASE 1 -> 6/1; posture 1 -> 3/30, posture 4 -> 6/3.
  Left out of s103: op 0x88 (GU's own kind scripts have none, G for its role), `01 00 05 08 00` (GU's op 01 uses
  other point kinds, G) and the 6/2 before 6/1 (the travel to that target: GU's transfer puts him there instead).
- tools/leave4u.py ENTRY_OWN_POINT_0: every AR4U entry of his enters at own point 0 of the next area (88 hop-states on
  maps 31 / 5 / 11 / 32, all with a 4U walk exit = his route's step 0 or, on the Steppe's area 4, his own point).
- Deviations (S): 4U travels burrowed to the kind-9 target, changes the area at that x / z, then travels to own point
  0; ours transfers straight to own point 0 (same visible dig and surface places, time under ground differs). With
  his Queen in the new area 4U leaves him buried where the change put him, ours at own point 0 (then 6/3 in both).
  The Steppe's area 4 normal: 4U's 3/7 at own point 2 before the route is not in GU's walk. GU's 210-frame walk
  time-out (type 3 digs where he stands) is not 4U's.
- Unproven: the order of the area_act_tbl file's kind bytes (= the object's, S; the hook logs donor and own kinds
  1 / 4 / 5 / 6 once); GU's meaning of 4U's ops 0x76 / 0x1d in s102 (same length in GU's table, the build's 4U-op
  check passes; G that they mean the same); whether GU's 6/2 twin under kind 1 moves him well; motion 0x45a (6/0)
  and 6/1 in his em076_01 bank; a move passing an area (no AR4U entry: GU's type 3 then needs the map's exit /
  surface points of his point group, checked on maps 5 / 11 only, not on the aliases 31 / 32).
- How found: GU code read in dump/gu_main/main.asm (0x70c5c, 0x69c258, 0x69c2d8, 0x69c4e0 property list,
  0x8f338..0x8f384, 0xb4ec8, 0x69c1c8); his built table printed by script number in a scratch run of cmdtbl().

## Quests (tools/build_seltas_quest.py docstring for every source)
| GU | 4U | where | what |
|---|---|---|---|
| 1068 | m01030 caravan | village 10 star G, Dunes | hunt Desert Seltas; sub: break his horn |
| 11138 | m10805 guild G1 | hub G1, Steppe | hunt Desert Seltas; Rajang intrudes (slot 2) |
| 11139 | m10815 guild G1 | hub G1, Dunes | slay 30 Bnahabra (sub: 8 Konchu); Desert Seltas intrudes |
| 11140 | m10818 guild G1 | hub G1, Steppe | hunt a Seltas, then Desert Seltas (standin_alt 0x45); sub: deliver a Queen Substance |
| 11374 | m10924 guild G2 | hub G3, Dunes | hunt the Queen, her Desert Seltas comes back (restore 5); sub: wound her tail |
| 11373 | m10928 guild G2 | hub G3, Dunes | a Cephadrome, then the Queen and her Desert Seltas; sub: her tail (4U's frenzy sub has no GU state) |

- 11374 was 11372 until Heaven's Mount's G3 tour took 11372 (11374 checked free: no q%07d.arc, no quest_group entry,
  not in the event catalog 0x1595e98; 11369 and 11373..11399 free too).
- Not ported: m10812 (Purple Gypceros on the Sunken Hollow, Desert Seltas its 50 % intruder: GU has neither); no event
  quests; no quest waits for a GU monster's own quest.
- 4U's m10928 text names a Shrouded Nerscylla, its file spawns a Cephadrome (em 105): the text here names the
  Cephadrome (German: the accusative, as 4U's "einen Cephadrome", m00715).
- GU intruders: boss slot 2 (GU's quests hold them in 2..4), +0xCC bytes of GU's G1 one-intruder hunt q11124 and +0x16F
  bit 3 (set on exactly GU's 417 quests with +0xCC). 4U's intruder list (+0x30): {u32 chance, spawn record} closed by
  0xffff + 0xffffffff; its stat block is 2. 11138's GU Rajang intruder becomes Apex Rajang while the apex package is
  installed (monsters/apex/notes/plan.md).
- Small monsters: 4U's first set as a GU emSetList (format in the builder's docstring); Delex (GU has none) left out.
- HP rows (issue #49): quest HP = base HP (dttune +0x64: hers 5500, his 2500, GU's Queen 5200, Seltas 2000) x the HP
  column of the quest's em_nando_tbl row. Her Seltas is no second boss in either game; GU's Queen and Seltas hunts sit
  at GU's one-boss rows (q11305's 71 = the median of GU's 47 G3 one-boss hub hunts; 6, 7 and 14 stars likewise), 4U's
  at 4U's (m10911 / m10924: 61, the row of every 4U G2 one-boss hunt); the Cephadrome of 11373 is a second boss in
  both (4U m10928 / m10919: 42, every 4U G2 two-boss hunt's first row). 11374: her row 71 (4U 61 = m10911's 61; 12265
  HP, GU's Queen 11596), his 89 (his 4U 42 over the Seltas' 36 in m10911; 7375 HP). 11373 (two-boss against two-boss):
  4U m10928 over m10919 (both 1.0) on GU's two-boss G3 Queen hunt q1011003, her 56 (9790 HP; GU's Queen there 9256),
  his 64 (5050 HP; GU's Seltas there 4040). A 4U HP figure of 7150 seen in databases is a generic G x1.30 on her base
  HP, not a quest row.
- 11373 spawn (issue #53): GU's quest start 0x3adbcc spawns boss slots 0 and 1 only; a later slot comes by the spawn
  type's waves (GU table 0x162a680, read there and in 0x3a08e8), an intruder roll or an appear condition (+0xB3 + 5 k).
  GU's own quests with the Queen and her Seltas after another boss use a spawn type with every round 0 (q1011003 row 4,
  q10634 row 2, q10739 row 7; over GU's 15 Queen quests). 11373 uses spawn type row 3 (4U's waves 1, 2: the Cephadrome,
  then the Queen and her Desert Seltas; quest4u.spawn_type, Stygian's issue #44 rule) and rounds 0. The wave code runs
  only with the quest's flag word bit 8, which the setup 0x3abd38 takes from table 0x162a7e0 by quest type (+0x10:
  0..5 -> 3, 1, 2, 4, 0x101, 8); every GU quest with a spawn type is type 5 (70 quests, the four Queen hunts above
  too), so 11373 is type 5 (its template q11306 was type 0). With spawn type set but quest type 0 the Queen still came
  at the start. The type-5 build is not verified in game.

## Hitzones, parts, breaks
Their hitzones and break / sever groups are 4U's (hitsize, dtbase / dttune). Break rewards (tools/items_seltas.py):
4U's G groups on GU's species records (Seltas conds 10 / 20 = 4U groups 0 / 2; the Queen's 10..50 = 4U's 0 / 2 / 3 / 4
/ 5); 4U group 1 (the Queen's frenzy crystals) has no GU part.

## Items, armor, weapons
- Materials: 4U 1388..1390 -> 3055..3057 (his), 1397..1401 -> 3058..3062 (hers); 4U 1396 D.S.QueenConcentrate is GU's
  item 1032. S.Queen Concentrate (no GU item) -> D.S.QueenConcentrate in every recipe and table.
- Armor (tools/gear_seltas.py, the Queen's entry): 4U Seltas Z, models 430 / 431, template GU Seltas X (914 / 915),
  defense scaled by Seltas X's GU / 4U ratio, the template's 5 level rows with Hyper S.Queen Cortex -> D.S.Queen
  Cortex. 4U's Faulds Z resists differ from the other four parts; GU's series holds one set: the four parts'
  (deviation). Colour: 4U's 0x07 on both dye slots (tools/gear4u.py colour rule). Every tinted (type 3) material of the
  20 model arcs already selects plain FTransparency (the built arcs read back), so GU draws the colour in full and
  --opaque-tint (build.py, notes/porting-guide.md "Armor colour") changes nothing (byte-equal arcs).
- Weapons (tools/gear_weapons_seltas.py): his SnS (3), GL Monsieur Gore+, DB (3); her Hammer, LBG Battalion Strafer, GL
  Seltas Fortitude, Bow (2). Own models 101 / 93 / 105 / 82; GU's models 50 / 80 / 84 for the lines GU's normal Seltas
  weapons carry. Left out for review: IG Cannibal Happa, CB Maximinsect (half theirs).
- Names: GU has its own "Battalion Strafer" (weapon06MsgData 206, Machine Strafer's final form) and "Seltas Fortitude"
  (weapon09MsgData 290), equal in all five languages (checked over every GU weapon / armor name). Her LBG and GL lines
  carry Monoblos' " (4U)" label in every language (gear_weapons_seltas.py LABEL_4U); then none of the 22 (12 weapons,
  10 armor pieces) equals a GU name.
- No 4U Palico piece is named after them.

## Notes, names, icons, text
- Hunter's Notes entries 132 / 133, threat 6 (tools/notes_seltas.py), each right after its GU species; names = 4U
  emName 94 / 95 in monsterName's dummy5 / dummy4 (tools/name_seltas.py, on portdata.name_section); board / quest
  icons: their cells (ui_icon 208 / 209, icon_4u 103 / 104).
- package.toml: `class = "Neopteron"`, requires_core 3.0.0.
- Chinese text (lang/zh_TW.toml, zh_CN.toml, 154 keys each, written by hand): 29 strings are GU's own (exact English
  match in GU's GMDs and quests, e.g. "Netting Neopterons" = GU q11114's text, the client titles, "Reward hits 0..."),
  the rest this project's on GU's terms (沙漠 = GU's "Desert", 徹甲蟲 / 穿甲虫 Seltas, 重甲蟲 / 重甲虫 Queen, her
  items as GU's S.Queen ones, "+" = 改, 單手劍, chS 工坊); the two names are this project's (no Chinese release or fan
  name found). translate.py check: 0 missing, 0 stale, 0 unseen glyphs (訕 蟑 replaced).

## Core change: guest_in
allocations.toml `guest_in` = quests of another entry of the same package where this one is a further boss under its
standin_id: module/main.c standin_swap and em_arc_request, module/items.c bui_record_c (break rewards), module/notes.c
notes_live (Notes unlock), module/port.c port_guest; tools/alloc.py checks it (a lessee, not a companion, each quest
owned by exactly one other entry of the package). module/save.c: two lessees in one quest take one slot each. Also
added for this port: per-entry gu_classes.

## Limits (notes/porting-guide.md)
Save: both lease a slot per quest (save = "lease"); armor create record past the save's 576 listed bits: the mod's
store (module/gear.c). Removal leaves the save as GU's.

## Logging
The working hooks keep short `dsport:` lines; seltas_act_log logs each action change (as Black Gravios', Dalamadur's
and Gogmazios'). Test-only hooks were removed for the release: diag, part_watch, flight_log, pin_watch, seltas_hreact,
seltas_alert, seltas_snd, seltas_dsq_act (hooks 0xF9C8B4 0xBCB9C 0x4E34AC 0x2F1C68) and seltas_shot_fx (0x4A1E50).

## Deviations
- Shell / code effects GU's where 4U's differ; frenzy (m10818, m10928) left out (GU has none); 4U's night Dunes -> GU's
  Dunes; m10928's frenzy subquest -> her tail subquest.
- Seltas Z waist resists; recipe substitutes (T.Najarala Splasher -> Najarala Ampsounder, D.Mohran Allbrace -> Lrg
  ElderDragon Bone, S.Queen Concentrate -> D.S.QueenConcentrate); raw / element on GU's balance (weapons4u.gu_scale, as
  Shrouded Nerscylla's).
- Her reactions 99..102 / 105 on GU's normal-Queen tables.
- A new Desert Seltas without his Queen in his area keeps GU's fly-in; the new male's pull timer 3600 frames (4U's
  timer not found); his buried point = her position (4U's W+0x218 not traced).
- His shots' 4U byte +0x14 dropped (GU's second status bitfield there).
- Their sand and her shots at 1x brightness; her own rock units hidden.
- 7/15 / 7/34 fire 7/9's three shots after the burst.
- No discovery sting for him: suppressed for her new male (seltas_sting / seltas_mark).
- The camera request and the stun check at his burst are not ported.

## Open
- Her pin with the hold points (seltas_hold.c): not seen in game.
- The trail of his shots from her back (node +0x70).
- Her fast run with him on her back (a sprint seen as too slow) and her 4U actions no log has shown: 7/21 7/25 7/29
  7/34 7/50 7/52 7/55 7/56 7/57 7/60 7/66 7/67 7/68 7/77.
- 4U's respawn delay (not found) and its stun check 0x78968c; how often she leaves an area (her 4/0 burrow from AI
  script 1/28 exists, motions 0x406 / 0x411; not compared with 4U).
- Whether 4U counts a launched male as hunted; multiplayer of the launch / burst.
- 11373 as quest type 5; the HP rows of issue #49.
- Seltas Z in the smithy: each of the five pieces, Blademaster and Gunner, against 4U (colour).
- Whether GU's intruder bytes give 4U's 100 % (11138 Rajang, 11139 Desert Seltas).
- Hit effects of a front leg appearing on the other one were seen once, likely from a weapon's hunting art with cheats
  on; their skeletons, mirror pairs and body volumes are GU's or 4U's.

## Versions
| version | change |
|---|---|
| 0.1.0 | first build: both arcs, AI tables, routes, effects, data, carves, items, names, Notes, 6 quests, Seltas Z, 12 weapons; core guest_in, per-entry gu_classes |
| 0.1.1 | her group 14 script 0; her attackdata = GU's records; armor step with --opaque-tint (output unchanged) |
| 0.1.2 | her 4U reactions (seltas_react.c, hook 0xf9be10) |
| 0.1.3 | their own 4U shots (shell family copies, 12 hooks); arcs gain the copies |
| 0.1.4 | the pair (seltas_pair.c: 0xbe5ec, 0xfc768c, 0xfd4594); sand at 1x, GU's dust on shared motions |
| 0.1.5 | flight log |
| 0.1.6 | shots without GU's tint |
| 0.1.7 | his death at the end of a launched flight (type-5 decision) |
| 0.1.8 | his ground-splash copy (0x13a, hook 0xfdcbe4); all soil-coloured dust at 1x |
| 0.1.9 | ported onto core 2.0.0 (MHGU Definitive Edition v2.0.0); shell effect log |
| 0.1.10 | child-post marks and her 0x128 copy; buried entry (4U's 12/1) |
| 0.1.11 | his death by impact (type-6 reaction, 11/8 with motion 0x350) |
| 0.1.12 | seltas_shot_any; pull timer 3600 at the buried entry |
| 0.1.13 | SHOT_1X; alert state 1 at the buried entry (removed in 0.1.19) |
| 0.1.14 | rec+0x5c8c at the buried entry; alert / sound logs |
| 0.1.15 | discovery sting suppressed for the new male |
| 0.1.16 | her rock units hidden; seltas_mark |
| 0.1.17 | her m03_add on add_const; pin log |
| 0.1.18 | PR state on core 3.0.0: 11372 -> 11374, Chinese text, " (4U)" labels, test logs removed |
| 0.1.19 | add_const for every constant additive material; no alert write; +0x14 not copied; hold points; controller-only launch death / 6/3; reactions 30 / 31 / 187 from 4U; dttune +0xc8 end record |
| 0.1.20 | HP rows of 11374 / 11373 (issue #49) |
| 0.1.21 | 11373 spawn type 3, rounds 0, quest type 5 (issue #53) |
