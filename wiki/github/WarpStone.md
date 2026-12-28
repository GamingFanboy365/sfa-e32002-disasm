# WarpStone

| WarpStone | |
| --- | --- |
| Role | Character that sends Fox to other places |
| Object | `SH_swapstone` (681) |
| Type | 0x1CC |
| DLL | 0x1DC |
| Model | 213 |
| Place | [ThornTail Hollow](ThornTail-Hollow.md), map 0x07 |
| Older name | SwapStone |

The **WarpStone** is a living rock in ThornTail Hollow. It wakes up after "a thousand years" of rest, complains, and offers to send Fox to other places (message 0x517F). It is the only object of its kind that is placed in a map, although the text speaks of other WarpStones.

## Using it

The film text explains the choices, and the code has a condition for each of them. (Proven from the code, not played)

| Stick or button | Text says | What the code of this build does |
| --- | --- | --- |
| Left | Another WarpStone | Loads map 0x42 "LinkA - Warpstone to Others", act 1. That passage goes on to the title screen, the [Game Front](Game-Front.md) |
| Forward | The Maze | Loads map 0x09 "MazeTest" and uses warp 0x33 |
| Right | [Krazoa Palace](Krazoa-Palace.md) | With a Spirit: map 0x42, act 2, and on to the palace. Without one: refused |
| B | Back to sleep | Ends the talk |

- The answer for "left" looks like a cut made for the demo. The passage still releases the data of map 0x17 [Ice Mountain](Ice-Mountain.md), so that was probably the destination before. (Probable)
- "Forward" depends on a flag. The Maze itself is empty: map 0x09 has two warp points and a start point. The menu label is "Game Well Maze" (0x37E).
- Four game bits stand for the Spirits: 0xBFD, 0x0FF, 0xC6E and 0xC85.
- It cannot send dinosaurs, so [Tricky](Tricky.md) stays behind (message 0x2B9).

The WarpStone likes sweets. The [shop](ThornTail-Store.md) sells a "very tasty, sweet rock" (0x49C) for 10 [scarabs](Scarab.md) (0x2762). A ThornTail complains that its snoring keeps everybody awake (0x88).

## From SwapStone to WarpStone

In *Dinosaur Planet* the player could change between two heroes, [Sabre](Sabre.md) and [Krystal](Krystal.md), and the SwapStones did that. The ROM of December 2000 says so in its text: "To swap to Sabre's Adventure or go to Warlock Mountain, then come and visit me." There the character has a name: "my name is Rubble and I'm a SwapStone." The name Rubble is not used here.

With one hero left there was nothing to swap, and the character became the WarpStone. The files keep the old name. (Proven)

| Where | Old name |
| --- | --- |
| Object | `SH_swapstone`; `SHswapstone` in the ROM |
| Lift next to it | `SH_swaplift` (680, DLL 0x1DB) |
| Folders | `swaphol`, `swapcircle` |
| Debug executable | source file `dswaphollow.c`, sound `MFX_SH_TalkSwapstoneTune` |
| Messages that were missed | "Follow the path to Swapstone Hollow.", "SWAPSTONE CIRCLE" |

| Map name in the ROM | Name here |
| --- | --- |
| "SwapStone Hollow" | "ThornTail Hollow" |
| "SwapStone Circle" | "LightFoot Village" |

## Not in any map

`SHSwapHandLight` (682, model 209) is not placed. `AnimSwapGift` (687) is the gift as a cutscene object; the shop has its own, `SPSwapGift` (952).

## Sources

- Disc: `MAPS.bin`, `MAPINFO.bin`, `OBJECTS.bin`, `WARPTAB.bin`, `gametext`, code of DLLs 0x1DC and 0x264 in `main.dol`, strings of `default.dol`
- Map names, object names and text in the *Dinosaur Planet* ROM of December 2000

Categories: Characters, Dinosaur Planet leftovers
