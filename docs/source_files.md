# Source files of the debug executable

The debug executable (`files/default.dol`, see [debug_build.md](debug_build.md)) still passes its source file names to assert,
sound and allocation calls. Together with the order of the linker, that is enough to cut nearly all of its code back into source files. The cuts are in
`config/GSAJ01_E3_DBG/splits.txt`; `tools/name_debug.py` makes them from the DOL.

- 1,003 files cover all 2,924,636 bytes of code. 393 have their **original name**; the other 610 are marked *(ours)*.
- An *(ours)* name of a DLL is only its number (`dll_144.c`). An *(ours)* name of an engine file says what its functions do.
  An *(ours)* name of a library file is the one that its functions suggest. No string confirms any of them.
- The directories in `splits.txt` (`dll/<number>/`, `dolphin/`, `musyx/`, `metrotrk/`, `msl/`, `runtime/`) are ours. The executable
  gives `track/`, `game/` and `objects/` in a few messages, but not for every file.
- Spelling is as in the executable (`DRcollpieace.c`, `mutatedeba.c`).

## How the limits of a file were found

| Evidence | What it proves |
|---|---|
| A file name in an assert, sound or allocation call | The function is in that file |
| A shared floating point or text literal | The compiler writes one literal pool per file and the linker keeps the pools in order, so all code between two users of one literal is one file |
| The table of DLLs at `0x802E8B60` | The init, release and export functions of one DLL are in one file |
| A function after the last export of a DLL | It belongs to that DLL. All DLL files start with their first table entry (757 of 759), and of the functions between two DLLs that other evidence ties to one side, 624 belong to the first DLL and 1 to the second (`0x80276EDC`) |
| Turned order in the shipped build | Both builds link the files in the same order, but the shipped one has the functions **inside** a file in reverse. Where the debug address jumps up again, a new file starts |
| Alignment of the data | The variables of a file start at a multiple of 8 (564 of 567 file changes in `.data`), text inside a file only at a multiple of 4 |
| The Nintendo 64 game *Dinosaur Planet* | Its engine has the same functions in the same order. Its linker fills every object file up to 16 bytes, which shows the limits there |

Tests that could have proved the method wrong, and did not:

- No file range contains two different file names (one known case is below).
- Inside every game file the assert line numbers rise from function to function.

Limits:

- `.text` (and the exception tables, where a file has them) is split. Data is not: its limits are less certain.
- `track.c` and `track_dolphin.c` are **one object**. The function at `0x800ACE18` names itself `track.c`, line 6072, and
  those from `0x800B04DC` on name `track_dolphin.c`, from line 222, yet both parts use the same literal pool. One file must include the other; which one
  does is unknown. The range is filed under `track.c`.
- For `audio.c`, `curves.c`, `gameplay.c`, `newshadows.c`, `intersect.c`, `anim.c`, `expgfx.c` and `objects.c` some or all of the
  evidence is a message that starts with the file name, not an assert.
- Messages such as "SEQOBJ.c" and "USEOBJ.c" were not used. The same text is in several DLLs, so it was copied with the code.
- The limits of `libultra.c`, of the MetroTRK files and of the C library files are **Probable**. They rest on the order and the calls
  of the functions, not on a file name.

### Code in no proven file

These 552 bytes lie between two files, and nothing proves which one they belong to. They stand in four small files *(ours)*, so that all code has a place. In the original
each of them may have been a part of one of its neighbours:

| File (ours) | Code | Size | What it is | Why it is open |
|---|---|---|---|---|
| `n64stubs.c` | 0x800C8504-0x800C8510 | 12 | three empty stand-ins, two of them for Nintendo 64 functions | Between `savecard.c` and `timer.c`; no data |
| `debugview.c` | 0x8017C358-0x8017C3A4 | 76 | two small functions for the picture area | Not `dimenuitems.c` by the alignment of its variables; `listcode.c` or a file of its own |
| `diprofframe.c` | 0x8018F2F8-0x8018F42C | 308 | end of frame for the performance meter | Uses only variables of `diprof.c`, which lies elsewhere |
| `debugprintnull.c` | 0x80190F7C-0x80191018 | 156 | debug print function without output | `debugtext.c`, `crashscreen.c` or a file of its own |

Three small pieces have a place that is **Probable**, not proven:

- `mainproc.c` (ours) is one empty function, `mainCountFrame`. In *Dinosaur Planet* it is in the object file of the main loop, before the camera file.
- `texGetCacheUsage` is the last function of `tex_dolphin.c`: it reports the texture cache, and `dyntex.c` only holds picture effects.
- `assert.c` (ours) is one function, `debugAssertPrint`. Its text does not have the alignment of a text inside `gamemonitor.c`, and it lies before the tables of `debugtext.c`,
  while tables come before texts in 109 of 115 files that have both.

## Counterparts in the shipped build

The loader at `0x80070C58` counts from `0x802E8B60`. The code of the first five entries lies apart from the order of the rest: `commandmenu.c`, `camcontrol.c`,
`anim.c` and two without a name. In the shipped executable the entries 0 to 4 are the same five, and 1 to 4 have the same number of functions in both.

The shipped executable has a DLL table too (`0x802B79C0`, 782 entries against 764 here). The last column gives the DLL number there
and the name of the first object in `OBJECTS.bin` that uses it.

| Mark | Meaning | Files |
|---|---|---|
| none | The DLLs are alike in number of exports, private data size, constants and code size, and lie in the same order | 448 |
| (by name) | File name and object name agree; the code has changed too much to match | 34 |
| (by position) | Only the DLLs around it match. **Probable** | 26 |
| no counterpart identified | Neither. The code may be gone, or rewritten | 250 |

The names were not used to match the code, so their agreement checks the match: `DIMlavasmash.c` falls on `DIMLavaSmash`,
`WCfloortile.c` on `WCFloorTile`, `DRshackle.c` on `DR_Shackle`.

For the DLLs without a file name, the last column of their table gives the DLL number and name in the Nintendo 64 game *Dinosaur Planet*
(names from the `dplanet-disasm` project). Both games have their DLLs in nearly the same order; numbers of exports, constants,
strings and calls were compared, and only clear matches are listed. All these pairs are **Probable**.

### Files that may have been cut

These 23 object files have no counterpart by code, and no object in the `OBJECTS.bin` of the disc has a name that is clearly related.
Object names there are cut to 15 characters, which was allowed for: `gasventControl.c`, for example, is not listed because of `CCgasventContro`.
Confidence: **No reference found**. A renamed and rewritten object would look the same, so this is not proof that the feature is gone.

| File | Code | Size | DLL |
|---|---|---|---|
| `balloon_baddie.c` | 0x801B4054-0x801B4E5C | 3,592 | 0x0E3 |
| `core_snowworm.c` | 0x801B87D4-0x801BBB50 | 13,180 | 0x0D5 |
| `MMP_cratercritter.c` | 0x801C687C-0x801C84DC | 7,264 | 0x0E0 |
| `MMP_critterspit.c` | 0x801C84DC-0x801C88D4 | 1,016 | 0x0E1 |
| `waterfallcontrol.c` | 0x801EC194-0x801EC290 | 252 | 0x129 |
| `CFtoggleswitch.c` | 0x8020B3C8-0x8020B72C | 868 | 0x16D |
| `sandwormBoss.c` | 0x8022077C-0x80221B1C | 5,024 | 0x1B8 |
| `DFmole.c` | 0x80239100-0x8023A624 | 5,412 | 0x197 |
| `DFwhirlpool.c` | 0x8023A624-0x8023A89C | 632 | 0x19A |
| `SCcollectables.c` | 0x8025B0CC-0x8025B9A0 | 2,260 | 0x1F9 |
| `SCtumbleweedmeter.c` | 0x8025C77C-0x8025C9D8 | 604 | 0x1FC |
| `DBwaterflow.c` | 0x8029A678-0x8029AE0C | 1,940 | 0x27A |
| `DBlightgo.c` | 0x8029C2E0-0x8029CFB0 | 3,280 | 0x27F |
| `DBshooter.c` | 0x8029D358-0x8029DEC8 | 2,928 | 0x281 |
| `DBKillbot.c` | 0x8029EB4C-0x8029F634 | 2,792 | 0x284 |
| `DBdustgeezer.c` | 0x8029F78C-0x8029FEAC | 1,824 | 0x286 |
| `DRsimplehuman.c` | 0x802B4538-0x802B53E4 | 3,756 | 0x2AF |
| `DRyoutube.c` | 0x802B5A10-0x802B5E34 | 1,060 | 0x2B0 |
| `DRbells.c` | 0x802BA094-0x802BA504 | 1,136 | 0x2B8 |
| `DRicefire.c` | 0x802BADF8-0x802BB668 | 2,160 | 0x2BB |
| `DRprojswitch.c` | 0x802BC4D4-0x802BC854 | 896 | 0x2BF |
| `DRhalolight.c` | 0x802BE814-0x802BECEC | 1,240 | 0x2C7 |
| `DRbarrelplace.c` | 0x802BF1C8-0x802BF4DC | 788 | 0x2CA |

## Engine files

| File | Code | Size | Assert lines |
|---|---|---|---|
| `AmcExi2Comm.c` (ours) | 0x8005AE10-0x8005B46C | 1,628 |  |
| `__init_cpp_exceptions.cpp` (ours) | 0x8005BCA4-0x8005BD20 | 124 |  |
| `fastmath_area.c` (ours) | 0x80063E94-0x80065224 | 5,008 |  |
| `lfxload.c` (ours) | 0x80065224-0x80065354 | 304 |  |
| `animdecode.c` (ours) | 0x80065354-0x8006719C | 7,752 |  |
| `seqtoggle.c` (ours) | 0x8006719C-0x800671CC | 48 |  |
| `actions.c` (ours) | 0x800671CC-0x80067484 | 696 |  |
| `audio.c` | 0x80067484-0x80068DFC | 6,520 |  |
| `mainproc.c` (ours) | 0x80068DFC-0x80068E00 | 4 |  |
| `camera.c` (ours) | 0x80068E00-0x8006B9DC | 11,228 |  |
| `curve.c` (ours) | 0x8006B9DC-0x8006D0E8 | 5,900 |  |
| `voxmaps.c` (ours) | 0x8006D0E8-0x800702AC | 12,740 |  |
| `stack.c` (ours) | 0x800702AC-0x800704F0 | 580 |  |
| `bitstream.c` (ours) | 0x800704F0-0x800705D8 | 232 |  |
| `list.c` (ours) | 0x800705D8-0x800706E8 | 272 |  |
| `sparsearray.c` | 0x800706E8-0x80070B18 | 1,072 | 43-228 |
| `dll.c` (ours) | 0x80070B18-0x80070FD8 | 1,216 |  |
| `fonts.c` (ours) | 0x80070FD8-0x80073928 | 10,576 |  |
| `front.c` | 0x80073928-0x80074278 | 2,384 | 300-355 |
| `pad.c` (ours) | 0x80074278-0x80074ED8 | 3,168 |  |
| `dvdfile.c` (ours) | 0x80074ED8-0x800750AC | 468 |  |
| `light.c` | 0x800750AC-0x800777D8 | 10,028 | 124-1853 |
| `loader.c` (ours) | 0x800777D8-0x80077CA8 | 1,232 |  |
| `main.c` | 0x80077CA8-0x80079E58 | 8,624 | 937-937 |
| `maths.c` (ours) | 0x80079E58-0x8007B0FC | 4,772 |  |
| `vector.c` (ours) | 0x8007B0FC-0x8007B3A4 | 680 |  |
| `mm_dolphin.c` | 0x8007B3A4-0x8007C57C | 4,568 | 322-322 |
| `models_dolphin.c` | 0x8007C57C-0x800816B4 | 20,792 | 164-3643 |
| `SKNControl.c` | 0x800816B4-0x80081DB4 | 1,792 | 135-252 |
| `objects.c` | 0x80081DB4-0x800860E0 | 17,196 | 1202-3487 |
| `objanim.c` | 0x800860E0-0x80088230 | 8,528 | 131-936 |
| `objhits.c` | 0x80088230-0x8009063C | 33,804 | 692-4939 |
| `objtypes.c` (ours) | 0x8009063C-0x80090DA8 | 1,900 |  |
| `objmsg.c` (ours) | 0x80090DA8-0x80091264 | 1,212 |  |
| `objlib.c` | 0x80091264-0x800927D4 | 5,488 | 43-833 |
| `expr.c` | 0x800927D4-0x8009471C | 8,008 | 1025-1072 |
| `objprint.c` | 0x8009471C-0x80096B30 | 9,236 | 599-2014 |
| `objprint_dolphin.c` | 0x80096B30-0x8009942C | 10,492 | 262-1750 |
| `pi_dolphin.c` | 0x8009942C-0x8009E320 | 20,212 | 1084-3549 |
| `rcp_dolphin.c` | 0x8009E320-0x8009FE9C | 7,036 | 1337-1369 |
| `route.c` (ours) | 0x8009FE9C-0x800A0C5C | 3,520 |  |
| `zlib.c` (ours) | 0x800A0C5C-0x800A11D4 | 1,400 |  |
| `shader.c` | 0x800A11D4-0x800A32DC | 8,456 | 260-1543 |
| `lightmap.c` | 0x800A32DC-0x800A46F8 | 5,148 | 157-644 |
| `tex_dolphin.c` | 0x800A46F8-0x800A58D0 | 4,568 | 198-201 |
| `dyntex.c` (ours) | 0x800A58D0-0x800A6770 | 3,744 |  |
| `track.c` with `track_dolphin.c` | 0x800A6770-0x800B2394 | 48,164 | 6072-6072 |
| `newshadows.c` | 0x800B2394-0x800B4BEC | 10,328 |  |
| `pixelblend.c` (ours) | 0x800B4BEC-0x800B4BF0 | 4 |  |
| `intersect.c` | 0x800B4BF0-0x800BD2C4 | 34,516 | 2545-3272 |
| `maketex.c` | 0x800BD2C4-0x800BF0E4 | 7,712 | 521-1117 |
| `footprints.c` (ours) | 0x800BF0E4-0x800BF4AC | 968 |  |
| `screenmode.c` (ours) | 0x800BF4AC-0x800BF5B4 | 264 |  |
| `perspective.c` (ours) | 0x800BF5B4-0x800BF7B8 | 516 |  |
| `ortho.c` (ours) | 0x800BF7B8-0x800BF920 | 360 |  |
| `normalize.c` (ours) | 0x800BF920-0x800BF9AC | 140 |  |
| `mtxutil.c` (ours) | 0x800BF9AC-0x800BFBF0 | 580 |  |
| `libultra.c` (ours) | 0x800BFBF0-0x800BFC98 | 168 |  |
| `tevmodes.c` (ours) | 0x800BFC98-0x800C6B6C | 28,372 |  |
| `savecard.c` (ours) | 0x800C6B6C-0x800C8504 | 6,552 |  |
| `n64stubs.c` (ours) | 0x800C8504-0x800C8510 | 12 |  |
| `timer.c` | 0x800C8510-0x800C8760 | 592 | 38-118 |
| `diprof.c` (ours) | 0x80179B60-0x8017A870 | 3,344 |  |
| `dimenu.c` (ours) | 0x8017A870-0x8017BFFC | 6,028 |  |
| `listcode.c` | 0x8017BFFC-0x8017C358 | 860 | 90-90 |
| `debugview.c` (ours) | 0x8017C358-0x8017C3A4 | 76 |  |
| `dimenuitems.c` (ours) | 0x8017C3A4-0x8017FAC8 | 14,116 |  |
| `objecteditor.c` (ours) | 0x8017FAC8-0x80184B0C | 20,548 |  |
| `mapeditor.c` (ours) | 0x80184B0C-0x80186D74 | 8,808 |  |
| `hiteditor.c` (ours) | 0x80186D74-0x8018A9E0 | 15,468 |  |
| `objseqeditor.c` (ours) | 0x8018A9E0-0x8018BCC4 | 4,836 |  |
| `trackviewer.c` (ours) | 0x8018BCC4-0x8018BE0C | 328 |  |
| `textureviewer.c` (ours) | 0x8018BE0C-0x8018CA68 | 3,164 |  |
| `modelviewer.c` (ours) | 0x8018CA68-0x8018E3F8 | 6,544 |  |
| `memoryviewer.c` (ours) | 0x8018E3F8-0x8018EE44 | 2,636 |  |
| `debugkeys.c` (ours) | 0x8018EE44-0x8018F2F8 | 1,204 |  |
| `diprofframe.c` (ours) | 0x8018F2F8-0x8018F42C | 308 |  |
| `perform_viewer.c` | 0x8018F42C-0x8018F8DC | 1,200 | 135-135 |
| `gamemonitor.c` (ours) | 0x8018F8DC-0x8018FBB8 | 732 |  |
| `assert.c` (ours) | 0x8018FBB8-0x8018FBFC | 68 |  |
| `debugtext.c` (ours) | 0x8018FBFC-0x80190F7C | 4,992 |  |
| `debugprintnull.c` (ours) | 0x80190F7C-0x80191018 | 156 |  |
| `crashscreen.c` (ours) | 0x80191018-0x80191E3C | 3,620 |  |
| `fox.c` | 0x80191E3C-0x801A9128 | 94,956 | 3326-17223 |
| `template.c` | 0x801B61A4-0x801B6294 | 240 | 226-226 |
| `sharpClaw.c` | 0x801B6294-0x801B6B1C | 2,184 | 513-514 |
| `guardClaw.c` (ours) | 0x801B6B1C-0x801B6FA4 | 1,160 |  |
| `robotPatrol.c` | 0x801B6FA4-0x801B7550 | 1,452 | 321-321 |
| `mikadalon.c` | 0x801B7550-0x801B7EF8 | 2,472 | 382-382 |
| `wb.c` (ours) | 0x801B7EF8-0x801B84C4 | 1,484 |  |
| `mutatedeba.c` | 0x801B84C4-0x801B87D4 | 784 | 279-291 |

