# Dunes (Night) (4U stage 18, m18) as a GU stage alias

State: map package maps/dunes_night 0.2.0 (2026-12-08): the map, its area maps and its two Harvest Tours (0.1.0
played by the user 2026-12-07: approved, with four findings, section 6), and the night quests that 4U puts on m18 on
this map with their 4U stage-18 area moves (section 7); requires core 4.0.2; 0.2.0 not played.

Tools (maps/dunes_night/tools/): build_dunes_night.py (stage arcs, map_com, streams, temperatures),
build_dunes_night_ui.py (area maps), items_dunes_night.py (gathering items); package build.py steps stage / ui / tours
(tools/tour4u.py) / stagename / pack. Approach = Heaven's Mount's and Sunken Hollow's (their builders' helpers are
imported, their lighting / filter rules apply unchanged).
Marks: C = confirmed in code or data, S = strong (a GU / 4U precedent), G = guess.

## 1. Host: GU stage 5 (the Dunes, Capcom's port of 4U m17) -> folder m32
- 4U m18 is the night variant of 4U m17. GU stage 5 is m17: its per-area temperatures equal 4U m17's (asserted by the
  builder, C), and its geometry, collision, gathering and exits equal 4U m17 except where Capcom changed points (below).
- 4U m18 differs from m17 only in: area 3 (larger, new exits to 7 and 11; geometry and collision of areas 3, 5, 7 come
  from m18, C: 4U m18 vs m17 file compare), the breakables, the area-map record of area 3 (4U table 0xeebe0c + 0x18*18
  vs + 0x18*17: only area 3 differs, (1.6, 5, -10), C), the lighting / sky filters, the gathering lists and the
  temperatures (section 3).
- Area numbering: GU area N = 4U m18 area N (12 areas each, C).
- Whole map: GU dims[5] = 60000 (GU 0x505858: dims + 0x28 = 0xea60, C), 4U m18 W 60000 (literal 0x659258, C) ->
  wholemap_k 1.0.

## 2. Stage files (build_dunes_night.py)
- Areas 3 / 5 / 7: 4U m18 models, collision and SIS; every other area keeps GU's (same counts as 4U, C).
- Area 5 collision drops parts 9 and 10: they are 4U's k05 breakable, which has no GU slot; Capcom dropped it on the
  day map too (C: GU m05a05d has no such parts).
- Lighting: GU's day -f files as the base, 4U's night -f through the port filter (s4.port_filter, hm.filter_4u_only,
  sh.gu_corrector, sh.mhfilter_gradient), as Heaven's Mount. Sky sets for areas 1, 2, 3, 4, 7, 11 from 4U's -f
  (uBaseModels only). 4U's -f02 (Kushala Daora's mist) is not used: 4U loads it only with Kushala (C: 4U stage loader).
- 4U's night mist cards (m18d_kiri00 / 01) in areas 2 and 7 are kept: 4U's night map has them, GU's day map has none
  there (a LOOK CHANGE against GU's day map, told to the user). GU's own area-10 mist billboard stays.
- Environment effects (sand, dust) stay GU's (memory environment-effects-gu).
- Breakables: 4U night a05 k01..k04 (mId 1..4), a07 k02 / k03 (mId 2 / 3), a10 k00 -> GU slot k01 (mId 1), through
  s4.convert_kobj. GU's day kobjs and its scroll collision s00 are dropped. kod: 4U st18 rows minus (5, 5, 4); vitals
  GU's for areas 5 / 10, 100 for area 7 (C: 4U st18 kod).
- hold_kobj_areas [5, 7]: 4U starts with them intact; GU's quest-start command 0 would open them. Area 10's breakable
  can't be held (the core's mask covers areas 0..7): it opens at quest start as on GU's day map (DEVIATION).
