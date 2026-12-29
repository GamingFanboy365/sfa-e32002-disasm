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
- The folder `cloudtreasure` is still named in `main.dol`, so the marking does not prove that nothing loads it.

## The way out of the dungeon

[Fox](Fox-McCloud.md) is locked into a cell of the dungeon (map 0x10) without his [staff](Staff.md). Nothing opens the door; the way out is one stone of the wall that is a little paler than the others. It can be pushed into the next room by holding A before it and pushing the stick forward. The corridor behind it leads to another cell with a window high in the wall. (Proven, tested in an emulator)

The kiosk build and the [E3 2001 version](E3-2001-version.md) differ from there on:

| | E3 2001, seen in a recording | Kiosk build |
| --- | --- | --- |
| Window | Fox jumps up to it from the floor | A stone has to be pushed below it first |
| Staff | On the floor of the locked cell behind the window | In the room of the guard |
| Prison key | In Fox's list of things | In no level; only its definition, model and messages are left |
| Cage beside the CloudRunner's | A large basket stands in it | Empty |

In the hall at the end of the corridor hang four cages. A CloudRunner in one of them talks to Fox, and levers in the wall open the cages; they need the staff.

A [SharpClaw](SharpClaw.md) guards the hall. If he catches Fox, Fox is back in the first cell. There are three ways past him (Proven, tested in an emulator; the disguise with the staff powers of the [rebuilt version](E3-2001-version.md)):

- **Disguise.** Fox can take the shape of a SharpClaw with his staff. The guard then talks to him and walks off.
- **Free the CloudRunner.** He gives Fox the key of the power room, and the guard is no longer a danger.
- **The prison key.** The guard lets Fox pass while he has it, but the kiosk build has this key in no level.

The door behind the hall opens when Fox hits the light above it with the projectile. A wind lift lies behind it; it only works when the generator runs.

In the kiosk build this is a dead end. (Proven, tested in an emulator) The switch at the foot of the lift never goes on, even with the generator running. A side room has a second wind lift and a generator of barrels: a barrel that rides up blows a round hole into the ceiling, and [Slippy](Peppy-Slippy-and-ROB.md) calls Fox, but without a voice and without words. With another barrel on the pressure switch, Fox floats up to three magic gems. He cannot reach the hole, and no level lies above it. How the prison went on at E3 2001 is not known.

A message that is still in the files tells of the older game: "Grab the key, but don't wake the Sharpclaw." In *Dinosaur Planet* the key lies beside the guard. (Proven)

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
