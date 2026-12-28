# Sabre

| Sabre | |
| --- | --- |
| Role | Hero of *Dinosaur Planet*; only a name in this build |
| Player object | `Sabre` (object 2), type 0x00 |
| Cutscene object | `AnimSabre` (1151) |
| Other object | `WCSabreChase` (303) |
| Model | None of his own; the objects show Fox |

**Sabre** was one of the two heroes of *Dinosaur Planet*, the Nintendo 64 game that became *Star Fox Adventures*. The other was [Krystal](Krystal.md), and the
player switched between them [1]. He was a wolf, and he had himself replaced an earlier hero, Timber the tiger from *Diddy Kong Racing* [2]. In the E3 2002 build [Fox McCloud](Fox-McCloud.md) has taken his place, but his name
is still in the data.

## In this build

| Object | Name | Type | DLL | Models | Placed |
| --- | --- | --- | --- | --- | --- |
| 2 | `Sabre` | 0x000 | none | 1252, 1, 1253 | no |
| 303 | `WCSabreChase` | 0x508 | 0x2D7 | 1 | no |
| 1151 | `AnimSabre` | 0x538 | 0x0C9 | 1 | no |

Model 1 is Fox: it is also the only model of `AnimFox`. So the three "Sabre" objects are Fox under an old name. (Proven)

The names `Sabre`, `AnimSabre` and `Krystal` are also object names in the December 2000 ROM of *Dinosaur Planet*, where Sabre has more of them, such as `SabreArms` and `SabreBaddie`. (Proven)

## Dialogue in the debug executable

`default.dol` holds a block of about 35 lines. The function at 0x802869F8 prints them; it belongs to the counterpart of `WM_seqpoint`, the cutscene points of [Krazoa Palace](Krazoa-Palace.md). WM probably stands for Warlock Mountain, the older name of Krazoa Palace: objects with that prefix are placed there. Two people talk; one is addressed as Krystal, the other as [Randorn](Randorn.md). Among the lines:

- "Krystal! How Is My Son?"
- "Sabre Is Just Glad Your Alive"
- "You Followed Later With Sabre"
- "Either You Or Sabre Must Find It"

According to them, Randorn is Sabre's father and is dying, and all three came to Dinosaur Planet from another world. The four lines quoted here are also in the *Dinosaur Planet* ROM. (Proven)

`main.dol` has none of them, and neither the word "Sabre" at all. (Proven) Nor does any English `gametext` message name him. (Proven)

## Sources

1. Interview with Phil Tossell of Rare, [Time Extension](https://www.timeextension.com/features/the-making-of-star-fox-adventures-nintendo-was-really-trusting-of-our-ability-to-make-a-great-game)
2. Article with Kev Bayliss, formerly of Rare, 23 February 2021, [Video Games Chronicle](https://www.videogameschronicle.com/features/opinion/dinosaur-planet-leak/)
3. Disc: `OBJECTS.bin`, `main.dol`, `default.dol`; strings of the *Dinosaur Planet* ROM of December 2000

Categories: Characters, Dinosaur Planet leftovers
