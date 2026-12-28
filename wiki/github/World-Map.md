# World Map

| World Map | |
| --- | --- |
| Role | Screen where the next flight is chosen |
| Map | 0x29 "World Map", 4 x 5 blocks, 33 placements |
| Folder | `worldmap` |
| Text set | `WorldMap` |
| Object prefix | `WORLD` |
| Warp | 0x60 |

The **World Map** shows Dinosaur Planet and the four pieces that have broken away from it. From here the [Arwing](Arwing.md) flies to a level, see [Arwing levels](Arwing-levels.md). It is a map like any other, with objects on it, run by `WORLDplanet` (522, DLL 0x1FE).

## The five places

| Entry in message 0x2A7 | Object | Flight | Warp | Game bit |
| --- | --- | --- | --- | --- |
| Fly To Dinosaur Planet | `WORLDplanet` | 0x3A "Arwing to Planet" | 0x6F | 0xA63 |
| [DarkIce Mines](Dark-Ice-Mines.md) | `WORLDdarkice` | 0x3B "Arwing Darkice" | 0x74 | 0xA64 |
| [CloudRunner Fortress](CloudRunner-Fortress.md) | `WORLDcloudr` | 0x3C "Arwing Cloud" | 0x6E | 0xA65 |
| [Walled City](Walled-City.md) | `WORLDwalled` | 0x3D "Arwing City" | 0x76 | 0xA66 |
| [Dragon Rock](Dragon-Rock.md) | `WORLDdragrock` | 0x3E "Arwing Dragon" | 0x75 | 0xA67 |

(Warps and bits: Proven from the tables at 0x803C5D78 and 0x80319CE4) The bits run in the order of the story, so they most likely open one place after the other. The sixth line of the message is ".. ? ..", and message 0x488 says only that. It probably stands for a place that is not open yet.

The other placements are four energy shields, eight paths, three suns, three makers of asteroids, General Pepper, the Arwing and the Great Fox.

## Briefings

Messages 0x2A8 to 0x2AB are the briefings for the four levels. More messages answer the player's choice:

- 0x477 scolds a player who leaves without the [SpellStone](SpellStone.md), and 0x487 one who goes back for nothing: "there's a bonus waiting for us."
- 0x478 to 0x47B are praise after each level, and name the temple for the stone: the [Volcano](Volcano-Force-Point.md) and the [Ocean Force Point](Ocean-Force-Point.md) by turns.
- 0x2BD is the status: "If we keep going like this, Pepper will pay us a huge bonus!"

## Traces of 2001

The controls are listed in message 0x2AC, which ends with "TM & (C) 2002 NINTENDO GAME BY RARE". The unused file `GAMETEXT.bin`, which holds the [2001 script](Text-files.md), has the same list with the year 2001.

In *Dinosaur Planet* there was no such screen. In its ROM of December 2000, map number 0x29 is "CCShrine", a [Krazoa shrine](Krazoa-Shrines.md), and no object is called `WORLD`.

## Not in any map

| Object | Number | Note |
| --- | --- | --- |
| `WORLDComet` | 543 | Has eight models of its own (417 to 424) |
| `WORLDAsteroids` | 542 | DLL 0x200; the placed makers of asteroids create them (Probable) |
| `WORLDsunray` | 539 | |
| `WORLDcomm` | 549 | |

## Sources

- Disc: `MAPINFO.bin`, `MAPS.bin`, `OBJECTS.bin`, `WARPTAB.bin`, `GAMETEXT.bin`, `gametext`, code of DLL 0x1FE in `main.dol`
- Map and object names in the *Dinosaur Planet* ROM of December 2000

Categories: Places
