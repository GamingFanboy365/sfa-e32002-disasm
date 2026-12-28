# SharpClaw

| SharpClaw | |
| --- | --- |
| Role | Common [enemies](Enemies.md) |
| Leader | [General Scales](General-Scales.md) |
| DLL | 0x0CC |
| Placed | 124, in 16 maps |
| Source file | `sharpClaw.c` (debug executable) |

The **SharpClaw** are the soldiers of General Scales. The text explains where they come from: the second moon of Dinosaur Planet crashed, and creatures from space turned some dinosaurs into "a mutant race of dinosaurs called the SharpClaw!" (message 0x3F1).

## Kinds

| Object | Name | Type | Model | Scale | Placed |
| --- | --- | --- | --- | --- | --- |
| 91 | `sharpclawSnowcl` | 0x13A | 20 | 1.0 | 35 |
| 92 | `sharpclawGrunt` | 0x011 | 21 | 1.0 | 70 |
| 93 | `sharpclawSoldie` | 0x5E1 | 22 | 1.125 | 7 |
| 94 | `sharpclawComman` | 0x5B7 | 24 | 1.4 | 2 |
| 95 | `sharpclawAssass` | 0x5B8 | 23 | 1.2 | 10 |
| 96 | `sharpclawShadow` | 0x5B9 | 21 | 1.0 | 0 |

Names are cut to 15 characters; the full words are probably Snowclaw, Soldier, Commander and Assassin.

`sharpclawShadow` is in no map and has the model of the Grunt. (Proven not placed; whether code creates it was not checked)

## Where they are

| Kind | Maps |
| --- | --- |
| Snowclaw | SnowHorn Wastes 14, DarkIce Mines - Top 12, DarkIce Mines - Bottom 7, Ice Mountain 2 |
| Grunt | CloudRunner Fortress 29, Krazoa Palace 8, Test Of Combat 8, Cape Claw 5, ThornTail Hollow 4, Volcano Force Point 4, "Rolling Demo - Just In Case" 4, "LinkI - CloudRunner2Race" 3, LightFoot Village 2, Ocean Force Point - Top 2, "ZNot Used - Krazoa Shrine" 1 |
| Soldier | Volcano Force Point 7 |
| Commander | Ocean Force Point - Top 2 |
| Assassin | BOSS Scales 8, Test Of Combat 2 |

## Relatives

DLL 0x0CC also runs `BossGeneralScal` (98, map 0x28 "BOSS Scales"), `GuardClaw` (46, model 26, one in SnowHorn Wastes and one in map 0x0F) and `GCRobotPatrol` (47, 13 in [CloudRunner Fortress](CloudRunner-Fortress.md)).

These use a SharpClaw model with other code: `CFPrisonGuard` (170), `CannonClaw` (97), `CRSnowClaw` to `CRSnowClaw3` on the bikes of the race, and `CFIllusionClaw` (1524).

## In the text

- Fox can disguise himself: "Put on this disguise and you'll look like a SharpClaw." (0x3B4). See the note on `krystalIsClaw` in [Krystal](Krystal.md).
- In the [E3 2001 version](E3-2001-version.md) the disguise was a "HOLOGRAM PROJECTOR", sent down by [Slippy](Peppy-Slippy-and-ROB.md): "They are pretty ugly so you might not notice the difference!" The older item list calls it "SHARPCLAW ILLUSION". (Proven)
- The army breeds PukPuk birds for their eggs (0x249), and General Scales powers it with fuel barrels (0x378).
- The spelling varies: "SharpClaw", "Sharpclaw", "SharpClaws".

## Sources

- Disc: `OBJECTS.bin`, `MAPS.bin`, `gametext`, `default.dol`

Categories: Characters, Enemies
