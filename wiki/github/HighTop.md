# HighTop

| HighTop | |
| --- | --- |
| Role | Tribe of giants |
| Objects | `DR_HighTop` (1058), `CC_HighTop` (494) |
| DLL | 0x2BA |
| Model | 140, at scale 4 |
| Source file | `DRhightop.c` (debug executable) |

The **HighTops** are the long-necked giants among the dinosaurs. The model is a sauropod in brown and yellow, with dark spots. One stands in [Dragon Rock](Dragon-Rock.md) and one in [Cape Claw](Cape-Claw.md).

## Objects

| Object | Name | Type | DLL | Model | Placed |
| --- | --- | --- | --- | --- | --- |
| 1058 | `DR_HighTop` | 0x484 | 0x2BA | 140 | Dragon Rock - Top 1, "Rolling Demo - Just In Case" 1 |
| 494 | `CC_HighTop` | 0x790 | 0x2BA | 140 | Cape Claw 1 |

## At Dragon Rock

The HighTop is a prisoner behind a forcefield. Two task texts follow each other: "Freed the HighTop", with the hint "Need to dust off your shooting skills" (message 0x187), and "Protected the HighTop", "Keep them off for as long as possible" (0x188).

The code follows the same order (Proven):

1. **Captive**: it moans until game bit 0x62B is set.
2. **Waiting**: it stays until game bit 0x630 is set.
3. **Walking**: it follows a path. The points of the path give it commands, such as lights and scenes.
4. **Rest**: it lowers its body for a while.
5. **Hurt**: it reacts to a hit.

Other states make it stand and walk by the input of a rider.

`DR_Shackle` (1095, four placed) and `DR_BigShackle` (1096, two placed) are in the same map. Their code hangs a chain between two joints of a model. (Proven) That they hold this HighTop is likely, but was not tested.

## At Cape Claw

This HighTop wants gold. "The HighTop has a fondness for all things gold", says the text of the gold bar, and he may help in return (0x4AF). Four `CCgoldbar` (519) and four `CCFoundGoldbar` (520, DLL 0x2B1) are placed in the map. The code has a state that counts up to four. Four game bits show the count, and at four it sets bit 0x3F4. (Proven) What it counts is probably the bars.

## Not used

- `Bronto` (1154, type 0x329) is a cutscene actor with the same model 140. It is in no map, and no reference to it was found.
- `DFanimhightop` (1489) is a cutscene actor without a model. It is in the cast of sequence 0x29E, together with `AnimKyte` and `AnimSwoop`. `DF` stands for Discovery Falls, a place of [*Dinosaur Planet*](Unused-content.md) that is no longer in the game.

## Compared with *Dinosaur Planet*

The ROM of December 2000 has `DR_HighTop`, `CChightop`, `DFanimhightop` and `Bronto`. In its text, a member of "the Hightop tribe" tells [Krystal](Krystal.md) about a shrine that his people dug up. The SharpClaw then "took Randorn and the King Earthwalker away". See [Randorn](Randorn.md).

## Sources

1. Disc: `OBJECTS.bin`, `MAPS.bin`, `OBJSEQ.bin`, `gametext`; code of `main.dol`; file names of the debug executable
2. Object names and text of the *Dinosaur Planet* ROM of December 2000

Categories: Characters
