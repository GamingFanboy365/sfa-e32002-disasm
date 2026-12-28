# Andross

| Andross | |
| --- | --- |
| Role | Last boss |
| Object | `Andross` (561), type 0x76A, DLL 0x30A |
| Model | 1224, at scale 100 |
| Map | 0x26 "ArWing Level - Andross" |
| Level folder | `arwing` |

**Andross** is the old enemy of the Star Fox team, and the last boss of the game. [Fox](Fox-McCloud.md) fights him in space with the [Arwing](Arwing.md). His head is like a golden mask, with a gem on the forehead. Two purple and red hands with claws float beside it, and there is a pink brain.

The map is described in [Arwing levels](Arwing-levels.md). This page is about the boss.

## Why he is there

The ending explains it (message 0x0E). Andross found "the ancient power of the Krazoa". He trapped [Krystal](Krystal.md), who could channel this power, and used it "to revive himself". A task text gives the surprise away: "The Krazoa was Andross" (0x1A8).

In the fight he has few words: "I will destroy you Fox!" (0x52), "Fox McCloud will die!" (0x54) and "I will not be defeated!" (0x55).

## Objects

| Object | Name | Type | DLL | Model | Placed |
| --- | --- | --- | --- | --- | --- |
| 561 | `Andross` | 0x76A | 0x30A | 1224 | 1 |
| 562 | `Androsslefthand` | 0x76B | 0x30B | 1225 | 1 |
| 563 | `Androssrighthan` | 0x76C | 0x30B | 1226 | 1 |
| 564 | `AndrossBrain` | 0x772 | 0x30C | 1227 | 1 |
| 566 | `AndrossRing` | 0x7E4 | 0x2EB | 1228 | Created by the hands |
| 565 | `ANDAsteroid` | 0x80D | 0x2EB | 1198 | Created by the head |
| 567 | `ANDSilverRing` | 0x819 | 0x2F0 | 1188, 1189 | Created by the head |
| 560 | `ANDSeqObject` | 0x7FD | 0x118 | 1138 | 5 |

## The fight

The head runs the fight. It counts phases from 1 to 6 and has 30 different actions. From the code (Proven):

- **The face** has three weak points. Each takes five hits. When all three are gone, the next phase begins.
- **The hands** take three hits each. A hand that is beaten tells the head. The hands shoot blue rings, `AndrossRing`.
- **The brain** takes ten hits.
- Each new phase gives the hands and the weak points their full count again.
- In some cases the fight goes back by one phase.
- One more spot on the head reacts only to the bombs of the Arwing (`ARWArwingBomb`).

One of the actions works on the speed of the Arwing. Andross probably sucks it in, as he does in the older Star Fox games. (Probable)

## In the 2001 script

The [2001 script](Text-files.md), the unused `GAMETEXT.bin`, already has the task "The Krazoa was Andross", with the hint "There's something strange about that Krazoa". So this end of the story was decided before that text was replaced.

## Compared with *Dinosaur Planet*

The ROM of December 2000 has no object with the name Andross, and its text does not name him. There, [Drakor](Drakor.md) was the power behind [General Scales](General-Scales.md). (Probable)

## Sources

1. Disc: `OBJECTS.bin`, `MAPS.bin`, `gametext`, `GAMETEXT.bin`; code of `main.dol`
2. Object names and text of the *Dinosaur Planet* ROM of December 2000

Categories: Enemies
