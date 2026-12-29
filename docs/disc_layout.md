# Disc layout

What is on the disc of `GSAJ01_E3`, file by file, and what the two executables know about. List or extract it from your own image with `tools/disc.py`:

```bash
python3 tools/disc.py list
```

The inner structure of the files is in [formats.md](formats.md). Tables of the contents: [objects](data/objects.md), [maps](data/maps.md), [text](data/text.md),
[audio](data/audio.md).

How sure a statement is:

- **Proven**: can be read directly from the code or data.
- **No reference found**: the name appears in neither executable. Strong, but a name can also be put together at run time.
- **Probable**: fits all the evidence, but one link is missing.

## Overview

2914 files, 841 MB. Only 2242 of them have different contents; the copies take 62 MB.

| Folder | Files | MB | What it is | Used by `main.dol` |
|---|---|---|---|---|
| (root) | 427 | 228.0 | Tables of the whole game, two movies, a debug executable, and many leftovers | in part, see below |
| 52 level folders with current terrain files | 1033 | 171.9 | Models, textures, animations and terrain of one level | yes, table at `802BBDF0` |
| `cloudtreasure`, `insidegal`, `linklevel` | 18 each | 18.5 | Level folders without current terrain files, see [Old level folders](#old-level-folders) | named, but the terrain cannot be loaded |
| `frontend`, `swapcircle`, `Copy of swaphol` | 50 | 16.7 | Old level folders | **No reference found** |
| `audio` | 20 | 18.7 | Sound effects, songs, and the lists that number songs, sounds and streams | yes |
| `streams` | 749 | 332.1 | Speech and music that is played straight from the disc | yes, through `audio/data/Streams.bin` |
| `gametext` | 511 | 35.4 | Text with its own font pictures, in six languages | yes |
| `card` | 8 | 0.02 | Fox icons, 32 x 32 pixels, for memory card files | `main.dol` asks for other files in this folder, see [unused_content.md](unused_content.md#banner-and-icon-of-the-save-file) |
| `modules` | 2 | 0.001 | `testmod.rel`, one small loadable module, and a list that names it | **No reference found** |
| `musyxbin` | 60 | 16.5 | Earlier sound projects with C headers that name every sound | **No reference found** |

`sys/main.dol` is what the disc boots. `default.dol` in the root is a leftover debug build of the same game; it is disassembled as its own version in this repository.

## The file table

`main.dol` has a table of 88 file names at `802BBABC`. Code refers to a file by its place in the table (**Proven**).

- `loaderLoadFile` (`0x8001EA50`) loads a whole file, `fileReadPart` (`0x8004A7E4`) reads part of one, `fileGetSize` (`0x8004A7AC`) gives its size.
- The model, terrain, animation, texture, voxel and curve files are in the table twice, so two levels can be in memory together (**Probable**).
- `CACHEFON.bin`, in the table twice, is not on the disc.
- `default.dol` has the same table at `802EF02C` with 80 names. `TEXPRE`, `PREANIM` and the second `VOXMAP` and `ANIMCURV` are missing there, so they are newer than it.
- Being in the table does not prove that a file is used: the table still has entries from the Nintendo 64 version of the project.

| Files in the table | Contents |
|---|---|
| `AUDIO`, `SFX`, `AMBIENT`, `MUSIC`, `MPEG` (`.bin` and `.tab`) | Sound banks of the Nintendo 64 version, 31 MB. The game plays its sound from `audio/` and `streams/` |
| `MUSICACT.bin`, `LACTIONS.bin`, `CAMACTIO.bin`, `ENVFXACT.bin` | Numbered settings for music, lights (Probable), camera and weather effects |
| `ANIM`, `AMAP`, `MODANIM`, `PREANIM` | Animations and the lists that tie them to models |
| `ANIMCURV`, `OBJSEQ`, `OBJSEQ2C.tab` | Sequences (cutscenes) and their curves |
| `MODELS`, `MODELIND.bin`, `MODLINES` | Models, translation of model numbers, collision lines (Probable) |
| `TEX0`, `TEX1`, `TEXPRE`, `TEXTABLE.bin` | Textures and the translation of texture numbers |
| `BLOCKS`, `TRKBLK.tab`, `HITS` | Terrain blocks in the old single-file form, first block of every `mod` file, collision lines of the blocks (Probable) |
| `MAPS`, `MAPINFO.bin`, `globalma.bin`, `WARPTAB.bin`, `VOXMAP`, `VOXOBJ` | Maps with their objects, their names, the world map, warps, path finding grids |
| `OBJECTS`, `OBJINDEX.bin`, `OBJEVENT.bin`, `OBJHITS.bin`, `WEAPONDA.bin` | Object definitions and what belongs to them |
| `BITTABLE.bin`, `SAVEGAME` | Progress variables, saved games |
| `FONTS.bin`, `GAMETEXT`, `SCREENS`, `TABLES` | Font, text of the Nintendo 64 version, full-screen pictures, small tables |
| `DLLS`, `DLLSIMPO.bin` | Code modules for the MIPS processor of the Nintendo 64. The GameCube cannot run them |

`SCREENS.bin` has two full-screen pictures with the words "Sabre's Adventure..." and "Krystal's Adventure...", from the time when the game had two heroes. The function
that shows a picture, `screenLoad` (`0x800E87DC`), is still in `main.dol` and is reached through a table of functions. Only an object that is placed nowhere
calls it, and the picture is never drawn; see [Title cards for two heroes](unused_content.md#title-cards-for-two-heroes) (**Proven** that it is not drawn).

Outside the table, `main.dol` names `starfox.thp` (the movie), and the paths of the level, `audio`, `gametext` and `streams` files.

## Level folders

The table at `802BBDF0` has 73 folder names, the one at `802BBF14` gives the folder of maps 0 to 74, and the one at `802BC040` gives some folders a parent
(**Proven**). Everything else uses `animtest`. [data/maps.md](data/maps.md) has the folder of every map.

- `dfalls` and `dbay` are in the table and on the disc, but the folders are empty. `cloudjoin` is in the table only. The two empty ones fit two maps that are marked as not used, Discovery Falls and Diamond Bay.
- `default.dol` has 55 folder names. The folders for the Arwing levels and `linka` to `linkj`, among others, came later.

Files in a level folder:

| File | Contents |
|---|---|
| `TEX0`, `TEX1`, `MODELS`, `ANIM`, `ANIMCURV`, `VOXMAP`, `OBJSEQ`, `OBJSEQ2C`, `MODELIND` | The same as the root files of that name, with only what the level needs. The numbering is that of the whole game |
| `mod<N>.zlb.bin`, `mod<N>.tab` | Terrain blocks, zlib. This is the pair `main.dol` loads |
| `mod<N>.bin` | The same, not compressed. This is what `default.dol` loads |
| `mod<N>.lzo.bin` | An older version, compressed with LZO. **No reference found**, and the `.tab` files do not fit them |

### Old level folders

Folders and maps where the pieces do not fit together. All follow from the tables; what the running game does with them has not been tested.

| Folder | Finding | Evidence |
|---|---|---|
| `cloudtreasure`, `insidegal`, `linklevel` | No packed terrain (`.zlb.bin` or `.lzo.bin`), only one unpacked `mod<N>.bin` each. The terrain of map 15 (CloudRunner - Treasure), 30 (Inside Galleon) and 64 (LinkK) cannot be loaded | **Proven** |
| `Copy of swaphol` | An old copy of the ThornTail Hollow folder, with the same terrain number, 13 (`mod13`). The name is in neither executable | **No reference found** |
| `swapcircle` | An old LightFoot Village folder: its only terrain file is `mod22`, the number of `lightfoot`. The name is in neither executable | **No reference found** |
| `frontend` | Old textures and models of the title screen, an older status display and [133 maps of the old world](minimaps.md). The folder table has `gamefront` instead | **Proven** |
| `gpshrine` | `mod43.tab` starts at block 956, but `TRKBLK.tab` says 998, so the terrain of the Test Of Knowledge is not found by its number | **Probable** that the map does not load properly |
| `linkb` | The folder has the blocks of map 56, LinkB, but the table gives it to map 57 and sends map 56 to `animtest` | **Proven** |

1383 of the 3772 different textures on the disc are only in these six folders. They are earlier versions: menu icons and small maps that were redrawn, a wooden
sign that is lettered as a SharpClaw warning, and a texture of a white GameCube memory card for development use.

## Root files nobody names

Neither executable has these names (**No reference found**), unless noted.

### Leftovers of the asset tools

| File | What it is |
|---|---|
| `*.changed` (69) | Four bytes each: a Unix time, from July 2000 to 3 January 2001. They mark when a data file last changed |
| `changed.bat` | Deletes the `.changed` files and copies files with long names to names of eight letters |
| `out` | Listing of a developer's folder with the data files, from August 2000. It dates many leftovers, see below |
| `mod<N>.tex`, `mod<N>.blk` | For some terrain files, the names of the source files of textures and blocks |
| `ANIM.INDEX`, `NEWANIM.*`, `ANIMCURVES.map`, `OBJGROUPS.map`, `MAPSETUP.ind` | Indexes made by the tools |
| `animtest.sqs`, `SeqsCat.sqs` | List of sequence names; the second is empty |
| `DB_*` (5) | Textures and sprites for a debug display (Probable, from the name) |
| `cfort`, `shaphol`, `snowmines3`, `trexboss`, `worldmap46` | One byte each |
| `cfrace`, `swaphollow`, `thefront`, `dfpbot` | The index files of old level folders, joined into one file each, see [formats.md](formats.md#other-tables) |

`out` gives the last change of each file. Files of the current year have no year in such a listing; the newest is from 7 August, and others are from September
1999, so the listing was made in 2000 (**Probable**). The old files in it:

| Last change | Files |
|---|---|
| 6 January 1999 | `TEX.bin`, `FRONTTEXT.bin`, `TRACKS.bin`, `WEATHERTEX.bin`, `ANIM.bin`, `NEWANIM.BIN`, `OBJFSAS.bin`, `BLKEXTRA.bin` |
| 22 to 24 February 1999 | `PARTICLES.bin`, `TRIGGERS.bin`, `PARTSPRITES.bin`, `FRONT.bin`, `PAL.bin`, `INCLUDE.bin` |
| 21 to 22 March 1999 | `LEVELNAMES.bin`, `LEVELS.bin`, `STORYBOARD.bin` |
| 22 July 1999 | `INSTRUMENTS.bin` |
| 2 to 27 September 1999 | `CAMANIMS.bin`, `SFXEVENTS.bin`, `KRYSTALHELP.bin`, `TIMBERHELP.bin` |

### Long names and their short copies

The executables read names of eight letters. `changed.bat` shows the copying, so the long name is the original (**Proven**). Only one pair is still equal, so
the two files of a pair come from different times.

| Read by the game | Bytes | Long name | Bytes | Same contents |
|---|---|---|---|---|
| `ANIMCURV.bin` | 60000 | `ANIMCURVES.bin` | 1362848 | no: the long file has the curves of all levels |
| `ANIMCURV.tab` | 22816 | `ANIMCURVES.tab` | 62144 | no |
| `CAMACTIO.bin` | 2048 | `CAMACTIONS.bin` | 2048 | no |
| `DLLSIMPO.bin` | 2112 | `DLLSIMPORTTAB.bin` | 2368 | no |
| `ENVFXACT.bin` | 98304 | `ENVFXACTIONS.bin` | 98304 | no |
| `MUSICACT.bin` | 16384 | `MUSICACTIONS.bin` | 16384 | no |
| `OBJEVENT.bin` | 9184 | `OBJEVENTS.bin` | 4384 | no |
| `OBJSEQ2C.tab` | 2784 | `OBJSEQ2CURVE.tab` | 4128 | no |
| `SAVEGAME.bin` | 6144 | `SAVEGAMES.bin` | 6144 | yes |
| `SAVEGAME.tab` | 32 | `SAVEGAMES.tab` | 64 | no |
| `WEAPONDA.bin` | 51264 | `WEAPONDATA.bin` | 11840 | no |
| `globalma.bin` | 768 | `globalmap.bin` | 608 | no: an earlier world map, compared in [data/maps.md](data/maps.md#an-earlier-world-map) |
| `CFONTSTA.bin`, `CFONTSTE.bin` | 0 | `CACHEFONTSTAB.bin`, `CACHEFONTSTEX.bin` | 0 | empty; the executables ask for `CACHEFON.bin` |

### Old data

| File | What it is |
|---|---|
| `mod<N>.*` in the root | Copies of the terrain files. All 52 `.zlb.bin` files and 27 of the 28 `.lzo.bin` files are identical to files in the level folders; most of the unpacked `.bin` files and lists differ. The game looks in the level folders |
| `OBJECTS.bin2`, `TABLES.bin2` | Older versions of the files without the `2` |
| `LEVELNAMES`, `LEVELS`, `MAPTOLEV.tab`, `MAPSETUP.tab`, `OBJMAPS.tab` | Level system from before `MAPINFO.bin` and `MAPS.bin`. [Old level names](data/maps.md#old-level-names) |
| `TEX`, `FRONTTEXT`, `TRACKS`, `PARTICLES`, `TRIGGERS`, `WEATHERTEX.bin` | Files from *Diddy Kong Racing*, see [Diddy Kong Racing leftovers](leftovers_diddy_kong_racing.md) and the [Diddy Kong Racing disassembly](https://github.com/GamingFanboy365/dkr64-disasm) |
| `CAMANIMS`, `CHAPBITS.bin`, `INCLUDE`, `LEMMINGDLLS.tab`, `OBJFSAS`, `SFXACTIONS.bin`, `SFXEVENTS`, `SFXINDEX.tab`, `SKYANIM`, `SPRITES`, `SPRTABLE.bin`, `STORYBOARD`, `BLKEXTRA.bin` | Not decoded. File types that this build no longer names |
| `CACHEFONTS*`, `KRYSTALHELP.bin`, `TIMBERHELP.bin`, `OBJGROUPS.bin`, `PAL.bin`, `BIN` | Empty. `FRONT.bin`, `INSTRUMENTS.bin` and `PARTSPRITES.bin` have two bytes |

### Movies and pictures

| File | What it is |
|---|---|
| `starfox.thp` | The movie `main.dol` plays |
| `rebirth.thp` | A second THP movie |
| `crap starfox.h4m` | A movie in the older HVQM4 1.3 format, 320 x 240, without sound |
| `splashScreen.bin` | The title logo, 640 x 480 pixels, Y'CbCr 4:2:2, the format of the GameCube frame buffer |
| `dnt-02.tpl` | GameCube texture file with two 256 x 256 pictures; the first is a pattern of grey hexagons |

## Leftovers in the folders

| File | What it is | Evidence |
|---|---|---|
| `streams/`: 177 files | Not in the stream list, so they have no number to be played by. 92 are copies of listed streams under another name; 85 are found nowhere else | **No reference found**; [data/audio.md](data/audio.md#files-not-in-the-list) |
| `gametext/Boot/<Language>.c.new` | C source of the start-up text, with a comment for every field of the format | **Proven** |
| `musyxbin/starfox/starfox.h` | Names of 854 sound effects of an earlier project. Its second line dates it "2/1/2001" | **Proven** |
| `musyxbin/`: 44 `.son` files | Songs of an earlier stage, with file names | **Proven** |
| `modules/testmod.rel`, `modules/dino.str` | A test of loadable modules. The list gives the original file as `baddies/testmod.plf` | **Proven** |
| `audio/data/Empty0.bin` to `Empty7.bin` | 256 KB each | **Proven** |

`default.dol` asks for `/audio/starfox.poo` and other names that are not on the disc, so it needs an earlier arrangement of the files.
