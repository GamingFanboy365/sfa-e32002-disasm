# Game Front

| Game Front | |
| --- | --- |
| Role | Title screen, options, save slots and chapter list |
| Map | 0x3F "Game Front", 4 x 6 blocks, 41 placements |
| Folder | `gamefront` (`mod62`) |
| Text set | `FrontEnd` |
| DLLs | 0x33 (Rareware logo), 0x34 (title), 0x35 (saves and chapters), 0x36 (name), 0x37 (options); 0x30D for the characters |
| Warp | 0x12 |

The **Game Front** is the map behind the title screen. It shows the bridge of the [Great Fox](Great-Fox.md) with the crew, and the menus are drawn over it. In this kiosk build it ends in a list of chapters.

## From power-on to a chapter

Seen in emulator runs (Proven):

1. The Rareware logo.
2. The [film](Films.md) `starfox.thp`, on a green screen inside the ship.
3. START opens the title: the logo "STARFOX ADVENTURES", Fox in his seat with his chin on his hand, a golden robot behind him. Left and right on the stick change between START, with Fox, and OPTIONS, with Peppy.
4. START leads to the save slots, and an empty slot asks for a name of three letters.
5. CHAPTER SELECT (message 0x450).

### The chapters

| Entry | Message | Map |
| --- | --- | --- |
| Play Full Game | 0x451 | 0x00 "Ship Battle", the normal start with [Krystal](Krystal.md) |
| Ice Mountain | 0x452 | 0x17 [Ice Mountain](Ice-Mountain.md) |
| ArWing | 0x453 | 0x3D "Arwing City", see [Arwing levels](Arwing-levels.md) |
| ThornTail Hollow | 0x454 | 0x07 [ThornTail Hollow](ThornTail-Hollow.md) |
| (empty text) | 0x455 | none |

The table in `main.dol` at 0x803094CC has five entries. The fifth has an empty text and no map: the function that starts a chapter (0x801167DC) has no case for it. Only four are visible. (Proven)

The reason for the fifth entry is in the other languages. The same five messages hold three different lists (Proven):

| Message | English | French | Japanese (translated) |
| --- | --- | --- | --- |
| 0x451 | Play Full Game | Play the whole game | Chapter 1: Krystal, the mysterious beauty |
| 0x452 | Ice Mountain | Arwing to [Walled City](Walled-City.md) | Chapter 2: The SnowHorn tribe in danger |
| 0x453 | ArWing | CloudRunner race | Chapter 3: Fortress in the sky |
| 0x454 | ThornTail Hollow | Walled City | Chapter 4: RedEye, the meat-eating dinosaur |
| 0x455 | (empty) | (missing) | Chapter 5: The Krazoa awaken! |

The Japanese list divides the story into five chapters. The French list looks like the chapters of another demo. (Probable)

The [debug executable](Debug-executable.md) has a different list of missions, with CloudRunner Fortress, Test of Fear and the boss of the Dark Ice Mines.

Two parts of the game lead back to this map: the end of the Ice Mountain chapter and the "other WarpStones" choice of the [WarpStone](WarpStone.md). (Proven from the code, not played)

## Options

The options screen of the demo shows three settings: screen ratio, subtitles and rumble. The tables in the code hold more. (Proven that they are in the tables)

| Page | Entries in the table |
| --- | --- |
| Title | START, OPTIONS, AUDIO, LANGUAGE |
| Options | ratio (0x35E), subtitles (0x35F), rumble (0x360), "Cheat" (0x3E4) |
| Audio | setup (0x361), music (0x362), effects (0x363), cutscenes (0x3A8), "Restore defaults" (0x364), "Play tune" (0x3CA) |
| Language | six entries (0x352 to 0x357) |

- "Cheat" is not shown in the demo.
- AUDIO and LANGUAGE have their own code, and START, OPTIONS, AUDIO and LANGUAGE are linked in a ring. In the runs the stick reached only START and OPTIONS. Whether the other two can be opened in this build is Unknown.
- Other texts in the set: "Display Credits" (0x3DC), GAME SELECT (0x379), and lines such as "Chapter 2" and "Chapter 2 (completed)" (0x39F to 0x3A7).

## The room

| Object | Number | Placed |
| --- | --- | --- |
| `FrontFox` | 967 | 1 |
| `FrontPeppy` | 968 | 1 |
| `FrontSlippy` | 969 | 1 |
| `FrontRob` | 970 | 1 |
| `FrontPilotseat`, `FrontPilotseatP` | 971, 972 | 3 and 1 |
| `FrontPlanet` | 973 | 1 |
| `GF_JukeBox`, `GF_DoorLeft` | 591, 592 | 1 and 2 |

All `Front...` objects are run by DLL 0x30D. The two `GF_` objects also stand in the playable ship, map 0x41 "Great Fox", which has the same size. Of the 15 landscape blocks that the map needs, only 2 are on the disc.

## Internal names

- Map 0x01 is "ZNot Used - Front End2". In the *Dinosaur Planet* ROM of December 2000, map 0x00 was "Front End" and 0x01 "Front End2". Here map 0x00 is "Ship Battle".
- The disc still has a folder `frontend`; the only map that uses it is 0x16 "krazchamber".

## Not in any map

`FrontEndLogo` (1469, model 1223, no DLL) and `GFRONT_AssetObj` (559) are not placed.

## Sources

- Disc: `MAPINFO.bin`, `MAPS.bin`, `OBJECTS.bin`, `WARPTAB.bin`, `gametext`, tables of `main.dol` at 0x8030908C, 0x803094CC and 0x80309700 to 0x80309A0C
- Map names in the *Dinosaur Planet* ROM of December 2000
- [How the emulator runs were made](https://github.com/GamingFanboy365/sfa-e32002-disasm/blob/main/docs/debugging.md)

Categories: The build
