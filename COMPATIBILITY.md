# Compatibility with other mods

MHGU Definitive Edition only adds to MHGU v1.4: it never replaces a GU monster, quest, item or file. Most mods run
next to it without trouble. Conflicts come from two mods claiming the same free spot: the same stage folder, the
same ID, the same table record or the same code bytes. This page lists the spots the mod uses, so players can
tell what clashes and other mod authors can stay clear.

Found a clash that isn't listed here? Open an issue with your log (MHGU PC Recomp: `log.txt`, Ryujinx: its log
folder) and the list of mods you run.

## Known conflicts

| Mod | What happens | Why | What to do |
|---|---|---|---|
| zz-training-area (+ zz-training-ui) | Sunken Hollow area 1 is black and empty (issue #72) | it puts its training room in stage folder `m31`, which is Sunken Hollow's | turn it off for Sunken Hollow quests; its author can move to another folder (see [Stage folders](#stage-folders)) |
| Switch Axe Amped 2.0.4 (Forge plugin) | stays off with 4.0.0 (issue #70) | one of our hooks sat on bytes it checks | fixed for the next release |
| Frontier weapons / monsters mod (its Forge plugin `mhgu-sdk.nro`) | the village Item Box menu shows "Manage Wystones" where its "Extended Equipment Box" should be, and that box can't be opened (issue #80) | both mods add a tenth row to that menu on the same spot: the 7th row (after Manage Equipment), entry 9 | fixed for the next release: Manage Wystones moved into Manage Equipment's list, the main menu's tenth row is left to the other mod |
| [MH4U Charge Blade](https://github.com/Lawrence-al/MHGU-Charge-Blade-To-4G) (Forge plugin `cb_moveset_to_4g.nro`) | its Rise hunter arts don't show up, the rest of it seems to run fine; the log says `rise-cb: unsupported or overlapping hook at main+0x0048C4F0` (issue #117) | both mods hook the same GU function, the one that posts shells (projectiles, blasts), at its first instruction | no fix yet: turn one of the two mods off to play with those arts |

Known to work: HD Textures v4, HD UI v4, Key Quest Markers, Damage Numbers, FFXIVGenU, WishFinder r162 or later (it
follows the mod's larger Item Box since r160, its larger Equipment Box and the Apex Deviant quests on the board since
r162). With Forge plugins, use MHGU PC Recomp 0.21.4 or later (0.21.3 could crash at start when a plugin hooks a
function our patch changes).

## Files (romfs)

- Every file the mod ships is a new path: none of them replaces a GU file. So the load order between this mod and
  others only matters when two mods add the **same new path**, as with stage folders below.
- GU tables the mod extends (items, armor, weapons, skills, decorations, text) are extended **in memory** after the
  game loads them, not by shipping GU's archives. Mods that replace those archives (HD UI's `resident.arc`, for
  example) keep working.

### Stage folders

GU uses stage folders `m00` to `m27`. The mod's maps load from these:

| Folder | Map | Stands in for GU stage |
|---|---|---|
| `m28` | Battlequarters | 26 (Fortress) |
| `m29` | Speartip Crag | 18 (Sanctuary) |
| `m30` | Heaven's Mount | 24 (Ruined Pinnacle) |
| `m31` | Sunken Hollow | 13 (Primal Forest) |

New maps take the next free folders from `m32` up (the mod reserves `m28` to `m99`). Mod authors: a folder of
your own is safest at the high end, and please tell us which one you take so we can skip it.

Each map's files sit under `arc/stage/mNNd/`, `<lang>/arc/stage/map_com/mNN*`, `<lang>/arc/stage/mapUI/mNNd/`,
`sound/bgm/map/mNNd/` and `sound/bgm/battle/wav/bgm_stage_mNN.opus` (all under `nativeNX/`). A mod shipping a
file at one of those paths breaks that map.

## IDs

The mod takes IDs that MHGU v1.4 leaves free. The full list, with how each was checked, is in
[`allocations.toml`](allocations.toml) (`[pools]`, then one `[[monster]]` per monster). IDs never move once
released, so a mod that uses one of them has to move instead.

| What | Taken by the mod |
|---|---|
| Large monster em number | 89 and up, plus variants of GU ems (`variant << 8 \| em`, e.g. Purple Gypceros 0x109) |
| Monster registry index | 137 and up (GU: 0..136) |
| File IDs (file-ID table) | 0x10700 to 0x13fff (0x14000 and up are free for other mods) |
| Items | 2977 to 2990 (GU's DUMMY materials), then appended from 2991 |
| Decorations | 2889 to 2899 (GU's DUMMY decorations) |
| Skills | skill tree 206 (Arcana) and skill 328 (Enlightened Blade), the first IDs past GU's (skillTypeData, skillData) |
| Armor | ID 1287 and up (armorSeriesData) |
| Weapons | each class past GU's count: 137 129 132 127 109 0 110 127 110 115 108 126 112 83 81 (classes 0..14) |
| Quests | the IDs in `allocations.toml` `quests` (village, hub and G-rank IDs GU leaves free) |
| Quest list slots | entries appended to `quest_group` from index 1509 |
| monsterName text | entries 105..111, 221..227, 249, and appended from 268 |
| Hunter's Notes | entries 123 and up |
| BGM sequence IDs | 0x900 to 0x9ff |
| Icons | UI icon indexes 197 to 244 (the cells of the mod's own icon atlas) |

### Appended tables

The mod appends its records to GU's loaded tables (items, armor, weapons, skills, decorations and their text).
Each block carries the record count it expects to find. If another mod has already changed a table's count, the
mod's records are **not** added to that table (the log says `... expected N: nothing appended`), so that no ID
shifts.
In practice:

- A mod that **edits** GU records (stats, names, recipes) without changing their count works with this one.
- A mod that **adds** records to the same tables (new armor, weapons, items) can't run with it today: one of
  the two loses its records.
- A mod that uses the DUMMY items 2977..2990 or decorations 2889..2899 keeps them; the mod leaves a slot that isn't
  DUMMY any more alone, and that slot's material is then missing.

## Code (exefs)

- `subsdk1`: the mod's code, loaded next to MHGU. On Switch, Ryujinx and yuzu / Eden, another exefs mod that ships
  its own `subsdk1` replaces it, or is replaced by it.
- `<build id>.ips` (MHGU v1.4, build ID `FB08F1D20FD1204FE7070672777F869B`): the patch that branches GU's code into
  the mod. Two IPS patches writing the same words clash: the release's IPS lists every word this mod changes.
- **Forge plugins** (MHGU PC Recomp) that compare GU's bytes before hooking: the mod keeps off the bytes such plugins
  check. `module/build.py` `PLUGIN_CHECKED` lists the known ones (Key Quest Markers, Damage Numbers, FFXIVGenU,
  Switch Axe Amped), and the build refuses any hook or patch inside them. Plugin authors: open an issue with your
  plugin's table of addresses and checked bytes, and it gets added. A plugin that checks a word the mod itself
  changes (such as the item count) should accept the mod's value too.
- **Cheats and plugins that read or write the Equipment Box in memory**: to make room for 4000 hunter pieces, the
  mod moves the Palico box and the box's sort and menu data further back in memory, on every platform (a Switch
  included, where the box stays at 2000). Hunter pieces 0 to 1999 stay where GU keeps them. A cheat code or plugin
  aimed at the Palico box, or at the box past piece 1999, at GU's addresses now hits other data. Cheats that patch
  GU's code elsewhere, and save editors, aren't affected.

## Saves

Everything the mod adds to a character (items, gear, quests, Notes) is stored in its own file, `mhgu_de_<slot>.bin`,
next to GU's `system` and `system_backup`. GU's own files keep vanilla data only, so a save editor or another mod
reading `system` sees a vanilla character: the added things aren't there. On PC and emulators, hunter Equipment
Box pieces 2000 to 3999 go to two more files per character, `mhgu_de_<slot>_eq0.bin` and `_eq1.bin` (written in
turn). A piece past 1999 that the hunter wears or keeps in a My Set has a stand-in in `system`: a weapon below 2000,
or no piece. The format is in [`notes/mod-save-format.md`](notes/mod-save-format.md), with a reference reader in
[`tools/modsave.py`](tools/modsave.py).

## Online

Everyone in a lobby needs the same release of the mod.
