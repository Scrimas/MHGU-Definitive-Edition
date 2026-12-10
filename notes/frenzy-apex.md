# Frenzy and Apex (4U) -> GU

The frenzy / Apex engine is core code (module/frenzy.c); the 29 GU-native frenzy arcs and the frenzy quests ship in
the optional "frenzy" package (shared/frenzy), the Apex monsters and quests in the "apex" package (monsters/apex).
Wystones and the Apex design details: notes/apex-wystones.md. Facts are read in code or data unless marked
"inferred" (strong) or "not verified". Addresses: 4U = MH4U v1.1 (dump/exefs_v11/mem.bin, base 0x100000), GU = MHGU
v1.4 main offsets. W = the 4U enemy work struct `[enemy + 0xe28]`; GU rec = the GU enemy record (module/game.h).
Timers count frames at 60 fps.

## Scope (decisions)
- Frenzy for the species 4U can frenzy that exist in GU (list C, 29) or are already ported (list B, 8); Apex for all
  8 Apex monsters. The 14 frenzy species in neither GU nor the mod (Pink Rathian, Azure Rathalos, Blue Yian Kut-Ku,
  Purple Gypceros, Brute Tigrex, Great Jaggi, Emerald Congalala, Red Khezu, Ruby Basarios, Ash Kecha Wacha,
  Berserk Tetsucabra, Black Diablos, White Monoblos, Plum Daimyo Hermitaur) wait for their own ports. Black Diablos
  and Blue Yian Kut-Ku came with PR #60 and are frenzy-capable too (section "Black Diablos and Blue Yian Kut-Ku").
- Quests: every 4U frenzy / Apex quest whose bosses all exist in GU or the mod (53 ROM + 14 DLC; no Grudge Match),
  plus the frenzy states the ports' quests dropped (m00911, m01029, m10612, m10616, m10818, m10914, m10928; m10830
  is added).
- GU-native frenzied bosses keep GU's own ID: quests with one load the frenzy package's copy of the species' arc (GU's
  arc + 4U's frenzy layer); GU's files and GU's own quests stay untouched. Apex monsters are 8 registry variants (4U
  gives them their own data) with a variant-read alias: each Apex class reads its parent's variant (Najarala's class
  reads Tidal's 1, the others 0), as em013_06_alias.c does for G-rank Crimson Fatalis, so no Apex runs another
  subspecies' code (Diablos' class reads its variant 233 times). GU's leftover "variant 3" Apex gates (Rajang slot
  133 0xdefd18, Najarala 0xf7ccf8 / 0xf8af48, Seregios 0xfdddf8, Deviljho's one `cmp #3`) test the Apex state instead,
  and every user of the full ID (rec+0xb5f0) in those classes is checked first. Wystones are ported.
- Frenzy state 1 at quest start stays as 4U has it (frenzied from the first frame, section "Spawn").

## Which species
- 4U gate 0x684970(mgr, em id), called only from the spawn setup 0x93f6e4: a species switch passing 59 ids, 51
  species + the Apex ids 112 Rajang, 113 Deviljho, 114 Zinogre, 115 Gravios, 119 Diablos, 120 Tidal Najarala,
  121 Tigrex, 122 Seregios. Not eligible: Gold Rathian, Silver Rathalos, Savage Deviljho (43), Furious Rajang (45),
  Raging Brachydios, Molten Tigrex, the Magalas, every Elder Dragon, Dah'ren Mohran, small monsters.
- The 4U models agree: the MRL material animations Normal_to_VirusLv1 / VirusLv1_to_Normal (frenzy) and the VirusLv2
  set (Apex, with Lv1 <-> Lv2) exist exactly for the gate's species, except Furious Rajang (has them, fails the gate;
  0x93f6e4 also resets em 45's state to 0).
- List B (ported): 41 Black Gravios, 49 Stygian Zinogre, 92 Tigerstripe Zamtrios, 93 Tidal Najarala, 94 Desert Seltas,
  95 Desert Seltas Queen, 96 Shrouded Nerscylla, 101 Monoblos. List C (GU): 1 Rathian, 2 Rathalos, 7 Yian Kut-Ku,
  9 Gypceros, 11 Tigrex, 13 Gendrome, 14 Iodrome, 16 Velocidrome, 17 Congalala, 19 Rajang, 20 Kecha Wacha,
  21 Tetsucabra, 22 Zamtrios, 23 Najarala, 25 Seltas, 26 Seltas Queen, 27 Nerscylla, 30 Yian Garuga, 36 Khezu,
  38 Basarios, 40 Gravios, 42 Deviljho, 44 Brachydios, 47 Lagombi, 48 Zinogre, 88 Seregios, 99 Diablos,
  105 Cephadrome, 107 Daimyo Hermitaur.

## 4U: the state
Field names are the game's own debug property names (registration 0x92a31c..0x92a478):

| field | name | meaning |
|---|---|---|
| W+0x53a u8 | mVirusMonster | frenzied |
| W+0x53b u8 | mPreVirusMonster | frenzy pending (start action due) |
| W+0x53c f32 | mVirusWaitTimer | time until the frenzy |
| W+0x540 f32 | mAntiVirusWaitTimer | no-overcome window (60 s from each start) |
| W+0x548 f32 | mVirusChangeTimer | cooldown after an overcome |
| W+0x7983 u8 | mVirusType | spawn state 0..24 |
| W+0x7ae0 f32 | mPerfectVirusWaitTimer | time until Apex ("Perfect Virus") |
| W+0x7e80 bit 0x20 | | Apex now |

Also W+0x544 (frenzied at spawn or overcome once), W+0x545 (Apex once), W+0x790c (material animation state),
W+0x790d (virus pose byte), W+0x790e, W+0x7af3 / 0x7af4 / 0x7af6 (times overcome / threshold / counter), W+0x7ae6 /
0x7ae8 / 0x7aea (the same for Apex weakening), W+0x7ad6 (Apex countdown after a weakening).

The spawn state comes only from the quest spawn record byte +0xF. Nothing else frenzies a monster: no spreading from
Gore Magala, no random frenzy. Quests use states 1, 2, 3 (frenzy), 9, 22, 24 (Apex); 4, 5, 10..21 and 23 are unused.

| state | at spawn | then |
|---|---|---|
| 0, 6, 7, 8 | none | none |
| 1 | frenzied | cyclic frenzy |
| 2 / 3 | timer 5..8 min (30 s ticks, 10 % each after 300 s, else 480 s) / 480 s | frenzy at the timer or HP < 75 % |
| 4 / 5 | 7..10 min (15 % per tick after 420 s, else 600 s) / 600 s | same, HP < 50 % |
| 9 | Apex | cyclic Apex |
| 10..13 / 14..17 / 18, 19 | Apex countdown 60 / 120 / 180 / 300 s | Apex at the countdown or HP <= 90 % / 75 % / 50 % |
| 22 | countdown 600 s | Apex at 600 s or HP <= 75 % |
| 23 | countdown 120 s + frenzy at 7200 f | Apex countdown runs only while frenzied |
| 24 | countdown 60 s | Apex at 60 s |

Timer records: 0x68e524(mgr, state, rand, again), 10-byte rows {u16 step_s, u8 chance %, u8, u16 after_s, u16
max_s, u16 hp %}; table A 0xf3a2b8 (first frenzy, states 2..5), table B 0xf3a2fe (re-frenzy: 50 % per 30 s after
60 s, else 300 s).

### Spawn
- The constructors 0x955ee4 / 0x955ff4 / 0x956090 call the spawn-record reader 0x91e360 (r4 = record + 8): +0xA ->
  W+0x797f, +0xF -> 0x6b6f90 -> W+0x7983 (written at 0x91e410; states 20 / 21 reroll from tables 0xe080b8 = 9..19 /
  0xe06eb8 = 10..13, 0), then 0x93f6e4. Its gate is W+0x797f 0 or 7 and the species list 0x684970; +0xA is 0 in every
  boss record of the 620 quests, so the gate always passes for a frenzy species.
- 0x93f6e4: clears W+0x53b / 0x544 / 0x545 / 0x548, then by state: 1 -> **W+0x53a = 1 directly**, 0x9482d4 (the 60-s
  window), W+0x544 = 1; 2..5 -> W+0x53a = 0, timer table A (0x68e524); 9 -> Apex bit, 0x94c980, W+0x545 = 1; 10..19 /
  22..24 -> the countdown W+0x7ae0 (22: 36000 f = 600 s). Tail: W+0x790d (pose) = 4 if frenzied else 0, 9 for an Apex
  species with the bit; W+0x790e = 0. Nothing at spawn sets W+0x53b, and 0x94b848 never asks for the start action while
  W+0x53a is 1, so a state-1 monster is frenzied from its first frame and plays no start action (ruled out: "a frenzied
  spawn runs 1/50"; 1/50 is only reached by a later re-frenzy).
- Look at spawn (0x94b154 = uEnemy vt92, every frame): frenzied and material state 0 -> Normal_to_VirusLv1 at once; the
  vein / eye groups (cond 10) show at once.
- 4U data: of the 4U boss spawns in dump/frenzy_quests.csv, 61 are state 1, 45 state 2, 7 state 3. Most village / hub
  quests below G rank are state 2 (513's second Khezu, 517, 603, 606, 615's Zamtrios, 622, 10319, 10322, 10323,
  10528..10530, 10618, 60001, 60121, 60142, 60242, 2628): they start normal and frenzy with the fake sleep. State 1:
  909 (Deviljho), 10837 (Nerscylla and Tetsucabra), 908, 910, 616, 620, 10827, 62201, 62203 and the G-rank port
  quests.
- Apex spawn records (spawn record +0xF checked against s_quests): 1028 -> 1065: Apex Diablos 22, Apex Seregios 22,
  Apex Deviljho intruder 9 (4U weight 100 %); 11019 -> 11392 Apex Tigrex 9; 11020 -> 11393 9; 11017, 11021, 11027,
  11028, 11031, 11032, 11018, 60225, 60244, 60247: 9; 60246 -> 11389: 22; 11037 wave 4 Apex Seregios 9. 19 of the 23
  Apex spawn records are state 9 (Apex from the first frame, pose 9). 1028 ("The Master's Test") is an exception in 4U
  itself: both bosses state 22, Apex at 600 s or HP <= 75 %.

## 4U: the cycle
1. Arming (per frame 0x93f51c): the timer or the HP rule sets W+0x53b. State 1 re-arms only after an overcome (it needs
   W+0x544 = 1); states 2..5 arm W+0x53b at the timer or the HP rule.
2. Start: the AI picker 0x945e60 (GU 0x8282c) asks 0x94b848; when pending, able to act, in combat and a hunter in
   range, 0x93d584(this, 16) requests action kind 16 from the class table `[W+0xb04] + 0x40`. The class action
   (per-species table below) sets W+0x53a = 1 and calls 0x9482d4 (W+0x540 = 60 s).
3. Overcome: the status evaluator 0x92712c (GU 0x9a34c) feeds the per-hit build-up s16 W+0x4ee into 0x93732c: the
   counter W+0x7af6 grows; it decays 1 per 900 f after 600 f without a hit. At the threshold (0x948174: per-em s16
   table 0xffecb8, alternatives 0xfff186 / 0xffedae, + 180 per earlier overcome), with W+0x540 <= 0 and no other
   block, reaction 8 runs: the class plays its overcome reaction (category 10, e.g. 10/217, 10/225) and calls
   0x937664: flag off, counter 0, W+0x548 = 60 s cooldown, the subquest counter, SE 0xef, table B timer.
4. Re-frenzy after the cooldown and the table B timer. No timer ends a frenzy: only an overcome, death or capture.
- Overcome value: 4U 0x930518 (type 0x10) adds to W+0x4ee only while the monster is frenzied or Apex; the hunter
  damage calc 0xbe9c64 gives `0.035 x final damage + MV x k x Wystone bonus`, at least 1 per melee hit and 2 per ranged
  / shell hit; no Wystone = bonus 0 (about 5600..7600 damage per overcome). The Apex weaken counter takes the same
  value. 0x69ae70 = the quest rank class (GU 0x3a8d68): G rank (> 4) uses the alt threshold table. Open: a 0x40000
  quest-flag table, rank class 2.

### Start chains and poses
- Frenzy: 4U's first frenzy (W+0x544 / +0x545 clear) runs Tigrex 1/18 (motion 0x16, then pose 2 and 300 f with cond-0
  2: the lie-down, the fake sleep) -> 1/19 (frenzy on, 0x15, MEF 1016 + 1019, pose 3) -> 1/29 (roar 0x1a, pose 4);
  later frenzies run 1/50 (roar 0x1a, MEF 1026 at frame 132, frenzy on, pose 4). Pose byte W+0x790d: 4 at a frenzied
  spawn, 0 at the overcome, 2 / 3 / 7 / 8 post MEF 1018 alone on the 1013 timer (4U 0x91a18c). The rise calls the
  start sting 0x2fd110 at its start (Tigrex verified, the others inferred).
