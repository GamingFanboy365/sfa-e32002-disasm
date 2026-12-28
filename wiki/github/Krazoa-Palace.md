# Krazoa Palace

| Krazoa Palace | |
| --- | --- |
| Role | Place where the [Krazoa Spirits](Krazoa-Spirit.md) are returned |
| Map | 0x0B "Krazoa Palace", 12 x 16 blocks, 455 placements |
| Folder | `warlock` (`mod16`) |
| Text set | `Warlock` |
| Object prefix | `WM`, for Warlock Mountain |
| Older name | Warlock Mountain |

**Krazoa Palace** is "an ancient palace of mysterious power", "once home to the magical Krazoa race" (message 0x44D). The Spirits of the Krazoa have to be brought back to it: message 0x285 speaks of six. The screen name is message 0x42C, shown by the map's control object `WM_LevelControl`.

## In this build

The palace is a full map: 36 of the 37 landscape blocks that it needs are on the disc.

| Objects in map 0x0B | Number | DLL |
| --- | --- | --- |
| `WM_WallTorch` | 56 | 0x232 |
| `WM_seqpoint` | 19 | 0x239 |
| `LargeCrate` | 14 | |
| `HagabonMK2` | 12 | |
| `WM_drape` | 11 | |
| `sharpclawGrunt` ([SharpClaw](SharpClaw.md)) | 8 | 0x0CC |
| `WM_spiritplace` (924) | 6 | 0x238 |
| `WM_deaddino` (907) | 5 | 0x2D3 |
| `Transporter` | 5 | |
| `Landed_Arwing` (1200, see [Arwing](Arwing.md)) | 2 | 0x121 |
| `WM_krazoastatue` (865, 866), `WM_newcrystal` (867), `WM_LaserTarget`, `WM_padlock`, `SB_Cloudrunner` | 1 each | |
| `WM_LevelControl` (935) | 1 | 0x235 |

- There are six `WM_spiritplace` objects, as many as the Spirits in message 0x285. (Proven count; that each one takes one Spirit is Probable)
- The five `WM_deaddino` use model 11, not a model of their own.
- Dying EarthWalkers inside the palace explain the controls (messages 0x4C to 0x4F): rolling, looking around, side steps. They also say that General Scales attacked to capture the Spirits.
- The Spirits are called "Peace Spirits" in message 0x50B5.

### Bringing back a Spirit

The player comes here by [WarpStone](WarpStone.md). The passage map 0x42 "LinkA" checks which Spirit the player holds, sets the act of the palace, and warps. (Proven from the code at 0x8020D10C, not played)

| Game bit held | Act of map 0x0B | Warp |
| --- | --- | --- |
| 0xBFD | 2 | 0x20 |
| 0x0FF | 3 | 0x22 |
| 0xC6E | 4 | 0x22 |
| 0xC85 | 5 | 0x22 |

So the code has a way back for four Spirits. The task texts go up to a fifth (0xFC, 0x13C, 0x165, 0x17E, 0x1A3). Two later task texts give away the end of the story: "Found the Krazoa Throne Room" (0x1A7) and "The Krazoa was Andross" (0x1A8). No map is named after a throne room.

## Internal names

The palace had another name in *Dinosaur Planet*, and the files keep it. (Proven)

| Where | What it says |
| --- | --- |
| *Dinosaur Planet* ROM of December 2000, map 0x0B | "Warlock Mountain" |
| This disc, map 0x0B | "Krazoa Palace" |
| *Dinosaur Planet* ROM, map 0x03 | "Krazoa Palace", a different map |
| This disc, map 0x03 | "ZNot Used - Krazoa Palace" |
| `LEVELNAMES.bin`, which neither executable names | "Warlock Mountain" |
| [Debug executable](Debug-executable.md), developer menu | both "Warlock-Mountain" and "Krazoa Palace" |

- In the ROM most of the objects are called `WL_...`. All 35 of those names come back here as `WM_...`.
- The ROM's text has "You cannot go to Warlock Mountain until you are carrying a Spirit!" This build has the same rule for the palace.
- Source files in the debug executable include `WMlevcontrol.c`, `WMgeneralscales.c` and `wmcrystal.c`.
- Music names include `inside_warlock`, `warlockmagic` and `krazoa_doors_open`.

## Related maps

| Map | Name | Placements | Notes |
| --- | --- | --- | --- |
| 0x03 | "ZNot Used - Krazoa Palace" | 51 | The older place with this name. The landscape is missing. Warps 0x5D and 0x5E lead here; only two [warp pads](WarpPad.md) inside this map use them |
| 0x14 | "ZNot Used - Krazoa Shrine", see [shrines](Krazoa-Shrines.md) | 46 | 10 `Krazcol` |
| 0x16 | "krazchamber" | 1 | |
| 0x2D | "ZNot Used - WMinsert" | 4 | `WM` is the prefix of this palace |

## Not in any map

- 41 objects with the prefix `WM` are not placed. They include planets, a sun, a spell book, a laser beam, podiums and a worm.
- `WM_Galleon` is created only by `WM_ObjCreator`, and that object is placed nowhere either.
- `WM_GeneralScale` (906, DLL 0x236) is not in the palace. It is placed once, in map 0x2B.
- The Krazoa themselves, `Krazoa` (150), `WM_Krazoa1` and `2` (878, 879), `KP_AnimKrazoa` (694) and `MMP_Krazoa`, all use model 617; `KP_RedKrazoa` (695) uses model 618. They are run by the cutscene DLL 0x0C9, so not being placed is normal for them.
- The objects with the prefix `KP`, such as `KP_console_fire` and `KP_textblock_fi` with their versions for the other elements, are in no map. The ROM has them too. The exception is `KP_Transporter`, with two in map 0x03.

See [Unused content](Unused-content.md) for more.

## Sources

- Disc: `MAPINFO.bin`, `MAPS.bin`, `OBJECTS.bin`, `WARPTAB.bin`, `LEVELNAMES.bin`, `gametext`, code of DLLs 0x235 and 0x264 in `main.dol`, strings of `default.dol`
- Map names, object names and text in the *Dinosaur Planet* ROM of December 2000

Categories: Places, Dinosaur Planet leftovers