- Streams: 4U str_m18.stq has 13 streams (a00n..a11n + com\wav\rain for sequence 20, C: each 36-byte record's first
  u32 = its path's file offset). GU m05's sequences 0x14 / 0x15 have no 4U stream -> the area-1 stream (G). Battle
  theme: hm.build_battle_theme('dunes_night', ...), BGM ID 0x90b (allocations.toml).
- Gathering: 4U m18d IPL lists (Low / High / G) in GU items (items_dunes_night.py: same English name, Heaven's Mount's
  substitutes, and Power Nectar: Fire -> Power Jelly, Stam Nectar: Water -> Heavy Jelly, Speed Nectar: Ice -> Speed
  Jelly, Nectar: Ice+ -> Ice Ambrosia, Speed Nectar: Ice+ -> Speed Jelly+, Gloamgrass Bud -> Water Lily Tuber (G);
  0 items missing). Bug-point icons 13 -> 21, 14 -> 22 (Capcom's own mapping, C: checked on kind-3 points only). Capcom
  also turned one area-6 bone pile (icon 11) into a herb point (icon 3) on the day map: a point edit, kept GU's.
- map_com: relation regenerated for areas 5 and 7 (GU ships none for area 3, C); camera XFS dropped for the three 4U
  areas (only m05a05d-cam exists, C); rocket points: GU's on-floor points kept, (0, 0, 0) = "none" kept (area 7).
- Navigation points (point_pos, way_point, area_patrol) stay GU's: GU m05 already has monster points for every 4U
  night hop, 3 <-> 7 and 3 <-> 11 included, and they lie on the night floors (C, routes_dunes_night.py). The night
  area moves: section 7.

## 3. Hot and cold areas (C)
- GU: per-area byte in GU's map_com record stage\m05d\m05d (type 0x6ff78212, 20-byte records, byte +0xa), read by GU
  0x500818; the hunter's hot state is 0x2a6b4c, cold state 0x2a6c68. Values: 0 neutral, 1 hot, 2 very hot, 3 cold,
  4 very cold.
- 4U: stage-class 24-byte records, byte +8. m17 (literal 0x658fa0 -> 0xdee074): areas 2 and 7 = 1 (hot). m18 (literal
  0x659258 -> 0xdee194): areas 2 and 7 = 3 (COLD).
- The builder writes 4U m18's values into the alias's record after asserting GU m05 == 4U m17: day [0,0,1,0,0,0,0,1,0,
  0,0,0] -> night [0,0,3,0,0,0,0,3,0,0,0,0]. No hook needed.
- So at night the hunters need HOT Drinks (4U m18 supply boxes: Hot Drinks in 20 of 20 quests, C).
- The night quests on this map get Hot Drinks (section 7): the village builders keep 4U's Hot Drinks, the hub
  quests' GU boxes swap Cool -> Hot (tools/quest4u.py night_drinks).
- How found: GU: the hunter's heat / cold damage state, back to the stage record read at 0x500818. 4U: the same state
  in dump/mh4u.asm, back to the stage-class table literal per stage.

## 4. Harvest Tours (tools/tour4u.py, package.toml [[tour]])
- 844 (Village 8*) = 4U caravan 813, template GU 821 (Volcanic Hollow Village 8*); 11399 (Hub G3) = 4U G2 10908,
  template GU 11343 (Volcanic Hollow G3); caravan -> village, guild -> hub (memory quests-4u-placement). 4U has no
  High Rank guild tour of the night Dunes.
- Intruder: 4U's own record, area 2 at (0, 0, 0) angle 0. GU uses (0, 0, 0) on a field map too (S: q1110109, its
  Rathalos b_m08em002_00 in area 10); to watch in the test.
- Small monsters: 4U's lists, 22 species; Delex is not in GU (left out).
- drinks_4u = true: GU's tour boxes hold no drink (only Map and Paw Pass Ticket); 4U's start box has Hot Drink x2 ->
  added after the template's items (844: 1 slot, 11399: 4 slots, as 4U's kind-0 slots, C).
- 4U's restock delivery (supply kind 3) is not ported: GU tours have none (DEVIATION).
- Pink Rathian (11399): she spawns as her GU stand-in Rathian, and her subquest counts Rathian (the 4U text still says
  Pink Rathian). The core swaps a port in only in its own or guest_in quests (module main.c standin_swap gated by
  port_running_quest, which is -1 for map tours; the subquest target compares the em ID). DEVIATION; a core extension
  (guest swap + subquest target in map tours) is a follow-up.

## 5. Side finding (for Heaven's Mount, not changed here)
- Heaven's Mount's builder assumes 4U's -f01 is weather and always used; on m18 -f01 belongs to a Gore Magala
  variant, so the assumption is worth checking there (G).

