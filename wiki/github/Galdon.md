# Galdon

| Galdon | |
| --- | --- |
| Role | Boss of the [DarkIce Mines](Dark-Ice-Mines.md) |
| Object | `DIM_Boss` (105), type 0x200, DLL 0x20C |
| Model | 79, at scale 4 |
| Map | 0x1C "BOSS DarkIce" |
| Level folder | `bossgaldon` |
| Source files | `DIMBoss.c`, `DIMbosstonsil.c`, `DIMbossspit.c` (debug executable) |

**Galdon** is the first big boss. It is a monster on many blue-green legs, with a striped, orange-red belly. The text calls it "Boss Galdon" (message 0x432). A text of the [SnowHorn Wastes](SnowHorn-Wastes.md) warns: "A monster hides in the ice!" (0x90). The objects only know it as `DIM_Boss`.

## Objects

| Object | Name | Type | DLL | Model | Placed |
| --- | --- | --- | --- | --- | --- |
| 105 | `DIM_Boss` | 0x200 | 0x20C | 79 | 1 |
| 106 | `DIM_BossGut` | 0x155 | 0x20D | 80 | 1 |
| 107 | `DIM_BossTonsil` | 0x24D | 0x20E | 81 | 1 |
| 108 | `DIM_BossGutSpik` | 0x24C | 0x20F | 82 | 3 |
| 110 | `DIM_BossSpit` | 0x290 | 0x211 | 83 | Created in the fight |
| 113 | `DIMbossfiregrat` | 0x661 | 0x213 | 1131 | 6 |

`DIMBossIceSmash` (109) is the ice that breaks. It comes in twelve pieces, models 84 to 95.

## The fight

The fight goes inside the monster and out again. The tonsil hangs in its throat, and the count of hits on it is kept in game bit 0x20C. From the code (Proven):

| Part | Where | What ends it |
| --- | --- | --- |
| 1 | Outside | One hit on the weak spot, while its light is on |
| 2 | Inside | Three hits on the tonsil |
| 3 | Outside | Three hits. Each counts only early in one of its animations |
| 4 | Inside | Four more hits on the tonsil, seven in all |

The tail is the weak spot of part 1, and the head that of part 3. (Proven)

### Tricky's part

The light of part 1 only comes on while [Tricky](Tricky.md) distracts the monster. It lasts 13 seconds (780 frames). The monster offers him the command for this, "Decoy Move", all the time, but the command is missing from the list of the kiosk build. The player has to wait: after one minute Tricky does it on his own. (Proven in an emulator)

In the recording of [E3 2001](E3-2001-version.md) the list still has the command, with a picture of a dinosaur's head and a question mark. Fox chooses it, the monster turns after Tricky, and Fox hits the tail.

Outside it can walk, turn, stomp, spit, spit fast, breathe, roar and slam. A stomp shakes the camera. In part 3 it picks its attacks from three lists of seven, one list for each life it has left. The music follows the number of lives as well.

At the end the [SpellStone](SpellStone.md) appears, object `Spellstone` (1235).

## The name

- "Boss Galdon" is the only text of this build with the name.
- The lists of bosses in the [2001 script](Text-files.md) (the unused `GAMETEXT.bin`) and in the *Dinosaur Planet* ROM both write "GALADON".

## Compared with *Dinosaur Planet*

The ROM of December 2000 already has `DIM_Boss`, `DIM_BossGut`, `DIM_BossGutSpik`, `DIM_BossSpit` and `DIM_BossTonsil`. So the idea of a fight inside the monster is older than this version of the game. (Probable)

## Sources

1. Disc: `OBJECTS.bin`, `MAPS.bin`, `gametext`, `GAMETEXT.bin`; code of `main.dol`; file names of the debug executable
2. Object names and text of the *Dinosaur Planet* ROM of December 2000

Categories: Enemies