`fox.c` is the player object. Its asserts reach line 17223, the highest of any file here. `template.c`, `sharpClaw.c`, `guardClaw.c`, `robotPatrol.c`, `mikadalon.c`, `wb.c` and `mutatedeba.c` are enemy types that share DLL 0x0CF, which
chooses one of them when the object is created.

## DLLs with their original file name

| DLL | File | Code | Size | Assert lines | Shipped build |
|---|---|---|---|---|---|
| 0x002 | `anim.c` | 0x800C8760-0x800D17D0 | 36,976 | 702-4045 | 0x002 |
| 0x006 | `newday.c` | 0x800D17D0-0x800D5BB0 | 17,376 | 2225-2234 | no counterpart identified |
| 0x00B | `expgfx.c` | 0x800DB40C-0x800E0870 | 21,604 | 667-667 | 0x00A |
| 0x00C | `modgfx.c` | 0x800E0870-0x800E5F70 | 22,272 | 756-2155 | 0x00B |
| 0x01D | `modelfx.c` | 0x800E9FCC-0x800EAD44 | 3,448 | 523-582 | 0x018 |
| 0x021 | `dim_partfx.c` | 0x800FFED0-0x801022A0 | 9,168 | 334-334 | 0x01C |
| 0x02B | `df_partfx.c` | 0x801154FC-0x80115B60 | 1,636 | 186-203 | 0x026 |
| 0x010 | `objfsa.c` | 0x8011BD20-0x8011DBFC | 7,900 | 937-953 | 0x00F |
| 0x018 | `curves.c` | 0x8012436C-0x8012AB08 | 26,524 |  | 0x014 |
| 0x01B | `gameplay.c` | 0x8012CF08-0x8012E6F8 | 6,128 |  | no counterpart identified |
| 0x033 | `pickup.c` | 0x8012F578-0x8012FB7C | 1,540 | 137-137 | 0x02F |
| 0x065 | `modanimeflash1.c` | 0x8012FB7C-0x8012FF9C | 1,056 | 83-83 | 0x05C |
| 0x086 | `modcloudrunner2.c` | 0x8013B838-0x8013BD50 | 1,304 | 84-84 | 0x07D |
| 0x001 | `camcontrol.c` | 0x801534B8-0x801553C4 | 7,948 | 740-787 | 0x001 |
| 0x050 | `attention.c` | 0x80157AA4-0x80158B68 | 4,292 | 296-296 | 0x046 |
| 0x051 | `firstperson.c` | 0x8015912C-0x8015A6AC | 5,504 | 202-202 | 0x047 |
| 0x01E | `baddieControl.c` | 0x80161DA8-0x80163F04 | 8,540 | 1155-1472 | 0x019 |
| 0x037 | `n_POST.c` | 0x801660E4-0x80166634 | 1,360 |  | no counterpart identified |
| 0x03C | `n_options.c` | 0x80169150-0x8016B948 | 10,232 | 672-695 | no counterpart identified |
| 0x03D | `n_pausemenu.c` | 0x8016B948-0x8016C2B4 | 2,412 | 157-162 | no counterpart identified |
| 0x000 | `commandmenu.c` | 0x8016CDC8-0x80173484 | 26,300 | 1786-4707 | 0x000 (by position) |
| 0x045 | `picmenu.c` | 0x80173A5C-0x80174D74 | 4,888 | 266-314 | no counterpart identified |
| 0x046 | `control.c` | 0x80174D74-0x801758CC | 2,904 | 254-272 | no counterpart identified |
| 0x04C | `swaphollow.c` | 0x80179668-0x80179A48 | 992 | 65-114 | no counterpart identified |
| 0x0D0 | `tricky.c` | 0x801A9128-0x801B110C | 32,740 | 861-4724 | 0x0C7 `Tricky` (by name) |
| 0x0E3 | `balloon_baddie.c` | 0x801B4054-0x801B4E5C | 3,592 | 160-236 | no counterpart identified |
| 0x0E4 | `swarm_baddie.c` | 0x801B4E5C-0x801B5720 | 2,244 | 135-172 | 0x0E2 `SwarmBaddie` |
| 0x0E5 | `wisp_baddie.c` | 0x801B5720-0x801B61A4 | 2,692 | 138-230 | 0x0E3 `WispBaddie` |
| 0x0D5 | `core_snowworm.c` | 0x801B87D4-0x801BBB50 | 13,180 | 356-1398 | no counterpart identified |
| 0x0D9 | `baby_snowworm.c` | 0x801BBB50-0x801BDA94 | 8,004 | 320-1008 | 0x0D1 `Snipluck` |
| 0x0D7 | `chuka.c` | 0x801BDA94-0x801BE43C | 2,472 | 172-294 | no counterpart identified |
| 0x0D8 | `chukachuck.c` | 0x801BE43C-0x801BEA4C | 1,552 | 213-269 | 0x0D0 `IceBall` |
| 0x0D6 | `wall_crawler.c` | 0x801BEA4C-0x801BFA8C | 4,160 | 173-174 | no counterpart identified |
| 0x0DB | `rope_baddie.c` | 0x801BFA8C-0x801C1754 | 7,368 | 537-830 | 0x0D3 `Grimble` |
| 0x0DC | `tumbleweedbush.c` | 0x801C194C-0x801C2174 | 2,088 | 174-174 | 0x0D4 `TumbleWeedBush1` |
| 0x0DD | `tumbleweed.c` | 0x801C2174-0x801C3C98 | 6,948 | 269-851 | 0x0D5 `Tumbleweed1` (by name) |
| 0x0DE | `skeetla.c` | 0x801C3C98-0x801C637C | 9,956 | 256-257 | no counterpart identified |
| 0x0E0 | `MMP_cratercritter.c` | 0x801C687C-0x801C84DC | 7,264 | 307-894 | no counterpart identified |
| 0x0E1 | `MMP_critterspit.c` | 0x801C84DC-0x801C88D4 | 1,016 | 68-197 | no counterpart identified |
| 0x0D2 | `animobj.c` | 0x801C8AC4-0x801C8E88 | 964 | 125-126 | no counterpart identified |
| 0x0E6 | `weapons.c` | 0x801C8FD8-0x801CB100 | 8,488 | 561-811 | 0x0E4 `sword` |
| 0x0E7 | `cannon.c` | 0x801CB100-0x801CB904 | 2,052 | 142-212 | 0x0E5 `Cannon` |
| 0x0E8 | `cannonball.c` | 0x801CB904-0x801CBBC0 | 700 | 71-71 | 0x0E6 `CannonBall` |
| 0x0E9 | `projball.c` | 0x801CBBC0-0x801CC6A4 | 2,788 | 157-159 | 0x0E7 `projball` |
| 0x0ED | `grenade.c` | 0x801CC6A4-0x801CD018 | 2,420 | 162-321 | 0x0EB `grenade` |
| 0x0EA | `flamethrower.c` | 0x801CD018-0x801CDB90 | 2,936 | 179-239 | 0x0E8 `FlameThrowerSpe` (by position) |
| 0x0EB | `tesla.c` | 0x801CDB90-0x801CE9AC | 3,612 | 122-243 | 0x0E9 |
| 0x0EF | `sfxplayer.c` | 0x801D0F88-0x801D13C8 | 1,088 | 78-109 | 0x143 `sfxPlayer` (by name) |
| 0x100 | `crate.c` | 0x801D13C8-0x801D19CC | 1,540 | 129-154 | 0x0FE |
| 0x126 | `crate2.c` | 0x801D19CC-0x801D1DA8 | 988 | 126-137 | no counterpart identified |
| 0x0F6 | `collectable.c` | 0x801D2998-0x801D3CF0 | 4,952 | 198-761 | 0x0F4 `CFCloudCalPicku` |
| 0x109 | `magicdust.c` | 0x801D3CF0-0x801D4ACC | 3,548 | 284-472 | no counterpart identified |
| 0x0F8 | `pushpull.c` | 0x801D4F3C-0x801D6964 | 6,696 | 670-1018 | 0x0F6 `WCPushBlockInsi` |
| 0x0FC | `flameblast.c` | 0x801D7C40-0x801D7E68 | 552 | 54-54 | 0x0FA `flameblast` (by name) |
| 0x0FE | `sidekicktoy.c` | 0x801D8D34-0x801D9550 | 2,076 | 145-145 | 0x0FC `SidekickBall` |
| 0x103 | `projswitch.c` | 0x801D9E34-0x801DA250 | 1,052 | 218-218 | 0x100 `DRProjectileSwi` |
| 0x105 | `pressureswitch.c` | 0x801DA4C4-0x801DABDC | 1,816 | 179-181 | 0x102 `WCTemplePressur` (by position) |
| 0x119 | `door.c` | 0x801DABDC-0x801DB2E4 | 1,800 | 258-262 | 0x116 `KT_RexDoorPlaye` (by position) |
| 0x120 | `foodbag.c` | 0x801DD200-0x801DDB38 | 2,360 | 440-449 | no counterpart identified |
| 0x122 | `fruit.c` | 0x801DE030-0x801DF71C | 5,868 | 615-615 | 0x11D `AppleOnTree` |
| 0x108 | `magicplant.c` | 0x801E2E1C-0x801E3AF0 | 3,284 | 359-472 | 0x105 `MagicPlant` |
| 0x127 | `duster.c` | 0x801E3F6C-0x801E4670 | 1,796 | 161-223 | 0x11E `Duster` (by name) |
| 0x10D | `smallbasket.c` | 0x801E4E1C-0x801E69B0 | 7,060 | 331-982 | 0x10B `SmallBasket` |
| 0x10E | `mediumbasket.c` | 0x801E69B0-0x801E79DC | 4,140 | 342-364 | 0x10C `DrakorCrate` |
| 0x10F | `scarab.c` | 0x801E79DC-0x801E8CC4 | 4,840 | 288-464 | 0x10D `GreenScarab` |
| 0x110 | `zbomb.c` | 0x801E8CC4-0x801E9A04 | 3,392 | 187-519 | 0x10E |
| 0x116 | `lanternfirefly.c` | 0x801EA574-0x801EB250 | 3,292 | 274-480 | 0x113 `LanternFireFly` |
| 0x113 | `barrel.c` | 0x801EB8FC-0x801EBC9C | 928 | 116-116 | 0x110 |
| 0x114 | `ladders.c` | 0x801EBC9C-0x801EBFE4 | 840 | 106-106 | 0x111 `Fall_Ladders` |
| 0x129 | `waterfallcontrol.c` | 0x801EC194-0x801EC290 | 252 | 46-46 | no counterpart identified |
| 0x12A | `backpack.c` | 0x801EC290-0x801ECA80 | 2,032 | 172-431 | no counterpart identified |
| 0x12C | `landedArwing.c` | 0x801ED174-0x801ED218 | 164 | 58-58 | 0x121 `Landed_Arwing` (by name) |
| 0x12D | `staffaction.c` | 0x801ED218-0x801EE420 | 4,616 | 641-904 | 0x122 `LINKStaffLeverO` |
| 0x12E | `treasurechest.c` | 0x801EE420-0x801EE7AC | 908 | 285-285 | 0x123 `TreasureChest` |
| 0x135 | `campfire.c` | 0x801EEB3C-0x801EF10C | 1,488 | 101-102 | 0x131 `CampFire` |
| 0x133 | `fire.c` | 0x801EFB8C-0x801F0290 | 1,796 | 172-194 | 0x12F `fire` |
| 0x136 | `genprops.c` | 0x801F0290-0x801F1E60 | 7,120 | 398-757 | 0x132 `CFTreasureChest` |
| 0x137 | `gfxemit.c` | 0x801F1E60-0x801F2BE0 | 3,456 | 165-165 | 0x133 `FXEmit` |
| 0x139 | `transporter.c` | 0x801F4A44-0x801F561C | 3,032 | 218-244 | 0x135 `Transporter` (by name) |
| 0x13A | `autotransporter.c` | 0x801F561C-0x801F607C | 2,656 | 116-216 | 0x136 |
| 0x143 | `screenoverlay.c` | 0x801F6670-0x801F6B80 | 1,296 | 148-298 | 0x13F `SpellOverlay` |
| 0x149 | `alphaanim.c` | 0x801F781C-0x801F7FE0 | 1,988 | 158-181 | 0x148 `AlphaAnimator` |
| 0x14A | `groundanim.c` | 0x801F7FE0-0x801F8B80 | 2,976 | 260-260 | 0x149 `GroundAnimator` |
| 0x130 | `newtrigger.c` | 0x801FDD40-0x80200EA8 | 12,648 | 828-938 | no counterpart identified |
| 0x15C | `cfguardian.c` | 0x802025D0-0x80204860 | 8,848 | 1440-1459 | 0x15C `CFGuardian` |
| 0x15D | `windlift.c` | 0x80204860-0x802053B0 | 2,896 | 168-201 | 0x15D `CFWindLift` |
| 0x15F | `cfcrystal.c` | 0x802057FC-0x80206668 | 3,692 | 478-538 | 0x15F `CFMainCrystal` |
| 0x160 | `cfbaby.c` | 0x80206668-0x80207048 | 2,528 | 565-565 | 0x160 `CFCloudBaby` |
| 0x161 | `laser.c` | 0x80207048-0x80207984 | 2,364 | 93-195 | no counterpart identified |
| 0x162 | `cfprisonguard.c` | 0x80207984-0x80208168 | 2,020 | 329-331 | 0x162 `CFPrisonGuard` |
| 0x167 | `robotpatrol.c` | 0x802088B8-0x8020AD24 | 9,324 | 649-649 | no counterpart identified |
| 0x16D | `CFtoggleswitch.c` | 0x8020B3C8-0x8020B72C | 868 | 215-215 | no counterpart identified |
| 0x16F | `CFbarrel.c` | 0x8020B96C-0x8020D238 | 6,348 | 393-887 | 0x16F `GunPowderBarrel` |
| 0x171 | `CFexploder.c` | 0x8020D6AC-0x8020E424 | 3,448 | 267-284 | 0x171 `CFbrokenGrate` |
| 0x173 | `CFforcecontrol.c` | 0x8020E4E0-0x8020F0D0 | 3,056 | 157-208 | no counterpart identified |
| 0x178 | `CFtreasRobo.c` | 0x8020FA50-0x80211370 | 6,432 | 511-528 | 0x178 `CFTreasRobo` (by name) |
| 0x17C | `CFTreasSharpy.c` | 0x80212D48-0x80214060 | 4,888 | 297-297 | no counterpart identified |
| 0x17D | `CFchuckobj.c` | 0x80214060-0x802149B4 | 2,388 | 185-402 | 0x17D `CFChuckObj1` (by name) |
| 0x17E | `CFwalltorch.c` | 0x802149B4-0x80214D34 | 896 | 138-142 | no counterpart identified |
| 0x1A0 | `robotpatrol.c` | 0x80216418-0x80219D38 | 14,624 | 643-1105 | no counterpart identified |
| 0x1A3 | `MMP_barrel.c` | 0x80219E20-0x8021A63C | 2,076 | 364-364 | 0x1A5 `DIM2_barrel` |
| 0x1A4 | `MMP_levelcontrol.c` | 0x8021A63C-0x8021A924 | 744 | 93-126 | 0x1A6 `MMP_levelcontro` |
| 0x1A6 | `MMP_asteroid.c` | 0x8021AC88-0x8021B650 | 2,504 | 157-157 | 0x1A8 `MMP_asteroid_re` |
| 0x1A8 | `MMP_moonrock.c` | 0x8021B650-0x8021BF40 | 2,288 | 162-326 | 0x1AA `MMP_moonrock` |
| 0x1A9 | `MMP_gyservent.c` | 0x8021C424-0x8021C5A4 | 384 | 65-65 | 0x1AB `MMP_gyservent` |
| 0x1AB | `cage.c` | 0x8021CB7C-0x8021D6D4 | 2,904 | 244-244 | no counterpart identified |
| 0x1B2 | `hightop.c` | 0x8021E9F4-0x8021EF7C | 1,416 | 128-181 | no counterpart identified |
| 0x1B8 | `sandwormBoss.c` | 0x8022077C-0x80221B1C | 5,024 | 327-420 | no counterpart identified |
| 0x1BA | `gasvent.c` | 0x80221DB8-0x80221F70 | 440 | 63-65 | no counterpart identified |
| 0x1BE | `cannontargetControl.c` | 0x80222214-0x80222670 | 1,116 | 104-104 | no counterpart identified |
| 0x1BB | `gasventControl.c` | 0x80222670-0x8022297C | 780 | 107-107 | no counterpart identified |
| 0x184 | `IMicicle.c` | 0x80223288-0x80223A44 | 1,980 | 189-239 | 0x184 `CRrockfall` |
| 0x188 | `IMspacecraft.c` | 0x802249B0-0x80224E58 | 1,192 | 250-250 | 0x188 `IMAnimSpaceCraf` |
| 0x200 | `DIMlavaball.c` | 0x8022585C-0x80226240 | 2,532 | 187-187 | 0x1EA `DIMLavaBall` |
| 0x202 | `DIMlogfire.c` | 0x802266B8-0x80226C8C | 1,492 | 139-317 | 0x1EC `DIMLogFire` (by name) |
| 0x203 | `DIMsnowball.c` | 0x80226C8C-0x80227278 | 1,516 | 536-536 | 0x1ED `DIMSnowBall` |
| 0x207 | `DIMboulder.c` | 0x80227958-0x80227F00 | 1,448 | 174-174 | 0x1F1 `DIMBarrier` (by position) |
| 0x208 | `DIMcannon.c` | 0x80227F00-0x80229428 | 5,416 | 465-688 | 0x1F2 `DIMCannon` |
| 0x209 | `DIMlavasmash.c` | 0x80229428-0x80229714 | 748 | 208-208 | 0x1F3 `DIMLavaSmash` |
| 0x20C | `DIMexplosion.c` | 0x80229CA4-0x8022A080 | 988 | 66-225 | 0x1F6 `DIMExplosion` (by name) |
| 0x20D | `DIMwooddoor.c` | 0x8022A080-0x8022A2F0 | 624 | 118-120 | 0x1F7 `DIMWoodDoor2` |
| 0x20F | `DIMlevcontrol.c` | 0x8022B100-0x8022B310 | 528 | 94-94 | 0x1F9 `DIM_LevelContro` |
| 0x215 | `DIM2conveyor.c` | 0x8022B408-0x8022B628 | 544 | 72-72 | 0x201 `DIM2Conveyor` |
| 0x216 | `DIM2flameburst.c` | 0x8022B628-0x8022BE50 | 2,088 | 225-262 | 0x202 |
| 0x217 | `DIM2snowball.c` | 0x8022BE50-0x8022C564 | 1,812 | 180-266 | 0x203 `DIM2SnowBall` |
| 0x21A | `DIM2projrock.c` | 0x8022D080-0x8022D588 | 1,288 | 167-167 | 0x206 |
| 0x21B | `DIM2lift.c` | 0x8022D588-0x8022DA0C | 1,156 | 109-178 | 0x207 `DIM2PuzzleLift` |
| 0x21D | `DIM2icicle.c` | 0x8022DE48-0x8022E2DC | 1,172 | 108-176 | 0x209 `DIM2Icicle` |
| 0x220 | `DIMboss.c` | 0x8022EB78-0x8023241C | 14,500 | 1127-1892 | 0x20C `DIM_Boss` |
| 0x222 | `DIMbosstonsil.c` | 0x80232538-0x8023366C | 4,404 | 389-628 | 0x20E `DIM_BossTonsil` |
| 0x225 | `DIMbossspit.c` | 0x8023403C-0x80234730 | 1,780 | 227-228 | 0x211 `DIM_BossSpit` |
| 0x190 | `DFcradle.c` | 0x80237154-0x80237A68 | 2,324 | 135-135 | 0x192 `DFcradle` (by name) |
| 0x191 | `DFpulley.c` | 0x80237A68-0x80237E0C | 932 | 88-111 | 0x193 `DFpulley` (by name) |
| 0x192 | `DFbarrel.c` | 0x80237E0C-0x8023862C | 2,080 | 300-300 | 0x194 `DFbarrel` (by name) |
| 0x193 | `DFbarrelanim.c` | 0x8023862C-0x80238AC8 | 1,180 | 156-156 | 0x195 `DFbarrelanim` (by name) |
| 0x197 | `DFmole.c` | 0x80239100-0x8023A624 | 5,412 | 484-585 | no counterpart identified |
| 0x19A | `DFwhirlpool.c` | 0x8023A624-0x8023A89C | 632 | 55-82 | no counterpart identified |
| 0x19B | `DFlantern.c` | 0x8023AFD0-0x8023B704 | 1,844 | 184-188 | 0x19D `DF_Lantern` (by name) |
| 0x19D | `creator.c` | 0x8023CEA8-0x8023D28C | 996 | 90-90 | 0x19F `DFSH_ObjCreator` |
| 0x19F | `laser.c` | 0x8023D28C-0x8023DDF8 | 2,924 | 102-221 | 0x1A1 `DFSH_LaserBeam` |
| 0x1BF | `shrine.c` | 0x8023DDF8-0x8023E79C | 2,468 | 822-822 | no counterpart identified |
| 0x1C0 | `animobj.c` | 0x8023E79C-0x8023EBB4 | 1,048 | 151-151 | 0x1B5 `MMSH_Scales` |
| 0x1C1 | `torch.c` | 0x8023EBB4-0x8023F438 | 2,180 | 113-180 | 0x1B6 `MMSH_WaterSpike` (by position) |
| 0x1C2 | `shrine.c` | 0x8023F438-0x80240938 | 5,376 | 301-492 | 0x1B7 `ECSH_Shrine` |
| 0x1C4 | `creator.c` | 0x80240938-0x80240C7C | 836 | 81-81 | 0x1B9 `ECSH_Creator` |
| 0x1C6 | `creator.c` | 0x80241BB8-0x80242050 | 1,176 | 124-136 | 0x1BB `GPSH_ObjCreator` |
| 0x1C7 | `scene.c` | 0x80242050-0x802422DC | 652 | 138-138 | 0x1BC `GPSH_Scene` |
| 0x1C8 | `flybaddie.c` | 0x802422DC-0x80242C00 | 2,340 | 122-317 | 0x1BD `GPSH_flybaddie` |
| 0x1C9 | `colrise.c` | 0x80242C00-0x80242E90 | 656 | 93-95 | 0x1BE `GPSH_Colrise` |
| 0x1C3 | `cup.c` | 0x80242E90-0x802436A0 | 2,064 | 192-194 | 0x1B8 `ECSH_Cup` |
| 0x1CB | `symbol.c` | 0x802444FC-0x8024503C | 2,880 | 135-328 | 0x1C0 `DBSH_Symbol` |
| 0x1CD | `torch.c` | 0x802453D4-0x80245D80 | 2,476 | 126-209 | 0x1C1 |
| 0x1CE | `shrine.c` | 0x80245D80-0x80246B9C | 3,612 | 270-521 | no counterpart identified |
| 0x1CF | `creator.c` | 0x80246B9C-0x80247000 | 1,124 | 82-82 | no counterpart identified |
| 0x1D2 | `ped.c` | 0x802476B4-0x80247C74 | 1,472 | 97-97 | no counterpart identified |
| 0x1D4 | `creator.c` | 0x80248B64-0x80248E94 | 816 | 89-89 | 0x1C4 `CCSH_ObjCreator` |
| 0x1D6 | `creator.c` | 0x80249C28-0x80249ED8 | 688 | 81-81 | 0x1C6 `WGSH_ObjCreator` |
| 0x1D7 | `flybaddie.c` | 0x80249ED8-0x8024A858 | 2,432 | 139-331 | 0x1C7 `WGSH_flybaddie` |
| 0x1D8 | `projball.c` | 0x8024A858-0x8024AEBC | 1,636 | 129-129 | 0x1C8 `WGSH_projball` |
| 0x1D9 | `torch.c` | 0x8024AEBC-0x8024B7B0 | 2,292 | 109-176 | 0x1C9 `WGSH_Torch` |
| 0x1DA | `NWsfx.c` | 0x8024B7B0-0x8024B940 | 400 | 97-97 | no counterpart identified |
| 0x1DD | `NWmammoth.c` | 0x8024BFD4-0x8024DBF8 | 7,204 | 738-1419 | 0x1CC `NW_mammothhelp` (by position) |
| 0x1DE | `NWtricky.c` | 0x8024DBF8-0x8024E234 | 1,596 | 150-158 | 0x1CD `NW_tricky` |
| 0x1E3 | `SHmushroom.c` | 0x8024E94C-0x8024FBD0 | 4,740 | 300-761 | 0x1D2 `LINK_BlueMushro` |
| 0x1E4 | `SHkillermushroom.c` | 0x8024FBD0-0x80250798 | 3,016 | 225-426 | 0x1D3 `SH_killermushro` |
| 0x1E5 | `SHrocketmushroom.c` | 0x80250798-0x80251258 | 2,752 | 265-446 | 0x1D4 `BombPlant` |
| 0x1E6 | `SHspore.c` | 0x80251258-0x80251CA0 | 2,632 | 201-218 | 0x1D5 `BombPlantSpore` |
| 0x1E9 | `SHthorntail.c` | 0x80252548-0x80253E6C | 6,436 | 776-898 | 0x1D8 `SH_thorntail` (by name) |
| 0x1EB | `SHroot.c` | 0x80253E6C-0x802543D0 | 1,380 | 101-160 | no counterpart identified |
| 0x1F5 | `SClevelcontrol.c` | 0x80255934-0x80256814 | 3,808 | 315-611 | no counterpart identified |
| 0x1F2 | `SClightfoot.c` | 0x80256814-0x80257F2C | 5,912 | 386-676 | 0x1E1 `SC_lightfoot` (by name) |
| 0x1F4 | `SCchieflightfoot.c` | 0x8025875C-0x8025977C | 4,128 | 383-398 | 0x1E1 `SC_chieflightfo` (by name) |
| 0x1F6 | `SCbirchtree.c` | 0x8025977C-0x8025A534 | 3,512 | 185-394 | 0x1E3 `SC_BirchTree` (by name) |
| 0x1F7 | `SCtotempole.c` | 0x8025A534-0x8025A9B4 | 1,152 | 108-125 | 0x1E4 `SC_totempole` |
| 0x1F8 | `SClantern.c` | 0x8025A9B4-0x8025B0CC | 1,816 | 186-190 | no counterpart identified |
| 0x1F9 | `SCcollectables.c` | 0x8025B0CC-0x8025B9A0 | 2,260 | 218-339 | no counterpart identified |
| 0x1FA | `SCanimobj.c` | 0x8025B9A0-0x8025C11C | 1,916 | 229-243 | no counterpart identified |
| 0x1FB | `SCtotemlogpuz.c` | 0x8025C11C-0x8025C77C | 1,632 | 120-243 | 0x1E6 `SC_totempuzzle` |
| 0x1FC | `SCtumbleweedmeter.c` | 0x8025C77C-0x8025C9D8 | 604 | 84-84 | no counterpart identified |
| 0x1FD | `SCtotembondpuz.c` | 0x8025C9D8-0x8025D34C | 2,420 | 150-150 | no counterpart identified |
| 0x1FE | `SCtotemstrength.c` | 0x8025D34C-0x8025DFF0 | 3,236 | 193-416 | 0x1E8 `SC_totemstrengt` |
| 0x228 | `ship.c` | 0x8025E92C-0x80260B40 | 8,724 | 251-1075 | no counterpart identified |
| 0x229 | `cloudrunner.c` | 0x80260B40-0x80261E44 | 4,868 | 202-413 | no counterpart identified |
| 0x22A | `propeller.c` | 0x80261E44-0x802623C4 | 1,408 | 116-164 | no counterpart identified |
| 0x22B | `shiphead.c` | 0x802623C4-0x80262E54 | 2,704 | 167-231 | no counterpart identified |
| 0x22D | `shipgun.c` | 0x80262FE8-0x80263A94 | 2,732 | 147-298 | 0x218 `SB_ShipGun` |
| 0x22F | `cannonball.c` | 0x80263A94-0x80264310 | 2,172 | 227-272 | 0x21A `SB_CannonBall` (by position) |
| 0x230 | `cloudball.c` | 0x80264774-0x80264DB4 | 1,600 | 179-195 | 0x21B `SB_CloudBall` (by position) |
| 0x233 | `cagekyte.c` | 0x8026555C-0x802657A0 | 580 | 102-120 | 0x21E `SB_CageKyte` |
| 0x237 | `scalesanim.c` | 0x8026616C-0x80266B98 | 2,604 | 252-467 | 0x221 `generalscales` |
| 0x239 | `brokecannon.c` | 0x80267254-0x80267348 | 244 | 138-138 | 0x223 `SB_ShipGunBroke` |
| 0x2CC | `SPshop.c` | 0x80267348-0x80267AD0 | 1,928 | 332-332 | 0x2CD `SPShop` |
| 0x2CD | `SPshopkeeper.c` | 0x80267AD0-0x80269330 | 6,240 | 604-944 | 0x2CE `SPShopKeeper` |
| 0x2CE | `SPscarab.c` | 0x80269784-0x80269B28 | 932 | 113-113 | 0x2CF `SPScarab` |
| 0x2CF | `SPdrape.c` | 0x80269B28-0x8026A0D0 | 1,448 | 123-165 | 0x2D0 `SPDrape` |
| 0x29E | `IMsnowbike.c` | 0x8026A218-0x8026DE1C | 15,364 | 379-1985 | 0x29D `IMSnowBike` (by name) |
| 0x18C | `DFlog.c` | 0x80270724-0x802725A8 | 7,812 | 844-861 | 0x18E `DFlog` |
| 0x2A0 | `DRearthwalk.c` | 0x802725A8-0x80274ECC | 10,532 | 485-1108 | no counterpart identified |
| 0x2E5 | `BWlog.c` | 0x80274ECC-0x80276EDC | 8,208 | 634-1020 | no counterpart identified |
| 0x2A8 | `CRsnowbike.c` | 0x80276EDC-0x8027AB4C | 15,472 | 425-2099 | 0x29D `CRSnowBike` (by name) |
| 0x2A1 | `DRcloudrunner.c` | 0x8027AB4C-0x8027D968 | 11,804 | 405-1641 | 0x2A0 `DR_CloudRunner` (by name) |
| 0x23D | `deaddino.c` | 0x8027F0F0-0x8027F844 | 1,876 | 201-264 | 0x227 (by position) |
| 0x23E | `laser.c` | 0x8027F844-0x802805E4 | 3,488 | 146-298 | 0x228 `WM_LaserBeam` |
| 0x240 | `pswitch.c` | 0x802805E4-0x80280AA8 | 1,220 | 103-169 | 0x22A `DFP_PuzzlePad` |
| 0x243 | `colrise.c` | 0x80281EE8-0x80282248 | 864 | 109-116 | 0x22D `WM_colrise` |
| 0x246 | `torch.c` | 0x80282870-0x80282DAC | 1,340 | 140-142 | 0x230 `WM_Torch` |
| 0x248 | `walltorch.c` | 0x802830D4-0x802836EC | 1,560 | 202-235 | 0x232 `WallTorch` (by name) |
| 0x24B | `WMlevcontrol.c` | 0x80283F78-0x802850D0 | 4,440 | 434-434 | 0x235 `WM_LevelControl` (by position) |
| 0x24C | `WMgeneralscales.c` | 0x802850D0-0x802858E8 | 2,072 | 306-314 | 0x236 `WM_GeneralScale` |
| 0x250 | `wmcrystal.c` | 0x802873D8-0x80288BDC | 6,148 | 334-334 | 0x23A `WM_sun` |
| 0x253 | `crawler.c` | 0x80288FC8-0x8028A484 | 5,308 | 231-567 | 0x23D `WM_WallCrawler` |
| 0x257 | `VFlevcontrol.c` | 0x8028AF98-0x8028B780 | 2,024 | 178-178 | no counterpart identified |
| 0x259 | `minifire.c` | 0x8028B898-0x8028BE38 | 1,440 | 62-157 | 0x244 `VFP_MiniFire` |
| 0x25B | `statueball.c` | 0x8028BFC8-0x8028C5A4 | 1,500 | 101-176 | 0x246 `VFP_statueball` |
| 0x25D | `ladders.c` | 0x8028C954-0x8028CC88 | 820 | 83-83 | 0x248 `VFP_Ladders2` |
| 0x25E | `lift1.c` | 0x8028CC88-0x8028DDEC | 4,452 | 186-530 | 0x249 `VFP_stepstone` |
| 0x25F | `fireblock.c` | 0x8028DDEC-0x8028E04C | 608 | 71-94 | 0x24A `VFP_Block1` |
| 0x260 | `platform1.c` | 0x8028E04C-0x8028E9DC | 2,448 | 104-128 | 0x24B `VFPLavaBlock` |
| 0x261 | `doorswitch.c` | 0x8028E9DC-0x8028ED58 | 892 | 132-151 | 0x24C `VFP_DoorSwitch` |
| 0x263 | `draghead.c` | 0x8028F1B4-0x8028FAA0 | 2,284 | 169-260 | 0x24E `VFPDragHead` |
| 0x267 | `lavaflow.c` | 0x8029027C-0x80290750 | 1,236 | 175-175 | 0x252 `VFP_lavapool` |
| 0x269 | `spellplace.c` | 0x80290A18-0x80290CEC | 724 | 138-159 | 0x254 `VFP_SpellPlace` |
| 0x26A | `DBrockfall.c` | 0x80290CEC-0x802915FC | 2,320 | 795-795 | no counterpart identified |
| 0x26C | `DBpointmum.c` | 0x802918A4-0x80293554 | 7,344 | 1309-1315 | 0x269 `DBPointMum` (by name) |
| 0x26E | `DBspike.c` | 0x80293B20-0x80293E6C | 844 | 109-139 | no counterpart identified |
| 0x27A | `DBwaterflow.c` | 0x8029A678-0x8029AE0C | 1,940 | 187-236 | no counterpart identified |
| 0x27F | `DBlightgo.c` | 0x8029C2E0-0x8029CFB0 | 3,280 | 224-363 | no counterpart identified |
| 0x281 | `DBshooter.c` | 0x8029D358-0x8029DEC8 | 2,928 | 151-248 | no counterpart identified |
| 0x282 | `DBbullet.c` | 0x8029DEC8-0x8029E810 | 2,376 | 140-140 | no counterpart identified |
| 0x283 | `DBprotection.c` | 0x8029E810-0x8029EB4C | 828 | 116-116 | no counterpart identified |
| 0x284 | `DBKillbot.c` | 0x8029EB4C-0x8029F634 | 2,792 | 224-259 | no counterpart identified |
| 0x286 | `DBdustgeezer.c` | 0x8029F78C-0x8029FEAC | 1,824 | 171-292 | no counterpart identified |
| 0x287 | `DBbonedust.c` | 0x8029FEAC-0x802A0394 | 1,256 | 140-140 | 0x284 `DrakorEnergy` |
| 0x288 | `DBkillboulder.c` | 0x802A0394-0x802A0D74 | 2,528 | 136-212 | 0x285 |
| 0x28A | `DBstealerworm.c` | 0x802A0F64-0x802A521C | 17,080 | 897-2100 | 0x287 `DBstealerworm` |
| 0x295 | `BOSSdrakor_laser.c` | 0x802A742C-0x802A7A7C | 1,616 | 113-248 | no counterpart identified |
| 0x212 | `WORLDMAP_planet.c` | 0x802A7EF0-0x802A8F24 | 4,148 | 444-591 | no counterpart identified |
| 0x2A3 | `CRsnowclaw.c` | 0x802A99AC-0x802AA818 | 3,692 | 323-657 | 0x2A4 `CRSnowClaw` |
| 0x2A6 | `CRfueltank.c` | 0x802AAE70-0x802AB0CC | 604 | 127-127 | 0x2A7 `CRFuelTank` |
| 0x2A7 | `CRdropbombs.c` | 0x802AB0CC-0x802AB914 | 2,120 | 234-505 | no counterpart identified |
| 0x298 | `TREX_levelcontrol.c` | 0x802AB914-0x802ABCB4 | 928 | 168-319 | 0x297 `KT_RexLevel` |
| 0x299 | `TREX_trex.c` | 0x802ABCB4-0x802AF044 | 13,200 | 966-1199 | 0x298 `KT_Rex` |
| 0x29B | `TREX_Lazerwall.c` | 0x802AF85C-0x802AFDF4 | 1,432 | 195-215 | 0x29A `KT_Lazerwall` |
| 0x2A9 | `DRlaserturret.c` | 0x802B0104-0x802B0E2C | 3,368 | 198-208 | no counterpart identified |
| 0x2AA | `DRpushcart.c` | 0x802B0E2C-0x802B3094 | 8,808 | 303-621 | 0x2B9 `DR_PushCart` (by name) |
| 0x2AB | `DRbullet.c` | 0x802B3094-0x802B39A4 | 2,320 | 141-316 | 0x2AA `DRbullet` (by name) |
| 0x2AC | `DRCloudball.c` | 0x802B39A4-0x802B3E04 | 1,120 | 132-144 | no counterpart identified |
| 0x2AD | `DRlavacontrol.c` | 0x802B3E04-0x802B4538 | 1,844 | 109-210 | no counterpart identified |
| 0x2AF | `DRsimplehuman.c` | 0x802B4538-0x802B53E4 | 3,756 | 494-506 | no counterpart identified |
| 0x2AE | `DRcreator.c` | 0x802B53E4-0x802B5A10 | 1,580 | 133-133 | 0x2AD `DR_Creator` (by name) |
| 0x2B0 | `DRyoutube.c` | 0x802B5A10-0x802B5E34 | 1,060 | 109-141 | no counterpart identified |
| 0x2B2 | `DRexplodeDoor.c` | 0x802B5E34-0x802B618C | 856 | 114-148 | 0x2B1 `CCFoundGoldbar` |
| 0x2B3 | `DRgeezer.c` | 0x802B618C-0x802B65EC | 1,120 | 87-148 | 0x2B2 `DR_Geezer` (by name) |
| 0x2B1 | `DRcagecontrol.c` | 0x802B65EC-0x802B68B0 | 708 | 158-167 | 0x2B0 `DR_CageControl` |
| 0x2B5 | `DRcloudcage.c` | 0x802B6DAC-0x802B7984 | 3,032 | 229-290 | 0x2B4 `DR_Cage` |
| 0x2B6 | `DRvines.c` | 0x802B7984-0x802B7E4C | 1,224 | 123-151 | 0x2B5 `DR_Vines` (by name) |
| 0x2B7 | `DRshackle.c` | 0x802B7E4C-0x802B8528 | 1,756 | 162-162 | 0x2B6 `DR_Shackle` |
| 0x2BA | `DRhightop.c` | 0x802B8528-0x802BA094 | 7,020 | 607-613 | 0x2BA `DR_HighTop` (by name) |
| 0x2B8 | `DRbells.c` | 0x802BA094-0x802BA504 | 1,136 | 119-168 | no counterpart identified |
| 0x2B9 | `DRpickup.c` | 0x802BA504-0x802BADF8 | 2,292 | 163-163 | no counterpart identified |
| 0x2BB | `DRicefire.c` | 0x802BADF8-0x802BB668 | 2,160 | 103-268 | no counterpart identified |
| 0x2BD | `DRcradle.c` | 0x802BB668-0x802BBDA4 | 1,852 | 137-137 | 0x2BD `DR_cradle` (by name) |
| 0x2BC | `DRpulley.c` | 0x802BBDA4-0x802BC128 | 900 | 87-110 | 0x2BC `DR_pulley` (by name) |
| 0x2BF | `DRprojswitch.c` | 0x802BC4D4-0x802BC854 | 896 | 67-67 | no counterpart identified |
| 0x2C0 | `DRcollpieace.c` | 0x802BC854-0x802BD064 | 2,064 | 220-220 | no counterpart identified |
| 0x2C3 | `DRcavein.c` | 0x802BD69C-0x802BDED8 | 2,108 | 146-355 | 0x2C3 `DR_CaveIn` (by name) |
| 0x2C7 | `DRhalolight.c` | 0x802BE814-0x802BECEC | 1,240 | 181-186 | no counterpart identified |
| 0x2CA | `DRbarrelplace.c` | 0x802BF1C8-0x802BF4DC | 788 | 383-388 | no counterpart identified |
| 0x2DA | `WCpushblock.c` | 0x802C0A70-0x802C187C | 3,596 | 207-342 | 0x2DB `WCPushBlock` |
| 0x2D7 | `WClevcontrol.c` | 0x802C1984-0x802C3054 | 5,840 | 697-813 | 0x2D8 `WCLevelControl` |
| 0x2D8 | `WCbeacon.c` | 0x802C3054-0x802C34B4 | 1,120 | 127-128 | 0x2D9 `WCBeacon` |
| 0x2D9 | `WCpressureswitch.c` | 0x802C399C-0x802C40BC | 1,824 | 181-196 | 0x2DA `WCPressureSwitc` |
| 0x2E1 | `WCdial.c` | 0x802C5578-0x802C5A28 | 1,200 | 141-146 | 0x2E2 `WCTempleDial` |
| 0x2E0 | `WClaser.c` | 0x802C5A28-0x802C62C8 | 2,208 | 142-265 | 0x2E1 `WCSunTempleLase` |
| 0x2E3 | `WCfloortile.c` | 0x802C68F0-0x802C6D38 | 1,096 | 119-119 | 0x2E4 `WCFloorTile` |
| 0x2EC | `ARWarwingattachment.c` | 0x802CA274-0x802CA654 | 992 | 389-443 | 0x2ED `ARWArwingBooste` |
| 0x2F5 | `LGTpointlight.c` | 0x802CB828-0x802CC360 | 2,872 | 120-353 | 0x2F9 `CF_WallTorch` |
| 0x2F6 | `LGTdirectionallight.c` | 0x802CC360-0x802CC938 | 1,496 | 119-119 | 0x2FA `LGTDirectionalL` |
| 0x2F7 | `LGTprojectedlight.c` | 0x802CC938-0x802CD3F8 | 2,752 | 118-118 | 0x2FB `LGTProjectedLig` |
| 0x2F8 | `LGTcontrollight.c` | 0x802CD3F8-0x802CD620 | 552 | 281-281 | 0x2FC `LGTControlLight` |
| 0x2FA | `tree.c` | 0x802CD7C8-0x802CE6D0 | 3,848 | 256-469 | no counterpart identified |
| 0x2FB | `boulder.c` | 0x802CE6D0-0x802CE9E8 | 792 | 89-89 | no counterpart identified |

