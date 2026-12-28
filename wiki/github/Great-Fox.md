# Great Fox

| Great Fox | |
| --- | --- |
| Role | Ship of the Star Fox team; a stage for cutscenes |
| Map | 0x41 "Great Fox", 4 x 6 blocks, 51 placements |
| Folder | `greatfox` |
| Object prefix | `GF_` |
| Warp | 0x7F |

The **Great Fox** is the ship of the Star Fox team. It has a map of its own on this disc, but that is not a level: it is the stage for the scene in which [Fox](Fox-McCloud.md) gets his mission.

## The scene

The control object `GF_LevelControl` (583, DLL 0x309) puts up "Meanwhile in a lost corner of the Lylat System ..." (message 0x476). The scene itself is message 0x92 in the text set of the cutscenes. ROB has just been repaired, Peppy cannot work on his maps because of the music, Slippy has to turn it down, and then General Pepper calls about Dinosaur Planet, "an ancient world on the edge of the Lylat system". See [Peppy, Slippy and ROB](Peppy-Slippy-and-ROB.md).

## In the map

| Object | Number placed | Note |
| --- | --- | --- |
| `LGTPointLight` | 16 | Lamps |
| Dust motes | 13 | |
| `GF_Pilotseat` (587) | 1 | |
| `GF_JukeBox` (591) | 1 | Fits the quarrel about the music |
| `GF_DoorLeft` (592) | 2 | |
| `ARWArwing` | 1 | The [Arwing](Arwing.md) in flight form, with its booster |

Only 7 of the 14 landscape blocks that the grid asks for are in the folder.

## Two bridges

The [Game Front](Game-Front.md), map 0x3F, shows the same ship behind the menus. It has the same size of 4 x 6 blocks and also uses `GF_JukeBox` and `GF_DoorLeft`, but it has its own folder. So the disc has the bridge twice, once as a menu and once as a stage.

## Not in any map

| Object | Number | Note |
| --- | --- | --- |
| `GF_PepperHead` | 581 | By its name General Pepper's head for the call. Run by the cutscene DLL 0x0C9, so not being placed is normal |
| `GF_planet` | 582 | The same |
| `GF_DoorRight` | 593 | Both placed doors are `GF_DoorLeft` |

The *Dinosaur Planet* ROM of December 2000 has no objects with this prefix.

## Sources

- Disc: `MAPINFO.bin`, `MAPS.bin`, `OBJECTS.bin`, `WARPTAB.bin`, `gametext`, code of DLL 0x309 in `main.dol`
- Object names in the *Dinosaur Planet* ROM of December 2000

Categories: Places
