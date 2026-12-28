# Leftovers from Dinosaur Planet

Star Fox Adventures started as *Dinosaur Planet* for the Nintendo 64. The kiosk disc still carries a large part of that version's data. This page compares the disc
with a ROM of the unreleased Nintendo 64 game that has the time stamp `01/12/00 09:19` and the internal name `DINO PLANET`. The stamp is read as 1 December 2000: the
same field in the kiosk program is `28/03/02`, which can only be day, month, year.

Repeat it with your own files:

```bash
python3 tools/unused.py dinosaur-planet --rom ROM.z64
```

The ROM has a table of 74 files at `0xA4970`; their data starts at `0xA4AA0`. The table has no names, but the order is the same as that of the file names in the kiosk
program, with four extra files, and the contents confirm it. Confidence levels are those of [unused_content.md](unused_content.md).

## Highlights

| Find | Confidence |
| --- | --- |
| Music and ambient sound banks, light effects, sky animation: identical to the ROM | Proven |
| All 1033 speech clips of the ROM, and four new ones: 669, 670, 748 and 749 | Proven |
| 800 Nintendo 64 program modules, against 796 in the ROM. 718 have the same code; the others are from a later state than the ROM | Same code Proven, later state Probable |
| 768 of 1258 object names are still in use | Proven |
| Map numbers were kept, so the old name of nearly every place is known | Proven |

## File by file

"Same" means the share of the disc's file that is also in the ROM's file. Sizes differ slightly because the disc pads its files.

| State | Files |
| --- | --- |
| Identical | `MUSIC`, `AMBIENT`, `SKYANIM` (`.bin` and `.tab`), `LACTIONS.bin`, `SCREENS.tab`, `VOXOBJ.tab`, `SAVEGAMES.tab` |
| 95 to 99 % the same | `AUDIO.bin`, `SFX.bin`, `ANIMCURVES.bin`, `CAMACTIONS.bin`, `WEAPONDATA.bin`, `ENVFXACTIONS.bin`, `MAPSETUP.tab`, `MUSICACTIONS.bin` |
| Partly the same | `DLLS.bin` 93 %, `MODLINES.bin` 82 %, `SAVEGAMES.bin` 80 %, `TABLES.bin` 70 %, `AMAP.BIN` and `OBJEVENTS.bin` 38 %, `GAMETEXT.bin` 25 %, `HITS.bin` 22 % |
| New contents, same purpose | `TEX0`, `TEX1`, `MODELS`, `BLOCKS`, `ANIM`, `MODANIM`, `OBJSEQ`, `OBJECTS`, `OBJINDEX`, `MAPS`, `WARPTAB`, `BITTABLE`, `SCREENS.bin`, `OBJHITS.bin`, `globalmap.bin` |

Pictures, models and animations were converted for the GameCube, so none of the bytes match; this comparison does not tell how much of the artwork is
the same. The files with the most agreement are those the kiosk program does not read, or reads under the short name of a newer copy.

### Speech

`MPEG.bin` holds the recorded speech of the Nintendo 64 version. Every one of the ROM's 1033 clips is on the disc, byte for byte. Clips 669, 670, 748 and 749 are only on the disc. What
is said in them has not been written down yet.

### Program modules

`DLLS.bin` contains the game's code for the Nintendo 64 processor in separate modules, one for each kind of object, menu or effect. The GameCube cannot run it.

| | Modules |
| --- | --- |
| In the ROM | 796 |
| On the disc | 800 |
| Code identical byte for byte | 663 |
| Identical apart from addresses (includes the 663) | 718 |
| New or changed on the disc | 82 |
| In the ROM, no equal on the disc | 78 |

41 messages occur only in the disc's modules, for example "aiL2_MainEngageStackControl", "DBSTEALERWORM: state stack overflow", "HAS BALL", "Sending Out A Sand Thief" and
"FREE EGGS". All 41 are also in `default.dol`, the older GameCube program on the disc, and only one of them is anywhere in the ROM. The three messages that
only the ROM's modules have are in neither GameCube program. So work on the Nintendo 64 version went on after 1 December 2000, and
these modules are a later state of it (Probable). The date stamps of the build tool on the disc, `.changed`, end on 3 January 2001, see [disc_layout.md](disc_layout.md).

## Maps

The map list kept its numbers. Where a place was renamed or replaced, the number shows what it was. The ROM has 98 maps, the disc 117. Names are given as they are in the files.