## DLLs without a file name

| DLL | Code | Size | Shipped build | Dinosaur Planet (N64) |
|---|---|---|---|---|
| 0x007 | 0x800D5BB0-0x800D8180 | 9,680 | 0x006 | 8 `newfog` |
| 0x008 | 0x800D8180-0x800D8370 | 496 | 0x007 (by position) |  |
| 0x009 | 0x800D8370-0x800D9638 | 4,808 | 0x008 (by position) | 10 `newstars` |
| 0x00A | 0x800D9638-0x800D99A8 | 880 | 0x009 (by position) |  |
| 0x016 | 0x800D99A8-0x800DB40C | 6,756 | no counterpart identified | 24 `waterfx` |
| 0x00D | 0x800E5F70-0x800E9FB4 | 16,452 | 0x00C (by position) | 15 `projgfx` |
| 0x00E | 0x800E9FB4-0x800E9FCC | 24 | 0x00D |  |
| 0x00F | 0x800EAD44-0x800F7ED0 | 53,644 | 0x00E | 17 `partfx` |
| 0x01F | 0x800F7ED0-0x800FBB28 | 15,448 | 0x01A | 34 `partfx_1500` |
| 0x020 | 0x800FBB28-0x800FFED0 | 17,320 | 0x01B | 35 `partfx_600` |
| 0x022 | 0x801022A0-0x801057C0 | 13,600 | 0x01D | 37 `partfx_400` |
| 0x023 | 0x801057C0-0x80106B30 | 4,976 | 0x01E | 38 `partfx_200` |
| 0x024 | 0x80106B30-0x80107DBC | 4,748 | 0x01F | 39 `partfx_1050` |
| 0x025 | 0x80107DBC-0x8010A14C | 9,104 | 0x020 | 40 `partfx_138` |
| 0x026 | 0x8010A14C-0x8010BB64 | 6,680 | 0x021 | 41 `partfx_850` |
| 0x027 | 0x8010BB64-0x8010D490 | 6,444 | 0x022 | 42 `partfx_950` |
| 0x028 | 0x8010D490-0x8010F768 | 8,920 | 0x023 | 43 `partfx_810` |
| 0x029 | 0x8010F768-0x8011071C | 4,020 | 0x024 | 44 `partfx_300` |
| 0x02A | 0x8011071C-0x801116C0 | 4,004 | 0x025 | 45 `partfx_1150` |
| 0x02C | 0x801116C0-0x80112F90 | 6,352 | 0x027 | 47 `partfx_1200` |
| 0x02E | 0x80112F90-0x80114288 | 4,856 | 0x029 | 49 `partfx_1751` |
| 0x02D | 0x80114288-0x801154FC | 4,724 | 0x028 | 48 `partfx_1000` |
| 0x02F | 0x80115B60-0x801169B4 | 3,668 | 0x02A | 50 `partfx_1850` |
| 0x030 | 0x801169B4-0x801184FC | 6,984 | 0x02B | 51 `partfx_1800` |
| 0x031 | 0x801184FC-0x80118AA4 | 1,448 | 0x02C |  |
| 0x003 | 0x80118AA4-0x8011AF34 | 9,360 | 0x003 |  |
| 0x01A | 0x8011AF34-0x8011BC5C | 3,368 | 0x016 | 28 `screenfade` |
| 0x004 | 0x8011BC5C-0x8011BD20 | 196 | 0x004 |  |
| 0x011 | 0x8011DBFC-0x8011DCC8 | 204 | no counterpart identified | 19 `instruments` |
| 0x013 | 0x8011DCC8-0x8011E200 | 1,336 | no counterpart identified |  |
| 0x014 | 0x8011E200-0x8011FD74 | 7,028 | no counterpart identified |  |
| 0x015 | 0x8011FD74-0x8011FDA8 | 52 | no counterpart identified |  |
| 0x017 | 0x8011FDA8-0x8012436C | 17,860 | no counterpart identified | 25 `walkgroups` |
| 0x019 | 0x8012AB08-0x8012CF08 | 9,216 | 0x015 | 27 `objcollide` |
| 0x035 | 0x8012E6F8-0x8012F00C | 2,324 | no counterpart identified |  |
| 0x01C | 0x8012F00C-0x8012F3A4 | 920 | no counterpart identified | 30 `tasktext` |
| 0x012 | 0x8012F3A4-0x8012F578 | 468 | no counterpart identified |  |
| 0x066 | 0x8012FF9C-0x80130564 | 1,480 | 0x05D | 106 `modgfx02` |
| 0x067 | 0x80130564-0x801317B0 | 4,684 | 0x05E | 107 `modgfx03` |
| 0x068 | 0x801317B0-0x80131C38 | 1,160 | 0x05F | 108 `modgfx04` |
| 0x069 | 0x80131C38-0x801320C0 | 1,160 | 0x060 | 109 `modgfx05` |
| 0x06A | 0x801320C0-0x80132554 | 1,172 | 0x061 | 110 `modgfx06` |
| 0x06B | 0x80132554-0x80132A48 | 1,268 | 0x062 | 111 `modgfx07` |
| 0x06C | 0x80132A48-0x80132FF8 | 1,456 | 0x063 |  |
| 0x06D | 0x80132FF8-0x801335D4 | 1,500 | 0x064 | 113 `modgfx09` |
| 0x06E | 0x801335D4-0x80133B5C | 1,416 | 0x065 |  |
| 0x06F | 0x80133B5C-0x80134474 | 2,328 | 0x066 |  |
| 0x070 | 0x80134474-0x801348B4 | 1,088 | 0x067 | 116 `modgfx12` |
| 0x071 | 0x801348B4-0x80134DEC | 1,336 | 0x068 |  |
| 0x0AF | 0x80134DEC-0x8013534C | 1,376 | 0x0A6 |  |
| 0x072 | 0x8013534C-0x801359D8 | 1,676 | 0x069 | 118 `modgfx14` |
| 0x073 | 0x801359D8-0x80135D5C | 900 | 0x06A | 119 `modgfx15` |
| 0x074 | 0x80135D5C-0x801361D0 | 1,140 | 0x06B | 120 `modgfx16` |
| 0x064 | 0x801361D0-0x801361F4 | 36 | no counterpart identified |  |
| 0x075 | 0x801361F4-0x8013678C | 1,432 | 0x06C | 121 `modgfx17` |
| 0x076 | 0x8013678C-0x80136C34 | 1,192 | 0x06D |  |
| 0x077 | 0x80136C34-0x80136F7C | 840 | 0x06E | 123 `modgfx19` |
| 0x078 | 0x80136F7C-0x80136FA0 | 36 | 0x06F |  |
| 0x079 | 0x80136FA0-0x801372E8 | 840 | 0x070 | 125 `modgfx21` |
| 0x07A | 0x801372E8-0x80137630 | 840 | 0x071 | 126 `modgfx22` |
| 0x07B | 0x80137630-0x80137F20 | 2,288 | 0x072 | 127 `modgfx23` |
| 0x07C | 0x80137F20-0x80138758 | 2,104 | 0x073 | 128 `modgfx24` |
| 0x07D | 0x80138758-0x80138C94 | 1,340 | 0x074 | 129 `modgfx25` |
| 0x07E | 0x80138C94-0x801390E0 | 1,100 | 0x075 | 130 `modgfx26` |
| 0x07F | 0x801390E0-0x80139718 | 1,592 | 0x076 | 131 `modgfx27` |
| 0x080 | 0x80139718-0x80139CC4 | 1,452 | 0x077 | 132 `modgfx28` |
| 0x081 | 0x80139CC4-0x8013A194 | 1,232 | 0x078 | 133 `modgfx29` |
| 0x082 | 0x8013A194-0x8013A4F0 | 860 | 0x079 | 134 `modgfx30` |
| 0x083 | 0x8013A4F0-0x8013A84C | 860 | 0x07A | 135 `modgfx31` |
| 0x084 | 0x8013A84C-0x8013AE2C | 1,504 | 0x07B | 136 `modgfx32` |
| 0x085 | 0x8013AE2C-0x8013B838 | 2,572 | 0x07C | 137 `modgfx33` |
| 0x087 | 0x8013BD50-0x8013C3F4 | 1,700 | 0x07E | 139 `modgfx35` |
| 0x088 | 0x8013C3F4-0x8013CAEC | 1,784 | 0x07F | 140 `modgfx36` |
| 0x089 | 0x8013CAEC-0x8013CF84 | 1,176 | 0x080 | 141 `modgfx37` |
| 0x08A | 0x8013CF84-0x8013D394 | 1,040 | 0x081 | 142 `modgfx38` |
| 0x08B | 0x8013D394-0x8013D954 | 1,472 | 0x082 | 143 `modgfx39` |
| 0x08C | 0x8013D954-0x8013DCB8 | 868 | 0x083 |  |
| 0x08D | 0x8013DCB8-0x8013E388 | 1,744 | 0x084 | 145 `modgfx41` |
| 0x08E | 0x8013E388-0x8013E934 | 1,452 | 0x085 | 146 `modgfx42` |
| 0x08F | 0x8013E934-0x8013EFDC | 1,704 | 0x086 | 147 `modgfx43` |
| 0x090 | 0x8013EFDC-0x8013F680 | 1,700 | 0x087 | 148 `modgfx44` |
| 0x091 | 0x8013F680-0x8013FDDC | 1,884 | 0x088 | 149 `modgfx45` |
| 0x092 | 0x8013FDDC-0x801401DC | 1,024 | 0x089 | 150 `modgfx46` |
| 0x093 | 0x801401DC-0x80140628 | 1,100 | 0x08A | 151 `modgfx47` |
| 0x094 | 0x80140628-0x80140A38 | 1,040 | 0x08B | 152 `modgfx48` |
| 0x095 | 0x80140A38-0x80140E84 | 1,100 | 0x08C | 153 `modgfx49` |
| 0x096 | 0x80140E84-0x801410B4 | 560 | 0x08D | 154 `modgfx50` |
| 0x097 | 0x801410B4-0x80141734 | 1,664 | 0x08E |  |
| 0x098 | 0x80141734-0x80141E3C | 1,800 | 0x08F |  |
| 0x099 | 0x80141E3C-0x8014298C | 2,896 | 0x090 | 157 `modgfx53` |
| 0x09A | 0x8014298C-0x8014312C | 1,952 | 0x091 | 158 `modgfx54` |
| 0x09B | 0x8014312C-0x80143574 | 1,096 | 0x092 | 159 `modgfx55` |
| 0x09C | 0x80143574-0x80143C54 | 1,760 | 0x093 | 160 `modgfx56` |
| 0x09D | 0x80143C54-0x801442BC | 1,640 | 0x094 | 161 `modgfx57` |
| 0x09E | 0x801442BC-0x801447B4 | 1,272 | 0x095 |  |
| 0x09F | 0x801447B4-0x80144B40 | 908 | 0x096 | 163 `modgfx59` |
| 0x0A0 | 0x80144B40-0x80145038 | 1,272 | 0x097 | 164 `modgfx60` |
| 0x0A1 | 0x80145038-0x8014543C | 1,028 | 0x098 | 165 `modgfx61` |
| 0x0A2 | 0x8014543C-0x80145834 | 1,016 | 0x099 | 166 `modgfx62` |
| 0x0A3 | 0x80145834-0x80145D2C | 1,272 | 0x09A | 167 `modgfx63` |
| 0x0A4 | 0x80145D2C-0x801461F4 | 1,224 | 0x09B | 168 `modgfx64` |
| 0x0A5 | 0x801461F4-0x801466EC | 1,272 | 0x09C | 169 `modgfx65` |
| 0x0A6 | 0x801466EC-0x80147124 | 2,616 | 0x09D | 170 `modgfx66` |
| 0x0A7 | 0x80147124-0x80147660 | 1,340 | 0x09E | 171 `modgfx67` |
| 0x0A8 | 0x80147660-0x80147BAC | 1,356 | 0x09F | 172 `modgfx68` |
| 0x0A9 | 0x80147BAC-0x801480AC | 1,280 | 0x0A0 | 173 `modgfx69` |
| 0x0AA | 0x801480AC-0x801485E8 | 1,340 | 0x0A1 | 174 `modgfx70` |
| 0x0AB | 0x801485E8-0x80148BFC | 1,556 | 0x0A2 | 175 `modgfx71` |
| 0x0AC | 0x80148BFC-0x8014908C | 1,168 | 0x0A3 |  |
| 0x0AD | 0x8014908C-0x801495C8 | 1,340 | 0x0A4 | 177 `modgfx73` |
| 0x0AE | 0x801495C8-0x80149A8C | 1,220 | 0x0A5 | 178 `modgfx74` |
| 0x0B0 | 0x80149A8C-0x80149A98 | 12 | 0x0A7 |  |
| 0x0B1 | 0x80149A98-0x8014A0FC | 1,636 | 0x0A8 |  |
| 0x0B2 | 0x8014A0FC-0x8014A858 | 1,884 | 0x0A9 | 182 `modgfx78` |
| 0x0B3 | 0x8014A858-0x8014ADE0 | 1,416 | 0x0AA | 183 `modgfx79` |
| 0x0B4 | 0x8014ADE0-0x8014B300 | 1,312 | 0x0AB |  |
| 0x0B5 | 0x8014B300-0x8014B820 | 1,312 | 0x0AC |  |
| 0x0B6 | 0x8014B820-0x8014BAA8 | 648 | 0x0AD |  |
| 0x0B7 | 0x8014BAA8-0x8014BAB8 | 16 | no counterpart identified |  |
| 0x0B8 | 0x8014BAB8-0x8014C038 | 1,408 | no counterpart identified | 187 `projgfx01` |
| 0x0B9 | 0x8014C038-0x8014C484 | 1,100 | no counterpart identified | 188 `projgfx02` |
| 0x0BA | 0x8014C484-0x8014CDBC | 2,360 | no counterpart identified | 189 `projgfx03` |
| 0x0BB | 0x8014CDBC-0x8014D2EC | 1,328 | no counterpart identified | 190 `projgfx04` |
| 0x0BC | 0x8014D2EC-0x8014D7B8 | 1,228 | no counterpart identified | 191 `projgfx05` |
| 0x0BD | 0x8014D7B8-0x8014DF38 | 1,920 | no counterpart identified | 192 `projgfx06` |
| 0x0BF | 0x8014DF38-0x8014E438 | 1,280 | no counterpart identified | 194 `projgfx08` |
| 0x0C4 | 0x8014E438-0x8014E9F0 | 1,464 | no counterpart identified | 199 `projgfx13` |
| 0x0C5 | 0x8014E9F0-0x8014EF48 | 1,368 | no counterpart identified | 200 `projgfx14` |
| 0x0C6 | 0x8014EF48-0x8014F47C | 1,332 | no counterpart identified | 201 `projgfx15` |
| 0x0C0 | 0x8014F47C-0x8014F7CC | 848 | no counterpart identified | 195 `projgfx09` |
| 0x0C1 | 0x8014F7CC-0x8014FB90 | 964 | no counterpart identified | 196 `projgfx10` |
| 0x0BE | 0x8014FB90-0x8014FFFC | 1,132 | no counterpart identified | 193 `projgfx07` |
| 0x0C2 | 0x8014FFFC-0x80150434 | 1,080 | no counterpart identified | 197 `projgfx11` |
| 0x0C3 | 0x80150434-0x80150748 | 788 | no counterpart identified | 198 `projgfx12` |
| 0x0C7 | 0x80150748-0x80150CE8 | 1,440 | no counterpart identified | 202 `projgfx16` |
| 0x0C8 | 0x80150CE8-0x801511CC | 1,252 | no counterpart identified | 203 `projgfx17` |
| 0x0C9 | 0x801511CC-0x80151BDC | 2,576 | no counterpart identified | 204 `projgfx18` |
| 0x0CA | 0x80151BDC-0x8015257C | 2,464 | no counterpart identified | 205 `projgfx19` |
| 0x0CB | 0x8015257C-0x801528B4 | 824 | no counterpart identified |  |
| 0x0CC | 0x801528B4-0x80152BFC | 840 | no counterpart identified | 207 `projgfx21` |
| 0x0CD | 0x80152BFC-0x80152FF4 | 1,016 | no counterpart identified | 208 `projgfx22` |
| 0x0CE | 0x80152FF4-0x801534B8 | 1,220 | no counterpart identified |  |
| 0x04F | 0x801553C4-0x80157AA4 | 9,952 | 0x045 | 84 `cam_normal` |
| 0x052 | 0x80158B68-0x8015912C | 1,476 | 0x048 (by position) | 87 |
| 0x053 | 0x8015A6AC-0x8015AA2C | 896 | 0x049 |  |
| 0x055 | 0x8015AA2C-0x8015B5CC | 2,976 | 0x04B | 90 `camstatic` |
| 0x054 | 0x8015B5CC-0x8015D7C8 | 8,700 | 0x04A | 89 `cam_path` |
| 0x056 | 0x8015D7C8-0x8015E4C4 | 3,324 | 0x04C | 91 `camtarget` |
| 0x057 | 0x8015E4C4-0x8015E9A0 | 1,244 | 0x04D | 92 |
| 0x058 | 0x8015E9A0-0x8015F0B8 | 1,816 | 0x04E | 93 |
| 0x059 | 0x8015F0B8-0x8015F124 | 108 | 0x04F | 94 `camcopy` |
| 0x05A | 0x8015F124-0x8015F648 | 1,316 | 0x050 | 95 `camtalk` |
| 0x05B | 0x8015F648-0x801603F0 | 3,496 | 0x051 |  |
| 0x05C | 0x801603F0-0x80160630 | 576 | 0x052 | 97 |
| 0x05D | 0x80160630-0x801607F8 | 456 | 0x053 | 98 |
| 0x05E | 0x801607F8-0x801609EC | 500 | 0x054 | 99 |
| 0x05F | 0x801609EC-0x80160E88 | 1,180 | 0x055 | 100 |
| 0x060 | 0x80160E88-0x80161158 | 720 | 0x056 | 101 `camfront` |
| 0x061 | 0x80161158-0x8016171C | 1,476 | 0x057 | 102 |
| 0x062 | 0x8016171C-0x801618BC | 416 | 0x058 | 103 |
| 0x063 | 0x801618BC-0x80161DA8 | 1,260 | no counterpart identified |  |
| 0x032 | 0x80163F04-0x80165A40 | 6,972 | no counterpart identified | 53 `movelib` |
| 0x034 | 0x80165A40-0x801660E4 | 1,700 | no counterpart identified |  |
| 0x038 | 0x80166634-0x80166AB8 | 1,156 | no counterpart identified | 61 |
| 0x039 | 0x80166AB8-0x801670D4 | 1,564 | no counterpart identified | 62 `menu_startpage` |
| 0x03A | 0x801670D4-0x80168B3C | 6,760 | no counterpart identified | 63 `menu_gameselect` |
| 0x03B | 0x80168B3C-0x80169150 | 1,556 | no counterpart identified | 64 `menu_charselect` |
| 0x03E | 0x8016C2B4-0x8016CDB0 | 2,812 | no counterpart identified | 67 `menu_gameover` |
| 0x040 | 0x8016CDB0-0x8016CDC8 | 24 | no counterpart identified |  |
| 0x044 | 0x80173484-0x80173A5C | 1,496 | no counterpart identified | 73 `textlist` |
| 0x043 | 0x801758CC-0x801759EC | 288 | no counterpart identified | 72 |
| 0x047 | 0x801759EC-0x80177AF4 | 8,456 | no counterpart identified | 76 `wavepic` |
| 0x036 | 0x80177AF4-0x80178558 | 2,660 | no counterpart identified | 59 `minimap` |
| 0x048 | 0x80178558-0x80178740 | 488 | no counterpart identified | 77 |
| 0x049 | 0x80178740-0x80178D10 | 1,488 | no counterpart identified | 78 `menu_credits` |
| 0x04A | 0x80178D10-0x80179650 | 2,368 | no counterpart identified | 79 `menu_warp` |
| 0x04B | 0x80179650-0x80179668 | 24 | no counterpart identified |  |
| 0x04E | 0x80179A48-0x80179B08 | 192 | no counterpart identified | 83 |
| 0x04D | 0x80179B08-0x80179B60 | 88 | no counterpart identified |  |
| 0x0D4 | 0x801B110C-0x801B4054 | 12,104 | no counterpart identified |  |
| 0x0DA | 0x801C1754-0x801C194C | 504 | 0x0D2 `CannonClaw` | 223 `CannonClaw` |
| 0x0DF | 0x801C637C-0x801C687C | 1,280 | no counterpart identified | 241 `SkeetlaWall` |
| 0x0E2 | 0x801C88D4-0x801C8A8C | 440 | 0x0DF `GCbaddieShield` |  |
| 0x0D1 | 0x801C8A8C-0x801C8AC4 | 56 | no counterpart identified | 213 |
| 0x0D3 | 0x801C8E88-0x801C8FD8 | 336 | no counterpart identified |  |
| 0x0EC | 0x801CE9AC-0x801CF0FC | 1,872 | 0x0EA `icebeam` | 259 `icebeam` |
| 0x12F | 0x801CF0FC-0x801D0F88 | 7,820 | no counterpart identified |  |
| 0x0F0 | 0x801D1DA8-0x801D20AC | 772 | 0x0EF `checkpoint4` | 267 `checkpoint4` |
| 0x101 | 0x801D20AC-0x801D25A8 | 1,276 | no counterpart identified | 283 `KrazoaText` |
| 0x0F2 | 0x801D25A8-0x801D26B4 | 268 | no counterpart identified | 269 `sideload` |
| 0x0F3 | 0x801D26B4-0x801D2840 | 396 | no counterpart identified |  |
| 0x0F1 | 0x801D2840-0x801D296C | 300 | no counterpart identified | 268 `setuppoint` |
| 0x0F4 | 0x801D296C-0x801D2998 | 44 | no counterpart identified |  |
| 0x0F7 | 0x801D4ACC-0x801D4F3C | 1,136 | 0x0F5 `EffectBox` |  |
| 0x0F9 | 0x801D6964-0x801D7110 | 1,964 | 0x0F7 `MMP_WarpPoint` | 275 `SC_warppoint` |
| 0x0FA | 0x801D7110-0x801D79C0 | 2,224 | 0x0F8 `InvHit` | 276 `InvHit` |
| 0x0FB | 0x801D79C0-0x801D7C40 | 640 | 0x0F9 `iceblast` | 277 `iceblast` |
| 0x0FD | 0x801D7E68-0x801D8D34 | 3,788 | 0x0FB `CFCageDoor` | 279 `CFCageDoor` |
| 0x0FF | 0x801D9550-0x801D9948 | 1,016 | 0x0FD `Area` (by position) |  |
| 0x102 | 0x801D9948-0x801D9E34 | 1,260 | 0x0FF `LevelName` | 284 `LevelName` |
| 0x104 | 0x801DA250-0x801DA4C4 | 628 | 0x101 `InvisibleHitSwi` | 286 `BlownUpTarget` |
| 0x118 | 0x801DB2E4-0x801DBA08 | 1,828 | 0x115 `MMP_Bridge` (by position) | 306 `MMP_Bridge` |
| 0x11A | 0x801DBA08-0x801DBEB8 | 1,200 | 0x117 `CFPowerLock` | 308 `CFPrisonLock` |
| 0x11B | 0x801DBEB8-0x801DC334 | 1,148 | 0x118 `BossDrakor_sequ` | 309 `KD_Sequences` |
| 0x11C | 0x801DC334-0x801DC738 | 1,028 | 0x119 `CAMERAnewseqobj` |  |
| 0x11D | 0x801DC738-0x801DCB28 | 1,008 | 0x11A `IMMultiSeq` | 311 `IMMultiSeq` |
| 0x11E | 0x801DCB28-0x801DCF84 | 1,116 | 0x11B | 312 `NWMultiSeq` |
| 0x11F | 0x801DCF84-0x801DD200 | 636 | 0x11C `WM_Column` |  |
| 0x121 | 0x801DDB38-0x801DE030 | 1,272 | no counterpart identified | 315 `sidefoodbagGene` |
| 0x123 | 0x801DF71C-0x801E01A8 | 2,700 | no counterpart identified | 317 `DB_fruittree` |
| 0x124 | 0x801E01A8-0x801E222C | 8,324 | no counterpart identified | 318 `fish` |
| 0x125 | 0x801E222C-0x801E2684 | 1,112 | no counterpart identified | 319 `fishingnet` |
| 0x106 | 0x801E2684-0x801E2A20 | 924 | 0x103 | 288 |
| 0x107 | 0x801E2A20-0x801E2E1C | 1,020 | 0x104 | 289 `CClogpush` |
| 0x10A | 0x801E3AF0-0x801E3D20 | 560 | no counterpart identified | 292 `TrickyWarp` |
| 0x10B | 0x801E3D20-0x801E3F6C | 588 | no counterpart identified | 293 `TrickyGuard` |
| 0x10C | 0x801E4670-0x801E4E1C | 1,964 | 0x10A `CurveFish` |  |
| 0x111 | 0x801E9A04-0x801E9A30 | 44 | no counterpart identified |  |
| 0x112 | 0x801E9A30-0x801EA074 | 1,604 | no counterpart identified | 300 `foodbag` |
| 0x117 | 0x801EA074-0x801EA574 | 1,280 | 0x114 `PortalSpellDoor` | 305 `PortalSpellDoor` |
| 0x115 | 0x801EB250-0x801EB560 | 784 | 0x112 `FireFlyLantern` | 303 `FireFlyLantern` |
| 0x0EE | 0x801EB560-0x801EB8FC | 924 | no counterpart identified | 265 `SHvines` |
| 0x128 | 0x801EBFE4-0x801EC194 | 432 | 0x11F `coldWaterContro` | 322 `coldWaterContro` |
| 0x0F5 | 0x801ECA80-0x801ED034 | 1,460 | 0x0F3 `InfoPoint` |  |
| 0x12B | 0x801ED034-0x801ED174 | 320 | 0x120 `DRDebrisGirder` |  |
| 0x131 | 0x801EE7AC-0x801EE960 | 436 | 0x12D | 326 |
| 0x134 | 0x801EE960-0x801EEB3C | 476 | 0x130 |  |
| 0x13B | 0x801EF10C-0x801EF2E8 | 476 | 0x137 | 336 `FirePole` |
| 0x13C | 0x801EF2E8-0x801EF92C | 1,604 | 0x138 `Beacon` |  |
| 0x132 | 0x801EF92C-0x801EFB8C | 608 | 0x12E `KT_Torch` | 327 `KT_Torch` |
| 0x13F | 0x801F2BE0-0x801F3AC4 | 3,812 | 0x13B `AreaFXEmit` | 340 `AreaFXEmit` |
| 0x141 | 0x801F3AC4-0x801F40D8 | 1,556 | 0x13D `LaserEmitter` | 342 `LaserEmitter` |
| 0x13D | 0x801F40D8-0x801F4738 | 1,632 | 0x139 `LFXEmitter` | 338 `LFXEmitter` |
| 0x138 | 0x801F4738-0x801F4A44 | 780 | 0x134 `EnvEmitter` | 333 `EnvEmitter` |
| 0x13E | 0x801F607C-0x801F619C | 288 | 0x13A `LaserTurretShie` | 339 `CFProjectileFra` |
| 0x140 | 0x801F619C-0x801F643C | 672 | 0x13C `DoorOpen` | 341 `DoorOpen` |
| 0x142 | 0x801F643C-0x801F6670 | 564 | 0x13E `CF_DoorLight` | 343 `CF_DoorLight` |
| 0x145 | 0x801F6B80-0x801F6C04 | 132 | 0x144 `animator` | 346 `animator` |
| 0x146 | 0x801F6C04-0x801F6F70 | 876 | 0x145 `texscroll2` |  |
| 0x147 | 0x801F6F70-0x801F7098 | 296 | 0x146 `texscroll` |  |
| 0x148 | 0x801F7098-0x801F781C | 1,924 | 0x147 `WaveAnimator` |  |
| 0x14B | 0x801F8B80-0x801F8EB4 | 820 | 0x14A `CrackAnimator` |  |
| 0x14C | 0x801F8EB4-0x801F91CC | 792 | 0x14B `HitAnimator` | 353 `HitAnimator` |
| 0x14D | 0x801F91CC-0x801F9390 | 452 | 0x14C `VisAnimator` | 354 `VisAnimator` |
| 0x14E | 0x801F9390-0x801F981C | 1,164 | 0x14D `WallAnimator` |  |
| 0x14F | 0x801F981C-0x801FAFC4 | 6,056 | 0x14E `XYZAnimator` | 356 `XYZAnimator` |
| 0x150 | 0x801FAFC4-0x801FB290 | 716 | 0x14F `ExplodeAnimator` | 357 `ExplodeAnimator` |
| 0x151 | 0x801FB290-0x801FBFC4 | 3,380 | 0x150 `DIMBossIceSmash` | 358 `DIMBossIceSmash` |
| 0x152 | 0x801FBFC4-0x801FC4EC | 1,320 | 0x151 | 359 |
| 0x153 | 0x801FC4EC-0x801FD0FC | 3,088 | 0x152 `TDtextureCreato` | 360 `TDtextureCreato` |
| 0x154 | 0x801FD0FC-0x801FD3D8 | 732 | 0x153 `TexFrameAnimato` | 361 `TexFrameAnimato` |
| 0x155 | 0x801FD3D8-0x801FD824 | 1,100 | 0x154 `PortalTexAnimat` |  |
| 0x144 | 0x801FD824-0x801FDD40 | 1,308 | no counterpart identified | 345 `WaterFallSpray` |
| 0x16C | 0x80200EA8-0x80200F80 | 216 | no counterpart identified | 385 |
| 0x159 | 0x80200F80-0x8020133C | 956 | 0x159 `CloudPrisonCont` |  |
| 0x15A | 0x8020133C-0x802020B0 | 3,444 | no counterpart identified |  |
| 0x15B | 0x802020B0-0x802025D0 | 1,312 | no counterpart identified | 368 |
| 0x15E | 0x802053B0-0x802057FC | 1,100 | 0x15E `CFPowerBase` | 371 `CFPowerBase` |
| 0x163 | 0x80208168-0x80208744 | 1,500 | 0x163 `CFPrisonUncle` | 376 `CFPrisonUncle` |
| 0x164 | 0x80208744-0x802087A4 | 96 | no counterpart identified |  |
| 0x165 | 0x802087A4-0x80208820 | 124 | no counterpart identified | 378 `CFScalesGalleon` |
| 0x166 | 0x80208820-0x802088B8 | 152 | no counterpart identified | 379 `CF_ObjCreator` |
| 0x168 | 0x8020AD24-0x8020AEA8 | 388 | no counterpart identified |  |
| 0x169 | 0x8020AEA8-0x8020AF78 | 208 | no counterpart identified |  |
| 0x16A | 0x8020AF78-0x8020B098 | 288 | 0x16A `CFPerch` | 383 `CFPerch` |
| 0x16B | 0x8020B098-0x8020B3C8 | 816 | 0x16B `CFPrisonCage` | 384 `CFPrisonCage` |
| 0x16E | 0x8020B72C-0x8020B96C | 576 | 0x16E `SpiritDoorSpiri` | 387 `CFBigDoorSwitch` |
| 0x170 | 0x8020D238-0x8020D6AC | 1,140 | 0x170 `CFBlastedRoof` |  |
| 0x172 | 0x8020E424-0x8020E4E0 | 188 | no counterpart identified |  |
| 0x174 | 0x8020F0D0-0x8020F464 | 916 | 0x174 `CFSlideDoor1` | 393 `CFSlideDoor1` |
| 0x175 | 0x8020F464-0x8020F824 | 960 | no counterpart identified | 394 `CFTreasureDoor` |
| 0x176 | 0x8020F824-0x8020FA50 | 556 | 0x176 `CFAttractor` | 395 `CFAttractor` |
| 0x177 | 0x80211370-0x80211D84 | 2,580 | no counterpart identified |  |
| 0x179 | 0x80211D84-0x80211F30 | 428 | 0x179 `CFMagicWall` | 398 `CFMagicWall` |
| 0x17A | 0x80211F30-0x80212368 | 1,080 | no counterpart identified | 399 `CFTreasureChest` |
| 0x17B | 0x80212368-0x80212D48 | 2,528 | 0x17B `CFLevelControl` |  |
| 0x17F | 0x80214D34-0x8021593C | 3,080 | 0x17F `CFbrokenGratepi` | 404 `CFWallPieaces` |
| 0x180 | 0x8021593C-0x80215EA0 | 1,380 | no counterpart identified | 405 `CF_Lamp` |
| 0x181 | 0x80215EA0-0x80216064 | 452 | no counterpart identified |  |
| 0x182 | 0x80216064-0x80216418 | 948 | no counterpart identified |  |
| 0x1A1 | 0x80219D38-0x80219D64 | 44 | no counterpart identified |  |
| 0x1A2 | 0x80219D64-0x80219E20 | 188 | no counterpart identified |  |
| 0x1A5 | 0x8021A924-0x8021AC88 | 868 | 0x1A7 `MoonSeedBush` | 442 `MMP_moonseedbus` |
| 0x1A7 | 0x8021BF40-0x8021C424 | 1,252 | 0x1A9 `MMP_trenchFX` | 444 `MMP_trenchFX` |
| 0x1AA | 0x8021C5A4-0x8021CB7C | 1,496 | no counterpart identified | 447 `CCguardgiving` |
| 0x1AC | 0x8021D6D4-0x8021D98C | 696 | no counterpart identified | 449 `CClightfoot` |
| 0x1AD | 0x8021D98C-0x8021DB50 | 452 | no counterpart identified | 450 `CCspellpage` |
| 0x1AE | 0x8021DB50-0x8021DE24 | 724 | no counterpart identified | 451 `CCbeacon` |
| 0x1B0 | 0x8021DE24-0x8021E03C | 536 | no counterpart identified | 453 `CCfirecrystalin` |
| 0x1AF | 0x8021E03C-0x8021E594 | 1,368 | no counterpart identified | 452 `CCfirecrystal` |
| 0x1B1 | 0x8021E594-0x8021E9F4 | 1,120 | no counterpart identified |  |
| 0x1B3 | 0x8021EF7C-0x8021F134 | 440 | no counterpart identified | 456 `CCfloor` |
| 0x1B4 | 0x8021F134-0x8021FF60 | 3,628 | no counterpart identified | 457 `CCkrazoabright` |
| 0x1B5 | 0x8021FF60-0x80220134 | 468 | no counterpart identified | 458 `CCkrazoaBits` |
| 0x1B6 | 0x80220134-0x80220508 | 980 | no counterpart identified | 459 `CCkrazoaTablet` |
| 0x1B7 | 0x80220508-0x8022077C | 628 | no counterpart identified | 460 `CClevcontrol` |
| 0x1B9 | 0x80221B1C-0x80221DB8 | 668 | no counterpart identified | 462 `CCcannonSwitch` |
| 0x1BC | 0x80221F70-0x80222020 | 176 | no counterpart identified | 465 `CCdockdoor1` |
| 0x1BD | 0x80222020-0x80222214 | 500 | no counterpart identified |  |
| 0x183 | 0x8022297C-0x80223288 | 2,316 | 0x183 `IMIceMountain` | 408 `IMIceMountain` |
| 0x185 | 0x80223A44-0x80223FDC | 1,432 | 0x185 `DIMMagicLight` | 410 `DIMMagicLight` |
| 0x186 | 0x80223FDC-0x8022492C | 2,384 | 0x186 | 411 `GPSharpClaw` |
| 0x187 | 0x8022492C-0x802249B0 | 132 | 0x187 `IMIcePillar` |  |
| 0x189 | 0x80224E58-0x80225320 | 1,224 | 0x189 `IMSpaceThruster` | 414 `IMSpaceThruster` |
| 0x18A | 0x80225320-0x802254E0 | 448 | 0x18A `IMSpaceRing` | 415 `IMSpaceRing` |
| 0x18B | 0x802254E0-0x8022585C | 892 | 0x18B `IMSpaceRingGen` | 416 `IMSpaceRingGen` |
| 0x201 | 0x80226240-0x802266B8 | 1,144 | 0x1EB `DIMLavaBallGene` | 530 `DIMLavaBallGene` |
| 0x204 | 0x80227278-0x80227464 | 492 | 0x1EE `DIMSnowBallGene` | 533 `DIMSnowBallGene` |
| 0x205 | 0x80227464-0x8022765C | 504 | 0x1EF `DIMGate` | 534 `DIMGate` |
| 0x206 | 0x8022765C-0x80227958 | 764 | no counterpart identified | 535 `DIMIceWall` |
| 0x20A | 0x80229714-0x80229A08 | 756 | 0x1F4 `DIMBridgeCogMai` | 539 `DIMBridgeCogMai` |
| 0x20B | 0x80229A08-0x80229CA4 | 668 | 0x1F5 `DIMDismountPoin` | 540 `DIMDismountPoin` |
| 0x210 | 0x8022A2F0-0x8022AB34 | 2,116 | 0x1FA | 545 `DIMTent` |
| 0x20E | 0x8022AB34-0x8022B100 | 1,484 | 0x1F8 `DIMMagicBridge` | 543 `DIMMagicBridge` |
| 0x211 | 0x8022B310-0x8022B408 | 248 | 0x1FB |  |
| 0x218 | 0x8022C564-0x8022CA1C | 1,208 | 0x204 `DIM2PathGenerat` | 557 `DIM2PathGenerat` |
| 0x219 | 0x8022CA1C-0x8022D080 | 1,636 | 0x205 `DIM2PrisonMammo` | 558 `DIM2PrisonMammo` |
| 0x21C | 0x8022DA0C-0x8022DE48 | 1,084 | 0x208 `DIM2IceFloe1` | 561 `DIM2IceFloe` |
| 0x21E | 0x8022E2DC-0x8022E60C | 816 | 0x20A `DIM2LavaControl` | 563 `DIM2LavaControl` |
| 0x21F | 0x8022E60C-0x8022EB78 | 1,388 | 0x20B | 564 `DIM2Crystal` |
| 0x221 | 0x8023241C-0x80232538 | 284 | 0x20D `DIM_BossGut` |  |
| 0x223 | 0x8023366C-0x8023403C | 2,512 | 0x20F `DIM_BossGutSpik` | 568 `DIM_BossGutSpik` |
| 0x224 | 0x80234730-0x80234948 | 536 | 0x210 `MAGICMaker` | 569 `MAGICMaker` |
| 0x226 | 0x80234948-0x80234B9C | 596 | 0x212 `DIMbosscrackpar` | 571 `DIMbosscrackpar` |
| 0x227 | 0x80234B9C-0x80234F50 | 948 | 0x213 `DIMbossfiregrat` |  |
| 0x18D | 0x80234F50-0x802351CC | 636 | 0x18F `CCriverflow` | 418 `DFriverflow` |
| 0x18E | 0x802351CC-0x802353EC | 544 | no counterpart identified | 419 `DFdockpoint` |
| 0x18F | 0x802353EC-0x80237154 | 7,528 | 0x191 `DFropenode` | 420 `DFropenode` |
| 0x194 | 0x80238AC8-0x80238CA8 | 480 | no counterpart identified | 425 `DFbarrelcreator` |
| 0x195 | 0x80238CA8-0x80238DA8 | 256 | no counterpart identified | 426 `DFcavedoor` |
| 0x196 | 0x80238DA8-0x80239100 | 856 | no counterpart identified | 427 `DFlevelcontrol` |
| 0x198 | 0x8023A89C-0x8023AD6C | 1,232 | no counterpart identified | 429 `DFSH_Door1Speci` |
| 0x199 | 0x8023AD6C-0x8023AFD0 | 612 | 0x19B `DFSH_Door2Speci` | 430 `DFSH_Door` |
| 0x19C | 0x8023B704-0x8023C688 | 3,972 | 0x19E `DFSH_Shrine` | 433 `DFSH_Shrine` |
| 0x19E | 0x8023C688-0x8023CEA8 | 2,080 | 0x1A0 `DFSH_Spirit` (by position) | 435 `DFSH_Spirit` |
| 0x1C5 | 0x80240C7C-0x80241BB8 | 3,900 | 0x1BA `GPSH_Shrine` | 472 `GPSH_Shrine` |
| 0x1CA | 0x802436A0-0x802444FC | 3,676 | 0x1BF `DBSH_Shrine` | 477 `DBSH_Shrine` |
| 0x1CC | 0x8024503C-0x802453D4 | 920 | no counterpart identified | 479 `DBSH_Force` |
| 0x1D0 | 0x80247000-0x8024744C | 1,100 | no counterpart identified | 483 `NWSH_Fire` |
| 0x1D1 | 0x8024744C-0x802476B4 | 616 | no counterpart identified | 484 `NWSH_Sacrifice` |
| 0x1D3 | 0x80247C74-0x80248B64 | 3,824 | 0x1C3 `CCSH_Shrine` | 486 `CCSH_Shrine` |
| 0x1D5 | 0x80248E94-0x80249C28 | 3,476 | 0x1C5 `WGSH_Shrine` | 488 `WGSH_Shrine` |
| 0x1DB | 0x8024B940-0x8024BE34 | 1,268 | 0x1CA `NW_tree` | 494 `NWtree` |
| 0x1DC | 0x8024BE34-0x8024BFD4 | 416 | 0x1CB `NW_geyser` | 495 `NWgeyser` |
| 0x1DF | 0x8024E234-0x8024E2D8 | 164 | 0x1CE `NW_animice1` (by position) |  |
| 0x1E0 | 0x8024E2D8-0x8024E4BC | 484 | 0x1CF `NW_ice1` | 499 `NWice` |
| 0x1E1 | 0x8024E4BC-0x8024E7A4 | 744 | 0x1D0 `NW_levcontrol` (by position) |  |
| 0x1E2 | 0x8024E7A4-0x8024E94C | 424 | 0x1D1 `SH_tricky` | 501 `SHtricky` |
| 0x1E7 | 0x80251CA0-0x80251DF4 | 340 | 0x1D6 `BombPlantingSpo` | 506 `SHplantspore` |
| 0x1EA | 0x80251DF4-0x802520AC | 696 | 0x1D9 `SH_waterlily` | 509 `SHwaterlily` |
| 0x1E8 | 0x802520AC-0x80252548 | 1,180 | 0x1D7 `SH_queenearthwa` (by position) | 507 `SHqueenearthwal` |
| 0x1EC | 0x802543D0-0x802544DC | 268 | no counterpart identified | 511 `SHboulder` |
| 0x1F0 | 0x802544DC-0x80254EE0 | 2,564 | no counterpart identified | 515 `SHswapstone` |
| 0x1EE | 0x80254EE0-0x80255010 | 304 | no counterpart identified | 513 `SHredflower` |
| 0x1ED | 0x80255010-0x802551C8 | 440 | no counterpart identified | 512 `SHLevelControl` |
| 0x1EF | 0x802551C8-0x80255384 | 444 | no counterpart identified | 514 `SHswaplift` |
| 0x1F1 | 0x80255384-0x80255934 | 1,456 | no counterpart identified |  |
| 0x1F3 | 0x80257F2C-0x8025875C | 2,096 | no counterpart identified | 517 `SC_babylightfoo` |
| 0x1FF | 0x8025DFF0-0x8025E31C | 812 | 0x1E9 `SC_paypoint` |  |
| 0x157 | 0x8025E31C-0x8025E7D8 | 1,212 | 0x157 `FEseqobject` | 364 `FEseqobject` |
| 0x156 | 0x8025E7D8-0x8025E884 | 172 | 0x156 `FElevControl` |  |
| 0x158 | 0x8025E884-0x8025E92C | 168 | 0x158 |  |
| 0x22C | 0x80262E54-0x80262FE8 | 404 | 0x217 `SB_ShipMast` | 576 `SB_ShipMast` |
| 0x22E | 0x80264310-0x80264774 | 1,124 | 0x219 `SB_FireBall` | 578 `SB_FireBall` |
| 0x231 | 0x80264DB4-0x8026555C | 1,960 | 0x21C `SB_KyteCage` | 581 `SB_KyteCage` |
| 0x232 | 0x802657A0-0x8026588C | 236 | 0x21D `SB_SeqDoor` | 582 `SB_SeqDoor` |
| 0x234 | 0x8026588C-0x80265D18 | 1,164 | no counterpart identified | 584 `SB_Debris` |
| 0x235 | 0x80265D18-0x8026616C | 1,108 | 0x21F `SB_MiniFire` | 585 `SB_MiniFire` |
| 0x236 | 0x80266B98-0x80267134 | 1,436 | 0x220 `SB_Lamp` | 586 `SB_Lamp` |
| 0x238 | 0x80267134-0x80267254 | 288 | 0x222 `DIMFlag` |  |
| 0x2CB | 0x80269330-0x80269784 | 1,108 | no counterpart identified | 767 `SPFruit` |
| 0x2D0 | 0x8026A0D0-0x8026A218 | 328 | 0x2D1 `SPitembeam` | 772 `SPitembeam` |
| 0x29F | 0x8026DE1C-0x80270724 | 10,504 | no counterpart identified | 712 `DIMSnowHorn1` |
| 0x2A2 | 0x8027D968-0x8027DAB0 | 328 | 0x2A2 `StaticCamera` | 715 `StaticCamera` |
| 0x23B | 0x8027DAB0-0x8027E6D0 | 3,104 | 0x225 `WM_ObjCreator` | 591 `WM_ObjCreator` |
| 0x23A | 0x8027E6D0-0x8027EE40 | 1,904 | 0x224 `WM_Galleon` | 590 `SB_ShipShadow` |
| 0x23C | 0x8027EE40-0x8027F0F0 | 688 | 0x226 `WM_seqobject` | 592 `WLseqobject` |
| 0x241 | 0x80280AA8-0x80280E78 | 976 | 0x22B | 597 |
| 0x23F | 0x80280E78-0x80281048 | 464 | 0x229 `WM_LaserTarget` | 595 `WL_LaserTarget` |
| 0x242 | 0x80281048-0x80281EE8 | 3,744 | 0x22C | 598 `WM_Wizard` |
| 0x244 | 0x80282248-0x802824F4 | 684 | 0x22E `WM_podiumgem` | 600 `WL_podiumgem` |
| 0x245 | 0x802824F4-0x80282870 | 892 | 0x22F `WM_podium` | 601 `WL_podium` |
| 0x247 | 0x80282DAC-0x802830D4 | 808 | 0x231 `WM_Vein` | 603 `WL_Vein` |
| 0x249 | 0x802836EC-0x80283AE0 | 1,012 | 0x233 `WM_Worm` | 605 `WL_Worm` |
| 0x24A | 0x80283AE0-0x80283F78 | 1,176 | 0x234 `WM_Wallpower` | 606 `WL_Wallpower` |
| 0x24D | 0x802858E8-0x8028612C | 2,116 | 0x237 `FireFly` (by position) | 609 `WLFireFly` |
| 0x24E | 0x8028612C-0x802865D4 | 1,192 | 0x238 `WM_spiritplace` | 610 `WL_spiritplace` |
| 0x24F | 0x802865D4-0x802873D8 | 3,588 | 0x239 `WM_seqpoint` | 611 `WL_seqpoint` |
| 0x251 | 0x80288BDC-0x80288CD8 | 252 | 0x23B `WM_SpiritSet` | 613 `WL_SpiritSet` |
| 0x252 | 0x80288CD8-0x80288FC8 | 752 | 0x23C `WM_PlanetsSun` | 614 `WM_PlanetsSun` |
| 0x254 | 0x8028A484-0x8028AB04 | 1,664 | 0x23E | 616 `WM_MovePlatform` |
| 0x255 | 0x8028AB04-0x8028AB9C | 152 | 0x23F `WM_VConsole` | 617 `WL_VConsole` |
| 0x256 | 0x8028AB9C-0x8028AF98 | 1,020 | 0x240 `WM_TransTop` | 618 `WM_TransTop` |
| 0x258 | 0x8028B780-0x8028B898 | 280 | no counterpart identified |  |
| 0x25A | 0x8028BE38-0x8028BFC8 | 400 | 0x245 | 622 `VFP_statue` |
| 0x25C | 0x8028C5A4-0x8028C954 | 944 | 0x247 `VFP_Doorlock` | 624 `VFP_Doorlock` |
| 0x262 | 0x8028ED58-0x8028F1B4 | 1,116 | 0x24D `VFP_seqpoint` | 630 `VFP_seqpoint` |
| 0x264 | 0x8028FAA0-0x8028FC04 | 356 | 0x24F `VFP_coreplathol` | 632 `VFP_coreplathol` |
| 0x265 | 0x8028FC04-0x8028FFA0 | 924 | 0x250 `VFP_PodiumPoint` | 633 `VFP_PodiumPoint` |
| 0x266 | 0x8028FFA0-0x8029027C | 732 | no counterpart identified | 634 `VFP_flamepoint` |
| 0x268 | 0x80290750-0x80290A18 | 712 | 0x253 `VFP_lavastar` | 636 `VFP_lavastar` |
| 0x26B | 0x802915FC-0x802918A4 | 680 | no counterpart identified | 657 `DB_RockFallgen` |
| 0x26D | 0x80293554-0x80293B20 | 1,484 | 0x256 `DFP_ObjCreator` |  |
| 0x26F | 0x80293E6C-0x80294238 | 972 | no counterpart identified | 661 `DBPlaceHolder` |
| 0x270 | 0x80294238-0x80295B78 | 6,464 | no counterpart identified |  |
| 0x271 | 0x80295B78-0x80295DF4 | 636 | no counterpart identified | 663 `DBlevelControl` |
| 0x272 | 0x80295DF4-0x802962E0 | 1,260 | no counterpart identified | 664 `DBFire` |
| 0x273 | 0x802962E0-0x80297004 | 3,364 | no counterpart identified | 665 `DBFireBall` |
| 0x274 | 0x80297004-0x80297D3C | 3,384 | no counterpart identified |  |
| 0x275 | 0x80297D3C-0x802982EC | 1,456 | 0x259 `DFP_seqpoint` | 667 `DBMagicBridge` |
| 0x276 | 0x802982EC-0x8029850C | 544 | 0x25B `DFP_floorbar` | 668 `DBDiamond` |
| 0x277 | 0x8029850C-0x80299BA4 | 5,784 | no counterpart identified | 669 `DBExpWall` |
| 0x278 | 0x80299BA4-0x80299CFC | 344 | no counterpart identified | 670 `DBExpbit` |
| 0x279 | 0x80299CFC-0x8029A678 | 2,428 | no counterpart identified | 671 |
| 0x27B | 0x8029AE0C-0x8029B398 | 1,420 | no counterpart identified | 673 `DBbignest` |
| 0x27C | 0x8029B398-0x8029B730 | 920 | no counterpart identified | 674 `DBwaterplant` |
| 0x27D | 0x8029B730-0x8029BEC8 | 1,944 | no counterpart identified | 675 `DBWaterCurve` |
| 0x27E | 0x8029BEC8-0x8029C2E0 | 1,048 | no counterpart identified | 676 `DBplatform` |
| 0x280 | 0x8029CFB0-0x8029D358 | 936 | no counterpart identified |  |
| 0x285 | 0x8029F634-0x8029F78C | 344 | no counterpart identified | 683 `DBSupShield` |
| 0x289 | 0x802A0D74-0x802A0F64 | 496 | no counterpart identified |  |
| 0x28B | 0x802A521C-0x802A57D0 | 1,460 | no counterpart identified | 689 `DB_FlameSwitch` |
| 0x28C | 0x802A57D0-0x802A5FCC | 2,044 | no counterpart identified |  |
| 0x28D | 0x802A5FCC-0x802A6150 | 388 | no counterpart identified | 691 `DB_FakeHorizon` |
| 0x28E | 0x802A6150-0x802A6750 | 1,536 | 0x28B `DBHoleControl1` |  |
| 0x290 | 0x802A6750-0x802A6948 | 504 | no counterpart identified |  |
| 0x291 | 0x802A6948-0x802A6A34 | 236 | no counterpart identified |  |
| 0x28F | 0x802A6A34-0x802A6B64 | 304 | no counterpart identified |  |
| 0x292 | 0x802A6B64-0x802A6BC4 | 96 | no counterpart identified |  |
| 0x293 | 0x802A6BC4-0x802A6D50 | 396 | no counterpart identified | 696 `BossDrakorFlatR` |
| 0x294 | 0x802A6D50-0x802A742C | 1,756 | no counterpart identified | 697 `BossDrakor` |
| 0x296 | 0x802A7A7C-0x802A7AC8 | 76 | no counterpart identified |  |
| 0x297 | 0x802A7AC8-0x802A7EF0 | 1,064 | no counterpart identified |  |
| 0x213 | 0x802A8F24-0x802A99AC | 2,696 | no counterpart identified |  |
| 0x2A4 | 0x802AA818-0x802AABAC | 916 | 0x2A5 `CRCloudRace` | 729 `CRCloudRace` |
| 0x2A5 | 0x802AABAC-0x802AAE70 | 708 | 0x2A6 `DrakorSpellston` |  |
| 0x29A | 0x802AF044-0x802AF85C | 2,072 | 0x299 `KT_RexFloorSwit` | 703 `KT_RexFloorSwit` |
| 0x29C | 0x802AFDF4-0x802AFF20 | 300 | 0x29B `KT_Lazerlight` |  |
| 0x29D | 0x802AFF20-0x802B0104 | 484 | 0x29C `KT_Fallingrocks` | 706 `KT_Fallingrocks` |
| 0x2B4 | 0x802B68B0-0x802B6DAC | 1,276 | no counterpart identified | 744 `DR_Chimmey` |
| 0x2BE | 0x802BC128-0x802BC4D4 | 940 | no counterpart identified | 754 `DR_SupPortal` |
| 0x2C1 | 0x802BD064-0x802BD38C | 808 | no counterpart identified |  |
| 0x2C2 | 0x802BD38C-0x802BD69C | 784 | no counterpart identified | 758 `DR_CollapseCont` |
| 0x2C4 | 0x802BDED8-0x802BE160 | 648 | no counterpart identified | 760 `DR_LightBeam` |
| 0x2C5 | 0x802BE160-0x802BE6B4 | 1,364 | no counterpart identified | 761 `DR_Platform` |
| 0x2C6 | 0x802BE6B4-0x802BE814 | 352 | no counterpart identified | 762 `DRSpecialLoader` |
| 0x2C8 | 0x802BECEC-0x802BEFA0 | 692 | 0x2C8 `DR_CloudPerch` | 764 `DR_CloudPerch` |
| 0x2C9 | 0x802BEFA0-0x802BF1C8 | 552 | no counterpart identified |  |
| 0x2E6 | 0x802BF4DC-0x802BF6D8 | 508 | no counterpart identified |  |
| 0x2E7 | 0x802BF6D8-0x802BF7AC | 212 | no counterpart identified |  |
| 0x2D1 | 0x802BF7AC-0x802BFC24 | 1,144 | 0x2D2 `WCQueenEarthWal` | 773 `WCQueenEarthWal` |
| 0x2D2 | 0x802BFC24-0x802BFF40 | 796 | 0x2D3 `WCKingEarthWalk` (by position) | 774 `WCKingEarthWalk` |
| 0x2D3 | 0x802BFF40-0x802C07D8 | 2,200 | 0x2D4 | 775 `WCTrex` |
| 0x2D4 | 0x802C07D8-0x802C0A70 | 664 | 0x2D5 `WCBouncyCrate` | 776 `WCBouncyCrate` |
| 0x2D5 | 0x802C187C-0x802C1900 | 132 | 0x2D6 |  |
| 0x2D6 | 0x802C1900-0x802C1984 | 132 | 0x2D7 `WCSabreChase` |  |
| 0x2DB | 0x802C34B4-0x802C399C | 1,256 | 0x2DC `WCTile` | 783 `WCTile` |
| 0x2DC | 0x802C40BC-0x802C4368 | 684 | 0x2DD `WCTrexStatue` | 784 `WCTrexStatue` |
| 0x2DD | 0x802C4368-0x802C49F8 | 1,680 | 0x2DE `WCInvUseObj` | 785 `WCInvUseObj` |
| 0x2DE | 0x802C49F8-0x802C4C40 | 584 | 0x2DF `WCMoonTempleLif` | 786 `WCMoonTempleLif` |
| 0x2E4 | 0x802C4C40-0x802C4F10 | 720 | 0x2E5 | 792 |
| 0x2DF | 0x802C4F10-0x802C5578 | 1,640 | 0x2E0 `WCApertureSymbo` | 787 `WCApertureSymbo` |
| 0x2E2 | 0x802C62C8-0x802C68F0 | 1,576 | 0x2E3 `WCTempleBridge` | 790 `WCTempleBridge` |
| 0x2E8 | 0x802C6D38-0x802C6ECC | 404 | no counterpart identified | 796 `AMLevelControl` |
| 0x2E9 | 0x802C6ECC-0x802C9B64 | 11,416 | no counterpart identified |  |
| 0x2EA | 0x802C9B64-0x802C9DF4 | 656 | 0x2EC `ARWArwingBomb` |  |
| 0x2EB | 0x802C9DF4-0x802CA274 | 1,152 | no counterpart identified |  |
| 0x2ED | 0x802CA654-0x802CA680 | 44 | 0x2EE |  |
| 0x2EE | 0x802CA680-0x802CA6F4 | 116 | 0x2EF `ARWBombCollect` (by position) |  |
| 0x2EF | 0x802CA6F4-0x802CA768 | 116 | 0x2F0 `WCSunRing` (by position) |  |
| 0x2F0 | 0x802CA768-0x802CA990 | 552 | 0x2F1 `ARWLevelControl` |  |
| 0x2F1 | 0x802CA990-0x802CAC54 | 708 | 0x2F2 `ARWSpeedStreak` |  |
| 0x2F2 | 0x802CAC54-0x802CAFF4 | 928 | 0x2F3 |  |
| 0x2F3 | 0x802CAFF4-0x802CB308 | 788 | 0x2F4 |  |
| 0x2F4 | 0x802CB308-0x802CB828 | 1,312 | 0x2F5 `ARWGenerator` |  |
| 0x2F9 | 0x802CD620-0x802CD7C8 | 424 | 0x2FD `LINKSnowGrass` |  |

