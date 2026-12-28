# Ice Mountain

| Ice Mountain | |
| --- | --- |
| Role | Level with a snow bike race; second entry of the demo's chapter list |
| Map | 0x17 "Ice Mountain", 8 x 9 blocks, 794 placements |
| Folder | `icemountain` (`mod31`) |
| Text set | `IceMountain` |
| Object prefix | `IM` |
| Older name | "NewIceMt1" |

**Ice Mountain** is "a huge mountain that towers above the planet", used by the [SharpClaw](SharpClaw.md) "as a makeshift prison" (message 0x44F). [Tricky](Tricky.md) has been taken there, and Fox comes to free him (messages 0x501C and 0x105). It is one of the four chapters of the demo.

## In the demo

Choosing "Ice Mountain" in the chapter list of the [Game Front](Game-Front.md) loads map 0x17 in act 1. Fox stands on a glowing round platform in a dark cave lit by a torch, with three hearts and a "Staff" button on the display. (Seen in an emulator run without further input)

All 48 landscape blocks that the map needs are on the disc.

| Objects in map 0x17 | Number | DLL |
| --- | --- | --- |
| `SnowTree4`, `SnowTree1` | 298, 29 | 0x2FE |
| `checkpoint4` | 69 | |
| `PoleFlame` | 47 | |
| `SnowLog` | 39 | |
| `HangingLight` | 33 | |
| `DIMSnowHorn1` | 5 | |
| `fuelCell` (see [Arwing](Arwing.md)) | 3 | 0x129 |
| `sharpclawSnowcl` | 2 | |
| `StaffBoulderLif` (see [Staff](Staff.md)) | 2 | 0x122 |
| `IMSnowBike` (459) | 1 | 0x29D |
| `IMSnowClawBike` (460), `IMSnowClawBike2` (461) | 1 each | 0x29D |
| `IMSnowClaw` (462), `IMSnowClaw2` (463) | 1 each | 0x2A4 |
| `IMPrisonGate` (464), `IMFence` (472) | 1 each | 0x116 |
| `IMAnimSpaceCraf` (467), `IMSpaceRingGen` (471) | 1 each | 0x188, 0x18B |
| `IMIceMountain` (454), the control object | 1 | 0x183 |

### The race

Fox races SharpClaws on snow bikes: the map holds one bike for him and two for SnowClaws. The task text says "Raced SharpClaws on Ice Mountain" and warns of falling ice (0x106). The object for that ice, `IMIcicle` (457), is however only placed in map 0x19, which is marked as not used. The other texts are "WRONG WAY" (0x475) and "Press A To Replay Race" (0x2715). Music names on the disc include `ice_race`, `new_ice_race`, `win_ice_race` and `lose_ice_race`. The bikes share DLL 0x29D with the race of [CloudRunner Fortress](CloudRunner-Fortress.md).

### The way out leads to the title screen

In the code of `IMIceMountain` (from 0x801A46BC), the exit of the level sets act 1 of map 0x42 "LinkA - Warpstone to Others" and warps there. The control object of map 0x42 answers act 1 by loading map 0x3F "[Game Front](Game-Front.md)". The chapter therefore ends at the title screen and not in the next area. (Proven from the code, not played)

The [WarpStone](WarpStone.md) uses the same passage. Its code still releases the data of map 0x17, a sign that this route once led to Ice Mountain. (Probable)

## Other maps

| Map | Name | Placements | Notes |
| --- | --- | --- | --- |
| 0x18 | "ZNot Used - Ice Mountain 2" | 49 | 33 checkpoints, 13 `MagicDust`; not placed in the world, only an old landscape file |
| 0x19 | "ZNot Used - Ice Mountain 3" | 73 | 38 checkpoints, 8 `IMIcicle`; part of the landscape is missing |
| 0x66 | `imspacecraft` | 8 | A movable piece: the space craft with 7 engine flames |

The checkpoints in 0x18 and 0x19 suggest that they were further parts of a longer race. (Probable)

## Internal names

- The *Dinosaur Planet* ROM of December 2000 calls the maps "NewIceMt1", "NewIceMt2" and "NewIceMt3". Its text already uses the name Ice Mountain, and mentions a race and a key for the snow bike.
- `LEVELNAMES.bin`, which neither executable names, has "Ice Mountain 2", all three "NewIceMt" names, and a "Yeti Mountain". Whether the last is the same place is Unknown.
- Every `IM` object listed here has the same name in the ROM.
- Source files in the debug executable: `IMicicle.c`, `IMspacecraft.c`, `IMsnowbike.c`.

## Not in any map

`IMIcePillar` (458), `IMSpaceThruster` (468), `IMSpaceRing` (469) and `IMSpaceTractor` (470) are not placed. `IMSpaceRing` uses the same model (112) as the placed `IMSpaceRingGen`, so the generator may create it. (Not checked)

Two `IM` objects ended up elsewhere: `IMMagicLight` (465) and `IMMagicLightHol` (466) are in map 0x0A "SnowHorn Wastes". `IMSnowBike` is also in maps 0x05 "Rolling Demo - Just In Case" and 0x13 "DarkIce Mines - Top" ([Dark Ice Mines](Dark-Ice-Mines.md)).

## Sources

- Disc: `MAPINFO.bin`, `MAPS.bin`, `OBJECTS.bin`, `LEVELNAMES.bin`, `gametext`, code of DLLs 0x183 and 0x264 in `main.dol`, strings of `default.dol`
- Map names, object names and text in the *Dinosaur Planet* ROM of December 2000
- [How the emulator runs were made](https://github.com/GamingFanboy365/sfa-e32002-disasm/blob/main/docs/debugging.md)

Categories: Places
