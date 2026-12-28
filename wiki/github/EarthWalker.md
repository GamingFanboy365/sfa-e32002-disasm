# EarthWalker

| EarthWalker | |
| --- | --- |
| Role | Tribe of [Tricky](Tricky.md) |
| Home | [Walled City](Walled-City.md) (map 0x0D) |
| King | GateKeeper; object `WCKingEarthWalk` (292), DLL 0x2D3 |
| Queen | `SH_queenearthwa` (674), DLL 0x1D7 |
| To ride | `DR_EarthWarrior` (1055), DLL 0x29F |

The **EarthWalkers** are the horned dinosaurs of the royal family. "My dad's a king EarthWalker" is how [Tricky](Tricky.md) introduces himself (message 0x4F0A). Their home, the [Walled City](Walled-City.md), is "currently overrun by the RedEye Tribe" (0x3EB, see [RedEye](RedEye.md)).

## Objects

| Object | Name | Type | DLL | Model | Placed |
| --- | --- | --- | --- | --- | --- |
| 292 | `WCKingEarthWalk` | 0x500 | 0x2D3 | 1091 | Walled City 2 |
| 293 | `WCEarthWalker` | 0x7DC | 0x2D3 | 11 | Walled City 9 |
| 674 | `SH_queenearthwa` | 0x158 | 0x1D7 | 202 | maps 0x08 and 0x47, one each |
| 1055 | `DR_EarthWarrior` | 0x416 | 0x29F | 11 | [Dragon Rock](Dragon-Rock.md) 2, Walled City 1 |
| 907 | `WM_deaddino` | 0x13D | 0x2D3 | 11 | [Krazoa Palace](Krazoa-Palace.md) 5 |
| 1132 | `DR_EarthCallPad` | 0x733 | 0x2C9 | 945, 946 | Dragon Rock 1, Walled City 1 |

The five "dead dinosaurs" of the palace use the model of the tribe. That fits the text: the king "sent us to protect this sacred Palace" (0x50B5).

Three looks can be told apart. The common EarthWalker is brown, with metal armour on the frill and a dark saddle cloth. The king wears red and gold armour and has metal tips on his spikes. The queen has a purple pattern and a wide, rounded frill.

## In the story

- **The queen** lies ill in [ThornTail Hollow](ThornTail-Hollow.md) and is healed with six [GrubTubs](GrubTub.md) (0x45F).
- **The king** is held in the Walled City. The queen tells Fox that he "IS the GateKeeper" and that he hid his powers behind a seal (0xA6).
- Once free, he says that General Scales gave the [SpellStone](SpellStone.md) to the RedEye king (0x205).

## The EarthWarrior

`DR_EarthWarrior` carries Fox on its back. From its code (Proven):

- Its states are stand, turn, walk and run, attack, hurt, collapsed, and letting the rider off with B.
- It has energy. Each hit takes one point, and at 0 it collapses.
- Its attack is stronger while it runs.
- A command of the rider gives back 12 energy, with a mouth sound. This is probably feeding.

`DR_EarthCallPad` calls it: if the game bit of the pad is set, the pad loads the object group of the EarthWarrior and plays its scene. (Proven)

The task texts of Dragon Rock speak of a "Rescued EarthWalker" (0x185), and add "The EarthWalker has both speed and strength" (0x186).

## Not used

- `WCQueenEarthWal` (290, model 202) is a queen for the Walled City. It is in no map, and no reference to it was found.
- `AnimKingEarthWa` is a king for cutscenes. No cutscene names it. (No reference found)
- `DR_EarthSaddle` (1052, model 875) is in no map, and its code is gone. (Proven)

The queen for cutscenes, `AnimQueenEarthW` (291), is used: it is an actor of sequence 0x3B1.

## The 2001 script

The unused `GAMETEXT.bin` holds the [2001 script](Text-files.md):

- The queen speaks only the language of the dinosaurs at first: "Vesujo, ohw ehj Miyzh."
- The king is a "Guardian". In this build the word is GateKeeper.
- The prisoner of Dragon Rock is "Rescued Earthwalker from Skeeta's". A line of this build is probably about him, too: "Skeetlas! Fox, look!" (0xD7, see [Enemies](Enemies.md)).

## Compared with *Dinosaur Planet*

The ROM of December 2000 already has `DR_EarthWarrior`, `WCKingEarthWalk`, `WCQueenEarthWal`, `AnimKingEarthWa` and `SHqueenearthwal`. It has no object called `WCEarthWalker`. One of its tasks is "KING EARTHWALKER ACTIVATES THE SPELLSTONE".

## Sources

1. Disc: `OBJECTS.bin`, `MAPS.bin`, `OBJSEQ.bin`, `gametext`, `GAMETEXT.bin`; code of `main.dol`
2. Object names and text of the *Dinosaur Planet* ROM of December 2000

Categories: Characters
