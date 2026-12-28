# Arwing

| Arwing | |
| --- | --- |
| Role | Fox's ship; player object of the flying levels |
| Objects | `ARWArwing` (1330), `Landed_Arwing` (1200), `AnimARWArwing` (568), `WORLDarwing` (536) |
| Types | 0x601 (flying), 0x636 (landed) |
| DLLs | 0x2EA (flying), 0x121 (landed), 0x0C9 (cutscenes), 0x1FF (world map) |
| Models | 1164; the world map uses 405 |
| Source files | `landedArwing.c`, `ARWarwingattachment.c` (debug executable) |

The **Arwing** is the ship of [Fox McCloud](Fox-McCloud.md). He flies it between the planet and its floating pieces, and it stands in several maps as a landed object. The game's text mostly spells it "ArWing", and once "AirWing" (0x168). It is a grey-white ship with blue wings and a red emblem, and it looks worn.

For the flying levels, see [Arwing levels](Arwing-levels.md).

## Flying

`ARWArwing` is placed once in each of the maps 0x26 and 0x3A to 0x3E, and once in 0x41 "Great Fox". These values are from its code. (Proven)

| Value | Start | Limit | Notes |
| --- | --- | --- | --- |
| Shield | 12 | 12 | Shown as three hearts. A normal hit takes 1; one class of object sets the shield to 0 |
| Bombs | 0 on the display | 3 | A pick-up adds 1 |
| Laser level | 0 | 2 | A pick-up adds 1 |
| Score | 0 | 9999 | Four digits on the display |

The ship is made of several objects, all with DLLs next to its own:

| Object | Number | DLL |
| --- | --- | --- |
| `ARWArwingTarget` | 1331 | 0x13A |
| `ARWArwingLaser`, `ARWArwingLaserB` | 1332, 1333 | 0x2EB |
| `ARWArwingBomb` | 1334 | 0x2EC |
| `ARWArwingBooste` | 1335 | 0x2ED |
| `ARWArwingFox` | 1336 | 0x0C9 |
| `ARWArwingGunFla` (left and right) | 1352, 1353 | 0x2ED |
| `ARWArwingRoll` | 1354 | 0x2ED |

Object names are cut to 15 characters. The debug executable has the full names `ARWArwingGunFlashLeft` and `ARWArwingGunFlashRight` in an error message.

## Landed

`Landed_Arwing` is placed seven times:

| Map | Place | Number |
| --- | --- | --- |
| 0x02 | Dragon Rock | 1 |
| 0x07 | [ThornTail Hollow](ThornTail-Hollow.md) | 1 |
| 0x0B | [Krazoa Palace](Krazoa-Palace.md) | 2 |
| 0x0C | [CloudRunner Fortress](CloudRunner-Fortress.md) | 1 |
| 0x0D | Walled City | 1 |
| 0x13 | [Dark Ice Mines](Dark-Ice-Mines.md) | 1 |

The chapter "ThornTail Hollow" of the demo opens with a film of the ship landing.

## Fuel cells

The ship needs [fuel cells](Fuel-Cell.md) to reach the floating places (messages 0x118, 0x119, 0x480). The object is `fuelCell` (1317, DLL 0x129). Only 28 are placed: 16 in ThornTail Hollow, 9 in SnowHorn Wastes (map 0x0A) and 3 on [Ice Mountain](Ice-Mountain.md). For Dragon Rock the player is told: "You need fuel, a LOT of fuel" (0x181). How many cells each flight takes was not checked.

## Compared with *Dinosaur Planet*

The ROM of December 2000 has no object with the prefix `ARW`, no landed Arwing and no fuel cell. The ship belongs to the *Star Fox* version of the game. Phil Tossell, the game's lead software engineer, later said about the Arwing sections: "These were added in fairly late" [1]. The older executable `default.dol` already has them.

## Not in any map

`Arwingsteps` (1199, model 1222, DLL 0x0C9) is not placed. It belongs to the cutscene DLL, so a cutscene can still create it.

## Sources

1. "The Making of Star Fox Adventures", [Time Extension](https://www.timeextension.com/features/the-making-of-star-fox-adventures-nintendo-was-really-trusting-of-our-ability-to-make-a-great-game)

- Disc: `OBJECTS.bin`, `MAPS.bin`, `gametext`, code of DLLs 0x2EA to 0x2F0 in `main.dol`, strings of `default.dol`
- Object names in the *Dinosaur Planet* ROM of December 2000

Categories: Items
