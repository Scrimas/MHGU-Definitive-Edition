# Tidal Najarala port: plan

Source: MH4U em093 (class uEm023, shared with Najarala em023 and Apex Tidal Najarala em120). Target: GU Najarala's class
uEm068_00, variant 1 (GU ID 0x144, arc `nativeNX/arc/enemy/em068_01.arc`). Process: notes/porting-guide.md, closest
models: monsters/tigerstripe_zamtrios (a 4U subspecies run by GU's own class), monsters/stygian_zinogre (same, with
ported handlers and shells). Built on the save store core + Monoblos. Issue #21, one PR (#23) with Shrouded Nerscylla.
Facts are read in code or data unless marked "inferred" (strong reading, not proven) or "guess". Current version 0.2.11.

## Identification
- 4U emName: 23 Najarala, 93 Tidal Najarala, 120 Tidal Najarala again (Apex, as 119 is Apex Diablos). 4U class: only
  uEm023 (DTI 0x10b6540, size 36328, vtable 0xe66a9c, slot 44 0x7693c8, slot 39 0x761768, slot 40 0x761ab8, slot 46
  0x769bf8, slot 47 0x76ace4, slot 48 0x76a010, slot 50 0x76b4e4, slot 51 0x76b624, slot 66 0x76c000, slot 77
  0x76bac8).
- GU: Najarala = ID 0x44, registry index 57, arc em068_00 only (0x144 free). Class uEm068_00: DTI 0x1851418, new
  0x4d364, size 0xcb40, ctor 0xf7c70c, vptr 0x17e6250: slot 118 0xf7c890, 119 0xf7de98, 125 0xf8903c, 127 0xf7cab0,
  129 0xf7ced8, 130 0xf8ab20, 132 0xf89afc, 133 0xf89e90, 170 0xf894c4, 247 0xf7e634.
- GU category dispatchers: 0 f7e700, 1 f7f230, 2 f826e8, 6 f83184, 7 f868b8, 8 f86d08, 10 f86eec, 11 f87f90, 12
  f82c3c, 13 f88938, 16 f88a78. No category 3.
- Data pool: the core's pool is 512 KB (tools/alloc.py DATA_POOL) and module/build.py refuses a build that does not fit.
  A monster whose data file is refused keeps its donor's manifest (GU Najarala's model, motions, AI and tuning) with
  none of its items, gear, Notes or name, while its hooks ask for shell kinds the donor's family lacks: it looks like
  a normal one and misbehaves.

## Assets, 4U vs GU (md5 per arc entry, frames per motion slot)
- em093.arc shares with em023.arc: AI table `enemy\em023\data\em023_cmd`, camera `e023_cam`, sound call `em023`, bank 3 (under the
  name em093_3, same bytes). Own: model (+ tail), 4 textures, effect base, 14 EFLs, MEF em093_0 / _1, sound bank + 28 waves
  (`em093_fx_shell_water_*`, `em093_vo_*`), banks em093_0, _2, _4. em120.arc ships em093's banks, its own `em120_cmd`.
- Motions: GU em068_00 banks 0 / 2 / 3 = 4U em023's (65 / 69 / 49 animations, same frames in every slot). em093 bank 0 lacks em023's
  138 139, bank 2 lacks 61 64-68 70-74, shared slots have equal frames. em093 bank 4 = 2 animations, slots 2 and 3 (0x402, 0x403);
  GU has no bank 4 but its handler f861b0 still asks for 0x402 / 0x403 (= 4U 0x765810, 7/48-51 62-65).

## AI table
em023_cmd has 23 groups (24, 83, 3, 0, 1, 2, 1, 0, 2, 1, 3, 0, 1, 1, 1, 0, 1, 0, 4, 0, 1, 1, 0), op-0x46 cases: 23 x26, 93 x3, 120 x3. Natives
for em 93: 104, closure with chains 124. Only for 93: 7/54 7/60 7/61. Only for 23: 2/68-71, 7/22 7/27 7/41 7/42. em120_cmd has the
same natives as case 93.

## Handlers, 4U vs GU (pairing by emulating both dispatchers under unicorn: tn_closure.py, tn_pairs.py)
Every native but those below reaches a GU handler with the same parameters as 4U's (0x7625e0 <-> f8322c ...). GU kept 27 of the 4U
`em == 23` tests as `variant == 0` (this+0xb5f5). Missing in GU (dispatcher ends them): 1/23 1/26 1/27 (4U 0x761c1c r1 3 4 5), 1/24 (0x762300
r1 1), 1/25 (0x762490 r1 1). To read: 16/1..4 and 8/0 (no class handler either side).
Where GU's handler has fewer tests than 4U's (to read side by side): 7/3 7/60 7/61 (shells, below), 7/0, 7/20, 7/24, 7/25, 2/30-33.

