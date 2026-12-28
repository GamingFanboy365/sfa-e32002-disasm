# Arwing levels

| Arwing levels | |
| --- | --- |
| Role | Flights between the planet and its floating pieces |
| Maps | 0x3A to 0x3E, and 0x26 for the fight with [Andross](Andross.md) |
| Object prefix | `ARW` |
| Control object | `ARWLevelControl` (1350, DLL 0x2F1) |
| Text set | `Arwing` |
| Player object | `ARWArwing` (1330, DLL 0x2EA) |

The **Arwing levels** are five short flights in which [Fox](Fox-McCloud.md) must fly the [Arwing](Arwing.md) through gold rings to open a force field. A sixth map holds a fight with Andross. The demo offers one flight, "Arwing City", as its chapter "ArWing".

## The five flights

The maps are long and narrow: 3 x 70 blocks, and 4 x 70 for 0x3E.

| Map | Name | Folder | Placements | Gold rings needed | Gold / silver placed | Warp |
| --- | --- | --- | --- | --- | --- | --- |
| 0x3A | "Arwing to Planet" | `arwingtoplanet` | 425 | 1 | 10 / 2 | 0x6F |
| 0x3B | "Arwing Darkice" | `arwingdarkice` | 358 | 3 | 10 / 8 | 0x74 |
| 0x3C | "Arwing Cloud" | `arwingcloud` | 211 | 5 | 10 / 10 | 0x6E |
| 0x3D | "Arwing City" | `arwingcity` | 229 | 7 | 10 / 7 | 0x76 |
| 0x3E | "Arwing Dragon" | `arwingdragon` | 24 | 10 | 11 / 0 | 0x75 |

The numbers needed are set in the code, and they agree with the messages 0x1A, 0x1C, 0x1D, 0x1E and 0x2A3 ("Fly through 7 Gold Rings to open the ForceField."). (Proven)

A press preview of 23 May 2002 says that Fox's only objective in the demo's Arwing level "was to fly through seven out of 10 gold rings" [1]. That is exactly map 0x3D.

### What is in them

| Object | 0x3A | 0x3B | 0x3C | 0x3D | 0x3E |
| --- | --- | --- | --- | --- | --- |
| `ARWSmallAsteroi` | 241 | 94 | 28 | 29 | 0 |
| `ARWBigAsteroid` | 4 | 25 | 16 | 7 | 0 |
| `ARWProximityMin` | 29 | 17 | 28 | 27 | 0 |
| `ARWShipAngel` | 25 | 4 | 0 | 0 | 0 |
| `ARWShipFly` | 0 | 17 | 19 | 19 | 0 |
| `ARWMobileGun` | 0 | 1 | 15 | 7 | 0 |
| `ARWSquadron` | 8 | 11 | 8 | 15 | 0 |
| `ARWBombCollect` | 3 | 4 | 4 | 4 | 0 |
| `ARWLaserCollect` | 1 | 2 | 2 | 2 | 0 |
| `ARWBlocker` | 0 | 0 | 0 | 4 | 0 |

The flight to Dragon Rock has rings and nothing to dodge or shoot. It looks unfinished. (Probable)

Each map also has a model of its destination, for example `ARWWalledCityPl` in 0x3D.

## Rules

All from the code of DLLs 0x2EF to 0x2F1. (Proven)

| Event | Effect |
| --- | --- |
| Silver ring | 1 shield, 10 points |
| Gold ring | Counts towards the goal, 20 points |
| Tenth gold ring | 100 points more |
| Pick-up container shot | Opens, 15 points |
| Pick-up container touched | 25 points |

At the end the control object compares the rings with the number needed. With enough rings it sets game bit 0x9D8, otherwise 0x9D7. The matching texts are "You did it Fox, the forcefield is down." (0x498) and "You failed to get all of the Gold Rings." (0x499).

## The demo's flight

Seen in an emulator run without input: General Pepper appears in a small picture and names the goal, purple ruins float in space, and there are asteroids, mines, winged ships and a stone gate. The run ends by itself, and the [Game Front](Game-Front.md) comes back.

## Andross

Map 0x26 "ArWing Level - Andross" (folder `arwing`, 12 x 16 blocks, 23 placements) is a boss arena.

| Object | Number | DLL |
| --- | --- | --- |
| Andross | 561 | 0x30A |
| Left and right hand | 562, 563 | 0x30B |
| Brain | 564 | 0x30C |

It has texts of its own (0x50 to 0x5B, set `BOSSAndross`). No ring count is set for this map.

## World map

Map 0x29 "World Map" (folder `worldmap`) is where a flight is chosen. Its 33 placements include `WORLDplanet`, four destinations, eight paths, four `WORLDshield`, `WORLDarwing`, `WORLDgreatfox` and `WORLDpepper`.

## Compared with *Dinosaur Planet*

The ROM of December 2000 has no `ARW` or `WORLD` objects. The flights belong to the *Star Fox* version of the game.

## Not in any map

| Object | Number | Note |
| --- | --- | --- |
| `ARWMushroomColl` | 1340 | Pick-up with its own model; the code only counts it |
| `ARWSporeCollect` | 1341 | the same |
| `ARWDinoEggColle` | 1342 | the same |
| `ARWMoonSeedColl` | 1343 | the same |
| `ARWContainerCol` | 1339 | Pick-up container |
| `ARWStaticGun` | 1363 | Has no DLL |
| `ARWTimedMine` | 1362 | Same model as the proximity mine |
| `ARWGroundGun`, `ARWShipTwin`, `ARWGenerator` | 1365, 1367, 1360 | |
| `ARWBlockerSmall`, `ARWStarField` | 1347, 1370 | |

An unused trailer on the disc, `crap starfox.h4m`, shows what they were for: its Arwing flights have four counters at the bottom right, with pictures of an egg, red mushrooms and two more round things. (The counters are Proven; that they belong to these four objects is Probable) See [Unused content](Unused-content.md).

## Sources

1. "Star Fox Adventures Hands-on Preview", 23 May 2002, [Nintendo World Report](https://www.nintendoworldreport.com/hands-on-preview/2861)

- Disc: `MAPINFO.bin`, `MAPS.bin`, `OBJECTS.bin`, `WARPTAB.bin`, `gametext`, code of DLLs 0x2EA and 0x2EF to 0x2F1 in `main.dol`
- Object names in the *Dinosaur Planet* ROM of December 2000
- [How the emulator runs were made](https://github.com/GamingFanboy365/sfa-e32002-disasm/blob/main/docs/debugging.md)

Categories: Places