## Libraries

MetroTRK, the debugger monitor (`metrotrk/`):

| File | Code | Size | Assert lines |
|---|---|---|---|
| `init_area.c` (ours) | 0x800034BC-0x80005434 | 8,056 |  |
| `mainloop.c` (ours) | 0x8005BD20-0x8005BE88 | 360 |  |
| `nubevent.c` (ours) | 0x8005BE88-0x8005C0E4 | 604 |  |
| `nubinit.c` (ours) | 0x8005C0E4-0x8005C278 | 404 |  |
| `msg.c` (ours) | 0x8005C278-0x8005C2A0 | 40 |  |
| `msgbuf.c` (ours) | 0x8005C2A0-0x8005CAE8 | 2,120 |  |
| `serpoll.c` (ours) | 0x8005CAE8-0x8005CCB0 | 456 |  |
| `usr_put.c` (ours) | 0x8005CCB0-0x8005CCB4 | 4 |  |
| `dispatch.c` (ours) | 0x8005CCB4-0x8005CD4C | 152 |  |
| `msghndlr.c` (ours) | 0x8005CD4C-0x8005DFB8 | 4,716 |  |
| `support.c` (ours) | 0x8005DFB8-0x8005E434 | 1,148 |  |
| `mutex_TRK.c` (ours) | 0x8005E434-0x8005E44C | 24 |  |
| `notify.c` (ours) | 0x8005E44C-0x8005E524 | 216 |  |
| `targimpl.c` (ours) | 0x8005E524-0x8005FB38 | 5,652 |  |
| `dolphin_trk.c` (ours) | 0x8005FB38-0x8005FD2C | 500 |  |
| `mpc_7xx_603e.c` (ours) | 0x8005FD2C-0x8006009C | 880 |  |
| `main_TRK.c` (ours) | 0x8006009C-0x800600EC | 80 |  |
| `dolphin_trk_glue.c` (ours) | 0x800600EC-0x80060444 | 856 |  |
| `targcont.c` (ours) | 0x80060444-0x80060478 | 52 |  |

