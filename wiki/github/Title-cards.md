# Title cards

| Title cards | |
| --- | --- |
| Role | Two pictures from the time of two heroes, never shown |
| File | `SCREENS.bin`, 307,232 bytes, with `SCREENS.tab` |
| Pictures | 0 "Sabre's Adventure . . .", 1 "Krystal's Adventure . . ." |
| Loader | DLL 0x011 |

The **title cards** are two full-screen pictures with one line of text each: "Sabre's Adventure . . ." and "Krystal's Adventure . . .". Orange capitals stand slightly above the middle of a black screen; there is nothing else on them. They go back to *Dinosaur Planet*, where the player could
switch between [Sabre](Sabre.md) and [Krystal](Krystal.md) [1].

## The file

| | |
| --- | --- |
| Size of a picture | 320 x 240 |
| Header | width and height as u16, then 12 bytes 0 |
| Colours | RGB5A3, in the tile order of the GameCube |
| `SCREENS.tab` | offsets 0, 153,616 and 307,232, then `FFFFFFFF` |

The ROM of December 2000 has the same two cards in a file of exactly the same size, with the same table. Only the storage differs: rows of 16-bit pixels for the Nintendo 64 there, GameCube tiles here. Once both are decoded, all 76,800 pixels of each card are equal. So the cards were converted for the GameCube, although the kiosk game has no use for them. (Proven)

## Why they never appear

DLL 0x011 is a small module that exists only for this file.

| Step | Finding | Confidence |
| --- | --- | --- |
| Asking for a card | The only call found is in the drawing function of the object `WM_Galleon` (904), at 0x801F0F10. It always asks for picture 1, Krystal's | Proven for calls through the module's own pointer |
| Having the object | `WM_Galleon` is in no map. `WM_ObjCreator` (905) could create it, but that object is in no map either | No reference found |
| Drawing the card | The module loads the picture, keeps its address at 0x803C6FE0 and sets a "show" flag at 0x803C6FE8. No code reads that flag, and the address is used only to load and free the picture | Proven |

So Sabre's card is never even asked for, and Krystal's could at best be loaded without being seen.

`WM_Galleon` is the galleon of Krazoa Palace, once called Warlock Mountain: its model, number 143, is one of the two models of `SB_Galleon`, the ship of the opening battle. In *Dinosaur Planet* the card for Krystal's part probably came up while the ship arrived there. (Models: Proven; use: Probable)

## Related

- `splashScreen.bin` holds a title picture with the line "Dinosaur Planet" below the Star Fox name.
- [Unused content](Unused-content.md) and [Storyboards](Storyboards.md) have more from the same time.

## Sources

1. Interview with Phil Tossell of Rare, [Time Extension](https://www.timeextension.com/features/the-making-of-star-fox-adventures-nintendo-was-really-trusting-of-our-ability-to-make-a-great-game)
2. Disc: `SCREENS.bin`, `SCREENS.tab`, `OBJECTS.bin`, `MAPS.bin`; code of `main.dol` at 0x800E8758 to 0x800E8900 and 0x801F0F10
3. `SCREENS.bin` of the *Dinosaur Planet* ROM of December 2000

Categories: Unused content, Dinosaur Planet leftovers
