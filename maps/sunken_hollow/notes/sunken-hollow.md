# Sunken Hollow (4U stage 2, m02) as a GU stage alias

State: map package maps/sunken_hollow 0.4.2 (the map and its three Harvest Tours), requires core 3.2.0 (its stage
hooks first ship there; 0.4.1 said 3.0.0, a core that never had them). The larger set of 4U Sunken Hollow quests with
GU monsters (up to 48) was built in earlier test builds and is not in the package (section 11).

Tools (maps/sunken_hollow/tools/, formerly tools/): build_sunken_hollow.py (stage arcs, map_com, streams, monster
routes), build_sunken_hollow_ui.py (maps), build_sunken_hollow_quest.py (quests), gates_sunken_hollow.py; package
build.py steps stage / ui / tours / stagename / pack. Report: dump/converted/sunken_hollow/sunken_hollow_report.json.
Approach = Heaven's Mount's (monsters/stygian_zinogre/notes/heavens-mount.md; its builders' generic helpers are
imported, its lighting / filter rules apply unchanged).
Facts are read in code or data unless marked "inferred" or "not verified".

## 1. Host: GU stage 13 (Primal Forest) -> folder m31
- 4U m02 has 11 areas (0xe087b4[2] = 11). GU 11-area stages: 6, 7, 11, 12, 13, 23 (0x162bbe8).
- Stage 13, not 7: on stage 7 (the Marshlands; Khezu has map-7 area data) the hunters need Hot Drinks in areas 3 / 7 /
  9 = the Marshlands' cold areas. 4U's Sunken Hollow is not cold (inferred: no Hot Drink in any of its 61 quests'
  supply boxes; Frozen Seaway 48 of 49). Where GU keeps the cold areas was not found: not in any file the alias keeps
  (filters, StageDataSet, SIS, collision, pec, shells, quest data: checked), no static stage x area table or immediate
  mask in main (searched) -> probably code by stage number. The Primal Forest has no hot / cold areas, so the alias
  inherits none.
- Gimmick flags u16[13] = 0x1911: 0x400 / 0x800 / 0x1000 make 0x4913e4 load models 0xd409 / 0xd414 / 0xd415 by file ID
  for a shell, each null-checked; not traced further. No night variant. GU ships no m13a01d-a-w00-shell.
- Whole map: dims[13] = 60000 -> wholemap_k 1.0. Texture is BC3 (tools/tex.py's BC1 has no punch-through alpha).
- Area numbering: GU area N = 4U Sunken Hollow area N for every area-indexed file the alias ships (geometry,
  collision, SIS exits, maps, routes, quest spawns, small monsters, sleep / eat areas). Host leftovers replaced:
  setItemData (the Primal Forest's second camp in area 10 and its area 2 / 7 entries -> camp in area 0 only, from the
  4U camp points), floorLvData (section 7). Still the host's: pec_m13d (per-area effect tint, cosmetic), snd_m13d,
  snd_fs_ase13, stage shells.

## 2. Core support (port_stage)
- A map package (package.toml kind = "map", gu_stage 13, folder 31, stage_4u 2) owns its stage alias (package.toml
  [stage] -> port_stages) and its Harvest Tours ([[tour]], tools/tour4u.py, allocations.toml [[map]]). Sunken Hollow
  adds port_stage fields read through port_running_stage() (a map without them keeps GU's behaviour):
  - routes (module/port.c route_c in the file_id hook, IDs below the port range): while the map's quest runs, a GU
    monster's area file (registry manifest fields 40 area_link, 41 area_eat, 42 map_info, 43 area_select, 44
    area_patrol; package.toml [routes]) resolves to the alias's copy in its map_com arc (path alloc.route_path, hash
    crc32 ^ ~0 as GU's file-ID table); its arguments are untouched when a copy is not loaded (logged);
  - ceiling_areas (stage_ceiling_c), links (stage_direct_c), battle_sound_khezu (stage_khezu_sound_c), section 7 / 8;
  - area map records for up to 13 areas (PORT_STAGE_AREAS; 4 before); a stage package's map records cover every area.
  The 65 route records, the ceiling mask 0xc and the links table are byte for byte those of the earlier stage-entry
  build.
- The map's GU monster data applies only on its own stage: a monster with stage_alias gets the map for every quest
  (port_running_stage), and e.g. Berserk Tetsucabra's 11254 plays on GU's Volcanic Hollow (stage 12). module/port.c
  port_running_alias = port_running_stage while the quest's stage (byte [[0x188ca48]+0x48], 0x503758..0x503760, the
  stage the stage requests use) is the map's gu_stage; route_c, stage_ceiling, stage_direct and stage_khezu_sound use
  it (stage_path already compares the requested stage).
- module/stage_alias.c: every hook reads one alias view (`alias_now`: the running quest's monster, else its stage
  package).
- Smaller: paths.gen(map), portdata.pack / version for a map, translate.needed reads map_data, tools/alloc.py accepts
  a map required by a bundle only (the Harvest Tours card brings Sunken Hollow; no monster requires it yet).
