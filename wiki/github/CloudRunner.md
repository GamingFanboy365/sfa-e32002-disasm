# CloudRunner

| CloudRunner | |
| --- | --- |
| Role | Flying tribe |
| Home | [CloudRunner Fortress](CloudRunner-Fortress.md) (map 0x0C) |
| Queen | [Queen CloudRunner](Queen-CloudRunner.md), GateKeeper |
| Engineer | Gradabug |
| To ride | `DR_CloudRunner` (1057), DLL 0x2A0 |

The **CloudRunners** are the winged dinosaurs. [Kyte](Kyte.md) was one of them in *Dinosaur Planet*. They and the [EarthWalkers](EarthWalker.md) "do not see eye to eye" (message 0x4B).

This page is about the tribe. The [queen](Queen-CloudRunner.md) and the [fortress](CloudRunner-Fortress.md) have their own.

## Objects

| Object | Name | Type | DLL | Model | Placed |
| --- | --- | --- | --- | --- | --- |
| 1057 | `DR_CloudRunner` | 0x419 | 0x2A0 | 12 | [Dragon Rock](Dragon-Rock.md) 1, "Rolling Demo - Just In Case" 2 |
| 176 | `CFPrisonUncle` | 0x0C2 | 0x163 | 12 | CloudRunner - Dungeon 1 |
| 181 | `CFGuardian` | 0x0C3 | 0x15C | 139 | CloudRunner Fortress 1, CloudRunner - Dungeon 1 |
| 230 | `CFCloudBaby` | 0x0E4 | 0x160 | 10 | CloudRunner Fortress 4, [ThornTail Hollow](ThornTail-Hollow.md) 1, "Inside Galleon" 1 |
| 231 | `CFAmbientCloudr` | 0x788 | 0x160 | 13 | [Ice Mountain](Ice-Mountain.md) 6, [Walled City](Walled-City.md) 4 |
| 747 | `SB_Cloudrunner` | 0x08C | 0x2A1 | 12 | Ship Battle and [Krazoa Palace](Krazoa-Palace.md) |
| 152 | `CFrunnerstatue` | 0x63D | 0x13A | 865 | CloudRunner Fortress 6 |

Models 12 and 13 are orange-red with yellow wings, a neck band and a chest strap.

`SB_Cloudrunner` is the one that carries [Krystal](Krystal.md) in the fight with the ship.

## Riding a CloudRunner

`DR_CloudRunner` is the flying counterpart of the EarthWarrior. From its code (Proven):

- It starts caged. When free, it stands, and Fox can mount it when he is near.
- In the air it beats its wings, glides and steers.
- It shoots fireballs, object `DR_FireBall` (1059).
- Each hit takes one point of energy. Without energy it lies on the ground until it has some again.

The task texts describe its part at Dragon Rock: "Rescued CloudRunner" (0x189), and then "Destroy the generators but keep an eye on the CloudRunner" (0x18A).

`DR_CloudCallPad` (1133) and `DR_CloudPerch` (1131) belong to it. Both are in no map, while the call pads of the EarthWarrior are placed. `DRPerch` (1094) is in no map either, and its code is gone. (Proven)

## The children

The queen has four children. They are hiding in the fortress, and a toy calls them back: "CLOUDRUNNER CALL" (0x277D). `CFCloudBaby` is placed there four times, once for each. In the code, a child eats the food it gets, then flies away along a route and leans into the turns. (Proven)

## Gradabug

"My name is Gradabug, CloudRunner's chief engineer" (0x11). He tells Fox where the queen is held. `CFGuardian` is probably Gradabug: it is a brown, feathered figure with broken chains on its legs. Its code talks, takes an item and rides the wind lifts that he speaks of. (Probable)

## In the older texts

The [2001 script](Text-files.md), the unused `GAMETEXT.bin`, has "Rescued Cloudrunner" with another hint: "Try getting to the rooms above". The children are won over with a flute there, not with a toy. It also has signs from the fortress that show what the tribe did, and the *Dinosaur Planet* ROM has them too. The jewel mines thank "the Great Kameria Dragon" for their wealth. The treasure rooms open only "when Regal Perches are in use".

## Compared with *Dinosaur Planet*

The ROM of December 2000 already has `DR_CloudRunner`, `SB_Cloudrunner`, `CFGuardian` and `CFPrisonUncle`. `CRCloudRace` is in both as well; here it is object 276 in map 0x2B, "CloudRunner - Race".

## Sources

1. Disc: `OBJECTS.bin`, `MAPS.bin`, `gametext`, `GAMETEXT.bin`; code of `main.dol`
2. Object names and text of the *Dinosaur Planet* ROM of December 2000

Categories: Characters
