# Wystones

MHGU Definitive Edition reworks 4U's Wystones. This is a deliberate change from 4U, decided by the maintainer on
2026-12-10, and it applies to every frenzied and Apex monster: the 4U ports and the Apex Deviants alike. There is
no switch back to 4U's rules. 4U's own behaviour, as ported first, is in `notes/apex-wystones.md` (part B).

## Why

In 4U a Wystone is forced on you, and when it runs out the fight stops flowing: hits on hard parts bounce until it
recharges. Only the Drive stone prevents those bounces, so it is the only real choice. And a monster knocked out of
Apex stays normal for a long time (the Apex Deviants: down to 25 s, up to 100 s), so the stone's timer runs out
while it matters least. With 4U's rules, 100 % uptime is impossible and you end up bouncing with nothing to do
about it.

## Rules for every stone

| Rule | Value |
|---|---|
| Deflects | every active stone prevents them |
| Element and status on an Apex monster | none without a stone (4U); 50 % with any stone; the Element stone brings element back to 100 %, the Status stone status |
| Knockout contribution (hits count toward knocking the monster out of Apex only with an active stone, 4U's rule) | +28 % (4U's Lv2) with any stone, unless a stone's row changes it |
| Drain while the weapon is sheathed | 1/3 speed |
| Knocking the monster out of Apex | +10 s to each active stone, once per knockout |
| Hits while the monster is out of Apex | each hit cuts 1 s off the recharge of the hunter's stones |
| Levels | none: one item per stone (4U's Lv1 / Lv2 and Proto Drive are gone) |

### By quest level

The Apex Deviants have three levels, G2, G4 and EX (`APEX_DEVIANTS.md`). Every other quest with a frenzied or Apex
monster, including all 4U ports, follows G2.

| Level | Rules |
|---|---|
| G2 | everything above |
| G4 | the recharge cut is capped at 30 s per knockout |
| EX | no recharge cut |

## The stones

Each stone has a bonus and a malus. A malus touches something every hunter uses whatever the build: survival
(defence, healing, stamina), the weapon's upkeep (sharpness, ammunition), the stone's own timer or the knockout. A
damage type is never a malus: a raw build loses nothing when element goes down.

| Stone | Bonus | Malus | Active / recharge |
|---|---|---|---|
| Force | raw ×1.2 | sharpness drains ×2 (bowguns: each shot uses two rounds; bows: each coated shot uses two coatings) | 70 / 110 s |
| Element | element 100 %, ×1.2 | damage from the monster's elemental attacks ×1.25, blights last ×1.25 | 80 / 90 s |
| Brace | damage taken ×0.75 | healing items heal ×0.5 | 110 / 90 s |
| Drive | knockout contribution +60 % (instead of +28 %) | recharge ×2 | 65 / 260 s |
| Focus | Hunter Arts gauge fills ×1.5 | stamina recovery ×0.5 | 80 / 90 s |
| Siphon | heals 3 % of the damage dealt | no red health: a hit removes all of its damage at once | 70 / 110 s |
| Breaker | part damage ×1.3 | knockout contribution 0 % (instead of +28 %) | 80 / 90 s |
| Evade | dodge invulnerability +50 %, longer roll | damage taken ×1.2 | 80 / 90 s |
| Bulwark | guard stamina ×0.5, one less level of guard knockback | dodge invulnerability ×0.5 | 90 / 90 s |
| Ward | immune to the frenzy virus (patches and infection) | max health capped at 80 % | 90 / 100 s |
| Status | status 100 %, build-up ×1.5 | the hunter's own ailments last ×1.5 | 80 / 90 s |
| Impact | stun and exhaust build-up ×1.5 | stamina costs (dash, dodge, guard) ×1.5 | 80 / 90 s |
| Rally | once per activation: below 30 % health, heal to 60 % | max stamina −25 | 90 / 120 s |
| Rider | mount build-up ×1.5, stronger mount struggle | stuns are harder to escape (as Double Stun) | 80 / 90 s |
| Overdrive | all damage ×1.25 | −4 HP every second; the drain can cart | 45 / 150 s |

Force, Element, Brace and Drive are 4U's four, reworked; the other eleven are new. Every number above is a starting
value: the maintainer tunes them, and they live in one table in `module/wystone.c`.

## Choosing and using stones

As in 4U: two slots, picked before the quest from the Wystone entry of the Item Box menu (`module/wystone_ui.c`),
never the same stone twice. The picker is a 4 × 4 grid: No Wystone and the 15 stones. At quest start they become
fixed item-bar entries, and using one plays the Whetstone motion. A stone is usable when it is neither active nor
recharging.

## Multiplayer

Each machine runs its own hunter's stones: the damage its hunter deals and takes, its timers and its recharge cuts.
Other hunters' stones are known from the use action GU already sends, for their look and sound.
