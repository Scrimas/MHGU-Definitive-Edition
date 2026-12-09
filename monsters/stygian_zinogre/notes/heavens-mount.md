# Heaven's Mount (4U stage 5, m05) as a GU stage alias, for Stygian's three Heaven's Mount quests

Facts are read in code or data unless marked "inferred" (strong reading, not proven) or "guess".
Tools: tools/build_heavens_mount.py (stage arcs, map_com, streams), tools/build_heavens_mount_ui.py (maps); build
steps `stage`, `stageui`. Core: module/stage_alias.c (unchanged), allocations.toml `stage_alias = [24, 30]`,
package.toml [stage]. Precedent: monsters/dalamadur/notes/speartip-crag.md section 7 (same route, 2 areas).
Report: dump/converted/em049/heavens_mount_report.json. Previews: build_heavens_mount_ui.py --preview DIR.

## 1. Host choice: GU stage 24 (Ruined Pinnacle) -> folder m30
- 4U m05 has 9 areas (camp + 8; 4U area-count table 0xe087b4[5] = 9; arcs m05a00..a08). GU has no 9-area
  stage: area-count table 0x162bbe8 = 2, 12, 13, 10, 10, 12, 11, 11, 12, 2, 2, 11, 11, 11, 10, 2 x 7, 12, 11, 10, 2,
  3, 2. The 10-area stages are 3 (Arctic Ridge), 4 (Misty Peaks), 14 (Frozen Seaway: one of his quest stages,
  excluded) and 24 (Ruined Pinnacle). 4U area N = GU area N (N = 0..8): the 4U SIS ships unchanged; GU area 9 is
  left over (no 4U exit leads there: unreachable, inferred).
- Why 24 over 3 / 4:
  - gimmick flags u16[stage] @0x162bd60: 24 = 0x101 (fewest), 4 = 0x111, 3 = 0x511 (bit 0x400 only on 3); none sets
    0x88 (SIS kind-3 / kind-6 ballista spawns) or 0x04 / 0x20 / 0x40 (Fortress gimmicks);
  - no night variant (3 / 4 have 103 / 104 and kinds 57 / 59, not redirected);
  - Arctic Ridge is a cold map (hot / cold rule: a guess), Heaven's Mount is temperate;
  - quests: stage 24 hosts G4 singles (q11472 ...), the G4 two-hunt q11473 and q11488 (hunt all, with Zinogre: the
    stat base of his G4 multis); stage 4 has HR7 singles and the G4 q11404; no HR7 Hub quest is on 24;
  - stage switches in main (stscan.py / jtcase.py over every `ldrb [.., #0x48]` switch): 24 takes the
    common case everywhere except 0xdd1a10 (a per-stage list lookup, own table) and 0x5003b0 (returns 1 for stage 24,
    area 2, byte +0x4b == 5; stage 4 has the same with area 7 / +0x4b 3; caller 0x2ad964): both hosts have such sites,
    their meaning is not traced.
- Folder 30 (pools.stage_folder; 28 / 29 taken), `tools/alloc.py check` OK.

