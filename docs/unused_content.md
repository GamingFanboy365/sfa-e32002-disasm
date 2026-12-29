# Unused and leftover content

What is on the disc of the E3 2002 kiosk build (`GSAJ01`, disc name `StarFox051702_e3`) but is not read, cannot be reached, or was left behind by earlier
stages of the project. Content that comes from the Nintendo 64 game *Dinosaur Planet* is compared with that game's ROM in
[leftovers_dinosaur_planet.md](leftovers_dinosaur_planet.md); the few files that go back to Diddy Kong Racing have
[their own page](leftovers_diddy_kong_racing.md). [disc_layout.md](disc_layout.md) describes the disc as a whole, [formats.md](formats.md) the file formats.

Confidence:

- **Proven**: the data or code itself shows it, or every way the game selects the item was checked.
- **No reference found**: nothing in the data points at it and no constant in the code matches, but some values are computed at run
  time, so a rare path could have been missed.
- **Probable**: the evidence is indirect.
- **Unknown**: seen, not explained.

## Highlights

| Find | Where | Confidence |
| --- | --- | --- |
| 92 hand-drawn storyboard pictures for the CloudRunner Fortress story, with Krystal, Kyte and General Scales, from March 1999 | `STORYBOARD.bin` | Proven |
| A second, older game program with its own level menu, a different kiosk introduction and hundreds of source file names | `default.dol` | Proven |
| About 34 MB of sound, speech and program code for the Nintendo 64, listed in the file table but never asked for | `MUSIC`, `MPEG`, `SFX`, `DLLS` and others | Proven |
| 20 maps that the developers themselves named "ZNot Used"; for seven areas without a loadable landscape, an older one is still there, uncompressed | `MAPINFO.bin`, `mod*.bin` | Proven |
| 443 of 1526 object definitions that nothing places or creates, among them `BattleDroid`, `ShadowHunter`, `N64logo` and `Rarelogo` | `OBJECTS.bin` | No reference found |
| A 76-second trailer for "StarFox Adventures: Dinosaur Planet", in a file called `crap starfox.h4m`, and a 27-second film titled "Rebirth" | root folder | No reference found |
| Title cards "Sabre's Adventure" and "Krystal's Adventure" | `SCREENS.bin` | Proven that they are never drawn |
| A title picture with the subtitle "Dinosaur Planet" | `splashScreen.bin` | No reference found |

## How this was checked

Everything here can be repeated with your own disc image. The tool only reads it:

```bash
python3 tools/unused.py files
python3 tools/unused.py maps
python3 tools/unused.py objects
python3 tools/unused.py text
python3 tools/unused.py default-dol --names
python3 tools/unused.py storyboard OUT_FOLDER
```

- **Files**: the game opens most root files by number, from a table of 88 names at `0x802BBABC`. Numbers were collected from the loader's
  switch at `0x802BC52C` and from the constants passed to the loading functions. All other file names were searched in
  `main.dol` and `default.dol`.
- **Maps**: names and types in `MAPINFO.bin`, positions in the world layout `globalma.bin`, block grids in `MAPS.bin`, and the table that gives each map a folder.
- **Objects**: every placement in all maps, every constant passed to the function that sets up a new object (`0x8002DC0C`), and the
  object numbers in the sequence files. 27 of 190 creation calls compute the number.
- **Warp points**: constants passed to the warp function (`0x800558EC`) and the placement data of the two objects that warp.
- **Text**: the English text files were read for placeholders; the languages were counted text by text.
- **Pictures and films**: described only after decoding and viewing them, unless the text says otherwise.

## Files that the game does not read

The root folder holds four kinds of files:

| Group | Files | Size | Confidence |
| --- | --- | --- | --- |
| Read when the game starts | 41 | 3.1 MB | Proven |
| In the table, not read at the start. The map files among them are read from the level folders instead | 31 | 46.3 MB | Proven |
| No name in either program | 96 | 48.4 MB | No reference found |
| `mod*` map files, copies of those in the level folders | 189 | 37.4 MB | Proven |

Another 69 files end in `.changed` and hold 4 bytes each. They are markers of the build script `changed.bat`, which is on the disc too: it copies files with long names
to the 8.3 names that the program uses (`OBJSEQ2CURVE.tab` becomes `OBJSEQ2C.tab`) and deletes the marker afterwards.

### Nintendo 64 data in the table, never requested

