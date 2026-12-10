# Emerald Congalala (4U em 18) -> GU uEm021_00 variant 1 (ID 0x115): the 4U em-18 sites and their GU twins

Read only, 2026-12-05 (subagent, about 80 min). 4U = MH4U v1.1 (`tools/dis4u.py`), GU = MHGU 1.4 main.asm
(`tools/gulib/asm.py`; GU class uEm021_00 ctor 0xdd18d0, code dd18d0..ddcd84). Marks: C = read in code / data,
S = strong, G = guess. "W" = 4U work [this+0xe28]; "work" = the class work 4U [this+0x8d88] = GU [this+0xcac0]
(same fields +0x01, +0x14, +0x19, +0x1a; C by the twin pairs below). GU's action step byte = [this+0x1428]+0x1a1,
4U's = W+0x144. GU shell request = 0x48c4f0 (family 161 = Congalala's shells), 4U uShell001 = 0x661bec(mgr, this,
param, kind), 4U gas = 0x662664 via 0x72d7f4(this, kind, flag, s0).

Method: 4U functions paired with GU ones by motion numbers / call shape / constants (the porting guide's rule), the
dispatchers by their jump tables (4U category 7 = 0x72b1a0, category 1 = 0x72a794, category 10 = 0x72b664; GU's
category switch ddb1e0: cat 1 dd3930, cat 7 dd95b0, cat 10 dd9b68). Scratch scripts (not in the repo) in the session
scratchpad: gud.py (GU listing), gufind.py (regex over a GU range), gutab.py (GU jump-table decode), w4u.py (words),
ai.py (4U em017_cmd vs GU em021_00_cmdtbl).

## Summary of what GU dropped for variant 1
- the 3-ball dung fan (kinds 31 / 32 next to the middle ball), in both throw actions;
- the extra frame-33 throw in 7/0 and 7/1;
- the death gas (slot 168 exits for every variant != 0);
- every "work+1 == 4" remap of 0x72c0e8 (1/58, 7/62..65, 1/91) and GU has no case at all for 7/19, 7/20, 7/21,
  7/22, 7/23, 7/62..65 (missing-action thunk 0xca10c) nor 1/90, 1/91;
- the gas kinds 4 / 5 / 6 (Emerald's) and 2 (any species, 4U 7/23) of 0x72d7f4;
- every em-18 arm of the AI table (GU: `a6`) and the em-18-only scripts g0 s4, g0 s17, g1 s18, g1 s19 (GU: `a6 ff`).
GU kept: the category-10 death record for variant 1 (dda198), the remapper itself, the dd7a78 mode-1 bytes.

## Site 1: 4U 0x728228 in 0x7281a0 (actions 7/0, 7/1, 7/69)
| | |
|---|---|
| 4U site | 0x7281a0(this, r1 = mode, r2 = flag): motions 0x201 -> 0x202 (category 7 table 0x72b1a0: 7/0 = (0, 0), 7/1 = (1, 0), 7/69 = (0, 1)). Step 2: frame 20 hit 0x933144(1, 3 or 19, 8); then `em == 18 && flag == 0` -> 0x728328: if work+0x19 == 1 and frame 33 (0x941dbc(33.0)) -> 0x72a314(this, 2) = a dung throw in mode 2 (site 2: 3 balls); then frame 30 hit 0x933144(0, 5/4, 16) + 0x910c6c(-1, 4/5). |
| em 18 does | in 7/0 and 7/1 only (flag 0), when work+0x19 == 1, a 3-ball dung fan at frame 33 of step 2: elevation 30 deg (0x1555), sides +-30 deg (mode 2 of 0x72a314). Congalala: nothing there. C |
| work+0x19 | a class state written by 0x72c058 / 0x728178 / 0x72c4a0 (0, 1, 2); 1 also speeds the 0x20c throw up (0x728e24). Meaning (mushroom / anger state?) G |
| GU twin | dd7890 (C: motions 0x201 / 0x202, the same frame-20 / frame-30 hits 0x7dc2c(1, 3/19, 8), (0, 5/4, 16), 0xc24d8(-1, 5/4)); GU callers dd95b0: 7/1 = (1, 0), 7/69 = (0, 1), 7/0 via dd977c. GU has no frame-33 block: it goes from the frame-20 block straight to the frame-30 test at dd79e4. |
| hook | at dd79e4 (start of the frame-30 test; r4 = this, r5 = mode, r6 = flag, r7 = this; step byte known = 2 on this path): for variant 1, flag 0, [[this+0xcac0]+0x19] == 1 and 0xb0a30(this, 33.0) == 1 -> post the mode-2 fan (site 2), then replay `vmov.f32 s0, #30; mov r0, r4`. |

## Site 2: 4U 0x72a550 in 0x72a314 (the dung ball post)
| | |
|---|---|
| 4U site | 0x72a314(this, mode): builds a uShell001 post: elevation sp+34 = 0x2000 (mode 0, 45 deg), 0x93f (mode 1, 13 deg), 0x1555 (mode 2, 30 deg), aimed at the target (mode 3); spread s16 = 45 (modes 0 / 1), 30 (mode 2), 10 (mode 3); posts kind 55 with yaw 0, then `em == 18` -> kind 31 with yaw +s16 deg and kind 32 with yaw -s16 deg (0x661bec at 0x72a58c / 0x72a5bc; yaw = 0.5 + s16 x 65536 / 360). Callers: 0x728e24 (7/10 mode 0, 7/11 mode 1, 7/73 mode 3; 7/21 / 7/22 = the same handler entries 0x72b420 / 0x72b42c as 7/10 / 7/11) and site 1 (mode 2). |
| em 18 does | throws 3 balls in a fan instead of 1. Kinds 31 / 32 = copies of 55 (C, 4U tables): record 50, life 120, flight effect (29, 3, mask 1), wall (29, 7), ground (29, 4), init case 0xc4ca74, follow-ups the same; only the impact sound differs: 55 -> 202, 31 -> 203, 32 -> 204. C |
| GU twin | GU has no separate function: the post is inlined in dd8418 (twin of 4U 0x728e24, C: motion 524 = 0x20c, frame 64, work+0x19 speed choice 2.0 vs 4.0, hit 0x7dc2c(0, 20, 10)); it posts family 161 with kind = table 0x159798c[mode] = {0, 1, 15, 3} (default 15) at dd8538, no yaw spread (C). dd8418 is reached by 7/10 (0), 7/11 (1), 7/73 (3) (dd95b0 / dd9ae0). |
| hook | after the post, at dd853c (r4 = this, r6 = the kind = the mode's, r5 = the shell manager [GU global], request freed): for variant 1 post two more requests of the same kind with yaw +-45 / +-45 / +-30 / +-10 deg by mode. OPEN: which request field is the yaw (the request copies a 3-float vector to +0x10..+0x18 and another to +0x20..+0x28 from globals; Red Khezu's em003_01_shots.c / module/shellswap.c know the request layout), and whether GU's kinds 0 / 1 / 15 / 3 differ only in the elevation. Impact sounds 203 / 204: check GU's family-161 sound ids before copying 4U's. |

## Site 3: 4U 0x72be04 in 0x72bd6c (death gas; GU slot 168)
| | |
|---|---|
| 4U site | 0x72bd6c (vtable entry at 0xe665b8): in action 10/97 (0x94d788(this, 10, 97), the death) and 0x954e48, work+0x1a == 0: em 17 -> at motion end (0xb05df4) work+0x1a++ and gas 0x72d7f4(this, 3, 1, 1.0); em 18 -> only if the current motion (0x90f994) == 0x30f and its end: work+0x1a++, then gas kind 6 if work+0x01 == 4, else kind 3. |
| em 18 does | death gas only from motion 0x30f, and kind 6 instead of 3 when work+1 == 4. C |
| GU twin | dd2b44 (slot 168, C: 0x6ff44(this, 10, 97), 0x8172c, work+0x1a, motion end 0xb0a84, post family 161 kind 11 = 4U kind 3). GU: `ldrb [this+0xb5f5]; cmp #0; popne` at dd2b88..dd2b94: variant 1 gets NO death gas. |
| death action itself | GU category 10 dd9b68 keeps a variant-1 script for 10/97 (dda190: variant 1 -> record 0x17b7ba0 {0, 0x30e.., 0, 0x30f.., 2, 0x30e.., 0xfe}, variant 0 -> 0x17b79e0 {2, 0x30e.., 0xfe}); 4U's 10/97 script is 0xfd7604 for em 17 and 0xfd7614 for em 18 (disp4u.py 0x72b664, C). So GU plays an em-18 death with motion 0x30f for variant 1 (S that it is 4U's). |
| hook | replace the EXIT at dd2b88 (r4 = this, r5 = &[this+0xcac0]): for variant 1, require GU's current motion == 0x30f (GU twin of 4U 0x90f994: OPEN, look for the getter GU uses next to `movw r0, #0x30f` at ddaec8 / the class's motion reads) and 0xb0a84 == 1, work+0x1a++, post family 161 kind 11 or the GU kind of 4U gas kind 6 (OPEN, see "gas kinds"), MID_EXIT to dd2c5c. |