- History: before core 3.0.0 the map was a `[[stage]]` entry of allocations.toml (checked by tools/alloc.py
  check_stages, generated into out/port_monsters.c by module/build.py stages_c; port.h `struct port_stage`,
  `port_stage_installed` = its stage arc m<folder>d/m<folder>d.arc present, `port_stage_quest_owner`,
  `port_stage_running`; up to 64 quests, PORT_STAGE_QUESTS / tools/alloc.py STAGE_QUESTS) living in stages/<name> with
  its quests in the core. Core 3.0.0 (issue #14) does not hold quests for maps or monsters that are not installed.

## 3. 4U stage-2 code
- Stage init case 2 -> class 0x656040 / 0x655ff4. Its whole map: 0x655f98 calls 0x6c2ac8(obj, W 60000, records
  0xded894, 11) (literals 0x655fe0); KowareObj schedulers 0x6c2d4c(2, area 3, k 1..4); state table A = (3, 1..4,
  bits 0..3).
- Area 6 hunter gimmick: 0x6c80b4 (stage-2 branch 0x6c81b0, end of every area load) sets model groups / collision
  parts 40..45 of area 6 from the stage word +0x1c (0 at stage init, 0x6c5a80): parts 40 / 42 / 44 on, 41 / 43 / 45
  off. The word changes only through 0x6c722c from a hunter action (0x79ff1c.., ids 1..4). The model has groups 40 /
  42 / 44 only; collision parts 41 / 43 / 45 are dropped (HIDDEN_PARTS). Deviation: the hunter action (inferred:
  kicking down vines / a shortcut) has no GU counterpart, area 6 stays in its start state.
- No climb-type (1.0) exits in m02, no weather filter -f01, no hidden mesh groups.

## 4. What was converted
| file | content |
|---|---|
| a00..a10 | main model <- 4U m02aNNd; sets: every 4U set scheduler (-a0N, -sky, a05 -nolight) in GU slots -a00..; -f: GU structure minus props, 4U lights / fog (Heaven's Mount rules); area SE = 4U |
| m31d.arc | 4U m02a03d-k01..k04 (mId 1..4) -> a03d-k01..k04; STQR = 4U str_m02 (sequence = area, 6 -> a05d, 9 -> a08d; GU's stream-less 0x14 / 0x15 kept; 0x32 = 4U's quest-start jingle, section 8); battle STQR (section 8); gathering item model (section 6) |
| map_com m31 | collision 4U (area 6 minus parts 41 / 43 / 45); SIS verbatim; item pops 4U m02d (section 6); PEL m07_000 / _100 emptied; whole-map offsets 4U; kod 4U (vital 100, not verified); relation tables and floorLvData from the 4U floors (section 7); point_pos / way_point (section 7); area_patrol empty; GU cameras removed; the GU monsters' route files |
| maps | every area at 2x with its 4U record; labels from the SIS exits (area 10 = glyphs '1' + '0'); whole map 4U m02d_ID, k 1.0, highlights area01..10 = 4U ui252 panes; chT / chS area maps are GU's byte copies of the English ones (mapui4u2gu.zh_copies, 24 files) |

- Material animations are converted. The 4U m02 arcs carry no effect schedulers (-col / -e0N are empty, no effect
  lists).
- Supply rockets (issue #47, stage4u2gu.py "Supply rocket"): 4U m02's whole-map records hold a per-area point (24-B
  records, s16 x / y / z at +0x12, as maps/heavens_mount wholemap_4u): areas 1..9 take it, areas 0 / 10 have (0, 0, 0)
  and take rocket_spot (build_sunken_hollow.py wholemap_points_4u; the build log lists the points).
- Textures / sky: every texture an area MRL names exists, every scheduler resource resolves, sky sets present.

## 5. Map visuals
- Area 6 sky: 4U m02a06d draws its sky (sky01, unlit) and distant cliffs inside the main model (meshes 22 / 27 /
  41..44, opaque XfB_W_0 / XfB_N_W_0, vertex alpha 0 everywhere). stage4u2gu hidden_4u drops only XfBA*
  (alpha-shader) materials with alpha 0 (inferred: the opaque 4U shaders do not use vertex alpha); ruled out: dropping
  every mesh with alpha 0 (a rule made for m05a03d's XfBAW mesh; it removed this sky). m02 is the only stage with
  opaque alpha-0 meshes, so m05 / m08 / m19 outputs are unchanged. Also brings back m02a03d-k01's flat mesh 1 (the
  rock base, 15 vertices).
- Camp exposure: 4U m02a00d-f is the only m02 filter with ColorCorrectFilter mType 3 (factor 0.6; the others 2,
  0.50..0.55). GU's stages use types 2 / 4 only (186 correctors scanned). A 4U type outside {2, 4} keeps the host's
  corrector (m13a00d type 2, 0.52; gu_corrector). 4U's type 3 is not traced.
- Camp "white veil" (also in the first-entry cutscene; GU's event arcs ev/stg* hold cameras / models only, no
  filter, so the cutscene runs the same -f): 4U's MhFilter is a screen gradient mTopPos 0 -> mBottomPos 256 (Btm alpha
  0); GU m13a00d's MhFilter object has no mTopPos / mBottomPos tracks (m13a01d's has them, so does m13a00d's
  MhFilter_top, same class 0x60a943fd), so 4U's pale Top colours (Near 0.89 / 0.91 / 0.78, alpha 0.35) were drawn
  without the gradient. mhfilter_gradient: 4U's MhFilter onto MhFilter_top (all same-name tracks), GU's MhFilter off;
  only area 0 needs it. Not verified: the default positions GU uses without the tracks. Also camp-only in 4U (kept):
  mLensFlare 1, the palest bloom colour (0.96 / 0.97 / 0.83), sun 1.5.
- Crystals at the area 2 -> 3 tunnel: a ray cast of the 4U model + sets shows gaps with no geometry behind them at
  the tunnel, seen through the blended crystal rock m02a02d-a06 (rock05, texture alpha 34..255, BSBlendAlpha +
  DSZTestWrite in 4U too, vertex alpha 0..255, mesh 0, 75 vertices) and blended floor / wall layers. 4U area 2 has no
  sky; 4U caps such holes with black shells elsewhere (m02a03d-sky00 black00, m02a08d black00, m02a09d kuro), GU
  always has a sky behind. Areas without a 4U sky dome (2, 3, 7, 8, 9, 10) get a closed black sphere (radius 60000,
  4U black00 material of m02a03d-sky00, both windings) placed by a clone of the area's first set uBaseModel
  (backdrop_model / add_backdrop). Deviation: 4U's clear colour not traced. The crystal rock itself stays translucent
  as in 4U; whether GU draws it lighter than 4U is not compared.
- Camp label on area 1's map: mu.camp_icon(), the 16 x 16 crop of 4U's cmn_icon_GSM, is opaque everywhere (alpha
  255 on all 256 pixels, 138 black), which drew a black box. build_sunken_hollow_ui.py camp_glyph: the black pixels
  connected to the crop's border get alpha 0, the tent keeps its black outline / eyes / door. Only area 1 has a camp
  exit. Heaven's Mount / Speartip / the Battlequarters use the same camp_icon unchanged (how 4U draws that pane is not
  traced).

## 6. Gathering
- Items: the IPL lists (low / high / g, picked by the quest's rank byte) carry GU IDs by English name (they first
  shipped 4U item IDs). 4U-only items -> the GU item of the same type, icon and colour, nearest rarity and price
  (build_sunken_hollow.py ITEM_SUBSTITUTES: Stam Nectar: Water / Stamina+ Nectar -> Heavy Jelly, Nectar: Water+ ->
  Water Ambrosia, Speed Nectar: Water+ -> Speed Jelly+, Glueglopper -> Blossom Cricket); Sulfur Crystal has none (GU's
  items of its icon and colour are account / special items) and is dropped, its share to the likeliest entry, as
  Gossamite Ore. 4U bug icon 13 -> GU 21. Carves are GU's per rank.
- Points: no host (Primal Forest) point is left (IPS + IPL are 4U's); coordinates untouched (no axis / origin
  change), fixed points 1:1 (per area 0,2,3,2,4,1,2,4,5,6,1). 4U's IPS also holds RANDOM GROUPS (section 2: per area
  2..4 groups of 2..3 positions, 28 B each; section 3: per group the types it may become, 6 B {chance %, item list, 2
  bytes, kind, icon}; per quest the point appears at one of the positions, inferred): their bug icons 13 -> 21, 14 ->
  22 (6 entries, areas 2 / 5 / 6; GU m12 has 21 / 22 at the same positions), every plant / ore position height-checked
  like the fixed points (raised: a3 group 1 +6, a4 group 3 +5 / +1, a8 group 0 +35). A point at "the wrong place" in a
  test can be a random group's other position (4U behaviour).
- Model: GU's per-stage gathering model stage\mNNd\mNNd-item differs per stage (m12's ore rock reaches y 170, m13's
  103; only m12 has group 20, spider web). m31d.arc ships GU m12's m12d-item under the host's m13d-item path
  (item_model: MOD / MRL at m13d-item, its 19 textures at their m12 paths). Its common groups match 4U's m02-item
  (static, 29 meshes, 18 textures, GU's group numbering: 1 / 2 kino, 3 / 4 ore, 5 / 6 tane, 7 / 8 kusa, 9 / 10 hati,
  11 hone00, 13..16 musi, 20 hone01) in origin and size (max box offset 14.8, asserted), so no height offset; m12 adds
  GU groups 12 / 21 (not in 4U's model).
- Heights: GU stage 12 (Volcanic Hollow) is practically the same map: its g00 shares 98.7..100 % of 4U m02's
  vertices in areas 0 / 1 / 3 / 4 / 5 / 7 / 10 (same numbers, same SIS exits), area 6 is a subset, 8 partly (72 / 83
  %), 2 and 9 rebuilt; GU m12's IPS keeps 16 of the 30 4U points at the same x / z AND height. Fixed points: all at 4U
  x / z / height, raised only where deeper than GU m12's deepest own point of its class (same model on the same
  geometry: ore uphill 67, ore icon 144, plants 104), the ground under the centre kept at least as high as at GU m12's
  most raised point (ore 36): a2 pt2 +48 (uphill 117 / centre 84 -> 69 / 36), a8 pt4 (y 1659) +14, a8 pt4 (y 4792)
  +13, a9 pt15 +10, a10 pt6 +2; all others unchanged (10 of them are GU m12's same point at the same height).
- Ruled out: raising points to the host's g00 or visible ground (GU m13's mining points sit 4..33 below the surface,
  median 8; kind 2 -17..+24, median +5) and to the highest ground on a ring (each left some points too deep or too
  high on the host's smaller model); moving points to GU m12's positions; 4U's own m02-item model (no groups 12 / 21:
  points asking for them showed no model).
