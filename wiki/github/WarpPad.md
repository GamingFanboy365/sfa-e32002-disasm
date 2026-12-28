# Warp pads

| Warp pads | |
| --- | --- |
| Role | Carry the player to another place |
| Pad | `Transporter` (1213), type 0xEC, DLL 0x135 |
| Placed | 27 |
| Targets | `WARPTAB.bin`, 128 places, 72 of them set |

**Warp pads** are the platforms that lead into the [Krazoa shrines](Krazoa-Shrines.md) and through the temples. The text calls one a "Krazoa Shrine Entrance Warp. Stand in the centre and press A to enter the Shrine." (message 0x252). The name for the object is `Transporter`.

## How they are linked

Every pad stores two numbers: its own entry in `WARPTAB.bin` and the entry it leads to. The value 0xFF as target means that the pad is only a place to arrive. (Proven)

So the data shows which shrine belongs to which area:

| Pad in | Leads to | Entry there and back |
| --- | --- | --- |
| [Moon Mountain Pass](Moon-Mountain-Pass.md) | Test Of Combat | 0x24, 0x40 |
| [LightFoot Village](LightFoot-Village.md) | Test Of Fear | 0x2B, 0x47 |
| [Krazoa Palace](Krazoa-Palace.md) | Test Of Skill | 0x44, 0x28 |
| [Walled City](Walled-City.md) | Test Of Knowledge | 0x2A, 0x46 |
| [SnowHorn Wastes](SnowHorn-Wastes.md) | Test Of Strength | 0x26, 0x42 |
| Krazoa Palace | "BOSS Scales" | 0x25, 0x41 |

Other pads:

- Two in the Krazoa Palace lead to entry 0x0F, in [ThornTail Hollow](ThornTail-Hollow.md).
- The [Ocean Force Point](Ocean-Force-Point.md) has five and the [Volcano Force Point](Volcano-Force-Point.md) three, for ways inside the temples.
- One at the bottom of the [DarkIce Mines](Dark-Ice-Mines.md) leads to entry 0x5C, in the map of the [boss](Galdon.md).
- The pad in [Ice Mountain](Ice-Mountain.md) has no target.

## Unused pads

| Where | What |
| --- | --- |
| 0x2A "ZNot Used - WGShrine" | Leads to entry 0x43, which is empty |
| 0x14 "ZNot Used - Krazoa Shrine" | Leads to entry 0x0E, which is empty. In the *Dinosaur Planet* ROM entry 14 is in SwapStone Circle |
| 0x03 "ZNot Used - Krazoa Palace" | Two `KP_Transporter` (696) that lead to each other, entries 0x5D and 0x5E. Both entries are still set |

All Proven.

## Other ways to warp

- `WarpPoint` (1214, DLL 0x0F7), 44 placed: a place without a visible pad.
- The [WarpStone](WarpStone.md) in ThornTail Hollow.
- `TrickyWarp` (1236, DLL 0x107), 2,079 placed. They are not for the player: they mark spots where [Tricky](Tricky.md) can appear when he has fallen behind. (Probable) Only the points of paths, `curve`, are placed more often.
- `WM_WarpDoor` (921) is in no map.
- The end of the game is a warp too: entry 0x12 leads to the [Game Front](Game-Front.md).

## Sources

- Disc: `OBJECTS.bin`, `MAPS.bin`, `WARPTAB.bin`, `gametext`; code of DLL 0x135 in `main.dol`
- `WARPTAB.bin` and maps in the *Dinosaur Planet* ROM of December 2000

Categories: Items, Places
