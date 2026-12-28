# Enemies

| Enemies | |
| --- | --- |
| Common module | DLL 0x0CC, objects 46 to 65 and 91 to 98 |
| Most frequent | [SharpClaw](SharpClaw.md) (124 placed), `WB` (38) |
| Bosses | [Galdon](Galdon.md), [Drakor](Drakor.md), the king of the [RedEye](RedEye.md), [General Scales](General-Scales.md), [Andross](Andross.md) |

This page lists the common enemies of the build: what they are called on the disc, where they stand and how much they take. The names are those of the object file. The game itself almost never names them. The SharpClaw have [their own page](SharpClaw.md).

Object names are cut to 15 characters. "In no map" does not mean unused, because code can create objects as well.

## Enemies of DLL 0x0CC

One module runs most enemies. At the start it looks at the type of the object and sets it up as one of its kinds. (Proven)

| Object | Name | Type | Model | Placed |
| --- | --- | --- | --- | --- |
| 46 | `GuardClaw` | 0x0D8 | 26 | [SnowHorn Wastes](SnowHorn-Wastes.md) 1, map 0x0F 1 |
| 47 | `GCRobotPatrol` | 0x613 | 27 | [CloudRunner Fortress](CloudRunner-Fortress.md) 13 |
| 48 | `Vambat` | 0x3FE | 59 | [ThornTail Hollow](ThornTail-Hollow.md) 3, CloudRunner Fortress 1, DarkIce Mines - Top 1, Magic Cave 1 |
| 49 | `Firebat` | 0x7C6 | 59 | [LightFoot Village](LightFoot-Village.md) 1 |
| 50 | `HagabonMK2` | 0x7C8 | 45 | [Krazoa Palace](Krazoa-Palace.md) 12, [Ocean Force Point](Ocean-Force-Point.md) 5, Test Of Skill 2 |
| 51 | `Mikaladon` | 0x642 | 47, missing | |
| 52 | `SpittingEba` | 0x457 | 51 | [Dragon Rock](Dragon-Rock.md) 1 |
| 53 | `MutatedEba` | 0x458 | 54 | "ThornTail Hollow - Undergro" 4 |
| 54 | `Rachnop` | 0x25D | 34 | |
| 55 | `PinPon` | 0x251 | 43 | Ocean Force Point 6, CloudRunner Fortress 4, LightFoot Village 4 |
| 56 | `WB` | 0x4D7 | 48 | ThornTail Hollow 20, [Volcano Force Point](Volcano-Force-Point.md) 5, [Moon Mountain Pass](Moon-Mountain-Pass.md) 5, and 8 in four other maps |
| 57 | `Weevil` | 0x369 | 49, missing | |
| 58 | `BattleDroid` | 0x427 | 63 | |
| 59 | `Kooshy` | 0x58B | 41, missing | |
| 61 | `HoodedZyck` | 0x4AC | 40 | Dragon Rock 5 |
| 62 | `FireCrawler` | 0x6A2 | 61 | Dragon Rock 1 |
| 63 | `RedEye` | 0x6A3 | 60 | [Walled City](Walled-City.md) 4 |
| 64 | `ShadowHunter` | 0x6A4 | 62, missing | |
| 65 | `SwampStrider` | 0x6A5 | 64, missing | |

"Missing" means that no `MODELS.bin` on the disc has the model. (Proven)

What some of them look like:

- `GuardClaw` is a blue SharpClaw with a big two-horned staff. It guards a way, and "GuardClaws cannot resist" a distraction (message 0x2713).
- `GCRobotPatrol` is a flying robot like a saucer.
- `Vambat` and `Firebat` are the same black bat.
- `HagabonMK2` is a green and purple jellyfish.
- `WB` is a green flying creature, like a small dragon.
- `HoodedZyck` is a green beetle.
- `FireCrawler` is green and spiked, like an ankylosaur.
- `Rachnop` is a scorpion with black and white stripes. Its model is only in the level folder `insidegal`, of a map that the game does not use.

## Enemies with their own module

