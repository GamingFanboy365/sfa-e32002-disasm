# Ocean Force Point

| Ocean Force Point | |
| --- | --- |
| Role | Temple for the Water SpellStones |
| Maps | 0x32 (upper part), 0x15 (lower part) |
| Folders | `dfptop`, `desert` (`mod17`) |
| Text set | `DFPTop` |
| Object prefix | `DFP_`, for Desert Force Point |
| Older name | Desert Force Point |

The **Ocean Force Point** is one of the two temples that hold Dinosaur Planet together; the other is the [Volcano Force Point](Volcano-Force-Point.md). "The Water SpellStones must be returned to this waterlogged temple" (message 0x3F0). It lies behind [Cape Claw](Cape-Claw.md), and the last of the [SpellStones](SpellStone.md) belongs here too.

## In this build

| Map | Size | Placements | Landscape blocks | Main contents |
| --- | --- | --- | --- | --- |
| 0x32 | 2 x 5 | 319 | 10 of 10 | 9 `DFP_floorbar`, 9 `DFP_wallbar`, a puzzle pad, a lift, 2 `sharpclawComman`, 2 `sharpclawGrunt` |
| 0x15 | 5 x 5, below the first | 428 | 17 of 17 | 13 `DFP_blockwall`, 8 statues, 7 round doors, 4 `DFP_SpellPlace`, 4 `DFP_ForceAway` |

Peppy explains the plan of the temple: "the SpellStone holders are hidden within the lower chambers" (0x23A). The player comes twice:

| Visit | SpellStone | Task texts | Game bit that the holder takes |
| --- | --- | --- | --- |
| First | From [CloudRunner Fortress](CloudRunner-Fortress.md) | 0x152 to 0x157 | 0x2E8 |
| Second | From [Dragon Rock](Dragon-Rock.md) | 0x192 to 0x195 | 0x83C, set when [Drakor](Drakor.md) is beaten |

- "Shoot the block with projectile to shut down energy" (0x156) is the main puzzle. The code makes up a random order for it, so there is no solution to learn by heart. (Proven from the code, not played)
- `DFP_ForceAway` (846) pushes the player back and hurts him, unless the right spell is in use. (Proven from the code)
- Placing the fourth stone ends the search: "Fox, that's the final SpellStone!" (0x195)

## From desert to ocean

The temple stood in a desert in *Dinosaur Planet*, and the files never changed. (Proven)

| Where | What it says |
| --- | --- |
| *Dinosaur Planet* ROM of December 2000, map names | "Desert Force Point Top" and "Desert Force Point Bottom" |
| The ROM's text, sign | "DESERT FORCE POINT TEMPLE" |
| Unused `GAMETEXT.bin`, the same sign | "OCEAN FORCE POINT TEMPLE" |
| This disc | Folder `desert`, prefix `DFP_` |

`GAMETEXT.bin` holds the [2001 script](Text-files.md). So the temple had changed its name by then. In the ROM the way to it went through Golden Plains, a place that is gone; now it is Cape Claw, whose link map has the shortened name "LinkJ - capeclaw 2 ocean fo".

## Leftovers

Sixteen of the 43 objects with the prefix `DFP_` are in no map, among them:

| Object | Number | Note |
| --- | --- | --- |
| `DFP_PerchSwitch`, `DFP_PerchBase` | 836, 837 | A switch with a perch, so one for a flying partner such as [Kyte](Kyte.md) (Probable) |
| `DFP_translator` | 829 | |
| `DFP_LaserBeam` | 832 | |
| `DFP_WaterHit`, `DFP_FireHit` | | |
| `DFP_SpellDoor`, `DFP_SpellDoorB` | 855, 856 | |

The folder `dfptop` also holds an old file `mod28.bin`, meant for map 0x14 "ZNot Used - Krazoa Shrine". It has no shrine in it, only a copy of the [test map](Test-maps.md) Animtest. (Proven)

## Sources

- Disc: `MAPINFO.bin`, `MAPS.bin`, `OBJECTS.bin`, `GAMETEXT.bin`, `gametext`, code of the `DFP_` objects in `main.dol`
- Map names and text in the *Dinosaur Planet* ROM of December 2000

Categories: Places, Dinosaur Planet leftovers