- Apex: kind 21 is EMC group 21 of the species' table with the group-16 class condition (inferred: the W+0x544 /
  +0x545 test): first -> the fake sleep, later -> the roar(5). Action numbers (first / later): Tigrex 1/51 / 1/54,
  Rajang 1/94 / 1/97, Najarala 1/24 / 1/27, Gravios 1/42 / 1/45, Deviljho 1/54 / 1/57, Zinogre 1/40 / 1/43, Seregios
  1/35 / 1/38, Diablos 1/24 / 1/29 (the 8 4U tables). Every class's fake-sleep, rise and roar helpers have an Apex
  argument (sleep(1), rise(1), roar(4), roar(5); the tail-call tables): sleep(1) = the frenzy sleep with pose 7 at its
  end (+ 0x310104, sound control) and next the Apex rise; rise(1) = the same motion, MEF 1027, SE 432 on joint 2,
  sting(1) (jingle 20), next the Apex roar; roar(4) = the roar, no MEF. Tigrex's class action handler 0x714eb4
  (category 1, vt47): 1/50 = frenzy on + pose 4, 1/51 pose 6, 1/52 W+0x545 + Apex bit + 0x94c980 + pose 8, 1/53 pose
  9, 1/54 W+0x545 + pose 9. Pose 7 / 8 / 9 writes exist in exactly the 8 Apex classes (a scan of every W+0x790d store).
- After a weakening: pose 0 (0x93797c), normal for W+0x7ad6 = 130 s for the 8 species (table 0xffec86) minus 15 s per
  earlier weakening, at least 60 s (the rank-class factor table 0x10b87d0 is bss, read only: 0, inferred), x 60 units,
  counted by 0x93c9bc. 4U asks for the Apex action (list 21) at every think-list choice (0x945e60 -> 0x94ca24:
  countdown 0, able to act, W+0x34c == 1, a hunter in range).

## 4U: what frenzy changes
Frenzy and Apex share every effect: (W+0x53a or Apex) and a flag of the per-species frenzy block, a 40-byte block
at etd header word 32 (location inferred; read by 0x91b9d8 into W+0x7904):
`{u32 flags; f32 +4 (no reader found); s32 +8 tired s; f32 +0xc rage gain x; s32 +0x10 hitzone add; f32 +0x14 rate x;
ptr +0x18 move speed table; f32 +0x1c move speed cap; ptr +0x20 attack speed table; f32 +0x24 speed cap}`.

| flag | effect |
|---|---|
| 0x1 | attacks marked 0x40000000 in attackdata become 0x8000000 = infecting (attackEx 0x933144 = GU 0x7dc2c; meaning inferred) |
| 0x2 | hit mode 2 when it hits another monster (not verified) |
| 0x4 | default target kind 0 -> 4 (setTarget 0x916bcc = GU 0xc6e14; meaning not verified) |
| 0x8 / 0x10 | motion speed: per action start a weighted random pick from the speed tables (e.g. 0.80..1.35), capped |
| 0x20 | tired state shorter by +8 s (-20 for most) |
| 0x40 | rage gauge gain x (+0xc; 0x933b30 = GU 0xbcc04, both the rage gauge's add) |
| 0x80 | the attack's 3-bit power class +1 (inferred: stronger knockback) |
| 0x100 | hitzone values += (+0x10) |
| 0x200 | two rates x (+0x14) (not verified: reaction chances to items) |

- The area-stay timer is 3600 f instead of 2700 f while frenzied or Apex (0x93ef30 = GU 0xc992c, C). Not rage, as
  first inferred (S): when it runs out GU's 0xb75f4 starts the area-move choice, and the area entries reset it.
- No attack-power multiplier was found.
- Look: uEnemy_vt92 0x94b154 plays the material animations by name (state W+0x790c: Normal, Virus, PerVirus, the six
  transitions; name table 0xe0e9bc; Apex bit -> Normal_to_VirusLv2 / VirusLv1_to_VirusLv2, frenzied -> ..._to_VirusLv1);
  the vein meshes are emd visibility rows, condition 10 = frenzied or Apex (0x948378). Class code posts some effects
  with a frenzy mask (Nerscylla uShell001 15 / 96; Najarala and Monoblos mask 2).
- 4U's Apex arcs reference the base's model and textures (em119 / em121 / em122 carry enemy\emNNN\mod\ of their base
  em099 / em011 / em088 with the same bytes), so the Apex look is the base model with the Lv2 material entries and the
  same cond-10 groups. The Lv2 entries are the same in the Apex em's MRL as in the base's (em099 / em119).
- AI: EMC **op 0x80** = frenzy test (4U 0x953500), **op 0x91** = Apex test; op 0x87 is a target-in-area test (4U
  0x953818, the same in GU), not frenzy. 4U and GU share the EMC language (GU's first 146 ops = 4U's).
- Voice ids: 4U 0x306a68 takes the request's attribute (0xbcac58(.., 2)): 5 -> +500 while frenzied, 7 -> +700 at pose
  9, 12 -> +700 at pose 9 else +500 while frenzied. 4U's monster requests carry the variants (em042 / 099 / 021 / 027 /
  088 / 036: 105 / 107 / 112 -> 605 / 607 / 612, Tigrex also 1012); GU's converted requests of the same species have
  no 6xx ids at all (em007 / 043 / 066 / 070 / 077 / 003 / 032). Not ported: it needs the 4U request entries, banks and
  waves of every species converted into the frenzy / Apex arcs and the ports (tools/snd4u2gu.py can) plus a hook at
  GU's request-id resolver (its pair of 0x306a68 not traced).

### Frenzy vs Apex in 4U
| | frenzy | Apex |
|---|---|---|
| start | state 1: at spawn (pose 4); 2..5: timer / HP, fake sleep 1/18 (pose 1 -> 2) -> rise 1/19 (on, pose 3) -> roar 1/29 (pose 4) | state 9: at spawn (pose 9); 10..24: countdown / HP, then the Apex fake sleep (pose 6 -> 7) -> 1/52 (on, pose 8) -> 1/53 (pose 9) |
| later starts | 1/50 roar (on, pose 4) after the cooldown + table B | 1/54 / the roar helper (5): on, pose 9, after 130 s - terms |
| end | overcome: build-up threshold + 180 each; 60-s window first | weakening: threshold + 140 each, same window |
| after the end | normal look, normal theme; 60 s cooldown | pose 0, normal look and theme, hardness gone |
| look | Lv1 (Virus): albedo tint, veins / eye / glow | Lv2 (PerVirus): albedo + specular tint, same meshes |
| music | com 14 VirusFind_loop only while pose 2; jingle 19 at the start and at the first notice | com 21 Perfect_loop at pose 7; bat 38 bgm_Perfect while pose 8 / 9; jingle 20 |
| effects | speed, power, infection, rage gain, area stay 3600 f, aura | the same + hardness (bounce unless a Drive Wystone) |
| sounds | voice ids + 500 | voice ids + 700 at pose 9 |

## 4U: hunter side, rewards, subquests (code read; readings inferred)
- Hunter work pw = [player + 0xa29c]: virus_total +0x29a, virus_timer +0x29c, clear gauge +0x2a0 / max +0x2a2,
  berserk timer +0x2a4, +0x2a8 / 0x2ac / 0x2b0 timers, two AntiVirus (Wystone) slots +0x2c0..0x2d4.
- Infection 0xb24414: seeded by an infecting hit, the gauge fills over time; at 100 the hunter is infected for
  3600 f (2880 f with the skill check 0xd04f5c(player, 5)). The hunter's own damage drains the clear gauge
  (0xb40ad4 from the damage calc 0xbeaf94); at 0: overcome, 3600 f bonus (inferred: the affinity bonus), gauge max +20.
- Reward group 1 (frenzy crystals) at kill / capture (0x6aaaa8 -> 0x6a8920(mgr, em, 1, 2)) when the monster is an
  Apex species, was frenzied at spawn or overcome once (W+0x544), or is frenzied now. GU has Frenzy Shard 2134,
  Frenzy Crystal 2135, Vile Frenzy Crystal 2136; 4U's Pure Frenzy Crystal 1645 has no GU item: the mod appends it
  (3070). No 4U quest reward row holds a frenzy crystal.
- Subquests: quest conditions at questmgr+0xad68 (12 B: u32 flags, u16 em, u16 count); flag 0x4000 = suppress the
  frenzy N times (0x6b6e70: count - 1 when not 0, done when it was or reaches 0), 0x8000 = weaken the Apex N times
  (0x6b87ec). GU's subquest type byte indexes 4U's flag words (table 0x162a760: 8 = 0x204, 9 = 0x2004 = topple while
  mounted), so 4U 0x2004 = GU type 9 as is; 0x4000 has none: type 14 (module/frenzy.c subq_overcome: GU's own done
  path and LDN message 0x5a).
- Apex: own em ids and arcs (full copies of the base's, AI table byte-identical: Apex AI = the shared table's op 0x91
  blocks), own em_data, the base's class and frenzy block; Apex-species gate 0x68cac0. Mechanics (becoming Apex,
  hardness, weakening): notes/apex-wystones.md. Open: status immunities, capture rules, W+0x7ad8.

