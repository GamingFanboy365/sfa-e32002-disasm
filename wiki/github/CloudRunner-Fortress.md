# CloudRunner Fortress

| CloudRunner Fortress | |
| --- | --- |
| Role | Level |
| Maps | 0x0C, 0x10, 0x2B; flight 0x3C "Arwing Cloud" |
| Folders | `crfort` (`mod19`), `clouddungeon` (`mod25`), `cloudtreasure` (`mod23`), `cloudrace` (`mod51`) |
| Text sets | `CRFort`, `CloudRace` |
| Object prefixes | `CF`, `CR` |

**CloudRunner Fortress** is the home of the flying CloudRunner tribe. General Scales has attacked it and wants it as a base; the briefing says it "stands on ground that is rich in gold and diamonds" (message 0x2A9).

## Maps

| Map | Name | Placements | Notes |
| --- | --- | --- | --- |
| 0x0C | "CloudRunner Fortress" | 1009 | 29 SharpClaw Grunts, 13 `GCRobotPatrol`, 4 `CFCloudBaby`, `KytesMum` |
| 0x10 | "CloudRunner - Dungeon" | 177 | 4 cages, a guard, `CFPickKrystalSt` |
| 0x2B | "CloudRunner - Race" | 146 | Bike chase through the mines: 3 `CRSnowClaw` riders, 3 fuel tanks, a [SpellStone](SpellStone.md), General Scales |
| 0x3C | "Arwing Cloud" | 211 | Flight to the level |
| 0x4A | "LinkI - CloudRunner2Race" | 35 | Passage to the race |
| 0x0F | "ZNot Used - CloudRunner - T" | 63 | See below |
| 0x11 | "ZNot Used - CloudRunner - T" | 1 | See below |
| 0x39 | "ZNot Used - CloudRunner2Rac" | 5 | Marked as not used |

## Tasks

The task texts name the queen, the capture by Scales (0x146), the escape from the dungeon (0x147), the power crystals hidden in the courtyard (0x148), the queen's rescue (0x149), her young (0x14A), a gold mine (0x14B) and the chase for the SpellStone (0x150).

## Parts marked as not used

Map names are cut to 27 characters. `LEVELNAMES.bin` has "CloudRunner Fortress - Treasure" and "- TrapRooms" beside "- Dungeon", so maps 0x0F and 0x11 are most likely those two. (Probable)

- 0x0F still has objects: `CFTreasureChest`, `CFMagicWall`, `CFExplodeTunnel`, a `GuardClaw` and 16 effect emitters.
- 0x11 holds a single start point.
- A trigger in a gap of the courtyard wall of map 0x0C is switched off. It would start the [queen's](Queen-CloudRunner.md) scene, as in the [E3 2001 version](E3-2001-version.md). (Trigger: Proven; version: Probable)
- The cell of the dungeon (map 0x10) cannot be left in the kiosk build. Nothing opens its door, and when the door is opened by force, two invisible walls still close the doorway. (Proven, tested in an emulator)
- The folder `cloudtreasure` is still named in `main.dol`, so the marking does not prove that nothing loads it.

## Kyte's mother

The [Queen CloudRunner](Queen-CloudRunner.md) of the text is the object `KytesMum` (143, DLL 0x2AE), which stands in map 0x0C. (Probable, close to certain) `AnimKytesMum` (144) plays her in cutscenes, and `CCqueen` (513) stands for her in Cape Claw. [Kyte](Kyte.md) was the flying companion of [Krystal](Krystal.md) in *Dinosaur Planet* [1], and the name is in that game's ROM as well. The babies, `CFCloudBaby`, have the model of the caged Kyte, `SB_CageKyte` (number 10). (Models: Proven)

## Internal names

- Source files in the [debug executable](Debug-executable.md): `CFleveControl.c`, `CFtreasRobo.c`, `CFforcecontrol.c`, `CRsnowbike.c`, `CRfueltank.c` and others.
- Its menu text offers the fortress as a mission, with a briefing by Peppy that is nearly the same as message 0x2A9.
- `CFScalesGalleon` (210) and the small map 0x51 "cfgalleon" show that General Scales' ship was once meant to be moored here. `CFScalesGalleon` is in no map. (Not placed: Proven; purpose: Probable)

## Sources

1. Interview with Phil Tossell of Rare, [Time Extension](https://www.timeextension.com/features/the-making-of-star-fox-adventures-nintendo-was-really-trusting-of-our-ability-to-make-a-great-game)
2. Disc: `MAPINFO.bin`, `MAPS.bin`, `OBJECTS.bin`, `LEVELNAMES.bin`, `gametext`, both executables

Categories: Places
