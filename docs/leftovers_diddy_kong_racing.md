# Leftovers from Diddy Kong Racing

Six files in the root folder of the kiosk disc come from Rare's *Diddy Kong Racing* (Nintendo 64, 1997). None of them is named in the kiosk program
or in `default.dol`: `TEX.bin`, `FRONTTEXT.bin`, `TRACKS.bin`, `PARTICLES.bin`, `TRIGGERS.bin` (each with a `.tab` file) and `WEATHERTEX.bin`.

The contents, picture by picture, are described in the separate Diddy Kong Racing disassembly project (`docs/star_fox_adventures_demo.md` there). This page is a short summary with the figures
measured again from the disc and the USA ROM, version 7.7:

```bash
python3 tools/unused.py diddy-kong-racing --rom ROM
```

The ROM may be in `.z64` or `.v64` byte order. Without `--rom`, only the disc's side is printed. Confidence levels are those of [unused_content.md](unused_content.md).

| File | On the disc | Compared with the game | Confidence |
| --- | --- | --- | --- |
| `TEX.bin` | 850 textures: 452 for sprites and menus, 398 for models | The pixels of 427 are identical to a texture of the game (261 and 166). 423 are in no texture of the same format and size: earlier or dropped artwork | Proven |
| `FRONTTEXT.bin` | Menu text, 186 places in each language: English 184, French 183, German 184 strings. No Japanese | Different from the game: English 99, 100 and 151, French 151 and 181, German 11 strings | Proven |
| `TRACKS.bin` | 4 landscape models | See below | Proven |
| `PARTICLES.bin` | 79 entries of 24 bytes | The game has 70. 9 are identical | Proven |
| `TRIGGERS.bin` | 120 entries of 160 bytes, particle behaviours | The game has 75. 42 are identical at the same number, 8 more at another number | Proven |
| `WEATHERTEX.bin` | 6 texture numbers: 644, 646, 647, 129, 653, 657 | Same layout as the game's list of weather textures | Proven |

## Landscape models

The models are packed like those of the game: size with the low byte first, the byte 09, then a deflate stream. Their header is shorter.

| Model | Segments | Vertices | Triangles | In the game |
| --- | --- | --- | --- | --- |
| 0 | 4 | 1332 | 871 | All vertices are in level model 2, the hub of Dragon Forest |
| 1 | 1 | 26 | 12 | All vertices are in level model 16, behind the title menu |
| 2 | 2 | 1581 | 1131 | No |
| 3 | 4 | 2120 | 1796 | No |

Models 2 and 3 are probably not from Diddy Kong Racing itself but from the time after it, when *Dinosaur Planet* was still close to its predecessor (Probable).

## How old they are

The file listing `out` on the disc gives the dates that the files had on a developer's computer:

| Date | Files |
| --- | --- |
| 6 January 1999 | `TEX.bin`, `FRONTTEXT.bin`, `TRACKS.bin`, `WEATHERTEX.bin` |
| 22 February 1999 | `PARTICLES.bin`, `TRIGGERS.bin` |

The sizes in the listing are those of the files on the disc. The dates are later than the game, so they show when a file was last copied or written, not when its contents were made.
Because the text and many textures are in an earlier state than in the ROM, the contents of those files come from before the release (Probable).

## Related finds

- `TIMBERHELP.bin` is empty, but named after Timber, the tiger of Diddy Kong Racing. It has the same date as `KRYSTALHELP.bin`, 27 September 1999 (Proven for the name and date).
- `DB_TEXTURES`, `DB_TEXTAB`, `DB_PALETTES`, `DB_SPRITES` and `DB_SPRTAB` hold small pictures. No connection to Diddy Kong Racing was found (Unknown).
- The Nintendo 64 music bank `MUSIC.bin` belongs to *Dinosaur Planet*, see [leftovers_dinosaur_planet.md](leftovers_dinosaur_planet.md).
