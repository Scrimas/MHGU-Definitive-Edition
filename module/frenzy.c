/* frenzy.c: 4U's frenzy on GU monsters (notes/frenzy-apex.md: the 4U state, cycle and effects with addresses). Generic
 * core code; the per-species numbers come from the 4U inputs (tools/frenzy4u.py -> out/frenzy_data.h). A monster gets
 * a state only from s_quests (a quest's frenzy state for a GU ID), so every hook below is a no-op for every other
 * monster and GU quests stay as they are. Marks: C = read in code / data, S = strong, G = guess.
 *
 * State: our own side table s_frz keyed by the enemy object (made at its first update in such a quest, freed by GU's
 * base destructor 0xc9d98), fields as 4U's W+0x53a.. (debug names in notes/frenzy-apex.md).
 *
 * Cycle (4U, C): arming per frame 0x93f51c (timer table A / B or the HP rule) -> pending; the AI's next pick starts the
 * frenzy action (4U 0x945e60 asks 0x94b848: pending, able to act, in combat, a hunter in range); hits feed the overcome
 * counter (0x930518 type 0x10 -> 0x93732c); at the threshold after the 60-s window the overcome reaction (0x937664);
 * cooldown 60 s, then table B. Decay: -1 per 900 f after 600 f without a hit (0x947558).
 *
 * GU sites (all C as read unless marked):
 *  - frenzy_frame 0xadb3c (uEnemy update, every frame, every machine): timers, arming and the overcome request on the
 *    machine that controls the monster (EN_CONTROLLED), the material animations on every machine.
 *  - frenzy_pick 0x85a10 (the AI selector's setAction of an EMC pick, controller only: module/nextact.c): a pending
 *    frenzy swaps the pick for the start action; an Apex pick of a number its GU class has no case for becomes its
 *    base twin first (monsters/apex/module/apex_acts.c). An attack pick (category 7) stands for 4U's in-combat
 *    (W+0x34c) and hunter range (0x91f8bc) tests (G); a pending Apex takes any pick in combat (REC_ALERT, header: Apex).
 *  - frenzy_act 0xa5cb0 (0xa5c40 before its slot-125 call, every machine): our two actions, which no GU class has:
 *    the start (1, ACT_START) plays the species' 4U start motions, the overcome (10, ACT_OVERCOME) runs the 4U topple
 *    script through GU's reaction runner 0xa134c (S: pair of 4U 0x9197c0, same script words; records with float blend
 *    as GU's own, C). MID_EXIT 0xa5cc0 skips the class's slot 125 for them. Actions reach the other machines in the
 *    action message, so both run everywhere.
 *  - frenzy_hit 0x9d818 (0x9d6f8, the per-hit part damage add: r0 = the hit's damage after the monster's rate 0x388,
 *    r5 = monster; its 5 callers are the 5 hit handlers of 0x170968): 4U's value 0.035 x damage + MV x k x Wystone
 *    bonus (0xbec478, C), at least 1 for a hunter's melee hit (handler 0x176ad0) and 2 for a hunter's shot
 *    (0x173a24), the two hunter handlers of 4U's one hunter calc 0xbe9c64 (S); the monster, Palico and other handlers
 *    count nothing (S: 4U adds it only in the hunter calc). MV = the attack record's +56 (4U's s17 from the same
 *    field, S), the hunter and the attack kind from wystone.c's damage hooks in those two handlers (the same hit:
 *    they run before its 0x9d6f8 call), the bonus the hunter's best active slot (wystone_overcome_bonus); k = 1 (4U's
 *    0.5 cases test 4U weapon / motion IDs, G), kinds 25..29 none. Only while a Wystone slot of the hitting hunter
 *    is active (wystone_any_active), else nothing, floor included (C): 4U's calc skips the value block (0x930518 case
 *    16 at 0xbec4c8, the counter's only feed) unless the attack record's +0x44 bit 0 is set (0xbec264), which the
 *    hunter attack builders 0xb21ee0 (0xb2249c) and 0xb327f4 (0xb32bc4) set only while [pl+0x29c]+0x1f8 & 0x300000,
 *    the slot-active bits 0xb46708 reads. One difference: 4U latches the state when the attack is built, the port
 *    tests it at the hit. frenzy_hit_0..4 mark the five call sites (s_sites); the three non-hunter marks end
 *    wystone.c's Apex status block.
 *  - frenzy_attack 0x7dc98 (attackEx after its 32-byte copy of the attack record to sp+24): FRZ_INFECT: "can infect"
 *    byte 0x13 bit 6 -> the Magalas' infecting bit 3 (P1a, C; GU's hunter side does the rest, S); FRZ_POWER: the
 *    power class (4U record byte 18 bits 2..4, moved by GU to byte 31 bits 0..2: tools/emdata4u.py, S) + 1, up to 7.
 *  - frenzy_speed_act 0x768f4 (setAction 0x76154 after its two speed recomputes: slot 218 at 0x7689c, every action
 *    start, and the one on a branch of its bookkeeping 0x755b4 at 0x75c94, which Tigrex's actions never took: Test 3
 *    had no speed log at the old site 0x75c98): FRZ_SPEED / FRZ_SPEEDPICK.
 *  - frenzy_op80 0xc9b58 (EMC op 0x80, the frenzy test GU always answers false): true while frenzied.
 *  - frenzy_area_stay 0xc992c (= 4U 0x93ef30, W pair, the same three values; C): the area-stay timer this+0x7400 (4U
 *    W+0x1fc) = 720 f when 0xc09ec, else 2700 f; 4U 3600 f while frenzied or Apex (4U's order: 720 first). The timer
 *    is not rage (S): when it runs out 0xb75f4 starts the area-move choice, and the area entries 0xb5ee0 / 0xb609c
 *    reset it with this+0x73fc.
 *  - frenzy_rage_gain 0xbcc04 (= 4U 0x933b30, C: both add to the rage gauge from the +0x28 table, GU rec+0x510, 4U
 *    W+0x528): the gain x block +0xc while frenzied or Apex (flag 0x40; 4U scales after its HP table; here before it:
 *    rounding only).
 *  - frenzy_look 0xae41c (0xae3e8, the parts frame, after its two steps: 0xae42c, whose two slot-132 calls apply the
 *    class's parts states, then 0x6f5a4, which applies the engine state this+0xb610 / 0xb614 / 0xb618 that a class sets
 *    through 0x71454; Tigrex sets 4 / 2 / 3 at 0xe2373c, so a show after slot 132 was hidden again the same frame, C:
 *    Test 2's missing red eyes): the frenzy groups, which our arcs hide in every parts state, drawn while frenzied, as
 *    4U's rows (group, 10, 1) / (group, 11, 0) (0x948378: hidden while not frenzied, and while dead or captured =
 *    0x94d7a8, whose GU pair is slot 253: the same first gate of 0xa4274 / 0x919f38, S). Tigrex's group 50 is his eye
 *    glow (58 vertices on head bone 23 around the eye, additive, constant x1.8, a magenta vein texture, C); 4U hides no
 *    other Tigrex group while frenzied. The other species' condition-10 rows (a plain group hidden while frenzied,
 *    e.g. Rathian's eye 9, Stygian's light 52 shown) are s_look.
 *  - frenzy_pack_begin / frenzy_pack 0xcb330 / 0xcb954 and frenzy_unpack_begin / frenzy_unpack 0xcc154 / 0xcc830: byte
 *    19 of the 20-byte class block of the action message (pack slot 171 -> sp+152, unpack slot 172 <- r1; bytes 16..19
 *    are free in 27 of the 29 GU classes, R2; not in Brachydios): 0x80 | frenzied | frenzied once << 1, written after
 *    the class's slot 171, read before its slot 172 (GU's unpack sets the action after it, 0xcc854).
 *  - frenzy_aura 0xa42c0 (GU 0xa4274 = 4U 0x919f38, W, past its gates: slot 253 (think blocked = 4U 0x94d7a8),
 *    0x81c6c(self, 1), slot 182; at its rage test): while frenzied, 4U's frenzy branch instead of GU's rage / tired
 *    posts (C, 4U 0x91a444..0x91a700): enraged -> MEF 1014 on the rage timer (W+0x792c = GU rec+0x5c6c), tired (0x92e998 =
 *    GU 0x816d0) -> 1015 on the tired timer (W+0x7930 = rec+0x5c70: GU's same timers, its 30 / 48-f reloads, C), else
 *    1013 on W+0x7938 (s_frz.aura), not in state class 4 (REC_STATE); each reloads with the record's interval (0x390f9c
 *    returns the MEF record's +0x14, C) and clears the other two timers. The records are our arc's PEL u list 2 ids
 *    + AURA_PEL (tools/frenzy_arc.py). Before all of it 4U tests the pose byte W+0x790d (s_frz.pose, 0x91a18c, C):
 *    2, 3, 7 or 8 -> MEF 1018 alone on the 1013 timer, no other post, frenzied or not. MID_EXIT 0xa440c (its pop).
 *    Not ported: 4U's per-species exceptions to the state-4 test (ems 22, 23, 42..44, 92, 93, 107, 108, 113, 120 in
 *    given actions: none of the filled rows), 0x390f9c's gate on its motion-effect byte +0x11 (G: GU's this+0xb7d2 /
 *    0xb7d3 per-class rage / tired post bytes).
 *  - frenzy_dtor 0xc9d98 (uFestaEnemy dtor): the entry freed.
 *  - frenzy_subq_init 0x3ac044 (0x3abc00, the quest's objective init): our subquest type active (subq_overcome);
 *    the Wystones' quest start (wystone.c).
 *  - the enemy arc path (stage_alias.c's hook on 0x15339c, kind 48): in a quest whose s_quests row names a GU-native
 *    boss (any state, FRENZY_ARC_ONLY too), its arc request opens our copy enemy\emNNN_15.arc (variant nibble 15,
 *    unused by GU and the mod: 0x4ecf8 splits the ID into em, variant bits 8..11, small bit 12, C); the request's
 *    key keeps GU's ID (as the stage aliases), so GU's own file and GU's quests stay untouched. When that arc is not
 *    installed (no frenzy package), the request keeps GU's arc (the boss loads unfrenzied-looking: no missing file is
 *    opened), and port.c keeps every such quest unavailable (frenzy_quest_ready), as a ported monster's quests stay
 *    unavailable without its map.
 *  - boss slot (C): the quest object [0x188ad90] keeps 5 boss slots at +0x12d4 + 16 i (0x3aa104: u32 spawn serial,
 *    u16 ID, u32 spawn record): slots 0 / 1 = the bosses (quest start 0x3adbcc -> 0x3a9f84: serial = spawn count +
 *    10 x wave), 2..4 = the intruders (the scheduler 0x3a08e8 arms one at 0x3a16fc: serial 60 + slot); 0x5d628 hands
 *    the serial to the monster (rec+0x1b6, setup 0x6fb14), and GU finds a slot's monster by it (0x5e438). A row with
 *    a slot is for the monster whose serial is that slot's (4U keeps the state per spawn record, byte +0xF, also in
 *    its intruder entries {u32 chance, 0x28-byte record}).
 *  - frenzy_tally 0x3a6108 (quest, enemy, 0) = 4U 0x6aaaa8 (S: the same kill / capture kind getter 0x81640 = 4U
 *    0x930080, the capture reward call 0x3a6f54(.., 0, 1, 0) = 4U 0x6a8920(.., 0, 1, 0), the tally 0x3a75c8): 4U's
 *    frenzy crystals (C, 4U 0x6aaaa8 -> 0x6a8920(mgr, em, 1, 2)): a monster killed or captured that is frenzied now
 *    or was once (W+0x544) adds one entry to the quest's break list (GU quest+0x564 count, +0x566 {u16 ID, u8 cond, u8
 *    count, u16 flags}, the adder 0x3a6f54's merge), cond CRYSTAL_COND, which no GU record holds.
 *  - frenzy_crystal_group 0x354484 (break record, cond) -> the group, called by the reward screen 0x3828e8 for each
 *    break list entry on the monster's record (0x3a3874; GU has one for each of the 29 species in every bui_s file, C;
 *    the ports' are module/items.c's): CRYSTAL_COND answers the species' 4U group 1 at the quest's rank, which GU's
 *    screen rolls once (count 1: table 0x1629d78 = 1 roll, C); an Apex ID its 4U Apex em's group 1 (frenzy_apex).
 * Not ported: flags 0x2 / 0x4 / 0x200 (meanings G), 0x20 tired (no GU counterpart of 4U 0x93efb0 found: the W pair
 * 0x711e8 is a getter), 0x100 hitzone add (4U getter 0x947a34: no GU site found), the frenzy start sting 0x2fd110 (every class's start
 * calls it: SE 0xe7 of the quest bank and request 0x13 of the bank at its manager +0x90, for a hunter in the monster's
 * area, then W+0x790e = 1; Apex 0x14 / W+0x7af2; C: sound requests only, no screen filter), Apex. The pose byte
 * W+0x790d is ours (s_frz.pose): no GU code reads one; frenzy_bgm (module/bgm.c) picks 4U's music by it. The overcome
 * SE 0xef (request 239) plays through module/se4u.c.
 *
 * Apex (notes/apex-wystones.md; 4U C unless marked): states 9..24 of the same table. An Apex monster is never frenzied
 * at the same time (4U 0x93f51c arms no frenzy for an Apex species but in state 23, not ported); f->apex = 4U W+0x7e80
 * bit 0x20, written every frame to GU's own Apex bit rec+0x5e08 & 0x20 (statusBit), which wakes GU's 47 leftover mask
 * 0x20 tests (framework AI / status / sound, Rajang, Deviljho, Najarala, Seregios; S that GU's status sites give the
 * Apex status immunities). Every frenzy effect (speed, power, infection, rage gain, area stay, look groups, aura)
 * holds while frenzied or Apex (ACTIVE), as 4U's (W+0x53a or Apex) tests; op 0x80 stays the frenzy test (4U 0x93731c).
 *  - spawn (0x93f6e4): 9 = Apex at spawn (window 60 s, W+0x545); 10..19, 22..24 = a countdown W+0x7ae0 of 60 / 120 /
 *    180 / 300 / 600 s (jump table 0x93f78c); 20 / 21 rerolled from 0xe080b8 {9..19} / 0xe06eb8 {10..13, 0} (0x6b6f90:
 *    uniform, S). Countdown (0x93c9bc, every frame): until the first Apex an HP rule ends it (10..13 < 90 %, 14..17 <
 *    75 %, 18 / 19 < 50 %, 22 < 75 %), and it runs while not Apex and W+0x548 <= 0. At 0 the AI's next pick in combat
 *    (REC_ALERT 1) starts the Apex action: 4U asks 0x94ca24 (not Apex, countdown 0, able to act, in combat W+0x34c ==
 *    1, a hunter in range -> kind 21) at every think-list choice (0x945e60), not only before an attack; the hunter
 *    range test has no GU pair found (frenzy_pick).
 *  - perception: GU's 0x7f0cc skips looking, listening and hit events while statusBit(0xfd), which holds the Apex bit;
 *    4U's mask is 0xdd (0x91f9f0), so module/build.py's WORD_PATCHES gives GU 4U's.
 *  - the Apex action (ACT_APEX, s_apex_start): a first Apex runs the class's fake sleep, rise and roar with the Apex
 *    argument (poses 6 -> 7 -> 8 -> 9, Apex on at the rise, MEF 1027, SE 432, jingle 20), every later one the roar
 *    helper with argument 5 (pose 9; at its frame 0x939c00(this, 0x20) Apex on, 0x94c980 the 60-s window, MEF 1028,
 *    SE 432 but for Najarala).
 *  - weakening: every counted hit (a hunter's, with a Wystone active: frenzy_hit, 4U 0xbec264) adds frenzy_hit's
 *    value to W+0x7aea instead of the overcome counter (0x93732c's Apex branch, same blocks and decay); at W+0x7ae8
 *    (0x94c878: rank class 2 -> 115, else 0xffeea4[em]; + 140 per earlier weakening) reaction 8 (our ACT_OVERCOME
 *    topple) and 0x937664's Apex path: Apex off, normal for 130 s (0xffec86)
 *    - 130 x factor[rank class] (table 0x10b87d0: bss, no writer found by its address: factor 0 here, G) - 15 s per
 *    earlier weakening (at least 60 s), W+0x548 = 0, SE 0x1ae (request 430, module/se4u.c), the
 *    0x8000 subquest; then the countdown, the Apex action again. Seregios at rank class 2: 180 s (C).
 *  - Lv2 look (0x94b154, names 0xe0e9bc): Normal / VirusLv1 / VirusLv2 transitions by the state shown (S for the
 *    pairing of the names with the states).
 *  - aura (frenzy_aura): 4U 0x919f38's Apex branch posts MEF 1030 (the Apex em's EFL _100, Gravios _101) every 18 f
 *    (Seregios 24) on its own timer and 1013, neither in state class 4, and no enraged / tired record.
 *  - class looks: of the 8 Apex classes only Tigrex (0x711144: the rage look while frenzied or Apex, frenzy_tigrex_look)
 *    and Zinogre (0x859920: his 4U group 51, one eye's frenzy light, while frenzied or Apex and the head unbroken; not in
 *    the GU-native / Apex arcs, where frenzy_arc.py puts his 4U 52 into 51) hold a look for Apex (C); Seregios' flare
 *    follows rage alone (vt77 0x8b4d1c, C).
 *  - frenzy_op91 0x852bc (the EMC dispatcher 0x82f80's op 0x91 case, jump table 0x837ac): GU's op 0x91 is a switch on
 *    the em byte this+0xb5f4 (0x8e144 with value [sp+0xa4] = this+0xb5f4; op 0x92: the variant byte), not 4U's Apex
 *    test (4U 0x953ef8: 0x936418(this, 0x20)). Both ops have length class 0x80, so a 4U Apex block 91 00 .. 91 02 ..
 *    91 ff parses in GU as a switch without cases: its default (the 4U else body) runs. The hook answers 4U's way for
 *    a monster with an Apex state: mode 0 while Apex -> enter the block (advance 0, MID_EXIT 0x855a0, [sp+0x1ff] = 0
 *    as the case's first two instructions); else GU's switch (= the else body). GU's tables of the 8 species hold no
 *    op 0x91 (notes), so no GU em switch is taken over.
 *  - hardness (4U 0xbe9c64: Apex bit, hit record +12 & 4, 0x68eb10 = 1 for every em -> bounce unless the hunter's
 *    0xb485f8 Drive Wystone): GU removed the test, keeping the shape right before it: the hit class r10 / r0 (0 =
 *    bounce) from the sharpness ratio, 0 when the hit record's +10 & 0x2000, stored to the attack's +6 (blade 0x178030
 *    at 0x17836c, gunner 0x1748a8 at 0x174ae0; both then call 0x1720d4, as 4U). frenzy_bounce_b / _g: on an Apex
 *    monster's flag-4 record without any active Wystone (the rework; 4U: Drive / Proto), MID_EXIT to the conditional
 *    zeroing with the flags still NE from the trampoline's test (bounce), the skipped `mov r1, r4` done through
 *    regs. Not ported: 4U's attack +0x44 bit 1 condition on the Wystone test (meaning G). GU's own bodydata lost most flag-4 records: each Apex arc
 *    carries its parent's with 4U's flags put back per volume (monsters/apex/tools/build_apex_arc.py hard_bodydata).
 *  - Apex bounce mark (4U 0xbea0fc: attack +0x95 |= 0x40 with the bounce): 4U's bounce check 0xb1fb04 lets Mind's
 *    Eye (skill effects 18 / 270, S) and the hunter state [+0xa29c]+0x800 (G) lift a bounce class 0 only while no
 *    active attack record (+5 == 1, +6 != 255) holds the mark (0xb4440c, C). GU's twin 0x2a87a8 (hunter vt 0x26c,
 *    called by 0x117d3f8 as 4U's 0xca2320 calls 0xb1fb04, C) dropped the mark test: Mind's Eye (GU skill effects 87 /
 *    0x12f / 0x116 / 296, S) lifts it at 0x2a8844..0x2a888c. The records are the hunter's +0x3020 / +0x30d8 (stride
 *    0xb8; GU +0xb5 = 4U +0x95: the +0xb5 & 2 test of 0x117d3f8 = 4U 0xca236c's +0x95 & 2, C); GU never writes or
 *    tests +0xb5 bit 0x40 (scan, S). apex_bounce marks the attack; frenzy_mindseye skips the Mind's Eye block while a
 *    marked record's class is 0 (MID_EXIT 0x2a8890). Not ported (G, no GU twin traced): the +0x800 state exemption.
 *  - Apex bounce spark: with the bounce 4U sets hunter +0x2838 (0xbea0f8 / 0xbea534 / 0xbeadc8), which its hit effect
 *    functions 0xbf203c (0xbf2154 / 0xbf2190) and 0xbf14b4 (0xbf15a0 / 0xbf15dc), called by the calc through
 *    0xbedd10 at its hit point (the calc's r3), read: group 1 file 5 of the flat EFL table (qe000_005) where any other
 *    hit posts file 4 (qe000_004), C. The hunter's recoil is the sharpness bounce's: 4U's per-class bounce handler
 *    (0xca2320, after 0xb1fb04) picks it from the class without the mark or +0x2838 (S, one class read). Hunter
 *    +0x2840 (0xbf2108: colour kind 3 -> 7, set even when a Drive Wystone prevents the bounce) changes nothing seen:
 *    kinds 3 and 7 hold the same colour in 4U's table 0x10b9530 (filled by 0xd34560) and qe000_005 takes no code
 *    colour (C). +0x2838's other reader 0xbea820 keeps class 0 past a part test GU's calc no longer has (C). The port
 *    posts qe000_005 (the Apex arcs' world record APEX_BOUNCE_PEL, tools/frenzy_arc.py) at the hit point on top of
 *    GU's own hit spark (GU's hit effect code, 4U 0xbf203c's twin, not traced: G). The hit point is the handler's r3,
 *    which the class functions find saved by their push (apex_hit_point). Not ported: 4U's shot branch (0xbeacbc)
 *    makes a deflected shot (class 6, hit kind 19, as Gogmazios' tar 0xbeac5c) where the gunner hook gives GU's
 *    class 0 (GU's class-6 meaning not traced, G).
 *  - gates (frenzy_gate_1..9): GU's 9 `variant byte == 3` Apex tests take the variant of the full ID (EN_ID) instead,
 *    so an Apex whose variant byte holds its parent's (the alias) passes them (MID_EXIT into each test's variant-3
 *    path); hooks that need r6..r11 read them through HI_ENTRY.
 *
 * Apex Deviants, a NON-4U ADDITION (notes/apex-deviants.md, apex_dev.h): in an Apex Deviant quest the line's Deviant
 * is Apex at spawn (quest_state 9). Its arc is emNNN_14.arc (variant nibble 14, unused by GU: frenzy_arc_path), its
 * frenzy block and Apex row a donor's, its own rows by its ID (s_dev, s_apex_start); GU's op 0x91 em switches stay
 * GU's for it (frenzy_op91: Dread Raths' em001_00_cmdtbl), no crystal (frenzy_tally). Aggression while Apex, by the
 * quest's level (s_dev_level, decision 15), from GU's own AI and rage (C unless marked):
 *  - think wait: the AI think 0x82ddc picks nothing while the float this+0x7300 > 0 (it counts it down, 0x72128);
 *    only EMC op 0x2f sets it (u8 frames, 0x8418c; the 18 Deviant tables hold 47 of them, 46 Bloodbath's):
 *    frenzy_dev_wait 0x841a0 scales it.
 *  - idles: an action that ends (slot 247) idles and requests a think, so the next pick follows at once; the idle
 *    pick `00 00 ff` (selector 0x846b8 -> 0x76008: 0 / 1 in combat on the ground, other numbers for the calm, tired
 *    and flying states) and the explicit picks (frenzy_pick 0x85a10) are marked; the ground idle in combat they
 *    start ends at once (dev_idle), the next update's think picks again. frenzy_dev_idle 0x846d4 marks the first.
 *    An idle that plays lasts one pass of its loop motion (setMotionLoop 0xaffac, isMotionEnd, slot 247 in all 17
 *    classes; no timer, C).
 *  - rage: rec+0x518 = 0 / 1 enraged / 2 tired, rec+0x514 its time left (0xbce6c sets both, 0xc9818 counts down);
 *    the rage gauge 0xbcc04 starts a rage through the request bit 4 of rec+0x362, which the event pass 0x7f8a8 runs:
 *    AI group 6 (the rage roar script) and 0xbce6c(this, 1). G2 / G4 lengthen each rage's time (dev_frame); EX
 *    calls 0xbce6c(this, 1) itself in combat (alert 1) whenever it is not enraged, so the rage starts with the Apex or
 *    discovery roar and has no roar of its own, and keeps the time from running out while Apex.
 *  - tiredness: the tired gauge rec+0x51a (0xbcfc0) turns a rage into tiredness when full; frenzy_dev_tired 0xbcfc0
 *    slows its gain by level, none at EX, for the whole quest.
 *
 * Virus patches: a LABELLED ADDITION (the maintainer's decision of 2026-12-07 from 4U footage, which shows frenzied
 * and Apex monsters leaving Gore's lingering virus patches): "GU Gore's rule, applied to frenzied and Apex monsters".
 * The 4U trace found no poster for them: 4U's patch class uShell035 is created only by uEm028 (Gore, Shagaru, Chaotic
 * Gore), C. GU Gore's patch is no shell but a virus area of his own (C): 0xfc3764(Gore, slot, pos, angles, area,
 * on_ground; s0 radius, s1 life) fills a 0x40-byte record of his work (+0xcac0, two slots taken in turn), registers it
 * in one of the unit manager's two area slots (0x69f8c: GOT 0x1838bc0 -> 0x1851fe0, +0x25b4 / +0x25b8, shared by every
 * monster) and posts its effect, code id 1001 = PEL u list 2 record 30 (em071_00_018; 0xfc3c64 through Gore's table
 * 0x16a84d4, 0x6ff74 -> 0x53b500 with request mode 2, flags 3, his attach model). His update 0xfb199c counts the life
 * down (timerDown, 1.0) and 0xfb2490 ends it: the effect stops (0x32a400(eff, 0)), code id 1002 = record 31 at the
 * point (mode 1), the record leaves the manager (0x69fc8); his slot 16 0xfb07b8 takes both out. 21 post sites, most of
 * his attacks at a point near his body (on_ground 1, the point as given) and his family-03 shells' ends (0xfc62dc ->
 * 0xfc39b4: radius 400, life 600, on_ground 0: the ground under the point, found from 500 above and at most 500 below
 * by 0x183ad0, or none). The hunter (tick 0x2a49c0 -> 0x6a008, C): in a registered area of its map area (within the
 * radius in x / z, within 100 in y), it sets +0x2850 bit 28 and, while its overcome bonus runs (+0x2990 > 0: 3600 f
 * from an overcome, 0x2f58b4), that bonus runs down faster (0x2f4734): GU's area itself infects nobody.
 * The rule as coded (stand-ins, labelled): when an attack action (category 7) of a frenzied or Apex monster ends (the
 * next action starts; not into our start / overcome / Apex actions, not dead), one area at its position, on the
 * ground found as 0xfc3764's on_ground 0 does (a monster higher than 500 above it lays none), PATCH_RADIUS /
 * PATCH_LIFE = GU Gore's most common pair (7 of the 21 sites); at most one per FRZ_PATCH_GAP (a stand-in for his
 * attacks), one record per monster (the gap outlasts the life; a live one is ended first, as his slot reuse does).
 * The record is ours (s_area), in GU's layout, since 0x6a008 reads it from the manager; the effect comes from our copy
 * of his PEL u (records 30 / 31) with our copy of his PTS u, both found by path hash (port.c port_resource) in every
 * frenzy and Apex arc (tools/frenzy_arc.py virus_patches): the monster's own PEL has no such record. His PTS loops his
 * request 208 from the poster's own bank, so the copy asks for none and the module plays his hum (PATCH_SE). Every machine runs it from the
 * synced action changes and frenzy state (action message byte 19) and keeps its own manager slots, so the area acts on
 * the hunters local to each machine; when both manager slots are taken (Gore's or another monster's areas), the area
 * shows and does nothing (GU ignores 0x69f8c's answer too; logged). An arc without the copy (a port's) lays none
 * (logged).
 * Infection, a SECOND LABELLED ADDITION (the maintainer's decision of 2026-12-07: "stand in one, it infects you"):
 * patch_infect seeds a clean hunter (virus gauge +0x2984 == 0) standing in one of OUR areas, once per area, with GU's
 * own infection function 0x2f4648(hunter, 1) (= 4U 0xb24414, C: the same gauge / guards), which 4U's hit apply 0xb37fe0
 * calls for an infecting hit and GU's twin 0x2f38f8 inlines (0x2f3b90..0x2f3bf8: the same writes, C): gauge 1, clear
 * gauge +0x298c = its max +0x298e, gauge tick +0x2994 = 108; nothing while the virus holds (+0x2988 > 0) or the
 * overcome bonus runs (+0x2990 > 0). Not the hit's extra fill (+0x2998 / +0x29a0 / +0x299c from the attack's status
 * value, attack slot +80: 0x175ff4 writes it to +0x3246 at 0x176944; an area has none). The rest follows those
 * fields as after a hit (C: the tick fills the gauge; S: the HUD icon, whose gauge readers were not traced). The test is
 * 0x6a008's on our record (map area, y within 100, x / z within the radius) behind the tick's own gate (hunter vt
 * 0x270 == 0, 0x2a50bc), not the manager's slots: an unregistered area infects too. Multiplayer: every machine has the
 * area and tests only its local hunter ([[0x2126f48]+0x58], as wystone.c), so each hunter is infected by its own
 * machine (S: GU's hunter virus state is the owning machine's; not traced which machine applies a hit's). Untested in
 * game. */
