# File formats

Structures of the data files on the `GSAJ01_E3` disc. All numbers are big-endian. Offsets are in bytes from the start of the structure.

`python3 tools/extract.py game.iso` converts the files of your own disc image into `assets/`; the readers are in `tools/sfa/`.

- **Proven**: the code that reads the field was followed, or every file on the disc was decoded with it and fits exactly (sizes, ends, counts).
- **Probable**: the values make sense, but the code was not followed.
- **Unknown**: left as raw numbers.

| Files | State | Reader |
|---|---|---|
| Compressed blocks: `ZLB`, `LZOn`, `DIRn`, `FACEFEED` | decoded | `sfa/blocks.py` |
| `OBJECTS`, `OBJINDEX.bin` | decoded in part | `sfa/objects.py` |
| `MAPINFO.bin`, `MAPS`, `TRKBLK.tab` | names, terrain grid and objects decoded | `sfa/objects.py`, `sfa/tables.py` |
| `globalma.bin`, `WARPTAB.bin`, `BITTABLE.bin`, `LEVELNAMES` | decoded | `sfa/tables.py` |
| `TEX0`, `TEX1`, `TEXPRE`, `TEXTABLE.bin`, `SCREENS` | decoded | `sfa/textures.py` |
| `gametext/` | decoded | `sfa/gametext.py` |
| `audio/`, `streams/` | lists and songs decoded | `sfa/audio.py` |
| `mod<N>.*` (terrain) | unpacked, contents mostly unknown | `sfa/blocks.py` |
| `OBJSEQ`, `OBJSEQ2C`, `OBJSEQ2CURVE`, `ANIMCURV`, `ANIMCURVES` | decoded | `sfa/gamedata.py` |
| `VOXMAP` | decoded, old and new version | `sfa/gamedata.py` |
| `OBJEVENT`, `OBJHITS`, `WEAPONDA`, `OBJFSAS`, `FONTS`, `GAMETEXT` (Nintendo 64), `INCLUDE`, `CAMANIMS` | decoded | `sfa/gamedata.py` |
| `ENVFXACT`, `MUSICACT`, `CAMACTIO`, `LACTIONS`, `LEVELS`, `TABLES` | decoded in part | `sfa/gamedata.py` |
| `TEX.bin`, `TRACKS`, `FRONTTEXT`, `PARTICLES`, `TRIGGERS`, `SPRITES`, `DB_*` | decoded | `sfa/gamedata.py` |
| `DLLS.bin` | split into modules with their lists of functions | `sfa/gamedata.py` |
| `SAVEGAME`, `CHAPBITS`, `TABLES.bin2`, `thefront`, `swaphollow`, `dfpbot`, `cfrace` | not decoded | hex by `sfa/gamedata.py` |
| `MODELS`, `ANIM`, `HITS` | not decoded | |

## Compressed blocks

The disc has 22,978 ZLB and 6,440 LZO blocks; all unpack to the size in their header (**Proven**).

**ZLB**

| Offset | Type | Meaning | Evidence |
|---|---|---|---|
| 0x00 | char[4] | `ZLB\0` | Proven |
| 0x04 | u32 | 1 in every block | Unknown |
| 0x08 | u32 | Size of the contents | Proven |
| 0x0C | u32 | Size of the packed data | Proven |
| 0x10 | | zlib stream | Proven |

**LZOn**, only in older files

| Offset | Type | Meaning | Evidence |
|---|---|---|---|
| 0x00 | char[4] | `LZOn` | Proven |
| 0x04 | u32 | `0x002FF171` in every block | Unknown |
| 0x08 | u32 | Size of the contents. In texture banks it is 0x80 too large | Proven |
| 0x0C | u32 | Size of the packed data | Proven |
| 0x10 | | LZO1X stream | Proven |

**DIRn**, stored without compression, for textures that do not get smaller

