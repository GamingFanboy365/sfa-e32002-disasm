# Development menu

| Development menu | |
| --- | --- |
| Program | `default.dol`, the [debug executable](Debug-executable.md) |
| Place | 0x803074E8 |
| Title | "Dino Planet", "Development System" |
| In the shipped program | Text not found |

The **development menu** is a list of tools inside the older program that was left on the disc. It still calls the game "Dino Planet". Its text shows how the game was built: maps, objects and cutscenes were edited inside the running game.

The console never starts `default.dol`, and with the data of the disc as it is the program stops before the first picture. With converted data it runs in an emulator ([how](https://github.com/GamingFanboy365/sfa-e32002-disasm/blob/main/docs/program_2001.md)). Then the menu is the first thing it shows, with the line "Code Version 1.3705 03/01/01 16:09 ptossell". (Proven) What the entries do was not tried yet.

## Entries

The names are as they are in the program. The groups are ours.

| Group | Entries |
| --- | --- |
| Start | Play Map, Start Game, Save Game Manager, Full Game Save |
| Viewers | Texture Viewer, Model Viewer, Track Viewer |
| Editors | Object Editor, Object Sequencer, Object Copier, Vdf Editor, Map editor, Hit editor |
| Measuring | Game Monitor, Diagnostics, Game Diagnostics, Performance Profiler, RCP counters |
| Show on screen | Objects+hits, Objects+Active, Object hits, Object repel, View Hits, View Edges, View Voxel Maps, View Shadow Objects, View texCache Usage, View Memory Usage, View Frame Time |
| Settings | Resolution, World Edit, Talking, Surround, Head size, Level of Detail, Wide Screen, DinoVista |
| More tools | Game Text, Task Text, Romdef info, Trigger Monitor, Recording, Playback, Player Selection |

All Proven, as text in the file. Some entries say more:

- **RCP** is the name of the graphics and sound chip of the Nintendo 64. The menu was carried over from the older console.
- **Correct All Rom Lists**: a "rom list" is the list of objects placed in a map. The files on the disc still have names like that.
- **DinoVista** is not explained anywhere on the disc. (Unknown)
- **AIgrading** is a page of its own further down in the list. (Unknown)

## Tools around it

| Tool | What the text shows |
| --- | --- |
| Save games | Kept on a PC, in `../../work/db/savegames/` |
| Particle editor | Prints an effect as finished C code |
| Model printing | "MODEL PRINT BEGIN" to "MODEL PRINT END" |
| Crash screen | Titled "Windows Protection Fault", a joke |

## The other menu

The mission menu, with its briefings by the team, is a different thing: it was made for visitors of a show. See [Debug executable](Debug-executable.md).

## What is left in the kiosk version

None of the entries above was found in `main.dol`. One old shortcut survived in its code: the Z button on the third controller sends the player to warp 0x60, the [World Map](World-Map.md). The code around it never lets that happen in this build. (Proven)

## Sources

- Disc: strings of `default.dol` and `main.dol`, code of `main.dol`
- [The debug build](https://github.com/GamingFanboy365/sfa-e32002-disasm/blob/main/docs/debug_build.md)
- [Debugging](https://github.com/GamingFanboy365/sfa-e32002-disasm/blob/main/docs/debugging.md)

Categories: The build, Unused content