- Open: area 8 gathering heights / a plant "in the water" (4U m02a08d has no water mesh; the 4U positions are kept).

## 7. Monster routes and behaviour
### GU monster area files (decoded on em003 / em009 / em021 / em032 / em070)
- area_select rows of three kinds: Status 0 = next areas, Status 2 = arrived from BackArea (next areas without it),
  Status 4 = weakened (rows only in some areas); area_link = hop tables; area_eat = per-map hunger thresholds (no
  areas); map_info = 86-B block per map: u16 word 0 = the areas the monster uses, word 1 = eat, word 2 = sleep, word 3
  = prey areas, then a u16 triple per AREA NUMBER (stay timers).
- Stay timers: GU's per-map record this+0x7624 (map_info block at +8): 0xc8808 reads the u16 triple at record +16 + 6
  * AREA (current area this+0x1054); each non-zero value * a float constant -> this+0x740c / 0x7410 / 0x7408, a zero
  keeps the default 432000.0 (0xc87b0). GU fills a triple for every used area of a map (zero for unused areas). A
  template block's triples cover only its own map's areas: a monster then never leaves an area without a triple
  (seen in game: Khezu, Gendrome, Tetsucabra stuck exactly there).
- Word semantics: word 1 (+10) = feeding areas (hunger move 0xb8034 picks a next area among them, the current one
  excluded); word 2 (+12) = sleep areas (0xc8890: a weakened monster in one keeps its timers; 0x8a8a8: sleep branch);
  word 3 (+14) = prey areas (0xb8140, only when non-zero).
- GU reads two more things from the HOST map (resident.arc enemy\area_link\enemy, enemy+0x762c): mCeilingArea (+6;
  map 13 = areas 5 / 10, the Primal Forest's) and a hop table (0xb317c: "no direct exit" -> the area_act_tbl sub move
  type: Deviljho / Nerscylla types 2 vs 3). area_act_tbl = resident.arc enemy\area_act_tbl\enemy, 44-B entries by
  registry index 0x1597ea4, Group +36 (Khezu 0, Gendrome 3, Tetsucabra 2, Congalala 13, Nerscylla 16).

### 4U's per-monster area data (tools/routes4u.py)
- 4U keeps it per monster and stage: emd (em_data.arc) word 14 = hop table (areas it enters), 15 = stay areas, 16 =
  no-take-off areas (Khezu 2 / 3, Gypceros 3 on stage 2), 17 = stay timers (frames; GU's map_info triples are these /
  60, inferred); EMC `2a CASE 2 > 07 CASE area` = its routing (`03 01 Z`, by the area it came from `22`, weights
  `4a`); sleep / eating areas = code constants of its class (vtable slot 66 -> 0x93e0ac weakened move = sleep;
  0x942358 hunger move = eating, inferred). 4U data class per monster: package.toml [monsters_4u] (4U enemy index by
  name: Khezu 36, Gendrome 13, Tetsucabra 21 ...; classes by DTI name, Gendrome's drome class uEm016 and Tetsucabra's
  unnamed one inferred). 4U stage id of m02 = 2 (inferred). Ruled out: "4U keeps no per-monster area data" and the
  guide-based sleep / eat defaults built on it.
- Stage-2 values: Rathian areas 1 2 4 5 7 8 9, sleep 7, eat 4; Khezu 1 2 3 6 7 8 9, sleep 3, eat 7; Gypceros 1..8,
  sleep 7, eat 8; Gendrome 1 2 3 4 9, sleep 9, eat 4 (inferred); Congalala 1 2 4 6 8, sleep 2, eat 2 / 4 / 8 (its
  targets depend on area and origin); Rajang 2 4 7 8 9, sleep 9, eat 8; Tigrex 1 4 7 8 9, sleep 9, eat 4; Deviljho /
  Savage 1 2 3 8 9, sleep 9, eat 8; Kecha Wacha 1 4 6 7, sleep 6, eat 4; Tetsucabra 1 2 3 8 9, sleep 9, eat 8
  (inferred); Nerscylla 4 5 6, sleep 5, eat 4; Seltas 2 4 5 6 7 8, sleep 7, eat 4.
- package.toml [routes] holds the 13 monsters (em001 Rathian, em003 Khezu, em009 Gypceros, em015 Gendrome, em021
  Congalala, em023 Rajang, em032 Tigrex, em043_00 / _05 Deviljho / Savage, em065 Kecha Wacha, em066 Tetsucabra, em070
  Nerscylla, em076_00 Seltas), 5 files each. A monster without host-map records (Khezu: maps 3 / 7 / 14 only;
  Tetsucabra) gets them cloned from its first map.

### Routes built (build_sunken_hollow.py monster_plan / select_rows / area_link_rows / map_info_file)
- Per monster: its 4U areas, its 4U routing as area_select (Status 0 = 4U's "came from nowhere" / default, Status 2
  per origin, Status 4 toward its sleep area), hop counts over its graph, map_info = its areas / eat / sleep / 4U
  timers (word 3 = 0). Every area of the map has rows and timers (a monster GU puts outside its areas walks back).
- 0.4.7 (2026-12-06): Next = 4U's destination itself (tools/routes4u.py select_4u), not the first area on the way:
  GU walks there hop by hop like 4U (both pick a neighbour nearest the destination at every step: 4U 0x68eb34, GU
  0xb31a0, C) and keeps the move in the areas it passes (transfer 0xb5e74 keeps it while +0x73f9, the destination,
  is not the area entered, C). Status 2 only for an origin 4U has a case for; an area with no 4U neighbour and no
  4U case gets no row. Areas 4U only passes through (Khezu 1 / 6, Gypceros 2 / 4: no 4U stay timer) get no timer
  (0; asserted that 4U never routes to them). A weakened / hunger move that 4U ends at the first stay area on the
  way (op 03 kind 2) ends there in GU too (core section AR4S, hook area4u_keep). Congalala's and Rajang's hunger
  moves go straight to the eating area as in 4U (op 03 kind 6, core section AR4D, hook area4u_direct).
- Graph = the monster's 4U one-hop links as they are, one way where 4U's are (0.4.5, 2026-12-06; hop counts = 4U's
  emd word 14, asserted). 4U moves a monster between areas without an exit (Khezu 3 -> 9, Gypceros 1 -> 3, Tigrex
  1 / 4 -> 8, Rathian 4 -> 8, Rajang 7 -> 8), and GU does too by its move type (area_act_tbl, gu_move, C): walkers
  1 / 5 leave by any flags-4 point of their group and enter by a flags-0x10 one, fliers 0 / 6 take off where they
  stand; types 2 / 3 / 4 / 9 need an exit point for the next area and an entry point (check_points, asserted).
  Move types here: Rathian / Khezu / Gypceros / Tigrex 0 1 0 1, Congalala 5, Rajang 6, Kecha Wacha / Seltas 1,
  Deviljho / Savage / Nerscylla 2 2 3 3, Tetsucabra 3 4 3 4, Gendrome 2 2 2 2.
