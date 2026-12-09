# Heaven's Mount (map package)

4U m05 as an alias of GU stage 24 (the Ruined Pinnacle), stage folder m30. Built by `maps/heavens_mount/build.py`
(`tools/build_heavens_mount.py`, then `tools/build_heavens_mount_ui.py`). Required by Stygian Zinogre.

Its study stays with the port that made it: `monsters/stygian_zinogre/notes/heavens-mount.md`.

## Gathering (1.0.1)

The gather points are 4U m05's, verbatim. Up to 1.0.0 their item lists (rItemPopList, Low / High / G) were 4U's
verbatim too, so GU read 4U item IDs as its own and every quest on the map gave the wrong items. Since 1.0.1
`tools/build_heavens_mount.py` (`gu_ipl`) rewrites each list with GU item IDs (`tools/items_heavens_mount.py`;
`python3 maps/heavens_mount/tools/items_heavens_mount.py show` prints the map):
- 4U items GU has under the same English name keep it;
- the earlier ports' substitutes: Yoldspar Ore -> Fucium Ore, Cosmicite Ore -> Meldspar Ore, Strong Armor Sphere ->
  King Armor Sphere;
- Gossamite Ore is dropped, its weight added to the list's most likely item (as Dalamadur's meteor scales);
- no item is added: the 6 other 4U-only items take the closest GU item (same kind, icon
  and colour, nearest rarity and price): Stam Nectar: Dragon -> Heavy Jelly, Nectar: Dragon+ -> Dragon Ambrosia, Stam
  Nectar: Dragon+ -> Heavy Jelly+, Glueglopper -> Blossom Cricket, Killer Beetle -> Shiny Beetle, Mistentoe (an
  account item) -> Water Lily Root (GU's account plant).
Each list keeps 4U's entries, counts and weights otherwise (every list sums to 100, checked). Its board name (TXTA)
is in Stygian Zinogre's data file (`monsters/stygian_zinogre/tools/stage_name_em057_01.py`), so it stays with him.

## Monster routes, links, ceiling (1.3.0, 2026-12-06)

Before 1.3.0 every GU-native monster on this map moved by GU's map-24 records, which are the Ruined Pinnacle's (its
areas, its links, its timers), or by none (Savage Deviljho never left its area); only the ports and the frenzy arcs
(`tools/routes_hm.py`) carried 4U's Heaven's Mount data. Since 1.3.0:

- **[routes]** (`tools/routes_heavens_mount.py`, called by `build_heavens_mount.py` `build_map_com`): twelve monsters
  get their own copies in map_com m30.arc at `alloc.route_path` (`module/build.py` map_routes,
  `module/port.c` route_c serves them while a quest on the alias runs; they win over a frenzy arc's copy). Every value
  comes from 4U: areas = the 4U stage-5 hop table rows (emd word 14), links = its one-hop neighbours as they are (one
  without an alias exit: GU's non-direct move, below), next areas = the 4U AI table's stage-5 case (em_cmd reduced to the em), stay timers = emd word
  17 / 60, sleep / eating areas = the class's vtable slot 66 (`[behaviour]`, addresses there). The tool reads 4U again
  with `tools/routes4u.py` (the other reader) and checks map_info, the area_link next hops (normal, hunger toward
  every area, sleep toward its sleep area), the area_select pick for every area and every way in (255 = none and each
  neighbour: 4U's `22` case, Status 4 = case 0xff), area_eat / area_patrol, the other maps unchanged, and that a kind
  is listed exactly where its copy differs from GU's file. `python3 maps/heavens_mount/tools/routes_heavens_mount.py`
  runs it all without writing.
- **[stage] links** = 4U m05's SIS exits made two-way (C), used by GU's direct-exit test of the area moves
  (`module/stage_alias.c` stage_direct); before, that test read the Ruined Pinnacle's hop table.
- **[stage] ceiling_areas = []** (core 4.0.2): no ceiling area. GU's resident area_link record of map 24 names the
  Ruined Pinnacle's 3 / 4 / 5 (C), so a flyer leaving 3 / 4 / 5 walked out (type 0 -> 1, 6 -> 5) with no time-out.
  4U lists no no-take-off ledge on stage 5 for any of its 110 readable classes (emd word 16, C). 4U's take-off test reads that
  list (the ledge test 0x92e218, emd word 16), not the rock over the monster; no other take-off test was found (S),
  so 4U lets every class take off in every area of stage 5, as here.
- The core logs every area move start on an alias (`port: Heaven's Mount area move (quest ..) of em ..: area a -> n,
  destination d, type t, reason r`; 40 lines per quest run) for the next test.

| Monster (GU id) | 4U class | Areas | Sleep / eat | Kinds rebuilt | What changed and why |
|---|---|---|---|---|---|
| Rathian (em001_00) | em001 | 1 2 3 5 6 8 | 8 / 6 | area_link, map_info, area_select | Ruined Pinnacle records -> 4U's (C); her map-24 eating record kept; non-direct hops below |
| Rathalos (em002_00) | em002 | 1 2 3 5 6 8 | 8 / 6 | area_link, map_info, area_select | the same; 4U's two-hop destination 5 from 2: the row names 5 itself, GU picks 3 or 6 at random as 4U (1.3.0, 2026-12-06; before one of them, G) |
| Congalala (em021_00) | em017 | 1 2 3 5 6 7 | 7 / 2 3 6 | area_link, map_info, area_select, area_patrol | Ruined Pinnacle records -> 4U's (C); its 5 map-24 patrol points (Ruined Pinnacle ground) removed (C); eating mask 2 / 3 / 6 is a DEVIATION: 4U eats from area 1 in 3 (or 2) and from 5 in 6 (or 3), elsewhere never (uEm017 0x72d314, C; GU has one mask) |
| Rajang (em023_00) | em019 | 1 2 3 5 6 7 | 7 / 3 | area_link, area_eat, map_info, area_select | had no map-24 records (never moved): GU Rathalos' record shapes with 4U's values (C); its own eating row |
| Tigrex (em032_00) | em011 | 1 2 3 5 6 | 3 / 6 | area_link, area_eat, map_info, area_select | the same (no map-24 records) |
| Deviljho (em043_00) | em042 | 1 3 5 6 7 | 7 / 6 | area_link, map_info, area_select | Ruined Pinnacle records -> 4U's (C); its map-24 eating record kept (byte-equal); in 3 after spawning 4U's 80 % "go to 3" is no move (Next 255, C in 4U: op 03 sets no move flag for its own area) |
| Savage Deviljho (em043_05) | em043 | 1 3 5 6 7 | 7 / 6 | area_link, area_eat, map_info, area_select | had no map-24 records; 4U em 43 runs class uEm042 (factory case 0x690b44, C): Deviljho's values |
| Zinogre (em057_00) | em048 | 1 5 6 7 | 7 / 6 | area_link, map_info, area_select | Ruined Pinnacle records -> 4U's; 1 -> 7: 4U's table has no step, GU walks 1 -> 5 -> 6 -> 7 (S); 7 -> 5 non-direct |
| Seltas Queen (em069_00) | em026 | 1 2 5 6 7 | 7 / 6 | area_link, area_eat, map_info, area_select | had no map-24 records; the sleep way 1 -> 7 goes over 2 (GU's one-way sleep record holds one of 4U's two equal ways 2 / 5; which one 4U takes is not traced, G) |
| Gore Magala (em071_00) | em097 | 1 5 6 7 8 | 8 / 1 | area_link, map_info, area_select | Ruined Pinnacle records -> 4U's; 1 / 5 <-> 8 non-direct (no pass-through area any more) |
| Seltas (em076_00) | em025 | 1 2 3 5 6 7 | 3 / 6 | area_link, area_eat, map_info, area_select | had no map-24 records |
| Seregios (em077_00) | em088 | 1 3 5 6 8 | 8 / 6 | area_link, area_eat, map_info, area_select | had no map-24 records; 5 <-> 8 non-direct |

**4U hops without an exit point** (the user's rule of 2026-12-06: never a detour; first these five monsters were left
out, the same day they got their routes). 4U SIS exits (C): 1 -> 0 2 3 5, 2 -> 1 6, 3 -> 1 4 5 8, 4 -> 3 5 6,
5 -> 1 3 6, 6 -> 2 4 5 7, 7 -> 6, 8 -> 3 4. GU makes such a hop itself (C): the resident "direct exit" rows (here
[stage] links) pick a monster's MAIN move type for a direct hop and its SUB type for any other (area_act_tbl:
[normal main, weakened main, normal sub, weakened sub]); sub 0 / 6 = take off where it stands, 1 / 5 = walk to any
flags-4 point and come in by a flags-0x10 one (the one flags-0x34 point per area, every group). So these hops stay
4U's links, checked per species (`tools/routes_hm.py` check_moves):

| Monster (GU id) | 4U class | Move types | 4U hops without an exit | GU's move there |
|---|---|---|---|---|
| Rathian (em001_00) | em001 | 0 1 0 1 | 2 <-> 5, 5 <-> 8 | take off (weakened: walk) |
| Rathalos (em002_00) | em002 (AI em001_cmd) | 0 1 0 1 | 2 -> 3, 5 -> 2, 5 <-> 8 | the same |
| Zinogre (em057_00) | em048 | 2 2 6 5 | 7 -> 5 (one-way) | leap off (type 6; weakened: walk) |
| Gore Magala (em071_00) | em097 | 0 1 0 1 | 1 <-> 8, 5 <-> 8 | take off (weakened: walk) |
| Seregios (em077_00) | em088 | 0 1 0 1 | 5 <-> 8 | the same |

Zinogre's 4U table says 1 -> 7 = 2 hops but has no step there (area 1's one neighbour 5 lists 7 as unreachable;
C): GU walks his 4U links 1 -> 5 -> 6 -> 7 (reported, S). The same hops in the ports (Pink Rathian em003, Azure
Rathalos em004, Stygian Zinogre em049) and in the frenzy / Apex arcs (`tools/routes_hm.py`) are 4U's links as they are
too since 2026-12-06 (before: walked over other areas; Gore Magala over the pass-through area 3).

