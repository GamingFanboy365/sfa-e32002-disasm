# Code map of the shipped executable

What is where in `sys/main.dol` (`GSAJ01_E3`). Names are in `config/GSAJ01_E3/symbols.txt`, file ranges in
`config/GSAJ01_E3/splits.txt`, and one line about each described function in `symbols/GSAJ01_E3/functions.tsv`.
The DLL modules have their own page: [data/dlls.md](data/dlls.md).

Confidence words: **Proven** (shown by data or code), **Probable** (fits, not certain), **Unknown**.

## Areas of .text

| Range | Content |
|---|---|
| `0x80003100`-`0x8000554C` | `.init`: program start, `memset` and `memcpy`, the exception vectors of the debugger stub |
| `0x800066C0`-`0x8007EBA4` | Engine: sound, cameras, curves, text, file loading, memory, models, objects, tracks, shaders |
| `0x8007EBA4`-`0x800E8EC8` | Subsystem DLLs: sequences, clouds, particles, walk groups, game state |
| `0x800E8EC8`-`0x800FECC4` | Effect DLLs, ids 0x5B to 0xC6 |
| `0x800FECD0`-`0x8010EC00` | Camera DLLs |
| `0x80110E08`-`0x80131E3C` | Front end DLLs: title, menus, saves |
| `0x80113CD8`-`0x80116604` | Movie player (THP), between the front end DLLs |
| `0x80131E40`-`0x8023E950` | Debug text and crash screen, then the object DLLs from id 0xC7 on |
| `0x8023E980`-`0x80269944` | Console library (Dolphin SDK): OS, DVD, VI, PAD, AI, AR, DSP, SI, EXI, GX, CARD, THP |
| `0x8026994C`-`0x80282EB0` | MusyX sound library |
| `0x80282EB0`-`0x8028AF78` | Debugger link, C runtime helpers and the debugger stub (MetroTRK) |
| `0x8028AF78`-`0x80292A1C` | C library and maths |
| `0x80292A1C`-`0x802B1160` | Player code, one file |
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

5. **Turned order against the debug build.** Inside a game file the order is turned round, but the files follow each other in the
   same order. So where a run of debug counterparts stops counting down and jumps up, a new file starts. This gave most of the
   limits between the engine files that have no constants.
6. **Every data section follows the file order.** `.rodata`, `.data`, `.bss`, `.sdata`, `.sbss` and `.sdata2` were checked in both
   executables: the private data of the files never goes back. The same constant at two addresses means two files.
7. **A DLL file ends with its `initialise` function.** Of 684 DLL files, none has a function of its own after the last function
   of its table, and 261 have functions before the first one. Code between two DLLs therefore belongs to the second one, except
   where only the first one's `initialise` uses it (four callback tables and two debug print stubs).

The enemy DLL 0xCC is one DLL made of many files. Its `init` function picks a kind of enemy by the object id, and each kind has
its own constants and ends with its own set-up function. The files in `dlls/0CC/` are named after the objects.

The start-up and shutdown code for C++ exceptions, `runtime/global_destructor_chain.c` and `runtime/__init_cpp_exceptions.cpp`, matches
only when the second file gets both words of `.dtors`: the linker makes the reference to the first one itself. The text "Metrowerks Target
Resident Kernel for PowerPC" at `0x80003514` shows as code, because the tool allows no data object between functions of a code section.

`OSSync.c` needs `comment:0` in `splits.txt`. Without it the linker hangs on this file, which has a public label inside a function.

## File names