## GU side
- **Hunter virus**: GU marks infecting attacks per attack record: byte +0x13 bit 3; attackEx 0x7dc2c -> 0x168be8
  copies it to the attack slot +0x48 bit 27 (= 4U's 0x8000000). Only Gore, Chaotic Gore and Shagaru set it (9 of 69
  records each). GU kept the whole hunter side (player +0x2984..0x29a4; infection 0x2f4648, overcome by attack
  0x2f58b4, tick 0x2a49c0, hit seed 0x2f38f8); no AntiVirus slots. Timer expiry without an overcome: HP drain, the
  infection ends; an infected hunter takes +0.25 x v from a virus hit. GU attack records keep 4U's "can infect" mark
  (byte 0x13 bit 6) on 28 of the 29 species; Deviljho's GU records have none (52 of 90 in 4U). GU attackEx has no
  promotion: one hook sets bit 3 (the Magalas' infecting bit) when bit 6 is set and the monster is frenzied / Apex.
  The hit's virus value: player +0x3246 = the attack slot's +80, written by 0x175ff4 at 0x176944 (C).
- **No monster frenzy state** in GU (no W+0x53a counterpart, as far as read). GU's op 0x80 handler (0xc9b58) always
  takes the ELSE branch. GU's own EMC tables keep 4U's op 0x80 blocks for 22 of the 29 GU species (same counts as 4U);
  Congalala, Tetsucabra, Basarios, Gravios and Diablos have none, Zamtrios 4 of 5 (counted per table). GU's tables hold
  no Apex op 0x91 blocks for the Apex species.
- **Apex leftovers**: 4U's Apex bit = GU rec+0x5e08 & 0x20 (tested with the generic status-bit helper 0xa1fc8 = 4U
  0x936418), never set in GU (its rec+0x5e08 writers OR only 2 / 8, inferred); the tests sit in the framework and the
  classes of Rajang, Deviljho, Najarala, Seregios only, gated on "variant 3 and bit 0x20". Tigrex, Zinogre, Gravios and
  Diablos lost theirs. Full list: notes/apex-wystones.md A3.
- **Other leftovers**: Khezu slot 132 0xd216a4 still runs Virus_* material states on its work+0x49 byte; Congalala slot
  118 looks up a 'Virus' animation; GU Tigrex's MRL keeps a 1-frame 'Virus' entry no code plays.
- **Multiplayer**: GU syncs enemies by the action message (pack 0xcb330, unpack 0xcc154) with a 20-byte class block
  (slots 171 / 172; Gogmazios and Shah Dalamadur use it); bytes 16..19 are free in most of the 29 classes, not in
  Brachydios. rec+0x5e08 is not synced. 4U synced W+0x53a in its enemy state (vt268, bit 0x100000). The engine uses
  byte 19 of the action message (frenzy_pack / frenzy_unpack).
- **Questrank**: GU's 0x3a8d68 returns 0, 1, 3 or 5, so frenzy.c's `questRank(q) == 2` (4U's rank class 2: weaken
  threshold 115, Apex Seregios 180 s) never holds; which GU rank is 4U's class 2 is open.
- **Models**: 4U's frenzy layer fits GU's models of all 29 species as is (identical skeletons by bone id, same frame,
  overlay meshes within 0.6 units of GU's surface except Yian Garuga and Brachydios): overlay meshes (group 50 / 51,
  21 species; 15 use a 64x64 vein texture GU lacks, Daimyo needs 4U's atlas part) + 15-frame colour-constant body
  material animations (all 29). 4U's depth-bias render state is kept on the overlays.
  - Yian Garuga: GU reshaped the head (4U body vertices on bones 6 / 10 up to 21 units from GU's surface, the rest
    within 1): the 27 vein vertices more than 0.6 units off go onto GU's group-0 surface (frenzy_arc.py SNAP; edge
    lengths 0.29..2.12 x 4U's: to check in game). Brachydios: its 6 far vertices are as far from 4U's own body, kept.
    Rajang: GU's AABB max y differs (127.22 / 126.31), the position frame (min corner, cube side) is the same.
  - 11 species have frenzy entries on 4U materials GU renamed or merged: frenzy_arc.py MATERIAL_MAP (picked by name,
    checked by geometry). Zinogre's m03_body / m04_head and Diablos' / Lagombi's merged materials carry the same
    entries (asserted).
  - Rathalos' 4U effects are Rathian's family (MEF em001_0, EFL em001), the Gendrome's and Iodrome's the
    Velocidrome's (em016) (their arcs): frenzy_arc.py EFFECT_FAMILY.
  - The MRL texture-swap track (kind 3, Rajang's texture entries) has no variable word: tools/mrl_anim.py.

## Per species (4U class actions, AI blocks)
frz = frenzy-start actions, ovc = overcome reactions, apx = Apex action (a heuristic over the class action starts;
"?" = category not resolved); op 0x80 blocks 4U / GU table. The Apex first / later actions: "Start chains" above.

| em | species | 4U class | frz | ovc | apx | 0x80 4U / GU |
|---|---|---|---|---|---|---|
| 1, 2 | Rathian, Rathalos | uEm001 | 1/32 1/34 | 10/217 10/225 | | 6 / 6 |
| 7 | Yian Kut-Ku | uEm007 | ?/35 ?/37 | ?/217 | | 2 / 2 |
| 9 | Gypceros | uEm009 | 1/35 1/38 | 10/217 10/225 | | 5 / 5 |
| 11 | Tigrex | uEm011 | 1/19 1/50 | 10/217 10/225 | 1/52 | 9 / 9 |
| 13, 14, 16 | Gendrome, Iodrome, Velocidrome | uEm015 / uEm016 | ?/28.. | ?/217 | | 5 / 5 |
| 17 | Congalala | uEm017 | 1/69 1/72 | 10/217 10/100 | | 4 / 0 |
| 19 | Rajang | uEm019 | 1/91 1/93 | 10/217 | 1/95 | 2 / 2 |
| 20 | Kecha Wacha | uEm020 | 1/10 1/14 | 10/217 10/227 | | 12 / 12 |
| 21 | Tetsucabra | not found | | | | 4 / 0 |
| 22, 92 | Zamtrios, Tigerstripe | uEm022 | 1/70 1/77 | 10/217 | | 5 / 4 |
| 23, 93 | Najarala, Tidal | uEm023 | ?/21 ?/23 | ?/217 | ?/25 | 0 / 0 |
| 25, 94 | Seltas, Desert | uEm025 | 1/39 1/41 | 10/217 | | 4 / 4 |
| 26, 95 | Seltas Queen, Desert Queen | uEm026 | 1/44 1/46 | 10/217 | | 8 / 8 |
| 27, 96 | Nerscylla, Shrouded | uEm027 | ?/32 ?/40 | ?/217 | | 0 / 0 |
| 30 | Yian Garuga | uEm030 | 1/20 1/22 | 10/217 | | 1 / 1 |
| 36 | Khezu | uEm036 | 1/38 1/40 | 10/225 10/160 | | 5 / 5 |
| 38, 40, 41 | Basarios, Gravios, Black Gravios | uEm038 | 1/39 1/41 | 10/217 10/225 | 1/43 | 27 / 0 |
| 42 | Deviljho | uEm042 | ?/51 ?/53 | ?/217 ?/225 | ?/55 | 1 / 1 |
| 44 | Brachydios | uEm044 | ?/17 ?/20 | ?/217 ?/225 | | 3 / 3 |
| 47 | Lagombi | uEm047 | ?/31 ?/33 | ?/217 | | 2 / 2 |
| 48, 49 | Zinogre, Stygian | uEm048 | 1/36 1/39 | ?/217 ?/225 | 1/41 1/43 | 1 / 1 |
| 88 | Seregios | uEm088 | 1/32 1/34 | 10/217 10/225 | 1/36 | 1 / 1 |
| 99, 101 | Diablos, Monoblos | uEm099 / uEm101 | ?/21 ?/23 | ?/217 ?/225 | ?/25 | 1 / 0 |
| 105 | Cephadrome | uEm105 | ?/20 ?/26 | ?/217 ?/227 | | 10 / 10 |
| 107 | Daimyo Hermitaur | uEm107 | 1/24 1/29 | 10/217 10/225 | | 25 / 25 |

- Frenzy start = a short roar / threat motion + the state writes; Apex start = the same roar helper with another
  argument; overcome = a topple script (inferred). Every resolved motion exists in GU's arcs (no motion conversion).
  4U uEm015 is Great Maccao's pair; the dromes run uEm016. Per GU class (case numbers only): runs as is 12 (Gypceros,
  3 dromes, Kecha Wacha, Zamtrios, Seltas, Seltas Queen, Khezu, Brachydios, Lagombi, Daimyo), partial 4 (Tigrex,
  Najarala, Nerscylla, Zinogre), needs action code 7 (Rathian, Rathalos, Kut-Ku, Congalala, Rajang, Deviljho,
  Diablos), open 6 (Tetsucabra, Garuga, Basarios, Gravios, Seregios, Cephadrome); every Apex start needs code. Design:
  one core frenzy / Apex-start action driven by a per-species {motion, roar variant, pose} row.
- The Stygian Zinogre notes' 4U "rest state" (1/36 1/39 1/41 1/43, W+0x53a / 0x544 / 0x545) is his frenzy and Apex
  start.

## Op 0x87
The Desert Seltas and Shrouded Nerscylla arc builders once treated EMC op 0x87 as the frenzy test and kept only its
ELSE bodies. 4U's block-op dispatch sends op 0x80 (table 0x94fac0 = ops 0x6f..0x80) to 0x953500, which calls 0x93731c
= (s8) W+0x53a, and op 0x87 (table 0x94fb24 = ops 0x82..0x89) to 0x953818, a target test on W+0x278 / 0x27c. Both
blocks now stay whole (Desert Seltas 0.1.22, Shrouded 0.1.19). Scripts changed: Desert Seltas g0 s2, the Queen g0
s8, Shrouded g0 s2 (the old else-only transform of each new script gives the old one back).

## The engine (module/frenzy.c)
- Hits: 0x170968 dispatches a hit by the attack's kind byte +0x6d to one handler per source, each calling 0x9d6f8
  once: 0x171b70 other, 0x1733b8 monster, 0x174208 gunner, 0x175300 Palico, 0x17777c blademaster. All five are marked
  (frenzy_hit); a saved lr can't tell them apart (a cheat cave returns through 0x11f1ee8).
- Speed: GU's setAction 0x76154 recomputes the speed (slot 218) at 0x7689c on every action start; the call at
  0x75c94 is one branch only (ruled out as the hook site). The factor goes in at 0x768f4, before slot 125 sets the
  first motion.
- Eye / vein overlay: GU's 0x6f5a4 re-applies the parts state after an earlier show; shown at 0xae41c, after it.
- Start burst: 1019 and 1026 are kind-1 MEF records of group 13 = qe013_009, 1016 = qe013_007, shipped in the arc like
  the Gogmazios port's qe013 files. The start sting 0x2fd110 only requests sounds (SE 0xe7, request 0x13 / Apex 0x14):
  no screen filter found. The yellow flash is most likely qe013_009 (inferred).
- Start rows: s_start rows for all 37 species (4U group-16 picks), overcome scripts (state class 0 = 10/217; the
  runner mode is the state class; 4 port script addresses corrected), per-species show / hide groups under 4U cond 10
  (s_look), Stygian's sz_rest_w4u reads the engine (frenzy_flag). The frenzy first rise plays the start sting at its
  start (4U rise(0) calls 0x2fd110 there).
- Apex starts: frenzy.c plays the species' frenzy `first` rows with the Apex arguments (pose + 5) for a first Apex (no
  W+0x544 / +0x545) and s_apx_* (pose 9) for a later one. State 9 stays Apex from spawn (pose 9); a weakening sets pose
  0.
- Rows by boss slot: a row may name the GU boss slot (frenzy.h `slot` = slot + 1; 3..5 = intruders): the monster whose
  spawn serial (rec+0x1b6) is that slot's (quest +0x12d4 + 16 i, 0x3aa104), GU's own slot -> monster link (0x5e438).
  Intruders spawn in slots 2..4 (serial 60 + slot, 0x3a16fc), so their rows need no other hook. Same species in two
  slots with different states: 513 (Khezu 1 / 2), 60001 (Rathalos 0 / 2).
