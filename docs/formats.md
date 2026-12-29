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
| `mod<N>.*` (terrain), `BLOCKS`, `HITS` | decoded, some fields unknown | `sfa/blocks.py`, `sfa/models.py` |
| `OBJSEQ`, `OBJSEQ2C`, `OBJSEQ2CURVE`, `ANIMCURV`, `ANIMCURVES` | decoded | `sfa/gamedata.py` |
| `VOXMAP` | decoded, old and new version | `sfa/gamedata.py` |
| `OBJEVENT`, `OBJHITS`, `WEAPONDA`, `OBJFSAS`, `FONTS`, `GAMETEXT` (Nintendo 64), `INCLUDE`, `CAMANIMS` | decoded | `sfa/gamedata.py` |
| `ENVFXACT`, `MUSICACT`, `CAMACTIO`, `LACTIONS`, `LEVELS`, `TABLES` | decoded in part | `sfa/gamedata.py` |
| `TEX.bin`, `TRACKS`, `FRONTTEXT`, `PARTICLES`, `TRIGGERS`, `SPRITES`, `DB_*` | decoded | `sfa/gamedata.py` |
| `DLLS.bin` | split into modules with their lists of functions | `sfa/gamedata.py` |
| `SAVEGAME`, `TABLES.bin2`, `thefront`, `swaphollow`, `dfpbot`, `cfrace` | decoded, some fields unknown | `sfa/gamedata.py` |
| `CHAPBITS` | not decoded | hex by `sfa/gamedata.py` |
| `MODELS`, `ANIM`, `AMAP`, `MODANIM`, `PREANIM` | decoded, some fields unknown | `sfa/models.py` |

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

Entries follow each other; the length is in the entry. All 117 lists end exactly at their size. The order matters: first the objects without a group, then those of each group together, then the curves. `mapScanRecords` (`0x80059FF4`) notes where
each group and the curves begin, and the check for objects near the player stops at the first of these places (**Proven**).

| Offset | Type | Meaning | Evidence |
|---|---|---|---|
| 0x00 | s16 | Type, translated by `OBJINDEX.bin` | Proven |
| 0x02 | u8 | Length of the entry in units of 4 bytes | Proven |
| 0x03 | u8 | Load and fade settings | Unknown |
| 0x04 | u8 | Load flags: 0x04 = only near the player, 0x10 = always, together with a group | Probable |
| 0x05 | u8 | Load and fade settings | Unknown |
| 0x06 | u8 | With flag 0x04 the distance, with 0x10 the number of the group | Probable |
| 0x07 | u8 | Load and fade settings | Unknown |
| 0x08 | f32[3] | Position | Proven |
| 0x14 | u32 | Number of this placement | Probable |
| 0x18 | | Settings that depend on the object | Unknown |

### Commands of trigger objects

`TriggerPlane`, `TriggerPoint` and their relatives have eight commands of 4 bytes from offset 0x18 of their entry. `trigger_runCommands` (`0x80192A80`) carries them out (**Proven**).

| Offset | Type | Meaning |
|---|---|---|
| 0 | u8 | When: 1 on entering, 2 on leaving, 4 again on entering, 8 again on leaving, 0x10 special, 0x20 on loading. 0 is never |
| 1 | u8 | What to do. 0x12: change a game bit; 0x13 and 0x14: switch a group of objects on and off |
| 2 | u16 | For 0x12: number of the bit in the low 14 bits; the top two are 0 to clear it, 1 to set it, 2 to turn it over |

44 commands on the disc are complete except for their "when", which is 0: they are switched off. One of them started the queen's scene in 2001, see [e3_2001.md](e3_2001.md#where-the-queens-scene-starts).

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

