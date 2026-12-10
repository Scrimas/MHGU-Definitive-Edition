# Apex Deviants

GU's 18 Deviants in 4U's Apex state: 54 new quests, three per Deviant, under a red "Apex Deviants" row of the Hub
quest counter. This is not from 4U: it reuses 4U's Apex mechanics on GU monsters, as an addition (the maintainer,
2026-12-06 / 2026-12-09). Its data stays apart from the 4U-derived tables. The traces behind each point are in
`notes/apex-deviants.md`; the package is `shared/apex_deviants`, which requires the frenzy package.

## The quests

- **Three levels per Deviant**, each harder than the Deviant's own Special Permit quest of that level: G2, G4 and
  EX, Special Permit's stats plus Apex. Each opens once the matching Special Permit quest is cleared.
- **One Apex Deviant alone** per quest. Sources with two of the Deviant or with partners (20 of the 54) are
  rebalanced as solo boss quests.
- **Their own quests**: title ("Apex G2: <name>"), client, description, map, time limit (50 / 40 / 30 min) and carts
  (3 / 2 / 1) by level, in the 7 languages. Castle Schrade is never used. Rewards are the matching Special Permit
  quest's: no new items.
- **Free**: no permit tickets.
- **IDs** 2000000 + the source permit quest's ID (2040112 = Redhelm G2), owned by `allocations.toml` (`[[shared]]`
  apex_deviants).

| line | Deviant | weakening reaction | G2 source | G4 source | EX source |
|---|---|---|---|---|---|
| 01 | Redhelm Arzuros | GU topple | 40112 | 40114 | 40116 |
| 02 | Snowbaron Lagombi | GU topple | 40212 | 40214 | 40216 |
| 03 | Stonefist Hermitaur | 4U (Daimyo) | 40312 | 40314 | 40316 |
| 04 | Dreadqueen Rathian | 4U (Rathian) | 40412 | 40414 | 40416 |
| 05 | Drilltusk Tetsucabra | 4U (Tetsucabra) | 40512 | 40514 | 40516 |
| 06 | Silverwind Nargacuga | GU topple | 40612 | 40614 | 40616 |
| 07 | Crystalbeard Uragaan | GU topple | 40712 | 40714 | 40716 |
| 08 | Deadeye Yian Garuga | 4U (Garuga) | 40812 | 40814 | 40816 |
| 09 | Dreadking Rathalos | 4U (Rathalos) | 40912 | 40914 | 40916 |
| 10 | Thunderlord Zinogre | 4U (Zinogre) | 41012 | 41014 | 41016 |
| 11 | Grimclaw Tigrex | 4U (Tigrex) | 41112 | 41114 | 41116 |
| 12 | Hellblade Glavenus | GU topple | 41212 | 41214 | 41216 |
| 13 | Nightcloak Malfestio | GU topple | 41312 | 41314 | 41316 |
| 14 | Rustrazor Ceanataur | GU topple | 41412 | 41414 | 41416 |
| 15 | Soulseer Mizutsune | GU topple | 41512 | 41514 | 41516 |
| 16 | Boltreaver Astalos | GU topple | 41612 | 41614 | 41616 |
| 17 | Elderfrost Gammoth | GU topple | 41712 | 41714 | 41716 |
| 18 | Bloodbath Diablos | 4U (Diablos) | 41812 | 41814 | 41816 |

## The Hub counter

A sixth category row, "Apex Deviants", in red, before Special Permit (after G Rank; after High Rank before G Rank is
unlocked). It is enabled once a Deviant's G2 Apex quest is open. Confirming it opens GU's own Special Permit screens
on the Apex lists, with the Apex look: red "Apex Deviants" headers, no ticket column, "Apex Deviants" on the quest
card, and the red OUTBREAK icon on each quest. GU's own Special Permit is unchanged.

## The fight

- **Apex from the start**, on the Deviant's own ID: no new monster entry, no new Hunter's Notes page.
- **Wystones**: as on every Apex monster (`WYSTONES.md`), with the rules of the quest's level.
- **Weakening**: Wystone hits knock it out of Apex. The weakening reaction is a topple: 4U's frenzy topple where the
  base monster has one, GU's regular topple for the others. It roars back into Apex later.
- **Harder by level** (G2 < G4 < EX), on top of the frenzy block's speed, rage gain and area stay:
  - shorter pauses between attacks;
  - fewer idle and taunt moves, none at EX;
  - rage: longer at G2 and G4, the whole Apex time at EX, where one roar starts both;
  - tiredness fades out: the tired gauge gains ×0.6 / ×0.3 / 0;
  - harder to weaken: threshold ×1.25 / ×1.5 / ×2, and it stays out of Apex 100 / 75 / 50 s (−15 s per earlier
    weakening, at least 45 / 35 / 25 s).
- **Hard parts**: Grimclaw, Thunderlord and Bloodbath take their base's 4U Apex set; the other 15 a set chosen per
  Deviant from a donor with the nearest body plan (the crabs: head, claws and back shell).
- **Music**: 4U's Apex theme while Apex, the Deviant's own theme while knocked out of it.

## The look

A purple tint (each donor's 4U one), a red eye (a copy of the eye mesh with its own red, glowing material), and the
smoke from the mouth. Stonefist, Rustrazor and Soulseer have no eye mesh: tint and smoke only. Each Deviant has its
own model file, `emNNN_14.arc`, built from GU's `emNNN_04.arc` by `shared/apex_deviants/tools/look_arc.py`.