- Gendrome (type 2 2 2 2, group 3): its 4U 3 <-> 4 and 3 <-> 9 have no exit; GU's Volcanic Hollow (m12, this map's
  geometry) gives the drome group its own jump records (exit flags 0x4002, entry 0x8001, mask bit 3; as Capcom's
  Primal Forest 6 -> 5): 4 -> 3, 3 -> 9, 9 -> 3 and the entry 3 -> 4, all on 4U ground (DROME_M12, C). m12 has no
  drome exit 3 -> 4 (its walking exit masks group 3 out): the 3 -> 9 jump pair, where m12's drome entries from 4 and
  9 both land, serves as the exit to 4 too: 4U leaves area 3 for 4 and for 9 from the same own point (em013 own
  point 11, route step 0, C, tools/leave4u.py), and core 4.1.0 puts both moves on that point and on 4U's entry
  points (4: own point 7, 9: own point 0; AR4U, module/area4u.c), so only GU's jump action comes from m12. Area 9 (own way-point graph) gets a chain to the jump edge (-3200 237
  -300) at clearance 50 (three ~150 diagonal steps fail the 50 line test, pass at 10; G for its body). User
  2026-12-06: "Punkte wie Capcom". Until 0.4.4 every graph was made two-way and such links were walked over other
  areas, which the user ruled out (no invented detours); OPEN_LINKS (now empty) keeps such a monster's old plan until
  decided.
- [port_routes] own = true (0.4.5): a port whose 4U stage-2 data differ from its [routes] monster's gets copies of its
  own at alloc.route_path(port, kind), built from that monster's GU files with the port's 4U class (module/build.py
  map_routes hashes them). Apex Tigrex em032_03 (4U em121 = em011 but area 7's second stay timer 5400 / 3600, C);
  before, his fields 40..43 were his own files with the Primal Forest's map-13 records (C).
- Gypceros' area 4 is a 4U dead end (in from 5, no link out; 4U's routing never sends it there, asserted): since
  0.4.6 it has no way out there, as in 4U (no area_select record, area_link row "no way", GU's default stay timer;
  before, a spawn there led back as from an area outside its graph, an invented fallback, removed); no quest of the
  map starts a monster there (all 16 checked).
- Khezu / Red Khezu leaving area 8 (to 3 / 6 / 9; core 4.1.0, 2026-12-07, C): 4U walks to own point 1 when he
  stands on floor 4 (op 0x51), else to own point 2 when it is at most 4000 away in the ground plane (op 0x18
  `18 00 02`, case 40), else to own point 3; the AR4U entries carry both conditions (tools/leave4u.py COND_FLOOR /
  COND_NEAR, module/area4u.c), so these 12 hop-states are no longer GU's.
- No exit for a hop's point group (walk_areas, core 4.0.2 walk_exit): the monster takes off where it stands (the
  user's choice, 2026-12-06); where 4U walks to a point of its own first (its route's step 0: Tigrex / Apex Tigrex
  1 <-> 8 and 4 <-> 8, Rathian / Pink Rathian 4 <-> 8, Khezu / Red Khezu 3 -> 9, Gypceros / Purple Gypceros 1 -> 3, Rajang 7 <-> 8
  weakened; Rajang's normal 7 <-> 8 has no 4U walk and leaves where it stands, as in 4U), it walks there and takes off there
  (core 4.1.0 area4u_walks, 2026-12-07, C for the point). The earlier reading of 4U's op `06 n 00` as an in-area
  patrol only was wrong: it is also 4U's route exit (module/area4u.c).
- Hunters' graph (SIS exits made two-way): 1 [2 4 7 10], 2 [1 3 8 4], 3 [2 8], 4 [1 2 5 6], 5 [4 8], 6 [4 7 8], 7 [1 4
  6], 8 [3 5 6 9], 9 [8], 10 [1]. area_graph keeps every neighbour (points, way points, hops); only area_select rows
  take 4 next areas (pitfall: cutting the neighbour lists to 4 left 2 -> 8 and 7 -> 4 without entry points; 0xb3e4c
  then keeps the old coordinates).
- Core hooks (stage_alias.c, active only while the map's quest runs on its stage): stage_ceiling @0x8f3a4 =
  package.toml [stage] ceiling_areas [2, 3] (4U's no-take-off areas, asserted; GU sets its ceiling-area flag enemy
  +0xba44 bit 6, 0x8f3c0, from mCeilingArea), stage_direct @0xb317c = [stage] links (the SIS exits, asserted).
- Audit (all 48 quests of the quest set): every spawn inside its monster's 4U areas, every next area with exit and
  entry points for its group, Status-0 row and map_info triple in every area: 0 problems.

### Khezu's ceiling
- 4U: Khezu's climb check 0x7fce48 compares a height value with 1200, lowered to 600 for stage 2 area 2 (and stage 4
  area 5): 4U makes area 2's lower ceiling climbable for Khezu on purpose (inferred: the value read is a ceiling
  height; not traced further). The alias' ceiling_areas come from his no-take-off list (emd word 16).
- Ruled out: 4U 0xc0b4c8 (stage, area) and the enemy+0xca8 bits 30 / 31 it sets (read by Khezu 0x7fedf4 and
  Nerscylla 0x7a7a90; stage 2 areas 4 / 5 / 6 -> bit 31) as a ceiling table: they are the MEF ground condition bits
  (b0 30 / 31 of motion effects, the component's ground code 0x3934b8; notes/porting-guide.md "MEF byte 0 gates the
  post", monsters/black_gravios/module/em005_01_fx.c ground_bits).
- Open: how GU Khezu's ceiling / wall walking reads the flag or the collision (wall walking was seen in the port; the
  area it happened in is not known).

### Levels (floorLvData, relation)
- GU's level system (data of every GU stage): floorLvData lists per area the level floors; relation attribute 16
  appears only between a non-level and a level floor (22 of 22 direct pairs; dir 0 up / 1 down; dy 350..1700); floors
  with a collision group word-2 bit 8 are level floors in all 10 GU areas that have either.
- Built (build_sunken_hollow.py level_floors / relation_4u / floor_lv_data; stage4u2gu relation_table takes optional
  pairs, default unchanged): level floors = 4U floors with a w2-bit-8 group (4U marks its webs / canopy that way):
  area 4 -> 9 / 10, 5 -> 1, 6 -> 2 (floorLvData); attribute 16 between a level floor and a floor >= 350 below it under
  at least half of it: area 6 1 <-> 2 (GU's own m13a06 has the same 1 <-> 2 at dy 949), area 4 3 <-> 9, 2 <-> 10.
  The host ships relation files for areas 2 / 5 / 6 / 7 only (their bytes unchanged); relation files are added for
  areas 1, 3, 4, 8, 9 (GU's file-ID table 0x15a0ce0 holds relation\mNN\mNNaMM for areas
  0..12 of every stage; that the game then loads them is inferred). Not traced: 4U's own level logic (its monsters'
  web moves); whether a GU monster uses a 16 link depends on its own motions.

