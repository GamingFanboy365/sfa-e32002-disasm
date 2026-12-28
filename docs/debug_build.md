# The debug executable on the disc

The E3 2002 disc holds two executables. The console starts `sys/main.dol`. The other, `files/default.dol`
(SHA-1 `77d1a4fad2a420bfcc5e6217266bc698542df20e`), is an older debug build of the same game that was left among the data files.
Its source files are listed in [source_files.md](source_files.md).

Confidence is one of:

- **Proven**: read directly from the executables or the files on the disc.
- **Probable**: the evidence is indirect.
- **No reference found**: a search found nothing, but a renamed or rewritten item could have been missed.
- **Unknown**: the disc does not tell.

## Age

| | `files/default.dol` | `sys/main.dol` |
|---|---|---|
| Dolphin OS | Revision 36, kernel built 22 May 2001 01:47:06 | Revision 49, libraries built 17 Dec 2001 |
| DSP library | 22 May 2001 01:48:51 | 17 Dec 2001 |
| MusyX (sound) | 23 May 2001 | no such date |
| MetroTRK (debugger stub) | "for Dolphin v0.5" | "for GAMECUBE v0.10" |
| Copyright text | "TM & (C) 2001 NINTENDO # RARE" (the sign is stored as `^`) | "Copyright 2002 Rare Ltd." |
| Version text | `1.3705` at `0x80396C00` | `dino_np_internalUTD_090502_1900` |
| DLL table | 764 entries | 782 entries |
| Assert texts | 407 | 0 |
| Source file names (`.c`) | 375 | 3 |

- **Proven:** the debug executable was linked on or after 23 May 2001, the date of its newest library, and it is older than the shipped one.
- **Probable:** it is from the middle of 2001. The copyright year, the libraries and the "E3 mission" text below agree, but nothing
  found gives the date of the build itself.
