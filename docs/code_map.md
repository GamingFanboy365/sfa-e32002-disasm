# Code map of the shipped executable

What is where in `sys/main.dol` (`GSAJ01_E3`). Names are in `config/GSAJ01_E3/symbols.txt`, file ranges in
`config/GSAJ01_E3/splits.txt`, and one line about each described function in `symbols/GSAJ01_E3/functions.tsv`.
The DLL modules have their own page: [data/dlls.md](data/dlls.md).

Confidence words: **Proven** (shown by data or code), **Probable** (fits, not certain), **Unknown**.

## Areas of .text

| Range | Content |
|---|---|
| `0x800066C0`-`0x8007ED94` | Engine: sound, cameras, curves, text, file loading, memory, models, objects, tracks, shaders |
| `0x8007ED94`-`0x800E8EC8` | Subsystem DLLs: sequences, clouds, particles, walk groups, game state |
| `0x800E8EC8`-`0x800FECC4` | Effect DLLs, ids 0x5B to 0xC6 |
| `0x800FECD0`-`0x8010EC00` | Camera DLLs |
| `0x80110E08`-`0x80131E3C` | Front end DLLs: title, menus, saves |
| `0x80132CA8`-`0x8023E950` | Debug text, then the object DLLs from id 0xC7 on |
| `0x8023E980`-`0x80269944` | Console library (Dolphin SDK): OS, DVD, VI, PAD, AI, AR, DSP, SI, EXI, GX, CARD, THP |
| `0x8026994C`-`0x80282EB0` | MusyX sound library. The end is **Probable** |
| `0x80282EB0`-`0x8028AEBC` | C runtime helpers and the debugger stub (MetroTRK). The end is **Probable** |
| `0x8028AEBC`-`0x80292A1C` | C library and maths |
| `0x80292A1C`-`0x802B0DE0` | Player code, one file |
| `0x802B1160`-`0x802B2F58` | DLL 0x1E1, `SC_lightfoot`. It is linked after the player |

## How the file limits were found

1. **Constant pools.** The compiler writes one pool of floating point constants per source file into `.sdata2`, and the linker
   keeps the pools in the order of the files. Two functions that share a constant, and all code between them, are therefore
   one file. The test could have failed: if a pool were shared by two files, the pool addresses would not rise with the code
   addresses. They do rise. The only exceptions are two shared variables above `0x803D1E00`, which are not in a pool, and two
   ranges in `lightmap.c` that overlap and are therefore one file.
2. **Order of functions.** In the shipped build, the functions of a game file stand in reverse order compared with the debug
   build. For 349 matched DLLs with a difference between the two readings, the reversed order fits better in 347. The engine files show
   the same. The libraries keep their order.
3. **Debug build.** `files/default.dol` still names its source files (see [source_files.md](source_files.md)). Each debug engine
   file was compared, function by function, with the whole shipped engine. For the files called original below, almost all matches fell
   inside one constant pool range, and the ranges came out in the same order as the files.
4. **Library functions.** The SDK functions were first named from registers, texts, order and calls. The debug build, named
   separately, gives the same names in the same places for 200 functions; the 27 differences are pairs of equal static functions
   or a neighbour. The analyser's own signatures then recognised the DVD variables and the C library's `__files` table.

Code that nothing ties to a file stays in the automatic units. So does the SDK stopwatch code: a split at
`0x80243DFC` makes the linker hang.

## File names

