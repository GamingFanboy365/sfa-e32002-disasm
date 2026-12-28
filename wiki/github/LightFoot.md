# LightFoot

| LightFoot | |
| --- | --- |
| Role | Tribe of small, quick dinosaurs |
| Home | [LightFoot Village](LightFoot-Village.md) (map 0x0E) |
| Leader | Chief LightFoot, `SC_chieflightfo` (711) |
| Champion | Musclefoot, `SC_musclelightf` (717) |
| DLL | 0x1E1 |

The **LightFoot** are raptors who trust nobody: "I am Chief LightFoot, and we don' like thieves!" (message 0xB9). They keep a chamber of the Krazoa hidden under their village, and Fox may enter it only after the "LightFoot Tests" (0xE6).

Their object names begin with `SC`, for SwapStone Circle, an older name of the area. The [2001 script](Text-files.md) (the unused `GAMETEXT.bin`) calls it the "Land of the trespassing lightfoots".

## Objects

| Object | Name | Type | DLL | Model | Placed |
| --- | --- | --- | --- | --- | --- |
| 711 | `SC_chieflightfo` | 0x292 | 0x1E1 | 295 | LightFoot Village 1 |
| 712 | `SC_lightfoot` | 0x27B | 0x1E1 | 296 | LightFoot Village 6 |
| 713 | `SC_babylightfoo` | 0x27C | 0x1E1 | 297 | LightFoot Village 20 |
| 717 | `SC_musclelightf` | 0x713 | 0x1E1 | 298 | LightFoot Village 1 |
| 509 | `CClightfoot` | 0x0A6 | 0x1B0 | 454 | [Cape Claw](Cape-Claw.md) 1 |

- The chief is yellow-green, with long feathers.
- The children are red and wear a cloth.
- Musclefoot is big and red-brown, with green paint and coloured feathers.
- The LightFoot of Cape Claw is red, with a feather on its head and blue paint.

## A model that is missing

The six ordinary LightFoot use model 296. No `MODELS.bin` on the disc has this model. (Proven) The game shows a coloured box for such an object, because the entry of a missing model leads to the test box at the start of the file. The cutscene version, `SC_animlightfoo` (714), uses the same number. So the village has its chief, its champion and its children, but no picture for the common people.

## Behaviour

The shared module has these parts (Proven):

- **Idle**: one of seven animations at random, and a look at the player.
- **Flee**: runs from the player and turns away from walls.
- **Work**: plays a list of animations, switched by a game bit.

## The tests

| Test | Objects | Text |
| --- | --- | --- |
| Totem poles | `SC_totempole` (731), six placed | Reach all four within the "all time record of 4m 30secs" of Musclefoot (0x2F8) |
| Strength | `SC_totemstrengt` (739), DLL 0x1E8 | Press A as fast as possible: "Only the strongest can push him into the pit!" (0x2FB) |

In the code of the second test, each release of A works against a push of Musclefoot that grows with time. (Proven)

A task text tells of another pole: "Escaped from the LightFoot Pole", with the hint to use the flame of a [CloudRunner](CloudRunner.md) (0x15B). `SC_totembond` (733, DLL 0x1E7) is probably that pole.

## Not used

`LFweaponT1` (27, model 117) and `LFweaponT2` (28, model 118) are two weapons for the tribe. They are in no map, and their code is gone. (Proven) Such weapons are normally held by enemies like the [SharpClaw](SharpClaw.md), so LightFoot were perhaps once meant to fight. (Probable) The ROM of *Dinosaur Planet* has a task "DEFEATED THE LIGHTFOOT", which fits.

## Compared with *Dinosaur Planet*

The ROM of December 2000 has `SC_lightfoot`, `SC_babylightfoo`, `SC_chieflightfo` and `CClightfoot`, and also `SC_lightfootSpe`, which this build lacks. The words of the chief are nearly the same there, and so is the task of the poles: "KYTE'S FLAME COMMAND WILL GET YOU OUT". In this build the flame comes from a CloudRunner.

## Sources

1. Disc: `OBJECTS.bin`, `MAPS.bin`, `MODELS.bin`, `gametext`, `GAMETEXT.bin`; code of `main.dol`
2. Object names and text of the *Dinosaur Planet* ROM of December 2000

Categories: Characters