## Site 4: 4U 0x72c0e8, five compares (the action remapper)
4U 0x72c0e8(this, &category, &action) (vtable entry at 0xe66544) rewrites the chosen action. GU twin dd1f88 (C: same
structure, 0x92e998 -> GU 0x816d0, 0x90f9a0 -> GU 0x817a4, W+0x797e -> [this+0x1428]+0x5cb6, the 7/5 / 7/88 work+1
table 54 / 55 / 56 / 57 / 58 / 6 / 52 / 53 kept). GU dropped every em-18 line and the 7/19 / 7/20 remaps.
| 4U site | rule (C) | em 18 action (4U handler) | GU |
|---|---|---|---|
| 0x72c1d4 | 1/3 or 1/10, not 0x92e998 (-> 1/59), em 18, work+1 == 4 | 1/58 = 0x727418(2) (1/3, 1/10 = mode 1, 1/59 = mode 0) | GU 1/58 = dd3cf8, inlined, shares its end with 1/59 (S that it is mode 2; OPEN: compare with 4U 0x727418 mode 2). GU's remapper never asks for it for variant 1. |
| 0x72c214 | 1/90 when W+0x797e == 100 (else 1/14), em 18 | 1/91 (= 1/14's handler 0x72784c(3), disp4u C) | GU cat 1 (dd3930) has cases 0..71 only: 1/90, 1/91 -> missing-action thunk. GU's own g0 s10 / s13 / s14 no longer ask for 1/90 (removed for both species). Remap 1/91 -> 1/14 (dd3460(3, 0)) or keep 4U's ask out. |
| 0x72c2d8 | 7/4 or 7/23, not 0x92e998 (-> 7/61), em 18, work+1 == 4 | 7/4 -> 7/62 = 0x72855c(1, 0); 7/23 -> 7/63 = 0x72855c(1, 1) (7/4 = (0, 0), 7/23 = (0, 1), 7/61 = (2, 0)) | GU twin of 0x72855c = dd7a78 (C: motions 0x205 / 0x206, frame 110, +0xb5f8 = 6/7, 8/9 for mode 1, 2 for mode 2). GU's dispatcher reaches it only for 7/4 (0, 0) and 7/61 (2, 0); 7/23, 7/62, 7/63 -> thunk. And its frame-110 post is family 161 kind 10 (4U gas kind 1) only when r5 != 1 and mode != 2: mode 1 (Emerald) posts kind 10 instead of 4U's kind 4 (r5 0) / 5 (r5 1), r5 1 posts nothing instead of 4U's kind 2. |
| 0x72c3c8 | 7/19, not 0x92e998 (-> 7/18), em 18, work+1 == 4 | 7/64 = 0x728ae8(1, 2) (7/19 = (1, 1), 7/18 = (1, 0)) | GU: 7/18 = dd81e8(1, 0); 7/19, 7/64 -> thunk. dd81e8's handling of r2 = 1 / 2: OPEN. |
| 0x72c404 | 7/20, not 0x92e998 (-> 7/7), em 18, work+1 == 4 | 7/65 = 0x7287c4(2) (7/20 = (1), 7/7 = (0)) | GU: 7/7 = dd7f84(0); 7/20, 7/65 -> thunk. dd7f84's mode 1 / 2: OPEN. |
- work+0x01 == 4: a class state the gas actions test (C); probably the mushroom kind eaten (G).
- Hook proposal: (a) at dd1f88's end (dd2148 / dd214c; r4 = &action; reload r0 = this from the hook's own copy at
  entry: r0 at entry is this, r1 = &category, r2 = &action) apply 4U's em-18 rules for variant 1; (b) give GU's
  dispatcher the missing cases with the porting guide's dispatcher-no-case hook (0xca10c with a return-address
  filter = dd99dc for category 7, dd3dbc for category 1; Tigerstripe lesson), calling GU's twins with 4U's args:
  7/23 dd7a78(0, 1), 7/62 dd7a78(1, 0), 7/63 dd7a78(1, 1), 7/19 dd81e8(1, 1), 7/64 dd81e8(1, 2), 7/20 dd7f84(1),
  7/65 dd7f84(2), 1/91 dd3460(3, 0); (c) a post hook in dd7a78 (frame 110, r4 = this, r6 = mode, r5 = r2) for 4U's
  gas kinds 2 / 4 / 5. Check each twin's other modes first (OPEN above).