### Movement points (point_pos, way_point)
- GU moves a monster by point_pos exit / entry records (+ group masks) and walks the way_point graph (straight line
  without one). Hunters' SIS points as exits fail (area 2's exit to 3 was the hunters' tunnel mouth, 292 above the
  floor; seen in game: Deviljho ran into the wall).
- point_pos_m12: per transition of the 4U graph, GU m12's records when GU has both directions and all stand on 4U
  ground (floor distance on 4U's g00 within 60 of GU's on GU's), else 4U-built ones; GU's special points (sleep / eat /
  roar vocabulary, other area 0) where valid. GU points for 1-2, 1-4, 2-1, 2-3, 3-2, 3-8, 4-1, 4-5, 4-6, 5-4, 6-4, 6-7,
  7-6, 8-3; 4U-built for 1-7, 1-10, 2-4, 2-8, 4-2, 5-8, 6-8, 7-1, 7-4, 8-5, 8-6, 8-9, 9-8, 10-1 (GU's Volcanic Hollow
  monsters never use 1-7 / 1-10 / 2-4 / 5-8, and 2 / 8 / 9 differ). GU m12's monster graph: 1 [2 4], 2 [1 3 6 7 8],
  3 [2 4 8 9], 4 [1 3 5 6], 5 [4 8], 6 [2 4 7 8], 7 [2 6], 8 [2 3 6 9], 9 [3 8]; GU's own m12 routes exist only for
  Deviljho / Savage Deviljho (areas 1 2 3 8 9) and Tetsucabra (same areas) of the 13 monsters. point_pos / way_point
  are shared by all monsters, GU's masks pick per monster group. Open: GU's point_pos vocabulary (flags 0x8001 /
  0x400a / 0x4000 / 0x8000 / 0x1000 / 0x80 / 0x40 / 0x20 / 0x14 / 0x10 per area) likely holds eat / sleep / roar
  positions.
- Way points: tools/waypoint.py (class rAIWayPoint, type 0x5f36b659 = ~crc32 & 0x7fffffff; layout from GU's writer
  0xb56630; parse -> build byte-identical on all 192 GU files and the quadtree rule reproduced, `python
  tools/waypoint.py selftest`). One navigation graph per area: nodes (id, position), symmetric links with cost =
  distance / 100 (inferred), a depth-3 xz quadtree; no reference to point_pos or masks (no such field), so the
  follower walks it towards a record's edge.
- Navigation (build_sunken_hollow.py navigation, tools/stagenav.py): 4U g00 floors (floor id 0 left out: m02a08d's
  sheet at y 6000) on a 100 grid, clearance to w00 walls 30..500 above; far point = the reached node nearest the
  passage (clearance >= 150; fallbacks reported), edge ~1800 back along the path (clearance >= 250), GU's 4-record
  form, mask 0x3fffff; chains Dijkstra (clearance 200, lowered to 100 / 50 where GU's own nodes stand narrower) and
  string-pulled; areas with GU m12 way points (0, 1, 3..7, 10) keep them (+ chains to them), 2 / 8 / 9 / 10 get their
  own graph around a hub on the component holding the 4U hunter arrivals. Self-test on the built files: every
  way-point file passes the GU structure checks (ids, link values / costs, symmetry, depth, quadtree).
- Per transition (far / edge, path clearance): 1-7 (1700 3398 -4100) / (300 3384 -3700) 200 (passage is a climb up
  to y 5684: the far point is its foot); 1-10 / 200; 2-4 (1400 -97 1600) under the drop from area 4 / 200; 2-8 (2100
  -142 2300) / 200; 4-2 (-1900 1112 1200) rim of the drop to 2 / 200; 5-8 / 100 (edge = GU's node, clearance 148);
  6-8 / 50; 7-1 and 7-4: rims of the pits (exits at y -3100) / 200; 8-5 (8100 4295 -2000), 8700 from the 4U exit on a
  climb-only floor; 8-6, 8-9 / 200; 9-8: 4U's exit lies 6700 past the floor's end (hunters arrive from 8 above): far
  at (0 121 -3600) / 200; 10-1 / 200 (narrow mouth: far 2000 short of it); 8 -> 2 far (-3200 2934 -3400) clearance
  100, 4 -> 7 far (-1100 1075 -2500) clearance 200. 8-3 keeps GU's points (edge on a climb-only floor, no chain).
  Not verified: whether GU's follower climbs between floors to reach an edge (relation tables); large monsters at the
  50..150 clearances.

## 8. Sound
- Area streams str_m02 (9 + rain) ported (STQR, section 4); per-area SE (waves, bank, request, emitters: wind / water
  / ambience of each area) ported by snd_area (report a00..a10 "sound"); dropped: the stage reverb snd_M02d (REV) and
  the call records pointing at it (GU keeps the host's), snd_m02 (CFL, not decoded), the rain stream (4U sequence 20,
  no GU request).
- Quest-start jingle (GU request 0x32 = camp jingle) = 4U's bgm_map_02 (bgm_st_02 request 10) at m31d\wav\m31cmpd,
  -1.5 dB + the level delta (was GU's m13cmpd).
- Battle theme (0.4.3: the map's own theme for every monster without one, as 4U's stages; up to 0.4.2 GU's theme was
  kept): 4U's bgm_stage_02 (bgm_st_02 request 11, looping) as sequence 0x905 (allocations.toml [[map]] bgm_ids) of its
  own battle STQR sound\bgm\battle\bgm_m31 in m31d.arc, stream sound\bgm\battle\wav\bgm_stage_m31, Kushala's battle
  template, -2.5 dB (4U dB + the level delta). GU's selector 0x4e60d4 gives a monster without its own theme the
  stage's (0x4e63c4: stage 13 -> id 13); module/bgm.c map_theme runs it and swaps that answer for 0x905 while the
  alias runs, bgm_stqr_c serves 0x905 from the map's STQR. Log: "port: sunken_hollow bgm theme d -> 905", "port:
  sunken_hollow bgm stqr lookup id 905". Diagnostic logs while a stage alias quest runs: "stage <name> bgm select
  entry em .." (30) and "stage <name> bgm play .. id .." (80).
- Khezu: GU's sSoundControl has a Khezu-only case (0x4e4880, em-type switch 0x4e4d44) that clears its battle state
  unless the map is 9 / 10 / 15 (mask 0x8600, the arena-type maps) -> no discovery jingle, no battle music on any field
  map, GU's own design. 4U's battle-music selector 0x30e16c gives Khezu (em 36) the stage battle theme like Congalala
  / Kecha / Tetsucabra / Nerscylla / Gypceros / Rathian (Tigrex / Rajang / Deviljho: own themes, Gendrome / Seltas:
  bgm_bat 23). Hook stage_khezu_sound (MID_EXIT 0x4e4eb4, [stage] battle_sound_khezu) takes the default case on the
  alias.

## 9. Board name
- 4U's "S. Hollow" (mapName[2], all languages; Chinese 地底洞窟, 4G's kanji, as 天空山). A map's board name normally
  comes from a monster's [monster.append] stage_name (Stygian's for Heaven's Mount); no monster names Sunken Hollow
  yet, so the map has a data file of its own: allocations.toml [[map]] append = {stage_name = 1} (tools/alloc.py
  map_data), maps/sunken_hollow/gen/sunken_hollow.bin (TXTA questMessage 121 = 120 + alloc.stage_name_offset; em_id
  0), shipped in the core zip with the monsters' (tools/release.py), loaded in data slot PORT_N + k (port.h
  PORT_DATA_N, port_data_names; gear.c appends its TXTA after the monsters'). When a monster of the map names it
  later, the [map.append] goes (tools/alloc.py refuses both). module/stage_alias.c stage_name_swap answers for the
  map's quests.

## 10. Harvest Tours (the package's quests)
- GU's Primal Forest has three tours (GU questData +0x10 = 3 and +0x1F = 7 on stage 13): q722 Village 7*, q10402 Hub
  4*, q11118 Hub G1*; 4U has a Sunken Hollow tour on each, built by tour4u on those templates (stars: GU's own
  precedent on the host):
  - 744 = 4U m704 (Seltas at minute 1, 100 %; subquest "Hunt a Seltas"; Deviljho twice at weight 0, left out);
  - 10445 = 4U m10403 (50 %: Deviljho 55, Savage Deviljho 5, Gendrome 40, from minute 3 at 0 %);
  - 11137 = 4U m10808 (Gypceros at minute 1; subquest "Hunt a Gypceros"; Rajang at weight 0 left out).
  All 50 minutes. 4U's Low Rank tours m312 (Village 3*) and m10102 (Hub 1*) have no GU tour on the host and are left
  out; GU's own village 3* tours (q301, q302) have no intruder slot, so tour4u could not take one as m312's template.
- The tours lead their star boards as GU's own tours do (module/quest.c tour_board_c).
- Texts in GU's 7 languages; chT / chS = the Heaven's Mount tour translations with the map's name (the same English
  template, checked by its hash), GU's own Chinese monster names for the small monsters and subquests (GU
  monsterName_chT / _chS).
- Quest list position: [[map]] append_after = blue_yian_kut_ku, so the tours follow the last entry's quests and no
  saved list index moves (after an earlier entry they would move the quests of entries shipped since, e.g. G-rank
  Crimson Fatalis after the Desert Seltas Queen).
- Checked at 0.4.0: tools/alloc.py OK; module builds; ci_compile; translate check 0 missing / stale, 0 unseen glyphs;
  every patch place of the core it was built on is in the build, plus its own hooks; icon atlases identical.

## 11. Quest set with GU monsters (built in the earlier test builds, not in the package)
Where these quests go is the maintainer's decision (issue #14); quest 841 of the list is Heaven's Mount's Village 8*
tour now. The 0.3.1 work lives on branch wip/sunken-hollow-seltas (based on the Desert Seltas work).

### Scope
- Every 4U Sunken Hollow quest GU can hold: 4U has 61 Sunken Hollow quests (quest00 / quest01, +0xC4 = 2). Left out,
  a monster GU lacks: Great Jaggi (210, 211, 304), Emerald Congalala (702, 10409, 10418), Purple Gypceros (708,
  10812), Desert Seltas (10812), Pink Rathian (10501, 10512), Red Khezu (10511, 10512, 10823), Berserk Tetsucabra
  (10803). 48 quests. Only quests 4U has on Sunken Hollow (no quests moved from other stages, no GU event quests:
  earlier picks m10517 Rathian, m10702 Deviljho, m10706 Rajang and GU q1011025 Savage Deviljho were dropped; their
  [routes] entries stay).
- A monster only at the board / stars GU has it, HP and attack from MHGU. Where GU has these monsters (questData IDs <
  90000, every boss record):
  | monster | village | hub | G |
  |---|---|---|---|
  | Khezu | 3, 4, 5, 8, 9, 10 | 2, 5, 6, 7 | 2, 3, 4 |
  | Gendrome | 2..7, 9, 10 | 1..5 | 1, 2, 3 |
  | Gypceros | 3, 5..10 | 1, 2, 4..7 | 1, 2, 3 |
  | Congalala | 7, 8, 10 | 5 | 2, 3, 4 |
  | Kecha Wacha | 7..10 | 4..7 | 1, 2, 3 |
  | Tetsucabra | 3, 4, 5, 7..10 | 1, 2, 4, 5, 6 | 1, 2, 3 |
  | Nerscylla | 8, 9, 10 | 5 | 2, 3, 4 |
  | Tigrex | 6, 9, 10 | 3, 6, 7 | 4 |
- 4U ranks from the data (rewards with "+" materials, HP rows): caravan 1..6 Low Rank, 7..10 High; hub 1..3 Low, 4..7
  High, hub G1..G3 G. GU has no Low Rank Nerscylla, Kecha Wacha, Congalala (no LR quests, no LR materials): those 4U
  Low Rank quests are raised to High Rank.

### Quest list
Base list (IDs before the moves below):
| GU | 4U | board / stars | target |
|---|---|---|---|
| 344 / 345 | m00303 / m00306 | village 3 | Tetsucabra / Gypceros |
| 346 | m00309 | village 3 | capture Gendrome (tpl q306) |
| 642 | m00609 | village 6 (LR, 4U ★6) | Gendrome + Khezu |
| 737 / 739 | m00408 / m00610 (raised) | village 7 | Congalala + Gendrome / Nerscylla + Gypceros |
| 740 / 741 | m00305 / m00401 (raised) | village 7 | Kecha Wacha / Nerscylla |
| 738 / 742 | m00612 / m00711 | village 7 | Tetsucabra / 2 Tetsucabra |
| 1057 | m01023 | village 10 | Gypceros |
| 10129 / 10130 | m10113 / m10114 | hub 1 | Tetsucabra / capture Gypceros |
| 10233 / 10234 | m10209 / m10217 | hub 2 | Gendrome / 2 Khezu |
| 10437 / 10438 / 10439 / 10440 | m10115 / m10201 / m10216 / m10320 (raised) | hub 4 | capture Kecha Wacha / Nerscylla / Gypceros + Nerscylla / Nerscylla + Kecha Wacha |
| 10435 / 10436 / 10441 | m10411 / m10412 / m10410 | hub 4 | Tetsucabra / capture Kecha Wacha / Gendrome + Tetsucabra |
| 10442 / 10443 / 10444 | m10420 / m10421 / m10423 | hub 4 | 2 Tetsucabra / 2 Gypceros / 2 Nerscylla |
| 11134 / 11135 / 11136 | m10835 / m10837 / m10813 | hub G1 | 2 Khezu / Nerscylla + Tetsucabra / 2 Tetsucabra |
| 11251 / 11368 | m10918 / m11018 | hub G2 / G3 | Tigrex |

- Moved to the stars GU has the monster at (the quest ID's digits pick the board tab, so new IDs; the old ones never
  shipped): m10835 Hunt-a-thon: Khezu G1 -> G2 11252; m00609 village 6 -> 5 (524); m00610 village 7 -> 8 (841); m00401
  village 7 -> 8 (842); m10201 / m10216 / m10320 / m10423 hub 4 -> 5 (10548..10551); m10837 G1 -> G2 11253; m10918
  G2 -> G4 11453; m11018 G3 -> G4 11497. Later renumbered as other ports took IDs: m01023 1057 -> 1065, m10918 11453
  -> 11498 (free runs 1056..1099 / 11497..11499 checked, no GU file).
- Added (18): Harvest Tours 312 / 704 / 10102 / 10403 / 10808 (4U: one per board and rank, as GU's: village Low /
  High, hub Low / High / G), small-monster quests 307 / 10107 / 10108 / 10109 / 10405 / 10406, deliveries 311 / 313 /
  10104 / 10204 / 10417, Seltas 623 (village 6 Low Rank -> village 7 High: GU's only village 6 Seltas, q628, is High
  Rank) / 10414. IDs 347..350, 743 / 744, 10131..10135, 10235, 10445..10449, 11137.
- The Harvest Tours lead their boards: the star boards are filled by 0x3bb318 in quest list order (no sort), so
  appended quests come after GU's. allocations.toml board_first (349, 744, 10131, 10445, 11137) ->
  port_stages[].board_first; module/quest.c board_first_c hooks the boards' common store 0x3bb914 and puts those IDs
  at position 0. The board arrays hold quest IDs (the duplicate scan compares IDs), so no list index moves.

### Build rules (build_sunken_hollow_quest.py build_4u)
- Template: tpl_auto takes a GU template of the same board and rank band (category byte 0x10: 0 hunt, 2 capture).
  Rank byte +0x13 from the rank (rank_class: village Low 0, hub Low 1, High 3, G 5); rows and intruders only from GU
  quests of the same rank.
- Rows (gu_rows_at): this monster's records at that board / star and kind (one boss or several), else the star's
  usual rows of that kind (GU's rows are per-star tables: village 10 single hunts 37/66/19), else this monster's rows of
  the other kind. Size from 4U. Money 4U, academy 10 % (village / hub HR) or 8 % (G). One board icon per boss (the icon
  of a GU quest naming it first). 4U frenzy spawn bytes dropped (deviation).
- Supply: Low Rank: 4U box at start. High Rank (4U Low Rank raised): only the Maps at start, the rest delivery group 1
  (q11107's form), restock group 4. Capture fail on a slain target is GU's own (0x3a7940). Multi-target: 0x1D = 1,
  every objective needed; m00609 is a 4U "hunt all large monsters" quest (+0xA0 = 8): both bosses are GU objectives.
- Rewards to each quest's rank form (TIERS / tier_fn; raised quests reward GU's High Rank form, HR_NAMES / "X+"). Left
  as 4U has them (no GU form of that rank): Antidote Herb (HR), Aquaglow Jewel (10437), Rare Scarab (G 11252), Spider
  Web, Unknown Skull. Left out (no GU item): Speed Nectar: Ice / Ice+, Stam Nectar: Water, Nectar: Water+, Strong Armor
  Sphere, Torch / Flaming / Thunder / Freeze S (their chance to the row's most likely item).
- Subquests without a GU form (10204's 4U Sulfur Crystal delivery) are left out with the "None" text of m00312.
  Nerscylla "hide" subquests (4U m10216 / m10423) have no GU form: GU's spike subquest with GU q11209's text.
- Intruders (4U header +0x30: u32 chance %, then a +0x28-style spawn record; chance 0 = none, m00313): GU's intruder is
  boss slot 2 with its setEmMain, +0xCC..+0xD3 = 64 00 64 00 00 00 64 00, board icon 106 (q329, q10413, q722). Built
  into every quest that has one, where GU has that monster at the board / star / rank (Seltas: no hub Low Rank -> left
  out of 10107; Kecha Wacha: no hub 2 -> 10204). Deviation: 4U's chance (30 / 50 / 55 %) is not written.
- Tours: objective type 7 count 1, category 3, icon 116; 4U supply kind 4 (the Paw Pass Tickets, one per hunter) goes
  into the box at the start as GU's (q301 / q10101); 4U's tours have no reward row B (pointer 0) -> GU's empty row.
- Hunt-a-thon: Khezu (m10835): 4U has one Khezu spawn record with count 99 (1 in ordinary quests), objective record =
  deliver 1 Paw Pass Ticket, text "Hunt 2 Khezu before time expires or deliver a Paw P.Tkt". GU: hunt 2 Khezu on the
  template's two records. Deviation: the ticket alternative is left out (a GU "A or B" objective is not traced). It
  is the only 4U quest read with a kind-2 supply table (24 slots, kind 1 empty, same address): taken as GU's first
  delivery group (not verified, supp_kind2).
- Objectives / bosses / intruder of every quest checked against its 4U quest (e.g. 11453 = 4U m10918: "Hunt a
  Tigrex", Khezu its intruder (4U +0x30: 50 %, area 3); built objective 01 20 00 01 00, Khezu in boss slot 2, icons
  Tigrex + 106).
- Safety (scans): no quest ID in GU's quest_group, no GU loose questData, none of another package; no resource path of
  the quest arcs with other content than in GU's 1854 quest arcs or the other packages'.

### Spawn rounds and small monsters
- GU setEmMain +8 = mRoundNo (cSetEmMainXML field names mRoundNo / mAngle / mPosX..Z; GU's two-boss quests set round 1
  on the second, 44 of them, e.g. q10208, q625). 4U: record byte +0xC = 1 only on the second record of 38 type-3
  two-boss quests (all 4U quests); hunt-all (type 8) quests put later waves in spawn list 1. Round = rank of (list,
  +0xC) (inferred: 4U's reader not traced; matches observed 4U play, where 10234's second Khezu comes later).
  Hunt-a-thons (one record, count 99): rounds 0, 1 (inferred). Round 1: m10217 / m10420 / m10423 / m10813 (second of
  two), m10414 (second Seltas), m00609 (Khezu after Gendrome), the three Hunt-a-thons. Both at once as in 4U (+0xC 0,
  one list): m00408, m00610, m10837, m10216, m10320, m10410 (spawn_rounds_4u).
- Small monsters (esl_4u, replaces Stygian's sq.esl_gu for this package only; that shared writer is unchanged): GU
  record = 4U record field by field (inferred from value sets, see esl_4u), block k = area k + 1 with empty blocks 0
  (all 23051 GU records; 257 GU lists have gaps): 4U's count (255 -> 99), link, a, b. Pitfall of the old writer: the
  AREA NUMBER in the count byte, a / b fixed 1 / 0, gaps closed (every later area shifted down). Species: every 4U
  species of the 48 quests has its GU form (4U "rock", em 84, m00313, is no monster). Deviation: 4U's second / third
  small-monster set (10 quests: m00303 m00306 m00309 m00401 m01023 m00307 m00313 m10204 m10406 m10417) is not ported;
  GU's slots 2 / 3 belong to quests with a +0xA8 switch condition (q218 / q222 / q233 ...), 4U's switch condition is not
  traced.

### Unlock gates (tools/quest_gates.py, QGAT, module/quest.c)
- Rule: a quest with a monster GU has appears only once GU's own first meeting with it is done, so GU's intro
  cutscene is never taken away. The 5 quests without a large monster (347 350 10133 10134 10235) never wait. Hub
  quests get no record and open with their hub star, as GU's own (GU's hub never shows the village intro; there is a
  GU hub quest with each of their monsters on the same star, asserted by gates_sunken_hollow.py, except Khezu on G4:
  GU 11479 has its own flag 1392; GU offers Khezu from hub 2 on). 13 of 48 quests wait, all village: demos 4 / 6 / 9
  / 38 (Tigrex has no village quest here), registry indexes 53 / 61 / 121 / 126 (Deviljho only intrudes in hub
  quests).
- QGAT {u32 quest, u32 n, 8 x {u32 kind, u32 value}}: kind 1 = demo k seen, kind 2 = registry index slain or captured
  (sUserInfo +0x72c hunts[] / +0x112 captures[]: Congalala 121, Kecha Wacha 53, Nerscylla 126, Seltas 61, Deviljho 34);
  an unknown kind never holds (an older data file with quest IDs in the kind field keeps its quests hidden). The
  Harvest Tours are open at once although each has an intruder (main objective 7, asserted = board_first). module/quest.c
  gu_demo_seen / gu_hunted; log "stage sunken_hollow quest N waits: GU intro cutscene K not seen yet", "... GU monster
  (registry index R) not slain or captured yet", "... open". tools/test_quest.py: 8 tests.
- Ruled out: gating on "GU quest cleared" (GU's cleared map [0x1897f78]+0x42c at the quest's list index of
  [[0x188ad90]+0xb4], as 0x523da4; a gate the list does not hold counts as not cleared): GU plays a monster's cutscene
  to a hunter alone who has not seen it yet, however often its quest was cleared before in multiplayer, so the
  cutscene-seen bit is the right test.
- GU's intro cutscenes: table 0x15a06fc, 107 x 12 B {u8 kind, u8 event, u8, u8 area, u8, u8 at load, u16, u32 quest}.
  Kind 1 = boss demo, ev\%03d.arc (path builder 0x15339c category 68 kind 0, loader 0x14fd80). Every kind-1 entry k
  plays only in its own quest (loops 0x14c7b8 / 0x14cad8 compare the running quest [[0x188ad90]+0xe0], set from the
  questData, with the entry's quest, then the area (0x14c7ec)), when [[0x18843f0]+0x63e] is 0 (0x227ba8; probably the
  "alone" test) and bit k of the demo manager's +0x64.. is clear. 0x14e4b8 sets bit k after it played (when 0x3ae3b4
  answers 1). Saved by 0x14c5c8 (save writer 0x3e75f8), loaded by 0x14c628 (0x6aa2ac: +0x64 / +0x68 / +0x6c from the
  save block +0x1c.., +0x74 from +0x28; +0x70 is not loaded there, so k < 96). The manager [0x18570d0] is made at boot
  with the other singletons (0x3d8b10 -> 0x14c370; 124 B; destructors 0x14c484 / 0x14c4dc clear the pointer). The
  monster = the event scheduler's MonsterUnitConductor with mZakoFlg 0 (mGenus / mSpecies). Events 082 / 083 (in 713 /
  906) are Valstrax's.
- Every reader of the table that looks at kind-1 entries matches them by the running quest's ID (0x14c7b8, 0x14cad8,
  0x14cd64, 0x14cecc, 0x14fb50, 0x14fbec, 0x14fcbc; 0x14e534 clears bits by kind + quest), and [[0x188ad90]+0xe0] is
  the quest's own ID (questData +0xC for every GU quest). So a hub quest never plays a village quest's demo. The table
  names a village quest for each of this map's demo monsters (Khezu 4 / 323, Gypceros 6 / 339, Gendrome 9 / 212,
  Tigrex 20 / 605, Tetsucabra 38 / 303); hub or permit quests only for others (10335, 11319, 11432 at load; the 40x01
  deviant hunts).