## 6. The user's test of 0.1.0 (2026-12-07) and the fixes (0.2.0)
- "A white veil just before the area change" (areas 2 / 7): 4U's night mist planes m18d_kiri00 / 01 (an
  ImagePlaneFilterRange card at the exits) are RGBA8 with alpha 13..209 in 4U; the shared converter wrote them as
  opaque BC1 (C). keep_alpha() re-encodes 4U textures with alpha that came out opaque (BC3; rgba8 where GU's own
  texture of that name is rgba8). Only this map's arcs; the shared converter is unchanged.
- "The sun is in the sky as well as the moon": GU's day GodRaysFilter (sun rays, white, mDirection) stayed in GU's
  area filters; 4U m18's -f has no such class (C). Removed (gu_day_only). GU's HazeFilter (heat shimmer of the hot
  areas 2 / 7, cold at night) is switched off (Draw 0). LOOK CHANGE (told to the user).
- God rays from the moon: 4U m18 has no GodRaysFilter in any area (C), so 4U shows none; GU's filter could draw moon
  rays, but that would be a look addition beyond 4U (the user's decision; not done).
- Herbivores jumping about 2 m in a cave: gaps in the small-monster (esl) records written by esl_gu
  (monsters/stygian_zinogre/tools/build_em057_01_quest.py, shared by tools/tour4u.py and the frenzy quest builder;
  fixed there: every tour and frenzy quest built with it is rebuilt, frenzy q0000642 changes).

## 7. Night quests on the night Dunes (2026-12-08)
- Moved (allocations.toml quest_maps): Pink Rathian 843; Monoblos 1058, 10785; Black Diablos 11378, 11380 (11379
  stays on the day Dunes); Desert Seltas Queen 11374; Shrouded Nerscylla 1062, 11370,
  11371; Apex Diablos 11393. Each monster package requires dunes_night.
- Area moves: tools/routes_dunes_night.py writes each GU-native monster's route files (package.toml [routes]) from its
  4U class's stage-18 data (routes_native.area_files: hops from the class EMC's CASE 18 tables, sleep / eat areas from
  the class vtable slot 66, [behaviour]); ports get their own copy where their 4U class routes differently
  ([port_routes] own = true: Monoblos em101, Black Diablos em100, Apex Diablos em119, Shrouded Nerscylla em096), else
  the GU monster's. Their AR4U / AR4S / AR4D for stage 18: tools/leave4u.py (MAP_ALIASES dunes_night).
  [stage] links = the m18 SIS area pairs (3 <-> 7 and 3 <-> 11 included), ai_stage = 248 (GU's AI number for 4U 18).
- Checks (C): no 4U hop is blocked (every one has GU points or a 4U exit / entry); the quests' spawn areas are areas
  of the monster in 4U stage 18.
- Rathian class: its stage-18 routing sits under class switch 0x6f k = 13 (4U 0x6ec2f0: true only in 4U quest 821,
  S); 4U takes the ELSE branch in every other quest, so that one is used (leave4u CLASS_CONST).
- Diablos class (Diablos, Monoblos, Black Diablos, Apex): area 3 has one case with no target (an empty ELSE): no move
  there from that case (routes4u select_4u), as in 4U (S).
- Daimyo Hermitaur: 4U lists area 5 as a stay area without a hop row or a stay timer: not one of its areas here (a
  note, as 4U never sends it there, S).
- Nerscylla (GU's): 4U em027 has no stay timers on stage 18; it leaves areas by its other moves only (as 4U, C).
- Drinks: village quests keep 4U's Hot Drinks (843 already had them; 1058 and 1062 no longer swap to Cool); hub
  quests use GU hub boxes (the rule for hub quests) whose Cool Drinks become Hot. 10785 and 11393 keep GU template
  boxes: 4U's boxes differ (10785 = 4U m00818's single-player box; 11393 = 4U m11020, a 4-player box with Recover S,
  Power Coating x20, Nulberry, EZ Sonic Bomb, EZ Max Potion) (DEVIATION, as before the move: only the drinks change).

## 8. How each monster changes areas: 4U's way built in (2026-12-08, core 4.2.0)

The user's rule: every area move as in 4U (which link, where it leaves / appears, how: walk / dig / fly / jump) and
provable; problems are reported, never filled by a guess. The proof per class and map is in the side-session notes
(local_caaf00b0...: dunes-night-way-flyers / -diggers / -walkers.md, audit-ways-{day-dunes, heavens-mount,
sunken-hollow, other-maps}.md, desert-seltas-dig-recipe / -build.md, flyers-arrival-recipe / -build.md,
route-steps-build.md). C = read in code / data, S = strong inference, G = guess.
- Route steps (C): a 4U route step's byte +8 is the group-2 script the class runs on the way TO that step (op 06
  0x9411a8 -> 0x93d584(this, 2, n)); the dig / jump actions live there, not in the leave scripts. tools/leave4u.py
  dig_way reads them: DIG_STEP_SCRIPTS (Diablos class, Cephadrome, Seltas Queen, Daimyo, Gravios class),
  JUMP_STEP_SCRIPTS (Zinogre class 3/7). AR4U byte 9 = the way (module/area4u.c AR_WAY).