## Gas kinds (4U 0x72d7f4 -> 0x662664) vs GU family 161
4U kinds by caller (C): 1 = 7/4 (0x72855c mode 0, r2 0), 2 = 7/23 (mode 0, r2 1), 4 / 5 = Emerald's 7/62 / 7/63
(mode 1), 3 = death gas, 6 = Emerald's death gas with work+1 == 4; 0x72d7f4 posts sound 201 for kinds other than 4 /
5 / 6 (those branch to 0x72d9a4 / 0x72d9d4: other sounds, not read). GU: 4U 1 -> GU kind 10 (dd7a78), 4U 3 -> GU kind 11
(dd2b44). OPEN: whether GU's em021 shell family 161 holds anything for 4U 2 / 4 / 5 / 6 (read the family's HDS /
shell files like monsters/red_khezu/tools/shots_em003_01.py does); if not, they are new shells of his own (core
module/shell.c pattern, Red Khezu / G-rank Crimson Fatalis).

## Shared code (outside the class)
| 4U site | what it is | em 18 vs em 17 | GU port need |
|---|---|---|---|
| 0x68789c in 0x687880 | em switch (r1 = the monster; ems 17 / 18 / 19 / 32 / 45 one arm) | same arm as 17 (`cmpne`) C | none: GU's shared tests read the em byte +0xb5f4 (`xref.py gu em 21`: 12 sites, all +0xb5f4, none the 16-bit ID), so 0x115 counts as Congalala there (S per site, not each twin found) |
| 0x930c00 in 0x930bdc | em switch on W+0x1c0 (17 / 18 one arm; 22, 44, 50, 66, 67, 89 others) | same C | none (as above) |
| 0x9437bc in 0x9431f4 | query 64 (subspecies flag: 0 for em 18; query 65 at 0x943834 lists 18 -> 1) | differs, C | none: reached via a vtable slot no AI script uses (Stygian Zinogre's phase1-variant-map / em057_01_ai.c, C there) |
| 0x9438ec in 0x9431f4 | query 97: em 17 / 18 -> in action 1/9 (0x94d788(1, 9)) | same C | none |
| 0x937fec in 0x937efc | em 17 / 18 -> reads W+0x1ca == 10 / W+0x1cb (in a category-10 action) | same C | none |
| 0x93c814 in 0x93c7ac | the same shape as 0x937fec | same C | none |
| 0x949a30 in 0x949634 | frenzy overcome, state class 6 (hanging): ems 17 / 18 / 36 / 37 / 90 / 96 -> 10/227, else 10/27 | same C | module/frenzy.c runs its own overcome (ACT_OVERCOME) for every state; only a frenzied Emerald needs anything: tools/frenzy4u.py SPECIES 0x115: (18, 0xfd773c) (4U 10/217 script; disp4u.py 0x72b664: 10/217 and 10/227 resolve to the same scripts for 17 and 18, C), plus module/frenzy.c rows if a quest frenzies him. His 4U quests: none known to be frenzied (check q4scan). |
| 0xb26ce8 in 0xb26b94 | NOT the em byte: [r0+0xe30]+0x1c0 in player-side code (r8 = player, field +0x1c2 == 169 next) | n/a S | none |

## AI table
- 4U em018.arc ships em017.arc's `enemy\em017\data\em017_cmd` byte for byte; its own files are only the model (MOD x2,
  BM x2, NM), MEF em018_1 (C, arcpack compare). No own table.