## 2. What was converted (per area / file kind)
| file | content |
|---|---|
| a00..a08.arc (from GU m24 aNN) | main model m24aNNd <- 4U m05aNNd; set schedulers -a00.. <- 4U sets: a00 {a01, a02, a03, sky}, a04 {a00, sky}, a08 {a00..a03, sky}, the others {a01, sky}; filter -f: GU's minus its props (uBaseModel sky_normal, Grass2, MhBillboard-kiri), 4U lights / fog / bloom / colour, Speartip's light rule (GU-only lights off, EM02 kept); area SE = 4U bank / request / waves / call (snd_area) |
| a09.arc | GU m24 a09.arc unchanged (17.6 MB copy, shipped so a request for it still finds a file) |
| m30d.arc (GU m24d) | GU kobjs a03 k01, a04 k01 / k02, a07 k01 / k02 dropped with their models; 4U m05a06d-k01..k04 -> m24a06d-k01..k04 (hit-breakable rocks: mAt* spheres, mId 1..4, mType 13 / 14 / 15 / 0, models); 4U m05a08d-k00 -> m24a08d-k01 (mId 8, 12 actions ids 3..14 with reactType 3..6, model -s00 + 3 ScrollCollisionSbc whose SBCs ship at their 4U paths); STQR bgm_m24d = 4U str_m05 (sequence = area: 0..3 own, 4 -> a03d, 5..7 own, 8 -> a01d; GU 9 / 10 -> a01d; 0x32 = 4U's quest-start jingle, section 4 Sound), 7 opus at sound\\bgm\\map\\m30d\\wav\\m30_aNNd; battle STQR (section 4 Sound) |
| map_com m30.arc (GU m24) | collision 5 kinds x 9 areas (4U; missing shells: a00, a04 both, a08 g00 -> main files); SIS verbatim; item pops 4U m05d (IPS verbatim; IPL low / high / g in GU item IDs since map 1.0.1: maps/heavens_mount/notes/README.md, Gathering); PEL m24_000 / _100 emptied; whole-map offsets 4U (W 60000); kod = 4U state table A {6, 1..4, bits 0..3}, vital 100 (a guess); relation a01..a08 regenerated from the 4U floors; point_pos a01..a08 from the 4U SIS (section 4), a00 / way_point = GU's empty forms; area_patrol emptied; camera XFS of areas 0 / 2 / 5 / 7 / 8 removed |
| mapUI m30d aNN_ui (5 languages) | 4U area pictures + exit labels (4U digit glyphs / camp icon); areas 0..3 at 2x with 4U records (maprec); 4..8 resampled to GU m24 records; GU exit highlights moved off-screen; a09 GU's |
| map_com m30_<lang> | 4U m05d_ID at 2x (k 1.0), highlights area01..08 = 4U ui255 panes, area09 off-screen; 58 / 64 SIS points on the art (every arrival; off: far section-0 points and one a06 exit at the art's edge) |

Shared tools touched (additive, other monsters' outputs byte-identical: Speartip 6 files + Battlequarters 6 files
rebuilt and compared): stage4u2gu read_mesh_4u (4U vertex format 0x82917009, 24 B = the 28-B
layout without colour, as tools/efl4u2gu EFX_4U; m05a02d -sky00 / -river), snd4u2gu bank_ent_gu (4U byte 2 = 0 on
m05a08d's bank, written 0 as before), sbc.parse / convert_4u (m05a01d-a-cam: two BVHs, no grid: AABBs rebuilt by the
game rule, 1 x 1 grid, first BVH kept, a guess).

## 3. Monster route data (Stygian's area files, build_em057_01_arc.py heavens_mount_plan)
- Since issue #8: area_link, area_select and the map_info block of map 24 come from 4U em049's own
  stage-5 data through monsters/desert_seltas/tools/routes_seltas.py: his areas 1 / 5 / 6 / 7 (emd word 15), hops
  1-5, 5-6, 6-7 and a one-way 7 -> 5 (word 14), stay timers (word 17), next areas by the area he came from
  (em048_cmd g0 s1, stage-5 case: 1 -> 5; 5 from 1 -> 6, from 6 -> 1; 6 from 5 -> 7, from 7 -> 5; 7 -> 5), sleep 7 /
  eat 6 (uEm048 slot 66 0x8589c8), no prey. area_eat stays Zinogre's map-24 record. Only these three files of
  em057_01.arc changed (cmp of the 813 entries).
- Ruled out: a guessed graph of every hunter exit with equal shares, with the Ruined Pinnacle's eating areas 1 / 7
  (prey mask 4) and stay timers. He could enter area 6 from area 2, where a straight walk to the north or east exit
  crosses the central rock (issue #8: stuck in area 6, inferred cause), and tired, he went to eat in areas 1 / 7
  (issue #8: stood at an entrance, inferred cause).
- Deviation: 4U's 7 -> 5 has no exit point on the alias (its exits are the SIS exits), so he goes 7 -> 6 -> 5.
- Open: the alias ships GU's empty way_point form, so GU's route follower walks straight to the exit edge (no detour
  around obstacles); from about 40 % of area 6's floor that line still crosses a wall (offline estimate). 4U em049
  also has per-area points (emd word 18: area 6 has 16 around the central rock) and patrol routes (word 7, 3-B
  node entries, areas 1 / 5 / 7); GU reads such points from area_patrol (field 44, record mIndex 127 for script targets,
  0xc5290), which this port does not build.

## 4. Deviations, decisions and findings
### Areas and points
- Deviation: GU area 9 exists (GU's files) with no 4U counterpart; unreachable (inferred).
- Monster entry / exit points: with GU's empty point_pos he entered area 7 at his area-6 coordinates (map icon outside
  the map, after one huge jump). point_pos of areas 1..8 are built from the 4U SIS (build_heavens_mount.py
  point_pos_4u). GU reads them for Zinogre's move type 2 (area_act_tbl entry 44 = [2, 2, 6, 5], group 0): exit 0xb3640
  = the current area's point with flags bit 1, area = next, the asked variant (0 = the edge the route follower 0x97130
  walks to, 2 = the far point of the exit script, 0x8f460); entry 0xb3e4c = the next area's point with flags bit 0,
  area = the one left, variant 0; none found = no write (the old position stays). Per 4U neighbour: far = the SIS exit
  centre toward it, edge = the SIS arrival from it (hunters' points: 4U keeps no monster points, inferred), angle = the
  arrival facing; + one flags-0x34 point per area (types 0 / 1 / 5 / 6 / 8). Record layout in the tool. Guess: the walk
  / jump between edge and far point is GU Zinogre's own motion (corrected 2026-12-08: 4U's area-6 -> 7 route is a plain
  walk over its route steps, no jump in any step script, C; core 4.2.0 walks it by AR4W, maps/dunes_night/notes
  section 8).
- Deviation: way_point stays GU's empty form (no 4U waypoints; since core 4.2.0 the walk follows 4U's route steps from AR4W);
  area_patrol emptied (no patrol walks).

### Partners on the alias
- 10776's Rathalos, Seltas Queen and Seltas load the frenzy package's em002_15 / em069_15 / em076_15 arcs, whose
  map-24 area files come from their 4U stage-5 data (tools/frenzy_arc.py HEAVENS_MOUNT, tools/routes_hm.py), with core
  rows of state FRENZY_ARC_ONLY (module/frenzy.c s_quests): no frenzy, as 4U m10607's spawns (state 0). Not verified
  in game.
- Deviation (not verified in game): 11428's Gore Magala (GU em071_00, ID 0x47) loads the frenzy package's em071_15.arc,
  GU's arc with only area_link, map_info and area_select changed (area_eat keeps GU's own map-24 record):
  tools/frenzy_arc.py AREA_ONLY, core row of state FRENZY_ARC_ONLY, no frenzy (his 4U em097 is class uEm028: factory
  0x690928 for ems 28 / 29 / 97). 4U stage 5: areas 1, 5, 6, 7, 8, sleeps in 8, eats in 1 (uEm028 slot 66 0x7bc4ac),
  hops 1-5, 5-6, 6-7 and the flights 1-8, 5-8 (word 14). The alias' area 8 has exits to 3 and 4 only, and GU's move
  always lands at the next area's entry point (0xb3e4c: none found = the old coordinates stay, inferred), so area 3 is a
  pass-through (design decision; tools/routes_hm.py pass_through, frenzy_arc PASS_THROUGH): 1 -> 3 -> 8, 5 -> 3 -> 8 and
  back. Area 3 joins his map-24 area mask (not eat / sleep); in area 3 his next area by the area he came from: from 1
  or 5 -> 8, from 8 -> 1 30 % / 5 70 % (his 4U area-8 shares, which 8's own rows now send over 3), no back area -> 1 / 5
  / 8 equally (a guess); area 5's rule for "came from 8" applies to "came from 3"; the weak (sleep) way 1 / 5 -> 3 -> 8.
  His real areas keep 4U's stay timers; area 3's are 1 / 1 / 1 s (a guess: the smallest map_info allows; GU reads them
  as seconds x 60 at the area arrival 0xc87a8 and a 0 keeps its 432000-frame default). To verify: that he crosses 3 to
  sleep in 8 and leaves 8 through 3, how long he lingers in 3.

### Camp exit
- Camp boulder: m05a00d has mesh groups 1 / 2 (model group table: 3 entries; the only m05 model with more than one) and
  w00 parts 1 / 2 at the same places. 4U's stage-5 area loader 0x656598 ends with `if area == 0: 0x6c2f34(stage, 0, 1,
  0)` on every camp load (no quest / story test): group 1 hidden, part 1 off, part 2 on (0x6c2f34 sets model group bit n
  and part n to `on`, part n + 1 to !on). Group 1 = the boulder on the path to the area-1 exit. Its 4 meshes are left out
  (build_heavens_mount.py HIDDEN_GROUPS, stage4u2gu convert_models drop_groups) and part 1 is dropped from the camp
  collision (HIDDEN_PARTS, sbc.drop_parts). Issue 7.
- Exit record (inferred): a flood fill over the collision reaches the exit zone (4400, 0, 1500) r 3000 (13 floor
  triangles inside, |dy| <= h/2). The exit record's +00 field is 1.0, the only nonzero one among 4U m05 / m08 / m19's 38
  exits; GU's 14 exits with 1.0 all sit on climbable walls (floor groups w0 0x7d / 0x5d, w2 0x10), so GU takes them while
  climbing. build_heavens_mount.py exits_walkable writes it 0 (walking exit).

### Geometry and materials
- Vine floor of area 2 (inferred): the vine prop m05a02d-tuta (in the -sky set) has an up-facing layer (mesh 1, vertex
  alpha 255) and a down-facing underside (mesh 2, 18 % of its vertices at alpha 0, in bands along the trails). GU's
  alpha-tested template cuts by texture x vertex alpha (77 of 78 GU alpha-tested stage meshes keep vertex alpha >= 128);
  4U shows the underside solid. Alpha-tested materials (stage4u2gu alpha_tested_4u) get vertex alpha 255 in every m05
  model (main models, props, kobjs): m05a00d's vine cards, a03's XfBAW_1__m00_4 / _61 are the other meshes affected. Not
  applied to Speartip (m08a00d has 6 such cards; its output left unchanged).
- Distant forest cards: m05a02d-sky00 meshes 2..4, the tree00 mist-forest cards (pale grey -> white texture, crown
  silhouettes; a ring of 6000..19000-unit quads ~40 km out). Their 4U material is in pass 0x82 (w7 top byte) = 4U's sky
  layer (only sky domes, distant views, distant forests use it; all unlit but this one). They are converted unlit like
  the rest of the sky layer (stage4u2gu build_mrl); converted lit (sun + stage shading) they showed as pale slabs. GU's
  sampler (SSAlbedoMap, wrap) and the texture conversion are fine. Ruled out as the slab cause: MhFilter (see below).
- Area 3: 4U mesh XfBAW_1__m00_52 (31 vertices, unlit rock00 over a 6700 x 2900 x 6300 span, vertex alpha 0 everywhere)
  is dropped (stage4u2gu hidden_4u; inferred: 4U draws nothing with alpha 0, GU's template ignores it and drew a flat
  fogged sheet). The only such mesh of 1836 in m05 / m08 / m19.

### Lighting and filters
- Weather: 4U -f01 of areas 1, 5..8 is the area's weather cycle (1000 frames, StageDataSet Weather-* keys: clear 0..100,
  change, storm 300..400 with the gradient filter on and colour corrector 3 = the flash at 200..300, back by 600). GU runs
  the same system (Ruined Pinnacle areas 1, 2, 5..8 carry Weather-* keys; 15 GU stages do), so the GU -f of those areas
  takes -f01 (build_heavens_mount.py port_weather: scheduler length, Weather-* keys, MhFilter state / position keys,
  all 4 colour correctors: GU's last element cloned). Guess: GU's area 2 keeps its own Weather-* keys (4U area 2 has no
  -f01) over 4U's static values.
- Lights (stage4u2gu STAGE_LIGHTS): GU skips a light unless its mGroup shares a bit with the model's mask and its Draw
  bit is set. 4U and GU both use s2 = group 4 and base01 / EM0x = group 1. The terrain takes both groups (inferred: lit
  on Speartip with s2 and AmbientLight off). s2 = 4U s2, off where 4U has none (areas 3, 5, 6). Ruled out: base01 -> s2
  as well (the sun counted twice, too bright everywhere).
- AmbientLight: GU's AmbientLight (mGroup 5, mMode 3, system DefaultCube_CM, no host-terrain data) is GU's ambient term
  and stays on (GU_ONLY_OFF); with it off, shadowed surfaces were pure black. mColor = 0.75 x the 4U base01 hemisphere
  average (DefaultCube_CM SH DC 1.91 / 2.00 / 2.09; unscaled use a guess). AMBIENT_SCALE 0.75 stands in for 4U's
  CameraLight (every 4U m05 area has a uCameraLight, mGroup 0xF001, 1.0, balance -0.8, which GU has no class for); a
  guess, calibrated on shadows that were too dark when facing away from the sun.
- Vertex colour: 4U vertex RGB reaches 0 far more often than GU's (stage4u2gu VCOL_FLOOR comment: < 16 on 7.7 % of m05
  / 13.6 % of m08 vertices vs 1.1..1.8 % in GU m18 / m26); e.g. m05a02d mesh 24 (iseki02) has vertex RGB 0 on every
  vertex, mesh 15 nearly so. Inferred: 4U's vertex colour darkens the direct light only and its hemisphere ambient comes
  on top, GU's FDiffuseVertexColor multiplies everything. Both alias builds set VCOL_FLOOR = 0.15 (v' = v + 0.15 (127 -
  v); a guess: calibrated on GU's own percentiles, not on 4U's shader). Meshes without vertex colour (0x82917009) get RGB
  127.
- MhFilter: 4U's MhFilter is a top-of-screen haze (bottom colour alpha 0, blend 0 on every m05 / m08 / m19 MhFilter =
  GU's MhFilter_top use of 0: inferred) whose strength follows the camera heading vs mSunPos (uMhFilter 0x697478, Front /
  Back); area 3 50 % facing the sun, 16 % away. 4U does the same (kept). GU's MhFilter (pale grey gradient, lens flare)
  is off only where 4U lacks one (areas 2 and 7; GU_ONLY_OFF). MhFilter takes every 4U MhFilter track, including
  mBreandState 0 (a GU value too); GU's 15 under 4U's alpha-0.5 cyan colours (areas 0, 2..4) gave cyan glare.
- Bloom mThrethold stays GU's (0.9 on every GU stage sampled; 4U's 0.5 was copied before).
- Fog curve: GU ColorFog mCurve = 8 x then 8 y knots; the host's ease-out (y 0.38 at x 0.18) fogged the middle distance
  far more than 4U's linear type 1. Areas 2 and 3 use y = x (area 7, also type 1, has no GU curve). Open: 4U fog type 2
  (exponential, mExponentDensity) in areas 0, 1, 4..6, 8 runs as GU's own type (1 / 4, mCurve) with 4U's start / end /
  density: GU's ColorFog object has no mExponentDensity track to carry it.
- Deviation: the -col / -e0N Effect schedulers (including a08's effect models qe000_001 / ef_m05a08) are not ported (GU
  lacks the Effect controller); 4U grass (Grass2 in -f01) absent.

### Board, maps, breakables
- Board name: his stage-24 quests show 4U's "H. Mount" (mapName[5], 5 languages) instead of "Ruined Pinnacle"
  (module/stage_alias.c stage_name hooks, tools/stage_name_em057_01.py, allocations.toml append.stage_name). The board's
  detail panel reads table 0x1634c00 (hook stage_name_board @0x613410; the first two hooks alone do not reach it).
  Deviation: the board's stage picture (words 0 / 1 of 0x1634c00 / 0x1634804) stays the Ruined Pinnacle's.
- Deviation: area maps 4..8 use GU's records (core limit, section 5): pictures resampled x0.75..1.23 of 2x; a06's label
  "7" falls outside the frame. GU exit highlight overlays hidden, no arrows; a02's second picture (map2) unused.
- Guess: kod vital 100 for the four rocks (4U keeps mLevel 1, no vital); what breaks them in GU = the same class's hit
  spheres (inferred). k01's 4U model Draw 0 is forced to 1 like every converted kobj (stage4u2gu rule).
- Guess: a08 k00 (mId 8): its 4U trigger is not traced; GU's quest-start command 0 finds no action 0 (ids 3..14), so it
  stays at frame 0 unless GU's KowareObj reacts to hits by reactType (not checked).
- Guess: collision group flags kept as converted (sbc.convert_4u); relation of a08 has floors 0 / 2 only (no floor 1, no
  direct pairs).
- GU-only kept: stage SE snd_m24d, pec_m24d, snd_fs_ase24, setItemData m24d, stage shells, the GU view / ambience code
  of stage 24 (section 1 sites).

### Sound
- Quest-start jingle (GU request 0x32 = camp jingle) = 4U's bgm_map_05 (bgm_st_05 request 10, 0.0 dB) at
  m30d\wav\m30cmpd, + the level delta (up to map 1.1.3: GU's m24cmpd, the Ruined Pinnacle's).
- Battle theme (map 1.2.0, Sunken Hollow's rule: the map's own theme for every monster without one, as 4U's stages; up
  to 1.1.3 GU gave such a monster the Ruined Pinnacle's theme, reported with Rathalos): 4U's bgm_stage_05 (bgm_st_05
  request 11, looping, 0.0 dB) as sequence 0x90a (allocations.toml [[map]] bgm_ids) of its own battle STQR
  sound\bgm\battle\bgm_m30 in m30d.arc, stream sound\bgm\battle\wav\bgm_stage_m30. GU's selector 0x4e60d4 answers
  0x7c for stage 24 (0x4e63c4: 22..24 -> stage + 100); module/bgm.c map_theme swaps it for 0x90a while the alias runs.
  Log: "port: heavens_mount bgm theme 7c -> 90a". Monsters with their own theme (Stygian Zinogre) are unchanged.

## 5. Core module: what it still needs (not changed here)
- maprec for more than 4 areas: module/port.h `map_k[4]`, `map_x[4]`, `map_y[4]`; module/stage_alias.c
  `static uint32_t s_maprec[4][MAPREC_SIZE / 4]`; module/build.py monsters_c pads to 4 and stage_alias() asserts
  `len(maprec) <= 4`. Raising all to 13 (GU's table holds 14 pointers per stage) would let areas 4..8 take 4U's
  records and 2x pictures like 0..3 (then build_heavens_mount_ui.py MAPREC_CORE = 9 and package.toml maprec gets 9
  rows).
- hold_kobj_areas is a u8 mask (areas 0..7; build.py asserts `< 8`, stage_alias.c returns for area >= 8): fine here
  (area 6), a limit for any alias with breakables in area 8+.

## 6. Verification checklist
- Log: `port: stygian_zinogre stage path kind 54/56/58/49/55 area N -> m30`, `area map record area 0..3 -> k ...`,
  `whole map record -> k 1000/1000`, `stage: quest-start command 0 held for area-6 KowareObj .. (mId 1..4)` x4.
- Visual: every area = 4U Heaven's Mount geometry, sky and lighting; area 6's four rocks standing and breakable;
  maps show the 4U pictures with labels; area changes follow 4U's exits; Stygian changes areas along the 4U graph.