- E3 2001 was held on [17 to 19 May 2001](https://nintendoworldreport.com/event/567/electronic-entertainment-expo-2001), before the
  dates of these libraries. So this is **not** the executable shown there, but it still has the mission menu of that show: the E3 2001 trailer has the same text (**Proven**), see [e3_2001.md](e3_2001.md).
- One more date, `03/01/01 16:09`, is at `0x802EADC8`, followed by the user name `ptossell`. A function next to the main loop
  (`0x80077B68`) uses it. The Nintendo 64 ROM has the same pair in its main program, `01/12/00 09:19` and `dragon1`. **Probable:** it is the
  stamp of the last Nintendo 64 build, carried over into this program. See [the last Nintendo 64 build](leftovers_dinosaur_planet.md#the-last-nintendo-64-build).
- `Version 2.8 14/12/98 15.30 L.Schuneman` is in both executables. It is much older than the GameCube, so that part of the code came from
  an earlier project. **Probable:** from the Nintendo 64 development of the game.

## Can it run from this disc?

**Not as it is, but with converted data.** `sys/main.dol` does not contain the name `default.dol`, so the game does not start it.
It also asks for files that are not on the disc: the sound bank `/audio/starfox.poo`, `.pro`, `.sdi` and `.sam`. The disc has two banks,
`starfoxm` and `starfoxs`, instead. The other data files have the same names but changed in the year between.
Started from a disc image that is otherwise unchanged, it prints its set-up messages and stops on a failed check, before it shows a picture:
see [debugging.md](debugging.md).

`tools/boot_2001.py` converts the data of your own disc. With it the program shows its development menu and the level select below, and
three of the four levels can be entered: see [program_2001.md](program_2001.md).

## Demo front end

**Proven** (text only in the debug executable). A menu offers levels to play ("Press 'A' To Play Level"); each has a mission briefing.

| Level | Speaker | Gist |
|---|---|---|
| ThornTail Hollow | General Pepper | "The head honchos at Nintendo have set up an exclusive E3 mission for you." Meet Tricky and look around |
| CloudRunner Fortress | Peppy | Find the SpellStone and save the CloudRunners from General Scales |
| Dark Ice Mines Boss | Slippy | Beat the boss with the help of Tricky's sidekick commands |
| Test of Fear | not matched to a speaker | A fourth briefing starts "Greetings, Fox McCloud. This is Rob."; that it belongs to this level is **Probable** |

## Built-in development tools

**Proven** that the text and code are there. Which of them open, and how, is **Unknown**. None of these texts is in the shipped executable.

The menu at `0x803074E8` is titled "Dino Planet / Development System":

| Group | Entries |
|---|---|
| Start | Play Map, Start Game, Save Game Manager, Full Game Save |
| Viewers | Texture Viewer, Model Viewer, Track Viewer |
| Editors | Object Editor, Object Sequencer, Object Copier, Vdf Editor, Map editor, Hit editor, Correct All Rom Lists |
| Measuring | Game Monitor, Diagnostics, Game Diagnostics, Performance Profiler, RCP counters |
| Show on screen | Objects+hits, Objects+Active, Object hits, Object repel, View Hits, View Edges, View Voxel Maps, View Shadow Objects, View texCache Usage, View Memory Usage, View Frame Time |
| Settings | Resolution, World Edit, Talking, Surround, Head size, Level of Detail, Wide Screen, DinoVista |
| More tools | Game Text, Task Text, Romdef info, Trigger Monitor, Recording, Playback, Player Selection |

"RCP" is the name of the Nintendo 64 graphics and sound chip, and the texture tools still list Nintendo 64 formats (`RGBA32`, `RGBA16`, `INTA16`).

| Tool | Where | What it does |
|---|---|---|
| Save games on a PC | `0x803086F0` | Path `../../work/db/savegames/`, for the Save Game Manager |
| Particle editor | `0x800EB004` (DLL 0x00F) | Prints an edited effect as C source: `case EXA_EDIT:`, `action.vx = ...` |
| Model printing | `0x802EB7B4` | Prints a model between "MODEL PRINT BEGIN" and "MODEL PRINT END" |
| Performance viewer | `perform_viewer.c` | Screens for the hardware performance counters; `diProf...` functions time named sections |
| Debug text and menus | `diPrintf` `0x8018FC90`, `diMenu` `0x8017A8D0` | Text and menus over the picture, with their own overflow warnings |
| Memory screen | `0x8018E4D4` | "Memory Allocation" |
| Crash screen | `0x80191058` | Titled "Windows Protection Fault", a joke |
| Cheat and cinema flags | `gameplay.c`, `0x8012E42C`-`0x8012E694` | Range checks "CHEAT OUT OF RANGE" and "CINEMA OUT OF RANGE". What the cheats were is **Unknown** |
| Trigger log | `newtrigger.c` | Prints the action of each trigger, such as "trackIncMapLayer" |

## Content

- **The introduction as text.** The function at `0x802869F8` (DLL 0x24F) prints lines of a scene with Randorn, Krystal and Sabre: "Krystal! How Is
  My Son?", "Sabre Is Just Glad Your Alive", "And Arrived On Dinosaur Planet", "Either You Or Sabre Must Find It". **Proven** that the text is
  absent from the shipped executable. **Probable:** a remnant of the story from before Fox McCloud became the hero, since Fox is not in it.
- **Level names** at `0x80307130`: among them "Diamond Bay", "Drakor Dragon Boss", "Dragon Rock", "SwapStone-Hollow", "SwapStone Circle", "Walled City",
  "World Map", and eight shrines.
- **`CFTreasRobo`** announces "Sorry You Have Failed" and "ROBOT KILLED".
- 23 object source files have no counterpart that could be found in the shipped build (**No reference found**); see
  [source_files.md](source_files.md#files-that-may-have-been-cut).

## Notes by the developers

All **Proven**, all only in this executable.

| Text | Where |
|---|---|
| "SERIOUS ERRROR in meter.c, and I mean SERIOUS" ... "Would someone fix this please." | `0x80306E70` |
| "Trying to strike baddie, but it doesn't work! Would someone please fix this." | `tesla.c` |
| "the side kick toy is unloading" | `sidekicktoy.c` |
| "error tricky should never stop when circling" | `tricky.c` |
| "No current task! Someone set us up the bomb!" | DSP library, so written by the SDK authors and not by the game team |
| "NULL task. It is to weep." | DSP library, as above |

## What cannot be told

- The date of the build. The version text `1.3705` stands next to the date `03/01/01 16:09`, which is older than the libraries, so it may be carried over as well.
- Why it is on the disc. A build script that copied a whole folder would explain it, but that is a guess.
- Whether a file or object without a counterpart was cut, renamed or rewritten.
- The names of functions that no text, table or library identifies. They are called `<file>_func<number>_<address>`; `functions.tsv`
  lists the evidence for each name.