- Gate quests per monster (first target quest; without a demo: the first GU quest with the monster as the target,
  type 0 / 2, lowest stars, then ID, the village one or the hub one; every boss record counts, the intruder too):
  | GU monster | gate |
  |---|---|
  | Khezu | 323 The Shadow in the Mountains (village ★3, demo event 4) |
  | Gypceros | 339 Robbed Blind (village ★3, event 6) |
  | Gendrome | 212 Gendrome Roadblock (village ★2, event 9) |
  | Tetsucabra | 303 Tusked Tantrum (village ★3, event 38) |
  | Tigrex | 605 Tigrex by the Tail (village ★6, event 20) |
  | Congalala | 713 Research Team's First Rodeo or 10543 Pink Stink (no demo of its own) |
  | Kecha Wacha | 707 Enough Monkeying Around or 10408 Swing into Action (no demo) |
  | Nerscylla | 806 Primal Forest Arachnids or 10546 Web Sighting (no demo) |
  | Seltas | 703 Bug Appétit Encore or 10413 Bug Appétit (no demo) |
  | Deviljho | 1007 Deviljho Food Cake or 10610 Bedevil a Deviljho (no demo) |
  Deviljho intrudes in the hub ★4 quests 10435, 10436, 10445 and 10449 (kept, as in 4U). Report:
  dump/converted/sunken_hollow/gates.json.
