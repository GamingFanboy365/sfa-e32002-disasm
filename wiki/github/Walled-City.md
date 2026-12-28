# Walled City

| Walled City | |
| --- | --- |
| Role | Level with a boss |
| Maps | 0x0D "Walled City", 0x30 "BOSS TRex"; flight 0x3D "Arwing City" |
| Folders | `wallcity`, `bosstrex` |
| Text set | `WallCity` |
| Object prefixes | `WC`, `KT_` (boss) |

**Walled City** was once the home of the [EarthWalker](EarthWalker.md) tribe, and is "over-run by the deadly RedEye Tribe" (message 0x2AA). General Scales has locked up the King EarthWalker in it, the father of [Tricky](Tricky.md). The city has broken away from the planet, so it is reached by [Arwing](Arwing-levels.md).

In the English CHAPTER SELECT only the flight to it is offered. The French list on the same disc has a chapter "Walled City" of its own, and the Japanese one a chapter about the RedEye (see [Game Front](Game-Front.md)).

## In this build

| Map | Size | Placements | Landscape blocks |
| --- | --- | --- | --- |
| 0x0D "Walled City" | 9 x 13 | 1263, the most of all maps | 63 of 63 |
| 0x30 "BOSS TRex" | 4 x 5 | 334 | 16 of 16 |

| Objects of the city | Number | Note |
| --- | --- | --- |
| `WCEarthWalker` (293), `WCKingEarthWalk` (292) | 9, 2 | |
| `RedEye` (63) | 4 | See [RedEye](RedEye.md) |
| `WCBeacon` (312) | 2 | One for the sun, one for the moon |
| `WCPushBlock` (328), `WCTile` (330) | 8 each | Two sliding puzzles |
| `WCSunStone` (318), `WCMoonStone` (319) | 1 each | |
| `WCTrexStatue` (313) | 2 | |
| `WCTempleDial`, `WCTempleBridge` | 2 each | |
| `DR_EarthWarrior` | 1 | The EarthWalker to ride on, named after [Dragon Rock](Dragon-Rock.md) |

## Sun and moon

Everything in the city comes in pairs, one for the day and one for the night. The task texts say "Look for the Sun and Moon Fox" (0x16B) and "Night is shorter so you must be quick" (0x19C). From the code of `WCLevelControl` (DLL 0x2D8, Proven, not played):

- First visit: each beacon has a countdown of 120 seconds.
- Second visit: a countdown of 60 seconds with doors, and two block puzzles of four blocks each. One belongs to the day and the other to the night, and both are reset when day or night comes.
- RedEye teeth open the lower temple (task text 0x16D). The tooth has two models, and the one we looked at is golden.
- The city also leads to the Test Of Knowledge, one of the [Krazoa shrines](Krazoa-Shrines.md).

## The boss

The boss is the king of the RedEye, a tyrannosaur with orange stripes and armoured legs. Its object is `KT_Rex` (132, DLL 0x298); the name of its source is `TREX_trex`. The arena is a corridor around a square, and both walk around it.

| Part | Per side | In all |
| --- | --- | --- |
| Floor switch, `KT_RexFloorSwit` (136) | 2 | 8 |
| Laser wall, `KT_Lazerwall` (137) | 4 | 16 |

"Stand on the switches until the beam is on full. Time this right and you'll stun the RedEye!" (task text 0x171). A hit only counts while the RedEye is stunned, and only on two of its hit spheres; everything else gives sparks and a clank. (Proven from the code at 0x80216584)

The boss was already playable in 2001. An article of 5 September 2001 about a show called The Nintendo Show describes the same fight: a corridor "going round in a square", and a block to stand on, which sends rays from the walls [1]. The unused `GAMETEXT.bin`, which holds the [2001 script](Text-files.md), lists "T.Rex Boss" among the levels of a demo, with "ThornTail Hollow", "Arwing 1" and "Arwing 2", and has Peppy's briefing for it: "The King of the RedEye Tribe is terrorizing Walled City."

## The end of the visit

General Scales attacks with his galleon and gives the order "Open fire!" (0x20C). A pilot saves Fox: "Different time, different planet and I'm still saving your skin!" In 0x20B Fox makes Tricky an honorary member of the Star Fox team.

## Not in any map

| Object | Number | Note |
| --- | --- | --- |
| `WCQueenEarthWal` | 290 | |
| `WCTrex` | 295 | A plainer, dark green tyrannosaur (model 60). Has no DLL |
| `WCBouncyCrate`, `WCTeethBowl` | 296, 297 | Both have model 968 |
| `WCSabreChase` | 303 | Named after [Sabre](Sabre.md), with its own code (DLL 0x2D7). Its model, number 1, is also that of `AnimSabre` and `AnimFox` |
| `WCSunTempleDoor`, `WCMoonTempleDoo` | 305, 306 | |
| `WCPressureSwitc`, `WCTemplePressur` | 310, 311 | |
| `WCFlameBurst`, `WCFlameSource` | 326, 327 | |
| `WCSunTempleLase` | 334 | |

`WCTrexTooth` (321) is not placed either, but the RedEye may drop it. (Not checked)

## Compared with *Dinosaur Planet*

The ROM of December 2000 has the city under the same name and with the same size of 9 x 13 blocks, but with 614 objects, less than half as many.

## Sources

1. "Star Fox Adventures Hands-on Preview", 5 September 2001, [Nintendo World Report](https://www.nintendoworldreport.com/hands-on-preview/2700)
2. Disc: `MAPINFO.bin`, `MAPS.bin`, `OBJECTS.bin`, `GAMETEXT.bin`, `gametext`, models of the folders `wallcity` and `bosstrex`, code of DLLs 0x298 and 0x2D8 in `main.dol`
3. Map data in the *Dinosaur Planet* ROM of December 2000

Categories: Places