- Night Dunes, per class: Diablos class (Monoblos, Black / Apex Diablos) dig right after the route starts and travel
  burrowed (WAY_DIG_START, type 9 digs where it stands; S: 4U's one walk action 2/24 before the dig is not walked);
  Cephadrome and the weakened Queen dive / dig where they stand (type 4); Daimyo (1>2 1>3 1>4 2>1 3>1 3>4 4>1 4>3) and
  the normal Queen dig after reaching the step before the dig step (WAY_DIG_AT, type 3); flyers (Rath class, Seregios,
  Seltas, Rajang's leap) cross 4U's half-way plane between the area origins and fly to 4U's fly-in own point (emd word
  19 [2], tools/flyin4u.py), then land on it (4U's exact touch-down spot depends on the motion: not traced);
  walks follow 4U's route steps in order (AR4W; S: the start step by GU's ray twin 0x182f70; G: 300 frames without
  coming 150 closer count as a reached intermediate step, 4U's rule is 10 passes of the step script); Desert Seltas
  walks his in-area route, digs (s34) and surfaces at own point 0 (his own area_act_tbl record, AATO; S: stays buried
  when his Queen is there). Nerscylla's exit point 2 = point 0: the same coordinates in 4U's data (C).
- Not built (for the user to decide): the Sunken Hollow's walk_areas rule (flyers walk there since Purple Gypceros
  flew through area 3's roof; 4U flies low and changes area mid-air), Red Khezu's 5 <-> 6 cave crawl on GU 14 (4U:
  wall / ceiling moves along the route, no flight; GU has no kind scripts for it), Stygian Zinogre's 8>6 warp on GU 12
  (4U changes the area where it stands; only on moves that pass 8 toward 7), Pink Rathian's fly-up from route 0's end
  to own point 9 on the day Dunes (3/17 3/96), Congalala's take-off where it stands on Heaven's Mount and the weakened
  Kut-Ku / Gypceros walk to a GU leave point (GU's 1 / 5 rule kept), the Queen's own-point walk before her route.

## 9. Sleep / eat spots and the exit as in 4U (2026-12-08, core 4.2.0; the user's Stygian report)

The user saw Stygian Zinogre on Heaven's Mount lie down right at the entrance of area 7 and turn strangely at exits
(older build). Proof: side-session notes stygian-sleep-turn.md and spots4u-build.md (local_caaf00b0...).
- Sleep (C): GU finds the sleep spot by 0xb29bc (point_pos flags 0x40); our 4U maps ship none, so the stale walk-in
  point stayed: he slept at the entrance. Eat: 0xb3088 flags 0x80 from 0x8ac4c (none either on Heaven's Mount).
  Now SP4U (tools/spots4u.py) carries each monster's own 4U spot per area from its 4U sleep / eat script (the own
  point the script targets, C, or step 0 of its in-area route, S), and module/spots4u.c answers GU's searches with
  it, on every map in leave4u.places() (also GU's maps for the ports, and GU's own spots on the night Dunes). The
  prog_type spot is the one every 4U quest of that monster on that stage uses (Black Diablos stage 17: prog 1), else
  prog 0. Facing: the heading of 4U's last walked leg (S), else the heading of the walk to the spot (S).
- Exit (C): 4U changes area on reaching route step 0 with no action; GU's type-2 walker ran a walk-out (2/32 turn +
  walk to the far point, which our AR4U exits put on the edge itself) = the strange turn. spots4u_exit @0x8f7f4 sends
  a move on an AR4U exit to GU's own transfer path 0x8f73c.
- Not found (left to GU): Gore Magala's eat spot on Heaven's Mount (no stage-5 eat case in 4U), Blue Kut-Ku's on
  stage 1 (eats where it stands, S). Not read: whether the actions run between walk and lie-down turn (G), how near
  counts as arrived (G).