- How GU unlocks its own quests: the board asks 0x3b2174 -> 0x3d7e90, which runs the common script
  `script\check_quest_unlocked` (rCommonScript, type 0x5f6a387f, in loc/arc/village/common.arc, also result.arc /
  title.arc). Format {f32 1.0, u32 n, n x {u32 index, u8 op, char a[] NUL, char b[] NUL}}; a rule = op 23, op 0e
  `[WORK0]` == quest (a run of IDs), 27, 26, conditions, a1 `[WORK1]` 1, 03. 1302 quest IDs have one. Conditions: op 41
  N (a progress flag; inferred from the pattern: hub ★1 101, ★2 105, ★3 109, ★4 113, ★5 117, ★6 121, village flags such
  as 12 / 14 / 20 / 34 / 204), op 76 N (quest N cleared: e.g. 20002 after 323), `[HR]` compares, work variables. No
  condition reads a demo bit. GU's first hub quests of this map's demo monsters open with their hub star only (Khezu
  10215 ★2: flag 105; Gypceros 10108 / Gendrome 10111 / Tetsucabra 10107 ★1: 101; Tigrex 10303 ★3: 109), all before
  their village demos; in the village the demo quest is the monster's first target quest.

### Hub loader cap
- The loader step 0x3b7de8 stops quietly at 864 loaded questData. module/build.py QUEST_LOAD_CAP 1024 (six
  immediates: allocation 0x3b7d58 / clear 0x3b7d64, loader 0x3b7e70 / 0x3b7f84, release loops 0x3b6300 / 0x3b65f0). No
  other 864-based size found in main. (814 GU + the ported hub quests; see also the core capacity notes.)

