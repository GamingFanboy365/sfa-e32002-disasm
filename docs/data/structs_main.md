# Data tables of the shipped executable

How the data of `sys/main.dol` (`GSAJ01_E3`) is laid out, and which parts no code was found to read.

- Objects with one element type have `data:` in `config/GSAJ01_E3/symbols.txt`.
- Tables of records have a row in `symbols/GSAJ01_E3/structs.tsv`: record size, fields and the functions that read them.
- What nothing in the program reads has a row in `symbols/GSAJ01_E3/unread.tsv`, with the evidence.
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
| `0x80309050` and 12 more | 44 x 0x3C | Menu items for `picmenuOpen`: text number, position, texture, flags, two fonts, and the next item for up, down, left and right | Proven |
| `0x8030B188` | 10 x 0x98 | Screens of the credits (`menuCreditsUpdate`): up to nine entries of 0x10 bytes, their count at +0x94 | Proven |
| `0x8030A630` and 3 more | 49 x 0x20 | Elements of the front end, with position, four signed bytes at +0xC and a float at +0x10 | Proven, meaning mostly Unknown |
| `0x8030C908` and 40 more | 437 x 0xC | Moves of enemies: a float, flags, the animation at +8 and two more bytes | Proven; Probable for the unused sets below |
| `0x8030CE84` and 9 more | 134 x 0x10 | The longer form of the same record; +0xB is the next move | Proven; Probable for the unused sets below |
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
- `0x802FD030`: 43 sizes in bytes, 0x34 to 0x44, by kind of node (placement 0x6E, byte 0x19). `checkMap` of the debug executable
  corrects a map with them; its message is "missing node size". That table has 40 entries. This executable has the table without the check.
- `0x80319B5C`: 50, 100 and 200. `BossDrakor_func00_8020DE98` compares a number in the state of the boss with one of them.
- `0x80311E08`: six records of 0xC, in pairs: how many game bits, their list, and which of them were set.
- `0x80310550`: 80, 560, 60 and 400, a rectangle. `InfoPoint_init` stores the address and nothing here loads it. In the debug executable
  `dll_0F0_draw` passes the same four numbers on.
- `0x80309DA8`: eleven numbers of 16 bits. The debug executable has the first ten and searches them in `commandmenu_func1B_8016EAC8`.
- `dspMixerProgram` (`0x80320440`): the program of the sound processor, sent to it by `salInitDsp`.
- `0x80309634`, `0x80309C58`, `0x8030AEB0`: three numbers each, handed to `picmenuOpen`. This executable stores the address and never
  loads it again. On the N64 `picmenuUpdate` plays them as sounds.

## Typed, but unused

These have a certain or probable type, and still nothing in this executable reads them.

| Address | Size | Content | Type taken from |
|---|---:|---|---|
| `0x8030D11C` | 0x2D8 | Moves of a SharpClaw: 27 and 3 records of 0xC, 23 of 0x10 | Probable: the set at `0x8030C938`, `0x8030CCD4` and `0x8030CF54` |
| `0x8030D40C` | 0x2A8 | The same, with 20 records of 0x10 | Probable: the same |
| `0x8030D6CC` | 0x298 | The same, with 19 records of 0x10 | Probable: the same |
| `0x80322F10` | 0x144 | 81 floats from -1 to 1 | Probable: the curves behind it, which `curveCatmullRom` reads |
| `0x802B3B00` | 0xC | The vector -1, -2, -1 | Probable: the three vectors behind it, which `WM_LevelControl_func00_801F5604` copies |
| `0x802FD030`, `0x80310550`, `0x80309DA8` | | See above | The debug executable reads them |

**The three sets of moves look like the own lists of three SharpClaw types (Probable).** The table at `0x8030DEE4` gives each of
six types ten lists. Between the sets lie four damage tables (`0x8030D104`, `0x8030D3F4`, `0x8030D6B4`, `0x8030D964`), and the types do use
these: each unused set lies directly in front of the damage table of type 3, 4 or 5. For everything else the first five types share the lists of the first set. In each of the three unused sets 25 of the first
27 records are equal to those of the first set. The lists of 0x10 byte records differ: other moves, in another order, at other speeds.

## Data that nothing reads

For every range the whole executable was searched: words in the data, address pairs in the code, offsets from the two small-data registers,
and offsets from the address of any other object. Where an address is stored, all loads of that place were followed.
`symbols/GSAJ01_E3/unread.tsv` has the evidence for each row, here and in the next section.

| Address | Size | What it looks like | What refers to it |
|---|---:|---|---|
| `0x80309CE0` | 0xC8 | Zeros | Only as the start of the data of its file, which is used from +0x210 |
| `0x80319AFC` | 0x24 | Nine floats of 0.005, in the data of `BossDrakor` | Nothing |
| `0x80319B20` | 0x24 | Nine numbers: 1, 7, 6, 7, 7, 1, 1, 3, 11 | Nothing |
| `0x802FE3A8` | 0x30 | Pairs of -50, 0, 50 and 100. The N64 has the same values, also without a reader | Only as the start of the data of `newclouds`, which is used from +0x30 |
| `0x8030E468`, `0x8030E5E4`, `0x8030E78C` | 0x18 each | Zeros. Size and place fit empty damage tables (Probable) | The last word of each row of `0x8030E7A4`, which is never loaded |
| `0x80310D48` | 0x18 | Three pairs: 0, 1, 3, each with 32. The debug executable has them too, also without a reader | A pointer in the `SpellOverlay` record that is never loaded |
| `0x80309DDC` | 0x18 | Four numbers and two pointers, one to `0x80309DD4` and one to itself | Only itself |
| `0x80309DD4` | 8 | Two numbers | `0x80309DDC` |
| `0x8031E7C8` | 0x18 | Zeros: padding, the program for the sound processor behind it begins at a multiple of 32 | Nothing |
| `0x803C61EC` | 4 | Zeros: padding, the small data of the next file begins at a multiple of 8 | Nothing |

## Fields that nothing reads

| Table | Field | Bytes | Note |
|---|---|---:|---|
| `0x8030C908` and 40 more | +0xB | 437 | In the 0x10 byte form the same byte is the next move. Only that form is read |
| `0x802B8BB0` | +0x4 to +0x5 | 292 | Height of the window; equal to +0x6 in 101 of 146 records |
| `0x80323598` | +0x0, +0x4 to +0x7 | 140 | +0 is the number of the record itself, 0 to 27; +4 is 210 in every record |
| `0x80315C48` and 3 more | +0x6 to +0x7 | 128 | -1 in all 64 records. The N64 function does not read it either |
| `0x80311CC0` | +0x4 to +0x7, +0xC to +0x13 | 36 | A second effect number, then two numbers |
| `0x8030F590` | +0x0 to +0x7 | 24 | 79 and a colour |
| `0x8031DA08` | +0x22, +0x24 to +0x25 | 24 | Field of the SDK table |
| `0x802B9DF0` | +0x2 to +0x3 | 16 | 3753, 135, 1, 11, 6, 134, 8, 0. The number of characters in the font is Probable: the last record gets it at +0 |
| `0x80309F34` | +0x14 to +0x15 | 10 | Meaning Unknown |
| `0x80312508` | +0x0 to +0x3 | 8 | The number of the object that uses the record |
| `0x80309B74` | +0x9 | 4 | 4, 3, 3, 3 |
| `0x802BB400` | +0x18 | 1 | 0xFF. Not read in the debug executable either |

The two sections together are 1,588 bytes, 28 of them padding.
