# BafomDad

| BafomDad | |
| --- | --- |
| Role | Gives the player another life |
| Object | `Duster` (1264), type 0x5A |
| Cutscene version | `DusterAnim` (1265), in no map |
| DLL | 0x11E |
| Model | 695 |

A **BafomDad** is a small animal that brings the player back to life: "A magical creature whose powers can restore life!" (message 0x250). Its model is a round, orange-brown animal with long upright ears. All files call it *Duster*, its name in *Dinosaur Planet*.

## In this build

The animal walks about and stops. It is caught when the player is close to it, and the count goes up by one. (Proven) When the health runs out, the game asks "DO YOU WISH TO USE BAFOMDAD?" (0x3E0) and shows the count.

| Map | Placed |
| --- | --- |
| 0x07 [ThornTail Hollow](ThornTail-Hollow.md) | 4 |
| 0x12 [Moon Mountain Pass](Moon-Mountain-Pass.md) | 4 |
| 0x0C [CloudRunner Fortress](CloudRunner-Fortress.md) | 3 |
| 0x15 [Ocean Force Point](Ocean-Force-Point.md), bottom | 3 |
| 0x10 CloudRunner dungeon | 2 |
| 0x0B [Krazoa Palace](Krazoa-Palace.md), 0x0E [LightFoot Village](LightFoot-Village.md), 0x1B [DarkIce Mines](Dark-Ice-Mines.md) bottom, 0x2B CloudRunner race, 0x48 "LinkH" | 1 each |
| 0x1E "ZNot Used - Inside Galleon" | 1 |

Each one has a game bit, so it can be caught once. There are two oddities (Proven):

- One in the CloudRunner dungeon and the one in the race share bit 0x6A6. Catching one removes the other.
- The one in the DarkIce Mines has no bit.

## The holder

The [ThornTail Store](ThornTail-Store.md) sells a BafomDad Holder, object `SPDusterHolder`. The shop's text calls it a bag: "It allows you to carry a maximum of 10 BaFomDad's, which basically means you can have 10 continues." In this build it does nothing that could be found. The shop takes the scarabs without setting anything, and the code of the animal does not check for a limit. (No reference found)

## The old name

| Where | Name |
| --- | --- |
| Object names | `Duster`, `DusterAnim`, `SPDusterHolder` |
| Map 0x37 | "ZNot Used - Duster Cave" |
| [Debug executable](Debug-executable.md) | "use a Duster" in the code for the end of the game |
| `GAMETEXT.bin`, unused | "USE DUSTER?" and a lesson about the "DUSTER!" |
| `gametext`, used | only "BafomDad" |

The lesson in `GAMETEXT.bin` closes with a promise that nothing on the disc explains: "As well as collecting Dusters for your own good, they hold another secret for you to discover!"

## Sources

- Disc: `OBJECTS.bin`, `MAPS.bin`, `gametext`, `GAMETEXT.bin`; code of DLL 0x11E and the function at 0x801232FC in `main.dol`; strings of `default.dol`
- Object names and text in the *Dinosaur Planet* ROM of December 2000

Categories: Items, Dinosaur Planet leftovers