## 12. Open items
- Berserk Tetsucabra 0.2.0 (monsters/berserk_tetsucabra, its notes/plan.md, not in main): needs new IDs, as G-rank
  Crimson Fatalis and Black Diablos took its old ones (registry 150, items 3063..3066, name_entry 223, ui_icon 210,
  notes_entry 134; check every one with tools/alloc.py), its quests 11141 (hub G1 on this map, a Tetsucabra intrudes)
  and 11254 (hub G2, GU's Volcanic Hollow), its core hooks (module/build.py berserk_*, b0gate em066_01_b0port, the
  shared hooks in seltas_shots.c / em068_01_fx.c / em067_01_moves.c), its Chinese texts (their keys clash with Black
  Diablos': HN_MonsterListMsg.232, itemData.6126..: renumber with its new IDs), its own port-request issue (README
  roadmap). It is the first monster with quests on two maps: the stage check in port_running_alias (section 2) is for
  it.
- The 45 other quests (section 11); the gate machinery is core now (tools/quest_gates.py, quest.c gate_open, per
  monster package: a map's QGAT would need the map's data file slot, port_data_names).
- Roadmap monsters with 4U quests on this map: Red Khezu, Purple Gypceros, Emerald Congalala, Pink Rathian.
- 4U's Low Rank tours m312 (Village 3*) / m10102 (Hub 1*): no GU tour on the host to template.
- tools/routes4u.py vs monsters/desert_seltas/tools/routes_seltas.py (now also Heaven's Mount's): both read the same
  4U data (emd words 14 / 15 / 17, EMC routing): one shared reader.
- Khezu's ceiling / wall walking in GU (section 7); the crystal translucency (section 5); area 8 gathering (section 6).