Dolphin SDK (`dolphin/`):

| File | Code | Size | Assert lines |
|---|---|---|---|
| `PPCArch.c` (ours) | 0x80006CC0-0x80006D74 | 180 |  |
| `OS.c` | 0x80006D74-0x800075AC | 2,104 | 594-918 |
| `OSAddress.c` | 0x800075AC-0x80007714 | 360 | 44-89 |
| `OSAlarm.c` | 0x80007714-0x800080B8 | 2,468 | 214-460 |
| `OSAlloc.c` | 0x800080B8-0x800087C4 | 1,804 | 333-721 |
| `OSArena.c` | 0x800087C4-0x800088C4 | 256 | 55-75 |
| `OSAudioSystem.c` | 0x800088C4-0x80008B54 | 656 | 103-183 |
| `OSCache.c` | 0x80008B54-0x80009130 | 1,500 |  |
| `OSContext.c` (ours) | 0x80009130-0x80009968 | 2,104 |  |
| `OSError.c` | 0x80009968-0x80009D38 | 976 | 143-143 |
| `OSExi.c` | 0x80009D38-0x8000B27C | 5,444 | 277-1094 |
| `OSFont.c` (ours) | 0x8000B27C-0x8000B2F8 | 124 |  |
| `OSInterrupt.c` | 0x8000B2F8-0x8000BDA0 | 2,728 | 392-416 |
| `OSLink.c` (ours) | 0x8000BDA0-0x8000BDC4 | 36 |  |
| `OSMutex.c` | 0x8000BDC4-0x8000BE68 | 164 | 229-229 |
| `OSReset.c` | 0x8000BE68-0x8000BFA0 | 312 | 118-118 |
| `OSRtc.c` | 0x8000BFA0-0x8000C538 | 1,432 | 240-354 |
| `OSSerial.c` | 0x8000C538-0x8000CFBC | 2,692 | 226-615 |
| `OSStopwatch.c` (ours) | 0x8000CFBC-0x8000D198 | 476 |  |
| `OSSync.c` (ours) | 0x8000D198-0x8000D228 | 144 |  |
| `OSThread.c` | 0x8000D228-0x8000E4A0 | 4,728 | 282-1193 |
| `OSTime.c` (ours) | 0x8000E4A0-0x8000E518 | 120 |  |
| `uart_console_io.c` (ours) | 0x8000E518-0x8000E78C | 628 |  |
| `__ppc_eabi_init.c` (ours) | 0x8000E78C-0x8000E818 | 140 |  |
| `db.c` (ours) | 0x8000E818-0x8000E938 | 288 |  |
| `mtx.c` | 0x8000E938-0x8000FA60 | 4,392 | 161-1826 |
| `mtx44.c` | 0x8000FA60-0x8000FD58 | 760 | 147-222 |
| `vec.c` | 0x8000FD58-0x80010458 | 1,792 | 87-529 |
| `mtxvec.c` | 0x80010458-0x800108C0 | 1,128 | 57-316 |
| `dvdlow.c` | 0x800108C0-0x80010FF8 | 1,848 | 323-604 |
| `dvdfs.c` | 0x80010FF8-0x80011D40 | 3,400 | 294-1175 |
| `dvd.c` | 0x80011D40-0x80013F4C | 8,716 | 537-3035 |
| `dvdqueue.c` | 0x80013F4C-0x80014258 | 780 | 84-84 |
| `fstload.c` (ours) | 0x80014258-0x800144C4 | 620 |  |
| `vi.c` | 0x800144C4-0x80016230 | 7,532 | 698-2061 |
| `initphilips.c` (ours) | 0x80016230-0x80016610 | 992 |  |
| `i2c.c` (ours) | 0x80016610-0x80016AD0 | 1,216 |  |
| `Padclamp.c` (ours) | 0x80016AD0-0x80016CE4 | 532 |  |
| `Pad.c` | 0x80016CE4-0x8001885C | 7,032 | 452-1420 |
| `ai.c` | 0x8001885C-0x80019448 | 3,052 | 302-1092 |
| `ar.c` | 0x80019448-0x80019F20 | 2,776 | 328-946 |
| `arq.c` | 0x80019F20-0x8001A3D0 | 1,200 | 425-430 |
| `dsp.c` | 0x8001A3D0-0x8001A5C8 | 504 | 542-542 |
| `dsp_task.c` | 0x8001A5C8-0x8001AFFC | 2,612 | 138-808 |
| `GXInit.c` | 0x8001AFFC-0x8001C334 | 4,920 | 754-907 |
| `GXFifo.c` | 0x8001C334-0x8001D29C | 3,944 | 346-1247 |
| `GXAttr.c` | 0x8001D29C-0x8001F930 | 9,876 | 168-1053 |
| `GXMisc.c` | 0x8001F930-0x800204CC | 2,972 | 240-753 |
| `GXGeometry.c` | 0x800204CC-0x80020C18 | 1,868 | 343-588 |
| `GXFrameBuf.c` | 0x80020C18-0x80022BE4 | 8,140 | 953-1627 |
| `GXLight.c` | 0x80022BE4-0x800258AC | 11,464 | 98-784 |
| `GXTexture.c` | 0x800258AC-0x80027EEC | 9,792 | 388-1853 |
| `GXBump.c` | 0x80027EEC-0x80028FAC | 4,288 | 127-622 |
| `GXTev.c` | 0x80028FAC-0x8002A9E0 | 6,708 | 114-820 |
| `GXPixel.c` | 0x8002A9E0-0x8002BC90 | 4,784 | 110-538 |
| `GXDraw.c` | 0x8002BC90-0x8002C490 | 2,048 | 316-316 |
| `GXStubs.c` (ours) | 0x8002C490-0x8002C494 | 4 |  |
| `GXDisplayList.c` | 0x8002C494-0x8002C7F0 | 860 | 124-239 |
| `GXVert.c` (ours) | 0x8002C7F0-0x8002C8C4 | 212 |  |
| `GXTransform.c` | 0x8002C8C4-0x80030114 | 14,416 | 205-1051 |
| `GXVerify.c` (ours) | 0x80030114-0x80030274 | 352 |  |
| `GXVerifXF.c` (ours) | 0x80030274-0x800333B8 | 12,612 |  |
| `GXVerifRAS.c` (ours) | 0x800333B8-0x80036BB0 | 14,328 |  |
| `GXSave.c` (ours) | 0x80036BB0-0x800379DC | 3,628 |  |
| `GXPerf.c` | 0x800379DC-0x80037E58 | 1,148 | 802-1161 |
| `perf.c` | 0x80037E58-0x80038E58 | 4,096 | 331-874 |
| `perfdraw.c` (ours) | 0x80038E58-0x8003B08C | 8,756 |  |
| `CARDBios.c` | 0x8003B08C-0x8003C6B4 | 5,672 | 182-1109 |
| `CARDUnlock.c` | 0x8003C6B4-0x8003D088 | 2,516 | 209-532 |
| `CARDRdwr.c` | 0x8003D088-0x8003D3E8 | 864 | 88-150 |
| `CARDBlock.c` | 0x8003D3E8-0x8003D960 | 1,400 | 57-295 |
| `CARDDir.c` | 0x8003D960-0x8003DC7C | 796 | 54-173 |
| `CARDCheck.c` | 0x8003DC7C-0x8003E854 | 3,032 | 68-372 |
| `CARDMount.c` | 0x8003E854-0x8003EFF8 | 1,956 | 254-594 |
| `CARDFormat.c` | 0x8003EFF8-0x8003F4DC | 1,252 | 121-154 |
| `CARDOpen.c` | 0x8003F4DC-0x8003F9D4 | 1,272 | 220-327 |
| `CARDCreate.c` | 0x8003F9D4-0x8003FE74 | 1,184 | 102-177 |
| `CARDRead.c` | 0x8003FE74-0x80040560 | 1,772 | 87-242 |
| `CARDWrite.c` | 0x80040560-0x80040A30 | 1,232 | 125-209 |
| `CARDDelete.c` | 0x80040A30-0x80040C98 | 616 | 120-121 |
| `CARDStat.c` | 0x80040C98-0x80040F48 | 688 | 151-152 |
| `CARDRename.c` | 0x80040F48-0x8004124C | 772 | 73-75 |
| `amcnotstub.c` (ours) | 0x8004124C-0x80041254 | 8 |  |
| `odemustubs.c` (ours) | 0x80041254-0x80041284 | 48 |  |
| `seq.c` | 0x80041284-0x80043BB4 | 10,544 | 999-1151 |
| `synth.c` | 0x80043BB4-0x80046CE4 | 12,592 | 2046-2046 |
| `seq_api.c` | 0x80046CE4-0x80046F7C | 664 | 124-248 |
| `snd_synthapi.c` | 0x80046F7C-0x800477E0 | 2,148 | 38-621 |
| `stream.c` (ours) | 0x800477E0-0x80047FE8 | 2,056 |  |
| `synthdata.c` | 0x80047FE8-0x800495A0 | 5,560 | 519-519 |
| `synthmacros.c` | 0x800495A0-0x8004E008 | 19,048 | 3141-3318 |