#include <stdint.h>
#include "util.h"
#include "game.h"
#include "port.h"
#include "frenzy.h"
#include "frenzy_data.h"
#include "efx.h"
#include "wystone.h"
#include "se4u.h"
#include "apex_dev.h"

enum { R0, R1, R2, R3, R4, R5, R12, LR, SP0 };
#define STACK(regs) ((uint8_t *)&(regs)[8])   /* the hooked function's sp: the trampoline pushed 8 words */

#define REC(self)    FIELD(uint8_t *, self, EN_RECORD)
#define REC_SPEED    0x38c    /* float action speed factor [4U W+0x404] (S: the neighbours pair at the same
                                 distance, C: W+0x410 = rec+0x398). Written by slot 218 (0xc0528 = 4U 0x922d1c: the rage speed) and
                                 read only when a motion starts (setMotion 0xafda4, setMotionSpeed 0xb0870: model speed
                                 = status x rec+0x38c x rec+0x394 x rec+0x398, C) */
#define EN_AREA_T    0x7400   /* float area-stay timer (0xc992c's store, C; its meaning S: header) */
#define ACT_START    0xf0     /* (1, ACT_START): our frenzy start; no GU class has category-1 numbers this high */
#define ACT_OVERCOME 0xf1     /* (10, ACT_OVERCOME): our overcome reaction (and the Apex weakening) */
#define ACT_APEX     0xf2     /* (1, ACT_APEX): our Apex action (4U kind 21) */
#define REC_APEX     0x5e08   /* u8 status bits (statusBit): 0x20 = Apex, never set by GU (S) */
#define APEX_BIT     0x20
#define REC_ALERT    0x2c0    /* u8 1 / 2 = in combat [4U W+0x34c] */
#define GROUP_A 50            /* the frenzy overlay groups of tools/frenzy_arc.py */
#define GROUP_B 51
#define WINDOW_F   3600.0f    /* 4U 0x9482d4: 60 s, every em (C) */
#define COOLDOWN_F 3600.0f    /* 4U 0x937664: W+0x548 = 3600 f (C) */
#define AREA_STAY_F 3600.0f   /* 4U 0x93ef30 (C) */
#define DECAY_HIT_F  600.0f   /* 4U 0x93732c / 0x947558 (C) */
#define DECAY_STEP_F 900.0f
#define THR_STEP   180        /* 4U 0x948174: + 180 per earlier overcome (C) */
#define TEST_THR   20

typedef int32_t (*questRank_t)(void *quest);
#define questRank  FN(questRank_t, 0x3a8d68)         /* (*0x188ad90): rank class, > 4 = G [4U 0x69ae70] (C) */
#define QUEST_MGR  0x188ad90u
typedef int (*statusBit_t)(void *self, uint32_t bit);
#define statusBit  FN(statusBit_t, 0xa1fc8)          /* rec+0x5e08 & bit [4U 0x936418] (C) */
#define partRank   FN(uint32_t (*)(void *, uint32_t), 0x9d428)   /* a part's break rank, 0 = intact [4U 0x94741c] */
typedef int (*rageShort_t)(void *self);
#define rageShort  FN(rageShort_t, 0xc09ec)          /* 0xc992c's 720-f test (vseleq, C) [4U W+0x7a34 > 0] (S) */
typedef void (*scriptRun_t)(void *self, const void *script, uint32_t mode);
#define scriptRun  FN(scriptRun_t, 0xa134c)          /* reaction script runner [4U 0x9197c0] (S) */
typedef void *(*matGet_t)(void *self, uint32_t i);
#define matGet     FN(matGet_t, 0x890adc)            /* material i < this+0xfc (C, monsters/monoblos em007_01_mat.c) */
typedef int (*animFind_t)(void *set, const char *name);
#define animFind   FN(animFind_t, 0xb0bb0c)          /* the material's animation set obj+0x74, by name (C) */
typedef int (*selfInt_t)(void *self);
#define rageOn     FN(selfInt_t, 0x8172c)            /* rec W+0x530 == 1 [4U 0x954e48] (C) */
#define tiredOn    FN(selfInt_t, 0x816d0)            /* not Apex, W+0x51c 2 / 3 [4U 0x92e998] (C) */
typedef void (*animPlay_t)(void *mat, uint32_t slot, uint32_t index);
#define animPlay   FN(animPlay_t, 0xb0cab0)          /* [4U 0x636b64] (C) */
typedef int (*atFrame_t)(void *self, float frame);
#define atFrame    FN(atFrame_t, 0xb0a30)            /* [4U 0x941dbc] (S, the ports' pair) */
typedef void (*cond0Set_t)(void *self, uint32_t v);
#define cond0Set   FN(cond0Set_t, 0xbd650)           /* rec+0x5d02 = 1, rec+0x5d00 = v [4U 0x92213c] (C, dala_parts.c) */
/* 4U's per-hit floor by the hit's source. 0x170968 dispatches a hit on a monster by the attack's kind byte +0x6d to one
 * handler per source, each calling 0x9d6f8 once (C): 2 = a monster's attack (0x7dc2c builds them, kind 2), 4 = the
 * Palico's (0x113729c, owner kind 3; 4U 0x97dd90), 1 = the hunter's (0x2b72d4) split by 0x27c6f8 on the owner (the
 * gunner bit of player+0x13cc, S: its handler shares the gunner helpers 0x1748a8 / 0x174b48 with 0x170adc's
 * 0x27b918 branch, the other one the blade helpers 0x178030..0x178660), any other kind to 0x171350. A mark just before
 * each call names the site: reading 0x9d6f8's saved lr does not work when a cheat moves the call into its own code
 * (Test 1: always 0x11f1ee8, the maintainer's "Health Regen on Hit" cave, which takes all five calls) */
static int8_t s_hit_site = -1;
static const struct { uint8_t floor; const char *what; } s_sites[] = {
    { 0, "other (0x171350)" }, { 0, "monster (0x172bf0)" }, { 2, "hunter shot (0x173a24)" },
    { 0, "palico (0x174c0c)" }, { 1, "hunter melee (0x176ad0)" },
};
#define HIT_SITE(n) int frenzy_hit_##n##_c(uint32_t *regs) \
    { (void)regs; s_hit_site = n; if (!s_sites[n].floor) wystone_hit_other(); return 0; }
HIT_SITE(0) HIT_SITE(1) HIT_SITE(2) HIT_SITE(3) HIT_SITE(4)

/* the frenzy state a quest gives a GU monster at spawn (slot: GU boss slot + 1, frenzy.h); the frenzy package's quests
 * add theirs (Phase 4), 513 / 60001 by slot (two Khezu 1 / 2, two Rathalos 0 / 2) */
static const struct frenzy_quest s_quests[] = {
#ifdef TEST_FRENZY
#ifdef TEST_APEX
    { 10629, 0x20, 9, 0 }, /* test: the same Tigrex as an Apex at spawn (state 9; the GU ID: no Apex arc needed) */
#else
    { 10629, 0x20, 2, 0 }, /* test: GU hub HR 6-star "Quartz Rivalry", Tigrex (its only large monster, an intruder),
                              state 2: the first frenzy (fake sleep chain) at 5..8 min or HP < 75 % */
#endif
    { 11255, 0x108, 2, 0 }, /* test: Blue Yian Kut-Ku's hub G2 quest (an addition; no fixed 4U quest frenzies him) */
#endif
    /* the ports' frenzied bosses and their GU-native partners (in shared/frenzy's em0NN_15 arcs), the state byte +0xF
     * of each 4U quest's boss spawn (C) */
    { 10778, 0x139, 2, 0 }, { 10778, 0x39, 2, 0 }, { 10779, 0x139, 2, 0 },    /* Stygian m10612 (+ Zinogre) m10616 */
    { 1024, 0x139, 1, 0 }, { 1024, 0x4d, 1, 0 },                              /* m01029 (+ Seregios) */
    { 10780, 0x105, 3, 0 }, { 10780, 0x05, 2, 0 },                            /* B. Gravios m10611 (+ Gravios) */
    { 1025, 0x105, 1, 0 }, { 10783, 0x105, 2, 0 }, { 11451, 0x105, 1, 0 },    /* m00911 m10615 m10927 */
    { 11371, 0x146, 1, 0 },                                                   /* Shrouded m10914 */
    { 11140, 0x14c, 1, 0 }, { 11140, 0x4c, 1, 0 },                            /* Desert Seltas m10818 (+ Seltas) */
    { 11373, 0x14c, 1, 0 }, { 11373, 0x145, 1, 0 }, { 11373, 0x11, 1, 0 },    /* m10928 (+ Cephadrome) */
    { 11380, 0x4d, 1, 0 }, { 11380, 0x207, 1, 0 }, { 11380, 0x17, 3, 0 },     /* B. Diablos m11011 (+ Seregios, Rajang) */
    /* the ports' GU-native intruders (quest4u.intruders_gu: boss slots 2.. in 4U's order), 4U's state +0xF (C) */
    { 11368, 0x3d, 1, 3 }, { 11368, 0x17, 1, 4 },                            /* Tidal m10822: Lagombi, Rajang */
    { 11370, 0x11, 1, 3 }, { 11370, 0x13, 1, 4 },                            /* Shrouded m10902: Cephadrome, Daimyo */
    { 11430, 0x10, 1, 3 },                                                   /* B. Gravios m10923: Iodrome */
    { 11427, 0x15, 1, 3 }, { 11427, 0x01, 1, 4 }, { 11427, 0x17, 1, 5 },     /* Stygian m10930: Congalala, Rathian, Rajang */
    { 11376, 0x143, 1, 0 },                                                  /* Tigerstripe m10830 */
    { 11376, 0x01, 1, 3 }, { 11376, 0x17, 1, 4 },                            /* m10830 intruders Rathian, Rajang */
    { 11493, 0x17, 1, 3 },                                                   /* Tigerstripe m10821 intruder Rajang */
    /* the ports' unfrenzied GU-native partners on Heaven's Mount: their _15 arc for its area data only (4U m10607's
     * spawns have state 0, C; GU boss slots 1..3) */
    { 10776, 0x02, FRENZY_ARC_ONLY, 0 }, { 10776, 0x45, FRENZY_ARC_ONLY, 0 },   /* Stygian m10607: Rathalos, */
    { 10776, 0x4c, FRENZY_ARC_ONLY, 0 },                                        /* Seltas Queen, Seltas */
    { 11428, 0x47, FRENZY_ARC_ONLY, 0 },   /* Stygian m11010: Gore Magala, 4U Heaven's Mount routes (em071_15, area only) */
    { 11395, 0x39, FRENZY_ARC_ONLY, 0 },   /* m10915: Zinogre (4U state 0, C), em057_15's Heaven's Mount routes */
    { 11395, 0x101, 1, 0 },                /* m10915: Pink Rathian herself (+0xF 1), her arc's frenzy layer (phase 3) */
    /* Azure Rathalos' quests (monsters/azure_rathalos/tools/build_em002_01_quest.py FRENZY / ARC_ONLY, asserted there);
     * his own frenzy (m10613 / m10617 state 2, m11012 state 1) on his arc's frenzy layer (phase 3, 2026-12-01) */
    { 10798, 0x102, 2, 0 }, { 10799, 0x102, 2, 0 }, { 11398, 0x102, 1, 0 },  /* m10613 / m10617 / m11012: Azure */
    { 10796, 0x4c, FRENZY_ARC_ONLY, 0 },   /* m10602: the Seltas intruder, em076_15's Heaven's Mount routes */
    { 10797, 0x01, FRENZY_ARC_ONLY, 0 },   /* m10609: GU's Rathian when Pink Rathian is absent, em001_15's */
    { 10798, 0x02, 2, 0 },                                                   /* m10613: Rathalos (+0xF 2) */
    { 11396, 0x20, FRENZY_ARC_ONLY, 0 },   /* m10905: Tigrex, em032_15's Heaven's Mount routes (frenzy package 0.1.2) */
    { 11397, 0x42, 1, 3 }, { 11397, 0x17, 1, 5 },   /* m10917 intruders: (Berserk) Tetsucabra slot 2, Rajang slot 4 */
    { 11398, 0x3f, 1, 0 },                                                   /* m11012: Brachydios */
    /* the three guests added to another package's quest (allocations.toml guest_add, asserted by their quest
     * builders): 4U's intruder state +0xF 1, each on its arc's frenzy layer */
    { 11430, 0x102, 1, 5 },   /* Black Gravios' m10923: Azure Rathalos, GU boss slot 4 (guest_add) */
    { 11493, 0x101, 1, 4 },   /* Tigerstripe's m10821: Pink Rathian, GU boss slot 3 (guest_add) */
    { 11370, 0x143, 1, 5 },   /* Shrouded Nerscylla's m10902: Tigerstripe Zamtrios, GU boss slot 4 (guest_add) */
    /* the frenzy package's quests (shared/frenzy/tools/build_frenzy_quest.py QUESTS): GU slot k holds 4U's k-th boss
     * spawn, intruders from slot 2 */
    { 431, 0x03, 1, 1 }, { 431, 0x03, 2, 2 },                                /* 4U 513 */
    { 642, 0x20, 2, 0 },                                                     /* 517 */
    { 643, 0x3f, 2, 0 },                                                     /* 603 */
    { 644, 0x20, 2, 0 },                                                     /* 606 (both) */
    { 430, 0x42, 1, 0 }, { 430, 0x43, 2, 0 },                                /* 615 */
    { 647, 0x10, 1, 0 },                                                     /* 616 */
    { 645, 0x02, 1, 0 }, { 645, 0x01, 1, 3 },                                /* 620 (+ intruder Rathian) */
    { 646, 0x39, 2, 0 }, { 646, 0x15, 2, 3 },                                /* 622 (+ intruder Congalala) */
    { 1060, 0x3f, 1, 0 },                                                    /* 908 */
    { 1061, 0x2b, 1, 0 },                                                    /* 909 */
    { 1063, 0x02, 1, 0 }, { 1063, 0x45, 1, 0 }, { 1063, 0x4c, 1, 0 },        /* 910 */
    { 1064, 0x39, 2, 0 },                                                    /* 2628 */
    { 10235, 0x42, 2, 0 }, { 10235, 0x43, 3, 0 },                            /* 10319 */
    { 10342, 0x20, 2, 0 },                                                   /* 10322 */
    { 10343, 0x39, 2, 0 },                                                   /* 10323 */
    { 10793, 0x20, 2, 0 },                                                   /* 10522 */
    { 10672, 0x39, 2, 0 },                                                   /* 10528 */
    { 10673, 0x02, 2, 0 },                                                   /* 10529 */
    { 10674, 0x45, 2, 0 }, { 10674, 0x4c, 1, 0 },                            /* 10530 */
    { 10794, 0x3f, 2, 0 },                                                   /* 10618 */
    { 11257, 0x43, 1, 0 },                                                   /* 10827 (both) */
    { 10344, 0x02, 2, 2 },                                                   /* 60001 (slot 0's Rathalos: state 0) */
    { 10548, 0x3d, 2, 0 }, { 10548, 0x15, 2, 0 },                            /* 60121 */
    { 10795, 0x4d, 2, 0 },                                                   /* 60142 */
    { 11375, 0x12, 2, 0 },                                                   /* 60242 */
    { 11258, 0x15, 1, 0 },                                                   /* 62201 */
    { 11377, 0x2b, 1, 0 },                                                   /* 62203 */
    { 525, 0x0f, 1, 0 }, { 525, 0x03, 2, 0 },                                /* 609 (Sunken Hollow) */
    { 11315, 0x46, 1, 0 }, { 11315, 0x42, 1, 0 },                            /* 10837 (Sunken Hollow) */
    /* the apex package's quests (monsters/apex/tools/build_apex_quest.py QUESTS): the Apex IDs (their records name the
     * parent, swapped at spawn: module/main.c standin_swap) and 11386's frenzied GU-native bosses, 4U's state +0xF */
    { 1065, 0x307, 22, 0 }, { 1065, 0x34d, 22, 0 }, { 1065, 0x32b, 9, 3 },   /* 4U 1028 (+ intruder Apex Deviljho) */
    { 11391, 0x339, 9, 0 },                                                  /* 11017 */
    { 11392, 0x320, 9, 0 },                                                  /* 11019 */
    { 11393, 0x307, 9, 0 },                                                  /* 11020 */
    { 11381, 0x305, 9, 0 },                                                  /* 11021 */
    { 11382, 0x34d, 9, 0 },                                                  /* 11027 */
    { 11383, 0x34d, 9, 0 },                                                  /* 11028 */
    { 11384, 0x317, 9, 0 },                                                  /* 11031 */
    { 11385, 0x317, 9, 0 },                                                  /* 11032 */
    { 11386, 0x20, 1, 0 }, { 11386, 0x39, 1, 0 }, { 11386, 0x3f, 1, 0 },     /* 11037 waves 1-2 (Gore Magala: 0) */
    { 11386, 0x34d, 9, 0 },                                                  /* 11037 wave 4 */
    { 11387, 0x305, 9, 0 },                                                  /* 60225 */
    { 11388, 0x317, 9, 0 },                                                  /* 60244 */
    { 11389, 0x307, 22, 0 },                                                 /* 60246 */
    { 11390, 0x32b, 9, 0 },                                                  /* 60247 */
    { 11394, 0x320, 9, 0 },                                                  /* 11018 (Sunken Hollow) */
    { 11453, 0x344, 9, 0 },   /* Tidal's 4U m11022, upgraded to Apex Tidal while the apex package is installed
                                 (allocations.toml upgrade_in; met only while 0x344 runs) */
    { 11138, 0x317, 20, 3 },  /* Desert Seltas' m10805 intruder (slot 2), Apex Rajang while installed (upgrade_in) */
    { 11430, 0x34d, 20, 4 },  /* Black Gravios' m10923 intruder (slot 3), Apex Seregios while installed (upgrade_only) */
    { 0 },
};

/* the start action per species: 4U's class actions of the frenzy start, played as steps of our one action (GU arcs have
 * their motions, P1a; every motion below is in its GU / port bank with 4U's frame count, C). 4U picks the start from
 * the EMC group 16 of the species' table (0x94603c: 0x93d584(this, 16)): its class condition sends a first frenzy
 * (W+0x544 and +0x545 clear) to the `first` chain, every later one and a monster frenzied at spawn to `later` (C for
 * every table's group 16; S that each class condition is the W+0x544 / +0x545 test, read in Tigrex's 0x715bbc and
 * Stygian's 0x857b48). A step = one 4U action: its motion (setMotionEx with `flags`, blend), the pose byte W+0x790d
 * its action start writes (class vt47) and its motion end writes, the frenzy state writes (vt47: W+0x53a, 0x9482d4),
 * MEF code posts at its start and at a motion frame (4U 0x941dbc / motionCheck kind 0 = GU atFrame 0xb0a30, S), then a
 * wait with the cond-0 visibility value (4U 0x92213c(this, v) = GU 0xbd650, S) every frame of it. `hold`: the wait
 * starts with the motion (4U starts a held motion and its timer together). `roar`: the flags 4U's action sets every
 * frame (bit 1: 0x922cd8 = GU 0x7fcbc, bit 2: 0x93c6c8 = GU 0xc0410, C; GU uEm069_00's 1/45 1/46 do the same, C).
 * Shape of nearly every class (C per row): the fake sleep (pose 1, at its end pose 2 and 300 f with cond-0 2), the
 * rise (frenzy on, pose 3, MEF 1016 + 1019 = the start burst), the roar (pose 4); `later` is the roar alone with the
 * frenzy on and MEF 1026 (or 1016 + 1026) at a frame. Not ported, every species: the roar's attack (attackEx at the
 * roar frame, e.g. Rathian (1, 8, 5)), its plain roar effect (0x93093c + 0xc0819c), the start sting 0x2fd110, class
 * effects 0x914dfc, Tigrex / Rathian turning 0x91db84, the state class reset 0x9167ec(this, 0) some rises do, and the
 * Apex branches of the shared helpers (MEF 1027 / 1028, 0x939c00). */