`mod<N>.tab` has a u32 for every block of the whole game: `0x10000000` with the offset in the file when the block is in this file (**Proven**). The blocks themselves are described under
[Models, terrain and animations](#models-terrain-and-animations).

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

## Models, terrain and animations

Read by `tools/sfa/models.py`, written as glTF by `tools/sfa/gltf.py`. Lengths are game units (Fox is 33 high, a terrain block is 640 wide);
in Blender a scale of 0.05 is comfortable. All numbers are big-endian.

### `MODELS.bin`, `MODELS.tab`, `MODELIND.bin`

`.tab`: u32 for every model number; top byte 0x10 = in this file, low 24 bits = offset (**Proven**). An entry is `FACEFEED` (current) or `F0F0F0F0`
(old folders), size of the packed data at 0x0C, and a ZLB or LZOn block at 0x24. 5,792 entries in 59 folders hold 1,341 different models.
Objects use the numbers directly (**Proven** by Fox 1, Krystal 1252, Tricky 3). `MODELIND.bin` is an s16 list for loading by id; where it is used is **Unknown**.

Four generations (**Proven**: the parts fit without overlap in all 1,341, all drawing commands and display lists read to their ends):

| Field | current | old | debug | oldest |
|---|---|---|---|---|
| Where | all other folders | Copy of swaphol, insidegal, linklevel | cloudtreasure (the debug program's own) | frontend, swapcircle |
| Models | 856 | 267 | 108 | 110 |
| Size | 0C | 0C | 0C | 08 |
| Textures, count | 20, F2 | 20, DA | 20, B6 | 1C, AA |
| Positions s16 x3, count | 28, E4 | 28, CC | 28, A8 | 24, 9E |
| Normals, count | 2C, E6 (s8) | 2C, CE (s8) | 2C, AA (s16) | 28, A0 (s16, always with binormals) |
| Colours RGBA4, count | 30, E8 | 30, D0 | 30, AC | 2C, A2 |
| Texture coordinates s16 x2, count | 34, EA | 34, D2 | 34, AE | 30, A4 |
| Shaders, count, size | 38, F8, 0x44 | 38, DE, 0x40 | 38, BA, 0x40 | 34, AE, 0x38 |
| Joints, count | 3C, F3 | 3C, DB | 3C, B7 | 38, AB |
| Display lists, count, size | D0, F5, 0x1C | B8, DC, 0x34 | 94, B8, 0x34 | 88, AC, pointers; sizes at 8C |
| Drawing commands, bytes | D4, D8 | BC, C0 | 98, 9C | 90, 94 |
| Skinned groups, count, weights | A4, 8A, A8 | 8C, 72, 90 | 8C, 72, 90 | 80, 66, 84 |
| Joint pairs, count | 54, F4 | - | - | - |
| Extra texture matrices per vertex | FA | E0 | BC | B0 |

Flag 8 in the byte after the texture pointer: every normal is followed by two binormals (**Proven**). Current only: collision triangles at 5C,
count EE: u16 x3 positions, u16 unknown (**Proven** in 168 models). Four models have nothing else.

- **Position fraction** by vertex format: 3 and 6: 8 bits, 7: 0, 5: 3 bits (current) or 0. Texture coordinates: format 0: 7, 5: 8, others 10 bits (**Proven**, GXSetVtxAttrFmt).
- **Joint**, 28 bytes: s8 parent, f32 x3 from the parent at 4, f32 x3 rest position at 0x10 (**Proven**: rest = sum of the offsets in every model). No rest rotation.
- **Vertices of one joint** are stored relative to it. Exception: the skinned oldest Fox (**Proven** by the renders).
- **Joint pair**: joint a, joint b, weight of a in quarters. Its number is the number of joints + index (**Proven**).
- **Skinned group**, 0x74 bytes: +60 byte offset of the first position, +64 offset of the weights, +6C joint a, +6D joint b, +70 u16 count; weights u8 x2, sum 128.
  **Proven**: exactly the vertices that are drawn with matrix slot 9 belong to a group, in all models.
- **Shader** (0x44): colour at 4 for surfaces without texture, alpha 0C, two layers from 0x24: s32 number in the texture list or -1, u8 way of mixing, u8 scrolling;
  u32 flags at 3C: 8 one-sided, 0x400 alpha test, 0x40000000 blend; 40: 1 normals, 2 colours; 41 number of layers. In the 0x40 record the end is u16 flags at 38
  (4 one-sided, 0x10 alpha test, 0x40 blend), arrays at 3A, layers at 3B. In the 0x38 and 0x3C records arrays, flags and layers are bytes 4, 3 and 2 from the end; layers in 0x38 start at 0x20.
  How the second layer is mixed is only noted in the `extras` of the .glb (**Unknown** in detail).

**Drawing commands**: a stream of bits, lowest first (**Proven**).

| Command (4 bits) | Then |
|---|---|
| 1 | 6 bits: shader |
| 2 | 8 bits (6 in the debug and oldest generation): draw this display list |
| 3 | 1 bit each for position, normal, colour, texture coordinate: numbers of 8 or 16 bits. Models leave out what the shader does not have |
| 4 | 4 bits count, 8 bits each: joint or joint pair for matrix slot 0, 1, ... |
| 5 | end |

With two or more joints a vertex starts with the matrix number (slot x 3) and one more for each texture matrix. Front faces are clockwise;
after turning them, 99.7 % of all triangles agree with their normals.

Texture numbers mean `TEX1` of the same folder. All current folders share one numbering; frontend and swapcircle share another; insidegal, linklevel, Copy of swaphol,
cloudtreasure and gpshrine have one each (**Proven** by comparing the pictures).

### Terrain: `mod<N>.zlb.bin`, `.lzo.bin`, `.bin`, `BLOCKS.bin`

Blocks follow each other; the size is at 8 and the name `mod<N>.<block>` in the header. Name and place agree in all 6,505 blocks (**Proven**). `BLOCKS.bin` (1,265 blocks) is not
Nintendo 64 data, but the oldest GameCube form; 37 of its 55 parts are the same 22 placeholder blocks.

| Generation | Name at | Blocks (different) | Where | Shader, list record |
|---|---|---|---|---|
| current | A4 | 1,274 | `.zlb.bin` | 0x44, 0x1C |
| old | A2 | 1,146 | `.lzo.bin`, some `.bin` | 0x44, 0x38 |
| debug | A1 | 1,868 | most `.bin` | 0x44 and 0x38, or 0x40 and 0x34; list numbers of 8 or 6 bits |
| test | A7 | 8 | animtest/mod41.bin | 0x40, 0x34 |
| early | A3 | 22 | mod30.bin | 0x38 |
| oldest | 9B | 43 + `BLOCKS.bin` | frontend/mod30.bin, swapcircle/mod22.bin | 0x38, in `BLOCKS.bin` 0x3C |
| Nintendo 64 | 4D (+9) | 36 | mod49.bin | - |

Current: textures 54 (count A0), positions 58 (90), colours 5C (94), texture coordinates 60 (96), shaders 64 (A2), lists 68 (A1), drawing commands 78, 7C (see-through), 80 (water)
with u16 sizes 84, 86, 88; lowest and highest y 8A, 8C; s16 height 8E, which is added to y. Positions have 3 fraction bits. No normals: the light is in the colours.
Old: the same with counts at 8E, 92, 94, 9E, 9F, A0, no height, whole numbers. Shader array bit 0x20: each vertex also has a byte in the place of the normal,
a number in a table that is not in the file (**Unknown**). 4C and 50 are polygons and groups for collision (**Probable**, not decoded).

`mod49.bin` (old Diamond Bay) is in the Nintendo 64 form, each block 9 bytes late: u32 textures (16 bytes: u32 number, u32, u16 width, height), vertices, triangles, shapes; u16 counts at 32, 34, 36, textures at 4C (**Proven**, all counts add up).

**Old texture numbers.** The banks for the terrain in `.bin`, `.lzo.bin` and `BLOCKS.bin` are gone. Where the same triangle exists in a version that still has its bank, its texture is taken when 80 % of the
matching triangles agree. The .glb names the old number and the source of the picture. Others stay without a picture and are marked `missing`.

### `HITS.bin`, `MODLINES.bin`

u32 offsets; 20 bytes per line: s16 x1, x2, y1, y2, z1, z2, u8 height at both ends, u8 mask, u8 kind, s16 number or -1, s16 0.
Mask: a group of things is stopped if it has a bit that is not in the mask; with 0x80 the two heights are one s16 (**Proven**). Kind, lower 6 bits: 1 plain wall, 6 and 16 an edge at which Fox pulls himself up, from 4.4 to 64 above the ground (**Proven**, changed and tested), 13 a stone can be pushed there (Probable). Kind with 0x80: not a wall, only an action (Probable). HITS has one list per block, numbered as in `TRKBLK.tab`: 16,743 lines in 817 blocks.
**Proven**: 92 % lie inside the height of their block, 77 % if shifted by one. `MODLINES`: 44 lists, named by s16 0x6E of an object definition (**Proven**: pushable blocks, ice floes, lifts).

### `ANIM.BIN`, `PREANIM.BIN`, `MODANIM.BIN`, `AMAP.BIN`

20,084 entries in 60 files, 2,558 different contents. The format is that of the Nintendo 64 game with finer angles (**Proven**: in every entry the channels end exactly at the frames and their bits fill the frame).

| Offset | Meaning |
|---|---|
| 1 | u8: 0x10 loops, low half: speed of blending |
| 2, 4 | u16: offset of the frames; of the movement of the whole object, or 0 |
| 6, 7, 8 | u8: tracks, frames, bytes per frame |
| A | u16 words, three axes per track |

Word: bits 0-3 = bits in each frame, the rest a base value. Rotation = (word & FFF0) + (bits << 2), 65536 = full turn. If bit 4 is set, another word follows: with bit 4 also set it is the
scale, (word & FFC0) + (bits << 1), 1024 = 1, 0 = 1, and bit 5 says that a position follows; otherwise it is the position, (word & FFF0) + bits, in 1/512 unit, added to the joint's offset.
Order: x, then y, then z. (**Proven**, `animdecode_func00_80006FA4` and `80006724`, and by the poses.)

`MODANIM`: u16 offsets, then the animation numbers of each model, -1 between groups. `AMAP`: u32 offsets, one row per animation: for each joint its track, filled up to 8 bytes.
**Proven**: all 5,180 rows name tracks that exist. The speed is set by the game; the .glb files use 30 frames per second. `PREANIM` is a bank like the others. `ANIM.INDEX` (35 u16): **Unknown**.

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

`tools/sfa/sound.py` converts all of this: samples and streams to WAV, songs to MIDI, speech to MP3, lists and instruments to JSON.

| Files | Contents | Used by the game | Becomes |
|---|---|---|---|
| `streams/**/*.adp` (749) | Speech and music from the disc drive | 572 are in `Streams.bin`, 177 are not (85 of these without a listed copy) | WAV |
| `audio/starfoxs.*`, `starfoxm.*` | MusyX: 815 samples of sound effects, 641 of instruments | yes; 40 samples of `starfoxs` are not reached from an instrument or from `Sfx.bin` | WAV, JSON |
| `audio/midi.wad` | 111 songs | 96 are in `Music.bin`. Of the other 15, 12 have notes | MIDI, JSON |
| `audio/data/Empty0.bin` to `Empty7.bin` | Filler, all the same | no | |
| `musyxbin/` | Two earlier projects with 229 and 1353 samples, 51 songs | no | WAV, MIDI, JSON |
| `SFX`, `MUSIC`, `AMBIENT` | Nintendo 64 banks with 950, 571 and 124 samples | no | WAV, JSON |
| `AUDIO` | Nintendo 64: sound list, 111 + 38 songs, reverb settings | no | MIDI, JSON |
| `MPEG` | Nintendo 64: 1037 speech clips, 79 minutes | no | MP3, JSON |
| `SFXACTIONS.bin`, `SFXEVENTS`, `SFXINDEX.tab`, `INSTRUMENTS.bin` | Numbers without a known meaning; `INSTRUMENTS.bin` is only `FFFF` | no | JSON |

### Streams

No header. Blocks of 32 bytes with 28 samples for each of two channels, 48 kHz (**Proven**: all 749 files, 581,124,096 samples, come out the same as with FFmpeg).

| Offset | Type | Meaning | Evidence |
|---|---|---|---|
| 0x00 | u8[2] | Left, right: bits 4-7 filter (0 to 3), bits 0-3 shift | Proven |
| 0x02 | u8[2] | The same again | Proven |
| 0x04 | u8[28] | One sample each: bits 0-3 left, bits 4-7 right | Proven |

Factors of the filters for the two samples before, in 1/64: 0 and 0, 60 and 0, 115 and -52, 98 and -55. In 680 files both channels are the same; these become WAV files with one channel.

### MusyX samples: `.sdi`, `.sam`

`.sdi` has 32 bytes for each sample, then `FFFFFFFF`, then 40 bytes for each. `.sam` has the data, each sample on a multiple of 32 bytes. In all four projects the samples follow each other
without a gap up to the end of the file.

| Offset | Type | Meaning | Evidence |
|---|---|---|---|
| 0x00 | u16 | Number | Proven |
| 0x04 | u32 | Offset in `.sam` | Proven |
| 0x0C | u8 | Key at which it sounds as recorded | Probable |
| 0x0E | u16 | Samples per second | Proven |
| 0x10 | u32 | Bits 0-23 number of samples, bits 24-31 kind (always 0) | Proven, kind Probable |
| 0x14 | u32[2] | First sample and length of the loop, 0 for none | Proven |
| 0x1C | u32 | Offset of the second part | Proven |

| Offset, second part | Type | Meaning | Evidence |
|---|---|---|---|
| 0x00 | u16 | 8, the bytes in a frame | Proven |
| 0x02 | u8[2] | First byte of the first frame and of the frame with the start of the loop | Proven |
| 0x04 | s16[2] | The two samples before the loop, the older one first | Proven |
| 0x08 | s16[16] | Eight pairs of factors | Proven |

A frame has 8 bytes: bits 4-7 of the first are the pair, bits 0-3 the scale; then 14 codes of 4 bits. `sample = (code << scale + 11) + 1024 + before * factor1 + before_that * factor2 >> 11`, limited to 16 bits.
In the two projects of the game all 339 loops have exactly the decoded samples in the field at 0x04 (**Proven**). In `musyxbin/` this field is mostly wrong, but the sound at the
end of the loop still fits its start.

### MusyX projects: `.pro`

Groups that follow each other, then `FFFFFFFF`. All group ends fit in the four files (**Proven**).

| Offset | Type | Meaning | Evidence |
|---|---|---|---|
| 0x00 | u32 | End of the group | Proven |
| 0x04 | u16 | Number | Proven |
| 0x06 | u16 | 0 songs, 1 sound effects | Proven |
| 0x08 | u32[5] | Offsets of the lists of macros, samples, tables, key maps and layers in the group. u16 numbers, `FFFF` ends; bit 15 starts a range that ends with the next number | Proven |
| 0x1C | u32 | Kind 1: sounds. Kind 0: instruments | Proven |
| 0x20 | u32 | Kind 0: instruments of channel 10 | Probable |
| 0x24 | u32 | Kind 0: settings of songs | Proven |

- Sounds: u16 count, u16 0, then 10 bytes each: u16 number, u16 object, u8 priority, voices, velocity, pan, key, 0.
- Instruments: 6 bytes each, `FFFF` ends: u16 object, u8 priority, voices, program, 0.
- Settings of a song: u16 number, u16 0, then for each of 16 channels u8 program, volume, pan, reverb, chorus. The numbers 0 to 110 are the places in `midi.wad`.

The two top bits of an object give its kind: 0 macro, `0x4000` key map, `0x8000` layer. `starfoxs.pro` has the group of `starfoxm.pro` as well, but not its samples.

### MusyX instruments: `.poo`

Four offsets: macros, tables, key maps, layers. In each part: u32 size with this header, u16 number, u16 0, contents; `FFFFFFFF` ends (**Proven**).

- Macro: commands of two u32 each. Bits 0-6 of the first are the command (**Proven**, the loop at `0x8004D06C` of `default.dol` with the jump table at `0x802E0B80`).
  Followed by the converter: `0x10` plays a sample (bits 8-23). `0x02`, `0x03`, `0x06`, `0x08`, `0x0A`, `0x13`, `0x25` and `0x28` go on in the macro in bits 16-31. Every sample and macro named this way exists.
- Key map: 128 entries of 8 bytes: u16 object or `FFFF`, s8 transpose, u8 pan, s16 priority (Probable).
- Layer: u32 count, then 12 bytes each: u16 object, u8 lowest and highest key, s8 transpose, u8 volume, s8 priority, u8 surround, u8 pan, 3 bytes 0 (Probable after the keys).
- Table: 20 bytes, an envelope: s32 attack, s32 decay, u16 sustain, u16 release, s32, s32, stored with the lowest byte first (Probable).

### MusyX songs: `.son` and `midi.wad`

**Proven** from the player in `default.dol` (`0x80042BF4` to `0x80043740`); all 162 songs decode, 167,054 notes. 384 ticks are a quarter note.

| Offset | Type | Meaning |
|---|---|---|
| 0x00 | u32 | Offset of the 64 tracks: u32 offset each, 0 for none |
| 0x04 | u32 | Offset of the list of regions: u32 offset each |
| 0x08 | u32 | Offset of the channels: u8 for each track |
| 0x0C | u32 | Offset of changes of tempo or 0: u32 tick, u32 beats per minute; `FFFFFFFF` ends |
| 0x10 | u32 | Beats per minute. Bit 31: the ticks at 0x14 are given for each channel |
| 0x14 | u32 or u32[16] | Tick to which the song jumps back |

A track is a list of 12 bytes:

| Offset | Type | Meaning |
|---|---|---|
| 0x00 | u32 | Tick |
| 0x04 | u8[2] | Program and volume to set, `FF` for none |
| 0x08 | s16 | Region; -1 ends the track, -2 jumps to the entry whose number is at 0x0A |
| 0x0A | s8[2] | Added to the key and to the velocity of all notes |

A region: u32 8, u32 offset of the changes of pitch, u32 offset of the changes of modulation (0 for none), then events. Each starts with u16 ticks since the last one:

| Bytes 2 and 3 | Meaning |
|---|---|
| `FF FF` | End |
| both below 80 | Key and velocity; a u16 length follows. Both 0: only time passes, no length |
| `80`+n, `00` | Program n |
| `80`+n, `80`+c | Controller c gets n |

Changes of pitch: pairs of time and difference; each is 7 bits, or 15 bits if bit 7 of the first byte is set, the difference with a sign. `80 00` ends them. The value starts at 0x2000 for pitch and at 0 for modulation.

The songs in `midi.wad` have no names. 24 of them have at least half of their notes in common with a named file in `musyxbin/`, and get its name after their number.

### Nintendo 64 banks: `SFX`, `MUSIC`, `AMBIENT`

`.tab`: offset of the control part (0), of the samples, of the end. The format is the one of the sound library of the Nintendo 64 development kit ("B1"), also used by
Diddy Kong Racing and Dinosaur Planet; the author's disassemblies of these describe all fields. All 1645 samples are ADPCM: 9 bytes for 16 samples, with a code book for each. All 447 loops
have a copy of the decoded frame in which they start, and the converter gives exactly that (**Proven**).

`SFX`: the key of a sound is a change of speed, `22050 * 2^((key - 60) / 12)` samples per second. This agrees with the sample rates of the same recordings in
`musyxbin/starfox`: 792 of the 950 were found there by their waveform, and keys 48, 54, 60 and 66 are mostly 11025, 16000, 22050 and 32000 Hz there (**Proven**).

### `AUDIO.bin`

| Part | Contents | Evidence |
|---|---|---|
| 0 | 4096 sounds of 14 bytes, 2431 with a sample. Counted from 1 | Proven |
| 1, 2 | 111 and 38 songs ("S1"); 23 and 2 of them have no notes | Proven |
| 3 to 23 | Reverb: s32 number of sections, s32 length, then 8 s32 for each section. The rest of each is old memory with names of texture files | Probable |
| 24 | u32 4 | Unknown here; in Dinosaur Planet the setting to use |

A sound: u16 sample in `SFX` counted from 1, or with bit 15 clip in `MPEG` counted from 1; u8 volume, lowest volume, pitch in percent, pan, reverb, flags; u16 unknown; u16 distance of
full volume; u16 distance of silence (Probable: names from the code of Dinosaur Planet, the values fit).

A song has u32 offsets of 16 tracks, one for each channel, and u32 ticks for a quarter note, then MIDI events in which every note has its length. `FE hh ll nn` repeats nn bytes from hhll before it, `FE FE` is a plain `FE`,
except in the six bytes after `FF 2D`, the end of a loop, which are not packed. 28 of the songs have more than half of their notes in common with a song of `midi.wad` (**Proven**).

### `MPEG.bin`

`MPEG.tab` has the offset of each clip. A clip is a row of MPEG layer III frames, then 8 or 10 bytes `FF`. 1036 are 22050 Hz with one channel; clip 512 is 11025 Hz with two channels (**Proven**).

Sources: [AGSC, Retro Modding Wiki](https://wiki.axiodl.com/w/AGSC_(File_Format)) for the names of the fields and macro commands of MusyX, and the author's Dinosaur Planet and
Diddy Kong Racing disassemblies for the fields of the Nintendo 64 files.

### Lists in `audio/data`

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

## Films

### THP

`starfox.thp` (1800 pictures, 60.1 s) and `rebirth.thp` (811 pictures, 27.1 s): 640 x 480, 29.97 pictures per second, stereo sound at 32,000 Hz.

| Offset | Type | Meaning | Evidence |
|---|---|---|---|
| 0x00 | char[4] | `THP\0` | Proven |
| 0x04 | u32 | Version, `0x00010000` | Proven |
| 0x08 | u32 | Size of the largest frame | Proven |
| 0x0C | u32 | Largest number of sound samples in a frame | Proven |
| 0x10 | f32 | Pictures per second | Proven |
| 0x14 | u32 | Number of frames | Proven |
| 0x18 | u32 | Size of the first frame | Proven |
| 0x1C | u32 | Size of all frames | Proven |
| 0x20 | u32 | Offset of the list of parts | Proven |
| 0x24 | u32 | Offset of a list with the end of each frame, counted from the first frame: 0x58 in `rebirth.thp`, 0 (no list) in `starfox.thp` | Proven |
| 0x28 | u32 | Offset of the first frame | Proven |
| 0x2C | u32 | Offset of the last frame | Proven |

The list of parts is a u32 count and 16 bytes with the kinds (0 = picture, 1 = sound, 0xFF = none), then u32 width and height, then u32 channels, samples per second and number of samples.

Each frame begins with four u32: size of the next frame, size of the frame before, size of the picture, size of the sound. The picture is a JPEG in which the byte 0x00 after each 0xFF of the compressed data is left out; putting it back gives a normal JPEG (**Proven**: all 2,611 pictures). The sound is a u32 size per channel, a u32 number of samples, 16 s16 factors per channel, two s16 earlier samples per channel, and then per channel blocks of 8 bytes for 14 samples: one byte with the pair of factors (high half) and the shift (low half), and 14 numbers of 4 bits. `sample = (number * 2^shift * 2048 + f1 * last + f2 * last_but_one + 1024) >> 11` (**Proven**: with the 1024, the last samples of a frame are those that the next frame stores in 98% of 1,196 cases checked; without it in under 1%).

### HVQM4

`crap starfox.h4m`: version 1.3, 320 x 240, 2,269 pictures, 75.7 s at 29.97 pictures per second. The header gives no sound and no sound blocks are in the file.

| Offset | Type | Meaning | Evidence |
|---|---|---|---|
| 0x00 | char[16] | `HVQM4 1.3` | Proven |
| 0x10 | u32 | Size of the header, 0x44 | Proven |
| 0x14 | u32 | Size of the rest. The file ends exactly there | Proven |
| 0x18 | u32 | Groups, 76 | Proven |
| 0x1C | u32 | Pictures, 2,269 | Proven |
| 0x20 | u32 | Sound blocks, 0 | Proven |
| 0x24 | u32 | Microseconds per picture, 33,367 | Proven |
| 0x34 | u16[2] | Width, height | Proven |
| 0x38 | u8[2] | Colour planes are 1/2 as wide, 1/2 as high | Proven |

A group has a header of five u32 (size of the group before, size, pictures, sound blocks, 0x01000000) and holds 30 pictures, the last one 19. A picture has a header of u16 1, u16 kind (0x10 = I, stands alone; 0x20 = P, made from the picture before), u32 size. Every group is one I picture and then P pictures; there are no B pictures (**Proven**).

| Offset in picture | Type | Meaning | Evidence |
|---|---|---|---|
| 0x00 | u32 | Number in the group | Proven |
| 0x04 | u8 | Shift of block means, 1 | Proven |
| 0x05 | u8 | Shift of pattern sums, 9 | Proven |
| 0x08 | u16[2] | I: column and row of the nest. P: 0 | Proven |
| 0x0C | u32[16] or u32[17] | Offsets of the pieces, from the end of this list | Proven |

Each piece is a u32 size and that many bytes. Pieces: kinds and zero runs of the Y blocks; the same for the U and V blocks; means, factors and raw bytes for Y, for U and for V; then in I pictures the zero runs of the means of Y, U, V, in P pictures the moves across, the moves down, the kinds of squares and the "only moved" flags. A piece that needs a Huffman tree begins with it (bit 1 = fork, bit 0 = value of 8 bits). U and V use the trees of Y, all zero runs use the tree of the second piece, and moves down use that of moves across.

Blocks are 4 x 4 pixels. Kind 0 is a slope towards the neighbours' means, 1-5 a sum of that many patterns, 6 plain pixels, 8 flat. The mean is coded as a change from the average of the left and upper means (127 before the first); in P pictures from the mean before it, which starts at 127 again only after a moved square. A pattern is 16 bits: column (6), row (5), two bits for steps of 2 pixels, the two low bits of the factor, sign. Its 4 x 4 values are the top four bits of nest pixels. The nest of an I picture is a 70 x 38 part of its Y means; blocks of a P picture that are not moved use the nest of the last I picture. P pictures are made of squares of 8 x 8 pixels, moved in half pixels or coded anew; a moved block can get a new mean, a new contrast and up to four patterns from the picture before.

**Proven** by the data: in all 2,269 pictures the raw pieces are used up to the last byte, and other pieces to the end apart from padding. Changing the block order, the place of the nest, or the size of any factor makes the last picture of a group fit the next I picture worse. **Probable**: the rounding of the last bit, chosen the same way.

## Cutscenes: OBJSEQ and ANIMCURV

An object sequence is a list of actors. Every actor has a curve with events and key frames. `OBJSEQ.tab` holds u16 numbers: the first actor of each
sequence, up to the first actor of the next one (**Proven**, `animseqPlay`). 51 folders have the same file as the root, `gpshrine` a slightly shorter one, and the six folders with the older curve format older ones.

**Actor**, 8 bytes in `OBJSEQ.bin`

| Offset | Type | Meaning | Evidence |
|---|---|---|---|
| 0x00 | u32 | Copied to the state of the sequence, mostly 0 | Unknown |
| 0x04 | u16 | Flags: 0x4000 use an object of this type that is already there; 0x8000 clears two bytes of the placement; 0x2000 and 0x1000, only in the first actor, two calls to the player; 0x0F00 a number that is stored at 0x24 of the placement; low byte: switches for what the sequence drives | Proven for what the code does, purpose partly unknown |
| 0x06 | u16 | Object type, 0xFFFF the object that starts the sequence, 0xFFFE the camera | Proven |

`OBJSEQ2C.tab` (`OBJSEQ2CURVE.tab` for `ANIMCURVES`) holds for each sequence the number of the curve of its first actor; the others follow (**Proven**, `animseqLoadActor`).

**ANIMCURV.tab**: a u32 for each curve, up to 0xFFFFFFFF. Bit 31: the curve is in the file of this folder; the rest is its offset. **Curve**: char[4] `SEQA` or `SEQB`,
u16 size of what follows, u16 number of 4-byte words with events, the events, then the keys (**Proven**, `animseqIndexCurves`). Encoding all 52,045 curves of the disc again gives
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

## Numbers in an object definition

| Offset | Type | Meaning | Evidence |
|---|---|---|---|
| 0x88 | s16 | Map that belongs to the object (ships, lifts, stones), or -1 | Proven: opened when the object is set up |
| 0x8A | s16 | Text shown when the thing is picked up for the first time or lies in the shop, or -1. 584 "You picked up a STAFF ENERGY GEM!" | Proven for the pick-ups, Probable for the shop |
| 0x8C | s16[4] | Numbers of the old item list, or -1. Byte 0xE8 of the object chooses one | Proven. Only read, never shown |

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
| `thefront`, `swaphollow`, `dfpbot`, `cfrace` | The `.tab` files of an old level folder, one after the other in alphabetical order. A text-mode copy joined them, so each one ends before its first byte 1A, and one 1A closes the file. In `thefront`, the tables `OBJSEQ`, `OBJSEQ2C` and `TEX0` are those of `cloudtreasure` up to exactly that byte (1,323, 637 and 1,214 bytes) | Proven |
| `SAVEGAME.bin`, `SAVEGAMES.bin` | One ready-made save of 0x1800 bytes in the layout of the Nintendo 64 game: 12 bytes each for Krystal and Sabre (health at 1, highest health at 2), 0xB4 bytes of settings each from 0x20, character at 0x2F7, name at 0x300, game flags at 0x12D4 and 0x17AC, positions at 0x16D4, checksum twice at 0x17F0 | Probable. It differs from the save in the Nintendo 64 ROM of 1 December 2000 in 29 bytes of flags and the checksum |
| `TABLES.bin2` | The first 126 bytes of `TABLES.bin` | Proven |
| `CHAPBITS.bin` | 81,920 bytes, 18 of them not zero, near 0x1EDC and 0x5668 | Unknown |
| `DLLS.bin` | 800 modules of MIPS code, each on 16 bytes: u32 header size (0x20 + 4 per function), data, constants (0xFFFFFFFF none), u16 number of functions, u16 0, then u32 offsets from the end of the header: constructor, destructor, 0, functions, 0 | Proven by structure |
| `DLLSIMPORTTAB.bin` | 592 addresses in the Nintendo 64 program that modules import, padded with zeros | Probable |

The flags of `SAVEGAME.bin` do not fit the `BITTABLE.bin` of this disc. Compared with the ROM, a long row of 4-bit values (17, 17, 17 ...) stands one bit further on (34, 34, 34 ...). So flags were added between December 2000 and the date of this file, and its own flag table is not on the disc (**Probable**).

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