| Files | Name is |
|---|---|
| `main.c` `models_dolphin.c` `objects.c` `objanim.c` `objhits.c` `expr.c` `lightmap.c` `track.c` `newshadows.c` `intersect.c` `fox.c` | Original, from the debug build, by matching code. `objanim.c` is also printed by the shipped game |
| `sparsearray.c` `front.c` `light.c` `objlib.c` `objprint_dolphin.c` `shader.c` `maketex.c` | Original, but **Probable** here: the place in the order fits and the code does the same work, but few functions match |
| `synth.c` | Original, from the debug build |
| `sound.c` `camera.c` `curve.c` `voxmaps.c` `pad.c` `gametext.c` `maths.c` `video.c` `tevmodes.c` | **Ours** |
| `PPCArch.c` `OSContext.c` `OSFont.c` `OSTime.c` `__ppc_eabi_init.c` `db.c` `fstload.c` `Padclamp.c` | **Ours**: no string confirms them |
| Other files in `dolphin/` | Original, from asserts in the debug build |
| `dlls/<id>/...` | See the last column of [data/dlls.md](data/dlls.md). Without an entry there, the name is ours |

The directories `main/`, `dolphin/`, `musyx/` and `dlls/` are ours.

`track.c` may also hold the text of `track_dolphin.c`, because the two are one object in the debug build. Messages with the
name `objHitReact.c` come from inside the range of `objhits.c`, so that file was probably included too.

## Function names

- Original names come from messages in the shipped code, or from a matching function in the debug build. The `evidence` column
  of `functions.tsv` says which, and gives the debug address.
- All other names are ours and describe what the code does. "Probable name" in the description marks a guess.
- `<owner>_func<nn>` is slot nn of a DLL, in **hexadecimal**. `<owner>_func00_<address>` is a function inside that DLL's file
  that is in no slot.
- The debug build calls slot 1 of an object `setup` in some places. Here it is `init`, the word in the shipped messages.

## How a frame runs

`gameInit` (`0x80022718`) starts the console libraries and memory and loads the DLLs that stay loaded; their handles go to globals
such as `gCurvesInterface`. `main` then calls `gameMainLoop` (`0x80022600`) again and again. For the objects, that leads to
`objUpdateAll` (`0x80030248`): it updates all objects, tests hits, and gives every object a second, late update.

Objects come from `objSetupObjectActual` (`0x8002F1AC`). It reads the definition, loads the DLL with `dllLoad`, and asks that DLL
for load flags and for the size of its private state.

## Files and maps

| Address | Name | Content |
|---|---|---|
| `0x802BBABC` | `gFileNames` | Pointers to the names of the game's data files, by file number |
| `0x802BBDF0` | `gMapFolderNames` | 73 pointers to folder names, `animtest` to `linki` |
| `0x802BBF14` | `gMapToFolder` | Folder number for map 0 to 74. Higher map numbers give folder 5 |
| `0x802BC040` | `gMapFolderParent` | For each folder, a second folder whose files are used too, or -1 |
| `0x802B79C0` | `gDllTable` | 782 DLL descriptors |
| `0x803CD498` | `sScarabValues` | Bytes 1, 5, 10, 50: what a scarab is worth |

`playerAddScarabs` (`0x80293D24`) limits the player's scarabs to 10. Game bits 0x919, 0x91A and 0x91B raise that to 50, 100 and 200.

## The boot logos are inside the program

`gBootLogos` (`0x802BC6A0`) starts two textures with normal texture headers:

| Offset | Size | Format | Picture |
|---|---|---|---|
| 0x00000 | 376 x 104 | 3 (IA8) | Nintendo logo |
| 0x131E0 | 128 x 160 | 5 (RGB5A3) | Rareware logo |

They end at 0x1D240. The rest of the 0x40000 bytes is 0xFF. `videoInit` (`0x8004B120`) copies the whole block to the top of memory,
then hands the block itself to `GXInit` as the graphics command buffer. The program so wins back 256 KB that would be
wasted after the logos. **Unknown**: which code draws them.

## Still open

- About 2,000 functions have only an address: the engine between the named ones, most of MusyX, the debugger stub and parts of the C library.
- Between some DLLs there is code that no constant and no call ties to one side. It has no file yet.
- About half of `.data` has no type. The largest pieces are the 0xFF filler above, `0x80312A30`, `0x80320440` and `0x802B8BB0`.
- Some removed DLLs left a stub that `dllLoad` would misread. Whether a map can still ask for one is **Unknown**.
