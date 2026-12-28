# Data tables of the shipped executable

How the data of `sys/main.dol` (`GSAJ01_E3`) is laid out, and which parts no code was found to read.

- Objects with one element type have `data:` in `config/GSAJ01_E3/symbols.txt`.
- Tables of records have a row in `symbols/GSAJ01_E3/structs.tsv`: record size, fields and the functions that read them.
- `tools/type_data.py` finds the reads (`report`), records the certain types (`write`) and tests the sums (`check`).

An object is typed by how code reads it, not by how it looks. A field called `unk<offset>` has a proven size and kind, but its meaning
is unknown. `pad` is zero in every record and never read. `raw` holds something that no code was found to read.

Confidence words: **Proven** (shown by code or data), **Probable** (fits, not certain), **No reference found** (a search found nothing),
**Unknown**.

"N64" below is the [Dinosaur Planet disassembly](https://github.com/GamingFanboy365/dplanet-disasm), the same engine on the Nintendo 64.
It is used as evidence only where a table holds the same values and code there reads it.

## Main record types

| Table | Record | Content | Confidence |
|---|---:|---|---|
| `0x802B8BB0` | 146 x 0x20 | Text windows: position at +8 and +0xA, scale at +0xC. `gametext_func00_80015664` reads them | Proven |
| `0x802BA360` | 42 x 0x10 | Characters of the built-in font: code, place in the texture, spacing | Proven |
| `0x80309050` and 12 more | 44 x 0x3C | Menu items for `picmenu_func01`: text number, position, texture, flags, and the next item for up, down, left and right | Proven |
| `0x8030B188` | 10 x 0x98 | Screens of the credits (`dll_040_func01`): up to nine entries of 0x10 bytes, their count at +0x94 | Proven |
| `0x8030A630` and 3 more | 49 x 0x20 | Elements of the front end, with position, four signed bytes at +0xC and a float at +0x10 | Proven, meaning mostly Unknown |
| `0x8030C908` and 34 more | 347 x 0xC | Moves of enemies: a float, flags, the animation at +8 and two more bytes | Proven |
| `0x8030CE84` and 6 more | 72 x 0x10 | The longer form of the same record; +0xB is the next move | Proven |
| `0x80315C48` and 3 more | 64 x 0x14 | What an object does when hit: two sounds, animation, speed. Read by `objHitReact` | Proven |
| `0x803174A0` | 60 x 0xC | Shop items: +1 to +3 are three prices. `SPShop_init` picks one at random and stores it at +5 | Proven |
| `0x80323598` | 28 x 0xB0 | Attacks of the player, read by the functions of `fox` and `player` | Proven, meaning mostly Unknown |
| `0x8031E238` and 4 more | 5 x 0x3C | Video modes (`GXRenderModeObj` of the Dolphin SDK) | Proven |
| `0x8031DA08` | 8 x 0x26 | Timing of the video modes, read by the `VI` library | Proven |
| `0x8031DF28`, `0x8031DF58` | 12 x 4 each | `XYNTSC` and `XYPAL`: how often the controllers are read, by sampling rate | Proven |

Other tables of interest:

- `gSineQuarterTable` (`0x802B4260`): 513 floats, a quarter of a sine wave. Two functions of `main/animdecode.c` form its address, but
  neither loads from it: the console version works the sine out instead. The type comes from the N64, where the same 2,052 bytes are read as
  floats by `func_8001B6F0`.
- `dspMixerProgram` (`0x80320440`): the program of the sound processor, sent to it by `salInitDsp`.
- `0x80309634`, `0x80309C58`, `0x8030AEB0`: three numbers each, handed to `picmenu_func01`. This executable stores the address and never
  loads it again. On the N64 `picmenuUpdate` plays them as sounds.

## Data that no code was found to read

For every range below, the whole executable was searched for its address: words in the data, address pairs in the code, and offsets from the
two small-data registers. "Nothing points to it" means that this search was empty, so the data is **probably** unused.

| Address | Size | What it looks like | What refers to it |
|---|---:|---|---|
| `0x8030D11C` | 0x2D8 | Enemy moves: the pattern of the neighbouring 0xC and 0x10 byte records | Nothing points to it |
| `0x8030D40C` | 0x2A8 | The same | Nothing points to it |
| `0x8030D6CC` | 0x298 | The same | Nothing points to it |
| `0x80322F10` | 0x144 | Curves of floats, next to the curves of the player | Nothing points to it |
| `0x80309CE0` | 0xE0 | 200 zero bytes, then eleven numbers of 16 bits | Only as the start of the front end's data; no read below +0x210 |
| `0x802FD030` | 0xAC | 43 numbers from 0x34 to 0x44. The N64 has the same values, also without a reader | Only as the start of the strings of `track` |
| `0x80319AFC` | 0x38 | Nine floats of 0.005, then five small numbers | Nothing points to it |
| `0x802FE3A8` | 0x30 | Pairs of -50, 0, 50 and 100. The N64 has the same values, also without a reader | Only as the start of the data of `newclouds` |
| `0x8030E468`, `0x8030E5E4`, `0x8030E78C` | 0x18 each | Zeros | A pointer in `0x8030E7A4` that is never loaded |
| `0x80310D48` | 0x18 | Pairs of numbers | A pointer in the `SpellOverlay` record that is never loaded |
| `0x8031E7C8` | 0x18 | Zeros after a record of the SDK | Nothing points to it |
| `0x80309DDC` | 0x18 | Three numbers and two pointers, one to `0x80309DD4` and one to itself | Only itself |
| `0x80309DD4` | 8 | Two numbers | `0x80309DDC` |
| `0x80310550` | 0x10 | Four numbers | `InfoPoint_init` stores the address; it is never loaded |
| `0x80319B5C` | 0xC | 50, 100 and 200 | Nothing points to it |
| `0x802B3B00` | 0xC | Three floats | Start of a block of which `WM_LevelControl_func00_801F5604` reads the rest |

## Fields that hold something but have no reader

| Table | Field | Bytes | Note |
|---|---|---:|---|
| `0x8030C908` and 34 more | +0xB | 347 | Not zero in two of the tables. In the 0x10 byte form the same byte is the next move |
| `0x802B8BB0` | +0x4 to +0x5 | 292 | Second pair of numbers of a window; +6 is read once |
| `0x80323598` | +0x0, +0x4 to +0x7 | 140 | +0 is the number of the record itself, 0 to 27; +4 is 0xD2 in every record |
| `0x80315C48` and 3 more | +0x6 to +0x7 | 128 | -1 in all 64 records. The N64 function does not read it either |
| `0x80309050` and 12 more | +0x19 | 44 | Meaning Unknown |
| `0x802B9DF0` | +0x0 to +0x3 | 32 | Meaning Unknown |
| `0x8030F590` | +0x0 to +0x7 | 24 | Meaning Unknown |
| `0x80311CC0` | +0x4 to +0x7, +0xC to +0xF | 24 | Two pairs of numbers |
| `0x8031DA08` | +0x22, +0x24 to +0x25 | 24 | Field of the SDK table |
| `0x80309F34` | +0x14 to +0x15 | 10 | Meaning Unknown |
| `0x802BB400` | +0x18 to +0x1F | 8 | After the three floats that `objects_func00_8002D850` writes |
| `0x80312508` | +0x0 to +0x3 | 8 | Meaning Unknown |
| `0x80311E08` | +0x0, +0x2 | 6 | Meaning Unknown |
| `0x80309B74` | +0x9 | 4 | Meaning Unknown |
| `0x80310D60` | +0x8 to +0xB | 4 | Meaning Unknown |

Together 1,095 bytes.

The byte at +0xB of the enemy moves stays `raw` in all 35 tables, also where it is zero: it is a part of the record, not padding.

Four zero bytes at `0x803C61EC`, before a string of the C library, also have no reader.
