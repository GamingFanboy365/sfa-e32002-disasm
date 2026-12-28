# Drakor

| Drakor | |
| --- | --- |
| Role | Boss of [Dragon Rock](Dragon-Rock.md) |
| Object | `BossDrakor` (115), type 0x2AB, DLL 0x295 |
| Model | 96, at scale 8 |
| Map | 0x2C "BOSS Drakor" |
| Level folder | `bossdrakor` |

**Drakor** is a black and grey armoured dragon with orange-red wings and a long tail. [Fox](Fox-McCloud.md) fights him in the air, from a hover pad. In this build he has no lines at all. The only text about him is a task: "Defeated Drakor", "Shoot him. It's easy!" (message 0x191).

## Objects

| Object | Name | Type | DLL | Model | Placed |
| --- | --- | --- | --- | --- | --- |
| 115 | `BossDrakor` | 0x2AB | 0x295 | 96 | 1 |
| 116 | `DrakorMissile` | 0x70F | 0x2AA | 895 | Created by the boss |
| 125 | `BossDrakorDeath` | 0x709 | 0x296 | 102 | Created by the boss |
| 117 | `DrakorHoverPad` | 0x714 | 0x2B9 | 891 | 2 |
| 118 | `DrakorEnergy` | 0x7BD | 0x284 | 1184 | 9 |
| 119 | `DrakorCrate` | 0x7BE | 0x10C | 676 | 8 |
| 120 | `DrakorSpellston` | 0x7BF | 0x2A6 | 740 | 1 |

`BossDrakorDeath` sounds like the end of the boss, but it is one of his weapons: a spiked metal ball. The code of the boss drops it like a mine. (Proven)

## The fight

From the code (Proven):

- Drakor flies along set curves.
- He has two attacks, the missile and the mine.
- His life is a counter that is shown on a bar. It starts at 30, a value from his place in the map.
- Only two kinds of hits count, 0x0E and 0x0F. Each takes one point.
- When the counter falls below 0, he explodes, and game bit 0x83C is set.

So he needs 31 hits.

## The Drakor of the older script

He speaks in the [2001 script](Text-files.md), the unused `GAMETEXT.bin`. There he is far more than a boss:

- "Why should I, Drakor be concerned With the fate of a pitiful race of dinosaurs?"
- "We Kamerians did not start the Great War."
- "I can taste your fear animal"

These lines are in the *Dinosaur Planet* ROM of December 2000 too. There, a queen says to [General Scales](General-Scales.md): "You will never get what Drakor has promised you!" So Drakor stood behind Scales. (Probable) In this build that place belongs to [Andross](Andross.md).

A list of bosses in both files gives three names: "GALADON", "KLANADACK" and "DRAKOR". See [Galdon](Galdon.md) and [RedEye](RedEye.md).

## Leftovers

| Object | Name | What is left |
| --- | --- | --- |
| 130 | `BossDrakor_Dumm` | Its code is gone (Proven) |
| 127 | `BossDarkorFlame` | In no map; his name is misspelt |
| 128 | `BossDrakorFireH` | In no map |
| 883 | `WM_BossDrakor` | In no map; actor in sequences 0x20D and 0x228, the second one with [Sabre](Sabre.md) |
| 877 | `WM_BossDrakorhe` | In no map |

`WM` is the prefix of the [Krazoa Palace](Krazoa-Palace.md), so Drakor was once to appear there. (Probable)

The source file `BOSSdrakor_laser.c` is named in the [debug executable](Debug-executable.md). No matching code was found in this build, so he probably lost a laser. The ROM has an object for it, `BossDrakor_Lase`.

## Compared with *Dinosaur Planet*

The ROM has more names for the fight that are gone here: `BossDrakorAster`, `BossDrakorDiamo`, `BossDrakorGalax`, `BossDrakorNebul` and `BossDrakorQuake`. Asteroids, galaxies and nebulas suggest a fight in space. (Probable)

## Sources

1. Disc: `OBJECTS.bin`, `MAPS.bin`, `OBJSEQ.bin`, `gametext`, `GAMETEXT.bin`; code of `main.dol`; file names of the debug executable
2. Object names and text of the *Dinosaur Planet* ROM of December 2000

Categories: Enemies
