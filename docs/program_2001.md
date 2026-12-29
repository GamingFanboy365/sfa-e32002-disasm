# Running the program of 2001

`files/default.dol` is a debug program of about May 2001 that lies unused on the E3 2002 disc (see [debug_build.md](debug_build.md)). It does not start as it is, because the data beside it is a year newer.
`tools/boot_2001.py` converts the data of **your own disc** into the forms that this program reads, changes a few places in the program, and writes a new image:

```
python3 tools/boot_2001.py your_disc.iso            # build/program_2001.iso, starts in the level select
python3 tools/boot_2001.py your_disc.iso --menu     # starts in the menu of the developers
```

It takes about ten seconds and needs Python only. The image is game data: keep it to yourself. Everything below was seen in the emulator Dolphin, never on a console.

This is the *original program with converted data*. [reconstruction.md](reconstruction.md) describes the other way: the program of 2002, made to look like the earlier versions.

## What runs

| Part | State |
|---|---|
| Menu of the developers | "Dino Planet / Development System" with Play Map, Texture Viewer, Model Viewer, Start Game, Save Game Manager and more; "Code Version 1.3705 03/01/01 16:09 ptossell" (**Proven**). Its entries were not tried |
| Level select | Planet, islands, Arwing, Great Fox, name plate, briefing with the speaker's moving picture. Left and right choose, A opens the briefing, A again starts the level (**Proven**) |
| ThornTail Hollow | Fox walks, runs, collides, casts a shadow and draws the staff; river, waterfall, trees, night sky, map (**Proven**) |
| CloudRunner Fortress | Fox walks and climbs a ledge (**Proven**) |
| Test of Fear | Fox stands on the circle of the shrine and can walk; the test itself was not tried (**Proven**). A recording from the show has a fight there, see [reconstruction.md](reconstruction.md#test-of-fear) |
| Dark Ice Mines Boss | Briefing and loading work, then only a blue gradient with two counters. Cause **Unknown** |

The level select agrees with the E3 2001 trailer in its plate, the layout of the briefing, Slippy's words and the line "TM & © 2001 NINTENDO / RARE". The trailer also has boxes with "level: choose, select" and "map: rotate, zoom"; those words are not in this program (**Proven**).
General Pepper speaks for ThornTail Hollow, Peppy for CloudRunner Fortress, Slippy for the boss. The text for Test of Fear is signed by ROB, but the picture is Slippy (**Proven**).

## What differs in the data

| Data | Difference | Evidence |
|---|---|---|
| Packed data | The program unpacks LZO1X, the disc has zlib: a decoder of our own is added (`tools/sfa/program2001_inflate.c`) | Proven |
| Models | Other header and display list records; without header flag 0x10 nothing is drawn | Proven |
| Terrain | Other header, no separate height, positions without fraction bits | Proven |
| `MAPS.bin` | The object list is part 4 of 7, on the disc part 6 | Proven |
| `OBJECTS.bin` | Header of 0xB8 bytes instead of 0xA0; other module numbers | Most fields Proven by use. Bytes 0x8E to 0x93 are the collision state (0x74 to 0x79 on the disc) |
| `TEXTABLE.bin` | Sends 67 or more interface pictures of 2001 to an 8x8 test picture | Proven |
| `TEX0` | The pictures of the letters, 594 to 752, are in none of the usable banks | Proven |
| `TEX1` | Pictures of terrain and models are named by their place in the bank, not through `TEXTABLE.bin` | Proven |

The program also has limits that the newer data breaks: 64 maps (`globalma.bin` goes to 74), 700 bytes for the head of a map (eight maps need more), and 764 modules (newer plants, counters and lights have none).

## What is missing

- Enemies and several objects: the disc gives them one shared module, 0xCC, that this program does not have.
- ThornTails, Tricky and other characters were not seen. Cause **Unknown**.
- The levels are dark, although the clock of the program stands in the afternoon. Cause **Unknown**.
- The status pictures of 2001 are not on the disc. Their places stay empty.
- Sound: the program asks for `/audio/starfox.*`, which the disc does not have.
- Cutscenes, saving and changes from one map to another were not tried.

## What is ours, and no evidence

- The shapes of the letters come from the 2002 `gametext` files, only their spacing is original.
- Frame and colour of the briefing window, frame of the speaker, and the oval emblem.
- The start directly in the level select, and two starting points in `WARPTAB.bin` (0x61 and 0x63).
- Fox as the player's first model. The program names the object Krystal and lists her model first; the films show Fox.
- Pictures, models and animations that a folder lacks are taken from other folders of the disc.
- A failed check of the program prints its message and goes on, instead of stopping.