No loading call asks for these numbers, so the files take up space only: `AUDIO`, `SFX`, `AMBIENT`, `MUSIC`, `MPEG` (each `.bin` and `.tab`),
`MUSICACT.bin`, `DLLS.bin`, `DLLS.tab` and `DLLSIMPO.bin`. The game plays sound from the `audio` and `streams` folders (the program names
`/audio/starfoxm.*`, `/audio/starfoxs.*`, `audio/midi.wad` and `/audio/data/`). The folder `musyxbin` holds older sound projects; neither program names it (No reference found). `DLLS.bin` contains 800
Nintendo 64 program modules, see [leftovers_dinosaur_planet.md](leftovers_dinosaur_planet.md).

`FONTS.bin`, `GAMETEXT.bin` and the save game templates are still loaded at the start, but no code was found that uses
them afterwards (No reference found). The kiosk build takes its text from the `gametext` folder.

### Files without a name in the program

| File | What it is | Confidence |
| --- | --- | --- |
| `STORYBOARD.bin`, `.tab`, `.ind` | 92 drawings, see [below](#storyboard) | Proven |
| `default.dol` | An older game program, see [below](#the-older-program) | Proven |
| `splashScreen.bin` | 640 x 480 picture (YUV, 2 bytes per pixel): the silver fox emblem with "STARFOX ADVENTURES" and, below it, "DINOSAUR PLANET" | Proven |
| `rebirth.thp` | Film, 640 x 480, 27 seconds, with sound: "(c)2000 Nintendo", a dark forest, a glowing blue cocoon, a walking tree with blue eyes, the title "Rebirth" in root-like letters. It is the GameCube demonstration [Rebirth](https://nintendoworldreport.com/guide/1792/gamecube-faq-spaceworld-demos) of Space World 2000 and has nothing to do with Star Fox | Proven: title, year and the tree creature agree |
| `crap starfox.h4m` | Trailer in the HVQM4 format, 320 x 240, 76 seconds, without sound, see [below](#an-older-trailer) | Proven |
| `dnt-02.tpl` | Two 256 x 256 textures. The second is a pattern of green and orange hexagons | Proven; purpose Unknown |
| `LEVELNAMES.bin`, `LEVELS.bin` | An early level list with names that no later map has: "Yeti Mountain", "Force Point 1", "Snowball Mines", "Test Room", "Intro Sequence", "Krazoa Hall" | Proven |
| `KRYSTALHELP.bin`, `TIMBERHELP.bin` | Both empty. The names point to help texts for Krystal and for Timber, the tiger of Diddy Kong Racing | Names Proven, purpose Probable |
| `animtest.sqs` | List of 18 cutscene names, written twice, among them `$sabre_mindread`, `$krystal_playcloudcall` and `$krystal_deathbydrowning` | Proven |
| `mod6.blk`, `mod6.tex` and `mod36.blk`, `mod36.tex` | Lists for the build tools: which map blocks to join, and the source names of the textures (`textures\DIMlavawallboss.rgb.bin`) | Proven |
| `swaphollow`, `thefront`, `dfpbot`, `cfrace` | The index files (`.tab`) of old level folders, joined into one file each and damaged on the way, see [formats.md](formats.md#other-tables) | Proven |
| `cfort`, `shaphol`, `snowmines3`, `trexboss`, `worldmap46` | One byte each, `1A`: the DOS end-of-file mark, left by a copy command that had nothing to join | Probable |
| `out` | A Unix `ls -l` listing of 69 files. Its newest entry is from August, the others give dates for many files, back to 6 January 1999 | Proven |
| `SAVEGAMES.bin` | Identical to `SAVEGAME.bin` | Proven |
| `TEX.bin`, `FRONTTEXT.bin`, `TRACKS.bin`, `PARTICLES.bin`, `TRIGGERS.bin`, `WEATHERTEX.bin` | See [leftovers_diddy_kong_racing.md](leftovers_diddy_kong_racing.md) | Proven |

Only one film is named in the program: `starfox.thp`, 60 seconds long.

### Maps and display in the bank `frontend`

`frontend/TEX0` has 133 yellow maps of the world of *Dinosaur Planet*, and the painted head of Fox, the stars and the bar of the status display that went with them, see [minimaps.md](minimaps.md).

### Folders

| Folder | Finding |
| --- | --- |
| `Copy of swaphol` | 18 files of an older ThornTail Hollow. Every one differs from the file in `swaphol`; the landscape file is 407168 bytes instead of 426560 |
| `swapcircle` | An older LightFoot Village: it has landscape 22, the number of that map, and the map's name on the Nintendo 64 was "SwapStone Circle". The file has 181440 bytes, against 765248 in `lightfoot` |
| `frontend` | Landscape 30, which only the map `krazchamber` uses |
| `dbay`, `dfalls` | In the program's folder table; on the disc, but empty. They fit the unused maps Diamond Bay and Discovery Falls |
| `cloudjoin` | In the program's folder table, but not on the disc |

None of the first three is in the folder table (Proven).

### Test module

`modules/testmod.rel` is a complete relocatable module of 569 bytes. The string table `dino.str` gives its name as `baddies/testmod.plf`. Its three functions print
"_prolog() called.  Zero=%d  One=%d", "epilogue called" and "Main called". To print, it calls address `0x802D73EC` of the main program, which is not
inside the code of `main.dol` or `default.dol`: it was built for a third version of the program (Proven). It looks like a test of loading
objects as separate modules (Probable).

## Storyboard

`STORYBOARD.bin` holds 92 scanned drawings of 320 x 240 pixels with 8 grey levels. In the listing `out` the file is dated
22 March 1999, 20 months before the Nintendo 64 ROM that [leftovers_dinosaur_planet.md](leftovers_dinosaur_planet.md) uses. Each sheet has a scene number and fields for action, dialogue and camera, filled in by hand.
The drawings stand in groups, and the groups are not in story order:

| Scene | What happens |
| --- | --- |
| 1 | A CloudRunner flies towards Krystal and Kyte in a canyon. A spaceship shoots it down. Dying or wounded, it tells them about General Scales and his army and sends them to Kyte's mother |
| 3 | Krystal in a passage: "Something strange is going on Kyte. General Scales doesn't have technology like this!" |
| 4 | Hidden behind a fallen arch, they watch Scales question the CloudRunner Queen about the SpellStone. She refuses; Kyte flies to her; the Queen tells Krystal to revive the Krazoa and dies. A robot stuns Krystal: "Take them away!" |
| 5 | Krystal wakes up in a cell |
| 8 | She talks to a caged, horned and spiked dinosaur, the Guardian, who has tested whether she can be trusted |
| 11 | Krystal finds Kyte in the royal chamber. The other CloudRunner is Kyte's uncle, cast out by the tribe, who now helps Scales |
| 12 | Seen through a grate: Scales and a SharpClaw talk about the treasure rooms, and about killing the uncle afterwards. A bundle of dynamite is left behind |
| 13 | Scales and the "evil uncle" meet Krystal and Kyte. Scales turns on the uncle |
| 14 | The uncle regrets, takes the dynamite and flies after Scales into a tunnel, which explodes |
| 15, 16 | Kyte: "We've collected everything, let's return to the Guardian." The Guardian sends them to the trap rooms for the SpellStone |
| 18 | Scales has survived and leads the Guardian away |

A command to show them once existed: action 14 of the trigger objects in `default.dol` (and in the *Dinosaur Planet* ROM) only prints "Storyboard disabled, please remove trigger"
(Proven for the text; that it showed these pictures is Probable).

Krystal wears a short-sleeved dress here. Parts of this dialogue
are in the Nintendo 64 text of *Dinosaur Planet* ("You coward Scales.", "You're just a fool."), so the scenes were carried on into that game (Proven for the
lines, Probable for the scenes). Format: a table of offsets; every picture is a little-endian size, the byte 09 and a deflate stream, then width, height
and 3 bits per pixel, lowest bits first.

## An older trailer

`crap starfox.h4m` is a complete trailer without sound. `tools/extract.py --only video` turns it into an AVI file. The program names only `starfox.thp` (No reference found).
What it shows (Proven, seen in the decoded film):

- The GameCube logo, then the title "StarFox Adventures: Dinosaur Planet", which also ends the film. A small Rare logo stays in the corner from then on.
- Krystal on a flying mount in the storm, and on the ship; the Arwing in space and in two flight scenes with rings and enemies.
- Fox in ThornTail Hollow, in caves, in a village on the water, at a temple with a Tyrannosaurus, against a large boss in a purple cavern, and in a shop with its keeper.
- **A different display.** Health is a row of small round emblems at the top left, with a snowflake-like emblem and a blue bar below it; the button display is smaller. The kiosk build shows
  red shields, the staff bar and a larger button display.
- **Four counters in the Arwing flight**, at the bottom right: an egg, red mushrooms and two more round pictures, each with a 0. The unused objects `ARWDinoEggColle`, `ARWMushroomColl`,
  `ARWSporeCollect` and `ARWMoonSeedColl` are four collectable things for the Arwing, too, so the counters most likely belong to them (Probable). Three empty rings and a line that shows the way
  still to go are at the top.

No date is in the file. The long title and the older display suggest that it was made before the kiosk build (Probable). It is younger than the trailer of E3 2001, which has
another display again. The one of this film was at Space World in August 2001 (Probable), see [spaceworld_2001.md](spaceworld_2001.md).

## The older program

`default.dol` is a complete earlier version of the game's program. `main.dol` never mentions it.

| | `default.dol` | `main.dol` |
| --- | --- | --- |
| Date and time stamp of the game code | 03/01/01 16:09, user `ptossell` | 28/03/02 12:19 |
| Date of the linked Dolphin system library | 22 May 2001, sound library 23 May 2001 | 17 December 2001 |
| Source file names that stand alone as a string | 247 | 3 |

The stamp dates one source file, not the whole program: with libraries of May 2001 inside, `default.dol` cannot be from January (Proven). The stamp itself fits the build tool: the newest `.changed` marker
is from the same day, 16:05 UTC.

What it shows (all Proven, from its own text and tables):

- **A kiosk menu with four levels**: ThornTail Hollow, CloudRunner Fortress, Test of Fear and Dark Ice Mines Boss, with "Press 'A' To Play Level" and
  "Press 'PAUSE' To Return".
- **An introduction to each level** by General Pepper, Peppy, ROB and Slippy. Pepper's begins "The head honchos at Nintendo have set up an exclusive E3 mission for you."
  None of these lines is in `main.dol`. The E3 2001 trailer shows Slippy's text word for word, so this is the menu of that show (Proven), see [e3_2001.md](e3_2001.md).
- **A developer menu**: "Select Map to Play", "Select savepoint", "romdef view", and a line for the code version.
- **Dialogue from the earlier story**, stored in the program itself: Krystal talks with a dying Randorn about Sabre, a wormhole and
  how they came to Dinosaur Planet.
- **Source file names** such as `TREX_Lazerwall.c`, `SHthorntail.c`, `BWlog.c` and `cfguardian.c`. More are inside longer messages: [debug_build.md](debug_build.md)
  studies this program in detail, and [source_files.md](source_files.md) lists the files.

## Title cards for two heroes

`SCREENS.bin` holds two pictures of 320 x 240 pixels, orange letters on black: "Sabre's Adventure . . ." (0) and "Krystal's Adventure . . ." (1). They are left from the time when the game had
two heroes. The kiosk build cannot show either of them:

| Step | Finding | Confidence |
| --- | --- | --- |
| Loading | `screenLoad` (`0x800E87DC`) (module `0x11`) loads a picture by number. The only call is in `WM_Galleon_draw` (`0x801F0F10`), the drawing function of the object `WM_Galleon`, and it always asks for picture 1 | Proven for calls through the module's own pointer |
| Reaching it | `WM_Galleon` is placed in no map. Only `WM_ObjCreator` creates it, and that object is itself placed in no map and created by nothing | No reference found |
| Drawing | The loader sets a "show" flag at `0x803C6FE8`, but no code reads it. The address of the picture (`0x803C6FE0`) is used only to load and free it | Proven |

Picture 0, Sabre's, is never asked for.

## Unused maps

What happens when the game is made to load these maps is in [unused_in_game.md](unused_in_game.md): 8 of the 20 "ZNot Used" maps show terrain there.

`MAPINFO.bin` names 117 maps, and the first 75 can be played areas. A map needs a place in the world layout to be entered on foot, a folder to load from, and its landscape files
(`mod<n>.zlb.bin`). Maps with a missing part:

| Map | Name in the file | In the world layout | Landscape | Objects placed |
| --- | --- | --- | --- | --- |
| 1 | ZNot Used - Front End2 | no | another map's, wrong folder | 1 |
| 3 | ZNot Used - Krazoa Palace | yes | missing | 51 |
| 5 | Rolling Demo - Just In Case | yes | other maps', wrong folder | 48 |
| 6 | ZNot Used - Discovery Falls | yes | only a stand-in: `mod12.bin` is a copy of "Animtest" | 1 |
| 15 | ZNot Used - CloudRunner - T(reasure) | no | old: `cloudtreasure/mod23.bin` | 63 |
| 17 | ZNot Used - CloudRunner - T(rapRooms) | no | missing | 1 |
| 20 | ZNot Used - Krazoa Shrine | no | only a stand-in: `dfptop/mod28.bin` is a copy of "Animtest" | 46 |
| 22 | krazchamber | no | only a stand-in: `frontend/mod30.bin` is a copy of "Animtest" | 1 |
| 24 | ZNot Used - Ice Mountain 2 | no | old: `mod32.bin` | 49 |
| 25 | ZNot Used - Ice Mountain 3 | no | partly missing | 73 |
| 30 | ZNot Used - Inside Galleon | no | old: `insidegal/mod38.bin` | 45 |
| 35 | ZNot Used - Diamond Bay | yes | old: `mod49.bin`, 402656 bytes, only in the root folder | 1 |
| 34 | Test Of Knowledge | yes | 13 of 17 blocks, but the table `gpshrine/mod43.tab` is out of date, so the game finds none of them | 126 |
| 36 | ZNot Used - EarthWalker Tem(ple) | no | `mod50` missing | 1 |
| 37 | ZNot Used - Willow Grove | yes | oldest form: 13 blocks "mod1" in `BLOCKS.bin` | 1 |
| 42 | ZNot Used - WGShrine | yes | missing | 58 |
| 45 | ZNot Used - WMinsert | no | another map's, wrong folder | 4 |
| 46, 47 | ZNot Used - DarkIce Mines - | no | another map's, wrong folder | 3, 1 |
| 49 | ZNot Used - MikesLava | no | another map's, wrong folder | 1 |
| 53 | ZNot Used - BOSS Kamerian D(ragon) | yes | missing | 1 |
| 55 | ZNot Used - Duster Cave | yes | folder `cloudjoin` missing; its `mod55` is in `linkb` | 1 |
| 57 | ZNot Used - CloudRunner2Rac(e) | yes | partly missing | 5 |
| 64 | LinkK - Nik Test | yes | old: `linklevel/mod63.bin`; `TEX0` in that folder is empty | 4 |

Names are cut off in the file; the parts in brackets come from the ROM's map list, except "Race". "Old" means that only the uncompressed `mod<n>.bin` is left. The kiosk
program asks for `mod<n>.zlb.bin`; `default.dol` still asks for `mod<n>.bin`. Packing and renaming the old files is not enough: their blocks have another layout, and the game shows
nothing of them ([tested](unused_in_game.md#the-old-terrain-files)). `mod49.bin` is older still and has no block headers.

**Stand-ins.** Six numbers have no landscape of their own: `mod5`, `mod6`, `mod12`, `mod28`, `mod30` and `mod62` as `.bin` all hold the 22 blocks of the test map "Animtest". 99 % of their triangles are also in the
`animtest/mod6.zlb.bin` that the game uses. In `BLOCKS.bin` 37 of the 55 groups are such stand-ins. The old files of maps 15, 24, 30 and 64 share no triangle with Animtest, so they are landscapes of their own (**Proven**, compared by triangles).

**Willow Grove** is the 13 blocks named "mod1" in `BLOCKS.bin`, with 2,685 different triangles (**Proven** that they are there). That "mod1" is Willow Grove comes from the
[Dinosaur Planet comparison](https://github.com/GamingFanboy365/dplanet-disasm/blob/main/docs/kiosk_leftovers.md), which found the same landscape in the ROM. The extractor writes it as `terrain/BLOCKS/mod1.glb`.

The folder of an unused map is mostly `animtest`, which seems to be the default. Two maps with ordinary names are test areas by name: 9 "MazeTest" and 26 "Animtest". Both are complete
and work in the game. Map 56 "LinkB - Ice2Wastes" is in use by its data, but the table sends it to `animtest`, where it has no terrain; with `linkb`, the folder of map 57, it loads. The entries of maps
55 to 57 seem to be mixed up (Probable).

### Older copies of the landscape files

| Files in the root folder | Compared with the level folders |
| --- | --- |
| 52 `mod<n>.zlb.bin` | All identical, block by block |
| 28 `mod<n>.lzo.bin`, packed with another method | Not one block is identical after unpacking, and most blocks are slightly larger: an earlier export of the same maps. `mod67` has 5 blocks instead of 11 |
| `mod<n>.bin`, not packed; 59 more in the level folders (20.7 MB) | Not read by the kiosk program |

### Older models

Model 0 in the unused folder `frontend` is an older Fox (Proven, seen in the extracted model). Compared with the Fox of the game, his suit is a darker green, almost teal, the vest is yellowish instead of white,
the toes of his boots are yellow, and the eyes are grey. Model 1 of `Copy of swaphol` and `cloudtreasure` already looks like the present Fox. `tools/extract.py --only models` writes all of them as glTF.

The folders `frontend`, `swapcircle`, `Copy of swaphol`, `insidegal`, `linklevel` and `cloudtreasure` hold 485 models in three older formats, see [formats.md](formats.md#models-terrain-and-animations). Nine of them use
textures that are not on the disc.

### Warp points

`WARPTAB.bin` has 128 entries. For 49 of those with a position, no constant in the code and no warp object was found (No reference found; cutscenes can warp too). The odd ones:

| Entry | Leads to | Used by |
| --- | --- | --- |
| `0x33` | MazeTest | A constant at `0x801CEBB0` |
| `0x27` | ZNot Used - WGShrine | nothing found |
| `0x5D`, `0x5E` | ZNot Used - Krazoa Palace | nothing found |
| `0x53` | Dragon Rock - Bottom | nothing found |
| `0x3C` | CloudRunner Fortress | A warp object in the unused Inside Galleon |
| `0x3D` | a point outside every map | A warp object in CloudRunner Fortress |

## Unused objects

`OBJECTS.bin` has 1526 definitions. 443 of them are placed in no map, have no number in the creation calls or tables of the code and appear in no cutscene
(No reference found). For 210 of these, the same number occurs somewhere in the settings of a placed object. Most of that will be chance,
but a chest, for example, names its contents this way; 233 do not even have that. Another 18 are placed only in maps called "Not Used". `tools/unused.py objects` prints the full list. It is a lower limit: objects that are created
only by an unused object, like `WM_Galleon` by `WM_ObjCreator`, are not in it. A selection:

| Group | Definitions |
| --- | --- |
| Enemies | `BattleDroid`, `ShadowHunter`, `SwampStrider`, `Hagabon`, `Mikaladon`, `Rachnop`, `Weevil`, `Kooshy`, `Grimble`, `SwarmBaddie`, `WispBaddie`, `GCRobotPatrolLi`, `Mammoth`, `Trex1` |
| Characters | `AnimSabre`, `Bronto`, `WCQueenEarthWal`, `AnimKingEarthWa`, `WM_dummyfox`, `DR_Geezer` |
| Logos and tests | `N64logo`, `Rarelogo`, `SphereTest`, `CFBrickTest`, `CFBrickTest2`, `nw_testobj`, `DR_TestWallCrac`, `FireFlyNotUsed` |
| Discovery Falls (`DF`) | 22 objects: cradle, pulley, turbine, moon door, cave hatches, podium, barrels, debris |
| Krazoa shrines | Doors, columns and prizes of the DF, GP, EC, CC and DB shrines |
| Warlock Mountain (`WM`) | 41 objects: planets, sun, crystal, spell book, laser beam, podiums, worm |
| Arwing levels | Collectable mushroom, spore, dinosaur egg and Moon Seed, twin ship, timed mine, ground gun, star field |
| Spells and items | `FireSpell`, `IllusionSpell`, `ProjectileSpell`, `WeaponUp`, `foodbagLarge`, five energy gems, magic dust as cutscene props |

`BattleDroid`, `SwarmBaddie`, `WispBaddie` and `WM_dummyfox` still work when they are put into a map ([tested](unused_in_game.md#objects-that-no-map-contains)).

290 of the 443 names are also in the *Dinosaur Planet* ROM.

103 code modules (DLLs) are used only by definitions of this list, for example `0xD3` (`Grimble`), `0xE1` (`Hagabon`) and `0x178` (`CFTreasRobo`). They are compiled into
the game, but no object that needs them was found.

### Code that was switched off

`main.dol` has 36 different messages of the form `<name Do>No Longer supported`, each printed by a function that does nothing else. They stand where 24 projectile and magic effects used to be (`projlightning1` to `7`,
`projenergise1` and `2`, `projtesla`, `projrobotfire`, `projquakeshock`, `projcore1` to `3` and more), and in objects such as `doorswitch`, `dfperchwitch`, `platform1`,
`laser.c` and `textblock.c` (Proven). `default.dol` does not contain this message once: the clean-up took place between the two programs.

### Triggers that were switched off

44 commands of trigger objects are still in `MAPS.bin` but are set to run "never" (Proven). The clearest one stands in a gap of the wall in CloudRunner Fortress (placement 198753) and would start [the queen's scene](e3_2001.md#where-the-queens-scene-starts), as in the recordings of E3 2001.
How a command is built: [formats.md](formats.md#commands-of-trigger-objects).

### Text numbers of the old item window

The definitions of 46 kinds of objects still hold a number of the [old item list](../wiki/github/Old-item-list.md), and the camera module still looks it up for the thing in front of Fox, but nothing draws a text with it (**Proven**). In the recordings of 2001 this was a blue window: "LARGE CRATE / Smash to open / PRESS A". Examples: `CFPickKrystalSt` 108 "FOX'S STAFF", `SH_thorntail` 88, `LargeBasket` 101, `LargeCrate` 102, `SmallBasket` 103. See [formats.md](formats.md#numbers-in-an-object-definition) and [reconstruction.md](reconstruction.md#the-window-for-things-nearby).

### A command missing from Tricky's list

Tricky has six commands with a name (messages 0x3F7 to 0x3FC), but the C-stick list at `0x8030A3B0` has only five lines. The one for "Decoy Move" (0x3FB) is missing (**Proven**), and so is its picture: a table at `0x8030A450` still
gives number 464 for it, which `TEXTABLE.bin` sends to picture 480, and no folder of 2002 has a picture 480. The old folder `insidegal` does have one in that place of the row (`TEX0`, 553): a dinosaur's head with a question mark in a bubble.
The recording of the boss level of [E3 2001](e3_2001.md) shows it in the list and in the box "active".

The command itself still works. Boss Galdon offers it in every frame of the first part of the fight (bit 2 of the commands that Tricky takes), and Tricky then runs off and draws the boss away. Only while he does that, for 780 frames, can the tail be hurt.
A player of the demo cannot choose it and has to wait: after 3600 frames, one minute, Tricky does it by himself (**Proven** in the emulator).

### Pictures of the display of 2001

The old bank `cloudtreasure/TEX0` also holds the curled line that stood below the words at the buttons (picture 400), the label "lock-on" (420), a label with "confirm" and "exit" (460) and the picture of the projectile (525). The line and the projectile are seen in the recordings of [E3 2001](e3_2001.md) (**Proven**). "lock-on" is not, so its use is **Unknown**.

### The prison key of CloudRunner Fortress

`CFPrisonKey` (definition 171) is in no level, but the code still knows it: with game bit 0x44 the guard of the dungeon does not catch Fox, and the cages take the key as an item (**Proven**). Its model, 802, survives only in the folder `darkicemines`. The lock, `CFPrisonLock`, is gone from the list of objects. In *Dinosaur Planet* the key lay beside the guard, where 2002 has Fox's staff.
The messages "Grab the key, but don't wake the Sharpclaw." (649) and "Use Prison Key" (1029) are left in `gametext/CRFort`. The recordings of [E3 2001](e3_2001.md) show the key in Fox's list.

### Slippy's silent call

In the side room of the prison of CloudRunner Fortress (see [reconstruction.md](reconstruction.md#behind-the-last-door)) Slippy calls Fox when the hole in the ceiling has been blown open: sequence 475, started by a `CFseqobject` (placement 296161) with bit 0xB0F. His head appears over the communicator for 16 seconds and moves its mouth, but there is no voice, and no message is shown. The sequence has neither a sound nor a text among its events, and `gametext/Sequences` has no file for it (**Proven**).

What he said is probably text 617 of the unread `GAMETEXT.bin`: "Sorry Fox, lost you there for a second. I'm sending you down a new piece of equipment. The hologram Projector will temporarily make you look like one of those sharpclaw guys." Only four sequences have his head at all, and in the other three (506, 508 and 1180) he is one of several speakers (**Probable**). At E3 2001 Fox already had the projector in his cell, so the rebuilt version leaves the call silent.

### Banner and icon of the save file

When the program makes its save file on a memory card, it reads the banner of the file from `opening.bnr` and four pictures of the icon with their colours from `card/foxicon1.img` to `foxicon4.img` and `card/foxicon.pal` (`savecard.c`, 0x8007E0DC, **Proven**). None of these files is on the disc, so banner and icon of the save are empty (**Proven**, read from a memory card in an emulator).

The folder `card` has eight pictures of Fox's head instead, `foxicon1` to `foxicon8`, 32 x 32 pixels in RGB5A3. The program wants pictures with 256 colours in a table. `foxicon1` is upside down, and the other seven are identical (**Proven**). With the missing files in place the program uses them as it is; [the rebuilt versions](reconstruction.md#banner-icon-and-loaders) have them.

### Older marker for a target

Object 1261, `LockIcon`, is the marker over the thing that the player has locked. In 2002 it has three models: a heart in four parts that go dark with the life of the enemy (1117), and two marks for other things (1120, 1121). The old folders
`insidegal` and `linklevel` have seven models instead, 1117 to 1123: a glassy pyramid upside down with a core in red, green, yellow, orange, purple, blue and black (**Proven**). The recordings of [E3 2001](e3_2001.md) show such a point over a SharpClaw.

### Move sets of the SharpClaw

`main.dol` has three complete lists of moves for enemies that nothing uses: `0x8030D11C`, `0x8030D40C` and `0x8030D6CC`. Each lies in front of the damage table of the third, fourth or fifth kind of SharpClaw, but those kinds use the list of the first one (Proven).
They are probably their own moves (Probable). See [structs_main.md](data/structs_main.md).

### Data without a reader

What the two programs carry but never read is listed with its content in `symbols/GSAJ01_E3/unread.tsv` and `symbols/GSAJ01_E3_DBG/unread.tsv`. In `default.dol` this includes a box of 12 triangles, a half transparent white square, four defaults of the object
editor that its table does not name, and two colours for each of the performance display's bars "ENV DRAW", "OBJHITS", "TRACK DRAW", "METER TIME", "ANIM" and "UNUSED".

## Text

Ids are those of the text files.

| Id | File | Text |
| --- | --- | --- |
| `0xF2` | FrontEnd | "Licensing Details Here." / "If required." |
| `0x2B8` | Warlock | "NOT USED ..." |
| `0x2BB` | Warlock | "Re-Write This Scene" |
| `0x3C0` | Communicator | "Zoom goggles. Work it out for yourself." |
| `0x3C1` | Communicator | "I have absolutely no idea." |
| `0x3C3` | Communicator | "(Or maybe not, I don't know. I'm just making this up as I go along.)" |
| `0x343`, `0x344`, `0x3E5` | MagicCave | "Portal Upgrade", "Ice Blast upgrade", "Ground Quake upgrade" |

The lines are Proven to be there. Whether the build can show them has not been traced (Unknown).

Languages:

| Language | Text sets | Texts | State |
| --- | --- | --- | --- |
| English | 111 | 6443 | complete |
| Japanese | 104 | 5979 | translated; 113 texts are the same as in English |
| French | 101 | 5655 | translated; 54 are the same as in English |
| German, Italian, Spanish | 63 each | 140 each | almost empty: the alphabet, single letters and a few menu words |

The counts include texts that are repeated in several files; the English files have 928 different ids.

## Streamed speech and music

`audio/data/Streams.bin` lists 594 streams, and 749 files are in the `streams` folder. The game opens streams through this list, so a file without an entry cannot be
played (Probable).

- **177 files (61 MB) have no entry**, see [data/audio.md](data/audio.md). 118 of the 177 are the scenes `TTH/th01a_gp` to `th10w_tl` in ThornTail Hollow.
  92 of the 177 have the same contents as a listed file with another name; the other 85 have no listed copy, so the game can probably not play them at all.
- 48 files in `streams/COMM` exist twice, as `01b_pe` and as `cm01b_pe`, with identical contents. Only the `cm` names are in the list.
- **Some lines have no speech at all**, such as stream 75, the freed CloudRunner in the dungeon. His words have no time marks either, so they appear only after 36 seconds, long after his scene ([more](reconstruction.md#the-hall-the-guard-and-the-key)) (Proven).
- **3 entries have no file**: `CRF/cf09f_sa`, `IM/arrive` and `LF/mommyhelp3`. For the last one, the file is there in the folder `LV`; the entry has the wrong folder name.
- `audio/data/Empty0.bin` to `Empty7.bin` are identical: 256 KB of the same random-looking characters, fillers by name (purpose Probable).
