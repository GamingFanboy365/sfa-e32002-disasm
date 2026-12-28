# Data structures of the debug executable

This page covers `files/default.dol` (`GSAJ01_E3_DBG`). It lists the tables in the data sections that mix field types. The same list is in [`symbols/GSAJ01_E3_DBG/structs.tsv`](../../symbols/GSAJ01_E3_DBG/structs.tsv) for scripts. Tables with one element type have a `data:` type in `config/GSAJ01_E3_DBG/symbols.txt` and are not repeated here.

## How the layouts were found

An object is typed by the instructions that read it, not by how its bytes look. A scratch tool followed every constant address through the code, with offsets, index steps and arguments, and also through calls into other DLLs. The loads give the field sizes, the index step gives the record size.

- **Proven**: the default. The functions in the evidence column read the fields at these offsets.
- **Probable**: the row says so. The address is stored in an object and read back at the same offset in the same source file.
- **Dinosaur Planet**: no code of this build reads the bytes, but the Nintendo 64 predecessor has the same table with the same values, and its code reads it. The function names in those rows come from the disassembly of that game (https://github.com/GamingFanboy365/dplanet-disasm).
- **No reader found**: no code that reads the bytes was found. Such data has no type.

An array whose end is not set by a count in the code is taken to run up to the next object that the code refers to.

Layout notation: `type name` or `type name[count]`, separated by `;`. `pad` bytes are zero in every record and not seen read. `raw` bytes are not zero in some record, but no read was found. Names such as `unk0C` only say the offset; other names describe what the code does with the field.

In all: 181 tables, 40,750 bytes, of which 587 bytes are `raw`.

## Triangle list (N64 style)

Lists for two draw functions: `fn_800A6D88` turns pairs of entries into display list commands, `fn_800A6E50` sends them to the GPU at once. The caller passes the number of triangles, so the sizes are proven. The three indices point into the vertices loaded before.

`u8 flags; u8 v0; u8 v1; u8 v2; pad pad04[12]` (0x10 bytes)

| Address | Records | Read by |
|---|---|---|
| `0x802CFC90` | 12 | fox_func28_8019719C, fn_800A6D88 |
| `0x802CFE88` | 12 | tricky_drawWarpTube, fn_800A6D88 |
| `0x802D0500` | 12 | dll_210_drawBurning, fn_800A6D88 |
| `0x802D0650` | 6 | dll_18F_draw, fn_800A6D88 |
| `0x802D0790` | 12 | scalesanim_drawBeam, fn_800A6D88 |
| `0x802D0940` | 12 | WMgeneralscales_drawBeam, fn_800A6D88 |
| `0x802D0A88` | 12 | dll_256_drawBeam, fn_800A6D88 |
| `0x802EDDE0` | 12 | objprint_func06_800953E8, objprint_func0F_800968B8, fn_800A6D88 |
| `0x802EDEE0` | 2 | objprint_func0E_800966B4, fn_800A6D88 |
| `0x802EDF50` | 10 | objprint_func0A_80095CD4, fn_800A6D88 |
| `0x802EDFF0` | 8 | objprint_func0A_80095CD4, fn_800A6D88 |
| `0x802EE098` | 12 | **Probable**: no code refers to it; a box, all records fit (corners 0 to 7) |
| `0x802EE158` | 20 | objprint_func07_80095844, objprint_func08_80095AEC, fn_800A6D88 |
| `0x802EE298` | 2 | objprint_func0D_800964D4, fn_800A6D88 |
| `0x802EEA80` | 20 | objprint_dolphin_func10_80098A00, fn_800A6E50 |
| `0x802F5DF0` | 32 | modelfx_func06_800EA3D8, fn_800A6E50 |
| `0x802F5FF0` | 10 | **Probable**: no code refers to it; all records fit the 20 vertices of the list before it |
| `0x8030CE18` | 8 | fn_80185A14, fn_800A6D88 |
| `0x8030D7E8` | 2 | **Probable**: no code refers to it; a square with the four vertices at `0x8030D7A8` |
| `0x80311740` | 12 | dll_0FF_draw, fn_800A6D88 |
| `0x80313A58` | 12 | newtrigger_func1A_802007CC, fn_800A6D88 |
| `0x80314DE8` | 8 | laser_161_draw, fn_800A6D88 |
| `0x80315FB8` | 2 | robotpatrol_1A0_drawLaser, fn_800A6D88 |
| `0x80319738` | 2 | laser_19F_draw, fn_800A6D88 |
| `0x8031C978` | 12 | Dinosaur Planet (N64, same engine, same values): DBFireBall_drawTrail passes the same 12 triangles to DBFireBall_drawRibbon |
| `0x8031D408` | 2 | laser_23E_draw, fn_800A6E50 |
| `0x80321340` | 12 | dll_273_drawTrail, dll_273_drawRibbon, fn_800A6D88 |
| `0x80321448` | 2 | dll_274_drawIcon, fn_800A6D88 |
| `0x80321468` | 2 | dll_274_drawIcon, fn_800A6D88 |

## Vertex (N64 style)

16 bytes a vertex: position, texture coordinates, colour. `fn_800A6E50` reads every field; the other lists are loaded with a display list command that holds their count.

`s16 x; s16 y; s16 z; pad pad06[2]; s16 s; s16 t; u8 r; u8 g; u8 b; u8 a` (0x10 bytes)

| Address | Records | Read by |
|---|---|---|
| `0x802D06B0` | 6 | dll_18F_draw copies them, then loads them with a display list command |
| `0x802EE2B8` | 16 | objprint_func07_80095844, objprint_func08_80095AEC, objprint_func0D_800964D4 load them with display list commands |
| `0x802EEBC0` | 12 | objprint_dolphin_func10_80098A00, fn_800A6E50 |
| `0x802F5CB0` | 20 | modelfx_init |
| `0x8030CE98` | 8 | fn_80185A14 |
| `0x8030D7A8` | 4 | **Probable**: no code refers to it; a square of 256 units, all records fit |
| `0x80321488` | 4 | dll_274_drawIcon loads them with a display list command |
| `0x803214C8` | 5 | dll_274_drawIcon loads them with a display list command |

`s16 x; s16 y; s16 z; u16 flag; s16 s; s16 t; u8 r; u8 g; u8 b; u8 a` (0x10 bytes)

| Address | Records | Read by |
|---|---|---|
| `0x802EDF10` | 4 | objprint_func0A_80095CD4 loads 4 vertices with a display list command |

## Debug menu item

`diMenu` walks the items until type 0x0A, which ends the list. In the data, headings have type 4 and lines have type 1 or 3.

`u8 type; pad pad01[1]; u16 x; s16 y; pad pad06[2]; u32 colour; ptr text; ptr action; ptr callback; u8 state; pad pad19[3]` (0x1C bytes)

| Address | Records | Read by |
|---|---|---|
| `0x803075B8` | 24 | diMenu, fn_8017B384, fn_8017BA10, diMenuStringInit |
| `0x803078EC` | 14 | diMenu, fn_8017B384, fn_8017BA10, diMenuStringInit |
| `0x80307BB8` | 18 | diMenu, fn_8017B384, fn_8017BA10, diMenuStringInit |
| `0x80307E28` | 11 | diMenu, fn_8017B384, fn_8017BA10, diMenuStringInit |
| `0x80307F8C` | 6 | diMenu, fn_8017B384, fn_8017BA10, diMenuStringInit |
| `0x80308058` | 8 | diMenu, fn_8017B384, fn_8017BA10, diMenuStringInit |
| `0x80308138` | 8 | diMenu, fn_8017B384, fn_8017BA10, diMenuStringInit |
| `0x8030823C` | 12 | diMenu, fn_8017B384, fn_8017BA10, diMenuStringInit |
| `0x803083A8` | 6 | diMenu, fn_8017B384, fn_8017BA10, diMenuStringInit |
| `0x803084A4` | 6 | diMenu, fn_8017B384, fn_8017BA10, diMenuStringInit |
| `0x80308580` | 5 | diMenu, fn_8017B384, fn_8017BA10, diMenuStringInit |
| `0x80308680` | 4 | diMenu, fn_8017B384, fn_8017BA10, diMenuStringInit |
| `0x80308764` | 3 | diMenu, fn_8017B384, fn_8017BA10, diMenuStringInit |
| `0x803087E4` | 3 | diMenu, fn_8017B384, fn_8017BA10, diMenuStringInit |
| `0x80308874` | 3 | diMenu, fn_8017B384, fn_8017BA10, diMenuStringInit |
| `0x803088E0` | 3 | diMenu, fn_8017B384, fn_8017BA10, diMenuStringInit |
| `0x80308960` | 3 | diMenu, fn_8017B384, fn_8017BA10, diMenuStringInit |
| `0x803089E0` | 4 | diMenu, fn_8017B384, fn_8017BA10, diMenuStringInit |
| `0x80308A70` | 4 | diMenu, fn_8017B384, fn_8017BA10, diMenuStringInit |
| `0x80308AFC` | 4 | diMenu, fn_8017B384, fn_8017BA10, diMenuStringInit |
| `0x80308BF8` | 14 | diMenu, fn_8017B384, fn_8017BA10, diMenuStringInit |
| `0x8030C7E4` | 2 | diMenu, fn_8017B384, fn_8017BA10, diMenuStringInit |
| `0x8030CF24` | 2 | diMenu, fn_8017B384, fn_8017BA10, diMenuStringInit |
| `0x8030D018` | 2 | diMenu, fn_8017B384, fn_8017BA10, diMenuStringInit |
| `0x8030D060` | 2 | diMenu, fn_8017B384, fn_8017BA10, diMenuStringInit |
| `0x8030D0C0` | 7 | diMenu, fn_8017B384, fn_8017BA10, diMenuStringInit |
| `0x8030D4BC` | 2 | diMenu, fn_8017B384, fn_8017BA10, diMenuStringInit |
| `0x8030D4F8` | 2 | diMenu, fn_8017B384, fn_8017BA10, diMenuStringInit |
| `0x8030D68C` | 5 | diMenu, fn_8017B384, fn_8017BA10, diMenuStringInit |
| `0x8030D818` | 2 | diMenu, fn_8017B384, fn_8017BA10, diMenuStringInit |
| `0x8030DB04` | 2 | diMenu, fn_8017B384, fn_8017BA10, diMenuStringInit |

## Object editor menu line

Used by the object editor of this build. In the data, every list ends with kind 0 and the label `END`, and `target` of kind 10 points to another list. The other kinds were not worked out.

`char label[32]; u32 kind; u32 offset; u32 target` (0x2C bytes)

| Address | Records | Read by |
|---|---|---|
| `0x80308F78` | 12 | fn_801823B0, fn_801826EC, fn_80184430, fn_801844CC |
| `0x80309188` | 7 | fn_801823B0, fn_801826EC, fn_80184430, fn_801844CC |
| `0x803092BC` | 4 | fn_801823B0, fn_801826EC, fn_80184430, fn_801844CC |
| `0x8030936C` | 6 | fn_801823B0, fn_801826EC, fn_80184430, fn_801844CC |
| `0x80309474` | 5 | fn_801823B0, fn_801826EC, fn_80184430, fn_801844CC |
| `0x80309754` | 3 | fn_801823B0, fn_801826EC, fn_80184430, fn_801844CC |
| `0x80309D8C` | 3 | fn_801823B0, fn_801826EC, fn_80184430, fn_801844CC |
| `0x8030ACD0` | 8 | fn_801823B0, fn_801826EC, fn_80184430, fn_801844CC |
| `0x8030AE30` | 7 | fn_801823B0, fn_801826EC, fn_80184430, fn_801844CC |
| `0x8030AF64` | 3 | fn_801823B0, fn_801826EC, fn_80184430, fn_801844CC |
| `0x8030AFE8` | 7 | fn_801823B0, fn_801826EC, fn_80184430, fn_801844CC |
| `0x8030B11C` | 8 | fn_801823B0, fn_801826EC, fn_80184430, fn_801844CC |
| `0x8030B27C` | 14 | fn_801823B0, fn_801826EC, fn_80184430, fn_801844CC |
| `0x8030B4E4` | 11 | fn_801823B0, fn_801826EC, fn_80184430, fn_801844CC |
| `0x8030B6C8` | 5 | fn_801823B0, fn_801826EC, fn_80184430, fn_801844CC |
| `0x8030B7A4` | 4 | fn_801823B0, fn_801826EC, fn_80184430, fn_801844CC |
| `0x8030B854` | 5 | fn_801823B0, fn_801826EC, fn_80184430, fn_801844CC |
| `0x8030B930` | 11 | fn_801823B0, fn_801826EC, fn_80184430, fn_801844CC |
| `0x8030BB60` | 8 | fn_801823B0, fn_801826EC, fn_80184430, fn_801844CC |

## Object editor table

`fn_80181F38` copies the two pointers into arrays indexed by object number. `defaults` points to a placement record whose third byte is its length in words; `fn_80184538` copies length * 4 bytes when the editor places an object.

`u32 objectId; ptr menu; ptr defaults` (0xC bytes)

| Address | Records | Read by |
|---|---|---|
| `0x8030BDE0` | 121 | fn_80181F38 (ends at id -1) |

## Picture menu item

Items of the front-end menus. `picmenu_open` copies them to a work array and the drawing and input functions read them there. `textureId` is -1 for no picture; the menu writes the loaded texture over it. `up`, `down`, `left` and `right` are the items the stick moves to, `child` is a second item that is used with it: when it is set, left and right change `child` and do not move the selection.

`ptr text; s16 textX; s16 textY; u16 textWidth; s16 x; s16 y; pad pad0E[2]; s32 textureId; u16 width; u16 flags; u8 font; u8 font2; s8 up; s8 down; s8 left; s8 right; s8 child; s8 glyphs[25]; s8 redraw; pad pad39[3]` (0x3C bytes)

| Address | Records | Read by |
|---|---|---|
| `0x80302AE0` | 9 | picmenu_open copies the items to a work array; picmenu_func04_80173E80, picmenu_draw, picmenu_growBounds and picmenu_func12_80174C58 read the fields there |
| `0x80302D38` | 5 | picmenu_open copies the items to a work array; picmenu_func04_80173E80, picmenu_draw, picmenu_growBounds and picmenu_func12_80174C58 read the fields there |
| `0x80302E64` | 3 | picmenu_open copies the items to a work array; picmenu_func04_80173E80, picmenu_draw, picmenu_growBounds and picmenu_func12_80174C58 read the fields there |
| `0x80302F18` | 2 | picmenu_open copies the items to a work array; picmenu_func04_80173E80, picmenu_draw, picmenu_growBounds and picmenu_func12_80174C58 read the fields there |
| `0x80302F90` | 2 | picmenu_open copies the items to a work array; picmenu_func04_80173E80, picmenu_draw, picmenu_growBounds and picmenu_func12_80174C58 read the fields there |
| `0x80303008` | 3 | picmenu_open copies the items to a work array; picmenu_func04_80173E80, picmenu_draw, picmenu_growBounds and picmenu_func12_80174C58 read the fields there |
| `0x803030BC` | 2 | picmenu_open copies the items to a work array; picmenu_func04_80173E80, picmenu_draw, picmenu_growBounds and picmenu_func12_80174C58 read the fields there |
| `0x80303134` | 2 | picmenu_open copies the items to a work array; picmenu_func04_80173E80, picmenu_draw, picmenu_growBounds and picmenu_func12_80174C58 read the fields there |
| `0x803031AC` | 1 | picmenu_open copies the items to a work array; picmenu_func04_80173E80, picmenu_draw, picmenu_growBounds and picmenu_func12_80174C58 read the fields there |
| `0x80303300` | 30 | picmenu_open copies the items to a work array; picmenu_func04_80173E80, picmenu_draw, picmenu_growBounds and picmenu_func12_80174C58 read the fields there |
| `0x80303A30` | 6 | picmenu_open copies the items to a work array; picmenu_func04_80173E80, picmenu_draw, picmenu_growBounds and picmenu_func12_80174C58 read the fields there |
| `0x80303B98` | 2 | picmenu_open copies the items to a work array; picmenu_func04_80173E80, picmenu_draw, picmenu_growBounds and picmenu_func12_80174C58 read the fields there |
| `0x80303C10` | 2 | Probable: picmenu_open copies the items to a work array; picmenu_func04_80173E80, picmenu_draw, picmenu_growBounds and picmenu_func12_80174C58 read the fields there |
| `0x80303C94` | 6 | picmenu_open copies the items to a work array; picmenu_func04_80173E80, picmenu_draw, picmenu_growBounds and picmenu_func12_80174C58 read the fields there |
| `0x80303DFC` | 4 | Probable: picmenu_open copies the items to a work array; picmenu_func04_80173E80, picmenu_draw, picmenu_growBounds and picmenu_func12_80174C58 read the fields there |
| `0x80303EF8` | 4 | Probable: picmenu_open copies the items to a work array; picmenu_func04_80173E80, picmenu_draw, picmenu_growBounds and picmenu_func12_80174C58 read the fields there |
| `0x80303FF8` | 2 | picmenu_open copies the items to a work array; picmenu_func04_80173E80, picmenu_draw, picmenu_growBounds and picmenu_func12_80174C58 read the fields there |
| `0x8030407C` | 1 | picmenu_open copies the items to a work array; picmenu_func04_80173E80, picmenu_draw, picmenu_growBounds and picmenu_func12_80174C58 read the fields there |
| `0x803040B8` | 1 | picmenu_open copies the items to a work array; picmenu_func04_80173E80, picmenu_draw, picmenu_growBounds and picmenu_func12_80174C58 read the fields there |
| `0x803042C8` | 2 | picmenu_open copies the items to a work array; picmenu_func04_80173E80, picmenu_draw, picmenu_growBounds and picmenu_func12_80174C58 read the fields there |
| `0x80304398` | 4 | picmenu_open copies the items to a work array; picmenu_func04_80173E80, picmenu_draw, picmenu_growBounds and picmenu_func12_80174C58 read the fields there |

## Shop item

60 items. The `SPshop` functions compare the index with 60. The code picks one of two pairs of game bits by a field of the player object; -1 means none. `price` is Probable.

`u8 price; u8 unk01[3]; u8 unk04; u8 unk05; s16 bitA0; s16 bitA1; s16 bitB0; s16 bitB1; s16 bitC` (0x10 bytes)

| Address | Records | Read by |
|---|---|---|
| `0x8031C138` | 60 | SPshop_func0B..SPshop_func17 (index < 0x3C) |

## Render mode

The public SDK type `GXRenderModeObj`, 24 modes in five groups.

`u32 viTVmode; u16 fbWidth; u16 efbHeight; u16 xfbHeight; u16 viXOrigin; u16 viYOrigin; u16 viWidth; u16 viHeight; pad pad12[2]; u32 xFBmode; u8 field_rendering; u8 aa; u8 sample_pattern[12][2]; u8 vfilter[7]; pad pad39[3]` (0x3C bytes)

| Address | Records | Read by |
|---|---|---|
| `0x802D8C98` | 4 | VIConfigure, GXSetCopyFilter; SDK type GXRenderModeObj |
| `0x802D8D88` | 3 | VIConfigure, GXSetCopyFilter; SDK type GXRenderModeObj |
| `0x802D8E3C` | 6 | VIConfigure, GXSetCopyFilter; SDK type GXRenderModeObj |
| `0x802D8FA4` | 7 | VIConfigure, GXSetCopyFilter; SDK type GXRenderModeObj |
| `0x802D9148` | 4 | VIConfigure, GXSetCopyFilter; SDK type GXRenderModeObj |

## Hit or sound event

Records that `objReactToHit` reads.

`s16 unk00; s16 unk02; s16 unk04; raw unk06[2]; u8 unk08; pad pad09[3]; f32 unk0C; raw unk10[4]` (0x14 bytes)

| Address | Records | Read by |
|---|---|---|
| `0x8031A298` | 28 | objReactToHit |

`s16 unk00; s16 unk02; s16 unk04; raw unk06[2]; u8 unk08; pad pad09[3]; f32 unk0C; pad pad10[4]` (0x14 bytes)

| Address | Records | Read by |
|---|---|---|
| `0x8031AAC0` | 50 | objReactToHit |
| `0x8031D190` | 28 | objReactToHit |
| `0x8031D518` | 11 | objReactToHit |

## Other tables

| Address | Name | Record | Records | Layout | Read by |
|---|---|---|---|---|---|
| `0x802CFFB8` |  | 0x14 | 32 | `char name[20]` | dll_0D4_func13_801B2D54 copies the table and prints name[i] for i below 32 |
| `0x802D67E0` | `sViTiming` | 0x26 | 7 | `u8 unk00; pad pad01[1]; u16 unk02; u16 unk04; u16 unk06; u16 unk08; u16 unk0A; u8 unk0C[4]; u16 unk10[4]; u16 unk18; u16 unk1A; u8 unk1C; u8 unk1D; u8 unk1E; u8 unk1F; u16 unk20; u8 unk22; pad pad23[1]; u16 unk24` | VI video timing: __VIInit, VIConfigure, setBBIntervalRegs, VISetBlack |
| `0x802D6E90` |  | 0x2 | 24 | `u8 line; u8 count` | PADSetSamplingRate (lbzx): 12 records for NTSC, 12 for PAL; passed to SISetXY |
| `0x802E5004` | `gTRKExceptionStatus` | 0x10 | 1 | `u32 unk00; u32 unk04; u16 unk08; pad pad0A[2]; u8 unk0C; u8 unk0D; pad pad0E[2]` | TRKExceptionHandler, TRKInterruptHandler, fn_8005E890 |
| `0x802E5014` |  | 0x14 | 1 | `u32 unk00; u8 unk04; pad pad05[3]; u32 unk08; u32 unk0C; u32 unk10` | fn_8005F4AC, fn_8005F530, fn_8005F608, fn_8005F64C |
| `0x802E5088` | `__files` | 0x48 | 3 | `u32 handle; u16 mode; pad pad06[2]; u8 unk08; pad pad09[1]; u8 unk0A; pad pad0B[1]; pad pad0C[8]; u32 unk14; ptr buffer; u32 bufferSize; ptr bufferPos; u32 bufferLeft; u32 unk28; pad pad2C[4]; u32 unk30; pad pad34[4]; ptr func38; ptr writeFunc; ptr func40; u32 unk44` | fwrite, fwide, __flush_buffer, __prep_buffer; the words at 0x38 to 0x40 point to functions |
| `0x802E7CA4` |  | 0x8 | 81 | `s16 unk00; s16 unk02; ptr unk04` | audioPlaySong |
| `0x802E7FA4` |  | 0x8 | 21 | `u16 id; u8 unk02; pad pad03[1]; ptr name` | audio_func04, audio_func09, audioPlayStream |
| `0x802E8440` |  | 0x34 | 4 | `u32 area[4]; u32 posX; u32 posY; u32 width; u32 height; u32 askedArea[4]; u32 flags` | fn_80069690, fn_800698B4, fn_800695C8, fn_8006962C; 0x10 to 0x1C: Dinosaur Planet (N64, same engine, same values): camSetViewportProperties writes them |
| `0x802E8510` |  | 0x10 | 20 | `s16 vscale[4]; s16 vtrans[4]` | fn_80069FA0 writes them and issues the N64 viewport command, fn_8006A440 reads them |
| `0x802ECA98` |  | 0x20 | 1 | `pad pad00[8]; f32 x; f32 y; f32 z; pad pad14[4]; raw unk18[1]; u8 unk19; u16 unk1A; u16 unk1C; u8 unk1E; u8 unk1F` | objSpawnPlayer fills it and hands it with its size 0x20 to camcontrol_func08_801539F0; camera DLL 0x50 reads the rest in dll_04F_normalStart |
| `0x802ED010` |  | 0x1C | 1 | `s16 objectId; u8 lengthWords; u8 unk03; u8 flags; u8 unk05; u8 unk06; u8 unk07; f32 x; f32 y; f32 z; u32 placementId; u8 unk18; u8 unk19; pad pad1A[2]` | objects_func28_80085448 fills it and objCreate takes it as a placement record; the common part is read by mapShouldRemove (4 to 7), dll_218_control (3) and dll_11C_control (0x14) |
| `0x802F93DC` |  | 0x8 | 3 | `u32 unk00; s16 unk04; pad pad06[2]` | dll_014_getObjectText, dll_014_setObjectText |
| `0x803031E8` |  | 0xC | 8 | `ptr unk00; ptr unk04; u8 unk08; u8 unk09; u8 unk0A; raw unk0B[1]` | dll_03A_gameselectOpenCopyTo, dll_03A_gameselectSetTexts, dll_03A_gameselectDraw, dll_03A_gameselectOpenSlots |
| `0x803040F4` |  | 0x10 | 9 | `ptr items; ptr extra; u8 unk08; u8 unk09; u8 unk0A; raw unk0B[1]; u8 unk0C; u8 unk0D; pad pad0E[2]` | n_options_setTexts, n_options_openCheats, n_options_cheatsChanged |
| `0x8030455C` |  | 0x3C | 7 | `char name[60]` | commandmenu file; fn_800738A4 (lbz) |
| `0x80304C04` |  | 0x8 | 4 | `ptr unk00; u8 unk04; pad pad05[1]; s16 unk06` | commandmenu_func1C_8016EDFC, commandmenu_func1B_8016EC74 |
| `0x80304C24` |  | 0xC | 53 | `s16 unk00; s16 unk02; s16 unk04; s16 unk06; s16 unk08; u8 unk0A; u8 unk0B` | commandmenu_func26_80170DB8, commandmenu_func28_80171300, commandmenu_func3A_80172AD8, commandmenu_func29_80171424 |
| `0x80304EA0` |  | 0xC | 5 | `s16 unk00; s16 unk02; s16 unk04; s16 unk06; s16 unk08; u8 unk0A; u8 unk0B` | commandmenu_func26_80170DB8, commandmenu_func28_80171300, commandmenu_func3A_80172AD8, commandmenu_func29_80171424 |
| `0x80304EDC` |  | 0xC | 7 | `s16 unk00; s16 unk02; s16 unk04; s16 unk06; s16 unk08; u8 unk0A; u8 unk0B` | commandmenu_func26_80170DB8, commandmenu_func28_80171300, commandmenu_func3A_80172AD8, commandmenu_func29_80171424 |
| `0x80304F30` |  | 0x10 | 4 | `ptr items; s16 unk04; pad pad06[2]; u32 unk08; u32 unk0C` | commandmenu_func06_8016D2F0, commandmenu_func0E_8016DE18, commandmenu_func15_8016E230 |
| `0x80305030` |  | 0x8 | 7 | `u8 unk00; pad pad01[3]; ptr unk04` | commandmenu_func2F_80171670 |
| `0x80305374` |  | 0x8 | 6 | `u32 unk00; s16 unk04; u8 unk06; pad pad07[1]` | picmenu_func12_80174C58, picmenu_draw, picmenu_init, picmenu_growBounds |
| `0x80305510` |  | 0xC | 7 | `u32 unk00; u32 unk04; s16 unk08; s16 unk0A` | fn_8009ED78, dll_043_init, dll_043_release |
| `0x80305870` |  | 0x14 | 22 | `s16 unk00; s16 unk02; s16 unk04; s16 unk06; s16 unk08; s16 unk0A; u16 unk0C; u8 unk0E; u8 unk0F; u16 unk10; u8 unk12; pad pad13[1]` | dll_036_func04_80177C24 |
| `0x80305A28` |  | 0x14 | 6 | `s16 unk00; s16 unk02; s16 unk04; s16 unk06; s16 unk08; s16 unk0A; u16 unk0C; u8 unk0E; u8 unk0F; u16 unk10; u8 unk12; pad pad13[1]` | dll_036_func04_80177C24 |
| `0x80305AA0` |  | 0x14 | 118 | `s16 unk00; s16 unk02; s16 unk04; s16 unk06; s16 unk08; s16 unk0A; u16 unk0C; u8 unk0E; u8 unk0F; u16 unk10; u8 unk12; pad pad13[1]` | dll_036_func04_80177C24 |
| `0x803063D8` |  | 0x8 | 2 | `ptr unk00; raw unk04[2]; u8 unk06; u8 unk07` | dll_036_func04_80177C24 |
| `0x80306438` |  | 0x98 | 10 | `u16 start0; u16 fadeInEnd0; u16 fadeOutStart0; u16 end0; s8 text0; s8 line0; s8 colour0; u8 alpha0; f32 scale0; u16 start1; u16 fadeInEnd1; u16 fadeOutStart1; u16 end1; s8 text1; s8 line1; s8 colour1; u8 alpha1; f32 scale1; u16 start2; u16 fadeInEnd2; u16 fadeOutStart2; u16 end2; s8 text2; s8 line2; s8 colour2; u8 alpha2; f32 scale2; u16 start3; u16 fadeInEnd3; u16 fadeOutStart3; u16 end3; s8 text3; s8 line3; s8 colour3; u8 alpha3; f32 scale3; u16 start4; u16 fadeInEnd4; u16 fadeOutStart4; u16 end4; s8 text4; s8 line4; s8 colour4; u8 alpha4; f32 scale4; u16 start5; u16 fadeInEnd5; u16 fadeOutStart5; u16 end5; s8 text5; s8 line5; s8 colour5; u8 alpha5; f32 scale5; u16 start6; u16 fadeInEnd6; u16 fadeOutStart6; u16 end6; s8 text6; s8 line6; s8 colour6; u8 alpha6; f32 scale6; u16 start7; u16 fadeInEnd7; u16 fadeOutStart7; u16 end7; s8 text7; s8 line7; s8 colour7; u8 alpha7; f32 scale7; u16 start8; u16 fadeInEnd8; u16 fadeOutStart8; u16 end8; s8 text8; s8 line8; s8 colour8; u8 alpha8; f32 scale8; u16 end; u16 duration; u8 count; pad pad95[3]` | dll_049_func02_801787C0, dll_049_creditsDraw (index below count) |
| `0x80306F20` |  | 0x8 | 4 | `u32 mask; u8 r; u8 g; u8 b; pad pad07[1]` | fn_8017B10C |
| `0x8030E710` |  | 0x40 | 6 | `s16 unk00; s16 unk02; s16 unk04; pad pad06[2]; u32 unk08; u8 unk0C; u8 unk0D; pad pad0E[2]; f32 unk10; f32 unk14; f32 unk18; f32 unk1C; f32 unk20; f32 unk24; f32 unk28; f32 unk2C; u16 unk30; raw unk32[2]; u8 unk34; pad pad35[3]; u32 unk38; u32 unk3C` | Probable: fox_func7B_801A4344, fox_func87_801A5620, fox_func00_80191E5C, player_free |
| `0x8030FD68` |  | 0x10 | 33 | `u8 anim; pad pad01[3]; f32 speed; u32 mask; pad pad0C[4]` | sharpClaw_func01_801B63CC, sharpClaw_func04_801B69E4 |
| `0x8030FFA0` |  | 0x10 | 8 | `u8 unk00; pad pad01[3]; f32 unk04; raw unk08[4]; u8 unk0C; u8 unk0D; pad pad0E[2]` | fn_801B6BB4 |
| `0x80310078` |  | 0x10 | 11 | `u8 unk00; pad pad01[3]; f32 unk04; raw unk08[4]; u8 unk0C; raw unk0D[1]; pad pad0E[2]` | mutatedeba_func02_801B85D4, mutatedeba_func01_801B8530 |
| `0x80311F0C` |  | 0xA | 12 | `u16 time; u8 cost; u8 slots; u16 result; s16 gameBit; s16 objectId` | dll_035_func02_8012E700, dll_035_func05_8012EB04, dll_035_func06_8012EC1C, dll_035_func07_8012ED14, dll_035_func0A_8012EEFC, foodbag_eat |
| `0x80312048` |  | 0xA | 12 | `u16 time; u8 cost; u8 slots; u16 result; s16 gameBit; s16 objectId` | dll_035_func02_8012E700, dll_035_func05_8012EB04, dll_035_func06_8012EC1C, dll_035_func07_8012ED14, dll_035_func0A_8012EEFC |
| `0x80313298` |  | 0x24 | 1 | `raw unk00[24]; s8 unk18; u8 unk19; s16 sound; s16 unk1C; s16 unk1E; ptr table` | screenoverlay_setup |
| `0x8031472C` |  | 0x8 | 3 | `s16 id; pad pad02[1]; s8 unk03; raw unk04[4]` | dll_15A_countGuards; id -1 ends the list |
| `0x803153A0` |  | 0x10 | 12 | `u32 unk00; u32 unk04; u32 unk08; u8 unk0C; pad pad0D[3]` | CFexploder_func0A_8020DF00 |
| `0x803159B4` |  | 0x8 | 3 | `u32 unk00; s16 unk04; u8 unk06; pad pad07[1]` | dll_17B_func0D_80212B78 |
| `0x803159CC` |  | 0x14 | 5 | `u32 placementId; f32 distance; u32 mapId; s16 gameBit0C; u8 group; u8 loaded; s16 enableGameBit; u8 unk12; pad pad13[1]` | Dinosaur Planet (N64, same engine, same values): CFLevelControl_updateGroupsByDistance and CFLevelControl_savePositions (5 records); no code of this build refers to it |
| `0x80315A30` |  | 0xC | 6 | `u8 unk00; u8 unk01; u8 unk02; pad pad03[1]; ptr unk04; u32 unk08` | dll_17B_func0A_80212744, dll_17B_func0B_80212974 |
| `0x80318D78` |  | 0x8 | 24 | `f32 unk00; u16 unk04; pad pad06[2]` | DIMboss_fight |
| `0x8031A8C0` |  | 0xC | 5 | `s16 unk00; pad pad02[2]; f32 unk04; u8 unk08; pad pad09[3]` | SHrocketmushroom_control |
| `0x8031CCF8` |  | 0x6 | 2 | `s16 unk00; s16 unk02; raw unk04[2]` | Probable: CRsnowbike_control |
| `0x80320C74` |  | 0x8 | 2 | `s16 unk00; pad pad02[2]; ptr unk04` | DBrockfall_setup |
| `0x80320C84` |  | 0x8 | 2 | `s16 unk00; pad pad02[2]; ptr unk04` | DBrockfall_setup |
| `0x80320C94` |  | 0x8 | 2 | `s16 unk00; pad pad02[2]; ptr unk04` | DBrockfall_setup |
| `0x80320CA4` |  | 0x8 | 2 | `s16 unk00; pad pad02[2]; ptr unk04` | DBrockfall_setup |
| `0x80320CB4` |  | 0x8 | 2 | `s16 unk00; pad pad02[2]; ptr unk04` | DBrockfall_setup |
| `0x80320CC4` |  | 0x8 | 2 | `s16 unk00; pad pad02[2]; ptr unk04` | DBrockfall_setup |
| `0x80320D98` |  | 0x8 | 2 | `u32 unk00; f32 unk04` | DBpointmum_stepLieDown |
| `0x80320E0C` |  | 0x10 | 13 | `u32 unk00; s16 unk04; s16 unk06; s16 unk08; pad pad0A[2]; u32 unk0C` | DBpointmum_setup, DBpointmum_seqCallback, DBpointmum_updateSteps |
| `0x80321518` |  | 0x24 | 3 | `u32 unk00; u32 unk04; u8 unk08; pad pad09[3]; u32 unk0C; u32 unk10; ptr triangles; u32 numTriangles; ptr vertices; u32 numVertices` | dll_274_setup, dll_274_drawMap, dll_274_free |
| `0x80321BE0` |  | 0x1C | 2 | `f32 unk00; f32 unk04; f32 unk08; raw unk0C[8]; u32 unk14; u8 unk18; pad pad19[3]` | DBwaterflow_control |
| `0x80321D20` |  | 0x18 | 2 | `f32 unk00; f32 unk04; f32 unk08; raw unk0C[8]; u32 unk14` | dll_27D_control |
| `0x8032236C` |  | 0x8 | 6 | `ptr steps; s16 count; pad pad06[2]` | DBstealerworm_setup, DBstealerworm_func32_802A4F60 |
| `0x8032239C` |  | 0xF | 16 | `char name[15]` | Probable: names of the state functions of this file, 15 characters each; no code was found that reads them |
| `0x80322558` |  | 0x18 | 3 | `u32 group[3]; f32 distance[3]` | DBstealerworm_func13_802A2250, DBstealerworm_func14_802A24D8; callers pass the address of each half and the count 3 |
| `0x80324278` |  | 0x10 | 7 | `u32 unk00; u32 unk04; f32 range; u32 sound` | Probable: DRhalolight_setup (index), DRhalolight_control, DRhalolight_draw |

## The DLL table

`gDllTable` starts at `0x802E8B60` and has 764 entries. The loader `fn_80070C58` indexes it from that address with the number minus 1. Its caller passes one of these numbers:

| Number | Entry |
|---|---|
| 0x8000 and up | number - 0x8000 + word 3 of `DLLS.tab` - 1 |
| 0x2000 to 0x7FFF | number - 0x2000 + word 1 of `DLLS.tab` |
| 0x1000 to 0x1FFF | number - 0x1000 + word 0 of `DLLS.tab` |
| below 0x1000 | number - 1 |

The words are 91, 174, 0 and 198. Each entry points to a descriptor: the number of exports at 0x0C (u16), init at 0x10, release at 0x14 and the exports from 0x1C on. The loader keeps the open DLLs in `gDllHandles` (16 bytes each: number, use count, pointer to the exports). The 0x...Interface variables in `.sbss` hold what the loader returned for one DLL each.

## Other data with a clear use

| Address | Name | What it is |
|---|---|---|
| `0x802E5840` | `sQuarterSine` | 513 floats, sin(i * pi / 1024). Read by hand-written code near `0x80066300`. |
| `0x802E6044` | `sJointWork` | Work buffer of the hand-written joint code, 0x40 bytes a joint. |
| `0x802E2B60` | `sDspAudioMicrocode` | Program of the audio DSP, set by `fn_800590B4`. |
| `0x802D2018` | `sDspBootMicrocode` | Small DSP program that `__OSInitAudioSystem` copies. |
| `0x802DF9C0` | `sCardUnlockMicrocode` | DSP program that `__CARDUnlock` starts. |

The enemy tables near `0x803101B0` come in pairs. Assert texts of the build name them: `hittab` is an array of int and `damagetab` an array of s8, both with `BADDIE_HITTAB_SIZE` entries.

## No reader found

25 places of 996 bytes, and 587 bytes in single fields of the tables above. For each one the check was: no word of the executable points into it, and no
function reaches it with a constant address, a pool base plus an offset, or an index. Fields: the pointer was followed through every function that gets the table, and none loads that offset.
`symbols/GSAJ01_E3_DBG/unread.tsv` has the evidence for each row.

Two copies that are never read have a known type: `0x802CF788` (24 bytes, modgfx_func08) and `0x802D0BC0` (16 bytes, DBpointmum_setup) are copied to the stack.

| Address | Bytes | What it looks like |
|---|---|---|
| `0x802EE070` | 40 | floats 128.0, 255.0 and 255.0 among zeros |
| `0x802F5820` | 40 | 8 index triples (bytes), then 5 colour triples and one zero byte |
| `0x80301F08` | 24 | 12 halfwords 0xF9 to 0x109 |
| `0x80304070` | 12 | three zero words between two menu item arrays |
| `0x80308718` | 52 | zero bytes between two debug menus |
| `0x803095D8` | 24 | second half of an object editor default, almost empty |
| `0x803099DC` | 92 | second half of an object editor default, almost empty |
| `0x80309E74` | 36 | second half of an object editor default, almost empty |
| `0x8030A4DC` | 80 | second half of an object editor default, almost empty |
| `0x8030A57C` | 80 | second half of an object editor default, almost empty |
| `0x8030A61C` | 80 | second half of an object editor default, almost empty |
| `0x8030A6BC` | 80 | second half of an object editor default, almost empty |
| `0x8030A75C` | 80 | second half of an object editor default, almost empty |
| `0x8030A8EC` | 32 | second half of an object editor default, almost empty |
| `0x8030AC54` | 28 | second half of an object editor default, almost empty |
| `0x8030BCF8` | 24 | second half of an object editor default, almost empty |
| `0x8030E440` | 60 | 15 floats 1.0, 3.0 and -1.0 |
| `0x80310E58` | 12 | zero bytes at the start of a pool |
| `0x80312650` | 24 | zero bytes at the start of a pool |
| `0x803126B0` | 24 | zero bytes at the start of a pool |
| `0x80315B78` | 16 | 4 placement ids, the same as in the table 0x803159CC |
| `0x803225A0` | 24 | zero bytes, the size of a fourth record of the table 0x80322558 |
| `0x80323258` | 24 | zero bytes at the start of a pool |
| `0x803973C0` | 4 | word 5 |
| `0x803973C4` | 4 | word 4 |

### Fields that no function loads

| Table | Field | Bytes in all | Values |
|---|---|---|---|
| `0x802ECA98` | +0x18 of every 0x20 | 1 | byte 0xFF |
| `0x803031E8` | +0xB of every 0xC | 8 | byte 2 |
| `0x803040F4` | +0xB of every 0x10 | 9 | bytes 3 to 5 |
| `0x803063D8` | +0x4 of every 0x8 | 4 | halfwords 0x5A1 and 0x5A3 |
| `0x8030DDC0` | +0x0 of every 0xC | 48 | two RGBA colours in front of each of the six names ENV DRAW, OBJHITS, TRACK DRAW, METER TIME, ANIM, UNUSED |
| `0x8030E710` | +0x32 of every 0x40 | 12 | halfword 1 |
| `0x8030FFA0` | +0x8 of every 0x10 | 32 | words 0 or 1 |
| `0x80310078` | +0x8 of every 0x10 | 44 | words 0 to 4 |
| `0x80310078` | +0xD of every 0x10 | 11 | bytes 0 to 9 |
| `0x80313298` | +0x0 of every 0x24 | 24 | three pairs of words (0, 32), (1, 32), (3, 32) |
| `0x8031472C` | +0x4 of every 0x8 | 12 | floats 1.0, 1.0 and 0.0 |
| `0x8031A298` | +0x6 of every 0x14 | 56 | halfwords 0x30 or -1 |
| `0x8031A298` | +0x10 of every 0x14 | 112 | floats 0.005 or 0.0 |
| `0x8031AAC0` | +0x6 of every 0x14 | 100 | halfword -1 |
| `0x8031CCF8` | +0x4 of every 0x6 | 4 | halfwords 0x49C and 0x77F |
| `0x8031D190` | +0x6 of every 0x14 | 56 | halfwords 0 or -1 |
| `0x8031D518` | +0x6 of every 0x14 | 22 | halfword -1 |
| `0x80321BE0` | +0xC of every 0x1C | 16 | a halfword, a zero halfword and a float (-12.0 or -0.125) |
| `0x80321D20` | +0xC of every 0x18 | 16 | two floats (1.0, then 1.0 or -12.0) |

### Typed, but not used

No code refers to these either, but their layout is the one of tables beside them that are read. All are **Probable**.

- The box, the ten extra triangles and the square in the triangle and vertex lists above.
- Four object editor defaults that are missing from `sEditorObjectTable`: `0x8030980C`, `0x80309844`, `0x80309880` and `0x80309D18`. Their length byte (words) gives exactly their size, as in the defaults around them.
- `0x8031CF94`: 6 floats, two more triples before the five that DRcloudrunner_stateFly reads.