- Frenzy crystals: frenzy_tally (GU 0x3a6108 = 4U 0x6aaaa8) adds a break-list entry with cond 240 for a monster killed
  / captured while frenzied or after its first frenzy; frenzy_crystal_group (0x354484) answers the species' 4U break
  group 1 at the quest's rank (frenzy4u.py CRYSTAL_GU; Pure Frenzy Crystal 1645 = the appended item 3070, in the frenzy
  package's own data file frenzy.bin, shipped in core: shared/frenzy/tools/items_frenzy.py, notes/items-append.md). An
  Apex ID (variant 3) rolls its 4U Apex em's own group 1 instead, the Zenith Wyvern Gems 3079 / 3080 (apex package,
  monsters/apex/notes/plan.md "Rewards").
- Frenzy-only meshes: 25 species get 4U's cond-10 eye / add / light meshes (the frenzy eye = a copy of the normal eye
  with shifted UVs), 19 on GU's own material. Tigrex has none: the "red eyes" seen on him are the vein glow beside them
  (inferred). Yian Garuga's eye 4U 12 = GU 11 (mesh match, inferred).
- Overcome effect: 4U's 27 frenzy classes post MEF 1031 at the start of their 10/217 right after 0x937664 (the
  literal's 27 class sites, e.g. Tigrex 0x7155f0, Diablos 0x8d5c78); 10/225 posts 1032 (a reaction the engine does not
  run). The Apex weakening runs the same 10/217 (0x937664's Apex branch), so the same 1031. tools/frenzy_arc.py aura()
  takes 1031 (OVERCOME_IDS -> PEL u list 2 record 4031) for every frenzy / Apex / port arc; frenzy.c posts it at its
  overcome action start (`frenzy: <id> start effect MEF 1031 (PEL 4031) at the overcome -> <effect>`).
- Apex aggro: GU's perception 0x7f0cc (4U 0x91f928) returns at once while statusBit(0xfd) holds (0x7f29c `mov r1,
  #0xfd`, `bl 0xa1fc8`); 4U's test (0x91f9f0) is `tst [W+0x7e80], #0xdd`, without the Apex bit 0x20, which frenzy.c sets
  every frame for GU's leftover Apex gates. With 0xfd an Apex never looks or listens for hunters and skips the hit
  events (rec+0x362 bits) handled after that return. Fix: module/build.py WORD_PATCHES 0x7f29c `#0xfd` -> `#0xdd` (4U's
  mask). The perception runs on the controlling machine only (this+0x7420 gate). Log: `frenzy: <id> alert <n> (Apex
  <0/1>)`.
- Re-Apex: frenzy_pick takes any EMC pick while the Apex is due and the alert is 1 (4U W+0x34c == 1); ruled out: only
  an attack pick (`regs[R1] == 7`), which delayed the Apex. Logs (units of 1/60 s summed from EN_DT, 130 s = 7800):
  `Apex due (pending) <n> f after the weakening` (or `the spawn`), `pick <c>/<n> passed over: alert <n>`, `pick
  <c>/<n> -> the Apex action, <n> f after it fell due`.
- Apex aura: 4U's aura 0x919f38 has an Apex branch (0x91a1b0..0x91a440): while Apex, MEF 1030 (the Apex em's own EFL
  em1NN_100, Gravios em115_101) on its own timer (record interval 18 units, Seregios 24) and 1013 every 40 units, no
  1014 / 1015, each skipped in state class 4. frenzy_aura posts PEL 4030 (MEF 1030) every 18 f (Seregios 24,
  s_apex_start's column) and PEL 4013 every 40 f; build_apex_arc.py ships 1030 (in all 8 Apex arcs). Log once per Apex
  phase: `aura Apex: PEL 4030 (4U MEF 1030) every <n> f -> effect <x>` (0 = no record).
- Aura end mode: every aura / start / overcome record frenzy_arc.aura() adds to PEL u list 2 has +0x3a 0 (the effect
  plays out). The joint-following tail PEL_TAIL_PREV has +0x3a 1, which restarts the effect each time it ends until
  something stops it; nothing stops a code post, so until 2026-12-04 every timed aura post lived on (53 of the 116
  aura records of the 29 frenzy arcs, every port's 1018): reported on Discord as a frenzied Khezu's lightning and roar
  effects breaking once frenzied (the piled-up aura, the effect pool presumably exhausted: inferred) and Zamtrios' black
  head mist (1018 of the fake sleep, joint 3) staying after his death. 4U posts these records again on its timer.
- Tigrex look: 4U 0x711144 sets his look bit 1 (cond-7 rows: group 1 hidden, 2 shown) on rage OR 0x90f97c OR frenzied
  OR Apex; GU's twin 0xe23764 dropped the frenzy / Apex terms; GU applies it as applyPartsState(this, rageOn != 0)
  (0xe25578 / 0xe2558c in vt132 0xe25530). Hook frenzy_tigrex_look 0xe2557c, after the rageOn of GU's variant-0 parts
  states 0xe25570: the rage parts state while frenzied or Apex (also the frenzied GU Tigrex in 10342, 642, 644, 10793).
- Zinogre: 4U 0x859920 shows group 51 (look bit 0x80) while frenzied or Apex only with the head (part 0) unbroken. 4U
  51 and 52 are both 11-vertex XfB__m02_light_01 meshes at the eyes, mirrored in x (52 at x 0.152..0.164, 51 at
  0.178..0.189, the eye meshes 26 / 50 span 0.159..0.183): one frenzy eye light each side, the 51 one hidden once the
  head breaks; the charge lights are XfB__m01_light_02 (groups 12, 16, 23, 24, 25). The frenzy arcs take 4U's 52 as GU
  51 (FRENZY_GROUP, cond-10 groups) and 4U's 51 as group 52 (tools/frenzy_arc.py HEAD_LIGHT), shown by frenzy.c
  s_head_light while part 0 is intact (GU 0x9d428(self, 0) == 0, 4U 0x94741c's pair; that GU's part 0 is his head is
  inferred). Stygian (em049: the same rows and class code 0x859920 with no em test) has it as 51 in his port arc
  (em057_01 groups 51 and 52), hidden once his head breaks.
- Seregios: no Apex hold of the flare in 4U's code (scale flare = scaleObj(this+0x8d88)+0xe4 from rageOn or two actions
  at vt77 0x8b4d1c, copied to the look bits at vt50 0x8b3bb0; per-region flares from motion flags vt91 0x8b5f48; em122's
  motions = em088's; the rage countdown 0x936664 / build-up 0x93674c test no Apex): his scales flare only when he
  enrages (an Apex rage lasts 3600 f, 0x93ef30). Rajang: the golden fur follows rage only; the one Apex test only skips
  a second material block, kept in GU (0xde5bcc). Deviljho, Gravios, Diablos, Tidal Najarala: no cond-7 row tied to
  Apex; their Apex code is behaviour.
- Diagnostics (bounded): `frenzy: <id> bgm state <ctl+0x1b92>, entry state <n> notice <n>, ctl+0x24 <n>, ch1 ...` on
  change (60 per monster); `frenzy: bgm play ...` (GU's stream requests, deduplicated, 60) while a frenzy monster lives;
  `frenzy: <id> 600 updates in <ms> ms: mean dt, speed, action starts move / attack / other, ground <units>` (real time
  from svcGetSystemTick, util.h systick shared with savefile.c; ground = the record's x / z path, steps over 300
  skipped; 60 per monster); `frenzy: <id> action c/n: speed ... x factor ...` (first 30 per monster); `is boss slot
  <n> (quest siege phase <n>)` at the spawn. frenzy_bgm's last answer resets at a spawn.
- Recomp's interpreter has no NEON widening ops: a vectorised s16 sum crashed it. module/build.py fails the build on
  any (llvm-objdump scan of the final ELF).

## Virus patches (addition)
The maintainer's decision (2026-12-07): frenzied and Apex monsters leave Gore Magala's lingering virus patches, as
the maintainer's 4U footage shows, with GU Gore's rule. This is an addition, not a port: 4U's patch class uShell035 is
created only by uEm028 (Gore, Shagaru, Chaotic Gore), and no 4U poster for a frenzied or Apex monster was found.
- First version (95032ed, replaced): GU Gore's family-01 kinds 8..11 (em071_00_shell01, laid in a line by his emitter
  em071_00_shell11). The maintainer's playtest: those are Gore's explosions, not the lingering patches.
- GU Gore's patch is no shell but a virus area of his own (C): 0xfc3764(Gore, slot, pos, angles, area, on_ground;
  s0 radius, s1 life) fills a 0x40-byte record of his work (+0xcac0: serial +0 (0xff free), area +1, pos +0x10,
  angles +0x20, radius +0x2c, life +0x30, effect +0x38; two slots taken in turn), registers it in one of the unit
  manager's two area slots (0x69f8c: GOT 0x1838bc0 -> 0x1851fe0, +0x25b4 / +0x25b8, shared by every monster) and
  posts code effect id 1001 = PEL u list 2 record 30 (em071_00_018) at the point: 0xfc3c64 maps 1000 + k through his
  table 0x16a84d4 (-1, 30, 31) to 0x6ff74 -> 0x53b500, request mode (+0x8) 2, flags 3, his attach model, his area.
  His update 0xfb199c counts the life down (timerDown, 1.0); 0xfb2490 ends it: 0x32a400(effect, 0), code id 1002 =
  record 31 at the point (mode 1), out of the manager (0x69fc8). His slot 16 (0xfb07b8) takes both records out.
- Where he lays them (C): 21 sites, in most of his attacks (0xfb61a4, 0xfba7b4 and others) at a point near his body
  with on_ground 1 (the point as given), radius / life 500 / 480 (7 sites), 400 / 240, 450 / 360, 280 / 360 ...; and at
  the end of his family-03 shells (em071_00_shell03, EmBase03; vt85 0xfc62dc -> 0xfc39b4: radius 400, life 600 (900
  for Shagaru), on_ground 0: the ground under the point from 500 above via 0x183ad0, none if it is more than 500
  below).
- The hunter (C): its tick 0x2a49c0 asks 0x6a008 whether it stands in a registered area of its map area (x / z within
  the radius, y within 100); then it sets +0x2850 bit 28 and, while its overcome bonus runs (+0x2990 > 0: 3600 f set
  by the overcome 0x2f58b4), that bonus runs down faster (0x2f4734). GU's area infects nobody itself; the bit's other
  readers were not traced (G).
- Hunter virus fields (C, GU 0x2f4648 = 4U 0xb24414): +0x2984 s16 gauge (0 clean, 1..100 infected, filled by the
  tick: +1 each time the +0x2994 timer runs out); at 100 the virus holds for +0x2988 frames (3600, 2880 with skill
  check 25); +0x298c / +0x298e the clear gauge and its max (the overcome 0x2f58b4 lowers +0x298c; at 0 the gauge and
  +0x2988 are cleared, +0x2990 = 3600, max + 20 up to 200). An infecting hit (attack slot +0x48 bit 27) writes the
  attack's status value (slot +80) to the hunter's +0x3246 (0x175ff4 at 0x176944); GU's hit apply 0x2f38f8 (=
  4U 0xb37fe0, which calls 0xb24414(player, 1) there) inlines 0x2f4648's seed (gauge 1, +0x298c = +0x298e, +0x2994 =
  108) when the gauge is 0 and neither +0x2988 nor +0x2990 runs, then an extra fill for 600 f (+0x2998, +0x29a0 =
  value / 2, +0x299c) and, during the bonus, +0x2990 -= 0.25 x value x k.
