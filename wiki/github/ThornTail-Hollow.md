# ThornTail Hollow

| ThornTail Hollow | |
| --- | --- |
| Role | Hub |
| Maps | 0x07 "ThornTail Hollow", 0x08 "ThornTail Hollow - Undergro" |
| Folders | `swaphol` (block file `mod13`), `swapholbot` (`mod20`) |
| Text set | `SwapHol` |
| Object prefix | `SH_` |
| Older name | SwapStone Hollow |

**ThornTail Hollow** is a valley that connects several areas. It is the home of the [ThornTail](ThornTail.md) and of the [WarpStone](WarpStone.md), "a safe place to stock up on supplies" (message 0x3EE). It is one of the four missions offered by the menu text of the
[debug executable](Debug-executable.md), and "ThornTail Hollow" is an entry of the English CHAPTER SELECT text (0x450 to 0x454) on the [Game Front](Game-Front.md).

## In this build

| Map | Placements | Main contents |
| --- | --- | --- |
| 0x07 | 1101 | 56 ThornTail, 16 fuel cells, 6 beacons, `SH_swapstone`, `SH_tricky`, a landed Arwing, 4 SharpClaw |
| 0x08 | 139 | `SH_queenearthwa` (the Queen EarthWalker), 6 white mushrooms, 12 killer mushrooms, `SH_NWkey` |

General Pepper's briefing (0x3DF) sets the goal: "Locate the Queen of the EarthWalker Tribe, she will help you further." The task texts continue with the well, the six White DocTub Fungus for the queen (0x111, 0x45F), and the six beacons (0x12A).

Maps that lead here: 0x43 "LinkC - Wastes to Hollow", 0x45 "LinkE - hollow to moon pass" and 0x47 "LinkG - hollow to lightfoot".

## Internal names

- The files still say *SwapStone*: `swaphol` is short for SwapStone Hollow. The unread list `LEVELNAMES.bin` has "SwapStone Hollow", "SwapStone Hollow 2" and "SwapStone Circle", and the *Dinosaur Planet* ROM says "Follow the path to SwapStone Hollow."
- SwapStones were the characters at whom the player changed between [Sabre](Sabre.md) and [Krystal](Krystal.md); they later became WarpStones [1]. The object is still `SH_swapstone` (681, DLL 0x1DC).
- The debug executable names a source file `dswaphollow.c` and lists the area as "SwapStone-Hollow".

## Leftovers

| Item | What it is | Confidence |
| --- | --- | --- |
| `Copy of swaphol` | A second folder for this level, named as Windows names a copy. Its name is in neither executable | No reference found |
| `swapcircle` | Folder with block file `mod22`, for the former SwapStone Circle, now [LightFoot Village](LightFoot-Village.md). Its name is in neither executable, and no entry of `MAPINFO.bin` has that name | No reference found |
| `shaphol` | File of one byte; a slip for `swaphol` | Probable |

## Sources

1. Interview with Phil Tossell of Rare, [Time Extension](https://www.timeextension.com/features/the-making-of-star-fox-adventures-nintendo-was-really-trusting-of-our-ability-to-make-a-great-game)
2. Disc: `MAPINFO.bin`, `MAPS.bin`, `OBJECTS.bin`, `LEVELNAMES.bin`, `gametext`, both executables

Categories: Places