struct start_step {
    uint16_t mot;
    uint8_t flags, blend, roar, pose, pose_end, on, hold, cond0;
    uint16_t efx[2];            /* MEF ids posted at the step start (0: none) */
    uint16_t frame;             /* the motion frame of frame_efx */
    uint16_t frame_efx[2];      /* MEF ids posted at motion frame `frame` (0: none) */
    uint16_t wait;              /* frames after the motion end (with `hold`: after its start) */
    uint8_t apex;               /* Apex on at motion frame `frame` (the Apex action, s_apex_start) */
    uint16_t se;                /* the 4U sound 0x2fff1c posts with frame_efx (module/se4u.c) */
};
#define AB 3                    /* both roar flags */

/* Rathian, Rathalos (uEm001): first 1/31 1/32 (0x6e7e5c cases 0x1f 0x20) -> 1/33 = 0x6deaf0(2); later 1/34 = 0x6deaf0(3),
 * MEF 1026 at frame 110 (C) */
static const struct start_step s_em001_first[] = {
    { .mot = 0x12, .blend = 6, .roar = AB, .pose = 1, .pose_end = 2, .wait = 300, .cond0 = 2 },
    { .mot = 0x14, .blend = 4, .roar = AB, .pose = 3, .on = 1, .efx = { 1016, 1019 } },
    { .mot = 0x4, .blend = 10, .roar = AB, .pose = 4 }, { 0 } };
static const struct start_step s_em001_later[] = {
    { .mot = 0x4, .blend = 10, .roar = AB, .pose = 4, .on = 1, .frame = 110, .frame_efx = { 1026 } }, { 0 } };
/* Yian Kut-Ku (uEm007, 0x6f3a9c): first 1/34 1/35 1/36; later 1/37, 1026 at frame 112 (C) */
static const struct start_step s_em007_first[] = {
    { .mot = 0x12, .blend = 4, .roar = AB, .pose = 1, .pose_end = 2, .wait = 300, .cond0 = 2 },
    { .mot = 0x14, .blend = 8, .roar = AB, .pose = 3, .on = 1, .efx = { 1016, 1019 } },
    { .mot = 0x4, .blend = 4, .roar = AB, .pose = 4 }, { 0 } };
static const struct start_step s_em007_later[] = {
    { .mot = 0x4, .blend = 4, .roar = AB, .pose = 4, .on = 1, .frame = 112, .frame_efx = { 1026 } }, { 0 } };
/* Gypceros (uEm009): first 1/34 1/35 (0x6ffc1c) -> 1/36 = 0x6fcc04(1); later 1/38 = 0x6fcc04(2), 1026 at 43 (C) */
static const struct start_step s_em009_first[] = {
    { .mot = 0x12, .blend = 4, .roar = AB, .pose = 1, .pose_end = 2, .wait = 300, .cond0 = 2 },
    { .mot = 0x14, .blend = 8, .roar = AB, .pose = 3, .on = 1, .efx = { 1016, 1019 } },
    { .mot = 0x401, .blend = 4, .roar = AB, .pose = 4 }, { 0 } };
static const struct start_step s_em009_later[] = {
    { .mot = 0x401, .blend = 4, .roar = AB, .pose = 4, .on = 1, .frame = 43, .frame_efx = { 1026 } }, { 0 } };
/* Tigrex (uEm011): 1/18 (0x7086e4(0)) -> 1/19 (0x708860(0)) -> 1/29 (0x708140(1)); later 1/50 (0x708140(3)), MEF 1026 at
 * frame 132 (C). setMotionEx flags 0x11 every step. GU uEm032_00 keeps 1/18, 1/19, 1/29 with 4U's motions but has no
 * 1/50 (C) */
static const struct start_step s_em011_first[] = {
    { .mot = 0x16, .flags = 0x11, .blend = 4, .roar = AB, .pose = 1, .pose_end = 2, .wait = 300, .cond0 = 2 },
    { .mot = 0x15, .flags = 0x11, .blend = 8, .roar = AB, .pose = 3, .on = 1, .efx = { 1016, 1019 } },
    { .mot = 0x1a, .flags = 0x11, .blend = 12, .roar = AB, .pose = 4 }, { 0 } };
static const struct start_step s_em011_later[] = {
    { .mot = 0x1a, .flags = 0x11, .blend = 12, .roar = AB, .pose = 4, .on = 1, .frame = 132, .frame_efx = { 1026 } },
    { 0 } };
/* Velocidrome, Gendrome, Iodrome (uEm016): first 1/27 1/28 (0x721610) -> 1/29 = 0x71ee60(1); later 1/31 =
 * 0x71ee60(2), no roar flags, 1026 at 131 (C) */
static const struct start_step s_em016_first[] = {
    { .mot = 0x14, .blend = 4, .roar = AB, .pose = 1, .pose_end = 2, .wait = 300, .cond0 = 2 },
    { .mot = 0x30e, .blend = 6, .roar = AB, .pose = 3, .on = 1, .efx = { 1016, 1019 } },
    { .mot = 0x9, .blend = 8, .roar = AB, .pose = 4 }, { 0 } };
static const struct start_step s_em016_later[] = {
    { .mot = 0x9, .blend = 8, .pose = 4, .on = 1, .frame = 131, .frame_efx = { 1026 } }, { 0 } };
/* Congalala (uEm017): first 1/68 1/69 (0x72a794) -> 1/70 = 0x727418(3); later 1/72 = 0x727418(4), no roar flags, 1026
 * at 70 (C) */
static const struct start_step s_em017_first[] = {
    { .mot = 0x12, .blend = 4, .roar = AB, .pose = 1, .pose_end = 2, .wait = 300, .cond0 = 2 },
    { .mot = 0x10, .blend = 4, .roar = AB, .pose = 3, .on = 1, .efx = { 1016, 1019 } },
    { .mot = 0x14, .blend = 2, .roar = AB, .pose = 4 }, { 0 } };
static const struct start_step s_em017_later[] = {
    { .mot = 0x14, .blend = 2, .pose = 4, .on = 1, .frame = 70, .frame_efx = { 1026 } }, { 0 } };
/* Rajang (uEm019): first 1/90 = 0x730e0c(0): 0x17, then 0x18 held with pose 2 and the 300 f, -> 1/91 = 0x730fa8(0) ->
 * 1/92 = 0x7302e4(2); later 1/93 = 0x7302e4(3), 1026 at 74; 0x7302e4 blends 2 for arguments 2..5 (C) */
static const struct start_step s_em019_first[] = {
    { .mot = 0x17, .blend = 4, .roar = AB, .pose = 1 },
    { .mot = 0x18, .blend = 4, .roar = AB, .pose_end = 2, .hold = 1, .wait = 300, .cond0 = 2 },
    { .mot = 0x19, .blend = 8, .roar = AB, .pose = 3, .on = 1, .efx = { 1016, 1019 } },
    { .mot = 0x1d, .blend = 2, .roar = AB, .pose = 4 }, { 0 } };
static const struct start_step s_em019_later[] = {
    { .mot = 0x1d, .blend = 2, .roar = AB, .pose = 4, .on = 1, .frame = 74, .frame_efx = { 1026 } }, { 0 } };
/* Kecha Wacha (uEm020): first 1/9 1/10 (0x743ba8) -> 1/13 = 0x73e424(1); later 1/14 = 0x73e424(2), no roar flags,
 * 1016 + 1026 at 140 (C) */
static const struct start_step s_em020_first[] = {
    { .mot = 0x10, .blend = 4, .roar = AB, .pose = 1, .pose_end = 2, .wait = 300, .cond0 = 2 },
    { .mot = 0xf, .blend = 4, .roar = AB, .pose = 3, .on = 1, .efx = { 1016, 1019 } },
    { .mot = 0x13, .blend = 2, .roar = AB, .pose = 4 }, { 0 } };
static const struct start_step s_em020_later[] = {
    { .mot = 0x13, .blend = 2, .pose = 4, .on = 1, .frame = 140, .frame_efx = { 1016, 1026 } }, { 0 } };
/* Tetsucabra, Zamtrios, Tigerstripe (uEm022, shared by 4U ems 21 / 22 / 92; vt47 0x75a9b4 for 21, 0x75b758 for 22 / 92,
 * same writes): first 1/69 1/70 (0x755344, motions through 0x75d9f0 = setMotion) -> 1/71 = 0x74bca4(3); later 1/77 =
 * 0x74bca4(4), no roar flags, 1026 at 73 (C) */
static const struct start_step s_em022_first[] = {
    { .mot = 0x12, .blend = 6, .roar = AB, .pose = 1, .pose_end = 2, .wait = 300, .cond0 = 2 },
    { .mot = 0x14, .blend = 4, .roar = AB, .pose = 3, .on = 1, .efx = { 1016, 1019 } },
    { .mot = 0x4, .blend = 6, .roar = AB, .pose = 4 }, { 0 } };
static const struct start_step s_em022_later[] = {
    { .mot = 0x4, .blend = 6, .pose = 4, .on = 1, .frame = 73, .frame_efx = { 1026 } }, { 0 } };
/* Najarala, Tidal (uEm023): first 1/20 = 0x762300(0) (setMotionEx flags 1) -> 1/21 = 0x762490(0) -> 1/22 =
 * 0x761c1c(1); later 1/23 = 0x761c1c(3), 1016 + 1026 at 150 (C) */
static const struct start_step s_em023_first[] = {
    { .mot = 0x33, .flags = 0x1, .blend = 20, .roar = AB, .pose = 1, .pose_end = 2, .wait = 300, .cond0 = 2 },
    { .mot = 0x39, .blend = 8, .roar = AB, .pose = 3, .on = 1, .efx = { 1016, 1019 } },
    { .mot = 0x32, .blend = 12, .roar = AB, .pose = 4 }, { 0 } };
static const struct start_step s_em023_later[] = {
    { .mot = 0x32, .blend = 12, .roar = AB, .pose = 4, .on = 1, .frame = 150, .frame_efx = { 1016, 1026 } }, { 0 } };
/* Seltas, Desert Seltas (uEm025): first 1/38 = 0x77ee80, 1/39 (0x784bc0 case 0x27) -> 1/40 = 0x77d7e4(5); later 1/41 =
 * 0x77d7e4(6), no roar flags, 1026 at 27 (C) */
static const struct start_step s_em025_first[] = {
    { .mot = 0x12, .blend = 6, .roar = AB, .pose = 1, .pose_end = 2, .wait = 300, .cond0 = 2 },
    { .mot = 0x14, .blend = 8, .roar = AB, .pose = 3, .on = 1, .efx = { 1016, 1019 } },
    { .mot = 0x5, .blend = 10, .roar = AB, .pose = 4 }, { 0 } };
static const struct start_step s_em025_later[] = {
    { .mot = 0x5, .blend = 10, .pose = 4, .on = 1, .frame = 27, .frame_efx = { 1026 } }, { 0 } };
/* Seltas Queen (uEm026): first 1/43 1/44 (0x792ecc) -> 1/45 = 0x78cbc8(6); later 1/46 = 0x78cbc8(7), 1026 at 41 (C).
 * 1/44 and the roar pick their motion by em: 0x308 / 0x5 for em 26, 0x341 / 0x52 for the Desert Queen em 95 (C) */
static const struct start_step s_em026_first[] = {
    { .mot = 0x12, .blend = 6, .roar = AB, .pose = 1, .pose_end = 2, .wait = 300, .cond0 = 2 },
    { .mot = 0x308, .blend = 8, .roar = AB, .pose = 3, .on = 1, .efx = { 1016, 1019 } },
    { .mot = 0x5, .blend = 10, .roar = AB, .pose = 4 }, { 0 } };
static const struct start_step s_em026_later[] = {
    { .mot = 0x5, .blend = 10, .roar = AB, .pose = 4, .on = 1, .frame = 41, .frame_efx = { 1026 } }, { 0 } };
static const struct start_step s_em095_first[] = {
    { .mot = 0x12, .blend = 6, .roar = AB, .pose = 1, .pose_end = 2, .wait = 300, .cond0 = 2 },
    { .mot = 0x341, .blend = 8, .roar = AB, .pose = 3, .on = 1, .efx = { 1016, 1019 } },
    { .mot = 0x52, .blend = 10, .roar = AB, .pose = 4 }, { 0 } };
static const struct start_step s_em095_later[] = {
    { .mot = 0x52, .blend = 10, .roar = AB, .pose = 4, .on = 1, .frame = 41, .frame_efx = { 1026 } }, { 0 } };
/* Nerscylla, Shrouded (uEm027): first 1/31 = 0x7a0abc: 0x30e then 0x325, pose 2 and the 300 f from its motionCheck(1)
 * (taken as its end, S; 4U also calls 0xb05168 every frame of the wait, not ported), 1/32 (0x7a5c3c case 0x20) -> 1/33
 * = 0x79f644(9); later 1/40 = 0x79f644(10), 1026 at 27 (C) */
static const struct start_step s_em027_first[] = {
    { .mot = 0x30e, .flags = 0x11, .blend = 4, .roar = AB, .pose = 1 },
    { .mot = 0x325, .flags = 0x11, .blend = 4, .roar = AB, .pose_end = 2, .wait = 300, .cond0 = 2 },
    { .mot = 0x310, .flags = 0x11, .blend = 10, .roar = AB, .pose = 3, .on = 1, .efx = { 1016, 1019 } },
    { .mot = 0x5, .blend = 4, .roar = AB, .pose = 4 }, { 0 } };
static const struct start_step s_em027_later[] = {
    { .mot = 0x5, .blend = 4, .roar = AB, .pose = 4, .on = 1, .frame = 27, .frame_efx = { 1026 } }, { 0 } };
/* Yian Garuga (uEm030): first 1/19 1/20 (0x7c3f50) -> 1/21 = 0x7c1304(2); later 1/22 = 0x7c1304(3), 1026 at 60 (C) */
static const struct start_step s_em030_first[] = {
    { .mot = 0x12, .blend = 4, .roar = AB, .pose = 1, .pose_end = 2, .wait = 300, .cond0 = 2 },
    { .mot = 0x14, .blend = 8, .roar = AB, .pose = 3, .on = 1, .efx = { 1016, 1019 } },
    { .mot = 0x435, .blend = 4, .roar = AB, .pose = 4 }, { 0 } };
static const struct start_step s_em030_later[] = {
    { .mot = 0x435, .blend = 4, .roar = AB, .pose = 4, .on = 1, .frame = 60, .frame_efx = { 1026 } }, { 0 } };
/* Khezu (uEm036): first 1/37 1/38 (0x7f96b4; no cond-0 call in the wait) -> 1/39 = 0x7f3ba4(2); later 1/40 =
 * 0x7f3ba4(3), 1026 at 66 (C) */
static const struct start_step s_em036_first[] = {
    { .mot = 0x12, .blend = 4, .roar = AB, .pose = 1, .pose_end = 2, .wait = 300 },
    { .mot = 0x14, .blend = 4, .roar = AB, .pose = 3, .on = 1, .efx = { 1016, 1019 } },
    { .mot = 0x24, .flags = 0x11, .blend = 20, .roar = AB, .pose = 4 }, { 0 } };
static const struct start_step s_em036_later[] = {
    { .mot = 0x24, .flags = 0x11, .blend = 20, .roar = AB, .pose = 4, .on = 1, .frame = 66, .frame_efx = { 1026 } },
    { 0 } };
/* Basarios, Gravios, Black Gravios (uEm038, cat-1 dispatcher 0x9141c8): first 1/38 = 0x8011a4(0), 1/39 = 0x80131c(0)
 * -> 1/40 = 0x800b24(2); later 1/41 = 0x800b24(3), 1016 + 1026 at 120 (C) */
static const struct start_step s_em038_first[] = {
    { .mot = 0x12, .blend = 4, .roar = AB, .pose = 1, .pose_end = 2, .wait = 300, .cond0 = 2 },
    { .mot = 0x14, .blend = 8, .roar = AB, .pose = 3, .on = 1, .efx = { 1016, 1019 } },
    { .mot = 0x68, .blend = 6, .roar = AB, .pose = 4 }, { 0 } };
static const struct start_step s_em038_later[] = {
    { .mot = 0x68, .blend = 6, .roar = AB, .pose = 4, .on = 1, .frame = 120, .frame_efx = { 1016, 1026 } }, { 0 } };
/* Deviljho (uEm042): first 1/50 = 0x80d424(0), 1/51 = 0x80d59c(0) (its start posts 1019 alone) -> 1/52 = 0x80cc5c(2);
 * later 1/53 = 0x80cc5c(3), 1026 at 100 (C) */
static const struct start_step s_em042_first[] = {
    { .mot = 0x12, .blend = 4, .roar = AB, .pose = 1, .pose_end = 2, .wait = 300, .cond0 = 2 },
    { .mot = 0x307, .blend = 8, .roar = AB, .pose = 3, .on = 1, .efx = { 1019 } },
    { .mot = 0x5, .blend = 6, .roar = AB, .pose = 4 }, { 0 } };
static const struct start_step s_em042_later[] = {
    { .mot = 0x5, .blend = 6, .roar = AB, .pose = 4, .on = 1, .frame = 100, .frame_efx = { 1026 } }, { 0 } };
/* Brachydios (uEm044): first 1/16 1/17 (0x822464) -> 1/19 = 0x81c650(2) (1/17 skips 1/18); later 1/20 = 0x81c650(3),
 * no roar flags, 1026 at 94 (C) */
static const struct start_step s_em044_first[] = {
    { .mot = 0x28, .blend = 4, .roar = AB, .pose = 1, .pose_end = 2, .wait = 300, .cond0 = 2 },
    { .mot = 0x30d, .blend = 8, .roar = AB, .pose = 3, .on = 1, .efx = { 1016, 1019 } },
    { .mot = 0x4, .blend = 6, .roar = AB, .pose = 4 }, { 0 } };
static const struct start_step s_em044_later[] = {
    { .mot = 0x4, .blend = 6, .pose = 4, .on = 1, .frame = 94, .frame_efx = { 1026 } }, { 0 } };
/* Lagombi (uEm047): first 1/30 1/31 (0x83a1d4) -> 1/32 = 0x83ac2c(1); later 1/33 = 0x83ac2c(2), blend 0, 1026 at 64
 * (C) */
static const struct start_step s_em047_first[] = {
    { .mot = 0x12, .blend = 4, .roar = AB, .pose = 1, .pose_end = 2, .wait = 300, .cond0 = 2 },
    { .mot = 0x14, .blend = 8, .roar = AB, .pose = 3, .on = 1, .efx = { 1016, 1019 } },
    { .mot = 0x2, .blend = 0, .roar = AB, .pose = 4 }, { 0 } };
static const struct start_step s_em047_later[] = {
    { .mot = 0x2, .blend = 0, .roar = AB, .pose = 4, .on = 1, .frame = 64, .frame_efx = { 1026 } }, { 0 } };
/* Zinogre, Stygian (uEm048): first 1/35 = 0x847a40(0), 1/36 = 0x847bdc(0) -> 1/37 = 0x847274(2); later 1/39 =
 * 0x847274(3), 1026 at 66 (C; vt47's pose of 1/37 / 1/39 through a pointer, 4 as every class: S) */
static const struct start_step s_em048_first[] = {
    { .mot = 0xf, .blend = 4, .roar = AB, .pose = 1, .pose_end = 2, .wait = 300, .cond0 = 2 },
    { .mot = 0x305, .blend = 8, .roar = AB, .pose = 3, .on = 1, .efx = { 1016, 1019 } },
    { .mot = 0x314, .blend = 4, .roar = AB, .pose = 4 }, { 0 } };
static const struct start_step s_em048_later[] = {
    { .mot = 0x314, .blend = 4, .roar = AB, .pose = 4, .on = 1, .frame = 66, .frame_efx = { 1026 } }, { 0 } };
/* Seregios (uEm088): first 1/31 = 0x8ab5c4(0), 1/32 = 0x8ab740(0) (1019 alone) -> 1/33 = 0x8aafcc(2); later 1/34 =
 * 0x8aafcc(3), 1026 at motionCheck frame 66 (C) */
static const struct start_step s_em088_first[] = {
    { .mot = 0x30e, .blend = 6, .roar = AB, .pose = 1, .pose_end = 2, .wait = 300, .cond0 = 2 },
    { .mot = 0x14, .blend = 4, .roar = AB, .pose = 3, .on = 1, .efx = { 1019 } },
    { .mot = 0x4, .blend = 10, .roar = AB, .pose = 4 }, { 0 } };
static const struct start_step s_em088_later[] = {
    { .mot = 0x4, .blend = 10, .roar = AB, .pose = 4, .on = 1, .frame = 66, .frame_efx = { 1026 } }, { 0 } };
/* Diablos (uEm099): first 1/20 = 0x8cd280(0), 1/21 = 0x8cd410(0) -> 1/22 = 0x8ccb68(2); later 1/23 = 0x8ccb68(3), 1026
 * at 110 (C) */
static const struct start_step s_em099_first[] = {
    { .mot = 0x12, .blend = 6, .roar = AB, .pose = 1, .pose_end = 2, .wait = 300, .cond0 = 2 },
    { .mot = 0x14, .blend = 4, .roar = AB, .pose = 3, .on = 1, .efx = { 1016, 1019 } },
    { .mot = 0x4, .blend = 10, .roar = AB, .pose = 4 }, { 0 } };
static const struct start_step s_em099_later[] = {
    { .mot = 0x4, .blend = 10, .roar = AB, .pose = 4, .on = 1, .frame = 110, .frame_efx = { 1026 } }, { 0 } };
/* Monoblos (uEm101): first 1/22 1/23 (0x8ddf24) -> 1/24 = 0x8d9c9c(2) (no roar flags, its motion one frame late); later
 * 1/34 = 0x8d9c9c(3), 1026 at 112 (C) */
static const struct start_step s_em101_first[] = {
    { .mot = 0x12, .blend = 6, .roar = AB, .pose = 1, .pose_end = 2, .wait = 300, .cond0 = 2 },
    { .mot = 0x14, .blend = 4, .roar = AB, .pose = 3, .on = 1, .efx = { 1016, 1019 } },
    { .mot = 0x404, .blend = 10, .pose = 4 }, { 0 } };
static const struct start_step s_em101_later[] = {
    { .mot = 0x404, .blend = 10, .pose = 4, .on = 1, .frame = 112, .frame_efx = { 1026 } }, { 0 } };
/* Cephadrome (uEm105): first 1/19 = 0x8f3404: 0x12, then 0x13 held with pose 2 (em 105 only) and the 300 f, 1/20
 * (0x8f71e4 case 0x14) -> 1/21 = 0x8f3b40(0); later 1/26 = 0x8f3b40(1), 1026 at 78 (C) */
static const struct start_step s_em105_first[] = {
    { .mot = 0x12, .blend = 6, .roar = AB, .pose = 1 },
    { .mot = 0x13, .blend = 6, .roar = AB, .pose_end = 2, .hold = 1, .wait = 300, .cond0 = 2 },
    { .mot = 0x14, .blend = 4, .roar = AB, .pose = 3, .on = 1, .efx = { 1016, 1019 } },
    { .mot = 0x206, .blend = 6, .roar = AB, .pose = 4 }, { 0 } };
static const struct start_step s_em105_later[] = {
    { .mot = 0x206, .blend = 6, .roar = AB, .pose = 4, .on = 1, .frame = 78, .frame_efx = { 1026 } }, { 0 } };
/* Daimyo Hermitaur (uEm107): first 1/23 1/24 (0x900f74; no cond-0 call in the wait) -> 1/25 = 0x8fc934(1) (0x94f440 =
 * setMotion unless already playing); later 1/29 = 0x8fc934(2), 1016 + 1026 at 72 (C) */
static const struct start_step s_em107_first[] = {
    { .mot = 0x30b, .blend = 6, .roar = AB, .pose = 1, .pose_end = 2, .wait = 300 },
    { .mot = 0x11, .blend = 4, .roar = AB, .pose = 3, .on = 1, .efx = { 1016, 1019 } },
    { .mot = 0x2, .blend = 8, .roar = AB, .pose = 4 }, { 0 } };
static const struct start_step s_em107_later[] = {
    { .mot = 0x2, .blend = 8, .roar = AB, .pose = 4, .on = 1, .frame = 72, .frame_efx = { 1016, 1026 } }, { 0 } };