| Object | Name | Type | DLL | Model | Placed |
| --- | --- | --- | --- | --- | --- |
| 37 | `ChukChuk` | 0x2CA | 0x0CF | 50 | SnowHorn Wastes 5, DarkIce Mines - Top 3 |
| 38 | `Kaldachom` | 0x337 | 0x0D8 | 46 | Moon Mountain Pass 14 |
| 39 | `Grimble` | 0x2B9 | 0x0D3 | 42, missing | |
| 40 | `Snipluck` | 0x306 | 0x0D1 | 32 | SnowHorn Wastes 2, DarkIce Mines - Top 1 |
| 41 | `Snaplack` | 0x1DA | 0x0CD | 30 | DarkIce Mines - Top 3 |
| 43 to 45 | `TumbleWeedBush2` to `4` | 0x3FD, 0x4B9, 0x4BE | 0x0D4 | 55, 56 | SnowHorn Wastes 1, ThornTail Hollow 2 |
| 66 | `Hagabon` | 0x59D | 0x0E1 | 44, missing | |
| 67 | `SwarmBaddie` | 0x5A3 | 0x0E2 | none | |
| 68 | `WispBaddie` | 0x5A6 | 0x0E3 | none | |
| 97 | `CannonClaw` | 0x2FC | 0x0D2 | 20 | DarkIce Mines 2, [Cape Claw](Cape-Claw.md) 1 |
| 1044 | `DBstealerworm` | 0x539 | 0x287 | 33 | ThornTail Hollow 1 |

`Kaldachom` looks like a blue-green stump with claws, and `Snaplack` is a worm. `CannonClaw` uses the model of the Snowclaw.

The Skeetlas of [Dragon Rock](Dragon-Rock.md) are one of the few enemies that the text names: "Skeetlas! Fox, look!" (0xD7). Their objects are `DR_BigSkeetla` (1082, model 37) and `DR_SmallSkeetla` (1083, model 38), both with DLL 0x23D. Neither is placed in a map.

## Life

Every placed enemy has a byte for its life in the map file. If it is 0, the game uses 6. DLL 0x0CC reads this byte too, but then replaces it for many kinds. (Proven)

| Kind | Life set by the code |
| --- | --- |
| General Scales, as a boss | 160 |
| SharpClaw Assassin | 60 |
| SharpClaw Soldier, Commander | 50 |
| `FireCrawler` | 50 |
| SharpClaw Snowclaw, Grunt | 40 |
| `RedEye` | 30 |
| `ShadowHunter` | 15 |
| `MutatedEba` | 10 |
| `sharpclawShadow` | 1 |

So the numbers that the designers gave to single SharpClaw, such as 12 for two Grunts in ThornTail Hollow, have no effect. (Probable) They are perhaps from a time before the code set the life.

For some kinds the life does not matter, because every hit that counts kills them: `HagabonMK2`, `HoodedZyck`, `Mikaladon`, `PinPon`, `Rachnop`, `Vambat`, `WB` and `Weevil`. (Proven) The files for `GuardClaw` and `GCRobotPatrol` never take life away, so no hit kills these two. (Proven for these files)

Of the enemies with their own module, `Snaplack` has 4, `Snipluck` has 2 and `Kaldachom` has 1. `ChukChuk` has 1 or 2 in SnowHorn Wastes.

## Weapons

The weapon of a SharpClaw is an object of its own, `SCweaponT1` to `SCweaponT4`. Snowclaw, Grunt and Shadow carry the first, Soldier the second, Commander the third and Assassin the fourth. They get it only if a byte of their place in the map says so. (Proven)

## Not used

- `Grimble` is in no map and has no model, but its whole behaviour is still in the code (`rope_baddie.c` in the debug executable). (Proven)
- `BattleDroid` has its own model, in the level folder `desert`. The code gives it only the default behaviour, a file of empty functions. (Proven) Put into a map as a test, it unfolds and stands up.
- `KooshyHill` (60) has lost its code. (Proven)
- `Kooshy`, `Mikaladon`, `Weevil` and `ShadowHunter` still have their own code, but no model on the disc and no place in a map. (Proven)
- Type 0x281 is handled like a `GuardClaw`, but no object has this type. (Proven)

See [Unused content](Unused-content.md) for what `BattleDroid`, `SwarmBaddie` and `WispBaddie` look like in the game.

## Compared with *Dinosaur Planet*

The ROM of December 2000 has `GuardClaw`, `RobotPatrol`, `PinPonBaddie`, `SwarmBaddie`, `WispBaddie`, `SkeetlaWall` and `DBstealerworm`. The names `Vambat`, `Hagabon`, `Mikaladon`, `Rachnop`, `Weevil`, `Kooshy`, `HoodedZyck`, `FireCrawler` and `RedEye` are not in it.

## Sources

1. Disc: `OBJECTS.bin`, `MAPS.bin`, `MODELS.bin`, `gametext`; code of `main.dol`; file names of the debug executable
2. Object names of the *Dinosaur Planet* ROM of December 2000

Categories: Enemies
