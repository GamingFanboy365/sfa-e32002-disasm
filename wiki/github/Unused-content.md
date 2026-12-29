# Unused content

An overview of what is on the disc but apparently not used. The full lists, with the evidence, are in the documents of the disassembly:

- [Unused content](https://github.com/GamingFanboy365/sfa-e32002-disasm/blob/main/docs/unused_content.md)
- [Leftovers of Dinosaur Planet](https://github.com/GamingFanboy365/sfa-e32002-disasm/blob/main/docs/leftovers_dinosaur_planet.md)
- [Leftovers of Diddy Kong Racing](https://github.com/GamingFanboy365/sfa-e32002-disasm/blob/main/docs/leftovers_diddy_kong_racing.md)
- [The debug build](https://github.com/GamingFanboy365/sfa-e32002-disasm/blob/main/docs/debug_build.md)

Confidence: **Proven** means that every way to select the item was checked. **No reference found** means that nothing points to it, but a rare path may have been missed. **Probable** means indirect evidence.

## Maps marked by the developers

Twenty of the 117 entries in `MAPINFO.bin` have a name that begins with "ZNot Used". (Proven; that the game never loads them was not checked here)

| State | Maps |
| --- | --- |
| Only one object | 0x01 Front End2, 0x06 Discovery Falls, 0x11 CloudRunner - T..., 0x23 Diamond Bay, 0x24 EarthWalker Tem..., 0x25 Willow Grove, 0x2F DarkIce Mines -, 0x31 MikesLava, 0x35 BOSS Kamerian D..., 0x37 Duster Cave |
| 3 to 5 objects | 0x2D WMinsert, 0x2E DarkIce Mines -, 0x39 CloudRunner2Rac... |
| 45 to 73 objects | 0x03 Krazoa Palace, 0x0F CloudRunner - T..., 0x14 Krazoa Shrine, 0x18 Ice Mountain 2, 0x19 Ice Mountain 3, 0x1E Inside Galleon, 0x2A WGShrine |

Three more are named like tests or stand-ins: 0x05 "Rolling Demo - Just In Case", 0x09 "MazeTest" and 0x1A "Animtest".

The game can be made to load any map with a changed copy of the disc image. What an emulator then shows (Proven by [tests in the running game](https://github.com/GamingFanboy365/sfa-e32002-disasm/blob/main/docs/unused_in_game.md)):

| Map | Result |
| --- | --- |
| [MazeTest](Test-maps.md) | Works: a maze of dark brick walls below glowing rock. Fox appears as a coloured box, because his model is not in the folder of this map |
| Animtest | Works: a flat field with low steps between brown rock walls |
| 0x01, 0x19, 0x2D, 0x2E, 0x2F, 0x31, 0x37, 0x39 of the "ZNot Used" maps | Show terrain when they are pointed to the right level folder. All of it belongs to maps that are still used |
| The other 12 "ZNot Used" maps and 0x05 | Fox falls through empty space, or the game stops: their terrain is missing or in an older format |
| 0x22 "Test Of Knowledge" | On the disc, but its block table is out of date and Fox falls through the floor. With a corrected table the shrine appears and can be explored |

The landscape of Willow Grove still exists in `BLOCKS.bin`, in an old form that the game cannot use. The old files for Discovery Falls (0x06), Krazoa Shrine (0x14) and "krazchamber" (0x16) hold no lost area: all three are copies of Animtest. (Proven by comparing the triangles; the name Willow Grove comes from the same landscape in Dinosaur Planet)

## Names from Dinosaur Planet

| Item | Article |
| --- | --- |
| Player object called `Sabre` | [Sabre](Sabre.md) |
| Dialogue between Krystal and Randorn in the debug executable | [Randorn](Randorn.md) |
| Kyte's objects and cutscenes | [Kyte](Kyte.md) |
| Pictures "Sabre's Adventure" and "Krystal's Adventure" | [Title cards](Title-cards.md) |
| SwapStone Hollow, SwapStone Circle | [ThornTail Hollow](ThornTail-Hollow.md) |
| Snowball Mines | [Dark Ice Mines](Dark-Ice-Mines.md) |

`LEVELNAMES.bin` is a list of older level names, among them "Yeti Mountain", "Discovery Falls", "Golden Plains" and "Test Room". Most come with the word "Japanese" in place of a translation. Neither executable contains the file's name. (No reference found)

## Files

| File | What it is | Confidence |
| --- | --- | --- |
| `STORYBOARD.bin` | 92 drawn sheets, see [Storyboards](Storyboards.md) | Proven |
| `crap starfox.h4m` | A 76-second trailer without sound for "StarFox Adventures: Dinosaur Planet". It shows an older display, and four counters for things that the [Arwing](Arwing-levels.md) collects | [Film](Films.md) Proven, use: no reference found |
| `default.dol` | An older program, see [Debug executable](Debug-executable.md) | No reference found |
| `KRYSTALHELP.bin`, `TIMBERHELP.bin` | Empty files. Timber is a character of *Diddy Kong Racing* | No reference found |
| `out` | A developer's directory listing probably from the year 2000 | No reference found |
| `Copy of swaphol`, `swapcircle` | Level folders whose names are in neither executable | No reference found |

## The save file without a face

The kiosk build can make a save file on a memory card, and its program looks for a banner (`opening.bnr`) and an animated icon (`card/foxicon1.img` to `foxicon4.img`) to go with it. None of these files is on the disc, so the save shows nothing. (Proven) What the disc does have is a folder `card` with eight pictures of [Fox's](Fox-McCloud.md) head in a format that the program cannot use. Seven of them are identical, and one is upside down. (Proven)

## Text

Message 0x3C3 describes a Krazoa Spirit as "Collected on DarkIce Mines." and goes on: "(Or maybe not, I don't know. I'm just making this up as I go along.)" It is plainly a placeholder. Whether the build can show it is unknown.

## Objects

Of the 1526 object definitions, 802 are placed in at least one map. The other 724 are not all unused, because code and cutscenes create many of them. Examples are in the articles [SharpClaw](SharpClaw.md) (`sharpclawShadow`), [Scarab](Scarab.md) (`WM_MediumScarab`) and [Dark Ice Mines](Dark-Ice-Mines.md) (`DIM2SilverKey`).

The unused level folder `frontend` holds an older model of [Fox McCloud](Fox-McCloud.md): a darker, almost teal suit, a yellowish vest and yellow toes on his boots. (Proven, seen in the extracted model)

`BattleDroid` is an [enemy](Enemies.md) that no map contains. Put into a map, it still works: a big dark machine, folded up like a beetle at first, that stands up on jointed legs and raises a segmented tail with two blades. `SwarmBaddie` (a swarm of black dots), `WispBaddie` (a cloud of small red lights) and `WM_dummyfox` (a second Fox, who stands still) work, too. (Proven, tested in the running game)

## Sources

- Disc: `MAPINFO.bin`, `MAPS.bin`, `OBJECTS.bin`, `LEVELNAMES.bin`, `gametext`, strings of both executables

Categories: Unused content