struct start_row { uint16_t gu_id; const struct start_step *first, *later; };
#define START_ROW(id, cls) { id, s_##cls##_first, s_##cls##_later }
static const struct start_row s_start[] = {
    START_ROW(0x01, em001), START_ROW(0x02, em001), START_ROW(0x08, em007), START_ROW(0x09, em009),
    START_ROW(0x20, em011), START_ROW(0x0e, em016), START_ROW(0x0f, em016), START_ROW(0x10, em016),
    START_ROW(0x15, em017), START_ROW(0x17, em019), START_ROW(0x41, em020), START_ROW(0x42, em022),
    START_ROW(0x43, em022), START_ROW(0x44, em023), START_ROW(0x4c, em025), START_ROW(0x45, em026),
    START_ROW(0x46, em027), START_ROW(0x12, em030), START_ROW(0x03, em036), START_ROW(0x04, em038),
    START_ROW(0x05, em038), START_ROW(0x2b, em042), START_ROW(0x3f, em044), START_ROW(0x3d, em047),
    START_ROW(0x39, em048), START_ROW(0x4d, em088), START_ROW(0x07, em099), START_ROW(0x11, em105),
    START_ROW(0x13, em107),
    /* the ports: their 4U class's rows (4U picks: BG 1/38 / 1/41, SZ 1/35 / 1/39, TZ 1/69 / 1/77, TN 1/20 / 1/23,
     * DS 1/38 / 1/41, DSQ 1/43 / 1/46, SN 1/31 / 1/40, MB 1/22 / 1/34; no em test on these paths but the Queen's) */
    START_ROW(0x105, em038), START_ROW(0x139, em048), START_ROW(0x143, em022), START_ROW(0x144, em023),
    START_ROW(0x14c, em025), START_ROW(0x145, em095), START_ROW(0x146, em027), START_ROW(0x107, em101),
    /* Black Diablos, Blue Yian Kut-Ku: 4U runs them on Diablos' / Kut-Ku's class (uEm099, uEm007) with the same group
     * 16 (em100_cmd's = em099_cmd's, em008.arc ships em007_cmd: C) and their motion banks are GU's (C); no em test in
     * those actions (S: none in uEm007's 1/x dispatcher or in uEm099's three start actions) */
    START_ROW(0x207, em099), START_ROW(0x108, em007),
    /* Pink Rathian, Azure Rathalos: 4U runs them on the Rath class uEm001 with em001_cmd (em003.arc / em004.arc ship
     * it, C) and Rathian's / Rathalos' motion banks 0..3 (GU's, C); the frenzy start actions take no em test (S, as
     * Rathian's 10/217 case 0x6e96d0: no em read on that path, C) */
    START_ROW(0x101, em001), START_ROW(0x102, em001),
};

/* the Apex action per species: 4U kind 21 = the EMC group 21 of the species' table, whose class condition (the one of
 * group 16, the W+0x544 / +0x545 test: S as there) picks (C, the 8 tables): a first Apex (W+0x544 and +0x545 clear:
 * the countdown states before their first Apex) -> the first chain, every later one -> the later action.
 * - first (C, every class: its fake-sleep, rise and roar helpers with the Apex argument, the branches at the action
 *   numbers of group 21; Tigrex 1/51 0x7086e4(1) -> 1/52 0x708860(1) -> 1/53 0x708140(4), Rajang 1/94..96, Najarala
 *   1/24..26, Gravios 1/42..44, Deviljho 1/54..56, Zinogre 1/40..42, Seregios 1/35..37, Diablos 1/24..26): the
 *   species' frenzy `first` chain of s_start played with the Apex arguments (frenzy_act's `ax`): the same
 *   motions, the pose byte + 5 (the fake sleep 6, at its end 7 with the 300 f and cond-0 2, the rise 8, the roar 9:
 *   Tigrex vt47 0x714eb4, C), and where the frenzy rise turns the frenzy on and posts MEF 1016 / 1019 with the
 *   frenzy sting, the Apex rise turns the Apex on (0x939c00(this, 0x20), 0x94c980, W+0x545) and posts MEF 1027, SE 432
 *   on joint 2 and the Apex sting (0x2fd110(.., 1): jingle 20); the Apex roar posts nothing (its plain roar effect is
 *   not ported, as the frenzy roar's). The lie-down's end also calls 4U's sound control 0x310104 (the pose-7 music:
 *   module/bgm.c reads the pose instead).
 * - later (the roar helper with argument 5, one step, C): the motion, blend and frame of the later frenzy roar
 *   (argument 3: the same code path), pose 9 at its start (vt47: W+0x545, pose 9), at the frame MEF 1028 instead of
 *   1026 and the Apex writes instead of the start sting; both roar flags (every helper sets them for 5) */
#define APEX_STEP(m, f, b, fr, s) { { .mot = m, .flags = f, .blend = b, .roar = AB, .pose = 9, .frame = fr, \
                                     .frame_efx = { 1028 }, .apex = 1, .se = s }, { 0 } }
static const struct start_step s_apx_tigrex[] = APEX_STEP(0x1a, 0x11, 12, 132, 432);    /* 0x708140(5) */
static const struct start_step s_apx_rajang[] = APEX_STEP(0x1d, 0, 2, 74, 432);         /* 0x7302e4(5) */
static const struct start_step s_apx_najarala[] = APEX_STEP(0x32, 0, 12, 150, 0);       /* 0x761c1c(5): no SE */
static const struct start_step s_apx_gravios[] = APEX_STEP(0x68, 0, 6, 120, 432);       /* 0x800b24(5) */
static const struct start_step s_apx_deviljho[] = APEX_STEP(0x5, 0, 6, 100, 432);       /* 0x80cc5c(5) */
static const struct start_step s_apx_zinogre[] = APEX_STEP(0x314, 0, 4, 66, 432);       /* 0x847274(5) */
static const struct start_step s_apx_seregios[] = APEX_STEP(0x4, 0, 10, 66, 432);       /* 0x8aafcc(5) */
static const struct start_step s_apx_diablos[] = APEX_STEP(0x4, 0, 10, 110, 432);       /* 0x8ccb68(5) */
/* the Apex Deviants' GU roars (notes/apex-deviants.md "Roar": GU's roar function of the class, motion / flags / blend,
 * the roar record's attack frame; motion lengths 203..431 f, C) */
/* the Raths 0xcf5f64, Nightcloak 0xffc2a4, Boltreaver 0x101e97c */
static const struct start_step s_dev_m4[] = APEX_STEP(0x4, 0, 10, 110, 432);
static const struct start_step s_dev_deadeye[] = APEX_STEP(0x435, 0, 4, 60, 432);      /* 0xdaa59c */
static const struct start_step s_dev_drilltusk[] = APEX_STEP(0x4, 0, 6, 73, 432);      /* 0xf5c9dc */
static const struct start_step s_dev_snowbaron[] = APEX_STEP(0x2, 0, 0, 64, 432);      /* 0xf2854c */
static const struct start_step s_dev_stonefist[] = APEX_STEP(0x2, 0, 8, 72, 432);      /* Daimyo's later roar row */
static const struct start_step s_dev_redhelm[] = APEX_STEP(0xd, 0, 4, 100, 432);       /* 0xf1e498, frame G (289 f) */
static const struct start_step s_dev_silverwind[] = APEX_STEP(0x1a, 0, 6, 110, 432);   /* 0xe4db70, frame G (293 f) */
static const struct start_step s_dev_crystalbeard[] = APEX_STEP(0xb, 0, 6, 100, 432);  /* 0xe94c28 */
static const struct start_step s_dev_hellblade[] = APEX_STEP(0x5, 0, 10, 100, 432);    /* 0x10042b8 */
static const struct start_step s_dev_rustrazor[] = APEX_STEP(0x3, 0, 4, 80, 432);      /* no roar record: G (243 f) */
static const struct start_step s_dev_soulseer[] = APEX_STEP(0x3, 0, 6, 88, 432);       /* 0x103d150 */
static const struct start_step s_dev_elderfrost[] = APEX_STEP(0x3, 0, 6, 150, 432);    /* 0x1058424 */
/* aura: the interval of the Apex em's MEF record 1030 (its own EFL, em1NN_100; 4U 0x919f38's Apex branch posts it, C) */
struct apex_row { uint16_t gu_id; const struct start_step *chain; uint8_t aura; };
static const struct apex_row s_apex_start[] = {
    { 0x20, s_apx_tigrex, 18 }, { 0x17, s_apx_rajang, 18 }, { 0x44, s_apx_najarala, 18 }, { 0x144, s_apx_najarala, 18 },
    { 0x05, s_apx_gravios, 18 }, { 0x2b, s_apx_deviljho, 18 }, { 0x39, s_apx_zinogre, 18 }, { 0x4d, s_apx_seregios, 24 },
    { 0x07, s_apx_diablos, 18 },
    /* the Apex Deviants (s_dev): the later Apex is the Deviant's GU roar (its bank 0 is the base's, C: a base's row
     * carries over), Apex on at the roar record's attack frame (S; G where marked: a frame inside the motion), the
     * aura interval of the Apex row's donor */
    { 0x420, s_apx_tigrex, 18 }, { 0x439, s_apx_zinogre, 18 }, { 0x407, s_apx_diablos, 18 },
    { 0x401, s_dev_m4, 24 }, { 0x402, s_dev_m4, 24 }, { 0x44f, s_dev_m4, 24 }, { 0x451, s_dev_m4, 24 },
    { 0x412, s_dev_deadeye, 24 }, { 0x442, s_dev_drilltusk, 18 }, { 0x43d, s_dev_snowbaron, 18 },
    { 0x413, s_dev_stonefist, 18 }, { 0x43c, s_dev_redhelm, 18 }, { 0x425, s_dev_silverwind, 18 },
    { 0x42d, s_dev_crystalbeard, 18 }, { 0x450, s_dev_hellblade, 18 }, { 0x414, s_dev_rustrazor, 18 },
    { 0x452, s_dev_soulseer, 18 }, { 0x453, s_dev_elderfrost, 18 },
};

/* Apex Deviants, a non-4U addition (notes/apex-deviants.md; apex_dev.h: their quests). A Deviant runs its base's GU
 * class and AI; its Apex state is the engine's, with the frenzy block (`frenzy`: speed, power, thresholds) and the
 * Apex row (`apex`: weakening thresholds, normal time) of a donor species, its base's own 4U data where it has one
 * (notes: "Donors", the maintainer's nearest body plan). The weakening topple is the frenzy block's 4U script
 * (`topple` 0) where the Deviant keeps those motions, else a GU topple of its class (notes: "Topple"). No crystal
 * (rewards = the matching permit quest's, frenzy_tally). */
#define TR(m, b, s, fl, c) { 0, &(const struct frenzy_mrec){ m, b, s, fl, c, 0 } }
#define TW(n) { 3, (const void *)(n) }
#define TEND { 255, 0 }
/* GU's 10/167 (10/148 where marked) motions, blends, start frames, flags; 4U's 240-f wait after the fall and its end
 * at the rise (GU's trailing motion left out), G */
static const struct frenzy_step s_top_redhelm[] = {
    TR(0x319, 2, 0, 0, 1), TR(0x303, 0, 26, 0, 1), TW(240), TR(0x304, 4, 0, 0, 4), TR(0x305, 6, 0, 0, 1), TEND };
static const struct frenzy_step s_top_snowbaron[] = {   /* 10/210: Lagombi's 4U script is empty (tools/frenzy4u.py) */
    TR(0x302, 2, 0, 0, 1), TW(240), TR(0x306, 4, 0, 0, 4), TR(0x308, 6, 0, 0, 1), TEND };
static const struct frenzy_step s_top_silverwind[] = {
    TR(0x30a, 2, 0, 0, 1), TW(240), TR(0x30b, 0, 0, 0, 4), TR(0x30c, 12, 12, 0, 1), TEND };
static const struct frenzy_step s_top_crystalbeard[] = {
    TR(0x306, 2, 0, 0, 1), TW(240), TR(0x312, 0, 0, 0, 4), TR(0x30d, 6, 0, 0, 1), TEND };
static const struct frenzy_step s_top_hellblade[] = {
    TR(0x304, 2, 0, 0, 1), TW(240), TR(0x306, 2, 0, 0, 4), TR(0x308, 6, 0, 0, 1), TEND };
static const struct frenzy_step s_top_nightcloak[] = {
    TR(0x303, 4, 0, 0, 1), TW(240), TR(0x305, 0, 0, 0, 4), TR(0x307, 4, 0, 0, 1), TEND };
static const struct frenzy_step s_top_rustrazor[] = {   /* 10/148 */
    TR(0x305, 4, 0, 0, 1), TW(240), TR(0x307, 4, 0, 0, 4), TR(0x309, 4, 0, 0, 1), TEND };
static const struct frenzy_step s_top_soulseer[] = {
    TR(0x303, 2, 0, 0x11, 1), TW(240), TR(0x304, 2, 0, 0x11, 4), TR(0x305, 4, 0, 0x11, 1), TEND };
static const struct frenzy_step s_top_boltreaver[] = {  /* 10/148 as GU's */
    TR(0x303, 4, 0, 0, 1), TW(240), TR(0x305, 0, 0, 0, 4), TR(0x307, 4, 0, 0, 1), TEND };
static const struct frenzy_step s_top_elderfrost[] = {
    TR(0x306, 6, 0, 0, 1), TW(240), TR(0x307, 0, 0, 0, 4), TR(0x308, 6, 0, 0, 1), TEND };
/* `idle`: the AI picks besides the combat idle (0, 1) that dev_idle ends, {cat, num} pairs up to 0xff: display-only
 * actions of the Deviant's table (motions and an end slot: no attack, move, state write or chain, C), never a state
 * move (Hellblade's heat, Elderfrost's snow coat). The maintainer's picks from renders of every candidate (2026-12-09):
 * all of them but the ones kept below (Grimclaw 1/2, 1/3, 1/5 + 1/27; Silverwind 1/26, 1/27; Boltreaver 1/10, 1/34;
 * Hellblade and Nightcloak 1/10; Stonefist and Rustrazor 1/27 + 1/30 + 1/31). Dreadqueen and Dreadking share their
 * table (em001_00_cmdtbl)
 * `eye`: the red eye's group in the Deviant's arc (shared/apex_deviants/tools/look_arc.py: the first free group from
 * 50; 0 = no eye mesh), shown while Apex with GU's eye groups `hide` hidden (two where the eye has two parts states,
 * Silverwind's and Boltreaver's, C) */
static const uint8_t s_idle_redhelm[] = { 1, 1, 1, 5, 0xff };
static const uint8_t s_idle_snowbaron[] = { 0, 0, 1, 1, 1, 5, 1, 29, 0xff };
static const uint8_t s_idle_stonefist[] = { 1, 3, 1, 4, 1, 9, 1, 50, 0xff };
static const uint8_t s_idle_raths[] = { 0, 2, 1, 1, 1, 10, 1, 11, 1, 12, 0xff };
static const uint8_t s_idle_drilltusk[] = { 1, 2, 1, 18, 1, 22, 1, 27, 0xff };
static const uint8_t s_idle_silverwind[] = { 1, 2, 1, 7, 1, 8, 1, 9, 1, 21, 1, 33, 1, 36, 0xff };
static const uint8_t s_idle_crystalbeard[] = { 1, 1, 1, 8, 1, 9, 1, 10, 1, 13, 0xff };
static const uint8_t s_idle_deadeye[] = { 0, 0, 0, 2, 1, 0, 1, 2, 1, 3, 1, 5, 1, 8, 0xff };
static const uint8_t s_idle_thunderlord[] = { 1, 0, 1, 10, 1, 22, 1, 27, 0xff };
static const uint8_t s_idle_grimclaw[] = { 1, 1, 1, 7, 1, 8, 1, 9, 1, 12, 1, 20, 0xff };
static const uint8_t s_idle_hellblade[] = { 1, 0, 1, 1, 1, 15, 1, 19, 1, 20, 0xff };
static const uint8_t s_idle_nightcloak[] = { 1, 1, 0xff };
static const uint8_t s_idle_rustrazor[] = { 1, 0, 1, 3, 1, 4, 1, 9, 0xff };
static const uint8_t s_idle_soulseer[] = { 1, 0, 1, 1, 1, 12, 0xff };
static const uint8_t s_idle_boltreaver[] = { 1, 1, 0xff };
static const uint8_t s_idle_elderfrost[] = { 1, 0, 1, 1, 1, 8, 1, 12, 0xff };
static const uint8_t s_idle_bloodbath[] = { 0, 2, 1, 1, 1, 2, 1, 9, 1, 11, 1, 12, 1, 13, 1, 14, 1, 36, 1, 37, 0xff };
struct dev_row { uint16_t gu_id, frenzy, apex; const struct frenzy_step *topple; const uint8_t *idle; uint8_t eye, hide[2]; };
static const struct dev_row s_dev[] = {
    { 0x43c, 0x3d, 0x17, s_top_redhelm, s_idle_redhelm, 50, { 2, 0 } },             /* Redhelm Arzuros: Lagombi, Rajang */
    { 0x43d, 0x3d, 0x17, s_top_snowbaron, s_idle_snowbaron, 50, { 4, 0 } },         /* Snowbaron Lagombi: own, Rajang */
    { 0x413, 0x13, 0x05, 0, s_idle_stonefist, 0, { 0, 0 } },                        /* Stonefist Hermitaur: own (Daimyo), Gravios */
    { 0x401, 0x01, 0x4d, 0, s_idle_raths, 50, { 9, 0 } },                           /* Dreadqueen Rathian: own, Seregios */
    { 0x442, 0x42, 0x07, 0, s_idle_drilltusk, 50, { 1, 0 } },                       /* Drilltusk Tetsucabra: own, Diablos */
    { 0x425, 0x20, 0x20, s_top_silverwind, s_idle_silverwind, 50, { 8, 7 } },       /* Silverwind Nargacuga: Tigrex, Tigrex */
    { 0x42d, 0x2b, 0x2b, s_top_crystalbeard, s_idle_crystalbeard, 50, { 13, 0 } },  /* Crystalbeard Uragaan: Deviljho, Deviljho */
    { 0x412, 0x12, 0x4d, 0, s_idle_deadeye, 50, { 11, 0 } },                        /* Deadeye Yian Garuga: own, Seregios */
    { 0x402, 0x02, 0x4d, 0, s_idle_raths, 50, { 9, 0 } },                           /* Dreadking Rathalos: own, Seregios */
    { 0x439, 0x39, 0x39, 0, s_idle_thunderlord, 50, { 26, 0 } },                    /* Thunderlord Zinogre: own, own */
    { 0x420, 0x20, 0x20, 0, s_idle_grimclaw, 50, { 1, 0 } },                        /* Grimclaw Tigrex: own, own */
    { 0x450, 0x2b, 0x2b, s_top_hellblade, s_idle_hellblade, 50, { 8, 0 } },         /* Hellblade Glavenus: Deviljho, Deviljho */
    { 0x44f, 0x12, 0x4d, s_top_nightcloak, s_idle_nightcloak, 50, { 5, 0 } },       /* Nightcloak Malfestio: Yian Garuga, Seregios */
    { 0x414, 0x13, 0x05, s_top_rustrazor, s_idle_rustrazor, 0, { 0, 0 } },          /* Rustrazor Ceanataur: Daimyo, Gravios */
    { 0x452, 0x39, 0x39, s_top_soulseer, s_idle_soulseer, 0, { 0, 0 } },            /* Soulseer Mizutsune: Zinogre, Zinogre */
    { 0x451, 0x4d, 0x4d, s_top_boltreaver, s_idle_boltreaver, 53, { 2, 52 } },      /* Boltreaver Astalos: Seregios, Seregios */
    { 0x453, 0x15, 0x17, s_top_elderfrost, s_idle_elderfrost, 50, { 2, 0 } },       /* Elderfrost Gammoth: Congalala, Rajang */
    { 0x407, 0x07, 0x07, 0, s_idle_bloodbath, 50, { 5, 0 } },                       /* Bloodbath Diablos: own, own */
};
#undef TR
#undef TW
#undef TEND

static const struct dev_row *dev_row_of(uint16_t id)
{
    for (uint32_t i = 0; i < sizeof s_dev / sizeof s_dev[0]; i++) if (s_dev[i].gu_id == id) return &s_dev[i];
    return 0;
}

/* Aggression while Apex, by the quest's level G2 / G4 / EX (the maintainer's decision 15 of 2026-12-09, non-4U):
 * `skip` % of the AI's idle picks end at once, so the next think picks again (dev_idle), `wait` x an AI think wait
 * (frenzy_dev_wait), `rage` x a rage's length; EX holds the rage the whole Apex time in combat instead (dev_frame).
 * `tired` x the tired gauge's gain the whole quest (frenzy_dev_tired): tiredness fades out by level, none at EX.
 * Harder to weaken (the maintainer, 2026-12-09): `thr` x the weakening threshold (apex_threshold, its +140 steps
 * too), `normal_s` the seconds it stays normal after a weakening, at least `min_s` (apex_weaken; 4U: 130 / 60) */
static const struct { uint8_t skip; float wait, rage, tired, thr; uint8_t normal_s, min_s; } s_dev_level[3] = {
    { 35, 0.75f, 1.5f, 0.6f, 1.25f, 100, 45 }, { 70, 0.5f, 2.0f, 0.3f, 1.5f, 75, 35 },
    { 100, 0.25f, 0.0f, 0.0f, 2.0f, 50, 25 } };
#define DEV_SKIP_MAX 4          /* idles ended in a row before one plays: an AI that only idles there (no target) */

/* the aura per species: 4U's MEF records 1013 / 1014 / 1015 (frenzied / + enraged / + tired) and the pose's 1018 have the
 * same ids in every species' MEF (4U 0x919f38 posts them by id, C), so a row holds only their intervals (record +0x14)
 * and their joint (logged; the PEL record carries it) */
#define AURA_PEL 3000         /* PEL u list 2 id = MEF id + 3000 (tools/frenzy_arc.py) */
struct aura_row { uint16_t gu_id; uint8_t joint; uint8_t iv[4]; };
static const struct aura_row s_aura[] = {
    /* the 29 GU-native species: their 4U MEF emNNN_0 (the effect family of tools/frenzy_arc.py EFFECT_FAMILY), C */
    { 0x01, 3, { 40, 20, 30, 40 } },    /* Rathian em001 */
    { 0x02, 3, { 40, 20, 30, 40 } },    /* Rathalos em002 (Rathian's em001 effects) */
    { 0x08, 3, { 40, 20, 30, 40 } },    /* Yian Kut-Ku em007 (1015 on joint 4) */
    { 0x09, 3, { 40, 20, 30, 45 } },    /* Gypceros em009 */
    { 0x20, 3, { 40, 20, 30, 40 } },    /* Tigrex em011: em011_017 elements 0 / 1 / 2, 1018 em011_018 */
    { 0x0f, 103, { 40, 20, 30, 55 } },  /* Gendrome em013 (Velocidrome's em016 effects; 1015 on joint 2) */
    { 0x10, 103, { 40, 20, 30, 55 } },  /* Iodrome em014 (em016 effects) */
    { 0x0e, 103, { 40, 20, 30, 55 } },  /* Velocidrome em016 */
    { 0x15, 3, { 40, 20, 30, 80 } },    /* Congalala em017 */
    { 0x17, 3, { 40, 30, 30, 55 } },    /* Rajang em019 */
    { 0x41, 4, { 40, 30, 40, 50 } },    /* Kecha Wacha em020 (1015 and 1018 on joint 3) */
    { 0x42, 3, { 40, 20, 30, 40 } },    /* Tetsucabra em021 (1015 on joint 132) */
    { 0x43, 3, { 40, 20, 30, 40 } },    /* Zamtrios em022 (1015 on joint 132) */
    { 0x44, 11, { 40, 20, 30, 40 } },   /* Najarala em023 (1015 on 12, 1018 on 13) */
    { 0x4c, 1, { 40, 20, 30, 60 } },    /* Seltas em025 */
    { 0x45, 1, { 40, 20, 30, 40 } },    /* Seltas Queen em026: em026_002 elements 0 / 1 / 2 */
    { 0x46, 1, { 40, 20, 30, 40 } },    /* Nerscylla em027 */
    { 0x12, 3, { 40, 20, 30, 40 } },    /* Yian Garuga em030 (1015 on joint 4) */
    { 0x03, 3, { 40, 20, 30, 70 } },    /* Khezu em036 */
    { 0x04, 3, { 40, 20, 30, 60 } },    /* Basarios em038 */
    { 0x05, 3, { 40, 20, 30, 60 } },    /* Gravios em040 */
    { 0x2b, 3, { 40, 30, 30, 40 } },    /* Deviljho em042 */
    { 0x3f, 4, { 40, 20, 30, 40 } },    /* Brachydios em044 */
    { 0x3d, 3, { 40, 20, 30, 60 } },    /* Lagombi em047 */
    { 0x39, 3, { 40, 20, 30, 60 } },    /* Zinogre em048 */
    { 0x4d, 3, { 40, 20, 30, 40 } },    /* Seregios em088 */
    { 0x07, 3, { 40, 20, 30, 40 } },    /* Diablos em099 */
    { 0x11, 3, { 40, 20, 30, 40 } },    /* Cephadrome em105 */
    { 0x13, 1, { 40, 30, 30, 40 } },    /* Daimyo Hermitaur em107 */
    /* the ports (their 4U MEFs, C; the joint of 1013 / 1014; a 1015 on another joint is in its PEL record) */
    { 0x105, 3, { 40, 20, 30, 60 } },   /* Black Gravios: em040_0 in em041.arc */
    { 0x139, 3, { 40, 20, 30, 60 } },   /* Stygian Zinogre: em048_0 in em049.arc */
    { 0x143, 3, { 40, 20, 30, 40 } },   /* Tigerstripe Zamtrios em092 (1015 on joint 132) */
    { 0x144, 11, { 40, 20, 30, 40 } },  /* Tidal Najarala em093 (1015 on 12, 1018 on 13) */
    { 0x14c, 1, { 40, 20, 30, 60 } },   /* Desert Seltas em094 */
    { 0x145, 1, { 40, 20, 30, 40 } },   /* Desert Seltas Queen em095 */
    { 0x146, 1, { 40, 20, 30, 40 } },   /* Shrouded Nerscylla em096 */
    { 0x107, 4, { 40, 20, 30, 40 } },   /* Monoblos em101 (1015 and 1018 on 3) */
    { 0x207, 3, { 40, 20, 30, 40 } },   /* Black Diablos: em099_0 in em100.arc */
    { 0x108, 3, { 40, 20, 30, 40 } },   /* Blue Yian Kut-Ku: em007_0 in em008.arc (1015 on joint 4) */
    { 0x101, 3, { 40, 20, 30, 40 } },   /* Pink Rathian: em001_0 in em003.arc (her arc's PEL u, add_aura) */
    { 0x102, 3, { 40, 20, 30, 40 } },   /* Azure Rathalos: em001_0 in em004.arc */
    /* the Apex Deviants (s_dev): their Apex donor's 4U MEF 1013 every 40 f (every 4U Apex MEF, C) on the head joint
     * of shared/apex_deviants/tools/look_arc.py DEVIANTS; Apex only, so no enraged / tired / pose records */
    { 0x43c, 3, { 40, 0, 0, 0 } }, { 0x43d, 3, { 40, 0, 0, 0 } }, { 0x413, 1, { 40, 0, 0, 0 } },
    { 0x401, 3, { 40, 0, 0, 0 } }, { 0x442, 3, { 40, 0, 0, 0 } }, { 0x425, 2, { 40, 0, 0, 0 } },
    { 0x42d, 3, { 40, 0, 0, 0 } }, { 0x412, 3, { 40, 0, 0, 0 } }, { 0x402, 3, { 40, 0, 0, 0 } },
    { 0x439, 3, { 40, 0, 0, 0 } }, { 0x420, 3, { 40, 0, 0, 0 } }, { 0x450, 3, { 40, 0, 0, 0 } },
    { 0x44f, 3, { 40, 0, 0, 0 } }, { 0x414, 1, { 40, 0, 0, 0 } }, { 0x452, 3, { 40, 0, 0, 0 } },
    { 0x451, 3, { 40, 0, 0, 0 } }, { 0x453, 2, { 40, 0, 0, 0 } }, { 0x407, 3, { 40, 0, 0, 0 } },
};