| Offset | Type | Meaning | Evidence |
|---|---|---|---|
| 0x00 | char[4] | `DIRn` | Proven |
| 0x04 | u32 | 0 | Unknown |
| 0x08 | u32[2] | Size of the contents, twice | Proven |
| 0x10 | u32[4] | 0, then `0x01000000` three times | Unknown |
| 0x20 | | The contents. In some cases again a ZLB block | Proven |

**FACEFEED**, a wrapper around a ZLB block, for object lists of maps and for models

| Offset | Type | Meaning | Evidence |
|---|---|---|---|
| 0x00 | u32 | `0xFACEFEED` | Proven |
| 0x04 | u32 | Size of the contents | Proven |
| 0x08 | u32 | Bytes of extra header: 8 in maps, 0xC in models | Proven |
| 0x0C | u32 | Size of the packed data + 0x10 | Proven |
| 0x10 | u32[2] | 0x18, then a value near it | Unknown |
| 0x18 | | Extra header, then the ZLB block. In maps it is the filler `11111111 22222222` | Proven |

## Tab files

Most `.bin` files have a `.tab` with u32 offsets, one for each entry and one for the end, then `0xFFFFFFFF` (**Proven** for `OBJECTS`, `SCREENS`, `SAVEGAME`,
`LEVELNAMES`). Exceptions are described with their files.

## Objects

### OBJECTS.bin

1526 definitions, found through `OBJECTS.tab`. They have different lengths.

| Offset | Type | Meaning | Evidence |
|---|---|---|---|
| 0x04 | f32 | Scale | Probable |
| 0x08 | u32 | Offset of the list of model numbers | Proven |
| 0x0C | u32 | Offset of the list of texture numbers | Probable |
| 0x1C | u32 | Offset of the list of cutscene numbers (u16) that the object can start; the number of entries is the u16 at 0x70 | Proven |
| 0x50 | s16 | Number of the code module (DLL), -1 for none | Proven |
| 0x52 | s16 | Class | Probable |
| 0x55 | u8 | Number of models | Proven |
| 0x58 | char[16] | Name, ends with 0 | Proven |

### OBJINDEX.bin

2080 s16. Placements name an object by its type; this table translates the type into the number of the definition, -1 for none (**Proven**). Every definition
has at least one type.

## Maps

### MAPINFO.bin

117 entries of 32 bytes (**Proven** for the name).

| Offset | Type | Meaning | Evidence |
|---|---|---|---|
| 0x00 | char[28] | Name | Proven |
| 0x1C | u8 | Type: 0 normal, 1 movable piece carried by an object, 3 and 4 special | Probable |
| 0x1D | u8 | | Unknown |
| 0x1E | u16 | For type 1: placement type of the object that carries the map | Probable |

### MAPS.bin

`MAPS.tab` has seven u32 offsets for each map.

| Word | Part | Evidence |
|---|---|---|
| 0 | Header, 0x38 bytes: s16 width, s16 depth, s16 x and z of the origin block, u32 bytes of the object list at 0x08 | Proven |
| 1 | Terrain grid: one u32 per block, width x depth | Proven |
| 2, 3 | Two tables of 8 bytes per block | Unknown |
| 4, 5 | Two small tables | Unknown |
| 6 | Object list, FACEFEED | Proven |

**Terrain grid**

| Bits | Meaning | Evidence |
|---|---|---|
| 23-31 | Number of the terrain file in `TRKBLK.tab`; 0xFF for an empty cell | Proven |
| 17-22 | Block in that file | Proven |
| 0-16 | Mostly 0x7F | Unknown |

The number in the file name `mod<N>` is the same for 0 to 4 and one higher after that (**Proven**, `mapLoadFile` (`0x80046A50`)). `mod5.bin` in the
root and in `animtest` is therefore never loaded. Boss Drakor and Dragon Rock -
Bottom have cells that look like memory that was never filled in.

`TRKBLK.tab` is a list of u16: number of the first block of every terrain file in a count through the whole game (**Proven**).

**Object list**

Entries follow each other; the length is in the entry. All 117 lists end exactly at their size.