## Shells: the water scales
4U uShell015 (DTI 0x10bba1c, 760 B, vtable 0xe6d91c: slot 22 0xc680c8, tail 0xc68174, slot 23 0xc68cf0) = the scale shells. 4U keeps four of
them alive from spawn (slot 39, 0x761900 loop, poster 0x6620a4, handles at work +4..+0x10) and arms a free one through 0x7612e8(this, kind, count,
offset, [sp] param). 21 kinds (jump table 0xc68290). Em tests in the class: `+0x2da` = 2 for 93 / 120, else 0 (0xc681a8); blast uShell003 subtype on
detonation 64 (em 23) / 157 (em 93) / 199 (em 120) (0xc69600); 3 % item drop on detonation, not for em 23 (0xc698d8), a shiny drop; rank >= 5 and
em 23: +0x2ac = 2.
Najarala's handlers post kinds 19 / 20 where Tidal's post 9 / 10 with the handler's param (7/3 7/60 7/61: 0x7638a0 -> 0x7612e8) and 0 where Tidal's
post 9 (7/25: 0x765300).
GU: shell ids 0x125 uShellEm068_sp_01 (DTI 0x1894268, family em068_00_shell01, 3 kinds) and 0x126 uShellEm068_sp_36 (DTI 0x1894288, family
em068_00_shell36, 11 kinds, has its own bodydata). GU's f7d634(this, case, count) requests new shells: cases 0 / 1 / 2 = kinds (0, 1) (2, 3) (4, 5), 3 / 4 / 5 =
kinds 8 / 9 / 10; no variant test, so GU's variant 1 would fire Najarala's scales. So the water scales need work.

Built (tools/build_em068_01_arc.py, module/em068_01.c): sp_36 = the generic EmBase36 (slot 9 0x41a5fc, detonation 0x41af34 posting 0x125 kind 2 at 0x41b100), its kinds are
data: the def XFS is a ShellInfoList of N objects, each with ef / snd / hit / sh files. So her launches are 10 more kinds (21 instead of 11), nothing in code but the requests:

| Port kind | 4U launch | Action |
|---|---|---|
| 0, 1 (GU's) | (9, 0), (10, 0) at the default offset | 7/45, 7/47 (start hook) |
| 2, 3 (GU's) | 4U 11, 12 | 7/53, 7/55 (start hook) |
| 9, 10 (GU's kinds, data changed) | (9, 0), (10, 0) at OFF1 / OFF2 | 7/3 (GU's f7d634 cases 4, 5: no code) |
| 11, 12 | (9, 2), (10, 2) | 7/60 (fire hook) |
| 13, 14 | (9, 3), (10, 3) | 7/61 (fire hook) |
| 15, 16 | 4U 13, 14 | 7/57 (start hook) |
| 17, 18 | 4U 15, 16 | 7/59 (start hook) |
| 19, 20 | (9, 0), (10, 0) at OFF3 | 7/25 (fire hook) |

Hit data: scale hits = 4U attack record 5 (Tidal; Najarala 0). 4U's rage record 6 is not ported: GU's family has no rage variant either (a deviation). Blast on detonation = 4U uShell003
record 157 in family shell01 entry 2 (flags 0x11, volume r350). Effects: 4U table 0x102a938, {group, element} by state +0x2f4, 8 per species: Najarala 0 flight em023_000, 2 planted em023_001, 4 rattle em023_014, 6 blast em023_002, 7 gone em023_004; Tidal 0 em093_030, 2 em093_031, 7 em093_004, 4 and 6 none. By a PEL list 2 repoint of
GU's paths (000 / 001 / 004; 012 and 002 on em093_004, they cannot come up for her). Masks: 1 = plain, 2 only with W+0x53a or the Apex bit (0xc68b90, +0x2f0 from 0x76145c; inferred: W+0x53a = frenzy), so GU's second flight post is off through her ef files (id -1). 7/24's blasts: GU's post with the variant byte at 0 between two mid hooks
(Tigerstripe's way). Slots: GU's handles at work +4..+0x10, same four as 4U's.
How a scale of hers ends: one hit, the jet's or a hunter's (4U +0x2ac = 1, 2 only for em 23 at G rank; GU's rank table is Najarala's, hers 1), or after 7200 frames. She has no rattle blast: all seven 0x769f80(this, 1, ..) signals are behind em == 23 in 4U and variant 0 in GU (list in em068_01_jet.c), and the scale detonates only on that signal, so blast 157 is for a Najarala beside her.
Scale model em093_tuning: GU's material of em068_00_001 with her texture. That is Capcom's conversion of its sibling em023_tuning (same material, 24 vertices); efx_solid with white vertices drew a flat white block (vertex RGB 127 = 1.0). Her other solid effect meshes (qe000_001) use efx_solid at RGB 127.
The kinds' files lie before the def in the arc: the def finds only what is loaded by then (kinds placed after it had no effect, hit data or offset).

## The water jet (module/em068_01_jet.c has the 4U and GU details)
7/48-51 and 7/62-65 play her own motions 0x402 / 0x403 on GU's f861b0, the twin of 4U's 0x765810: every turn and frame
test is there, but GU cut the shot at frame 105 (4U 0x661f6c -> uShell012 subtypes 52 / 53) and the choice of a target
among her scales (0x76c1bc), because GU's Najarala has neither. A check that compares only attack indexes and species
tests passes this handler, which has neither (lesson in notes/porting-guide.md).
- 4U: a water jet from joint 13 at 37.5 per frame (46.9 enraged), life 300, power 35. Aimed at one of her scales if one
  is out, not claimed, in front (+-60 degrees) and over 1100 away, else at the hunter. Each time its attack connects it
  plays its impact and takes a new leg: subtype 53's first leg goes on to a second scale, then the hunter of the post,
  else 1000 straight on.
- Port: an own class on uShellEnemy (Stygian's framework), family shell01 entry / group 3 = 4U record 36 / volume 16,
  effects em093_019 (flight) and em093_020 (impact) as PEL list 2 records 3300 / 3301, sounds 218 / 219 / 220 with 4U's
  ids. Posted from the slot 125 hook before GU's handler runs; GU's handler then does the rest of the action as before.
- The hit byte: 0 = it connected with a scale, 2 = with a hunter (4U turns only on 0). The attack connects with a
  scale's body in GU as in 4U, and GU's scale counts the hit itself (+0x151e). A distance test to the target scale on
  top made every bounce come twice: not used. The slot's frame writes 255 first (GU 0x16919c = 4U 0xb6ff88), the hit
  code sets it after that, and 4U's jet never clears it itself, so a connect is seen once (inferred).
- Water: record 36 has +0x0c = 0x11, water as GU's Plesioth and Royal Ludroth shells (Tigerstripe's beam). So its hit
  carries Waterblight (the status itself not verified in game). Her other water attack is blast 157 (0x11), which does
  not come up alone; 7/24's 156 / 158 and the scale's 5 have 0x01 in 4U.
- Hit group (0.2.11): 4U 0xc61820 gives each jet a new group, 0xbe9a0c(*0xfb6fb8) = a u16 counter at +0x2030 (wraps at
  60000); GU's twin 0x16b920 (+0x202c) is what GU's slot init 0x168e98 already stores at slot+0x34, kept by the arm for
  group 0xffff (0x4a2884). Armed with its area as the group (the area misread from that call), every jet of an area
  shared one group and passed through a hunter another one had hit (unreliable hitboxes, especially after bounces). The
  capsule itself is right: HTS group 3 = bone 255 type 1, (0, 0, -350)..(0, 0, 0) r80; GU's order 4 (uCoord +0x38 = 4
  from 0x8a76f8) gives local z = (cos x sin y, -sin x, cos x cos y) = the velocity's direction for her angles, the roll
  drops out (0x16f4cc).
- Not ported: the effect's z scale growing after a bounce (GU's effect object not read), the Palico as a target (the leg
  flies straight on instead), sound 219's stop at the end (a short sound repeated every 15 frames).
- When she takes it: only scripts g1 s74 and s78 start it. They switch on condition 19, her scales out within +-90
  degrees of her front, at most 3 (GU f8a964 = 4U 0x76ba20): 3: 7/49 or 7/51; 2: 7/49, 7/51 or 7/48 (40 / 40 / 20); 1:
  7/48; 0: 7/50 or 7/46 (50 / 50), 7/50 being the jet straight at the hunter and 7/46 a new launch (s78 the same with
  62-65, 7/48 for 1). s74 comes from g0's selectors (many rows, also as "launch, then s74") and from the launch scripts
  when all 4 slots are full (s49 s73 s75 s76: 60 %, at G rank; op 0x6a = quest rank class, 5 = G, 0x49938, all her
  quests). GU's conditions 16, 17, 19, 21 count as 4U's do, over its slots (4U tests 0xc69ccc, GU's slots are empty when
  no scale is out).
- Verified in game: she spits, the jet aims at scales and bounces.

## What GU dropped from 4U, ported in module/em068_01.c
Checked in the class: 71 species tests in 4U uEm023 (0x75db78..0x76d000: 45 for em 23 outside 0x768094, 26 in it, 7 Apex). GU keeps them as `variant` tests except:
- the scale launches above (slot 47 0x76ace4 cases, 0x7638a0, 0x7651ec);
- 7/24's posts (0x764e88);
- 7/20 at G rank plays at speed 1.5 (0x764790, slot 125 hook);
- her reactions wait 60 frames longer (0x768094 tables: 360 -> 420, 600 -> 660; 4 pairs at 0xfdb274..0xfdb684; GU's tables are copied at run time, hook 0xa134c; tables with op 0x3a keep theirs, 4U has one
  such table for both);
- 3 % shiny on every scale that ends, hit or timed out (uShell015 0xc698f0 at the end of its state 3; hook 0x41b1dc in GU's state 4; not at the blast 0x41b104, which she never reaches).
Apex tests left out, see Deviations. Kept in GU, read side by side: slot 40's 0.96 (4U 0x761bf4 = f7e008), 7/0's attack 43 (4U 0x7627b4 = f834f8), the chains of 0x764ad4 = f854f4 (r1 -> 7/23 28 34 36 45 47 53 55 57 59).
Slot 48 0x76a010 = slot 130 f8ab20: same 16 motions (529 530 531 541 587 787 823 829 830 833 834 842 845 849 850 853), same frames, same calls 0x910c6c = 0xc24d8(-1, 1 or 9): camera shakes (Monoblos' em007_01_mv_j.c names 0x910c6c). uEm023 has no attacks
tied to motions, unlike uEm101 (lesson "Attacks tied to motions"). Every attack index the 4U class passes to 0x933144 / 0x93334c / 0x914dfc also appears at GU's 0x7dc2c / 0x7df94 (scan of the whole class, conditional moves too; 1/23 1/26 1/27's index 10 stays GU's single use, see Handlers).

## Data, 4U vs GU
- attackdata em23 == em93. GU's differs only in byte 28 of each record and record 25 (bytes 26, 28): GU's file is hers.
- hitsize em23 == em93. GU's file = 4U's with the correct far ends (the 6 bytes of the far-end rule, notes/data.md row 28): hers, so no far-end bug here.
- bodydata / cambodydata em23 == em93. GU's: 37 / 26 records against 4U's 40, same bones and sizes with GU's own adjustments (head 120 against 110 and so on). GU's files are hers: the skeleton is identical (44 bones, largest bind
  position difference 0.0), so GU's shapes fit her model as they fit Najarala's. "Hitboxes fit" rests on that (inferred).
- dtbase equal (GU retuned 11 bytes: kept). dttune: GU em068_00's + the 103 bytes 4U's em093 differs from em023 in (GU retuned 19 other bytes, no overlap, asserted). Base HP 4850 (Najarala 4350).
- Shiny counter: dtbase block +0x94 byte 0, GU's Najarala's (hers = the same file).

## Materials
XfB_0__m00_eye unlit, XfB__E0__m00_body solid_sphere, XfBA1__m02_Virs add (group 50: hidden, the frenzy veins), XfB_0__m01_alpha blend. Her MRL's 6 animations on body and alpha are the frenzy steps (hash -> name by brute force over the exe's
strings: Normal_to_VirusLv1, VirusLv1_to_Normal, Normal_to_VirusLv2, VirusLv2_to_Normal, VirusLv1_to_VirusLv2, VirusLv2_to_VirusLv1). GU has no frenzy, nothing starts them: she stays in the rest state (first frame of Normal_to_VirusLv1, 4U's look when not frenzied).
tools/mrl_anim.py `material_anims(d, tail)`: em093's MRL ends 4 B before its last key (frame 15, as every other key).

## Motions, effects, sound
- Banks 0 / 2 / 3 / 4 from em093 (bank 4 = 0x402, 0x403, manifest field 8). Slots she lacks are filled with GU's where
  they lie inside her table (bank 2: 61 64-68 70-74). Bank 0 slots 138, 139 lie past her table of 132 and stay out
  (asked only by 2/68-71, 4U 0x75ef64 / 0x75f97c with r2 = 1 = GU f80294 / f809e4, Najarala's natives, not in her
  closure).
- Tracks (since 0.2.2): GU's for all 170 shared slots (build_em068_01_arc.py motion_bank, tools/lmt.py with_tracks).
  Every shared slot of hers is 4U em023's track for track, only bank 4 is her own (md5 of the tracks). GU em068_00 has
  the same animations (equal frames, loop, end vectors, track keys; the skeletons have the same joints, parents and bind
  offsets, only the table order differs, skeleton_check) stored far finer: data 1406800 / 1483521 / 1133650 B against
  710504 / 725980 / 519332 B, rotation mostly 11 and 9 bits against 7, bone 0 position 16 bits against 8. Her 4U event
  blocks stay (sound and effect timing; her PSLs are built from them). Rule: where GU already has the animation, GU's is
  used.
- Roar = motion 0x32; 4U's radial blur has no helper in GU, so GU's air effect (PEL c slots, id 60), as with Monoblos and
  Black Gravios (decision).
- GU's common effects (rule for every animation that is the same in GU): tools/build_em068_01_arc.py gu_common_effects:
  in 39 motions GU's common effects (PEL c, cm*: air, dust, spray) go into her entry and replace her 4U common ones there
  (qe*, 4U's dust); her em093_* effects stay, GU's Najarala-only em068_* / em077_* do not come; a motion where GU has no
  common effect keeps hers.
- Effects: 14 EFLs + MEF em093_0 / _1 converted (tools/efl4u2gu.py), area colour = median of the 4U Frozen Seaway soil.
  Log note "MEF id 1100 ... not in the MEF": 6 of her PSLs name an id her own MEF does not have, so 4U plays nothing there
  either. MEF ids 1027, 1028, 1030 = group 120 (Apex EFLs, not in em093's arc). Sound: 61 waves, bank + request from
  em093, 20 + 17 common requests from GU's em068_00.

## Snow (module/em068_01_fx.c)
The 4U effect: em093_003 (= em023_003), 2 billboard elements of cm000, on 18 MEF records + 2018, with events in nearly
every move (joints 10, 145, 4, 5, 6, 8, 13 ...). Converted as is, it differed from 4U in four ways:
1. Colour. ffa5a5a5 x the stage's soil (211, 226, 233) x 4U's Intensity 1 = RGB scale 2 (unit +0x18 bits 12-15; the 3DS
   combiner, tools/efl4u2gu.py UNIT_INTENSITY) = white in 4U. GU has no such field and the converter clears it (grey
   (136, 146, 150) on a white stage). Spec `intensity` (opt-in, efl4u2gu.intensity_bake): every particle unit of her
   set takes 2^n in its colour words and curve keys, clamped; alpha stays. Texture cm000 averages RGB 212 where it is
   visible, so the clamp on the colour instead of on colour x texture costs little. Model units keep their colours:
   Intensity on them is not proven.
2. Height. 0x391b50 copies the MEF flags; 0x227 has the ground flag: 0xc4838c.. takes x, z from the joint + the offset
   turned by her angles and y from her ground W+0x624 every frame (0xc49a84; on water, lava, poison kinds another height
   W+0x618, not ported). GU has no such tail and efl4u2gu's PEL_TAIL places the effect at the joint: inside her body. Her
   28 ground-flag joint records are world records (mode 3, pel_ground_records), and a hook on the PSL post (0x700d4)
   gives the point: joint x, z + offset turned by her yaw, y = rec+0x5b4. Deviation: the point does not ride the joint
   during the effect's short life. k_ground in the module is asserted against her MEF files at build.
3. Ground set. Elements 0x22 (kinds 0, 4), 0x54 (kinds 1, 3, 5); GU's default draws both at once. The hook names the
   set: Stygian's ray under her (0x183ad0, mask 64), 4U's bit rule on GU's word (inferred), req+0x14 bit 19 / req+0x6c.
   Her map has no lava, so a word read as lava counts as kind 0 (a guard; GU's word is not proven to mean what 4U's
   means, `tnport: ground word` logs it).
4. Scale and end. MEF bit 5 multiplies her size in (4U 0xc47f98); a world post has no attach model to bring it: req+0x14
   bit 30, req+0x40 (GU 0x31c858) with speedFactor (inferred: 4U's this+0x60). Slot mode 1 = the effect ends with its
   event range (0x391f00.., 0x390b40): end mode 1 on the 24 such records (Dalamadur's pel_slot_end has the code reading).
   GU's own list 1 has no mode-3 record, list 2 has 64, 22 of them with end mode 1; the code does not tell lists apart.
- hide_grey_models is off for her: the chunks that came out white on Dalamadur and Stygian (their stage is brown) are
  snow on hers, 4U draws them, and SOLID_FILL removed the 2x.

GU's snow (since 0.2.3):
- Survey: GU's quests on stage 14 have em 67 (19 quests), 3, 83, 42, 61, 66, 34, 43, 32, 57, 24, 86. All step and slide
  with the common cm202_001 / 002 / 020 / 021 (PEL c and u, for example em 43: cm202_001 on 83 motion posts). The
  monsters' own em0NN files on that stage are their own looks (ice breath and so on), not ground dust.
- These files hold one set of elements per ground: 0x22 and 0x2 plain, 0x54 water, 0x4, 0x8 lava, 0x80 dark, 0x100 white:
  a soft cloud cm101_000 (78ffffff), snow clods cm202_022_g (ff8e8e8e, twice), cm100_008 (ffffffff) and a ground smear
  cm090_011 (ffffffff) in cm202_001 / 002. Capcom bakes 0x100 into 71 cm202 records of em 38, 42, 61, 66, 67, 83, 86, all
  monsters of snow (inferred meaning of 0x100, from those and from its colours), Zamtrios' steps on joints 80, 90 among
  them. 2408 other records have -1.
- cm202_002 is in her arc from GU em068_00 and has the same element words as cm202_001, the steps' file. Her 18 ground
  records of em093_003 and the 4U qe006 family records (2000 2002 2006 2011 2013 2014 2016 2017; 4U's common dust, which
  posted with set 3 by 4U's soil rule on ground word 0 and drew a yellow-orange cloud) play it: GU's own record 3 of
  em068_00c (its stage tint included) as a world record with mask 0x100000, GU's usual one, 4U's scales and her points;
  26 records in all (is_snow_record, set 0x100: k_ground's snow column). 4U's em093_003 stays on the 2 records without
  the ground flag; em093_007 (2008 / 2009) stays 4U's. pel_ground_records; a deviation, by design decision. The 4U EFL
  stays in the arc.
- A record finds what the arc has loaded (inferred for a PEL): cm202_002 and the 25 files it names come before her PEL u
  (snow_first), asserted to be found there.
- The set: her ground word on this stage logs as 0 (only that value, area 2), so the attribute does not tell snow. Both
  her quests are on map 14, so em068_01_fx.c gu_set names the snow set. GU's common effects she posts (kind 3, hook
  0x70068) take the same set: all their files have a 0x100 set or elements for every ground (tn_gu24). How GU picks a
  set for its own -1 records was not found: no request override on the PSL path, and the element test 0x9be8c4 takes the
  effect's flags as they are. A word with water or the like keeps 4U's rule, which fits GU's sets. module/em068_01_fx.c
  still holds QUEST_ARENA 11497 (a dead branch since the Arena quest was removed; removable).
- Verified in game: the ice / snow effects on the ground look right.

## Motion blends at the discovery and the spit
- Discovery: 2/45 is a cross-fade of two layers. Motions 0x10..0x14 hold her body turned by 90 degrees each (joint 6 at
  90-degree steps, forward kinematics from the tracks); layer 1's weight is the body angle / 90 (this+0x638,
  0xf81454..). 0xf81abc starts another pair when that angle crosses a quadrant, with blend 0.0 (0xf81b34, 0xf81c0c,
  through 0xb0230). Her first step-3 frame does exactly that: step 0 took the pair of the remembered quadrant. Between
  turns this is invisible (weight near 0, same pose); on a pose from her slither (0x2b..0x2d, body stretched) it throws
  away the blend: a one-frame cut of joint 6 by 500..700 units one frame after the start (a small teleport).
- Port: hook 0xb0230: while the cut's blend runs, a pair switch takes what is left of it (`tnport: pair switch`). The
  engine saves the model's joints as a blend's start at each motion start (0x951504..0x951734), so the second start goes
  on from where she is. Hook 0xb0170: from 0x2b..0x2d into 0xb..0x18 the blend is 60 frames (BLEND_STOP; `tnport: long
  blend`); 4U has 8 (GU f81128.. = 4U 0x7601d4.., 0xb0170 = 0x93947c, s0 = 8.0). Deviation, cosmetic.
- GU's handlers of 2/45, 2/46, 1/0 match 4U's (f80fd0 = 0x75fe54, f81c10 = 0x760798, f7e820 = 0x761c1c; speed 1.2 /
  1.8; blends 0xb0170 = 0x93947c); nothing writes her position in that path, root track static in both games, end
  vectors zero. Ruled out: the coarse 4U tracks (GU's finer tracks did not change it). GU's motion start has a one-shot
  "no blend" bit (this+0x1408 bit 0x800, 0xafe1c); its setter was not found.
- Spit 7/48-51 62-65 (GU f861b0 = 4U 0x765810): at frame 134 of 0x402 both games start 0x403 with blend 0 and frame 0
  (GU f86708: s0 = s1 = 0.0; 4U 0x765e80: s0 = s1 = s19 = 0.0, frame test 134.0 at 0x765fe4). Her bank 4 is 4U's own,
  so 4U shows the same step (inferred). Hook em068_01_spit403 at 0xf8672c (r0 = this, before its `movw r1, #0x403; bl
  0xaff40`) gives 0x403 a blend of 8 frames when it follows 0x402 (`tnport: spit 402 -> 403`). Deviation, cosmetic.
- Layer drop after 2/45 (inferred; GU's own Najarala runs the same code): 0xafda4's tail sets layer 1's weight this+0x638
  to 0.0 at once (0xafeb4 = 0x726dc) and 0x53a164 gives layer 1 motion 0xffff with blend 0. After 2/45 that layer holds
  the turned pose. Only logged (`tnport: layer weight N% dropped at once`): a fade would keep layer 1 on a motion GU has
  just cleared, which cannot be tested here.
- Verified in game: no jump any more. `tnport: jump` logs her position, yaw and joint 6 for sudden steps.
- Her turns 2/45 + 2/46 before most attacks are 4U's own: speed 1.2 in 2/45 (4U 0x75fea8, GU f80ffc) and 1.8 in 2/46
  for her, 1.5 for Najarala (4U 0x7607ac); 0x10 -> 0x11 in 2/45 keeps the frame, so no motion is cut short.

## Routes
GU em068_00's area files + map 14 (Frozen Seaway, no GU Najarala map; record shapes from GU em067_00): her 4U data of stage 4: areas 2, 3, 6, 7; hops {2: 3 7, 3: 2 6, 6: 3 7, 7: 2 6}; sleep 6, eat 7 (slot 66); spawn area 2; stay timers and routing from
g0 s9 as 4U's. The Arena needs none of it: GU's own. g0 s18's stage case 4 -> GU 14 (AI table).

What GU's engine does with them (tools/routes_em068_01.py has the addresses):
- area_link kind 4 is the way to the sleep area (reason 1, 0xb870c): GU Zamtrios' leads to his area 7 (the record shape's source), so his would never start her move to 6. Hers now: 2 -> 7 -> 6, 3 -> 6, 7 -> 6.
- area_eat needs map 14: without it the only reader 0xb7e90 gives chance 0 (no eating). GU Najarala's own eating row now (20 % when tired, rec+0x505 state 2 / 3, else 10 % at stamina up to 100).
- 4U's step 2 -> 3 does not exist on GU's stage (a deviation): she dives (types 4 / 3) and surfaces at the next area's flags-0x20 point whichever area she left, but travels to the current area's exit point of that step, and area 2 has none (exits to 1 and 7 only; area 3 has one to 2, for all groups, variant 0). Without the point nothing is written and she would travel toward the last exit she knew. So area 2 only leaves to 7, her 30 % for 3 included, and the weakened way from 2 runs through 7, not 3. 3 -> 2 stays, as all her other steps. **Since 0.2.18 (2026-12-06, the user's wish, core 4.2.0):** the step is hers again: her data file's AR4U entries give it 4U's own points (route 0 of area 2 = own point 6 (-1306, 0, 450), entry own point 0 of area 3 = its center (0, 331, 0), both states, C: emd words 18 / 19), module/area4u.c walks her there and surfaces her there. Area 2 now leaves to 3 (30 %) and 7 (70 %) as in 4U; the weakened way from 2 to 6 runs 2 -> 3 -> 6 (3 and 7 are both two steps from 6; the lower area is taken, S).
- area_patrol stays GU's (nothing on her maps, as GU's Zinogre on map 14). Sleep in 6 and eating in 7 are places GU's own monsters use on this map (em003 / em066 sleep in 6; most eat in 7).

## Items, carves, breaks, shiny
Items: 4U 1366 T.Najarala Piel, 1367 Cortex, 1368 Splasher -> 3048..3050. Others by same English name (Flood Sac, Heart-stopping Beak, Large Wyvern Tear, Lrg Wyvern Gem, Monster Slogbone: asserted). She is G rank only in 4U: hagi s4 = body + shiny, s0..s3 GU's filler.
Breaks BUI4: 4U groups 0 / 2 / 3 / 4 / 5 -> GU Najarala's conds 10 / 20 / 30 / 40 / 50. Group 1 (frenzy crystals) has no GU part.
Shiny triggers: the mechanic is monsters/monoblos/notes/plan.md "Shiny drops". In uEm023 one direct call, 100 % at 0x76b340 (GU f7d5fc); uShell015's 3 % (ported); no op 24 in its reaction tables (scan of both games' tables). GU adds a second one for both variants (f8ca28, 60 %, a GU action): it stays (the rule for hosted monsters). Logged as "item drop call".

## Gear
Armor Najarala Z (4U), Blademaster + Gunner, models 432 / 433, template GU Najarala X (867, 868): defense 88 -> 115, 47 -> 68, the template's level rows. tools/gear_em068_01.py lists tree and item substitutions (PunishDraw -> Punish Draw, Rhenoplos Bone -> Large Herbivore Bone).
Weapons: 7 lines, 17 records (tools/gear_weapons_em068_01.py): SnS Lepis Prism line, Lance Jingana line, HBG Azure Blast line, LS Hyddra line, SA Cryoseism line, HH Naja Warning line, IG Medusa line (kinsect Mauldrone: tools/weapons4u.py insect_4u). Values = 4U's. Recipes: 4U's, items GU lacks =
substitutes (list in the tool, a guess, for review). No sound arcs: each 4U arc's set is one GU ships.

## Name, icon, Notes
monsterName's first-list dummies are all taken and the Notes detail page reads the name entry as a byte (0x5b2298), so a TXTA-appended 268 fails: hers = 'dummy7' of the second list, entry 227 (when she was ported 221..226 were free; since Nerscylla 226 and Monoblos 221: 222..225; tools/alloc.py NAME_DUMMY). Icon cell 206 (4U icon 102). Notes entry 130 after entry 68 (Najarala),
threat 6, no save bit (module/notes.c), count 131 (odd: NOTES_PAIR_BOUND handles it).

## Quests (tools/build_em068_01_quest.py has the rules)
| ID | 4U | Placement | Template | Rows HP / attack / other (values) | Size | Subquest |
|---|---|---|---|---|---|---|
| 11368 | m10822 | hub G3 | q11330, base q11339's Najarala | 102 / 108 / 96 (3.6 / 7.9) | 100 | wound head |
| 11453 | m11022 | hub G4 | q11433 | 116 / 109 / 97 (4.3 / 8.2), r as above | 130 | wound tail |

- r of m11022 (inferred): 4U's rows over the median of 4U's 4 plain single hub hunts at star 10; the 10 Apex hunts of
  that star sit at 2.29-2.35 / 7.6-8.2. Hub boxes = the template's (4 Maps: all 548 GU hub quests hold 0 or 4).
- Only her 4U quests, at 4U's places: both are guild quests, so hub only. Removed: the village copies 1060 / 1061 and
  m11016 as hub Arena quest 11497 (q11480, GU's version of that quest; Arena quests are out of scope).
- 11453 becomes Apex Tidal while the apex package is installed (monsters/apex/notes/plan.md).
- Not ported: m22002 "Grudge Match: Tidal Najarala" (Arena, quest type 1, stats 26 / 72 / 133, fee 0): preset gear and
  time ranks live in exe tables keyed by quest number (Stygian's notes/quests.md 1), as Stygian's m21003 and Black
  Gravios' m21006.

## Limits this port reached (notes/porting-guide.md)
- Sharpness: mKireType is a byte. GU 164 + the earlier ports 88 + her 4 = 256: full. Her other 5 4U entries take the
  nearest GU row (KIRE_NEAR, weapons4u logs them) as the fallback; her 7 weapons on them read their own 4U row through the
  core (KIRX, notes/gear-weapons.md section 6). The next port: `kire_reuse`, `kire_near` and KIRX.
- Armor "listed" bits: 576 records per part, head full with her 1 record (record 575). The next monster with armor
  needs an answer first.
- monsterName: entries 222..225 left (Monoblos took 221, Shrouded Nerscylla 226).

## Deviations
1. Apex state (em 120, 4U W+0x7e80 bit 32, spawn byte 9) not ported here: m11022 runs as the normal Tidal, with the stat
   step above (the apex package upgrades it). GU's variant 3 code stays unused. Her Apex quests keep 4U's size 130.
2. Rage scale hit record 6 not ported (GU's family has no such variant).
3. Rattle and blast effects -> em093_004 where GU posts one and 4U none; they cannot come up for her alone.
4. Sharpness: none left (KIRX). With a core without that hook, 5 rows take the nearest GU row (differences 10..40 of
   450, at the bars' end).
5. Recipe substitutes (tools).
6. Frenzy materials and group 50 stay off (GU has no frenzy).
7. Roar: GU's air effect instead of 4U's radial blur.
8. m22002 not ported. 4U's Hub G1 / G3 become GU's G3 / G4, with GU's money.
9. Event quests: no 4U DLC extdata was read (tools/extdata4u.py); any event quest of hers is unread.
10. Her 4U step from area 2 to 3 is not taken: GU's stage has no exit point for it ("Routes").
11. GU's common effects replace 4U's dust and roar effects where the animation is GU's.
12. Water jet: no z growth of its effect after a bounce, no Palico target.
13. Open, not changed: GU's scale class arms a small hit on landing for every kind (0x41b6f0); 4U's kinds 9..18 have
    none (0xc69030). Power 0, a status hit of 20 frames.
14. Open, not read to the end: 4U 0x769a40.. keeps a list at work+120+48i with 0xc07bb8 kind 10 + 0x684b00, and
    0xc08628 at 0x76aca4 (ground marks, inferred: cosmetic; GU's twin not searched); 0xc0819c at 0x76c9b0; the sound
    calls 0x390f9c / 0x2fd110 / 0x2fff1c at 0x761d50.. and 0x76254c...
15. Motions: GU's tracks instead of 4U's for the 170 shared slots, her event blocks stay. Same animation, finer form.
16. Snow: GU's cm202_002 snow set instead of 4U's em093_003 and qe006 on her ground records; placed once at the post
    instead of riding the joint; 4U's water height not ported; a ground word read as lava counts as normal ground.
17. A blend of 60 frames instead of 8 when her slither is cut short by 2/45.
18. Her spit's switch 0x402 -> 0x403 blends 8 frames instead of cutting (both games cut).

## Read-through (no fault found)
- Hitzones: dttune tables at +0x8e (normal) and +0xde (tired, rec+0x505 in {2, 3}: 4U 0x92e998 = GU 0x816d0 at slot 48 /
  130) are 4U em093's byte for byte, rows 0..6; row 7 is GU's and no volume uses it. GU's Najarala rows are 4U em023's,
  so GU retuned none. Body volumes are GU's file; (part, zone) pairs equal 4U em093's (11 pairs). Cut / impact / shot by
  zone: 0 head 20 / 24 / 16, 1 inner neck 27 / 25 / 23, 2 body 25 / 20 / 18, 3 neck, mid body and tail tip 45 / 40 / 40,
  4 tail 30 / 25 / 20, 5 front legs 55 / 50 / 60, 6 hind legs 23 / 25 / 50 (front and hind by the bones' bind
  positions).
- Breaks: part table at +0x3c is 4U's (stagger values 80, 180, 250, 350 then 1050, 200, 200, 160, 160). slot 132 f89afc
  has no variant test; dtbparts' values head 2, parts 2 3 7 6 one equal 4U's emd part rows (the same for em 23 and 93);
  her model has all the groups of the states (3 / 102, 5 / 103, 7 / 101, 12 / 104, 14 / 105). The tail only breaks: one
  model in GU and no tail carve in 4U (state 10, no severed object). Rewards: BUI4 groups 0 2 3 4 5 on conds 10..50.
  `tnport: part` logs breaks.
- Area moves: a log shows 2 -> 7 at 75 % HP by dive (6/2 6/3 6/2 6/3 6/1). Scripts s83..s90 are GU's, each action has a
  handler. Which timer asks for a move in combat was not read to the end (0xb83ec: +0x7404 .. +0x7410).
- Eating: area 7; 1/10 plays motion 0x3a three times, then 1/11; motions present. Sleep: area 6; 1/12 plays 0x33, 0x38;
  motions present. Not seen in a log yet.

## Checks and logs
tools/alloc.py, check_repo --all, ci_compile, test_save, py_compile, build.py --list. Played in game through 0.2.7;
0.2.8 .. 0.2.10 change only her quest list, sharpness and a dead test. Logs "tnport:" show each action and motion with HP
and rage, "tnport: scale" (kind, state, hits, effect handle, place, then each state change), "tnport: scale kinds",
"tnport: spit aims at scale", "tnport: jet" (post, legs, impacts, end), "tnport: reaction table", "tnport: part",
"tnport: ground word", "tnport: ground post", "tnport: common post", "tnport: long blend", "tnport: jump", "item drop
call". Yuzu / Eden and the PC recomp were not run; the code keeps the core's rules (no fixed ranges, no exotic
instructions, all GU addresses through MAIN / FN).

## Versions
| version | change |
|---|---|
| 0.1.0 | first build |
| 0.1.1 | on the 512 KB data pool; routes corrected (area_link kind 4, area_eat map 14, step 2 -> 3) |
| 0.2.0 | the water jet; GU's common effects; scale and action log lines |
| 0.2.1 | scale kinds before the def, scale vertex colour, second flight post off, "gone" effect em093_004, one hit at G, single bounce, shiny hook in state 4 |
| 0.2.2 | GU's tracks; 4U snow (intensity, ground placement, set, scale / end); `tnport: jump` |
| 0.2.3 | GU's snow cm202_002; longer blend at the discovery |
| 0.2.4 | one Map at the start of the village quests (since removed) |
| 0.2.5 | pair-switch hook 0xb0230 |
| 0.2.6 | 60-frame discovery blend, 8-frame spit switch, layer-drop log |
| 0.2.7 | qe006 family on GU's snow |
| 0.2.8 | village copies removed |
| 0.2.9 | Arena quest 11497 removed |
| 0.2.10 | KIRX sharpness; dead Arena test removed from gu_set |
| 0.2.11 | jet hit group per jet |