struct frz {
    void *self;
    const struct frenzy_species *sp;
    uint32_t quest;
    uint16_t id, serial;        /* serial: the last action start seen (EN_ACT_SERIAL) */
    uint8_t type;               /* 4U mVirusType, the spawn state */
    uint8_t on, pending, once;  /* mVirusMonster, mPreVirusMonster, W+0x544 */
    uint8_t times, look, step;  /* times overcome (W+0x7af3), the look shown (0, 1 Lv1, 2 Lv2), our actions' step */
    uint8_t chain, phase, pose; /* the start's chain (0 first, 1 later), its step's phase, 4U W+0x790d */
    float step_t;               /* the start step's wait */
    uint8_t vis_logged;         /* the overlay state last logged + 1 */
    uint8_t vis_kept;           /* frenzy_frame's view of group 50's bit last logged + 1 */
    uint8_t aura_logged;        /* the aura state last logged + 1 (TEST_FRENZY; the Apex aura in every build) */
    uint8_t crystal;            /* its crystal entry was added (frenzy_tally) */
    uint8_t alert_logged;       /* an Apex row's alert (REC_ALERT) last logged + 1 */
    float aura, apex_aura;      /* 4U W+0x7938: the 1013 timer, W+0x793c: the Apex aura's 1030 timer */
    float since;                /* frames since the last weakening (or the spawn), then since the Apex fell due (log) */
    int16_t counter, thr;       /* W+0x7af6, W+0x7af4 */
    float wait, window, cooldown, decay;   /* mVirusWaitTimer, mAntiVirusWaitTimer, mVirusChangeTimer, W+0x7af8 */
    uint16_t sid;               /* the ID of the species tables: an Apex ID's base (species_id) */
    const struct frenzy_apex *ap;          /* the Apex row of an Apex state (type >= 9), else 0 */
    uint8_t apex, apex_once, apex_pending; /* W+0x7e80 bit 0x20, W+0x545, the Apex action due (0x94ca24) */
    uint8_t weak_times;         /* W+0x7ae6 */
    const struct dev_row *dev;  /* an Apex Deviant's row (s_dev), else 0 */
    uint8_t level;              /* its quest's level: 0 G2, 1 G4, 2 EX (s_dev_level) */
    uint8_t ai_pick, skips;     /* the next action start is an AI pick (dev_idle); idles it ended in a row */
    uint8_t raged;              /* GU's rage state seen at the last update (dev_frame) */
    int16_t weak, weak_thr;     /* W+0x7aea, W+0x7ae8 */
    float apex_wait, weak_decay;           /* mPerfectVirusWaitTimer W+0x7ae0, W+0x7aec */
    /* playtest 3's Battlequarters diagnostics (silence at alert 2, slow Apex): bgm_diag, frenzy_frame, frenzy_speed_act */
    uint32_t bgm_last[2];       /* GU's music state last logged */
    uint8_t bgm_n, sum_n, speed_n;         /* lines logged */
    uint16_t frames, acts[3];   /* updates, action starts (move, attack, other) since the last summary */
    float dt_sum;
};
#define ACTIVE(f) ((f)->on || (f)->apex)   /* 4U's (W+0x53a or Apex) */
#define FRZ_N 16                /* the enemy manager has 10 monster slots */
static struct frz s_frz[FRZ_N];
/* playtest 4: the speed numbers match Sunken Hollow's and the maintainer thinks only the monsters are slow on
 * Battlequarters: real time (the frame rate) and ground covered per summary, per s_frz entry, reset at its first update
 * (outside struct frz: its clear at frenzy_dtor stays inline) */
static struct { uint32_t t0; float dist, last[2]; } s_walk[FRZ_N];
#define STEP_MAX 300.0f         /* a longer step in one update is an area change, not ground covered */
/* the virus patches' state per s_frz entry (header: Virus patches; outside struct frz too), reset at frenzy_dtor */
static struct {
    uint8_t cat, live;          /* the action's category, s_area's record registered (1) or not */
    uint8_t infected;           /* the local hunter was infected by this area (patch_infect) */
    uint16_t serial;            /* the action last seen (EN_ACT_SERIAL) */
    float gap;
    float hum;                  /* frames to the hum's next request (PATCH_SE_LOOP) */
} s_patch[FRZ_N];
/* GU Gore's area record (his work +0xcac0, 0x40 bytes; 0x6a008 reads serial, area, pos, radius from the manager) */
static struct virus_area {
    uint8_t serial, area, pad[14];  /* 0xff = free; the map area a hunter must be in */
    float pos[4];               /* +0x10 the ground point */
    uint32_t ang[3];            /* +0x20 the angles given (no reader found) */
    float radius, life;         /* +0x2c, +0x30 */
    uint32_t zero;
    void *eff;                  /* +0x38 the record-30 effect */
    uint32_t pad2;
} s_area[FRZ_N];
_Static_assert(sizeof(struct virus_area) == 0x40, "GU's area record");
static void bgm_load(void);     /* frenzy_bgm, below */
static void bgm_diag(struct frz *f);
static uint32_t s_bgm_last;     /* frenzy_bgm's last answer, reset at a spawn: each quest logs its first pick */
static uint32_t s_sting;        /* the unit key + 1 of the notice whose GU sting frenzy_notice replaced (frenzy_wait) */
static void *s_pack, *s_unpack; /* the monster whose action message is being packed / unpacked */
static uint32_t s_rand = 0x2545f491u;

static uint32_t rnd(void)
{
    s_rand ^= s_rand << 13;
    s_rand ^= s_rand >> 17;
    s_rand ^= s_rand << 5;
    return s_rand;
}

/* the state of ID id in boss slot `slot` of the quest (slot < 0: any row of the ID, for the arc); an Apex Deviant
 * quest's Deviant is Apex at spawn (state 9) in any slot (apex_dev.h) */
static uint8_t quest_state(uint32_t quest, uint16_t id, int slot)
{
    uint32_t src = apex_dev_source(quest);
    if (src) return id == apex_dev_monster(src) ? 9 : 0;
    for (const struct frenzy_quest *q = s_quests; quest && q->quest; q++)
        if (q->quest == quest && q->em_id == id && (slot < 0 || !q->slot || q->slot == slot + 1)) return q->state;
    return 0;
}

#define QUEST_SLOT  0x12d4u   /* 5 x 16 B: u32 spawn serial, u16 ID (header: boss slot) */
#define REC_SERIAL  0x1b6     /* u16 spawn serial */
static int boss_slot(void *self)
{
    const uint8_t *q = *(uint8_t **)MAIN(QUEST_MGR);
    uint16_t serial = FIELD(uint16_t, REC(self), REC_SERIAL);
    for (int i = 0; q && i < 5; i++)
        if (FIELD(uint16_t, q, QUEST_SLOT + 4 + 16 * i) && (uint16_t)FIELD(uint32_t, q, QUEST_SLOT + 16 * i) == serial)
            return i;
    return -1;
}

/* the species' frenzy arc enemy\emNNN_15.arc is installed (checked once per species); a Deviant's (variant 4) is its
 * Apex Deviant arc emNNN_14.arc (frenzy_arc_path) */
typedef uint32_t (*fsEntryType_t)(uint32_t *type, const char *path);
#define fsEntryType FN(fsEntryType_t, 0x13f049c)     /* nn::fs::GetEntryType (port.c) */
static int arc_installed(uint16_t id)
{
    static uint8_t s_state[2][256];                 /* by Deviant or not, em number: 0 not checked, 1 yes, 2 no */
    uint32_t em = id & 0xff, type = 0, dev = (id >> 8 & 15) == 4;
    uint8_t *st = &s_state[dev][em];
    char path[48], *p = path;
    if (!*st) {
        for (const char *c = "app:/nativeNX/arc/enemy/em"; *c; ) *p++ = *c++;
        *p++ = (char)('0' + em / 100); *p++ = (char)('0' + em / 10 % 10); *p++ = (char)('0' + em % 10);
        for (const char *c = dev ? "_14.arc" : "_15.arc"; (*p++ = *c++); ) ;
        *st = !fsEntryType(&type, path) && type == 1 ? 1 : 2;
        logf("frenzy: %s %s", path, *st == 1 ? "installed" : dev ? "NOT installed (no Apex Deviants package)" :
             "NOT installed (no frenzy package)");
    }
    return *st == 1;
}

int frenzy_quest_ready(uint32_t quest)
{
    uint32_t src = apex_dev_source(quest);
    if (src) return arc_installed(apex_dev_monster(src));
    for (const struct frenzy_quest *q = s_quests; quest && q->quest; q++)
        if (q->quest == quest && port_by_em(q->em_id) < 0 && !arc_installed(q->em_id)) return 0;
    return 1;
}

static struct frz *find(void *self)
{
    for (int i = 0; self && i < FRZ_N; i++) if (s_frz[i].self == self) return &s_frz[i];
    return 0;
}

static struct frz *find_rec(const uint8_t *rec)
{
    for (int i = 0; rec && i < FRZ_N; i++) if (s_frz[i].self && REC(s_frz[i].self) == rec) return &s_frz[i];
    return 0;
}

static int16_t threshold(const struct frz *f)
{
    void *q = *(void **)MAIN(QUEST_MGR);
    int g = q && questRank(q) > 4;
    int16_t t = (int16_t)((g ? f->sp->thr_g : f->sp->thr) + THR_STEP * f->times);
#ifdef TEST_FRENZY
    logf("frenzy: %x test threshold %d instead of 4U's %d", f->id, TEST_THR, t);   /* the topple before the kill */
    t = TEST_THR;
#endif
    return t;
}

/* 4U 0x94c878: rank class 2 -> 115, else the default table (the alternative needs 4U's quest flag 0x40000, which GU's
 * quests do not carry: not ported); + 140 per earlier weakening */
#define WEAK_STEP   140
static int16_t apex_threshold(const struct frz *f)
{
    void *q = *(void **)MAIN(QUEST_MGR);
    int16_t t = (int16_t)((q && questRank(q) == 2 ? 115 : f->ap->thr) + WEAK_STEP * f->weak_times);
    if (f->dev) t = (int16_t)(t * s_dev_level[f->level].thr);   /* an Apex Deviant: harder by level (s_dev_level) */
#ifdef TEST_FRENZY
    logf("frenzy: %x test weaken threshold %d instead of 4U's %d", f->id, TEST_THR, t);
    t = TEST_THR;
#endif
    return t;
}

/* 4U 0x68e524: a tick every step_s from after_s, each with chance %, else max_s (S: the first tick at after_s) */
static float timer_of(const struct frenzy_timer *t)
{
    if (t->step_s != 0xffff)
        for (uint32_t s = t->after_s; s < t->max_s; s += t->step_s)
            if (rnd() % 100 < t->chance) return 60.0f * (float)s;
    return 60.0f * (float)t->max_s;
}

static const struct frenzy_timer *timer_b(const struct frz *f)
{
    return &frenzy_timer_b[f->type >= 2 ? f->type - 2 : 0];   /* state 1: record 0 (G: 4U's index for it not read) */
}

/* 4U 0x93f6e4 */
static void spawn(struct frz *f)
{
    f->counter = 0;
    f->decay = DECAY_STEP_F;
    f->thr = threshold(f);
    if (f->type == 1) {
        f->on = f->once = 1;
        f->window = WINDOW_F;
        f->pose = 4;                                    /* 0x93f6e4's tail: 4 if frenzied, else 0 (C) */
    } else if (f->type >= 2 && f->type <= 5) {
        f->wait = timer_of(&frenzy_timer_a[f->type - 2]);
    } else if (f->ap) {
        static const uint8_t s_r20[] = { 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19 }, s_r21[] = { 10, 11, 12, 13, 0 };
        uint32_t s;
        if (f->type == 20) f->type = s_r20[rnd() % sizeof s_r20];   /* 0x6b6f90 (S: uniform) */
        else if (f->type == 21) f->type = s_r21[rnd() % sizeof s_r21];
        f->weak_decay = DECAY_STEP_F;
        f->weak_thr = apex_threshold(f);
        if (f->type == 9) {
            f->apex = f->apex_once = 1;
            f->window = WINDOW_F;
            f->pose = 9;                                /* 0x93fbdc: 9 for an Apex species with the bit (C) */
        } else {                                        /* the countdown seconds (0x93f78c's cases, C) */
            s = f->type == 10 || f->type == 14 || f->type == 24 ? 60 : f->type == 11 || f->type == 15 || f->type == 23
                ? 120 : f->type == 12 || f->type == 16 || f->type == 18 ? 180 : f->type == 22 ? 600 : 300;
            if (f->type) f->apex_wait = 60.0f * (float)s;
            else f->ap = 0;                             /* state 21 rolled 0: no Apex */
        }
        logf("frenzy: spawn %x quest %u Apex state %u (4U em %u): Apex %u, countdown %u f, weaken threshold %d", f->id,
             f->quest, f->type, f->ap ? f->ap->em4u : 0, f->apex, (uint32_t)f->apex_wait, f->weak_thr);
        return;
    } else if (f->type >= 9) {
        logf("frenzy: %x state %u: no Apex row for species %x (tools/frenzy4u.py APEX): no Apex", f->id, f->type, f->sid);
    }
    logf("frenzy: spawn %x (4U em %u) quest %u state %u: frenzied %u, timer %u f, threshold %d", f->id, f->sp->em4u,
         f->quest, f->type, f->on, (uint32_t)f->wait, f->thr);
}

/* the species tables' ID: an Apex registry ID (variant 3) reads its base's rows (Apex Tidal 0x344: the Tidal port 0x144) */
static uint16_t species_id(uint16_t id)
{
    if ((id >> 8 & 15) == 3)
        for (int k = 0; k < FRENZY_APEX_N; k++) if ((frenzy_apex[k].gu_id & 0xff) == (id & 0xff)) return frenzy_apex[k].gu_id;
    return id;
}

static struct frz *state_of(void *self)
{
    struct frz *f = find(self);
    uint16_t id = FIELD(uint16_t, self, EN_ID), sid, aid;
    const struct dev_row *dv;
    uint32_t quest;
    uint8_t type;
    if (f) return f;
    quest = port_quest_id();
    if (!(type = quest_state(quest, id, boss_slot(self))) || type == FRENZY_ARC_ONLY) return 0;
    dv = dev_row_of(id);                                /* a Deviant: its donors' tables, its own rows by its ID */
    sid = dv ? dv->frenzy : species_id(id);
    aid = dv ? dv->apex : sid;
    for (int k = 0; k < FRENZY_SPECIES_N; k++) {
        if (frenzy_species[k].gu_id != sid) continue;
        for (int i = 0; i < FRZ_N; i++) {
            if (s_frz[i].self) continue;
            f = &s_frz[i];
            *f = (struct frz){ .self = self, .sp = &frenzy_species[k], .quest = quest, .id = id, .sid = dv ? id : sid,
                               .type = type, .serial = FIELD(uint16_t, self, EN_ACT_SERIAL), .dev = dv,
                               .level = (uint8_t)(dv ? apex_dev_level(apex_dev_source(quest)) : 0) };
            for (int a = 0; type >= 9 && a < FRENZY_APEX_N; a++)
                if (frenzy_apex[a].gu_id == aid) f->ap = &frenzy_apex[a];
            if (dv)
                logf("frenzy: Deviant %x, quest level %u: frenzy block of %x, Apex row of %x, %s topple", id, f->level,
                     sid, aid, dv->topple ? "GU" : "4U");
            uint8_t *q = *(uint8_t **)MAIN(QUEST_MGR);
            /* +0x1776: the siege phase of GU's stage-26 tests (0x3a5ec4 / 0x3ae904 / 0x3aed0c), for the slow Apex */
            logf("frenzy: %x is boss slot %d (quest siege phase %u)", id, boss_slot(self), q ? q[0x1776] : 0xff);
            spawn(f);
            bgm_load();
            s_bgm_last = s_sting = 0;
            return f;
        }
        logf("frenzy: %x: no free entry", id);
        return 0;
    }
    return 0;
}

/* 4U 0x94b154 plays the frenzy material animations on slot 3 (C), the last of the 4 slots GU's evaluator 0xb0ffc4
 * applies in order, so they win over a class animation on slot 0 (GU's 'Normal' autoplay goes there, 0xb0cbe0); a
 * non-looping entry holds its last frame in both games (C: GU 0xb0ffc4 clamps it), which is 4U's steady 'Virus' state */
#define MAT_SLOT 3
static void play(void *self, const char *name)
{
    uint32_t n = FIELD(uint32_t, self, 0xfc), hits = 0;
    for (uint32_t i = 0; i < n; i++) {
        void *m = matGet(self, i), *set = m ? FIELD(void *, m, 0x74) : 0;
        int k = set ? animFind(set, name) : -1;
        if (k >= 0) { animPlay(m, MAT_SLOT, (uint32_t)k); hits++; }
    }
    logf("frenzy: %x material animation %s on %u of %u materials", FIELD(uint16_t, self, EN_ID), name, hits, n);
}

/* the class action start of 4U's frenzy action (vt47: W+0x53a = 1, 0x9482d4, W+0x544 = 1) */
static void frenzy_start(struct frz *f, const char *how)
{
    f->on = f->once = 1;
    f->pending = 0;
    f->window = WINDOW_F;
    logf("frenzy: %x start (%s), threshold %d", f->id, how, f->thr);
}

/* 4U's subquest "suppress the frenzy N times" (4U condition flag 0x4000: 0x6b6e70(mgr, em) from the overcome 0x937664
 * for each of the quest's 3 conditions {u32 flags, u16 em, u16 count} with that flag and em: count - 1 when not 0, done
 * when it was 0 or reaches 0 (C)). GU has no such kind: its type byte (questData +0x29, record +0x26) indexes the state
 * table 0x162a760 (16 u32 = 4U's flag words: 8 -> 0x204 wound, 9 -> 0x2004 mount topple, C), whose entry 14 is 0 and
 * which no GU quest uses (C, every hub / village questData), so type 14 = SUBQ_TYPE is ours: target = the GU ID (Phase
 * 5's Apex weakening, 4U flag 0x8000 at 0x6b87ec: the same with target | 0x8000), code = 4U's count.
 * GU's objective init 0x3abc00 (C) leaves a type whose table word is 0 inactive (state 0); frenzy_subq_init gives ours
 * state 8 (active, no kind bit: none of GU's objective handlers, 0x3a75c8 hunt, 0x3a8b34 mount, 0x3a59f0, takes it).
 * The done path is GU's own (C, the same block in 0x3a75c8 / 0x3a8b34 / 0x3a59f0 for objective 2): state | 0x20 unless
 * failed (0x40), done, or the quest ending (+0x50 in 3..9); offline +0x63 = 1, online netSubQuestClr (message 0x5a,
 * 0x216708(msg, state, 2, count, 0)) unless +0x4c is 5. 0x3a027c then shows GU's "subquest complete" (0x65dd68(1, 15 /
 * 16, 0), +0x53) and the sub reward follows the state. LDN (C, the receiver 0x3b4df4): the host relays a mode-0 report
 * to everyone (mode 1: the objective's state and count copied), collects acks (mode 2: +0x62 bit per player) and then
 * sends mode 4 (+0x63 = 1 on every machine). Each machine also counts on its own: the overcome action reaches all of
 * them (frenzy_act), as GU's own break and mount subquests run on every machine. */
#define SUBQ_TYPE   14
#define SUBQ_ACTIVE 0x8u
#define Q_REC       0xa4u     /* the running quest's record */
#define REC_SUBQ    0x26u     /* record: subquest type (s8), +0x28 u16 target, +0x2a u16 count (0x3abc00) */
#define Q_SUBQ      0x104u    /* objective 2 = the subquest: u32 state, +4 u16 target, +6 u16 count */
#define NET_MGR     0x18843f0u
typedef int (*netOnline_t)(void *net);
#define netOnline   FN(netOnline_t, 0x227a98)
typedef void *(*netMsg_t)(void *net, uint32_t kind);
#define netMsg      FN(netMsg_t, 0x227b3c)
typedef void (*netSubClr_t)(void *msg, uint32_t state, uint32_t objective, uint32_t count, uint32_t mode);
#define netSubClr   FN(netSubClr_t, 0x216708)

/* 0x3ac044 in 0x3abc00, where it loads the subquest's state to mark it active (r4 = the quest, its record checked) */
int frenzy_subq_init_c(uint32_t *regs)
{
    uint8_t *q = (uint8_t *)regs[R4], *rec = FIELD(uint8_t *, q, Q_REC);
    wystone_quest_start();                              /* every quest's objective init: the quest start */
    port_guest_add(q);                                  /* a guest added to another package's quest (quest.c), */
    port_intruder_strip(q);                             /* both before this init's intruder roll (0x3acaa0) */
    if (rec[REC_SUBQ] != SUBQ_TYPE) return 0;
    FIELD(uint32_t, q, Q_SUBQ) = SUBQ_ACTIVE;
    logf("frenzy: quest %u: subquest suppress %x's frenzy %u times", FIELD(uint32_t, q, 0xe0),
         FIELD(uint16_t, q, Q_SUBQ + 4), FIELD(uint16_t, q, Q_SUBQ + 6));
    return 0;
}

static void subq_overcome(uint16_t id)   /* id | 0x8000: an Apex weakening (4U 0x6b87ec) */
{
    uint8_t *q = *(uint8_t **)MAIN(QUEST_MGR), *rec = q ? FIELD(uint8_t *, q, Q_REC) : 0;
    uint32_t st;
    uint16_t n;
    void *net, *msg;
    if (!rec || rec[REC_SUBQ] != SUBQ_TYPE || FIELD(uint16_t, q, Q_SUBQ + 4) != id) return;
    n = FIELD(uint16_t, q, Q_SUBQ + 6);
    if (n && (FIELD(uint16_t, q, Q_SUBQ + 6) = --n)) {
        logf("frenzy: subquest: %u more", n);
        return;
    }
    st = FIELD(uint32_t, q, Q_SUBQ);
    if (st & 0x40 || (st & 0x60) == 0x20 || (uint8_t)(q[0x50] - 3) < 7) return;
    FIELD(uint32_t, q, Q_SUBQ) = st |= 0x20;
    net = *(void **)MAIN(NET_MGR);
    if (!netOnline(net)) q[0x63] = 1;
    else if (q[0x4c] != 5 && (msg = netMsg(net, 0x5a))) netSubClr(msg, st, 2, n, 0);
    logf("frenzy: subquest done (%s)", netOnline(net) ? "online: reported" : "offline");
}

