# Dragon Rock

| Dragon Rock | |
| --- | --- |
| Role | Level with a boss |
| Maps | 0x02 "Dragon Rock - Top", 0x34 "Dragon Rock - Bottom", 0x2C "BOSS Drakor"; flight 0x3E "Arwing Dragon" |
| Folders | `dragrock`, `dragrockbot`, `bossdrakor` |
| Text set | `DragRock` |
| Object prefix | `DR_` |

**Dragon Rock** is the last of the floating places. The briefing on the [World Map](World-Map.md) says that General Scales has unleashed the planet's dark energy, "mutating Dragon Rock into a desolate wasteland", and that he is turning captured dinosaurs into "powerful killing machines" (message 0x2AB). It is the lair of [Drakor](Drakor.md).

## Maps

| Map | Size | Placements | Landscape blocks |
| --- | --- | --- | --- |
| 0x02 "Dragon Rock - Top" | 11 x 9 | 1100 | 64 of 64 |
| 0x34 "Dragon Rock - Bottom" | 8 x 10 | 132 | 16 of 25 |
| 0x2C "BOSS Drakor" | 22 x 24 | 705 | 53 of 59 |
| 0x3E "Arwing Dragon" | | 24 | See [Arwing levels](Arwing-levels.md) |

The lower part and the arena are not complete on this disc, and the flight has only 24 objects. Of the five places on the World Map, this one was the least finished. (Probable)

## Three prisoners

The task texts 0x184 to 0x191 tell the whole level. Fox frees three dinosaurs of different tribes, and each of them helps with the next step.

| Prisoner | Object | What it does | Task texts |
| --- | --- | --- | --- |
| [EarthWalker](EarthWalker.md) | `DR_EarthWarrior` (1055, DLL 0x29F) | Fox rides on it. It loses energy when hit and breaks down at zero (Proven from the code) | 0x185, 0x186 |
| [HighTop](HighTop.md) | `DR_HighTop` (1058, DLL 0x2BA) | Freed by shooting; has to be protected on its way across the plain | 0x187, 0x188 |
| [CloudRunner](CloudRunner.md) | `DR_CloudRunner` (1057, DLL 0x2A0) | Fox flies on it and shoots at the generators of the towers | 0x189, 0x18A |

The CloudRunner knows Krystal: it brought her to [Krazoa Palace](Krazoa-Palace.md) and was caught after that (0xF0). At the end the friends leave together, with "a true hero" for Fox (0x1FE).

Below the ground follow a rail track with a cart (0x18B), the door and the portal of the boss (0x18C, 0x18D), and Drakor himself. The advice for him is short: "Shoot him. It's easy!" (0x191)

## Objects of note

| Object | In map 0x02 | Note |
| --- | --- | --- |
| `DR_LaserCannon` (1067) | 6 | Aims at a decoy sidekick first, then at the mount, then at the player (Proven from the code) |
| `DR_Generator` (1068), `DR_Tower` (1064) | 4 each | |
| `DR_Shackle`, `DR_BigShackle` | 4, 2 | The chains of the prisoners |
| `DR_James1BondDo`, `DR_James2BondDo` (1100, 1101) | 1 each | See below |
| `DFropenode` (1510) | 14 | Rope of Discovery Falls, a place of *Dinosaur Planet* that this game does not have |
| `DRDebrisPipe` | 39 | |

Names in the object list are cut to 15 letters, so the James objects are the two parts of a "James Bond door". The models are two halves of a round lid covered with earth and leaves: a hatch hidden in the ground. (Models: Proven; the full name: Probable)

## Not in any map

Of the 59 objects with the prefix `DR_`, 28 are in no map. Code and cutscenes may create some of them. Examples:

| Object | Number | Note |
| --- | --- | --- |
| `DR_Geezer` | 1088 | Has its own code, DLL 0x2B2 |
| `DR_EarthSaddle` | 1052 | A saddle with its own model (875). Has no DLL |
| `DR_IonCannonPol` | 1071 | |
| `DR_TestWallCrac` | 1066 | A test object by its name |
| `DR_CloudPerch`, `DR_CloudCallPad` | 1131, 1133 | The pad to call the CloudRunner; the one for the EarthWalker is placed |

`DR_BigSkeetla` and `DR_SmallSkeetla` (1082, 1083) are not placed, but the 15 `DR_Creator` may make them: message 0xD7 warns of "Skeetlas!". (Not checked)

## Compared with *Dinosaur Planet*

The ROM of December 2000 has both maps under the same names, with 480 objects above and 340 below. So the lower map had more in it then than on this disc.

## Sources

- Disc: `MAPINFO.bin`, `MAPS.bin`, `OBJECTS.bin`, `gametext`, models of the folder `dragrock`, code of DLLs 0x29F, 0x2A0, 0x2A9 and 0x2BA in `main.dol`
- Map data in the *Dinosaur Planet* ROM of December 2000

Categories: Places