| Offset | Type | Meaning | Evidence |
|---|---|---|---|
| 0x00 | s16 | Type, translated by `OBJINDEX.bin` | Proven |
| 0x02 | u8 | Length of the entry in units of 4 bytes | Proven |
| 0x03 | u8[5] | Load and fade settings | Unknown |
| 0x08 | f32[3] | Position | Proven |
| 0x14 | u32 | Number of this placement | Probable |
| 0x18 | | Settings that depend on the object | Unknown |

### globalma.bin

Where maps lie in the world. 12 bytes per entry, ends with map -1.

| Offset | Type | Meaning | Evidence |
|---|---|---|---|
| 0x00 | s16[2] | x and z of the map in blocks of 640 units | Proven |
| 0x04 | s16 | Layer; maps on different layers can lie over each other | Proven |
| 0x06 | s16 | Map | Proven |
| 0x08 | s16[2] | Two related maps, or -1 | Probable |

The block of a map that contains a position is `floor(x / 640) - world x + origin x`, and the same for z.

### WARPTAB.bin

128 entries of 16 bytes: f32 x, y, z and s32 layer (**Proven**). 72 are set. Most lie on a terrain block of a map; the ones that do not are marked
"none" in [data/maps.md](data/maps.md#warps).

### Terrain blocks

`mod<N>.tab` has a u32 for every block of the whole game: `0x10000000` with the offset in the file when the block is in this file (**Proven**). A block, unpacked:

| Offset | Type | Meaning | Evidence |
|---|---|---|---|
| 0x08 | u32 | Size | Proven |
| 0x4C | u32[] | Offsets of its parts | Probable |
| 0xA4 | char[] | Name, for example `mod16.0` | Proven |

### BITTABLE.bin

3376 progress variables, 4 bytes each (**Proven** from `mainGetBits` (`0x80021AD4`), except the last field).

| Offset | Type | Meaning | Evidence |
|---|---|---|---|
| 0x00 | u16 | First bit in the area | Proven |
| 0x02 | u8 | Bits 0-4: size - 1. Bits 6-7: area. Bit 5 is set in 24 entries | Proven, bit 5 Unknown |
| 0x03 | u8 | Not zero in the same 24 entries | Unknown |

| Area | Where |
|---|---|
| 0 | saved state + 0xE98 |
| 1 | saved state + 0x330 |
| 2 | saved state + 0x24 |
| 3 | saved state + 0x530 |

Code can add 0x8000 to a number to get the opposite value. 0x95 is always 1 and 0x96 is always 0.

### LEVELNAMES

29 levels with four strings each (**Proven**). The first three are the same English name, the last is meant for Japanese (Probable).

## Textures

`TEX0`, `TEX1` and `TEXPRE` are banks. Every level folder has its own, numbered the same way through the whole game. All 21,989 textures on the disc decode without error;
3772 are different.

**Tab entry**, u32

| Bits | Meaning | Evidence |
|---|---|---|
| 31 | The texture is in this bank. An absent one is `0x01000000` | Proven |
| 24-30 | Number of frames | Proven |
| 0-23 | Offset / 2 | Proven |

With more than one frame, the data starts with a u32 offset for each. Each frame is a ZLB, LZOn or DIRn block.

**Contents of a block**: a header of 0x60 bytes (0x20 in the old folders `frontend` and `swapcircle`), then the picture and its smaller versions in GameCube
tile order.

| Offset | Type | Meaning | Evidence |
|---|---|---|---|
| 0x0A | u16 | Width | Proven |
| 0x0C | u16 | Height | Proven |
| 0x10 | u16 | Frames, times 0x100 | Probable |
| 0x16 | u8 | Format, with the numbers of the GX library: 0 I4, 1 I8, 2 IA4, 3 IA8, 4 RGB565, 5 RGB5A3, 6 RGBA8, 14 CMPR | Proven |
| 0x17 | u8[2] | Repeat, clamp or mirror in each direction | Probable |
| 0x19 | u8[2] | Filter when smaller and when larger | Probable |
| 0x1D | u8 | Number of smaller versions | Proven |

| Format | Different textures |
|---|---|
| RGB5A3 | 1889 |
| CMPR | 1555 |
| IA8 | 154 |
| RGBA8 | 102 |
| I4 | 32 |
| IA4 | 28 |
| I8 | 9 |
| RGB565 | 3 |

`TEXTABLE.bin`: 3120 u16 that translate the texture numbers in models and objects into places in the bank (**Probable**).

## Gametext

`gametext/<Set>/<Language>.bin`, and `gametext/Sequences/<number>_<Language>.bin` for cutscenes. Each file has its own font pictures with only the letters it needs. The
leftover C source `gametext/Boot/English.c.new` has the same fields with comments. All 505 files that are not empty are read exactly to their end
(**Proven** unless noted).

| Part | Contents |
|---|---|
| Letters | u32 count, then 16 bytes each: u32 character; u16 x, y in the picture; s8 space left, right, top, bottom; u8 width, height, font, picture |
| Texts | u16 count, u16 bytes of strings, then 12 bytes each: u16 number, u16 phrases, u8 window, u8 horizontal and u8 vertical alignment, u8 language, u32 0 |
| Phrases | u32 count, then u32 offset of each string |
| Strings | UTF-8 with control characters, each ends with 0 |
| Filler | u32 length, then that many bytes `EE` |
| Pictures | u16 format (1 is 16-bit RGB5A3, 2 is 4-bit I4), u16 bits per pixel, u16 width, u16 height, data. An entry of zeros ends the list |

Languages: 0 English, 1 French, 2 German, 3 Italian, 4 Japanese, 5 Spanish.

**Control characters** are in the private range of Unicode. Each is followed by a fixed number of u16 values, given by the table at `802B9E70` of `sys/main.dol`. The
values can contain zero bytes, so a string cannot be cut at the first 0.

| Character | Values | Meaning | Evidence |
|---|---|---|---|
| U+F8F4 | 1 | Size of the letters | Proven |
| U+F8F7 | 1 | Font | Proven |
| U+F8F8 to U+F8FE | 0 | | Unknown |
| U+F8FF | 4 | Color: red, green, blue, opacity | Probable |
| U+F8F2, U+F8F5, U+F8F6 | 2, 1, 1 | Not used in any text | Unknown |
| U+E000, U+E018, U+E020 | 1, 3, 1 | Not drawn; timing and events of a cutscene | Probable |

## Audio

**Streams** (`.adp`): blocks of 32 bytes with 28 stereo samples at 48 kHz, no header. This is the format that the GameCube disc drive plays without help of the
processor (**Proven**).

**`audio/data/Streams.bin`**: 594 entries of 20 bytes: u16 number, u8 volume (Probable), u8 unknown, char[16] file name without `.adp` (**Proven**).

**`audio/data/Sfx.bin`**: 1056 entries of 32 bytes.

| Offset | Type | Meaning | Evidence |
|---|---|---|---|
| 0x00 | u16 | Number of the sound in the game | Proven |
| 0x02 | u8 | Volume | Probable |
| 0x03 | u8[3] | | Unknown |
| 0x06 | u16[2] | Distances for fading out | Probable |
| 0x0A | u16[6] | Up to six MusyX sounds | Proven |
| 0x16 | u8[6] | Weight of each | Probable |
| 0x1C | u16 | Sum of the weights | Probable |
| 0x1E | u8[2] | | Unknown |

**`audio/data/Music.bin`**: 133 entries of 16 bytes: u16 number, u16 song in `midi.wad` counted from 0 (Probable), 12 bytes unknown.

**`audio/midi.wad`**: a list of u32 song sizes that ends with 0, then the songs, each on a multiple of 32 bytes (**Proven**). The songs are in the format of MusyX, the sound
library of the game.

**`.pro`, `.poo`, `.sam`, `.sdi`**: MusyX project, instruments, samples and sample list. Of these, the sound tables of the `.pro` files are decoded: u16 number,
u16 macro, u8 priority, voices, velocity, pan, key.

## Cutscenes: OBJSEQ and ANIMCURV

An object sequence is a list of actors. Every actor has a curve with events and key frames. `OBJSEQ.tab` holds u16 numbers: the first actor of each
sequence, up to the first actor of the next one (**Proven**, `objseq_func12`). 51 folders have the same file as the root, `gpshrine` a slightly shorter one, and the six folders with the older curve format older ones.

**Actor**, 8 bytes in `OBJSEQ.bin`

| Offset | Type | Meaning | Evidence |
|---|---|---|---|
| 0x00 | u32 | Copied to the state of the sequence, mostly 0 | Unknown |
| 0x04 | u16 | Flags: 0x4000 use an object of this type that is already there; 0x8000 clears two bytes of the placement; 0x2000 and 0x1000, only in the first actor, two calls to the player; 0x0F00 a number that is stored at 0x24 of the placement; low byte: switches for what the sequence drives | Proven for what the code does, purpose partly unknown |
| 0x06 | u16 | Object type, 0xFFFF the object that starts the sequence, 0xFFFE the camera | Proven |

`OBJSEQ2C.tab` (`OBJSEQ2CURVE.tab` for `ANIMCURVES`) holds for each sequence the number of the curve of its first actor; the others follow (**Proven**, `objseq_func07`).

**ANIMCURV.tab**: a u32 for each curve, up to 0xFFFFFFFF. Bit 31: the curve is in the file of this folder; the rest is its offset. **Curve**: char[4] `SEQA` or `SEQB`,
u16 size of what follows, u16 number of 4-byte words with events, the events, then the keys (**Proven**, `objseq_func08`). Encoding all 52,045 curves of the disc again gives
the same bytes. In 23 folders one curve (566 or 568) has a wrong size field.

Older version, in `ANIMCURVES` and the folders `Copy of swaphol`, `cloudtreasure`, `frontend`, `insidegal`, `linklevel`, `swapcircle`: 8-byte table entries
(u16 size, u16 number of event words, u32 offset) and no header in front of the events (**Proven** by size: all curves follow each other without gaps).

**Event**: u8 kind, u8 delay in frames after the previous one, s16 value (**Proven** from the code of the sequence player unless marked)

| Kind | Meaning |
|---|---|
| 0 | Set the time |
| 1 | Switch: animation speed from movement |
| 2 | Animation: low 12 bits number, high 4 bits blending |
| 3 | Take over the object |
| 4 | Morph shape: high byte frames, low byte shape |
| 6 | Sound: low 12 bits number; high 4 bits 0xF = keep the voice for channel 18 |
| 7, 9, 14 | State bit; mark for jumps; a call to another module (Unknown what for) |
| 11 | Block of conditions; the value is the number of 4-byte words that follow |
| 13 | Action by the high 4 bits: 0 music, 2 effect of `ENVFXACT`, 6 warp, 8, 14 and 15 eye textures; low 12 bits number |
| 15 | Sound for a time, given in the next word |
| 127 | End mark (Probable) |
| 255 | Length in frames |

**Condition word**: bits 0 to 5 what to do (1 jump if, 2 set a variable, 3 add to a counter, 4 hold, 5 end the block if, 6 command, 7 send a message to the object,
8 and 10 jump to a label, 9 label (Probable)), bits 6 to 15 the condition, variable or command, bits 16 to 31 the value (**Proven**).

**Key**, 8 bytes (**Proven**)

| Offset | Type | Meaning |
|---|---|---|
| 0x00 | f32 | Value |
| 0x04 | u8 | Low 2 bits: 0 smooth (Hermite), 1 linear, 2 step; upper 6 bits: strength of the tangent |
| 0x05 | u8 | Low 5 bits: channel. The upper 3 bits are used only by 28 keys of `ANIMCURVES` (Unknown) |
| 0x06 | s16 | Frame |

Channels: 0 to 2 turn the head, 3 opacity, 4 time of day (Probable), 5 scale, 6 to 8 rotation z, y, x, 9 animation speed, 10 blending in frames, 11 to 13 position z, y, x
relative to the placement, 14 field of view of the camera, 15 and 16 eye texture x, y, 17 a second joint, probably the jaw, 18 sound volume.

## VOXMAP: walkable space for route finding

One grid for a map block: 64 x 64 cells of 10 units in layers. `VOXMAP.tab`: u32, bit 31 = the grid is in this file, the rest is the offset of a ZLB block (**Proven**).
Older version (`Copy of swaphol`, `cloudtreasure`, `insidegal`, `linklevel`): plain offsets and the container of the Nintendo 64 game, a little-endian size, then a byte 9 (raw
deflate) or 8 (stored). The table of `insidegal` is empty; its grids follow each other on 16 bytes. All 559 grids were decoded; in all of them the counts agree with the bits.

| Offset | Type | Meaning | Evidence |
|---|---|---|---|
| 0x04 | s32 | First layer | Proven |
| 0x0C | s32 | Layer after the last | Proven |
| 0x14 | u32 | Offset of the groups: 4 bytes for 4 x 4 cells, one byte per row, 2 bits per cell, lowest bits first | Proven |
| 0x1C | u32 | Offset of 3 bytes per layer: two 12-bit counts of the groups before the first and the second half of the layer | Proven |
| 0x24 | u32 | Offset of 32 bytes per layer: a bit for each of the 16 x 16 groups that is stored | Proven |
| 0x18, 0x20, 0x28 | u32 | The first and third repeat 0x14 and 0x24 in every grid, 0x20 does not repeat 0x1C | Unknown |

A cell of 0 is not used by the search; what 1, 2 and 3 stand for is unknown.

## Data of object definitions: OBJEVENT, OBJHITS, WEAPONDA

Offsets 0x20, 0x24 and 0x28 of an object definition point to lists of s16 triples: animation, offset in the file, size; -1 ends a list (**Proven**).

| File | Contents | Evidence |
|---|---|---|
| `OBJEVENT.bin` | u16: upper 7 bits event (0x7F none), lower 9 bits time in 1/512 of the animation | Proven |
| `OBJHITS.bin` | u32 bit masks, spread evenly over the animation: which hit spheres are active | Proven; spheres Probable |
| `WEAPONDA.bin` | s16 x, y, z points along the way of a weapon, probably two for each step | Probable |

`OBJEVENTS.bin` and `WEAPONDATA.bin` are older versions, `OBJECTS.bin2` the first 48 KB of the older definitions (178 of them, without a `.tab`), which name a part of the lists.

## Actions

**ENVFXACT.bin** (older: `ENVFXACTIONS.bin`): 1024 effects of 0x60 bytes, started by number

| Offset | Type | Meaning | Evidence |
|---|---|---|---|
| 0x00 | f32[3] | Clouds: sizes and speeds | Unknown in detail |
| 0x0C, 0x14, 0x1C | u8[8] | Red, green, blue; for the sky two sets of four times of day | Proven |
| 0x24, 0x26 | u16 | Number + 1, slot | Proven |
| 0x2A, 0x2C | u16 | Times | Probable |
| 0x2E, 0x3E | u16[8] | Kind 5: the first four are texture numbers. Kind 3: two values for each time of day | Proven |
| 0x5C | u8 | Kind: 0, 2, 4 clouds, 3 and 5 sky, 6 objects | Proven |

**MUSICACT.bin** (older: `MUSICACTIONS.bin`): 512 records of 32 bytes. Nothing in the game reads them. u16 0x10 music number, u8 0x12 volume (0 to 127), u8 0x13 tempo, u16 0x14 a time,
0x16 bit masks (all **Probable**).
**CAMACTIO.bin**: 128 records of 16 bytes, counted from 1; s8 0x00 = 1 selects another camera module (**Proven**), the rest is unknown.
**LACTIONS.bin**: 1024 records of 0x28 bytes, number + 1 at 0x0E, the rest unknown.

## Other tables

| File | Contents | Evidence |
|---|---|---|
| `OBJFSAS` | State machines. u16: words of the program, states, floats, second lists; u16 starts of the states and of the second lists (their upper 4 bits are something else); the floats on 4 bytes; the program; the second lists. Names in `INCLUDE.bin` (`FSA_KRYSTAL`) | Proven by size for all 8; instructions unknown |
| `INCLUDE` | Eight alphabetical lists of names and numbers from source files, 32 bytes each: u32 number, char[28] name | Proven |
| `FONTS.bin` | u32 count; per font 0x8C0 bytes: name (32), s16 fixed width, line height, space, tab, u16[64] textures from 0x40, 8 bytes for each of 256 characters from 0xC0 (picture, advance, x, y, u, v, width, height). As in Diddy Kong Racing, with other counts | Probable |
| `GAMETEXT` | Nintendo 64 text. `.tab`: u16 languages (6), u16 texts (688); per language u32 base, u8 strings per text, u16 size, u16 start in 2 bytes. A text: u16 for each string (Unknown), then the strings. Japanese is Shift-JIS with an extra byte 81 before every byte from A0 on, and its bytes 93 are missing | Proven by size |
| `CAMANIMS` | u8 number of steps, then six lists of that many f32 | Proven by size; meaning of the six unknown |
| `SKYANIM.bin` | 11 rows of 256 RGB colours | Probable |
| `LEVELS`, `MAPTOLEV.tab` | 29 old levels of 64 bytes, s16 0x04 map number; s16 level of each map. The two agree for all levels | Proven, rest unknown |
| `MAPSETUP.ind`, `.tab` | u16 first point of each map; f32 x, y, z | Proven by size |
| `TABLES` | Lists of 4-byte numbers; the table counts in words | Proven |
| `*.changed` | u32 seconds since 1970 | Proven |
| `cfort`, `shaphol`, `snowmines3`, `trexboss`, `worldmap46` | one byte 0x1A | Proven |
| `swaphollow`, `thefront`, `dfpbot`, `cfrace` | binary tables copied as text, with 0x1A at the end | Probable |
| `DLLS.bin` | 800 modules of MIPS code, each on 16 bytes: u32 header size (0x20 + 4 per function), data, constants (0xFFFFFFFF none), u16 number of functions, u16 0, then u32 offsets from the end of the header: constructor, destructor, 0, functions, 0 | Proven by structure |
| `DLLSIMPORTTAB.bin` | 592 addresses in the Nintendo 64 program that modules import, padded with zeros | Probable |

## Diddy Kong Racing

`TEX.bin`, `FRONTTEXT.bin`, `TRACKS.bin`, `PARTICLES.bin`, `TRIGGERS.bin`, `SPRITES.bin` and `DB_SPRITES` have the formats of that game, documented in the sister project.
All 850 textures, 4 track models, 79 particles and 120 behaviours are decoded.
`DB_TEXTURES`: u32 count, u32 starts and the end; a picture is u8 width, height, format (1 = RGBA16, 3 = 8-bit intensity), 5 bytes, pixels (**Proven** by size, 29 pictures).
`DB_TEXTAB` has 28 other offsets and belongs to another version. `DB_PALETTES`: 8 rows of 16 RGBA16 colours.

## Other files

| File | Contents | Evidence |
|---|---|---|
| `splashScreen.bin` | 640 x 480 pixels Y'CbCr 4:2:2, no header | Proven |
| `card/foxicon1` to `8` | 32 x 32 pixels RGB5A3, no header | Proven |
| `dnt-02.tpl` | Standard GameCube texture file (TPL) | Proven |
| `SCREENS.bin` | Two full-screen pictures: u16 width 320, u16 height 240, 12 bytes 0, then RGB5A3 in tile order | Proven |
| `*.changed` | u32 Unix time | Proven |