/* 4U 0x937664's Apex path (header: weakening) */
#define WEAK_MIN_S  60
#define WEAK_STEP_S 15
static void apex_weaken(struct frz *f)
{
    void *q = *(void **)MAIN(QUEST_MGR);
    int32_t s = q && questRank(q) == 2 && f->ap->em4u == 122 ? 180 : f->ap->normal_s;   /* - 0 x s: factor G */
    int32_t min = f->dev ? s_dev_level[f->level].min_s : WEAK_MIN_S;
    if (f->dev) s = s_dev_level[f->level].normal_s;     /* an Apex Deviant: back to Apex sooner by level */
    if (s < 0) s = 0;
    s -= WEAK_STEP_S * f->weak_times;
    if (s < min) s = min;
    f->apex = 0;
    f->apex_pending = 0;
    f->weak = 0;
    f->pose = 0;
    f->cooldown = 0.0f;
    f->apex_wait = 60.0f * (float)s;
    f->since = 0.0f;
    f->weak_times++;
    f->weak_thr = apex_threshold(f);
    f->aura_logged = 0;
    wystone_knockout();
    subq_overcome((uint16_t)(f->id | 0x8000));
    se4u_play(f->self, 430);
    logf("frenzy: %x weakened %u, normal for %d s, next weaken threshold %d",
         f->id, f->weak_times, s, f->weak_thr);
}

/* the Apex writes of the Apex action's frame (0x939c00(this, 0x20), 0x94c980, W+0x545) */
static void apex_start(struct frz *f, const char *how)
{
    f->apex = f->apex_once = 1;
    f->apex_pending = 0;
    f->window = WINDOW_F;
    f->weak_decay = DECAY_STEP_F;
    logf("frenzy: %x Apex (%s), weaken threshold %d", f->id, how, f->weak_thr);
}

/* 4U 0x937664 */
static void frenzy_overcome(struct frz *f)
{
    if (f->apex) {
        apex_weaken(f);
        return;
    }
    f->on = f->pending = 0;
    f->once = 1;
    f->pose = 0;                                        /* 0x93797c (C) */
    f->counter = 0;
    f->times++;
    subq_overcome(f->id);
    f->thr = threshold(f);
    f->cooldown = COOLDOWN_F;
    f->wait = timer_of(timer_b(f));
    f->aura_logged = 0;
    se4u_play(f->self, 239);                            /* 4U plays it last, after the counters */
    logf("frenzy: %x overcome %u, next threshold %d, re-arm after %u f + %u f", f->id, f->times, f->thr,
         (uint32_t)COOLDOWN_F, (uint32_t)f->wait);
}

/* 4U 0x93732c's blocks: the sleep / roar flags (W+0x41a / 0x41b / 0x3e3 -> rec+0x3a2 / 0x3a3 / 0x36b, game.h's
 * sleepFlag pair), its reactions 10/98 and 10/104, status bits 1 / 4 / 16, the 60-s window; GU's think block (slot
 * 253: categories 11 / 14, death) stands for 4U's dead / captured / held tests (S) */
static int overcome_blocked(void *self, const struct frz *f)
{
    uint8_t *r = REC(self), cat = FIELD(uint8_t, self, EN_ACT_CAT), num = FIELD(uint8_t, self, EN_ACT_NUM);
    typedef int (*blocked_t)(void *);
    if (f->window > 0.0f || r[0x3a2] || r[0x3a3] || r[0x36b]) return 1;
    if (cat == 10 && (num == 98 || num == 104)) return 1;
    if (statusBit(self, 1) || statusBit(self, 4) || statusBit(self, 16)) return 1;
    return ((blocked_t)((*(uint32_t **)self)[SLOT_THINK_BLOCKED]))(self) != 0;
}

/* 4U 0x93868c: a weighted pick of the action's speed factor */
static float speed_pick(const int16_t (*t)[2], uint32_t n)
{
    int32_t sum = 0, r;
    /* not vectorized: clang makes this sum NEON widening adds (vaddw.s16), which MHGU Recomp's interpreter does not
     * run ("unsupported neon 3diff", Test 1 crash) */
#pragma clang loop vectorize(disable) interleave(disable)
    for (uint32_t i = 0; i < n; i++) sum += t[i][0];
    if (sum <= 0) return 1.0f;
    r = (int32_t)(rnd() % (uint32_t)sum);
    for (uint32_t i = 0; i < n; i++) if ((r -= t[i][0]) < 0) return (float)t[i][1] / 100.0f;
    return 1.0f;
}

/* setAction 0x76154 at 0x768f4, past both slot-218 recomputes that write GU's rage speed to REC_SPEED and before the
 * class's slot 125 sets the action's first motion (= 4U setAction 0x90f758..0x90f78c: the factor pick, then 0x922d1c):
 * FRZ_SPEEDPICK picks from table +0x20 for categories 2 / 4, +0x18 for 7, other categories keep 1 (G: 4U stores a
 * register it does not set on that path); FRZ_SPEED multiplies, capped by block +0x24 (2 / 4), +0x1c (7), else 10
 * (none). GU's other slot-218 calls are the spawn 0xb8f2c and the first update 0xa5900 (C). The other REC_SPEED
 * writers are class code at their own action starts (0xb0978 = 1.0 from 63 class sites, Tigrex's roar 0xe1c058 step 0,
 * C), no per-frame one; GU's own factor this+0xb724 / cap +0xb728 (on while byte +0xb720) sits inside slot 218 (C) */
int frenzy_speed_act_c(uint32_t *regs)
{
    void *self = (void *)regs[R0];
    struct frz *f = find(self);
    float *s, v, factor = 1.0f;
    uint8_t cat;
    if (!f) return 0;
    cat = FIELD(uint8_t, self, EN_ACT_CAT);
    f->acts[cat == 2 || cat == 4 ? 0 : cat == 7 ? 1 : 2]++;     /* frenzy_frame's summary */
    if (!ACTIVE(f) || !(f->sp->flags & FRZ_SPEED)) return 0;
    s = &FIELD(float, REC(self), REC_SPEED);
    if (f->sp->flags & FRZ_SPEEDPICK) {
        if (cat == 2 || cat == 4) factor = speed_pick(f->sp->other, f->sp->n_other);
        else if (cat == 7) factor = speed_pick(f->sp->atk, f->sp->n_atk);
    }
    v = *s * factor;
    if ((cat == 2 || cat == 4) && v > f->sp->cap_other) v = f->sp->cap_other;
    if (cat == 7 && v > f->sp->cap_atk) v = f->sp->cap_atk;
    if (f->speed_n < 30 && ++f->speed_n)       /* playtest 3's slow Apex: compare the maps */
        logf("frenzy: %x action %u/%u: speed %u x factor %u -> %u (/1000)", f->id, cat, FIELD(uint8_t, self, EN_ACT_NUM),
             (uint32_t)(*s * 1000.0f), (uint32_t)(factor * 1000.0f), (uint32_t)(v * 1000.0f));
    *s = v;
    return 0;
}

/* ---- virus patches (header) ---- */
#define FRZ_PATCH_GAP  20.0f        /* s between two areas: a stand-in (GU Gore lays them at most of his attacks) */
#define PATCH_RADIUS   500.0f       /* GU Gore's most common 0xfc3764 pair (e.g. 0xfb5734, 0xfb9b00): a stand-in */
#define PATCH_LIFE     480.0f
#define UNIT_AREA     0x1054        /* u8 the unit's map area [4U W+0x14c] */
#define PATCH_DROP     500.0f       /* 0xfc3764 on_ground 0: the ray from 500 above, the ground at most 500 below */
#define PATCH_EFX_ON   30u          /* PEL u list 2: code id 1001 (0x16a84d4) */
#define PATCH_EFX_OFF  31u          /* code id 1002 */
#define PATCH_PEL_HASH 0x32703386u  /* path hash of our copy effect\pel\em\em071_15u (tools/frenzy_arc.py) */
#define PATCH_PTS_HASH 0x185e649bu  /* sound\pts\em\em071_15u, our copy of GU Gore's, record 30's sound silenced */
/* the patch's hum (tools/se4u.py GU_SE): GU Gore's PTS entry plays his request 208 every 82 frames while record 30
 * lives (event 5, loop frame 82), from the bank of the monster posting it: another monster's own 208, loud and
 * unrelated (the maintainer, 2026-12-10). So our PTS asks for no request (tools/frenzy_arc.py PATCH_SILENT) and the
 * hum is ours, at the area's point, on the same 82 frames */
#define PATCH_SE       208u
#define PATCH_SE_LOOP  82.0f
#define T_PEL          0x5a525c16u
#define T_PTS          0x4541367cu
typedef float (*ground_at_t)(void *col, float *pos, uint32_t a, uint32_t area, uint8_t *hit, uint32_t b, uint32_t flags);
#define groundAt       FN(ground_at_t, 0x183ad0)          /* 0xfc3970 */
#define GU_COLLISION   (*(void **)MAIN(0x21270e0))        /* GOT 0x1839320 */
typedef int (*area_reg_t)(void *mgr, void *rec);
#define areaAdd        FN(area_reg_t, 0x69f8c)            /* 1 = a free manager slot took it */
#define areaRemove     FN(area_reg_t, 0x69fc8)
#define GU_UNIT_MGR    (*(void **)MAIN(0x1851fe0))        /* GOT 0x1838bc0 */
#define PL_POS         0xe0         /* float x, y, z: the hunter position 0x6a008 tests */
#define PL_VIRUS       0x2984       /* s16 virus gauge: 0 clean, 1..100 infected (the HUD icon), 100 -> the virus */
#define PL_VT_NOAREA   0x270        /* nonzero: the hunter tick skips its area test (0x2a50bc) */
typedef void (*virus_add_t)(void *pl, int32_t n);
#define virusAdd       FN(virus_add_t, 0x2f4648)

/* GU 0xfb2490: the effect stops, the end record at the point, out of the manager */
static void patch_end(struct frz *f, void *self)
{
    struct virus_area *a = &s_area[f - s_frz];
    efx_finish(a->eff);
    a->eff = 0;
    efx_pel(self, port_resource(PATCH_PEL_HASH, T_PEL), port_resource(PATCH_PTS_HASH, T_PTS), PATCH_EFX_OFF, 1, a->pos);
    areaRemove(GU_UNIT_MGR, a);
    a->serial = 0xff;
    s_patch[f - s_frz].live = 0;
}

/* GU 0xfc3764 with on_ground 0, at the monster's position */
static void patch_lay(struct frz *f, void *self)
{
    static uint32_t s_n, s_none;
    struct virus_area *a = &s_area[f - s_frz];
    void *pel = port_resource(PATCH_PEL_HASH, T_PEL), *pts = port_resource(PATCH_PTS_HASH, T_PTS);
    if (!pel || !pts) {
        if (++s_none <= 10) logf("frenzy: %x virus patch not laid: no copy of its effects loaded (a port's arc)", f->id);
        return;
    }
    uint8_t *rec = REC(self), area = FIELD(uint8_t, self, UNIT_AREA), hit = 0;
    float v[4] __attribute__((aligned(16))) = { FIELD(float, rec, REC_POS_X),
        FIELD(float, rec, REC_POS_X + 4) + PATCH_DROP, FIELD(float, rec, REC_POS_Z), 0.0f };
    float y = groundAt(GU_COLLISION, v, 0, area, &hit, 0, 0x40);
    if (!hit || FIELD(float, rec, REC_POS_X + 4) - y > PATCH_DROP) {
        if (++s_n <= 40) logf("frenzy: %x virus patch not laid: no ground within %u below", f->id, (uint32_t)PATCH_DROP);
        return;
    }
    if (s_patch[f - s_frz].live) patch_end(f, self);
    s_patch[f - s_frz].infected = 0;
    *a = (struct virus_area){ .serial = 0, .area = area, .pos = { v[0], y, v[2], 0.0f }, .radius = PATCH_RADIUS,
                              .life = PATCH_LIFE };
    for (int k = 0; k < 3; k++) a->ang[k] = FIELD(uint32_t, self, 0xfe8 + 4 * k);
    a->eff = efx_pel(self, pel, pts, PATCH_EFX_ON, 2, a->pos);
    se4u_play_at(self, PATCH_SE, a->pos, area, 0);
    s_patch[f - s_frz].hum = PATCH_SE_LOOP;
    int reg = areaAdd(GU_UNIT_MGR, a);
    s_patch[f - s_frz].live = 1;
    if (++s_n <= 40)
        logf("frenzy: %x virus patch at %d %d %d (area %u), effect %x, %s", f->id, (int32_t)a->pos[0],
             (int32_t)a->pos[1], (int32_t)a->pos[2], area, (uint32_t)a->eff,
             reg ? "registered" : "not registered: both manager slots taken (it shows and does nothing)");
}

/* the addition (header: Virus patches, Infection): a clean local hunter in our area gets GU's infection */
static void patch_infect(struct frz *f)
{
    typeof(s_patch[0]) *q = &s_patch[f - s_frz];
    struct virus_area *a = &s_area[f - s_frz];
    uint8_t *root = *(uint8_t **)PLAYER_ROOT, *pl = root ? *(uint8_t **)(root + 0x58) : 0;
    if (q->infected || !pl || FIELD(int16_t, pl, PL_VIRUS) != 0 || FIELD(uint8_t, pl, UNIT_AREA) != a->area) return;
    float dx = FIELD(float, pl, PL_POS) - a->pos[0], dy = FIELD(float, pl, PL_POS + 4) - a->pos[1],
          dz = FIELD(float, pl, PL_POS + 8) - a->pos[2];
    if (dy > 100.0f || dy < -100.0f || dx * dx + dz * dz >= a->radius * a->radius) return;
    if (((int (*)(void *))(*(uint32_t **)pl)[PL_VT_NOAREA / 4])(pl)) return;
    virusAdd(pl, 1);
    if (FIELD(int16_t, pl, PL_VIRUS) == 0) return;      /* the virus holds or the overcome bonus runs: not now */
    q->infected = 1;
    static uint32_t s_n;
    if (++s_n <= 40) logf("frenzy: %x virus patch infected the local hunter", f->id);
}

/* every frame, every machine: an attack's end lays an area, its life runs down */
static void patch_frame(struct frz *f, void *self)
{
    typeof(s_patch[0]) *q = &s_patch[f - s_frz];
    uint8_t cat = FIELD(uint8_t, self, EN_ACT_CAT), num = FIELD(uint8_t, self, EN_ACT_NUM);
    uint16_t serial = FIELD(uint16_t, self, EN_ACT_SERIAL);
    if (q->gap > 0.0f) timerDown(self, &q->gap, 1.0f);
    if (q->live && timerDown(self, &s_area[f - s_frz].life, 1.0f) == 1) patch_end(f, self);
    if (q->live && timerDown(self, &q->hum, 1.0f) == 1) {
        se4u_play_at(self, PATCH_SE, s_area[f - s_frz].pos, s_area[f - s_frz].area, 1);   /* logged at the lay only */
        q->hum = PATCH_SE_LOOP;
    }
    if (q->live) patch_infect(f);
    if (serial != q->serial) {
        int ended = q->cat == 7;
        int ours = (cat == 10 && num == ACT_OVERCOME) || (cat == 1 && (num == ACT_START || num == ACT_APEX));
        q->serial = serial;
        q->cat = cat;
        if (ended && !ours && ACTIVE(f) && q->gap <= 0.0f && FIELD(int32_t, REC(self), REC_HP) > 0) {
            q->gap = FRZ_PATCH_GAP * 60.0f;
            patch_lay(f, self);
        }
    }
}

/* ---- Apex Deviants' aggression (s_dev_level) ---- */
#define REC_RAGE     0x518      /* u8 0, 1 enraged (rageOn 0x8172c), 2 tired (0x81774); set by 0xbce6c (C) */
#define REC_RAGE_T   0x514      /* float the time left of that state: 0xbce6c from the species' table, 0xc9818 counts
                                   it down and ends the state at 0 (C) */
#define RAGE_HOLD_F  600.0f     /* EX: the rage time left never drops below it while Apex */
/* the state setter itself, without the request's roar (AI group 6): some GU classes enrage this way (0xe5da18,
 * 0xf4dc98, C) */
typedef void (*setRageState_t)(void *self, uint32_t state);
#define setRageState FN(setRageState_t, 0xbce6c)

/* an action start that an AI pick asked for: the ground idle in combat (0, 1: 0x76008's pick for alert 1, not tired,
 * C) or one of the row's `idle` picks ends at once with GU's slot 247, as the idle's own end does (an idle again, a
 * think request: the next update's think picks anew), `skip` % of the time while Apex, at most DEV_SKIP_MAX in a row.
 * Other idles (calm, tired, flying states 0x76008 picks by rec+0x1ba) stay. The action is the one setAction started,
 * after slot 127's rewrite (Elderfrost's 1/6 -> the snow coat, C). 1 = ended (frenzy_act skips the class's step) */
static int dev_idle(struct frz *f, void *self, uint8_t cat, uint8_t num)
{
    static uint32_t s_logged;
    const uint8_t *l = f->dev->idle;
    int pick = f->ai_pick, listed = cat == 0 && num == 1;
    f->ai_pick = 0;
    if (!pick) return 0;                                /* GU's idle after an action's end: the next think follows */
    for (; l && !listed && l[0] != 0xff; l += 2) listed = l[0] == cat && l[1] == num;
    if (!listed || !f->apex) {
        f->skips = 0;
        return 0;
    }
    if (f->skips >= DEV_SKIP_MAX || rnd() % 100 >= s_dev_level[f->level].skip) {
        f->skips = 0;
        return 0;
    }
    f->skips++;
    if (s_logged < 40 && ++s_logged)
        logf("frenzy: Deviant %x level %u: idle %u/%u ended (%u in a row)", f->id, f->level, cat, num, f->skips);
    VCALL0(self, SLOT_ACTION_END);
    return 1;
}

/* every update of an Apex Deviant on the machine that controls it: its rage while Apex */
static void dev_frame(struct frz *f, void *self)
{
    uint8_t *rec = REC(self), rage = rec[REC_RAGE];
    float *t = &FIELD(float, rec, REC_RAGE_T);
    int started = rage == 1 && !f->raged;
    f->raged = rage == 1;
    if (!f->apex) return;
    if (started && f->level < 2) {
        *t *= s_dev_level[f->level].rage;
        logf("frenzy: Deviant %x level %u: rage %u f", f->id, f->level, (uint32_t)*t);
    }
    if (f->level == 2) {
        if (rage == 1 && *t < RAGE_HOLD_F) *t = RAGE_HOLD_F;
        else if (!rage && rec[REC_ALERT] == 1) {       /* in combat: with the Apex or discovery roar, no own roar */
            setRageState(self, 1);
            logf("frenzy: Deviant %x level EX: enraged", f->id);
        }
    }
}

/* the tired gauge's gain 0xbcfc0(this, amount): rec+0x51a += amount x the HP band's factor (table +0x78); full while
 * enraged it requests tiredness (bit 16 of rec+0x362: AI group 17, 0xbce6c(this, 2)), and a full gauge turns the next
 * rage into tiredness (0xbcc04). Its only callers: damage taken while enraged (0x98e3c) and a timer (0xc8f18); other
 * 0x51a uses are resets or motion IDs (C). An Apex Deviant gains `tired` x as much, none at EX (the body skipped) */
int frenzy_dev_tired_c(uint32_t *regs)
{
    struct frz *f = find((void *)regs[R0]);
    float k;
    if (!f || !f->dev) return 0;
    if (!(k = s_dev_level[f->level].tired)) return 1;
    regs[R1] = (uint32_t)(int32_t)(k * (float)(int32_t)regs[R1]);
    return 0;
}

/* EMC op 0x2f (the selector 0x82f80's case 0x840fc): the think wait this+0x7300 = the op's u8 frames (vstr 0x8419c),
 * which the think 0x82ddc counts down before its next pick (C). Hook 0x841a0: r0 = &this+0x7300 (0x83680) */
#define EN_THINK_WAIT 0x7300
int frenzy_dev_wait_c(uint32_t *regs)
{
    float *w = (float *)regs[R0];
    struct frz *f = find((uint8_t *)w - EN_THINK_WAIT);
    if (f && f->dev && f->apex) *w *= s_dev_level[f->level].wait;
    return 0;
}

/* the selector's `00 00 ff` (0x846b8): 0x76008(this, 0, [sp+0x17c]) picks the idle of the monster's state, setAction
 * only when that argument is 0 (C). Hook 0x846d4: r0 = this, r2 = the argument */
int frenzy_dev_idle_c(uint32_t *regs)
{
    struct frz *f = find((void *)regs[R0]);
    if (f && f->dev && !regs[R2]) f->ai_pick = 1;
    return 0;
}

int frenzy_frame_c(uint32_t *regs)
{
    void *self = (void *)regs[R0];
    struct frz *f = state_of(self);
    if (!f) return 0;
    bgm_diag(f);
    f->dt_sum += FIELD(float, self, EN_DT);
    float x = FIELD(float, REC(self), REC_POS_X), z = FIELD(float, REC(self), REC_POS_X + 8), d2;
    typeof(s_walk[0]) *w = &s_walk[f - s_frz];
    d2 = (x - w->last[0]) * (x - w->last[0]) + (z - w->last[1]) * (z - w->last[1]);
    if (!f->frames) w->t0 = systick(0), w->dist = 0.0f;
    else if (d2 < STEP_MAX * STEP_MAX) {
        float d;
        __asm__("vsqrt.f32 %0, %1" : "=t"(d) : "t"(d2));    /* no libm in the module */
        w->dist += d;
    }
    w->last[0] = x, w->last[1] = z;
    if (++f->frames == 600) {   /* playtest 3's slow Apex on Battlequarters: frame pacing, speed factor, moves vs attacks */
        if (f->sum_n < 60 && ++f->sum_n)
            logf("frenzy: %x 600 updates in %u ms: mean dt %u/1000, speed %u/1000, ground %u, action starts: move %u "
                 "attack %u other %u", f->id, (systick(0) - w->t0) / 19200u, (uint32_t)(f->dt_sum / 0.6f),
                 (uint32_t)(FIELD(float, REC(self), REC_SPEED) * 1000.0f), (uint32_t)w->dist, f->acts[0], f->acts[1],
                 f->acts[2]);
        f->frames = f->acts[0] = f->acts[1] = f->acts[2] = 0;
        f->dt_sum = 0.0f;
    }
    if (ACTIVE(f)) {        /* group 50's bit at the next update: frenzy_look's show survived the frame's draw (notes: eyes) */
        uint8_t kept = (uint8_t)(FIELD(uint32_t, self, EN_GROUP_VIS + 4 * (GROUP_A >> 5)) >> (GROUP_A & 31) & 1);
        if (f->vis_kept != kept + 1) {
            f->vis_kept = (uint8_t)(kept + 1);
            logf("frenzy: %x group %u bit at the next update: %u (%s)", f->id, GROUP_A, kept,
                 kept ? "kept through the frame" : "cleared again after frenzy_look: the frenzy meshes cannot draw");
        }
    }
    if (f->window > 0.0f) timerDown(self, &f->window, 1.0f);
    if (f->cooldown > 0.0f) timerDown(self, &f->cooldown, 1.0f);
    if (timerDown(self, &f->decay, 1.0f)) {             /* 4U 0x947558 */
        if (f->counter > 0) f->counter--;
        f->decay = DECAY_STEP_F;
    }
    if (f->ap) {
        uint8_t *st = &FIELD(uint8_t, REC(self), REC_APEX);
        *st = (uint8_t)(f->apex ? *st | APEX_BIT : *st & ~APEX_BIT);   /* GU's own Apex bit (header) */
        if (timerDown(self, &f->weak_decay, 1.0f)) {   /* 0x93732c's Apex branch: the same decay */
            if (f->weak > 0) f->weak--;
            f->weak_decay = DECAY_STEP_F;
        }
    }
    if (f->ap && FIELD(uint8_t, self, EN_CONTROLLED)) {
        uint8_t alert = REC(self)[REC_ALERT];
        if (f->dev) dev_frame(f, self);
        if (f->alert_logged != alert + 1) {             /* playtest 2's Apex aggro: every change */
            f->alert_logged = (uint8_t)(alert + 1);
            logf("frenzy: %x alert %u (Apex %u)", f->id, alert, f->apex);
        }
        if (!f->apex) f->since += FIELD(float, self, EN_DT);   /* playtest 2's late re-Apex: the real time it takes */
        /* 4U 0x93c9bc: the HP rule until the first Apex, the countdown while not Apex and W+0x548 <= 0 */
        if (!f->apex && !f->apex_pending) {
            int32_t hp = FIELD(int32_t, REC(self), REC_HP), max = FIELD(int32_t, REC(self), REC_HP + 4), pct;
            pct = f->type >= 10 && f->type <= 13 ? 90 : (f->type >= 14 && f->type <= 17) || f->type == 22 ? 75 :
                  f->type == 18 || f->type == 19 ? 50 : 0;
            if (!f->apex_once && pct && (int64_t)hp * 100 < (int64_t)max * pct) f->apex_wait = 0.0f;
            if (f->cooldown <= 0.0f && (f->type != 23 || f->on)) timerDown(self, &f->apex_wait, 1.0f);
            if (f->apex_wait <= 0.0f) {
                f->apex_pending = 1;
                logf("frenzy: %x Apex due (pending) %u f after the %s, hp %d / %d", f->id, (uint32_t)f->since,
                     f->weak_times ? "weakening" : "spawn", hp, max);
                f->since = 0.0f;
            }
        }
        if (f->apex && f->weak >= f->weak_thr &&
            !(FIELD(uint8_t, self, EN_ACT_CAT) == 10 && FIELD(uint8_t, self, EN_ACT_NUM) == ACT_OVERCOME)) {
            if (overcome_blocked(self, f)) f->weak = (int16_t)(f->weak_thr - 1);
            else {
                logf("frenzy: %x weaken counter %d >= %d: weakening requested", f->id, f->weak, f->weak_thr);
                f->weak = f->weak_thr;
                setAction(self, 10, ACT_OVERCOME, 2, 0);
            }
        }
    } else if (FIELD(uint8_t, self, EN_CONTROLLED)) {
        /* 4U 0x93f51c */
        if (!f->on && !f->pending && f->cooldown <= 0.0f && f->type >= 1 && f->type <= 5) {
            int fire;
            if (f->type == 1) fire = f->once && timerDown(self, &f->wait, 1.0f);
            else if (!f->once) {
                int32_t hp = FIELD(int32_t, REC(self), REC_HP), max = FIELD(int32_t, REC(self), REC_HP + 4);
                fire = timerDown(self, &f->wait, 1.0f) ||
                       (int64_t)hp * 100 < (int64_t)max * frenzy_timer_a[f->type - 2].hp_pct;
            } else fire = timerDown(self, &f->wait, 1.0f);
            if (fire) {
                f->pending = 1;
                logf("frenzy: %x armed (pending), hp %d / %d", f->id, FIELD(int32_t, REC(self), REC_HP),
                     FIELD(int32_t, REC(self), REC_HP + 4));
            }
        }
        if (f->on && f->counter >= f->thr &&
            !(FIELD(uint8_t, self, EN_ACT_CAT) == 10 && FIELD(uint8_t, self, EN_ACT_NUM) == ACT_OVERCOME)) {
            if (overcome_blocked(self, f)) f->counter = (int16_t)(f->thr - 1);
            else {
                logf("frenzy: %x counter %d >= %d: overcome requested", f->id, f->counter, f->thr);
                f->counter = f->thr;
                setAction(self, 10, ACT_OVERCOME, 2, 0);
            }
        }
    }
    patch_frame(f, self);
    if (f->look != (f->apex ? 2 : f->on)) {             /* 4U 0x94b154's transitions (header: Lv2 look) */
        static const char *const s_to[3][3] = {
            { 0, "Normal_to_VirusLv1", "Normal_to_VirusLv2" },
            { "VirusLv1_to_Normal", 0, "VirusLv1_to_VirusLv2" },
            { "VirusLv2_to_Normal", "VirusLv2_to_VirusLv1", 0 } };
        uint8_t to = f->apex ? 2 : f->on;
        play(self, s_to[f->look][to]);
        f->look = to;
    }
    return 0;
}

