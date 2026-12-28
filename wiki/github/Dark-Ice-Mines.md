# Dark Ice Mines

| Dark Ice Mines | |
| --- | --- |
| Role | Level with a boss |
| Maps | 0x13, 0x1B, 0x1C; flight 0x3B "Arwing Darkice" |
| Folders | `darkicemines` (`mod27`), `darkicemines2` (`mod35`), `bossgaldon` (`mod36`) |
| Text sets | `DarkIceMines`, `DarkIceMines2`, `BossGaldon` |
| Object prefixes | `DIM`, `DIM2` |
| Boss | [Galdon](Galdon.md); object `DIM_Boss` (105, DLL 0x20C) |

The **Dark Ice Mines** (written "DarkIce Mines" in the game) float above the planet. General Scales makes the [SnowHorn](SnowHorn.md) tribe work there, and one of the [SpellStones](SpellStone.md) is inside (messages 0x284, 0x2A8). [Fox](Fox-McCloud.md) flies there by Arwing.

## Maps

| Map | Name | Placements | Notes |
| --- | --- | --- | --- |
| 0x13 | "DarkIce Mines - Top" | 1003 | Snow outside: 7 `DIMSnowHorn1`, 12 SnowClaws, the bridge with its cogs, a cannon |
| 0x1B | "DarkIce Mines - Bottom" | 927 | Inside: cells, trap doors, ice and lava, a barrel generator |
| 0x1C | "BOSS DarkIce" | 64 | Boss arena |
| 0x44 | "LinkD - Darkmines top 2 bot" | 36 | Passage between the two |
| 0x3B | "Arwing Darkice" | 358 | Flight to the level |
| 0x2E, 0x2F | "ZNot Used - DarkIce Mines -" | 3 and 1 | Marked as not used, and nearly empty |

## Tasks

The task texts give the order of events: free a SnowHorn with a key (0x11B), feed it (0x11C), ride it through the gates (0x11D), capture a cannon (0x11E), find the missing cogs (0x11F), reach the base of the mine (0x123) and the boss (0x124).

## The boss

The name on screen is "Boss Galdon" (message 0x432). The arena holds `DIM_Boss`, `DIM_BossGut`, `DIM_BossTonsil`, three `DIM_BossGutSpik` and six `DIMbossfiregrat`: part of the fight takes place inside the monster (Probable, from the names). `dimbossgut` is also a small model map, 0x67.

The [debug executable](Debug-executable.md) offers "Dark Ice Mines Boss" as a mission of its own. In its briefing, Slippy tells Fox to try [Tricky's](Tricky.md) commands.

## Internal names

- `LEVELNAMES.bin`, which neither executable names, calls a level "Snowball Mines" and has an entry "snowmines". The disc has a one-byte file `snowmines3`. That this is an older name of the Dark Ice Mines is Probable.
- Source files in the debug executable include `DIMlevcontrol.c`, `DIMboss.c`, `DIMcannon.c`, `DIM2conveyor.c` and `DIM2icicle.c`.
- `main.dol` still prints "<DIMBoss.c> loading assets for DIMTop" when it leaves the arena. (The text is there; when it prints is Probable.)

## Not in any map

`DIM2SilverKey` (423) is not placed, although `DIM2GoldKey` (424) is. The same goes for `DIM2IceFloe1`, `2` and `5`, `DIM2LiftSwitch` and `DIMMagicLight`. (Proven not placed; code was not checked)

## Sources

- Disc: `MAPINFO.bin`, `MAPS.bin`, `OBJECTS.bin`, `LEVELNAMES.bin`, `gametext`, both executables

Categories: Places
