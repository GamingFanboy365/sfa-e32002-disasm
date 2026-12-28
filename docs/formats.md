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
| `MODELS`, `ANIM`, `ANIMCURV`, `OBJSEQ`, `VOXMAP`, `HITS`, `SAVEGAME`, `WEAPONDA`, `LACTIONS`, `MUSICACT`, `ENVFXACT`, `FONTS` | not decoded | |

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

## Other files

| File | Contents | Evidence |
|---|---|---|
| `splashScreen.bin` | 640 x 480 pixels Y'CbCr 4:2:2, no header | Proven |
| `card/foxicon1` to `8` | 32 x 32 pixels RGB5A3, no header | Proven |
| `dnt-02.tpl` | Standard GameCube texture file (TPL) | Proven |
| `SCREENS.bin` | Two full-screen pictures: u16 width 320, u16 height 240, 12 bytes 0, then RGB5A3 in tile order | Proven |
| `*.changed` | u32 Unix time | Proven |