static const struct apex_row *apex_row_of(uint16_t id)
{
    for (uint32_t i = 0; i < sizeof s_apex_start / sizeof s_apex_start[0]; i++)
        if (s_apex_start[i].gu_id == id) return &s_apex_start[i];
    return 0;
}

static const struct start_row *start_row_of(uint16_t id)
{
    for (uint32_t i = 0; i < sizeof s_start / sizeof s_start[0]; i++) if (s_start[i].gu_id == id) return &s_start[i];
    return 0;
}

/* a start step's MEF code post (4U 0x390f9c on the monster's effect object): our arc's PEL u list 2 record */
static void start_post(const struct frz *f, void *self, uint16_t mef, const char *when)
{
    void *eff = efx_self(self, AURA_PEL + mef);
    logf("frenzy: %x start effect MEF %u (PEL %u) %s -> %x%s", f->id, mef, AURA_PEL + mef, when, (uint32_t)eff,
         eff ? "" : " (no PEL record: tools/frenzy_arc.py)");
}

int frenzy_act_c(uint32_t *regs)
{
    void *self = (void *)regs[R4];
    struct frz *f = find(self);
    uint8_t cat, num;
    uint16_t serial;
    if (!f) return 0;
    cat = FIELD(uint8_t, self, EN_ACT_CAT);
    num = FIELD(uint8_t, self, EN_ACT_NUM);
    serial = FIELD(uint16_t, self, EN_ACT_SERIAL);
    if (serial != f->serial) {                          /* an action start */
        f->serial = serial;
        f->step = f->phase = 0;
        if (f->dev && dev_idle(f, self, cat, num)) return 1;
        f->chain = f->once || f->apex_once;             /* 4U class condition 5: W+0x544 and +0x545 clear -> first */
        if (cat == 10 && num == ACT_OVERCOME) {         /* 4U's 10/217 start: 0x937664, then MEF 1031 (frenzy_arc.py) */
            frenzy_overcome(f);
            start_post(f, self, 1031, "at the overcome");
        }
    }
    if (cat == 1 && (num == ACT_START || num == ACT_APEX)) {
        const struct start_row *row = start_row_of(f->sid);
        const struct apex_row *ar = apex_row_of(f->sid);
        const struct start_step *chain, *s;
        int ax = num == ACT_APEX && !f->chain && row;   /* a first Apex: the frenzy first chain, Apex arguments */
        chain = ax ? row->first : num == ACT_APEX ? (ar ? ar->chain : 0) : !row ? 0 : f->chain ? row->later : row->first;
        if (!chain) { VCALL0(self, SLOT_ACTION_END); return 1; }
        if (chain[f->step].roar & 1) sleepFlagA(self);
        if (chain[f->step].roar & 2) sleepFlagB(self);
        for (;;) {                                      /* phase 0: the step's start, 1: its motion, 2: its wait */
            s = &chain[f->step];
            if (f->phase == 0) {
                if (s->pose) f->pose = (uint8_t)(s->pose + (ax ? 5 : 0));
                logf("frenzy: %x start %s chain step %u: motion %x flags %x blend %u, pose %u", f->id,
                     num == ACT_APEX ? ax ? "Apex first" : "Apex" : f->chain ? "later" : "first", f->step, s->mot,
                     s->flags, s->blend, f->pose);
                setTargetMode(self, 0);
                stopMove(self);
                setMotionEx(self, s->mot, s->flags, (float)s->blend, 0.0f);
                if (s->on && ax) {                      /* the Apex rise (header: the Apex action) */
                    apex_start(f, "action");
                    start_post(f, self, 1027, "at the step start");
                    se4u_play(self, 432);
                    se4u_sting(self, 1);
                } else {
                    if (s->on) frenzy_start(f, "action");
                    for (int i = 0; i < 2; i++) if (s->efx[i]) start_post(f, self, s->efx[i], "at the step start");
                    if (s->on && !s->frame_efx[0]) se4u_sting(self, 0);   /* the first rise: 0x2fd110 at its start (Tigrex 0x708860, C) */
                }
                f->phase = 1;
                break;
            }
            if (f->phase == 1) {
                if (s->frame_efx[0] && atFrame(self, (float)s->frame)) {
                    for (int i = 0; i < 2; i++) if (s->frame_efx[i]) start_post(f, self, s->frame_efx[i], "at its frame");
                    if (s->apex) apex_start(f, "action");
                    if (s->se) se4u_play(self, s->se);
                    if (s->on) se4u_sting(self, 0);     /* 4U 0x2fd110(mgr, this, 0) right after MEF 1026 (Tigrex 0x7082dc) */
                }
                if (!s->hold && !isMotionEnd(self)) break;
                if (s->pose_end) f->pose = (uint8_t)(s->pose_end + (ax ? 5 : 0));
                f->step_t = (float)s->wait;
                f->phase = 2;
                if (s->wait) logf("frenzy: %x start step %u: wait %u f, pose %u", f->id, f->step, s->wait, f->pose);
            }
            if (s->cond0) cond0Set(self, s->cond0);
            if (f->step_t > 0.0f && !timerDown(self, &f->step_t, 1.0f)) break;
            if (chain[f->step + 1].mot) {
                f->step++;
                f->phase = 0;
                continue;
            }
            logf("frenzy: %x start chain done, frenzied %u, Apex %u", f->id, f->on, f->apex);
            VCALL0(self, SLOT_ACTION_END);
            break;
        }
        return 1;
    }
    if (cat == 10 && num == ACT_OVERCOME) {
        const struct frenzy_step *t = f->dev && f->dev->topple ? f->dev->topple : f->sp->overcome;
        if (t) scriptRun(self, t, 0);
        else VCALL0(self, SLOT_ACTION_END);
        return 1;
    }
    return 0;
}

#ifdef TEST_NEXT_ACTION
int nextact_pick_c(uint32_t *regs);   /* module/nextact.c: one hook per site */
#endif
void apex_act_pick(uint32_t *regs);   /* monsters/apex/module/apex_acts.c: the same site */

int frenzy_pick_c(uint32_t *regs)
{
    struct frz *f;
#ifdef TEST_NEXT_ACTION
    nextact_pick_c(regs);
#endif
    apex_act_pick(regs);                                /* an Apex pick GU's class has no case for -> its base twin */
    f = find((void *)regs[R0]);
    if (f && f->dev) f->ai_pick = 1;                    /* dev_idle at its start */
    if (f && f->apex_pending && !f->apex) {   /* 4U 0x945e60 asks 0x94ca24 at every think, in combat -> kind 21 */
        uint8_t alert = REC(f->self)[REC_ALERT];
        if (alert != 1) {                               /* 0x94ca24: W+0x34c == 1 */
            logf("frenzy: %x pick %u/%u passed over: alert %u", f->id, regs[R1], regs[R2], alert);
            return 0;
        }
        if (apex_row_of(f->sid)) {
            logf("frenzy: %x pick %u/%u -> the Apex action, %u f after it fell due", f->id, regs[R1], regs[R2],
                 (uint32_t)f->since);
            regs[R1] = 1;
            regs[R2] = ACT_APEX;
        } else {
            apex_start(f, "no Apex action row: no motion");
            f->pose = 9;
        }
        return 0;
    }
    if (!f || !f->pending || f->on || regs[R1] != 7) return 0;
    if (start_row_of(f->sid)) {
        logf("frenzy: %x pick %u/%u -> the start action (%s chain)", f->id, regs[R1], regs[R2], f->once ? "later" : "first");
        regs[R1] = 1;
        regs[R2] = ACT_START;
        return 0;
    }
    frenzy_start(f, "start row not filled: no motion");
    return 0;
}

int frenzy_hit_c(uint32_t *regs)
{
    struct frz *f = find((void *)regs[R5]);
    int32_t d = (int16_t)regs[R0], v, site = s_hit_site, floor = site >= 0 ? s_sites[site].floor : 0, mv;
    void *hunter;
    uint32_t kind;
    float bonus = 0;
    s_hit_site = -1;
    if (!f || !ACTIVE(f) || d < 1) return 0;
    if (!floor) {                                      /* 4U adds the value only in the hunter's damage calc (S) */
#ifdef TEST_FRENZY
        logf("frenzy: %x hit %d from %s: not counted", f->id, d, site >= 0 ? s_sites[site].what : "no marked site");
#endif
        return 0;
    }
    /* 4U 0xbec264: no value without a Wystone active (header) */
    if (!wystone_hit_take(f->self, &hunter, &mv, &kind) || !wystone_any_active(hunter)) {
#ifdef TEST_FRENZY
        logf("frenzy: %x hit %d from %s: not counted (no Wystone active)", f->id, d, s_sites[site].what);
#endif
        return 0;
    }
    /* 4U 0xbec478: + MV x k x the hunter's Wystone bonus (k = 0.5 for some 4U weapon / motion IDs, 0xbec38c..0xbec44c,
     * which have no GU mapping: 1 here, G), none for attack kinds 25..29 */
    if (kind < 25 || kind > 29) bonus = (float)mv * wystone_overcome_bonus(hunter);
    v = (int32_t)(0.035f * (float)d + bonus);
    if (v < floor) v = floor;
    if (f->apex) {                                     /* 0x93732c: the Apex branch first */
        f->weak = (int16_t)(f->weak + v);
        f->weak_decay = DECAY_HIT_F;
    } else {
        f->counter = (int16_t)(f->counter + v);
        f->decay = DECAY_HIT_F;
    }
#ifdef TEST_FRENZY
    logf("frenzy: %x hit %d part %u from %s +%d (Wystone %d) -> %s %d / %d", f->id, d, regs[R4], s_sites[site].what, v,
         (int32_t)bonus,
         f->apex ? "weaken" : "counter", f->apex ? f->weak : f->counter, f->apex ? f->weak_thr : f->thr);
#endif
    return 0;
}

int frenzy_attack_c(uint32_t *regs)
{
    uint8_t *sp = STACK(regs), *rec = sp + 24;          /* the record copy; sp+0x14 = the monster's record */
    struct frz *f = find_rec(*(uint8_t **)(sp + 0x14));
    if (!f || !ACTIVE(f)) return 0;
    if ((f->sp->flags & FRZ_INFECT) && (rec[0x13] & 0x40)) rec[0x13] |= 0x08;
    if ((f->sp->flags & FRZ_POWER) && (rec[0x1f] & 7) < 7) rec[0x1f] = (uint8_t)(rec[0x1f] + 1);
    return 0;
}

int frenzy_op80_c(uint32_t *regs)
{
    struct frz *f = find((void *)regs[R0]);
    if (!f || !f->on || *(const uint8_t *)regs[R1] != 0) return 0;
    regs[R0] = 0;
    return 1;
}

int frenzy_area_stay_c(uint32_t *regs)
{
    void *self = (void *)regs[R0];
    struct frz *f = find(self);
    if (!f || !ACTIVE(f) || rageShort(self)) return 0;
    FIELD(float, self, EN_AREA_T) = AREA_STAY_F;
    return 1;
}

int frenzy_rage_gain_c(uint32_t *regs)
{
    struct frz *f = find((void *)regs[R0]);
    if (f && ACTIVE(f) && (f->sp->flags & FRZ_RAGE_GAIN))
        regs[R1] = (uint32_t)(int32_t)(int16_t)(f->sp->rage_gain * (float)(int32_t)regs[R1]);
    return 0;
}

/* the other groups 4U's emd visibility rows (emd +0x88) tie to its condition 10 (frenzied or Apex, 0x948378): mode 1
 * shows a group only while it holds (`show`, besides the overlay groups 50 / 51 every species has), mode 0 hides one
 * while it holds (`hide`: the plain eye the frenzy eye replaces), every row's param and threshold 0 (C, the emd of
 * all 37 4U ems). GU numbers: GU's models keep 4U's group of the same material and vertex count (C, compared per
 * species: tools/emdata4u.part_rows + tools/mod.py), except Yian Garuga (4U eye group 12 = 9 vertices, GU group 12 =
 * wing / body; GU's eye is group 11, 18 vertices: G). s_head_light: Zinogre's light on his other eye, 4U's group 51
 * under look bit 0x80, which 0x859920 sets while frenzied or Apex with the head (part 0) intact (C): our arcs carry
 * it as 52 (tools/frenzy_arc.py HEAD_LIGHT), Stygian's port as 4U's 51. Not ported: the groups' other rows (Kut-Ku 51 under condition 0, Gravios 9 under break rank 6), so a
 * show here can draw a group another GU parts rule hides; 4U's Basarios row (group 19) names no mesh. Species without
 * a row: Tigrex, Congalala, Kecha Wacha, Seltas, Seltas Queen, Nerscylla, Khezu, Deviljho, Daimyo and the Desert
 * Seltas / Queen, Shrouded ports (no condition-10 row but 50 / 51) */
struct look_row { uint16_t gu_id; uint8_t show, hide; };
static const struct look_row s_look[] = {
    { 0x01, 0, 9 }, { 0x02, 0, 9 },             /* Rathian, Rathalos: eye XfB__m01_eye */
    { 0x08, 0, 4 },                             /* Yian Kut-Ku */
    { 0x09, 0, 7 },                             /* Gypceros */
    { 0x0e, 0, 3 }, { 0x0f, 0, 3 }, { 0x10, 0, 3 },   /* the dromes */
    { 0x17, 0, 14 },                            /* Rajang */
    { 0x42, 0, 1 }, { 0x43, 0, 1 }, { 0x143, 0, 1 },  /* Tetsucabra, Zamtrios, Tigerstripe */
    { 0x44, 0, 10 }, { 0x144, 0, 10 },          /* Najarala, Tidal */
    { 0x12, 0, 11 },                            /* Yian Garuga: 4U's 12 (G, above) */
    { 0x05, 0, 9 }, { 0x105, 0, 9 },            /* Gravios, Black Gravios: the broken-part mesh 9 */
    { 0x3f, 0, 19 },                            /* Brachydios */
    { 0x3d, 0, 4 },                             /* Lagombi */
    { 0x39, 0, 26 }, { 0x139, 52, 26 },         /* Zinogre, Stygian (light_01 shown) */
    { 0x4d, 0, 2 },                             /* Seregios */
    { 0x07, 0, 5 },                             /* Diablos */
    { 0x107, 0, 2 },                            /* Monoblos: the amber eye */
    { 0x207, 0, 5 }, { 0x108, 0, 4 },           /* Black Diablos, Blue Yian Kut-Ku (4U em100 / em008 = em099 / em007) */
    { 0x101, 0, 9 }, { 0x102, 0, 9 },           /* Pink Rathian, Azure Rathalos: Rathian's / Rathalos' model, eye 9 */
    { 0x11, 0, 1 },                             /* Cephadrome */
};
static const struct { uint16_t gu_id; uint8_t group; } s_head_light[] = { { 0x39, 52 }, { 0x139, 51 } };

static uint32_t *vis_word(void *self, uint32_t g) { return &FIELD(uint32_t, self, EN_GROUP_VIS + 4 * (g >> 5)); }

/* Nightcloak's cloak (its class, variant 4: mode this+0xcafc, bit 0 masked, 2 = cloaked: GU's own test 0xff3b4c, C).
 * The cloak swaps the body materials for its stealth ones (0xff4cfc: XfBAN__E0__m03_stealth01 ...), which our red eye
 * copy and the aura are not part of, so both drew on the invisible monster (playtest 2026-12-09) */
#define NC_MODE    0xcafc
static int cloaked(const struct frz *f, void *self)
{
    return f->id == 0x44f && (FIELD(uint32_t, self, NC_MODE) & ~1u) == 2;
}

int frenzy_look_c(uint32_t *regs)
{
    typedef int (*blocked_t)(void *);
    void *self = (void *)regs[R4];
    struct frz *f = find(self);
    const struct look_row *row = 0;
    uint32_t *w, before;
    int show;
    if (!f) return 0;
    for (uint32_t i = 0; i < sizeof s_look / sizeof s_look[0]; i++)
        if (s_look[i].gu_id == f->sid) { row = &s_look[i]; break; }
    w = vis_word(self, GROUP_A);                        /* GROUP_A and GROUP_B share a word */
    before = *w;
    show = ACTIVE(f) && !((blocked_t)((*(uint32_t **)self)[SLOT_THINK_BLOCKED]))(self);
    if (show && !f->dev) *w |= 1u << (GROUP_A & 31) | 1u << (GROUP_B & 31);
    if (show && row && row->show) *vis_word(self, row->show) |= 1u << (row->show & 31);
    /* an Apex Deviant: its red eye for GU's and no overlay groups (Soulseer's 50..53 are GU's own) */
    if (show && f->dev && f->dev->eye && !cloaked(f, self)) {
        *vis_word(self, f->dev->eye) |= 1u << (f->dev->eye & 31);
        for (uint32_t i = 0; i < 2; i++)
            if (f->dev->hide[i]) *vis_word(self, f->dev->hide[i]) &= ~(1u << (f->dev->hide[i] & 31));
    }
    for (uint32_t i = 0; show && i < sizeof s_head_light / sizeof s_head_light[0]; i++)
        if (s_head_light[i].gu_id == f->sid) {
            uint32_t g = s_head_light[i].group;
            if (partRank(self, 0)) *vis_word(self, g) &= ~(1u << (g & 31));
            else *vis_word(self, g) |= 1u << (g & 31);
        }
    if (ACTIVE(f) && row && row->hide) *vis_word(self, row->hide) &= ~(1u << (row->hide & 31));   /* 4U: cond 10 alone */
    if (f->vis_logged != show + 1) {                   /* the playtest's eye question (notes: "Eyes"): every change */
        f->vis_logged = (uint8_t)(show + 1);
        logf("frenzy: %x groups %u / %u %s, extra show %u hide %u (visibility word %x after GU's parts states, %x now; "
             "words %x %x)", f->id, GROUP_A, GROUP_B, show ? "shown" : "left hidden",
             row ? row->show : f->dev ? f->dev->eye : 0, row ? row->hide : f->dev ? f->dev->hide[0] : 0, before, *w,
             FIELD(uint32_t, self, EN_GROUP_VIS), FIELD(uint32_t, self, EN_GROUP_VIS + 4));
    }
    return 0;
}

/* GU Tigrex's variant-0 parts states 0xe25570 pick the rage state by rageOn (0xe25578; r0 = its answer, r4 = self).
 * 4U 0x711144 shows the rage look (state bit 1: group 1 hidden, group 2 shown) also while frenzied or Apex; GU's
 * twin 0xe23764 dropped both tests (C) */
int frenzy_tigrex_look_c(uint32_t *regs)
{
    if (frenzy_active((void *)regs[R4])) regs[R0] = 1;
    return 0;
}

int frenzy_active(void *self)
{
    struct frz *f = find(self);
    return !f ? 0 : f->apex ? 2 : f->on ? 1 : 0;
}

int frenzy_apex_state(void *self, int *level)
{
    struct frz *f = find(self);
    if (!f || !f->ap) return 0;
    *level = f->dev ? f->level : 0;
    return f->apex ? 1 : f->weak_times ? 2 : 0;
}

void *frenzy_monster(void)
{
    for (int i = 0; i < FRZ_N; i++) if (s_frz[i].self) return s_frz[i].self;
    return 0;
}

uint32_t frenzy_flag(void *self, uint32_t field)
{
    struct frz *f = find(self);
    if (!f) return 0;
    if (field == 0x53a) return f->on;
    if (field == 0x544) return f->once;
    if (field == 0x545) return f->apex_once;
    return 0;
}

/* 4U's frenzy / Apex music (notes/frenzy-apex.md "Music", C): 4U's sound control scans the monsters every frame
 * (0x308744): of those in the hunter's area (W+0x14c == the player's area) and in combat (W+0x34c 1 / 2) it marks one
 * with the pose byte 2 (bgm_VirusFind_loop instead of the battle theme), one with 7 (bgm_Perfect_loop) and one with 8
 * / 9 (bgm_Perfect as the battle theme; this slot wins over the others in its state machine 0x3056bc); each mark goes
 * when its pose leaves. A frenzied monster at pose 4 keeps its normal theme (the theme selector 0x30e16c has no frenzy
 * test). GU's pairs: the area unit+0x1054 == playerArea() and the alert rec+0x2c0 1 / 2 (GU's scan 0x4e4224, C).
 * Here the answer for module/bgm.c's theme pick: the sequence of the strongest pose among our monsters (8 / 9 >
 * 7 > 2; S that 0x3056bc ranks the pose-2 and pose-7 slots so), 0 = none. Our own STQR mhgu_de\bgm_frenzy
 * (shared/frenzy/tools/bgm_frenzy.py, allocations.toml frenzy bgm_ids) loads at the first monster with a frenzy state
 * and is kept, as se4u.c's request; not installed (no frenzy package): no answer, GU's theme stays. */
#define BGM_STQR      "mhgu_de\\bgm_frenzy"
#define BGM_STQR_FILE "app:/nativeNX/mhgu_de/bgm_frenzy.stqr"
#define RES_MGR       0x2126a64     /* sResource (behind GOT 0x1839450) */
#define DTI_RSTQR     0x2125d40     /* rSoundStreamRequest (GOT 0x183e854; its DTI ctor at 0xb6d86c names it) */
typedef uint32_t (*playerArea_t)(void);
#define playerArea    FN(playerArea_t, 0x4971c)     /* the player's map area (0x4e4224's test) */
typedef void *(*res_get_t)(void *mgr, void *dti, const char *path, uint32_t mode);
static void *s_bgm;
static uint8_t s_bgm_tried;

static void bgm_load(void)
{
    uint32_t type = 0;
    void *mgr = *(void **)MAIN(RES_MGR);
    if (s_bgm_tried || !mgr) return;
    s_bgm_tried = 1;
    if (fsEntryType(&type, BGM_STQR_FILE) || type != 1) {
        logf("frenzy: bgm %s NOT installed: GU's battle themes stay", BGM_STQR_FILE);
        return;
    }
    s_bgm = (*(res_get_t **)mgr)[0x30 / 4](mgr, (void *)MAIN(DTI_RSTQR), BGM_STQR, 1);
    logf("frenzy: bgm STQR %s -> %x", BGM_STQR, (uint32_t)(uintptr_t)s_bgm);
}

