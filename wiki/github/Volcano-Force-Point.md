# Volcano Force Point

| Volcano Force Point | |
| --- | --- |
| Role | Temple for the Fire SpellStones |
| Map | 0x04, 8 x 6 blocks, 834 placements |
| Folder | `volcano` |
| Text set | `Volcano` |
| Object prefix | `VFP` |

The **Volcano Force Point** is a temple in a volcano beyond [Moon Mountain Pass](Moon-Mountain-Pass.md). "The Fire SpellStones must be returned to this blazing temple" (message 0x3F2). Its counterpart for the Water SpellStones is the [Ocean Force Point](Ocean-Force-Point.md).

## What a Force Point is

Message 0x3F explains it when the player comes here. A Force Point is a place where magic energy is forced up from the core of the planet, so strong that it "continually attempts to break the planet apart". The ancient Krazoa placed two [SpellStones](SpellStone.md) inside each temple to absorb it. General Scales took them out, and pieces of the planet were torn away (0x52BD).

## In this build

All 34 landscape blocks are on the disc.

| Objects | Number |
| --- | --- |
| Fire pipes, lava pools, lava stars | 18, 14, 10 |
| Sulphur crystals | 12 |
| Round doors | 8 |
| [SharpClaw](SharpClaw.md) soldiers and `sharpclawGrunt` | 7, 4 |
| Places for a SpellStone | 2 |

A ring, a platform and a small door with the prefix `DFP_` are borrowed from the Ocean Force Point.

Three inscriptions guard the way: only he may pass who carries the SpellStone, who lights the Orbs of the Krazoa, and who dims their Flames (0x281A to 0x281C).

| Visit | SpellStone | Task texts | Game bit that the holder takes |
| --- | --- | --- | --- |
| First | From the [Dark Ice Mines](Dark-Ice-Mines.md) | 0x12F to 0x131 | 0x123 |
| Second | From [Walled City](Walled-City.md) | 0x172 to 0x174 | 0x83B, set when the king of the RedEye is beaten |

(Bits: Proven from the code)

## Not in any map

Twenty of the 47 objects with the prefix `VFP` are not placed. They show parts of the temple that were dropped or that only cutscenes use:

| Object | Number |
| --- | --- |
| `VFPDragHead` | 792 |
| `VFP_coreplat`, `VFP_coreplathol` | 789, 786 |
| `VFP_Ladders`, `VFP_Ladders2` | 807, 782 |
| `VFP_mocklazer`, `VFP_PitSwitch`, `VFP_stepstone`, `VFP_LiftSwitch`, `VFP_MiniFire`, `VFP_Doorlock` | |

## Compared with *Dinosaur Planet*

The ROM of December 2000 has the temple under the same name, with a map of 7 x 10 blocks and 648 objects. While its sister moved from the desert to the ocean, this one stayed where it was.

## Sources

- Disc: `MAPINFO.bin`, `MAPS.bin`, `OBJECTS.bin`, `gametext`, code of the `VFP` objects in `main.dol`
- Map data in the *Dinosaur Planet* ROM of December 2000

Categories: Places