- Not the patch: family-01 kinds 12 / 13 (posted beside some of the areas, effects 31 / 30 of PEL c = cm200_040, no
  infect bit, HDS byte 0x1c 10), family-01 kinds 2..11 (eruptions and the line explosions), family 03 (the shells
  that lay an area at their end).
- Data (tools/frenzy_arc.py virus_patches): in every frenzy arc and every Apex arc, the same bytes: our PEL u
  effect\pel\em\em071_15u with GU's list-2 records 30 / 31 (same ids: the file is ours), their EFL em071_00_018 with
  every file it names, and our sound\pts\em\em071_15u, GU Gore's PTS em071_00u (his PEL's sound pair) with record 30's
  entry asking for request 0xffff (PATCH_SILENT) instead of his 208. No file ID: the module finds both by path hash
  (port.c port_resource). The builder asserts GU's table 0x16a84d4 and the module's hashes, types and record ids. A
  port's arc has no copy: its frenzied monster lays none unless another arc of the quest loaded it.
- Sound: GU's PTS entry (effect type 2, id 30, subclass 1, index 0, event 5, loop 82 f) loops request 208 from the bank
  of the monster that posted the effect (S from the PTS fields, the call not traced): in a frenzied or Apex fight
  possibly that monster's own 208 (Elderfrost's breath, Drilltusk's rock dig; none for Nightcloak or Tigrex). The
  maintainer heard Gore's hum, "way too loud" (2026-12-10). Now the PTS asks for none and the module plays Gore's hum
  itself (module/frenzy.c PATCH_SE, se4u_play_at): his request 208 (em071_vf_shell_territory, group 20 note 8) as our
  request 208 in core's se4u bank (tools/se4u.py GU_SE), GU's words and wave bytes at -10 dB (his own -2 dB), at the
  patch's point, once at the lay and every 82 frames while it lives, only when a hunter is in its map area.
- Rule (module/frenzy.c patch_frame, stand-ins): when a category-7 action of a frenzied or Apex monster ends (the next
  action starts, not our start / overcome / Apex action, HP > 0), one area at its position on the ground (on_ground 0's
  search; none when it is more than 500 above), radius 500, life 480 (GU Gore's most common pair), effect from our PEL
  (module/efx.c efx_pel) with GU's request; at most one per FRZ_PATCH_GAP (20 s), one record per monster (s_area, GU's
  layout; a live one is ended first). The record leaves the manager at its end and at frenzy_dtor. Logs: `frenzy: <id>
  virus patch at <x> <y> <z> (area <a>), effect <e>, registered` (or `not registered: both manager slots taken`),
  `virus patch not laid: no ground within 500 below`, `virus patch not laid: no copy of its effects loaded`.
- Multiplayer: every machine runs the rule from the synced action changes and frenzy state (action message byte 19)
  and keeps its own manager, so an area acts on the hunters local to each machine. The gap timer runs per machine, so
  an area right at its end may be laid on one machine only (G). Untested in game, LDN untested.
