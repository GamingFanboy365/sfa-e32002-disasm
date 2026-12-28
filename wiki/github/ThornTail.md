# ThornTail

| ThornTail | |
| --- | --- |
| Role | Peaceful tribe |
| Home | ThornTail Hollow |
| Object | `SH_thorntail` (675), type 0x159, DLL 0x1D8 |
| Model number | 203 |
| Source file | `SHthorntail.c` (both executables) |

The **ThornTail** live in [ThornTail Hollow](ThornTail-Hollow.md). The item text describes them as "Friendly, grass eating Dinosaurs." (message 0x2768). They hand out tips, and one of them keeps uninvited guests away from the WarpStone (0x95).

## In this build

| Object | Name | DLL | Placed |
| --- | --- | --- | --- |
| 675 | `SH_thorntail` | 0x1D8 | 56 in map 0x07 "ThornTail Hollow", 1 in map 0x08 below it |
| 676 | `SH_thorntailani` | 0x0C9 | no (cutscene object) |
| 880, 881 | `WM_thorntailani` | 0x0C9 | no |

- Object 881 has model 12, which is a CloudRunner, not a ThornTail: `SB_Cloudrunner` uses the same number. (Proven)
- The five `DB_egg` objects and `DBstealerworm` in map 0x07 belong to the task "Rescued the ThornTail's eggs" (message 0x166). The prefix DB otherwise belongs to the deleted Diamond Bay. (Probable)

## Text

- They introduce themselves with "Hello stranger, I am a THORNTAIL." (0x93).
- Many lines come in pairs, before and after the Queen EarthWalker is healed, for example "Please help our queen." (0x225) and "The queen is now well thanks to you." (0xA1).

## Messages in the code

`SHthorntail.c` is one of the few source file names left in `main.dol`, with the message "Thorntail entered an invalid state". The [debug executable](Debug-executable.md) has "THORNTAIL: cannot find a node" and "Thorntail %d, is on a network with a deadend": they walk along a network of points.

## Internal names

The *Dinosaur Planet* ROM of December 2000 has `SHthorntail` and `SHthorntailanim` as object names. SH stands for SwapStone Hollow, the older name of their home.

## Sources

- Disc: `OBJECTS.bin`, `MAPS.bin`, `gametext`, `main.dol`, `default.dol`
- Object names in the *Dinosaur Planet* ROM of December 2000

Categories: Characters
