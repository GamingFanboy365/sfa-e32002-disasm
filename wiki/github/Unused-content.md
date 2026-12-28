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

Three more are named like tests or stand-ins: 0x05 "Rolling Demo - Just In Case", 0x09 "MazeTest" and 0x1A "Animtest". Whether they can be reached was not checked here.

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
| `default.dol` | An older program, see [Debug executable](Debug-executable.md) | No reference found |
| `KRYSTALHELP.bin`, `TIMBERHELP.bin` | Empty files. Timber is a character of *Diddy Kong Racing* | No reference found |
| `out` | A developer's directory listing probably from the year 2000 | No reference found |
| `Copy of swaphol`, `swapcircle` | Level folders whose names are in neither executable | No reference found |

## Text

Message 0x3C3 describes a Krazoa Spirit as "Collected on DarkIce Mines." and goes on: "(Or maybe not, I don't know. I'm just making this up as I go along.)" It is plainly a placeholder. Whether the build can show it is unknown.

## Objects

Of the 1526 object definitions, 802 are placed in at least one map. The other 724 are not all unused, because code and cutscenes create many of them. Examples are in the articles [SharpClaw](SharpClaw.md) (`sharpclawShadow`), [Scarab](Scarab.md) (`WM_MediumScarab`) and [Dark Ice Mines](Dark-Ice-Mines.md) (`DIM2SilverKey`).

## Sources

- Disc: `MAPINFO.bin`, `MAPS.bin`, `OBJECTS.bin`, `LEVELNAMES.bin`, `gametext`, strings of both executables

Categories: Unused content