| No. | Dinosaur Planet | Kiosk disc |
| --- | --- | --- |
| 0 | Front End | Ship Battle |
| 6 | Discovery Falls | ZNot Used - Discovery Falls |
| 7, 8 | SwapStone Hollow, SwapStone Hollow 2 | ThornTail Hollow, ThornTail Hollow - Undergro |
| 9 | Golden Plains | MazeTest |
| 10 | Northern Wastes | SnowHorn Wastes |
| 11 | Warlock Mountain | Krazoa Palace |
| 14 | SwapStone Circle | LightFoot Village |
| 21, 50 | Desert Force Point Bottom, Top | Ocean Force Point - Bottom, Top |
| 28 | BOSS Galdon DIM3 | BOSS DarkIce |
| 31 | DFShrine | Test Of Combat |
| 32 | MMShrine | Test Of Fear |
| 33 | ECShrine | Test Of Skill |
| 34 | GPShrine | Test Of Knowledge |
| 38 | BlackWater Canyon | ArWing Level - Andross |
| 39 | DBShrine | Test Of Strength |
| 40 | NWShrine | BOSS Scales |
| 41 | CCShrine | World Map |
| 51 | Swap Store | Shop |
| 35, 36, 37 | Diamond Bay, EarthWalker Temple, Willow Grove | ZNot Used, each |
| 42 | WGShrine | ZNot Used - WGShrine |
| 53 | BOSS Kamerian Dragon | ZNot Used - BOSS Kamerian D |
| 55 | dfpodium | ZNot Used - Duster Cave |
| 56 to 74 | Large movable parts such as `cfgalleon`, `nwtreebridge` and `dimcannon` | Arwing levels, Great Fox, and the links between areas |

The shrine names explain a number of folder names on the disc: `mmshrine` is the Test Of Fear, because the shrine belonged to Moon Mountain. What is left of the unused maps is listed in
[unused_content.md](unused_content.md#unused-maps).

## Objects

The ROM has 1269 object definitions with 1258 names, the disc 1526 with 1498. 768 names are in both.

**Only in the ROM (490 names).** The biggest groups:

| Prefix | Place | Examples |
| --- | --- | --- |
| `CC` | CapeClaw | `CCsandwormBoss`, `CCguardgiving`, `CCkrazoaTablet`, `CCsettlementroo` |
| `WL` | Warlock Mountain | `WL_Galleon`, `WL_Planet`, `WL_LevelControl`. All 35 return on the disc with the prefix `WM` |
| `DB` | Diamond Bay | `DBMagicBridge`, `DB_fruittree`, `DBSupShield`, `DBshooterball` |
| `NW` | Northern Wastes | `NWguardiandaugh`, `NWmammothhelp`, `NWgeyser`, `NWboulder` |
| `SH` | SwapStone Hollow | `SHswapstone`, `SHqueenearthwal`, `SHkillermushroo` |
| `WG` | Willow Grove | `WG_Triffid`, `WG_PollenCannon`, `WGkameriaBelt`, `WGsunDial` |
| `GP` | Golden Plains | `GP_LevelControl`, `GPBoneHead`, `GP_ChimneySwipe` |
| `Kam` | Kamerian Dragon | `KamerianBoss`, `KamerianAcid`, `KamerianFlame` |
| none | Characters, enemies, items | `Kyte`, `KrystalArms`, `SabreArms`, `WM_Wizard`, `Lunaimar`, `Scorpion`, `VampireBat`, `Nurse`, `Caictua`, and 22 kinds of food bag |

**Only on the disc (730 names).** Mostly the Arwing and Andross levels (`ARW`, `AND`), the Star Fox crew (`AnimFox`, `Animpeppy`, `AnimFalco`, `Animrob`), the Great Fox (`GF`), the world
map (`WORLD`), the links between areas (`LINK`), skies, and new plants and pick-ups.

**Still defined, but unused.** 290 of the 443 definitions that nothing on the disc places or creates have a name from the ROM. Among them are `AnimSabre`, `N64logo` and all the machines
of Discovery Falls (No reference found, see [unused_content.md](unused_content.md#unused-objects)).

## Text

`GAMETEXT.bin` is the text file of the Nintendo 64 version. The kiosk game loads it but takes its text from the `gametext` folder. 1220 lines are in both; 738 are only on the disc and 735 only in the ROM.
The disc's copy is a mixture of two stories:

- The older one: "WIZARD RANDORN| Sabre's father", "Krystal's friend, Sabre, is on the other side of the planet.", "I think you'll make a wonderful queen Kyte,"
- The newer one: "I am Fox McCloud, Royal Knight of the Lylat System.", "You must be Fox, Randorn spoke very highly of you.", "climb aboard your Arwing, pilot!"

The `gametext` folder has no line with Sabre, Randorn or Kyte. Krystal is in nine of its texts. Drakor is left in one, as an entry in a list: "Defeated Drakor" (id `0x191`). All Proven, for the English files.

The older program `default.dol` has a conversation between Krystal and Randorn stored in its code, see [unused_content.md](unused_content.md#the-older-program).

## Not checked yet

- How many pictures, models and animations show the same thing before and after the conversion.
- Whether the voice clips of the Nintendo 64 return in the `streams` folder.
- Lines and names in the other languages of the ROM.