- em017_cmd op-0x46 blocks are all `case 17 / else` (em 18 = the else body), in 7 scripts (C):
  - g0 s2 (6 blocks, the selector): em 17 goes to g0 s14 / s10 (w 10 / 80), em 18 to g0 s14 / s13 (w 25 / 50); block
    1 em 18: op 6f cases (15 / 10 / 75 to s14 / s13 / nothing), (15 s14, 15 s15, 85 + op 39); block 3 em 18 s14 / s13
    (20 / 10 / 70); blocks 4 / 5: em 17 g0 s3 / s16, em 18 g0 s4 / s17.
  - g1 s5, g1 s67, g1 s83: em 17 `14 09` (g1 s9 = 7/10), em 18 `14 12` (g1 s18 = op 6f case 1: g1 s84, 7/21; else g1 s13).
  - g5 s1: em 17 g1 s8 (7/11), em 18 g1 s19 (case 1: g1 s84, 7/22; else g1 s14).
  - g1 s10 / s11: em 18 adds an op-1c test whose then-arm runs 7/23 (`00 07 17`) where em 17 runs 7/4.
  - em-18-only scripts: g0 s4 (~ s3, many g1 calls), g0 s17 (~ s16), g1 s18, g1 s19.
- GU em021_00_cmdtbl: the same 7 scripts as op 0x92 `case 0 / else`, every case-0 arm = 4U's em-17 arm, every else
  arm = `a6` (one byte; op a6 meaning not read, G: a stub); g0 s4, g0 s17, g1 s18, g1 s19 = `a6 ff`. GU also removed
  `6f 01 06 00 01 5a` (1/90) and `6f 01 0a 39` from g0 s10 / s13 / s14 (both species). C.
- So Emerald needs his own table (Purple Gypceros' ai_em009_01.py pattern): GU's table with each else arm = 4U's em-18
  arm, g0 s4 / s17 and g1 s18 / s19 = 4U's (GU ops for area moves; assert the g1 scripts they reach are equal in both
  tables), 7/21 -> 7/10 and 7/22 -> 7/11 (4U's jump table sends 7/10 and 7/21 to the same 0x72b420, 7/11 and 7/22 to
  0x72b42c, C), 7/23 only if the dispatcher hook above exists. Whether to keep 4U's 1/90 in g0 s13 is a choice (GU cut
  it for Congalala too).

## Open (not done in the time box)
- GU request field for the yaw (site 2); GU kinds for 4U gas 2 / 4 / 5 / 6; GU current-motion getter (site 3).
- dd81e8 / dd7f84 modes 1 / 2 vs 4U 0x728ae8 / 0x7287c4; GU 1/58 inline vs 4U 0x727418(2).
- What work+0x01 == 4 and work+0x19 mean in play (mushroom kinds?); a 4U footage check would settle the 3-ball throw.