- Infection (a second addition, the maintainer's decision of 2026-12-07: "stand in one, it infects you"): our areas
  (not Gore's) infect a clean hunter. module/frenzy.c patch_infect, every frame while an area of ours lives: the
  local hunter ([[0x2126f48]+0x58]) with gauge 0, in the area by 0x6a008's own test on our record (map area, y within
  100, x / z within the radius; registered in the manager or not), past the tick's gate (hunter vt 0x270 == 0) gets
  GU's 0x2f4648(hunter, 1): the seed an infecting hit gives, without the hit's extra fill (no attack, no status
  value). Once per area: a hunter cured inside it is not infected again by it. Nothing while the virus holds or the
  overcome bonus runs (0x2f4648's own guards, as a hit's seed). The fill follows from the fields as after a hit (C:
  the tick), the HUD icon too (S: the gauge's readers were not traced). Multiplayer: each machine infects only its local hunter (each machine has the area, above); that the
  virus state of a hunter belongs to its own machine is assumed (S), not traced. Log: `frenzy: <id> virus patch
  infected the local hunter`. Untested in game.

## Music
### 4U
- Files (4U ROM sound/bgm): sound/bgm/battle/bgm_bat.stq sequence 38 = wav/bgm_Perfect (the Apex battle theme, -3.1
  dB, 68.4 s, loop from 3.8 s); sound/bgm/common/bgm_com.stq sequence 14 = wav/bgm_VirusFind_loop (0.0 dB, 9.1 s, loop
  4.6..9.1 s), sequence 21 = bgm_Perfect_loop (-1.5 dB, 6.7 s, loop from 4.1 s), sequence 10 = bgm_Find_loop (the
  normal spotted loop). There is no frenzy battle theme in bgm_bat. Jingle-bank requests 19 / 20 are the short stings
  module/se4u.c plays.
- Where 4U switches (sound control 0xfccd6c; the monster scan 0x308744, the BGM state machine 0x3056bc = GU 0x4e51c8):
  every frame the scan walks the monsters in the hunter's area that are in combat and fixes three slots by the **pose
  byte W+0x790d**: +0x177f = a monster with pose 2 (the fake-sleep lie-down of the first frenzy) -> com 14
  bgm_VirusFind_loop (kind 8, channel 2) instead of the battle theme, cleared when the pose leaves 2 (the rise sets 3);
  +0x1785 = pose 7 (the Apex fake sleep) -> com 21 bgm_Perfect_loop; +0x1784 = pose 8 (slot + 2) / 9 (slot) -> bat 38
  bgm_Perfect as the battle theme while it holds; pose 0 at a weakening clears it and the normal theme returns (state
  machine case 10 / the 0x1784 block). A frenzied monster (pose 4) gets the normal battle theme: the theme selector
  0x30e16c has no frenzy test. Several monsters: the Apex slot wins over the battle theme; otherwise the monster whose
  sequence has the higher priority byte (+0x18) plays (0x308744's local max), as GU's 0x4e4224.
- First notice: jingle 19 instead of the normal jingle 9 when the noticed monster is frenzied (0x93731c), 20 when it is
  Apex once (W+0x545) and in the Apex slot (flags +0x1787 / +0x1837 / +0x1786, queued by 0x3056bc). The jingles play
  beside the music; state 1 starts com 10 bgm_Find_loop at once and holds 6.5 s, state 4 waits 0.5 s (x the frame-rate
  constant +0x2c, 30 as GU's units, inferred). At alert 2 the scan drops the Apex slot +0x1784 while the Perfect has
  not started (+0x1834 == 0): an Apex watching the hunter gets the normal spotted loop, the Perfect only at alert 1
  (pose 9 -> entry 6 -> state 10).

### GU
- 0x4e51c8's tail re-selects the battle theme of the playing monster every frame (0x4e60d4, hooks bgm_select_a..d)
  and, when (slot, id) differs from the playing one, stops it (0x4e3184) and starts the new one, so an answer of
  module/bgm.c that changes mid-fight switches the music (Gogmazios' phase 2 works so).
- GU's discovery code 0x4e4224 keeps a 4U leftover: at a notice it stores entry state 6 instead of 5 when
  statusBit(0x20) is set (0x4e44f4), and only state 5 runs the theme selection, so an Apex at its notice gets no theme
  pick (inferred: the state machine handles no state 6). GU's own special-state theme is the Deviant one, chosen once
  by the variant byte (variant 4 -> bgm_Find_Named com 0xe, bgm_em_Named 0x1f6): GU reused 4U's com id 0xe
  (VirusFind) for it.
- After the scan its caller (0x4e24f0..0x4e2560) takes the highest entry state and sets the music state ctl+0x1b92
  (entry 2 -> 6, 3 -> 4, 4 -> 1, 5 -> 7, 6 -> 10). Alert 2 gives entry 3 / 4 at the first notice, 2 later; alert 1 gives
  5. A first notice at alert 2: entry 4 -> music state 1: wait 708 (30ths of a second; state 2 starts bgm_Find_loop 0x15
  on channel 1 once under 480, i.e. after 7.6 s, 0x4e53a8 / 0x4e5480 / 0x4e5584: only with ctl+0x24 != 0 and channel 1
  idle, ctl+0x1ab0 == 0), then state 3 (the loop while the entry holds); at alert 1 entry 3 -> state 4: wait 228, then
  the battle theme. Both waits cover GU's discovery sting (com 10 / 0xe on channel 4, ctl+0x1b9d). An entry in state 1
  blocks the mapping, so engaging during the wait cannot start the theme early. The theme picker (and frenzy_bgm) runs
  only at entry 5 / music 7 = alert 1, on every map. Nothing in the sound control tests stage 26 (arena mode ctl+0x1b90
  = 2 only for 9 / 10 / 15; area stream id = area number). GU itself promotes alert 2 to 1 for its em types 12, 13,
  33, 38, 50, 58, 72, 84, 87, 88 (0x4e4d38).

### Port
- shared/frenzy/tools/bgm_frenzy.py (frenzy step `bgm`) converts 4U com 14 VirusFind_loop, bat 38 Perfect, com 21
  Perfect_loop and com 10 bgm_Find_loop (tools/snd_bgm.py: 4U loop points, 4U dB + the anchor median -1.48 dB = -1.48 /
  -4.58 / -2.98 dB, Find_loop -1.0 dB; priority 120 > GU's 110 maximum) into mhgu_de\bgm_frenzy.stqr + opus streams,
  sequences 0x906 / 0x907 / 0x908 / 0x909 (allocations.toml [[shared]] frenzy bgm_ids). One owner, the frenzy package,
  for all: the apex package requires it, Apex is the frenzy engine's state, one STQR means one loader and one lookup,
  and the two Perfect streams are about 0.9 MB on a 450 MB package. Loaded loose by frenzy.c (rSoundStreamRequest DTI
  0x2125d40: its ctor 0xb6d86c) at the first monster with a frenzy state, kept (`frenzy: bgm STQR mhgu_de\bgm_frenzy ->
  <non-zero>` once per session; `NOT installed` = no frenzy package).
- module/bgm.c answers frenzy_bgm() first in its theme pick: pose 8 / 9 -> Perfect, 7 -> Perfect_loop, 2 ->
  VirusFind_loop, among the engine's monsters alive, in the player's area (unit+0x1054 == playerArea() 0x4971c) and
  alert 1 / 2 (rec+0x2c0), = GU 0x4e4224's own tests; pose 4 keeps the normal theme. bgm_stqr_c points the lookups of
  0x906..0x909 at that STQR. Word patch 0x4e44f4 `bl statusBit` -> `mov r0, #0` (state 5 for an Apex notice, so its
  theme is picked). The switch back after a weakening (pose 0) or an overcome is GU's own per-frame re-selection.
- First-notice jingle: hook frenzy_notice 0x4e4ef4 (r6 the unit, the store of the sting flag ctl+0x1b9d next):
  frenzied -> 19, Apex once at pose 8 / 9 -> 20 (4U 0x308744), GU's sting not raised (`first notice: 4U jingle 19 /
  20`).
- Notice waits: hooks frenzy_wait_find 0x4e539c / frenzy_wait_fight 0x4e5520 (the state machine's stores of 708 / 228,
  r1, r4 = ctl): where frenzy_notice replaced GU's sting for that unit, 4U's 195 / 15 (6.5 s / 0.5 s); log `frenzy:
  notice wait 708 -> 4U's 195`. Ruled out: promoting alert 2 to 1 at pose 8 / 9 / 7 / 2 (frenzy_alert, hook
  0x4e4d2c): it started the Perfect while the Apex only watched; and GU's full waits: silence after the shorter 4U
  jingle.
- 4U's spotted loop: bgm.c bgm_play_c turns GU's kind-2 request of 0x15 for one of the engine's monsters' units
  (frenzy_find_loop, sp4 = the unit key) into 0x909 (`frenzy: bgm play ch 1 kind 2 slot 0 id 909`).
- Expected logs: frenzy fake sleep `frenzy: bgm VirusFind_loop (pose 2)`, the normal theme again at the rise (SE 231 +
  jingle 19); Apex fake sleep (1065, state 22): `start Apex first chain step 0 ... pose 6`, `wait 300 f, pose 7`, `step 1
  ... pose 8`, `Apex (action)`, `start effect MEF 1027`, `se4u: SE 432`, `se4u: SE 20 jingle`, `step 2 ... pose 9`,
  `frenzy: bgm Perfect_loop (pose 7)`, `frenzy: bgm Perfect (pose 8 / 9)` with `bgm stqr` lookups of 907; after a
  weakening `frenzy: bgm none: the normal theme`. A later Apex: `start Apex chain step 0 ... pose 9`.
- Verified in game: the frenzy fake sleep with VirusFind_loop, the normal theme back, jingle 19 and the overcome MEF
  1031 (10342); the notice jingle, 4U's spotted loop at once and the Perfect at alert 1 on Battlequarters and Sunken
  Hollow.

## Look
### Specular (Lv1 / Lv2)
- Lv1 entries animate only the albedo colour on most species; the Lv2 entries of 7 of the 8 Apex species (all but
  Najarala; also Lv1 of Khezu, Gravios, Seregios and em019_00) also animate fMaterialStdSpecular: Diablos magenta at w
  0.3, Tigrex red-orange at w 1.0, and the _to_Normal entries white at w 0.5 / 1.0. 4U Lv1 / Lv2 specular entries exist
  only on 4U em011, 019, 036, 040, 042, 048, 088, 099, 107 (no port's 4U em). GU's $Globals.fSpecularColor .w is the
  specular **exponent** (GU em007_00 body 0.2 grey at 20, em032_00 16, em077_00 50); the track's fourth float lands on
  GU's fShininess (float 47: $Globals layout). Ruled out: writing (r w, g w, b w, w) as is (a matte purple film: Apex
  Diablos' magenta sheen with exponent 0.3 over his whole body, a grey one at 0.5 after a weakening).
- tools/mrl_anim.py specular_relative, used by tools/frenzy_arc.py only (gu_entries extra=, per GU material: its static
  $Globals.fSpecularColor and fShininess, the 4U material's static fMaterialStdSpecular rgb x w as the normal value):
  GU rgb x (4U rgb x w) / (4U Normal rgb x w), keeping GU's exponent, so the _to_Normal entries give GU's own value
  back. Shipped output: frenzy em003_15 (Khezu), em005_15 (Gravios), em019_15 (Daimyo), em077_15 (Seregios) and the
  Apex arcs em005/007/023/032/043/057/077_03 changed, only their MRL; Apex Najarala em068_03, the other 25 frenzy arcs,
  Black Diablos and Blue Yian Kut-Ku byte-identical (sha256 before / after). Values, end key of Normal_to_VirusLv2
  (rgb, exponent): Apex Diablos body / wing before (0.3, 0, 0.3), 0.3 -> after (0.12, 0, 0.12), 20; VirusLv2_to_Normal
  ends on (0.5 grey, 0.5) before, GU's own (0.2 grey, 20) after. Apex Tigrex body before (1, 0.15, 0), 1.0 -> after
  (0.26, 0.039, 0), 16 (GU 0.26 / 0.26 / 0.14); wing (0.1, 0.015, 0), 16. Verified in game (the Apex sheen).
- The Apex purple seen in game is both the aura particles (PEL 4030 = 4U MEF 1030) and this skin shine.

### Eyes and glows
- 4U's red: the frenzy eye mesh of group 50 (shown under cond 10, the normal eye's group hidden on 18 species). Its
  material is the eye's own unlit CBMaterialStd (diffuse 0, emission 1: texel x 1, no light; Seregios 2.0, Kecha Wacha
  0.6, specular 1 on Kecha Wacha and the Seltas Queen) and its UVs sit on a red frenzy eye painted in the eye atlas:
  Brachydios em044 mesh 31 -> em044_01_BM (167, 13, 11), peaks 246; Diablos em099 mesh 12 -> em099_01_BM (148, 24, 13),
  peaks 255 (the red eye at u 0.39, 1 - v 0.68; the normal eye's pink one at the top); also Rathian (158, 22, 10),
  Basarios (233, 27, 7), Gravios (208, 9, 3), Yian Garuga (217, 26, 25), Cephadrome (244, 50, 14), Tetsucabra magenta
  (108, 10, 59), ... The add glows are dim red additive (Diablos m02_add (26, 3, 10), peaks 81, constant 1.0;
  Brachydios' veins x 1.8). No vertex colours (36-byte skinned formats), no material animation on these meshes, no red
  in the aura EFLs (their 8 emitters' colour words: brown, purple, yellow, orange; 4U posts elements 0..2). No eye
  trail found in 4U's frenzy MEF / EFL / material data (1020..1025 are the plain rage effects, 0x91a704).
- Texture rows: both games sample the decoded image at row 1 - v4 = GU v (checked on Diablos' atlas: the mesh's u / 1 -
  v lands on the red eye; Tetsucabra's normal eye then reads teal in both games). Ruled out: sampling 4U textures at row
  v (it gave "dark brown / grey frenzy eyes").
- Which species: the red frenzy eyeball exists on the 18 species whose plain eye 4U hides (s_look) and on Congalala,
  Kecha Wacha, Seltas, Seltas Queen and the Desert pair (drawn beside the plain eye). Tigrex and Deviljho have none:
  their frenzy layer is a dim static additive glow (4U texel x 1.8 / x 1.0, no material animation on any 'vir'
  material). The bright red around Deviljho's eye in 4U matches his RAGE material m02_body_k (4U animates its constant
  alpha 0 -> 1 on rage; GU keeps the same mesh and does the same) (inferred).
- Occlusion: 4U hides the normal eye under cond 10 (mode 0) where s_look does (Rathian / Rathalos 9, Basarios 9,
  Diablos 5, Kut-Ku 4, Gypceros 7, the dromes 3, Garuga 11, Rajang 14, Zinogre 26, Lagombi 4, Brachydios 19,
  Tetsucabra / Zamtrios 1, Najarala 10, Seregios 2: each the GU group of the mesh coplanar with the frenzy eye).
  Gravios' 4U row hides group 9, a 64-vertex body mesh, not his eye (group 19); Congalala, Kecha Wacha, Seltas, Seltas
  Queen and the Desert pair have no hide row: 4U draws their normal and frenzy eyes together, coplanar, as the port
  does. In the GU-native arcs the frenzy eye lies ~4e-5 of the cube side (one s16 step) from GU's own eye (quantization
  of 4U's positions vs GU's), in the ports at the same positions; both eye materials DSZTestWrite, the frenzy one drawn
  after (equal depth decided by GU's depth function, not traced; a near-coplanar pair may z-fight).
- Visibility is not a cause: GU's draw reads the same words (rec+0x110) that Gogmazios' tar groups use; the log shows
  groups 50 / 51 on through the frame and the plain eye hidden (Apex Seregios hide 2, Apex Diablos hide 5). The overlay
  mesh records match GU's own (drawMode 0xEFFF, format 0x14D40022 as Capcom's add_const meshes, LOD 255, unique mesh
  numbers, envelopes consistent) and every texture they name is in the arc. GU's parts frame 0xae3e8 returns at once
  while the unit manager's (GOT 0x1838bc0 -> 0x1851fe0) +0x2a2c bit 1 (value 2) is clear: set by the scene state
  machine 0x5d74 at its step 15 (0x7244, [r7+0xc8] = 15), cleared by the manager resets 0x5b3e4 / 0x5b428 (bic
  0x40000003) and inits 0x5a18c / 0x5a2e4 (inferred: a "quest running" flag). While clear, GU's own parts states are not
  applied either and the bits keep their last values. Logs: frenzy_look `groups 50 / 51 shown, extra show .. hide ..
  (visibility word a after GU's parts states, b now; words x y)` (groups 50 / 51 = word 1 bits 18 / 19) and frenzy_frame
  `group 50 bit at the next update: 1 (kept through the frame)` / `0 (cleared again ...)`.
- Materials: the converted frenzy eye copies GU's eye material of the species, whose constants are GU's eye's: on
  Diablos the same self-lit values (diffuse 0, emission 1, specular 0, so the red albedo bound as its specular map does
  nothing), on Yian Kut-Ku diffuse 1 / emission 0.5. Ruled out: "the FLighting feature makes GU's eyes lit" (their
  constants do or don't). Read from the built arcs at the converted meshes' own UVs: Brachydios em063_15 eye on GU's own
  em063_00_BM (117, 6, 5), peaks 231, constant-output material; Diablos em007_15 eye_frenzy on 4U's texture (88, 16,
  6), peaks 255, GU's eye shader with fEmissionColor 1; Tetsucabra (127, 3, 72).
- GU's atlas is not 4U's under several overlays (texels at the meshes' own UVs, port vs 4U, p90): Yian Kut-Ku's frenzy
  eye beige (210, 155, 140) vs 4U red (179, 10, 5); Khezu's overlay near-white (186, 184, 180) vs 4U dark purple (42,
  27, 126) (an additive white sheet over 571 vertices); Deviljho's overlays black (6, 0, 0) vs 4U dark red (74, 14,
  34). GU_ATLAS / ON_GU_MATERIAL chose GU's texture by correlation, which ignores brightness and hue. Matching:
  Seregios, Rajang, Seltas Queen, and every species already on 4U's own texture (Tigrex, Diablos). Expected looks: Khezu
  a dark purple vein glow (no white sheet), Deviljho a dark red vein glow, Zinogre both eyes lit (one going out when his
  head breaks).
- Verified in game: Seregios' red frenzy eye (Apex Seregios 11383). The ports' lit m01_add (Black Gravios, Shrouded)
  stay a separate proposal (one 4U material for normal and frenzy meshes there).

## Map lighting for monsters (every ported map)
- 4U lights monsters with a camera light in every area checked (m19a03d, m02a04d): uCameraLight "CameraLight" mGroup
  0xF001 (bit 0 = the monsters' group 1), colour 1.0, balance -0.8, plus CameraLight-PL (0xF00, 0.2) for the hunters.
  uCameraLight is a uInfiniteLight (same vt10 0x362878); its vt9 0x2be700 sets mDir every frame = normalize(eye +0x40 -
  target +0x60) of the current camera (*(0x105729c)+0x1c). 4U's balance (4U uLight_vt10 0x9575b4 building the 3DS light
  registers): k = 1 - |b| / 2, specular0 = specular1 = (1 - b) k / 2 x colour, diffuse = (1 + b) k / 2 x colour,
  ambient 0, so the camera light (b -0.8) = specular 0.54 / diffuse 0.06: a highlight from the viewer. 4U has no
  StableShadow. 4U's mDir points at the sun, as GU's (m19 MhFilter mSunPos (-24000, 24000, 25000) = base01's mDir).
- GU has no camera-light class (stage4u2gu STAGE_LIGHTS notes); for the terrain its fill went into AmbientLight (issue
  7).
- GU lights: uInfiniteLight properties (0x9234c4 + uLight 0x9228b0): mGroup +0x34, mBalance +0x38, ShadowGroup0 +0x3c,
  ShadowGroup1 +0x40 (constants +0x6c / +0x7c), mMode +0x44, mColor +0x50, mDir +0x3c0; mAttr = the low byte of +0x30
  (setter 0x92289c: bit 2 negates the colour, bit 4 makes vt10 turn mDir by the camera's matrix). uInfiniteLight_vt10
  0x923650: mMode picks the shader function (+0x360, MT hash = jamcrc(name) top 20 bits): 0 / unset FInfiniteLight, 1
  FInfiniteLightD, 2 FInfiniteLightS, 3 FInfiniteLightB; with the global flag (*0x1838d64)+0x318 set, GU draws every
  mode with B: mode 0 = colour x 1, w 1 (plain Lambert, mBalance unused); 3 = colour x (1 - |b| / 2), w = b + 1. GU's own
  filters leave EM01 / EM02 at mode 0 in 96 of 196 (Fortress included). EM01's ShadowGroup0 1.0 = the sun is masked by
  the shadow map. With mAttr 0x10, vt10 turns mDir by the current camera's vt19 matrix (camera = (*0x2126504)+0x54,
  eye at +0x40); uQuestCamera_vt19 0x1c33c = look-at 0x7c5e4c (eye +0x40, target +0x60, up +0x50), whose third column
  is normalize(eye - target), so mDir (0, 0, 1) with mAttr 0x10 = 4U's camera-light direction. GU's filters already put
  mAttr tracks on infinite lights (25 objects, value 8).
- Light lists: 0xbd0dac is the per-model AMBIENT (hemisphere lights -> spherical-harmonic ambient, the first
  group-matching ambient light -> env cube / colour; it takes a light when light mGroup & the model's group mask != 0,
  its +0xe view mask matches and +0x30 bit 1 is set). The direct lights: 0xbd2adc -> gatherer 0xbd25bc (group, view
  mask, Draw, technique set), capped by the model's mMaxLightNum (accessors 0x890814 / 0x890820: model +0x108 bits
  25..28, passed by every model draw, e.g. 0x8935c4 / 0x893bdc; one spawner sets it from a global, 0xa956a0:
  (*0x21268b4)+0x124 & 15), then sorted (shadow-casting lights first, then technique); the first gets the shadow pass.
  An infinite light with attr bit 1 is left out of the direct list (vt10). The Apex Tigrex has light group mask 1 and
  mMaxLightNum 8 on Battlequarters and Sunken Hollow.
- Shadow: uStableShadow_vt10 0x975758: with mTargetLightEnable +0x70 set and mpTargetLight +0x6c an infinite light,
  mLightDir +0x160 = the target's mDir +0x3c0 every update (uLightSpaceShadow_vt10 0x9731b4 the same). GU keeps
  EM01.mDir == PL01.mDir in 113 of its 120 filters (7 differ by 9..76 deg); the ported maps broke it (EM01 = 4U's sun,
  PL01 = the GU host's: Battlequarters 54 / 61 deg, Sunken Hollow 7..84, Heaven's Mount 53..93, Speartip 44).
- Built (tools/stage4u2gu.py port_filter, every ported map: Battlequarters' alias, Sunken Hollow, Heaven's Mount,
  Speartip; data only, no core code, no light added): sun_shadow = the StableShadow's target light (PL01) takes EM01's
  mDir (4U's sun); camera_light = where 4U's area has a CameraLight (every m02 / m05 / m08 / m19 area), EM02 takes its
  Draw / colour 1.0 / balance -0.8, mMode 3, mAttr 0x10, mDir (0, 0, 1), ShadowGroup0 0; missing mMode / mAttr tracks
  are copies of the filter's own uLight ones (property types 0xa / 6 on every light class) inserted by tools/sdl.py
  insert_track (track parents and classrefs renumbered). GU's ground fill from below (EM02) goes, which 4U never had.
  Packages: battlequarters 1.1.0 and sunken_hollow 0.4.3 extended, heavens_mount 1.1.3, speartip_crag 1.0.3. Verified
  in game: Sunken Hollow's monsters right, Dalamadur's skin normal, hunters lit as before.
- Ruled out: an added CAM01 light (a clone of EM01 with 4U's values, aimed by a core hook on uInfiniteLight_vt10): the
  aim hook never ran (it read 0x184d750, GU's camera manager, not the uCamera), and the extra light made Sunken Hollow's
  monsters dark and brought Dalamadur's checkered skin back (the symptom Speartip Crag showed while EM02 was off):
  inferred that a 3rd direct light for monsters takes a slot of GU's own.
- **Battlequarters' dark parts and missing Apex sheen**: the light set is the same on both maps (EM01 1.0, EM02 = the
  camera light, EM03 hemisphere 0.6 top / 0.09-0.11 bottom on Battlequarters; EM01 2.0, the same EM02, EM03 0.05 /
  0.455 on Sunken Hollow; the ambient light is group 4 on both, so the monster takes GU's default ambient / cube; the
  model's named draw attributes equal). Cause: the skin shine and the lit skin both come from EM01 (sun diffuse +
  specular), masked by the shadow map, and tools/stage4u2gu.py ALIAS_MODELS merged 4U's sky dome m19a03d-sky00 (area 1:
  m19a01d-sky00) into the main stage model: a closed 50-triangle box, +-35000 wide, 13644 high. Stage geometry casts
  into GU's StableShadow (mDClipEnable 0: casters outside the depth range still count, inferred). A ray cast through 4U's
  meshes (from four arena points, toward 4U's sun, the Fortress' PL01 and straight up) hits the dome every time at
  13300..21700 units, area 1 likewise; c04 (the open scenery ring) and the arena mesh do not close it. So the monsters
  were always in shadow. 4U draws the dome as a uBaseModel (class 0x45a468ee, mDrawMode 1, from m19a03d-f /
  m19a01d-sky); the other ported maps ship their skies and Sunken Hollow's closed backdrop spheres that way. Fix:
  SKY_MODELS (tools/stage4u2gu.py): the dome is no longer merged; 4U's own sky object, with its 4U tracks, is copied into
  the area set scheduler (tools/sdl.py copy_object), its model shipped as a set prop. The arena's main model now ends
  at y 6327. Battlequarters 1.1.0 extended. Not yet verified in game.
- Battlequarters keeps the Fortress' fog (type 5 exponential, density 0.4 x 5.5, colour 0.22 / 0.25 / 0.38), Sunken
  Hollow a linear one; effects and monsters are fogged. AmbientLight + env cube are still the Fortress' (STAGE_LIGHTS
  off).

## Battlequarters quests
- Three Apex quests run on the Battlequarters alias (questData stage 26): 11383 (Apex Seregios), 11385 (Apex Rajang),
  11392 (Apex Tigrex). On stage 26 a fortress HP of 0 fails the quest at once (the frenzy quest builder took its G4
  template's questPlus_0000: fortress HP 0 / 0, no Dragonator); the Gogmazios builder's bq_plus ships 600 / 600,
  Dragonator usable at once, reuse 600 s (monsters/gogmazios/tools/build_gog_quest.py). The boss must spawn in alias
  area 2 (4U m19's areas a00 / a01 / a03 = the alias' 0 / 1 / 2; maps/battlequarters/package.toml maprec; Gogmazios'
  builder: 4U area byte 3 = alias area 2, BQ_AREA); area 3 does not exist on the alias.
- The Battlequarters gimmick drivers (monsters/gogmazios/module/stage_*.c: 4U's Dragonator, doors / wall, cart loop,
  Demolisher, floor cannons) tested stage_alias_active(), true for Gogmazios' two quests only; without them GU's
  Fortress logic runs on the alias (4 spears, a Dragonator waiting for a siege phase, GU's linear rail). 4U's own
  conditions: the Dragonator for every quest (0x6b0ce0, reuse 10 min), the doors / wall trigger for every quest
  (0x6b70cc: first large monster's HP <= 40 % after 10 min), the floor cannons only with em 89 in the quest (0x6aa2d0 /
  0x6aa550).
- Board name: the map had none (out/port_monsters.c: port_stages battlequarters board_name 0), so its quests showed
  GU's "Fortress"; Sunken Hollow carries its own ([[map]] + [map.append] stage_name). Speartip Crag has the same gap
  (board_name 0).
- Verified in game: 11392 runs, the boards say "Battlequarters", the Dragonator works from the start, no floor
  cannons, the boss in the arena.
- Speed: no stage term in the speed slot 218 (0xc0528) or frenzy_speed_act; GU's seven stage-26 tests touch no
  movement (inferred). Measured: 600 updates in ~5000 ms on both maps, mean dt 500/1000, speed 1000 -> 1300 -> 1400 /
  1000 and a similar action mix and ground per window on both maps: no slowness (quest siege phase 1 on Battlequarters,
  0 on Sunken Hollow).

## Ports (list B)
- Every port's arc carries the aura and start records (frenzy_arc.add_aura); Black Gravios and Tigerstripe also get
  the Lv1 tint entries (the other 6 had them). All 8 keep their group-50 meshes, hidden by the base parts state; the
  MRL Virus entries are kept except in Black Gravios and Tigerstripe Zamtrios (their builders convert no MRL
  animations); Shrouded Nerscylla's GU slot 132 re-hides group 50 every frame.
- Engine rows: SPECIES (frenzy4u.py), s_aura, s_quests for the ports' own bosses and their GU-native partners (10778
  em057 2, 1024 em077 1, 10780 em005 2, 11140 em076 1, 11373 em017 1).
- Intruder states (4U): 10805 Apex Rajang 20 (Desert Seltas ships it as GU Rajang until the apex package); 10821
  (Tigerstripe: Plum Daimyo Hermitaur / Pink Rathian / Rajang, all 1); 10822 (Lagombi 1, Red Khezu 1, Rajang 1); 10902
  (Cephadrome 1, Daimyo 1, Tigerstripe 1); 10923 (Iodrome 1, Azure Rathalos 1, Apex Seregios 20); 10930 (Congalala 1,
  Rathian 1, Rajang 1); 10830 (Plum Daimyo Hermitaur 50, Rathian 40, Rajang 10: all 1). Restored (tools/quest4u.py
  intruders_gu, frenzy.c rows by slot): 11368 Lagombi / Rajang, 11370 Cephadrome / Daimyo, 11430 Iodrome, 11427
  Congalala / Rathian / Rajang, 11376 Rathian / Rajang (GU q11308 slot 2 / q11303 slot 3 rows; 30 % -> 15 %), with 4U's
  weights, chance and timing. Board icons (quest4u.board_icons): GU's intruder icon 106 once, after the boss icons and
  the OUTBREAK icon (4U's DANGER 84 place), on every port / frenzy quest with intruders. Left out: Red Khezu and Azure
  Rathalos (not in GU). Tigerstripe in 11370 (another package's monster) is added by the core since 4.0.0
  (allocations.toml guest_add, frenzy.c row slot 5; its fixed save slot 106 kept out of the quest's leases, save.c
  slot_free).
  GU's pick (0x3ab588) spreads the weight of a left-out entry over the others in proportion (4U: that share brings
  none).
- Open: overcome scripts for the dromes, Najarala, Tidal, Lagombi (script types 9 / 38 / 52 not decoded); the airborne
  / hanging overcomes (10/226, 10/227) and Zamtrios' ice form; the roar's attack and plain roar effect; GU Congalala's
  group-51 vein mesh draws in 4U under state bit 4096 (cond 7), not cond 10, but the engine shows it while frenzied.

## Black Diablos and Blue Yian Kut-Ku (PR #60's ports)
Both are built on GU's own model (Black Diablos 0x207 = Diablos variant 2 on uEm007_00, 4U em100 on uEm099; Blue Yian
Kut-Ku 0x108 = Kut-Ku variant 1 on uEm008_00, 4U em008 on uEm007), so their frenzy layer is the frenzy package's GU
Diablos / Kut-Ku code run on their own 4U em (frenzy_model() in each arc builder: frenzy_arc.build with SPECIES /
EFFECT_FAMILY pointed at em100 / em008). em100's frenzy tint entries and frenzy-mesh textures (eye em100_01_BM, glow
em100_04_BM) differ from em099's; em008's tint equals em007's, his eye and veins draw on GU's body texture, so in his
colours. Aura and start records: 4U MEF em099_0 / em007_0 (shipped in em100.arc / em008.arc); Black Diablos gets his
own PEL u em007_02u (field 17, file ID 0x10ccd; it shared GU's em007_00u), Blue had his own (em008_01u).
- Engine rows: SPECIES 0x207 (100, 0xff8708), 0x108 (8, 0xfd3010) (uEm099 0x8d324c / uEm007 0x6f4cbc 10/217 take no
  em test, disp4u.py); s_start = Diablos' / Kut-Ku's (em100_cmd group 16 = em099_cmd's, em008.arc ships em007_cmd;
  inferred: no em test in those actions); s_aura {0x207, 3, 40 20 30 40}, {0x108, 3, 40 20 30 40} (1015 on joint 4);
  s_look hide 5 / 4 (4U rows = em099's / em007's).
- 11380 (4U m11011): spawn byte +0xF Seregios 1, Black Diablos 1, Rajang 3 (the 4U quest file): s_quests rows, the
  OUTBREAK board icon, Black Diablos requires "frenzy" (Seregios / Rajang arcs). 11378 (m10921): only its Brute Tigrex
  intruder is frenzied, left out with him. Blue Yian Kut-Ku: no fixed 4U quest frenzies him (only Guild Quests); his
  layer shows with a test row (TEST_FRENZY's 10629 row style: a quest ID with 0x108 in s_quests; 11255).

## Packaging
- The 29 GU-native frenzy arcs (em0NN_15.arc) and the GU-native frenzy quests ship in one optional "frenzy" package
  with its own installer card; core stays small. shared/frenzy (package.toml kind "utility", build.py step `arcs`:
  tools/frenzy_arc.py per species into shared/frenzy/romfs/nativeNX/arc/enemy/emNNN_15.arc, ~450 MB). tools/release.py
  zips it as shared-frenzy-<v>.zip; the installer reads the kind as Utility (installer/core/src/manifest.rs): installed
  only with a package whose `requires` names it (tools/alloc.py accepts map and shared packages there).
- Port packages whose quests have a frenzied GU-native boss require "frenzy" (Stygian, Black Gravios, Desert Seltas,
  Black Diablos). Without its arc such a quest stays unavailable (port.c port_quest_present -> frenzy_quest_ready, as a
  missing map keeps a monster's quests off the board), and the arc request keeps GU's arc (no missing file is opened: a
  guest without the package in a host's quest).

## Frenzy quests
Scan of all 620 4U quests (500 ROM, 120 DLC; table in dump/frenzy_quests.csv, gitignored): 46 frenzy quests in scope,
17 Apex, 28 with frenzy only on a random intruder, 35 out of scope. Preset-gear flag = header +0xA2 bit 0x04
(inferred: the 14 Training quests, the 16 Grudge Matches, the 24 DLC 61xxx challenges, nothing else).
- Left out: the preset-gear DLC challenges (61102, 61104, 61206, 61207), like the Grudge Matches; the 7 LR quests whose
  species has no GU LR quest (506, 514, 605, 610, 10320, 10321, 10324).
- Moved to High Rank (the maintainer, 2026-12-04): 615 (GU 430) and 10319 (GU 10235), Tetsucabra + Zamtrios, whose
  Zamtrios GU has in High Rank only (the rule above had checked the Tetsucabra alone). Village ★6 High Rank and hub
  ★6, GU's first boards with Zamtrios in a multi quest; rewards GU's High Rank rows of both species
  (build_frenzy_quest.py QUESTS rem_from / rem_sub).
- Intruder-only frenzy: restored only in the shipped port quests (10805, 10821, 10822, 10902, 10923, 10930); no quest
  added for an intruder alone.
- 2628 (Caravaneer's finale: Furious Rajang + frenzied Zinogre + Shagaru Magala): a hard HR multi-boss quest. 62201
  (Congalala, wound / break objective) and 62203 (Deviljho) bonus DLC quests: ported.
- Built in the frenzy package (27): 513, 517, 603, 606, 615, 616, 620, 622, 908, 909, 910, 2628, 10319, 10322, 10323,
  10522, 10528, 10529, 10530, 10618, 10827, 60001, 60121, 60142, 60242, 62201, 62203. Plus m10830 (Tigerstripe package,
  11376). GU IDs used in testing include village Low Rank 431 (4U 513), village ★10 1060 / 1061 / 1063 (4U 908 / 909 /
  910: "suppress the frenzy N times", subquest type 14) and 1064 (4U 2628), hub High Rank 10342 (Tigrex), Heaven's
  Mount 10343 (Zinogre), G rank 11257 (two Zamtrios), 11258 (Congalala tail), 11377 (Deviljho), 646 (Zinogre).
  Heaven's Mount quests (620, 622, 10323, 10528, 10529, 10530, 60001, 60142) require heavens_mount and need area data
  for their GU-native bosses on m30 (in the frenzy arc). Subquest 0x2004 (610, 909, 60244) = topple while mounted = GU
  type 9.
- Sunken Hollow (frenzy / apex packages, although maps/sunken_hollow/notes/sunken-hollow.md lists them among its
  future quests; not verified in game): 525 = 4U m00609 (village 5 Low Rank, Gendrome 1 + Khezu 2, hunt all, wound
  Gendrome's head; rows 21/25/4 (4U 1.73 / 1.26 over m00408 on q522's) and 19/24/4 (Khezu: 4U ratio to the Gendrome,
  no GU village 5 record)), 11315 = 4U m10837 (G3, Nerscylla 1 + Tetsucabra 1, wound Tetsucabra's back = 3; rows
  61/94/86 and 58/97/86 on q11348's multi rows), both frenzy package with map = "sunken_hollow" (the package requires
  it; module/port.c port_tour_present keeps them off without the map); 11394 = 4U m11018 (apex package, G4, Apex Tigrex
  9, wound head; 89/111/87, 4U 1.09 / 1.44 over m60229 on q11405), apex_tigrex's, its map from allocations.toml
  quest_maps (module/port.c port_quest_stage; monsters/apex/notes/plan.md). No intruders in the three. Routes: every
  frenzied boss keeps GU's ID and registry manifest (the Apex shares its parent's area file IDs,
  emNNN_03_manifest.json fields 40..44), the frenzy arc only replaces the arc file, and area files resolve by manifest
  file ID through 0x152960 (port.c file_id_c -> route_c, by port_running_alias = the quest's map while its stage is 13),
  so they get the map's copies.
- Apex quests (apex package): 11392 Apex Tigrex (Battlequarters), 11382 Apex Seregios, 11390 Apex Deviljho, 11393 Apex
  Diablos, 1065 (village ★10: Apex Diablos + Seregios, Apex Deviljho intruder), 11383 / 11385 (Battlequarters), 11389,
  11394; Zenith Wyvern Gems 3079 / 3080, Twisted Stouthorn 3081 from Apex Diablos' horn. Port quests with Apex: 11453
  (Tidal: Apex Tidal while the apex package is installed), 11138 (Desert Seltas: Apex Rajang intruder), 11430 (Apex
  Seregios intruder).

## Load time (MHGU Recomp)
- frenzy_notice 0x4e4ef4 and the word patch 0x4e44f4 sit in sSoundControl's scan 0x4e4224 (3544 B), which runs every
  frame (inferred) and already had two hooks (seltas_mark, bgm_select_b): no new GU function touched; the hook's path
  runs only at a monster's first notice, the patch costs nothing. bgm.c's select / stqr hooks gain one call each
  (frenzy_bgm: a 16-entry loop only in a battle-theme pick; frenzy_bgm_stqr: one compare per sequence lookup). No hook
  on a town-load path. frenzy_frame loads the STQR once per session, at the first frenzy monster.
- quest_award_star (module/quest.c, mid hook 0x3b87ec in the clear-award counter 0x3b85d8; functions.tsv splits it,
  its only caller 0x6c02c8 in 0x6c02a4, reached only by a tail call from 0x6bd0fc at its state +0x1e0 == 4, whose only
  caller is 0x6bcc1c): one call of 0x3b85d8 per pass of that state (inferred: once per town arrival, after the save
  update), and the hook runs once per listed quest in it, about 1000..1500 times per call, each a range compare for a
  GU ID. So: one pass per town load, ~1500 trampoline calls, and the whole 0x3b85d8 in Recomp's interpreter for that
  pass (inferred). Not changed. Measured load times are normal.

## Testing
- One build of everything: core, all monster / map packages, frenzy, apex, no test switch; MHGU Recomp for solo, LDN
  on two Ryujinx instances. Read the log after the run; ask only about looks, sounds and on-screen text.
- Look checks: eyes / veins, aura, skin tint, the start sting (GU 231 + 4U jingle), the topple when overcome, frenzy
  crystals in the rewards (Pure Frenzy Crystal 3070 in G rank); Apex: the bounce on hard parts until weakened,
  weakening with Drive / overcome, the Apex aura while Apex (gone after a weakening), Tigrex's enraged look while
  frenzied / Apex, the Apex sheen on the side the camera sees, no black parts.
- Apex behaviour: an Apex turns on the hunter on sight (`alert 1`, notice jingle 20, bgm Perfect) and at the first hit
  before it has seen the hunter; Apex again about 130 s after a weakening at its next action.
- LDN: one frenzy quest and one Apex quest with the second instance as guest (no "with no quest" line; frenzy state
  and weakening must match on both).
- Verified in game: eyes / veins, aura, skin tint, topple, re-frenzy (GU Tigrex in 10629); load times; the frenzy fake
  sleep music path (10342); Apex sheen (Sunken Hollow); Apex aggro, re-Apex, aura, Tigrex look (11394); Battlequarters
  quests (11392); music on both maps; Seregios' red frenzy eye. Not yet verified: the Battlequarters sky-dome fix, LDN,
  1065.
- Logs of past playtests are kept locally in dump/playtest_logs/ (gitignored).

## Open
- Battlequarters' Apex sheen and black parts: the sky-dome fix did not bring the sheen back (playtest 9), and the sky
  is not the cause: the monsters looked the same while Battlequarters 1.1.0's arena sky blinked off and on (2026-12-06,
  its looping Draw keys: monsters/gogmazios/notes/stage.md).
- The GU_ATLAS / ON_GU_MATERIAL texture choice for Yian Kut-Ku, Khezu, Deviljho overlays.
- Voice ids +500 / +700 (not ported).
- Which GU rank is 4U's rank class 2.
- Overcome scripts and reactions listed under "Ports (list B)".
