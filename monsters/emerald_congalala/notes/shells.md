# Emerald Congalala: shells / effects / sounds build (2026-12-05, subagent)

C = read in code / data, S = strong, G = guess. Nothing committed. Builds: `build.py arc pack` OK (604 entries).

## Files
- NEW monsters/emerald_congalala/tools/effects_em021_01.py (PEL u, PSLs 0 / 2, tied SE list, converted EFLs)
- NEW monsters/emerald_congalala/tools/shots_em021_01.py (family 161 copy, kinds 15..23, asserts, check_module)
- CHANGED tools/build_em021_01_arc.py (OWN_LATE [17, 18, 20, 15], effects + add_aura + shots wired)
- CHANGED module/em021_01.h: `#define EC_SHELL00_FILE 0x10e89u` (asserted by shots_em021_01.check_module)
- tools/frenzy_arc.py NOT changed: EFFECT_FAMILY[18] = 17 set temporarily in the builder (Azure / Black Diablos way).

## File IDs (allocations 0x10e80..0x10ebf)
0x10e80..88 the 9 old own files; **0x10e89 = def shell\em\em021_01_shell00\em021_01_00**; 0x10e8a PEL u (field 17),
0x10e8b / 8c PSL banks 0 / 2 (fields 18 / 20), 0x10e8d tied SE list sound\pts\em\em021_01u (field 15).

## Effects (task 1)
- em018_1 (2000..2004, em017_016 file 16, joint 0, offset (0,0,-30), masks 2..32): no code posts them (C: no
  2000..2004 immediate in class / uEnemy effect code; 0x92fe94.. `cmp #2000` are clamps). The shared em017 motions post
  them via LMT effect slots (C): bank 0 anim 20 (2004 @ frame 63), bank 2 anim 5 (0x205: 2000/1/2 @108), anim 9 (0x209)
  and 11 (0x20b): 2003 / 2004 @0. em017_0 has no such ids -> only Emerald plays them in 4U (C). GU PSLs lack them.
  Built: list-1 records (pel_record motion, mef_rotation) + same ids in list 2, his PSLs 0 / 2 = GU's + those slots at
  4U's frames (PSL kind 4). EFL em017_016 converted as effect\efl\em\em018\em018_016.
- Aura: frenzy_arc.add_aura('em021_01', 18) with family em017_0 -> 4013..4031 (frenzy.c row already there).
- Gas: GU em021_00_001 (id 0, mask -1) has elements 1 x6 / 2 x3 only (C) -> GU dropped 4 / 8; 4U em017_005 has 1,1,
  2x4, 4x3, 8x5, 16x2 (C), no 32 (gas 6's pre-effect draws nothing in 4U either, C). em017_005 converted as
  em018_005; list-2 records from GU id 0's record: 2010 mask 2, 2011 mask 4, 2012 mask 8, 2015 mask 4 scale 0.7
  (colour override off: 4U file has no code colour, C), 2014 = GU id 0 at scale 0.7.

## Shots (task 2): kinds as built
15 dung mode 2 (kind 0: elev 30, off x 0; HDS 0) | 16 gas 2 (z -25, acc 0.625, HDS rec 2, HTS r500, ef 2010) |
17 gas 4 (HDS rec 4 blast, r280, ef 2011) | 18 gas 5 (as 16, rec 5 blast lvl 3, ef 2012) | 19 gas 6 (kind 11 sh, rec 6,
ef 2011) | 20 gas 1 x0.65 (z -6.5, y 0.975, acc 0.105625, GU entry 2 on r182, ef 2014) | 21 gas 4 x0.65 (ef 2015, r182)
| 22 / 23 blobs uShell003 77 / 78 (kind 11 files, speeds 0, life 10, offset (0, -65, -218.75), HTS r300, ef none).
- Asserted vs 4U: static-init literals 1.5/10/25/2.5/-0.25/-0.625 (0xd38458 -> tables 0x10bc034/064), kind->index
  table, records 1..6 power/status, volumes 280/500, uShell003 77/78; vs GU: entries 2/3/5 = 4U recs 1/3/9 in GU
  form (+0x08 0x10, +0x1a 11, +0x1c 7, +0x28 1.0), HTS group 2 = 4U vol 1, kind 10/11/0 sh = 4U gas 1 / gas 3 / dung 0.
- Blob sign (C by values): GU kind 10 has z speed -10 / accel +0.25 where 4U gas 1 has +10 / -0.25 (4U ctor turns yaw
  0x8000) -> 4U +z = GU -z; offset = (0,-80,0) + 10 v + 50 a = (0, -65, -218.75). Frame of the sh offset (owner vs
  joint 140) S.
- Arc check: every path the def / PEL u / pts / new EFLs name is in the arc before them (C, scratch p15.py).

## Sounds (task 4) - built as a small data change, NOT played
- GU bank snd_em021_00 still has em021_01_vf_big_blast (group 20, 4U em018_fx_big_blast) and em021_01_se_bind_sp
  (group 10) (C). GU request entries 143 / 146 = 4U entries 207 / 210 (same key word w0 and settings; GU dropped 64
  entries in between, 4U 201 -> GU 137) (C).
- GU's gas sound is tied: pts em021_00u row (list 2, id 0) -> reqNo 201; dung impact ids 210/220 -> 202. reqNo uses
  4U's numbering (S: 201 / 202 = 4U's gas / impact numbers; reqNos 361..368 exceed the 166 entries, so no index).
  How GU maps reqNo -> entry not read (open, S that 207 / 210 hit entries 143 / 146).
- Built: his pts em021_01u = GU's + rows 2010->201, 2011->207, 2012->210, 2014->201, 2015->207 (copies of GU's id-0
  row); his def's PelTiedSeList names it. module/se4u.c not needed. Listen in test: gas 4/5/6 should sound like a blast.

## Deviations / open
- Gas 3 / 6 spawn joint 255 (0,100,-30) in 4U: GU kind 11 / his 19 use joint 140 offset 0 (GU's change kept).
- r182 hit volume for kinds 20 / 21 is G (s0 at +0x17c scaling the volume).
- Blobs 22 / 23 have no effect (4U uShell003 77 / 78 effect rows not read) and no sound.
- Side dung balls sound like the centre ball (4U 203 / 204 not tied).
- em018_1 effect model ef_em017 converted with solid fill 127 (porting-guide rule), look unchecked.
- reqNo -> request entry mapping (above). Nothing played.