MusyX, the sound library (`musyx/`):

| File | Code | Size | Assert lines |
|---|---|---|---|
| `synthvoice.c` | 0x8004E008-0x8004F238 | 4,656 | 628-628 |
| `synth_ac.c` (ours) | 0x8004F238-0x8004F394 | 348 |  |
| `synth_adsr.c` (ours) | 0x8004F394-0x8004FAB4 | 1,824 |  |
| `s_data.c` | 0x8004FAB4-0x80050340 | 2,188 | 367-463 |
| `hw_dspctrl.c` | 0x80050340-0x800534F0 | 12,720 | 1033-1566 |
| `hw_volconv.c` (ours) | 0x800534F0-0x80053C5C | 1,900 |  |
| `snd3d.c` (ours) | 0x80053C5C-0x800553D4 | 6,008 |  |
| `snd_init.c` | 0x800553D4-0x8005560C | 568 | 110-111 |
| `snd_math.c` (ours) | 0x8005560C-0x80055744 | 312 |  |
| `snd_midictrl.c` | 0x80055744-0x80057590 | 7,756 | 67-77 |
| `snd_service.c` (ours) | 0x80057590-0x80057744 | 436 |  |
| `hardware.c` | 0x80057744-0x80058944 | 4,608 | 924-924 |
| `hw_aramdma.c` | 0x80058944-0x80058E64 | 1,312 | 129-386 |
| `hw_dolphin.c` | 0x80058E64-0x80059360 | 1,276 | 321-321 |
| `hw_memory.c` (ours) | 0x80059360-0x800593C4 | 100 |  |
| `reverb_fx.c` | 0x800593C4-0x800594A0 | 220 | 34-34 |
| `reverb.c` (ours) | 0x800594A0-0x8005A098 | 3,064 |  |
| `chorus_fx.c` | 0x8005A098-0x8005A858 | 1,984 | 973-973 |
| `AmcExi.c` | 0x8005A858-0x8005AE10 | 1,464 | 140-392 |

