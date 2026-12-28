# SpellStone

| SpellStone | |
| --- | --- |
| Role | The four stones that hold the planet together |
| Objects | `Spellstone` (1235), `CRSpellstone` (288), and cutscene versions |
| Models | 739, a glowing crystal in a stone frame; 495 in the temples |
| Places to put them | `VFP_SpellPlace` (779), `DFP_SpellPlace` (831) |

The **SpellStones** are the main goal of the story. The Krazoa put two into each of the two Force Point temples to absorb the energy that "continually attempts to break the planet apart" (message 0x3F). [General Scales](General-Scales.md) took them out, and Fox has to bring them back.

## The four stones

Put together from the task list and the messages of General Pepper (0x478 to 0x47B). (Proven)

| No. | Kind | From | To |
| --- | --- | --- | --- |
| 1 | Fire | [DarkIce Mines](Dark-Ice-Mines.md) | [Volcano Force Point](Volcano-Force-Point.md) |
| 2 | Water | [CloudRunner Fortress](CloudRunner-Fortress.md) | [Ocean Force Point](Ocean-Force-Point.md) |
| 3 | Fire | [Walled City](Walled-City.md), after the king of the [RedEyes](RedEye.md) | Volcano Force Point |
| 4 | Water | [Dragon Rock](Dragon-Rock.md) | Ocean Force Point |

Two short descriptions (0x3B0, 0x3B1) say that a stone "contains Dark Matter which holds the planet together". A ThornTail adds a rule from the older story: "only a dinosaur of noble birth may breathe life into the SpellStones" (0x8E).

## On the maps

Only two stones lie in a map. (Proven)

| Object | Map | DLL |
| --- | --- | --- |
| `Spellstone` (1235) | 0x1C "BOSS DarkIce" | 0x0F4 |
| `CRSpellstone` (288) | 0x2B "CloudRunner - Race" | 0x2A6 |

All others appear in cutscenes: `DIMSpellstone` (111), `AnimSpellstone` (287), `VFP_Spellstone` (797) and `DFP_Spellstone` (852). The third and fourth stone have no object of their own in the areas they come from.

The volcano temple has two places for a stone, the ocean temple four. Four is more than the two stones that belong there. `SB_Spellstone` (746), of the galleon, and the doors `DFP_SpellDoor` (855, 856) are in no map.

## How many stones?

| Source | Number |
| --- | --- |
| *Dinosaur Planet* ROM, December 2000 | The queen of the EarthWalkers speaks of six; another text of five |
| `GAMETEXT.bin` on the disc, unused | "four SpellStones were placed inside the Force Point Temples" |
| `gametext`, used | Four |

In the ROM the ocean temple was the Desert Force Point, which is why its objects begin with `DFP`. In the ROM and in `GAMETEXT.bin` each stone has a guardian, a duty that is handed down. The text in use has only the "GateKeeper" of the [SnowHorn](SnowHorn.md).

## Sources

- Disc: `OBJECTS.bin`, `MAPS.bin`, `OBJSEQ.bin`, `gametext`, `GAMETEXT.bin`
- Objects and text in the *Dinosaur Planet* ROM of December 2000

Categories: Items