uint32_t frenzy_bgm(void **stqr)
{
    static const uint32_t s_id[4] = { 0, FRENZY_BGM_ID0, FRENZY_BGM_ID2, FRENZY_BGM_ID1 };  /* VirusFind, Perfect_loop, Perfect */
    static uint32_t s_n;
    uint32_t best = 0, area = playerArea();
    for (int i = 0; s_bgm && i < FRZ_N; i++) {
        struct frz *f = &s_frz[i];
        uint8_t *r = f->self ? REC(f->self) : 0, alert = r ? r[REC_ALERT] : 0, rank;
        if (!r || FIELD(int32_t, r, REC_HP) <= 0 || (alert != 1 && alert != 2) ||
            FIELD(uint8_t, f->self, UNIT_AREA) != area) continue;
        rank = f->pose == 8 || f->pose == 9 ? 3 : f->pose == 7 ? 2 : f->pose == 2 ? 1 : 0;
        if (rank > best) best = rank;
    }
    if (s_id[best] != s_bgm_last && ++s_n <= 40)
        logf("frenzy: bgm %s (sequence %x)", best == 3 ? "Perfect (pose 8 / 9)" : best == 2 ? "Perfect_loop (pose 7)" :
             best == 1 ? "VirusFind_loop (pose 2)" : "none: the normal theme", s_id[best]);
    s_bgm_last = s_id[best];
    *stqr = s_bgm;
    return s_id[best];
}

/* the STQR holding sequence id (bgm.c bgm_stqr_c), 0 = not ours */
void *frenzy_bgm_stqr(uint32_t id)
{
    return s_bgm && (id == FRENZY_BGM_ID0 || id == FRENZY_BGM_ID1 || id == FRENZY_BGM_ID2 || id == FRENZY_BGM_ID3) ?
           s_bgm : 0;
}

/* 4U's spotted loop (com 10 bgm_Find_loop, our sequence FRENZY_BGM_ID3) for the unit of key (rec+0x1b6) when it is
 * one of our monsters (the maintainer's choice, 2026-11-30: 4U's loop, not GU's 0x15); 0 = GU's own */
uint32_t frenzy_find_loop(uint32_t key)
{
    for (int i = 0; s_bgm && i < FRZ_N; i++)
        if (s_frz[i].self && FIELD(uint16_t, REC(s_frz[i].self), 0x1b6) == key) return FRENZY_BGM_ID3;
    return 0;
}

/* GU's music state machine 0x4e51c8 starting the wait of a notice (r4 the sound control, r1 the time it stores at
 * ctl+0x1b98 in 30ths of a second, ctl+0x1b93 the scan entry it serves; C): state 1 (alert 2) waits 708, its
 * bgm_Find_loop starting once under 480, i.e. after GU's 7.6 s discovery sting; state 4 (alert 1) waits 228, the
 * battle theme after the same 7.6 s. 4U's 0x3056bc plays its jingles beside the music: state 1 starts the spotted loop
 * at once and holds 6.5 s, state 4 waits 0.5 s (C; x its frame-rate constant, 30 as GU's units, S). Where frenzy_notice
 * replaced GU's sting by 4U's jingle the wait is 4U's (playtest 4: 7.6 s of silence after the jingle); GU's sting keeps
 * GU's. The Apex theme waits for alert 1 as in 4U, whose scan drops the Apex slot at alert 2 until its Perfect has
 * started (0x308744: +0x1784 = 0xff while +0x1834 == 0, C) */
static void wait_4u(uint32_t *regs, float wait)
{
    const uint8_t *c = (const uint8_t *)regs[R4];
    uint8_t k = c[0x1b93];
    union { uint32_t u; float f; } gu = { regs[R1] }, w = { .f = wait };
    if (!s_sting || k > 3 || FIELD(uint16_t, c, 0x1b5e + 0xc * k) + 1u != s_sting) return;
    s_sting = 0;
    logf("frenzy: notice wait %u -> 4U's %u (30ths of a second)", (uint32_t)gu.f, (uint32_t)wait);
    regs[R1] = w.u;
}
int frenzy_wait_find_c(uint32_t *regs) { wait_4u(regs, 6.5f * 30.0f); return 0; }
int frenzy_wait_fight_c(uint32_t *regs) { wait_4u(regs, 0.5f * 30.0f); return 0; }

/* playtest 3's silence at alert 2 on Battlequarters only, cause not found statically: GU's music state ctl+0x1b92, this
 * unit's scan entry (state +0x1b5b, notice flag +0x1b5c; key +0x1b5e = rec+0x1b6), ctl+0x24 and channel 1, on change.
 * 0x4e5480 / 0x4e5584 start bgm_Find_loop on channel 1 only while ctl+0x24 != 0 and +0x1ab0 == 0 (C) */
#define SND_MGR_PTR 0x1896f5cu      /* sSoundControl (monsters/gogmazios/module/em089_snd.c) */
static void bgm_diag(struct frz *f)
{
    uint8_t *c = *(uint8_t **)MAIN(SND_MGR_PTR), st = 0xff, seen = 0xff;
    uint32_t v[2];
    if (!c || f->bgm_n >= 60) return;
    for (int i = 0; i < 4; i++)
        if (FIELD(uint16_t, c, 0x1b5e + 0xc * i) == FIELD(uint16_t, REC(f->self), 0x1b6))
            st = c[0x1b5b + 0xc * i], seen = c[0x1b5c + 0xc * i];
    v[0] = c[0x1b92] | st << 8 | seen << 16 | (uint32_t)c[0x24] << 24;
    v[1] = c[0x1ab0] | c[0x1ab2] << 8 | c[0x1ab3] << 16 | FIELD(uint32_t, c, 0x1ab8) << 24;
    if (v[0] == f->bgm_last[0] && v[1] == f->bgm_last[1]) return;
    f->bgm_last[0] = v[0];
    f->bgm_last[1] = v[1];
    f->bgm_n++;
    logf("frenzy: %x bgm state %u, entry state %u notice %u, ctl+0x24 %u, ch1 %u / %u kind %u id %x", f->id, c[0x1b92],
         st, seen, c[0x24], c[0x1ab0], c[0x1ab2], c[0x1ab3], FIELD(uint32_t, c, 0x1ab8));
}

/* GU's first notice (0x4e4224 at 0x4e4ef4, r6 the unit, r1 = &ctl+0x1b9d, the discovery sting flag it sets next, C):
 * 4U's scan 0x308744 raises its frenzy jingle flag (+0x1787 -> jingle 19) instead of the normal one (+0x1786 -> 9) when
 * the noticed monster is frenzied (0x93731c), and the Apex one (+0x1837 -> 20) when it is Apex once (W+0x545) and
 * holds the Apex slot (pose 8 / 9), C. Here: GU's flag is not set (its store goes to a dummy) and se4u.c plays the
 * jingle; every other monster keeps GU's sting */
HI_ENTRY(frenzy_notice)
{
    static uint8_t s_dummy;
    struct frz *f = find((void *)hi[0]);
    uint32_t jingle = !f ? 0 : f->on ? 19 : f->apex_once && (f->pose == 8 || f->pose == 9) ? 20 : 0;
    if (!jingle) return 0;
    regs[R1] = (uint32_t)(uintptr_t)&s_dummy;
    s_sting = FIELD(uint16_t, REC(f->self), 0x1b6) + 1u;
    logf("frenzy: %x first notice: 4U jingle %u instead of GU's discovery sting", f->id, jingle);
    se4u_play(0, jingle);
    return 0;
}

int frenzy_pack_begin_c(uint32_t *regs) { s_pack = (void *)regs[R0]; return 0; }
int frenzy_unpack_begin_c(uint32_t *regs) { s_unpack = (void *)regs[R0]; return 0; }

int frenzy_pack_c(uint32_t *regs)
{
    struct frz *f = find(s_pack);
    if (f) STACK(regs)[152 + 19] = (uint8_t)(0x80 | f->on | f->once << 1 | f->apex_once << 2 | f->apex << 3);
    return 0;
}

int frenzy_unpack_c(uint32_t *regs)
{
    struct frz *f = find(s_unpack);
    uint8_t b = ((const uint8_t *)regs[R1])[19];
    if (!f || !(b & 0x80)) return 0;
    if (f->on != (b & 1) || f->once != (b >> 1 & 1) || f->apex != (b >> 3 & 1))
        logf("frenzy: %x net: frenzied %u -> %u, once %u -> %u, Apex %u -> %u", f->id, f->on, b & 1, f->once,
             b >> 1 & 1, f->apex, b >> 3 & 1);
    f->on = b & 1;
    f->once = b >> 1 & 1;
    f->apex_once = b >> 2 & 1;
    f->apex = b >> 3 & 1;
    if (f->on) f->pending = 0;
    if (f->apex) f->apex_pending = 0;
    return 0;
}

int frenzy_aura_c(uint32_t *regs)
{
    void *self = (void *)regs[R4];
    struct frz *f = find(self);
    const struct aura_row *row = 0;
    uint8_t *rec = REC(self);
    float *t, *rage = &FIELD(float, rec, 0x5c6c), *tired = &FIELD(float, rec, 0x5c70);
    uint32_t k;
    void *eff;
    if (!f) return 0;
    for (uint32_t i = 0; i < sizeof s_aura / sizeof s_aura[0]; i++)
        if (s_aura[i].gu_id == f->sid) { row = &s_aura[i]; break; }
    if (!row) return 0;
    if (f->pose == 2 || f->pose == 3 || f->pose == 7 || f->pose == 8) {   /* 4U 0x91a18c: the pose's 1018 alone */
        if (row->iv[3] && timerDown(self, &f->aura, 1.0f)) {
            eff = efx_self(self, AURA_PEL + 1018);
            f->aura = (float)row->iv[3];
#ifdef TEST_FRENZY
            if (f->aura_logged != 4) {
                f->aura_logged = 4;
                logf("frenzy: %x aura pose %u: PEL %u (4U MEF 1018) every %u f -> effect %x", f->id, f->pose,
                     AURA_PEL + 1018, row->iv[3], (uint32_t)eff);
            }
#endif
            (void)eff;
        }
        return 1;
    }
    if (!ACTIVE(f)) return 0;                           /* GU's own rage / tired posts */
    if (cloaked(f, self)) return 1;
    if (f->apex) {      /* 4U 0x91a1b0: MEF 1030 (the Apex em's own EFL) on its own timer W+0x793c and 1013 on W+0x7938,
                           neither in state class 4, no enraged / tired records (C) */
        const struct apex_row *ar = apex_row_of(f->sid);
        if (ar && timerDown(self, &f->apex_aura, 1.0f) && rec[REC_STATE] != 4) {
            eff = efx_self(self, AURA_PEL + 1030);
            f->apex_aura = (float)ar->aura;
            if (f->aura_logged != 5) {                  /* once per Apex phase: is the arc's PEL 4030 posted */
                f->aura_logged = 5;
                logf("frenzy: %x aura Apex: PEL %u (4U MEF 1030) every %u f -> effect %x", f->id, AURA_PEL + 1030,
                     ar->aura, (uint32_t)eff);
            }
        }
        if (timerDown(self, &f->aura, 1.0f) && rec[REC_STATE] != 4) {
            efx_self(self, AURA_PEL + 1013);
            f->aura = (float)row->iv[0];
        }
        return 1;
    }
    if (rageOn(self) == 1) { k = 1; t = rage; f->aura = 0.0f; *tired = 0.0f; }
    else if (tiredOn(self) == 1) { k = 2; t = tired; f->aura = 0.0f; *rage = 0.0f; }
    else { k = 0; t = &f->aura; *rage = *tired = 0.0f; }
    if (timerDown(self, t, 1.0f) && (k || rec[REC_STATE] != 4)) {
        eff = efx_self(self, AURA_PEL + 1013 + k);
        *t = (float)row->iv[k];
#ifdef TEST_FRENZY
        if (f->aura_logged != k + 1) {
            f->aura_logged = (uint8_t)(k + 1);
            logf("frenzy: %x aura %s: PEL %u (4U MEF %u) on joint %u every %u f -> effect %x", f->id,
                 k == 1 ? "enraged" : k == 2 ? "tired" : "frenzied", AURA_PEL + 1013 + k, 1013 + k, row->joint,
                 row->iv[k], (uint32_t)eff);
        }
#endif
        (void)eff;
    }
    return 1;
}

int frenzy_dtor_c(uint32_t *regs)
{
    struct frz *f = find((void *)regs[R0]);
    if (f) {
        logf("frenzy: %x gone (frenzied %u, overcome %u times, Apex %u, weakened %u times)", f->id, f->on, f->times,
             f->apex, f->weak_times);
        if (s_patch[f - s_frz].live) areaRemove(GU_UNIT_MGR, &s_area[f - s_frz]);   /* GU's slot 16 0xfb07b8 */
        s_patch[f - s_frz] = (typeof(s_patch[0])){ 0 };
        *f = (struct frz){ 0 };
    }
    return 0;
}

void frenzy_arc_path(uint32_t *regs)
{
    static uint32_t s_quest;
    uint32_t id = regs[R3] & 0xffff, quest = port_quest_id();
    if (regs[R2] != 48 || !quest_state(quest, (uint16_t)id, -1) || port_by_em(id) >= 0 || !arc_installed((uint16_t)id))
        return;
    uint32_t v = (id >> 8 & 15) == 4 ? 14 : 15;        /* a Deviant: its Apex Deviant arc (arc_installed) */
    regs[R3] = (regs[R3] & ~0xf00u) | v << 8;
    if (s_quest != quest) {
        s_quest = quest;
        logf("frenzy: quest %u: enemy arc %x -> variant %u", quest, id, v);   /* logf has no field widths */
    }
}

/* 4U's frenzy crystals (header: frenzy_tally, frenzy_crystal_group) */
#define CRYSTAL_COND 240        /* GU's conds are 10..60 (table 0x162a736) and 10 for a capture (0x3a6f54) */
#define QUEST_BRK_N  0x564      /* u8 break list entries (at most 60, 0x3a6f54) */
#define QUEST_BRK    0x566      /* 6-byte entries {u16 ID, u8 cond, u8 count, u16 flags} */
int frenzy_tally_c(uint32_t *regs)
{
    uint8_t *q = (uint8_t *)regs[R0];
    struct frz *f = regs[R2] ? 0 : find((void *)regs[R1]);
    uint32_t n, i;
    /* 0x6aaaa8: an Apex species always; an Apex Deviant none (its quest gives the permit quest's rewards) */
    if (!f || f->dev || f->crystal || !(f->on || f->once || f->ap)) return 0;
    f->crystal = 1;
    n = q[QUEST_BRK_N];
    for (i = 0; i < n; i++) {
        uint8_t *e = q + QUEST_BRK + 6 * i;
        if (FIELD(uint16_t, e, 0) == f->id && e[2] == CRYSTAL_COND && !FIELD(uint16_t, e, 4)) break;
    }
    if (i < n) q[QUEST_BRK + 6 * i + 3]++;
    else if (n < 60) {
        uint8_t *e = q + QUEST_BRK + 6 * n;
        FIELD(uint16_t, e, 0) = f->id;
        e[2] = CRYSTAL_COND;
        e[3] = 1;
        FIELD(uint16_t, e, 4) = 0;
        q[QUEST_BRK_N] = (uint8_t)(n + 1);
    } else {
        logf("frenzy: %x: break list full, no crystal", f->id);
        return 0;
    }
    logf("frenzy: %x killed / captured (frenzied %u, once %u): crystal entry added", f->id, f->on, f->once);
    return 0;
}

/* the quest's rank byte [[quest + 0xa4] + 44] (module/items.c: GU's files s1 Low, s2 High, s4 G; 0x3a6f54 reads > 4
 * as 1) -> LR / HR / G (G: 3, a file no rank of ours names, read as HR) */
int frenzy_crystal_group_c(uint32_t *regs)
{
    const uint8_t *rec = (const uint8_t *)regs[R0], *q, *info;
    uint16_t id;
    int r;
    if ((regs[R1] & 0xff) != CRYSTAL_COND) return 0;
    id = FIELD(uint16_t, rec, 4);
    q = *(uint8_t **)MAIN(QUEST_MGR);
    info = q ? FIELD(const uint8_t *, q, 0xa4) : 0;
    r = info ? info[44] : 1;
    r = r == 4 ? 2 : r == 2 || r == 3 ? 1 : 0;
    regs[R0] = 0;
    for (int k = 0; k < FRENZY_SPECIES_N; k++)
        if (frenzy_species[k].gu_id == id) regs[R0] = (uint32_t)(uintptr_t)frenzy_species[k].crystal[r];
    /* an Apex registry ID (variant 3) rolls its 4U Apex em's own group 1 (the Zenith Wyvern Gems), not its base's */
    for (int k = 0; (id >> 8 & 15) == 3 && k < FRENZY_APEX_N; k++)
        if ((frenzy_apex[k].gu_id & 0xff) == (id & 0xff)) regs[R0] = (uint32_t)(uintptr_t)frenzy_apex[k].crystal[r];
    logf("frenzy: crystal group for %x, rank class %d%s", id, r, regs[R0] ? "" : ": no species row");
    return 1;
}

/* EMC op 0x91 (header): r8 = the monster, r9 = the op's mode byte */
HI_ENTRY(frenzy_op91)
{
    struct frz *f = find((void *)hi[2]);
    if (!f || !f->ap || !f->apex || f->dev || *(const uint8_t *)hi[3] != 0) return 0;   /* a Deviant: GU's switch */
    STACK(regs)[0x1ff] = 0;
    regs[R0] = 0;                                       /* no skip: the block body runs */
    return 1;
}

#define APEX_BOUNCE_PEL 2910      /* tools/frenzy_arc.py APEX_BOUNCE_PEL: qe000_005, a world record of the Apex arcs */

/* the hit point of the class functions' hit (header: Apex bounce spark): the handler's r3, kept in a callee-saved
 * register its call site's return address names, which the class function pushed (lr at sp+lr_at, that register at
 * sp+reg_at); 0 for another caller (the Palico's 0x174c0c) */
static const float *apex_hit_point(const uint8_t *sp, uint32_t lr_at, const uint32_t (*sites)[2], int n)
{
    uint32_t lr = *(const uint32_t *)(sp + lr_at);
    for (int i = 0; i < n; i++)
        if (lr == MAIN(sites[i][0])) return *(const float *const *)(sp + sites[i][1]);
    return 0;
}

/* hardness (header): the hit record's +12 flag 4 on an Apex monster, no Drive Wystone -> the bounce class 0 and 4U's
 * bounce spark at the hit point */
static int apex_bounce(void *monster, const uint8_t *rec, void *hunter, void *attack, const float *pos,
                       const char *who)
{
    struct frz *f = find(monster);
    /* no traced GU writer clears the record's +0xb5 per attack (its zeroing stores 0x4cf764 / 0x4cfe74 are another
     * struct's), so every class decision drops the mark: it only ever stands for this record's latest hit */
    FIELD(uint8_t, attack, 0xb5) &= (uint8_t)~0x40;
    if (!f || !f->apex || !(FIELD(uint16_t, rec, 12) & 4)) return 0;
    if (hunter && wystone_any_active(hunter)) return 0;   /* the Wystone rework: every stone (4U: Drive / Proto) */
    FIELD(uint8_t, attack, 0xb5) |= 0x40;               /* the Apex bounce mark (header): Mind's Eye can't lift it */
    if (pos) efx_world(monster, APEX_BOUNCE_PEL, pos, 0);
#ifdef TEST_FRENZY
    logf("frenzy: %x Apex hardness: %s hit on part %u bounces", f->id, who, rec[6]);
#else
    (void)who;
#endif
    return 1;
}

/* blade 0x178030 at 0x17836c (tst r1, #0x2000; mov r1, r4): r2 = the monster, r3 = the hit record, the hunter its
 * first stack argument (sp+0x6c in its frame) */
int frenzy_bounce_b_c(uint32_t *regs)
{
    /* the melee handler 0x176ad0 (its r10) and 0x170adc's branch (its r7) */
    static const uint32_t sites[][2] = { { 0x176ddc, 0x5c }, { 0x171184, 0x50 } };
    const float *pos = apex_hit_point(STACK(regs), 0x64, sites, 2);
    if (!apex_bounce((void *)regs[R2], (const uint8_t *)regs[R3], *(void **)(STACK(regs) + 0x6c), (void *)regs[R4],
                     pos, "blade")) return 0;
    regs[R1] = regs[R4];
    return 1;                                           /* MID_EXIT 0x178374: movne r10, r9 (= 0) */
}

/* gunner 0x1748a8 at 0x174ae0 (tst r1, #0x2000; mov r1, r4): r2 = the monster, r3 = the hit record, the hunter its
 * second stack argument (sp+0x54) */
int frenzy_bounce_g_c(uint32_t *regs)
{
    /* the shot handler 0x173a24 (its r10) and 0x170adc's two branches (its r7) */
    static const uint32_t sites[][2] = { { 0x173c60, 0x44 }, { 0x1710d8, 0x38 }, { 0x1711d8, 0x38 } };
    const float *pos = apex_hit_point(STACK(regs), 0x4c, sites, 3);
    if (!apex_bounce((void *)regs[R2], (const uint8_t *)regs[R3], *(void **)(STACK(regs) + 0x54), (void *)regs[R4],
                     pos, "gunner")) return 0;
    regs[R1] = regs[R4];
    regs[R0] = 0;
    return 1;                                           /* MID_EXIT 0x174ae8: movne r0, #0 */
}

/* GU's bounce check 0x2a87a8 at 0x2a8844 (header: Apex bounce mark): r5 = the hunter, r6 = the class; 1 skips its
 * Mind's Eye block while an active record (+5 != 0 as 0x2a87d8 tests, +6 != 255) holds the mark */
HI_ENTRY(frenzy_mindseye)
{
    const uint8_t *hunter = (const uint8_t *)regs[R5];
    if (hi[0] != 0) return 0;
    for (int i = 0; i < 2; i++) {
        const uint8_t *a = hunter + 0x3020 + 0xb8 * i;
        if (a[5] && a[6] != 255 && (a[0xb5] & 0x40)) {
#ifdef TEST_FRENZY
            logf("frenzy: Apex bounce kept past Mind's Eye");
#endif
            return 1;
        }
    }
    return 0;
}

/* the variant-3 gates (header): 1 = the monster's full ID is an Apex variant 3 (its variant byte may hold the alias) */
static int apex_gate(void *self, int n)
{
    int yes = self && (FIELD(uint16_t, self, EN_ID) >> 8 & 15) == 3;
#ifdef TEST_FRENZY
    static uint16_t s_logged;
    if (yes && !(s_logged & 1u << n)) {
        s_logged = (uint16_t)(s_logged | 1u << n);
        logf("frenzy: %x passes GU's variant-3 Apex gate %d", FIELD(uint16_t, self, EN_ID), n);
    }
#else
    (void)n;
#endif
    return yes;
}

/* Rajang 0xde5770 loads the variant with writeback (r6 = this+0xb5f5, read again at 0xde5870), so its hook sits on the
 * else path 0xde57dc (r4 = this), which the variant-3 path also reaches at its end: s_gate1 lets that second arrival
 * through */
int frenzy_gate_1_c(uint32_t *regs)
{
    static void *s_gate1;
    void *self = (void *)regs[R4];
    if (s_gate1 == self) { s_gate1 = 0; return 0; }
    if (!apex_gate(self, 1)) return 0;
    s_gate1 = self;
    return 1;                                           /* MID_EXIT 0xde577c */
}
/* Rajang 0xdefd1c (ldrb r4, [r5, r0]): r4 is the result after it (variant, 0 when not Apex) */
int frenzy_gate_2_c(uint32_t *regs)
{
    if (!apex_gate((void *)regs[R5], 2)) return 0;
    regs[R4] = 3;
    return 1;                                           /* MID_EXIT 0xdefd28 */
}
#define GATE(n, reg) int frenzy_gate_##n##_c(uint32_t *regs) { return apex_gate((void *)regs[reg], n); }
GATE(3, R4)   /* Deviljho 0xe82200 -> 0xe8220c */
GATE(5, R4)   /* Najarala 0xf7dfc8 -> 0xf7dfd4 (its else tests variant 1 = Tidal) */
GATE(6, R4)   /* Najarala 0xf8af48 -> 0xf8af54 */
GATE(8, R4)   /* Seregios 0xfe1158 -> 0xfe1164 */
HI_ENTRY(frenzy_gate_4) { (void)regs; return apex_gate((void *)hi[0], 4); }   /* Najarala 0xf7ccf8 (r6) -> 0xf7cd04 */
HI_ENTRY(frenzy_gate_7) { (void)regs; return apex_gate((void *)hi[1], 7); }   /* Seregios 0xfdddf8 (r7) -> 0xfdde04 */
HI_ENTRY(frenzy_gate_9) { (void)regs; return apex_gate((void *)hi[3], 9); }   /* Seregios 0xfebccc (r9) -> 0xfebcd8 */
