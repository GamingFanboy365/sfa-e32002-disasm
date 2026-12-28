# Star Fox Adventures E3 2002 wiki

Articles about what is inside the E3 2002 kiosk build of *Star Fox Adventures* (GameCube, disc title `08 2002.05.17 E3_2002_StarFox`,
game ID `GSAJ01`). Every article is about **this build**: its objects, maps, text and code. The released game can differ, and the
articles do not describe it unless they say so.

The text of this wiki is [CC0 1.0](https://github.com/GamingFanboy365/sfa-e32002-disasm/blob/main/LICENSE). It comes with a matching [disassembly](https://github.com/GamingFanboy365/sfa-e32002-disasm/blob/main/README.md) of both executables on the disc.

## Characters

| Article | In one line |
| --- | --- |
| [Fox McCloud](Fox-McCloud.md) | The player character, drawn by a model that objects named "Sabre" also use |
| [Krystal](Krystal.md) | Playable on General Scales' galleon; still has her own player object |
| [Sabre](Sabre.md) | A hero of *Dinosaur Planet* whose name is still on the player object |
| [Tricky](Tricky.md) | Fox's EarthWalker sidekick |
| [Kyte](Kyte.md) | Krystal's companion in *Dinosaur Planet*, and what is left of her |
| [Randorn](Randorn.md) | The wizard of *Dinosaur Planet*, named only in leftovers |
| [Peppy, Slippy and ROB](Peppy-Slippy-and-ROB.md) | The Great Fox crew and the communicator |
| [General Scales](General-Scales.md) | Ruler of the SharpClaw, his objects, cutscenes and voice files |
| [SharpClaw](SharpClaw.md) | The army of General Scales; five kinds are placed in maps |
| [ThornTail](ThornTail.md) | The tribe of ThornTail Hollow |
| [Queen CloudRunner](Queen-CloudRunner.md) | Queen of the fortress, "Kyte's mum" in the files |
| [WarpStone](WarpStone.md) | The talking stone of ThornTail Hollow; still called SwapStone in the files |

## Places

| Article | In one line |
| --- | --- |
| [ThornTail Hollow](ThornTail-Hollow.md) | The hub, called `swaphol` inside the files |
| [Dark Ice Mines](Dark-Ice-Mines.md) | Two mine maps and a boss arena |
| [CloudRunner Fortress](CloudRunner-Fortress.md) | Fortress, dungeon, race, and two parts marked as not used |
| [Krazoa Palace](Krazoa-Palace.md) | Home of the Spirits, called Warlock Mountain in *Dinosaur Planet* |
| [Ice Mountain](Ice-Mountain.md) | Snow bike race and prison; a chapter of the demo |
| [Arwing levels](Arwing-levels.md) | Five flights through gold rings, and the fight with Andross |

## Items

| Article | In one line |
| --- | --- |
| [Scarab](Scarab.md) | The currency, with values and bag sizes read from the code |
| [Arwing](Arwing.md) | Fox's ship, flying and landed, with values read from the code |
| [Staff](Staff.md) | Krystal's weapon, its upgrades and what it works on |

## The build

| Article | In one line |
| --- | --- |
| [Game Front](Game-Front.md) | Title screen, options and chapter list |
| [Unused content](Unused-content.md) | Short overview with links to the detailed documents |
| [Storyboards](Storyboards.md) | 92 drawn sheets from March 1999 |
| [Title cards](Title-cards.md) | "Sabre's Adventure" and "Krystal's Adventure" |
| [E3 2001 version](E3-2001-version.md) | What visitors saw a year earlier, and what is left of it on this disc |
| [Space World 2001 version](Space-World-2001-version.md) | The version of August 2001 and what is left of it |
| [Debug executable](Debug-executable.md) | The older program left on the disc as `default.dol` |

## How to read the numbers

| Term | Meaning |
| --- | --- |
| Object number | Position of an object definition in `OBJECTS.bin`, counted from 0. There are 1526 |
| Type | The number that maps use for an object. `OBJINDEX.bin` turns it into an object number |
| DLL | Number of the code module that runs the object, from the definition. The numbers are those of `main.dol`; `default.dol` uses others |
| Map | Position of a map in `MAPINFO.bin`, 0x00 to 0x74 |
| Text | Message number in the `gametext` files |

Object names are cut to 15 characters in the file, so `sharpclawGrunt` is complete but `sharpclawAssass` is not.
"Placed" means that the object is in the object list of a map. An object that is not placed can still be created by code or by a cutscene.

Claims are marked **Proven**, **No reference found** or **Probable** where it matters.

Categories: Main
