# Emerald Congalala port: plan (from 2026-12-05, issue #75)

C = read in code / data, S = strong, G = guess. 4U = MH4U v1.1 (em 18, class uEm017 shared with Congalala em 17),
GU = MHGU 1.4 (Congalala em021, class uEm021_00; he runs as its variant 1, ID 0x115). Details: `4u-sites.md` (every 4U
em-18 site and its GU twin, how they were found), `shells.md` (his shell family, effects, sounds).

## Identification (C)
- 4U em018.arc = em017's files + his own model / materials / textures (MOD, MRL, BM, NM), MEF em018_1 (ids
  2000..2004) and two waves inside em017's bank. Attack, hit, body, camera body and visibility data = em017's;
  dttune differs (dt step).
- His 4U model is not a recolour: the crest hair is up to 65 units longer, aabb +Z 350 -> 403. The user's choice
  (2026-12-05): "4U-Form, scharf" = his 4U shape with GU Congalala's fur detail (build_em021_01_arc.py).
- `tools/xref.py 4u em 18` lists the class's em-18 tests; each has its GU twin in `4u-sites.md`.

## AI and actions (module/em021_01_moves.c, C unless marked)
- His AI table: 4U em017_cmd's em-18 arms (tools/ai_em021_01.py; 7/21 / 7/22 -> 7/10 / 7/11, the same 4U handlers).
- Remapper dd1f88: the 4U lines GU dropped (1/58, 7/62 / 7/63, 7/19 -> 7/18 / 7/64, 7/20 -> 7/7 / 7/65).
- Category-7 dispatcher dd95b0: 7/19, 7/20, 7/23, 7/62..65 run GU's twins of 4U's handlers with 4U's arguments.

## Shots (module/em021_01_shots.c, tools/shots_em021_01.py)
- His own copy of family 161 (file 0x10e89) through the core shell swap, new kinds 15..23: dung mode 2, gas 2 / 4 /
  5 / 6 (4 / 5 / 6 inflict blast, S from 4U's records), the green fart gas x0.65, the gas blobs.
- The 3-ball dung fan (sides +-45 / +-45 / +-10 / +-30 by mode), the frame-33 fan in 7/0 / 7/1, the death gas (kind 6
  = death gas when work+1 == 4, else GU's kind 11).

## Quests (tools/build_em021_01_quest.py docstring for every source)
740 (village, Sunken Hollow), 10554, 10555 (hub, Sunken Hollow), 11261, 11262 (G, frenzy partners, Ancestral Steppe).
Furious Rajang (em 112) dropped from 11261's intruders (no GU twin), the rest scaled to 100.

## Deviations
- G-rank end at frame 250 is GU's; side dung balls sound like the centre ball; blobs have no effect / sound.
- Death gas without 4U's motion-0x30f test (S: GU's death script plays 0x30f for variant 1).
- One HP row for the two bosses of 10555.
- Gas 3 / 6 spawn from GU's joint 140 (GU's change, kept).

## Open (a test tells)
- Nothing played. Log lines `ecport:` show remaps, category-7 actions and every shell post.
- Whether GU's tied SE numbers 207 / 210 reach GU entries 143 / 146 (S): gas 4 / 5 / 6 should sound like a blast.
- The look of the converted 4U gas effect model; the r182 hit size of kinds 20 / 21 (G).
- The pink shimmer on his fur the user saw (test 2026-12-06): the albedo per group equals 4U em018's, the GU hair /
  body materials have no colour animation and grey specular; 4U em017 / em018 hair and body DO have a 15-frame
  albedo flash to 0.752 0.72 0.88 (lilac) that GU's Congalala dropped. Which moment shows it in our game needs the
  tester (when: after the crest break, enraged, in light?).

## History
- 0.0.1 (2026-12-05): IDs only (issue #75).
- 0.1.0 (2026-12-05, core 4.0.1, not played): first build (model, tuning, AI, actions, shells, effects, aura, sounds,
  gear, items, Notes, five quests, Chinese texts).
- 0.1.1 (2026-12-06): 4U's exit / entry points of his area moves (AR4U), his Ancestral Steppe area data, 4U's icon.
- 0.1.2 (2026-12-06, not played): the nose. GU Congalala's nose material animates fAlbedoColor exactly as 4U em017's
  nose does (rest 0.597 0.5 0.449 <-> enraged red 0.82 0.28 0.28; C, both MRLs read). 4U em018 has the same three
  entries with its own rest colour 0.476 0.577 0.577 (its static CBMaterialStd differs only there and in
  fMaterialStdPreLightScale, which GU's nose already has at 0.5). Our nose took GU's block, so it rested in
  Congalala's skin colour on Emerald's pale nose texture: the user's "too white" nose. Now the two rest-colour keys
  are em018's (nose_anim). Their 4th value stays GU's 1.0 (em018's first key has 0.0; S). The body albedo was
  checked per model group against 4U em018 (sampled at each group's UVs): it matches; no pink in the fur texture
  (the pink shimmer the user saw is not explained yet: see Open).