Compiler runtime (`runtime/`):

| File | Code | Size | Assert lines |
|---|---|---|---|
| `__start.c` (ours) | 0x80003100-0x80003378 | 632 |  |
| `__mem.c` (ours) | 0x80003378-0x800034BC | 324 |  |
| `__va_arg.c` (ours) | 0x8005B46C-0x8005B560 | 244 |  |
| `global_destructor_chain.c` (ours) | 0x8005B560-0x8005B5A8 | 72 |  |
| `NMWException.cp` (ours) | 0x8005B5A8-0x8005B618 | 112 |  |
| `runtime.c` (ours) | 0x8005B618-0x8005BCA4 | 1,676 |  |

C library (`msl/`):

| File | Code | Size | Assert lines |
|---|---|---|---|
| `abort_exit.c` (ours) | 0x80060478-0x80060584 | 268 |  |
| `ansi_fp.c` (ours) | 0x80060584-0x80060938 | 948 |  |
| `buffer_io.c` (ours) | 0x80060938-0x80060A38 | 256 |  |
| `critical_regions.ppc_eabi.c` (ours) | 0x80060A38-0x80060A3C | 4 |  |
| `ctype.c` (ours) | 0x80060A3C-0x80060A64 | 40 |  |
| `direct_io.c` (ours) | 0x80060A64-0x80060D40 | 732 |  |
| `mbstring.c` (ours) | 0x80060D40-0x80060D7C | 60 |  |
| `mem.c` (ours) | 0x80060D7C-0x80060DEC | 112 |  |
| `mem_funcs.c` (ours) | 0x80060DEC-0x800611A4 | 952 |  |
| `misc_io.c` (ours) | 0x800611A4-0x800611A8 | 4 |  |
| `printf.c` (ours) | 0x800611A8-0x80062C78 | 6,864 |  |
| `rand.c` (ours) | 0x80062C78-0x80062CA4 | 44 |  |
| `string.c` (ours) | 0x80062CA4-0x80062FE8 | 836 |  |
| `uart_console_io.c` (ours) | 0x80062FE8-0x80063168 | 384 |  |
| `wchar_io.c` (ours) | 0x80063168-0x800631E8 | 128 |  |
| `s_frexp.c` (ours) | 0x800631E8-0x80063284 | 156 |  |
| `floorf.c` (ours) | 0x80063284-0x8006332C | 168 |  |
| `trigf.c` (ours) | 0x8006332C-0x80063718 | 1,004 |  |
| `powf.c` (ours) | 0x80063718-0x80063E94 | 1,916 |  |