| Files | Name is |
|---|---|
| `main.c` `models_dolphin.c` `objects.c` `objanim.c` `objhits.c` `expr.c` `lightmap.c` `track.c` `newshadows.c` `intersect.c` `fox.c` | Original, from the debug build, by matching code. `objanim.c` is also printed by the shipped game |
| `sparsearray.c` `front.c` `light.c` `objlib.c` `objprint_dolphin.c` `shader.c` `maketex.c` `audio.c` `rcp_dolphin.c` `pi_dolphin.c` `mm_dolphin.c` `SKNControl.c` `tex_dolphin.c` `timer.c` | Original, but **Probable** here: the place in the order fits and the code does the same work, but few functions match |
| `synth.c` | Original, from the debug build |
| Other files in `musyx/`, all in `metrotrk/`, `msl/` and `runtime/` | File names of the known libraries, **Probable**: no string in the shipped build confirms them. The limits follow the order of the functions and the private data |
| `thp/THPPlayer.c` `THPAudioDecode.c` `THPVideoDecode.c` `THPRead.c` `THPDraw.c` | Names of the console library's movie player example, **Probable** |
| `dlls/0CC/`: `template.c` `sharpClaw.c` `robotPatrol.c` `mikadalon.c` `mutatedeba.c` | Original, from the debug build |
| `dlls/0CC/`: the other files | **Ours**, after the object |
| All other files in `main/`, for example `camera.c` `voxmaps.c` `gametext.c` `maths.c` `tevmodes.c` `route.c` `savecard.c` `crashscreen.c` | **Ours**. The limits of `loopsfx.c`, `tasktext.c` and `fastmath.c` are **Probable** |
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
- Names with "counterpart of ... in Dinosaur Planet" as evidence come from a comparison, see the next section.
- `<owner>_func<nn>` is slot nn of a DLL, in **hexadecimal**. `<owner>_func00_<address>` is a function inside that
  file whose job is not known: only its owner is.
- The debug build calls slot 1 of an object `setup` in some places. Here it is `init`, the word in the shipped messages.

## Comparison with Dinosaur Planet

The Nintendo 64 prototype *Dinosaur Planet* has the same engine and the same DLL system. Its functions have names in our
[Dinosaur Planet disassembly](https://github.com/GamingFanboy365/dplanet-disasm), so 1,741 functions here got a name from the comparison.

- **The slot tables are nearly the same.** Slot *n* here is export *n* - 1 there, and in nearly every DLL found in both the
  tables have the same length and order. Exceptions: DLL 0 has one slot more from slot 0x16 on, DLL 1 has a new slot 0x13, and
  DLLs 0x12B, 0x139, `DRpushcart` and `DRhightop` were changed.
- **How functions were matched.** By slot first. The others by what they do, never by their bytes: calls to functions that were already
  matched, constants, strings, offsets, size. Only pairs that are the best for both sides, with a clear distance to the second best,
  were taken. Then the gaps between two matched functions were filled in order.
- **Tests.** 48 matches picked at random among functions of more than 6 instructions were read on both sides, and none was wrong. Of 24
  picked from the 223 weakest, one was not good enough. Five more wrong ones turned up in a check of suspicious pairs. All six
  were taken out or corrected. State numbers, which the matching did not use, are equal in 140 of 141 cases outside the player; the
  exception is a longer table. The player's table was renumbered, but the 17 compared states keep their order. Functions stand in turned order, as
  against the debug build: 3,921 neighbouring pairs fit and 20 do not. This last test is weak, because the matching also used the order.
- **What it means.** A name says that the function does the same work here. The details can differ. "Probable name" marks the weaker
  ones, and a name without a description means that the details are not checked.
- **Removed work.** 45 slots do real work in Dinosaur Planet and here nothing, or only return a fixed value, for example most of DLL 4 (music sequences) and slots of
  DLL 9 and `projgfx`. The other code can still call them. Their names end with `Stub`. Slots that are empty in both are called `<owner>_emptySlot<nn>`.

## State functions

Many objects are state machines run by `fsaTick` (`0x800D841C`). It takes two tables of functions: one for the movement (state
number at offset 0x274 of the object's state) and one for the AI (offset 0x270). A state function returns 0 to stay, *n* + 1 to go
to state *n* and run it at once, or -*n* to go to state *n* in the next step. **Proven** from the code. The tables of 20 files were
read this way: 299 functions, 70 of them the player's movement states (table `0x803C4B88`, filled by `playerInitStateTable`).
`functions.tsv` gives the number of each.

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
wasted after the logos. `bootLogoInit` (`0x801129DC`) prepares the
textures there, and `bootLogoDraw` (`0x80112848`) fades them in and out, Nintendo first.

## Still open

- For 2,050 functions only the owner is known: parts of the engine and the player, and inner functions of DLLs that Dinosaur Planet does
  not have or where the code was rewritten.
- The names in the libraries come from the order, the calls and the work of the functions. Pairs of equal functions could be swapped.
- About half of `.data` has no type. The largest pieces are the 0xFF filler above, `0x80312A30`, `0x80320440` and `0x802B8BB0`.
- Some removed DLLs left a stub that `dllLoad` would misread. Whether a map can still ask for one is **Unknown**.
