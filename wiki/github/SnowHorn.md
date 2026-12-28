# SnowHorn

| SnowHorn | |
| --- | --- |
| Role | Tribe of the ice |
| Home | [SnowHorn Wastes](SnowHorn-Wastes.md) (map 0x0A) |
| GateKeeper | Garunda Te |
| His daughter | Belina Te |
| Name in the files | Mostly "mammoth" |

The **SnowHorn** are woolly mammoths: "Big, furry and friendly!" (message 0x281D). General Scales has made slaves of many of them in the [DarkIce Mines](Dark-Ice-Mines.md).

## Objects

| Object | Name | Type | DLL | Model | Placed |
| --- | --- | --- | --- | --- | --- |
| 362 | `DIMSnowHorn1` | 0x18F | 0x29E | 174 | DarkIce Mines - Top 7, [Ice Mountain](Ice-Mountain.md) 5, DarkIce Mines - Bottom 1 |
| 403 | `DIM2Mammoth` | 0x183 | 0x12E | 174 | DarkIce Mines - Bottom 1 |
| 630 | `NW_mammothhelp` | 0x117 | 0x1CC | 174 | SnowHorn Wastes 1 |
| 631 | `NW_mammothblue` | 0x065 | 0x1CC | 175 | SnowHorn Wastes 1 |
| 632 | `NW_mammothwalk` | 0x147 | 0x1CC | 174 | SnowHorn Wastes 2 |
| 633 | `NW_mammothguard` | 0x195 | 0x1CC | 176 | SnowHorn Wastes 1 |
| 634 | `NW_guardiandaug` | 0x148 | 0x0C9 | 174 | In no map; actor in cutscenes |
| 635 | `NW_animmammoth` | 0x7C2 | 0x0C9 | 174 | In no map; actor in cutscenes |

Model 174 is the red-brown SnowHorn, with bands on its legs. Model 175 is blue-grey. Model 176 wears an orange-red cloth, a helmet and shoulder armour.

## Garunda Te and Belina Te

Garunda Te is "SpellStone GateKeeper of DarkIce Mines" (0x4F3E). Scales told him to open the way or lose his tribe. He refused, and his daughter Belina did it in his place. Father and daughter fell out over it.

[Fox](Fox-McCloud.md) meets Belina in the mines (0xCA). At the end he tells her, "you must forgive your father" (0x288).

Sequence 0x11E shows the story, with `NW_guardiandaug`, [General Scales](General-Scales.md) and three SnowHorn. `NW_guardiandaug` also plays in sequence 0x532.

## Riding a SnowHorn

`DIMSnowHorn1` carries Fox. From its code (Proven):

- It can walk, turn and attack, and it is slower uphill.
- Energy drains while Fox rides. When it is gone, the SnowHorn lies down.
- To get up it wants an item, and it asks twice. The item is probably the alpine root, because the button text list has "Feed Alpine Root" (0x40C).

## The SnowHorn of the Wastes

One module, DLL 0x1CC, runs all five of them and holds several tasks. (Proven)

- A collector of tumbleweeds: after ten, it sets game bit 0x102. The code still has the debug line `noweeds=%d`.
- A quest with an item.
- A walk along a route.

Another task returns an artifact that was stolen years ago, at the time "a strange floating dinosaur" came by (0x48). This is probably the [Shopkeeper](Shopkeeper.md), who sells an artifact for 130 [scarabs](Scarab.md) (0x2759). The reward is the "Call of SnowHorn" challenge.

The horn that calls the tribe is the "HORN OF TRUTH", "Summon the SnowHorn" (0x272A). Its object is `DIMTruthHorn` (393, model 989).

## The older texts

In the [2001 script](Text-files.md), the unused `GAMETEXT.bin`, Garunda Te is not a GateKeeper but "a SpellStone guardian", and he tells of the "great Kameria Dragon". Belina Te has "dishonoured" him.

It also has an ending that was not found in the texts of this build. Belina says she made a big mistake, and her father answers, "No, I'm sorry, You did the right thing". (No reference found)

## Not used

`Mammoth` (148, type 0x05B, model 174) is a SnowHorn without a level name. It is in no map, and no reference to it was found.

## Compared with *Dinosaur Planet*

The ROM of December 2000 already has `DIMSnowHorn1`, `DIM2Mammoth`, `Mammoth` and `NWmammothhelp`, and also `NWmammothsquirt`, a name this build does not have. Garunda Te is in its text as well.

## Sources

1. Disc: `OBJECTS.bin`, `MAPS.bin`, `OBJSEQ.bin`, `gametext`, `GAMETEXT.bin`; code of `main.dol`
2. Object names and text of the *Dinosaur Planet* ROM of December 2000

Categories: Characters
