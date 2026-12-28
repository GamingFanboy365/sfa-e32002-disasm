# Test maps

| Test maps | |
| --- | --- |
| Role | Maps that were made to try something out |
| Maps | 0x09 "MazeTest", 0x1A "Animtest", 0x40 "LinkK - Nik Test", 0x05 "Rolling Demo - Just In Case", 0x31 "ZNot Used - MikesLava" |
| Folders | `mazecave`, `animtest` |

Some maps on this disc were never meant for players. Two of these **test maps** still work, and they can be walked around in. What they look like was seen in emulator runs with a changed start position; how that is done is described in [unused maps in the game](https://github.com/GamingFanboy365/sfa-e32002-disasm/blob/main/docs/unused_in_game.md).

## Overview

| Map | Name | Objects | Landscape | In the game |
| --- | --- | --- | --- | --- |
| 0x09 | MazeTest | 3 | Complete | Works |
| 0x1A | Animtest | 1 | Complete | Works |
| 0x40 | LinkK - Nik Test | 4 | Only in an old form | The game stops |
| 0x05 | Rolling Demo - Just In Case | 48 | Missing | Fox falls through nothing |
| 0x31 | ZNot Used - MikesLava | 1 | That of another map | Works after a change of the folder table |

## MazeTest

A maze of dark brick walls and light stone pillars, with rock like glowing lava above and iron gratings in the floor. Fox is a coloured box, because the box is the only model in the folder `mazecave`. Two of the three objects are warp points. Warp 0x33 leads here, and a constant in the code at 0x801CEBB0 uses it.

Map number 0x09 was "Golden Plains" in the *Dinosaur Planet* ROM of December 2000. The test took the place of a level that had been dropped.

## Animtest

A flat brown-green field with low steps between rock walls that end in mid-air. Its folder is a store for more than itself:

- The folder table sends most unused maps to `animtest`. It seems to be the default. (Probable)
- By mistake it also sends map 0x38 "LinkB - Ice2Wastes" there, a passage to [SnowHorn Wastes](SnowHorn-Wastes.md) that needs the folder `linkb`. As shipped, Fox falls through white. (Tested in game)
- Its file `animtest.sqs` lists cutscenes from *Dinosaur Planet*, among them `$sabre_mindread` and `$krystal_deathbydrowning`. See [Sabre](Sabre.md) and [Krystal](Krystal.md).

## Rolling Demo - Just In Case

By its name this was a demo that runs by itself on a stand, kept as a spare. Its 48 objects are still in place: nine cutscene objects of its own (`RD_seqobj`), four [SharpClaw](SharpClaw.md) Grunts, General Scales, two `RollingTrex` (1155), two CloudRunner and a HighTop of [Dragon Rock](Dragon-Rock.md), a snow bike and a mine door. So it seems to have been a parade of the best scenes. (Objects: Proven; purpose: Probable) Its block file number, `mod10`, now belongs to MazeTest.

## Maps named after people

"Nik Test" and "MikesLava" carry first names, most likely those of the developers who used them. MikesLava has the blocks and the start position of map 0x2F, one of the [Dark Ice Mines](Dark-Ice-Mines.md) maps, and looks the same.

## Other test pieces

| Item | What it is |
| --- | --- |
| `modules/testmod.rel` | A loadable program module of 569 bytes, built for another version of the program |
| `LEVELNAMES.bin` | Has the entries "Test Room" and "animtest" |
| `SphereTest`, `CFBrickTest`, `nw_testobj`, `DR_TestWallCrac` | Test objects by their names, in no map |
| `CCTestInfotext` (492) | The exception: it is placed, in [Cape Claw](Cape-Claw.md) |

See [Unused content](Unused-content.md) for the other maps that are marked as not used.

## Sources

- Disc: `MAPINFO.bin`, `MAPS.bin`, `OBJECTS.bin`, `WARPTAB.bin`, `LEVELNAMES.bin`, `animtest.sqs`
- Runs of the disc in an emulator, see [unused maps in the game](https://github.com/GamingFanboy365/sfa-e32002-disasm/blob/main/docs/unused_in_game.md)
- Map names in the *Dinosaur Planet* ROM of December 2000

Categories: Places, Unused content
