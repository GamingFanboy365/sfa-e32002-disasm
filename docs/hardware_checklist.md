# GameCube hardware checklist

For any homebrew project: things that work in Dolphin and fail on a real GameCube, and how to find out why. Copy this file into other projects freely (CC0).

How each point is known: **[console]** seen on a real GameCube (NTSC, Action Replay disc, Swiss, SD card adapter in slot B), **[manual]** from the
[IBM 750CX manual](https://datasheets.chipdb.org/IBM/PowerPC/750/750cx_um3-17-05.pdf), a close relative of the GameCube's processor, **[source]** read in the [source of Swiss](https://github.com/emukidid/swiss-gc),
**[emulator]** only seen or tried in Dolphin, **[rule]** good practice, not tested here.

## Before the first try on a console

- [ ] **The program reports its own start.** Draw a coloured bar for each step straight to the video hardware, without a library (one small file with no other needs).
      A photo then shows where it stopped. This found our first hang in one try. **[console]**
- [ ] **The processor set-up follows the manual.** Turn off power management (`HID0[DPM]`) before the L2 cache is reset, have interrupts off, and put a limit on the wait. **[manual]** Our program hung with the
      start code of libogc and ran with our own. **[console]** Which detail made the difference is not proven yet
- [ ] **Running caches are left alone** where possible. A retail game from 2001 that was read for comparison only turns on what is off, and resets the L2 only if it was off.
      It empties just the instruction cache, while it is on
- [ ] **Everything is written back before a jump.** `dcbf` on all code and data that was loaded or unpacked, then `sync`, `icbi`, `sync`, `isync`. Start code may empty the caches without saving them. **[manual]**
- [ ] **L1 is emptied while it is on.** The bits `ICFI` and `DCFI` in `HID0` do nothing while the cache is off. **[manual]**
- [ ] **No wait without a limit** for a disc, card, sound chip, graphics chip or interrupt. Show a message instead. **[rule]**
- [ ] **A crash screen** with registers and call chain, readable from a photo, set up before anything else. **[rule]**
- [ ] **Tested through a loader**, not only started directly by Dolphin: with junk in memory, the video already on and a strange command line. **[rule]**
- [ ] **Tested with Dolphin's MMU and data cache emulation on.** It finds some mistakes, not all: it has no L2 cache and no cost for cache misses. **[console]**

## Changed or rebuilt games, started from a loader

From the rebuilt E3 2001 version of Star Fox Adventures. It stopped after the logos on the console, never in Dolphin, and works since the first point was corrected.

- [ ] **No function reads a register that nobody has set.** A routine of the original game that unpacks files never set its bit counter, r7, to 0. In Dolphin it always was 0 by chance.
      Look at routines written by hand in assembly first. **[console]**
- [ ] **The loader may replace functions of the game.** Swiss puts in its own `memcpy`, among others. The one in r1695 and r1788 leaves copied data in r5 to r12, the one in r1913 does not touch r7. **[source]**
      Code that relies on what is left in such a register after a call breaks.
- [ ] **Tested with junk in the registers.** In Dolphin, let `memcpy`, the memory functions and `OSRestoreInterrupts` leave random values in r5 to r12, CTR, XER, CR0, CR1 and CR5 to CR7, and the memory
      functions also in f0 to f13. The game must still run. **[emulator]**
- [ ] **A new start order is a new test.** The original order can hide a mistake that a shortcut to the menu brings out. **[console]**
- [ ] **The disc number is not that of a known game with another size,** or the image has its own `opening.bnr`. Otherwise Swiss says "File is a bad dump" and asks for NKit, which does not help. **[console]** **[source]**
- [ ] **The disc header has the true length** (0x434 and 0x438). **[source]**
- [ ] **The player knows about a second `.dol` on the disc.** Swiss asks which one to start; B starts the normal one. **[source]**
- [ ] **The game says by itself where it stopped.** Four lines with the program address, its callers and the error, written into the finished picture from the interrupt of the picture change, also work when the game
      hangs. They come up after an error or ten seconds without a new picture. One photo was enough to find the cause. **[console]**
- [ ] **The crash screen of the original game is not trusted.** Ours failed itself, so the screen just stayed black. **[emulator]**
- [ ] **The fault is repeated in Dolphin before it is corrected,** with the same address and the same callers. Then the correction can be tested without a console.
- [ ] **It runs with less memory and from a slow medium:** 128 to 512 KB less, because loaders keep some for themselves, and 1 MB per second. **[emulator]**

## Memory

- [ ] **Whole words only through the uncached address `0xC0000000`.** Writing one byte into `11223344` gave `FFAAFFFF`; Dolphin gives the expected `11AA3344`. **[console]**
- [ ] **Flush before writing uncached.** Old lines in the cache land on top of the new data later. **[rule]**
- [ ] **Flush before hardware reads memory, invalidate before the CPU reads what hardware wrote.** Buffers aligned to 32 bytes, a multiple of 32 bytes long. **[rule]**
- [ ] **No float or double from an odd address.** `lfs` and `lfd` off by one byte cause an exception; Dolphin lets them pass. `lfd` off by 4 bytes works, and so do unaligned integers. **[console]**
- [ ] **Memory is set before use.** After Swiss nearly all of it was zero **[console]**, but other loaders may leave data.
      A retail game that was read for comparison fills its free memory with zeros at the start
- [ ] **A program in a `.gcm` finds its own image on the SD card.** Swiss starts such a file (it reads the banner `opening.bnr` too), but we do not rely on a loader's stand-in for the disc drive: ours looks for
      the image by its header and reads its data from the card directly. **[console]**
- [ ] **The command line is not trusted.** Swiss passed 18 zero bytes instead of a path. **[console]**

## SD card adapters

- [ ] **Every block is checked with its CRC.** DMA reads gave wrong data on our adapter and are fine in Dolphin. Copying by the CPU was right. **[console]**
- [ ] **The block length is set to 512 (command 16) before own reads.** After `sdgecko_initIO` of libogc a card up to 2 GB gives blocks of 64 bytes, and every checksum is wrong. SDHC cards
      do not care, so a test with a newer card does not find it. With command 16 before every read, the same 2 GB card in slot B, which had failed on every sector, was read. **[console]**
- [ ] **Data is checked in pieces when it is loaded,** not all at the start. A list with a checksum for each 4 KB, made with the image, finds a damaged copy without a wait. Our first start read all 64 MB,
      about 35 seconds, and the player asked why. With the pieces the game starts at once and plays normally. **[console]** That a damaged piece is found was only tried in Dolphin.
- [ ] **A long read shows its progress.** Checking a 64 MB file takes about half a minute. With a count on the screen the tester sees that it works and does not switch off. **[console]**
- [ ] **There is a second way to read,** for example the library's reader, when the own one fails. **[rule]**
- [ ] **The real program is tested, not only a test program.** Our hardware test passed because it did one step more than the game, by chance. **[console]**
- [ ] **All three places are searched:** slot A, slot B and Serial Port 2 under the console. Tell the player which is which. **[console]**
- [ ] **Saves have a second place.** Our game once did not see the memory card in slot A. Saving on the SD card worked: two files written in turn, each with a number
      and a check sum, so that a power cut leaves the older one whole. **[console]**
- [ ] **Data can be normal files of the disc image.** The program reads the image's own file table and finds its files by name, also when the image lies on an SD card. **[console]**
- [ ] **Reads are large and few,** and planned: 512 bytes took 1.6 ms, 4 KB 3.1 ms, 32 KB 15.7 ms, about 2.2 MB/s at best, with the CPU busy for most of it. **[console]**
- [ ] **A slow or missing card** gives a message and another try, never half-loaded data. **[rule]**

## Memory card and controller

- [ ] **The save file has its own pictures.** Loaders such as Swiss show `opening.bnr` of the disc image, but the console's memory card screen shows the banner (96x32) and icon (32x32) stored in the save file.
      The logo has to go into both. **[console]**
- [ ] **The pictures have a block of their own** in the save file, apart from the saves. Then they can be changed later without a risk for the saves.
      Ours were replaced in a file that was already on the card, and the memory card screen shows the new ones. **[console]**
- [ ] **Two copies of a save, written in turn,** each with a number and a check sum, one block each. Saving with libogc's `CARD_` functions works. **[console]**
- [ ] **Rumble** with `PAD_ControlMotor` works; the motor is in the controller, so nothing has to be plugged in. **[console]**
- [ ] **The C stick is analog.** For a camera made for four buttons, the distance of the stick can set the speed. It feels right. **[console]**

## Graphics

- [ ] **Depth is cleared by the chip's own clear,** a copy with clear on (`GX_CopyDisp` or `GX_CopyTex`), not by drawing a rectangle at the far end of the depth range (z = w). Dolphin draws such a rectangle;
      on our console the old depths stayed. Models and textures were missing or broken, the picture was black with noisy stripes. The chip's clear fixed it. **[console]**
- [ ] **Picture and depth memory are cleared once at the start.** They hold noise after power on, in Dolphin they do not. **[console]**
- [ ] **To test for this in Dolphin,** fill the depth buffer with noise at the start (a rectangle with a Z texture). The picture must still be right.
- [ ] **The command buffer is flushed after it was cleared.** `memset` leaves zeros in the cache; they can be written to memory later, over drawing commands. The same holds for every buffer that only the
      chip writes to. **[rule]**
- [ ] **Set-up that never changes is sent again for every picture,** so that one lost command cannot spoil the rest. **[rule]**
- [ ] **Every draw has a colour channel or a texture coordinate.** The [description of the library](https://libogc.devkitpro.org/gx_8h.html) asks for at least one of them. Plain rectangles are easily drawn with neither. **[emulator]**
- [ ] **Every texture unit has its own cache area** (`GX_SetTexRegionCallback`). libogc gives out eight areas in turn, so textures of one draw can get the same one. We do not know yet whether that does harm. **[rule]**
- [ ] **The hardware test draws what the program draws:** textures, 3D with perspective, decimal positions. Ours had only flat squares and passed, and then models and textures of the game were wrong on the
      console. **[console]**
- [ ] **The program can save pictures of its own video buffer** and its log to the card. Two such pictures led to the cause above in one try. Switch it off when all is well: each one stops the sound for a moment. **[console]**

## Speed

Speed in Dolphin says little about a console. Measured there: **[console]**

| | Console | Dolphin |
| --- | --- | --- |
| Load from L1 / L2 / memory | 2 / 11 / 49 clocks | 2 clocks for all |
| Copy memory | 141 MB/s | 707 MB/s |
| Read memory | 313 MB/s | 2595 MB/s |
| ARAM | 64 to 67 MB/s | 63 MB/s |

- [ ] **Cache misses are counted** when the time for a frame is estimated: one costs as much as dozens of instructions.
- [ ] **Data is kept small and together,** and read in order.

## What the screen says

| Screen | Meaning |
| --- | --- |
| Plain green | The picture in memory is all zeros. Nothing was drawn; the program stopped early or never started |
| Bars, then nothing | It stopped in the step after the last bar |
| Black | Something was drawn or the video is off. Look for the bars |

## What to ask the tester for

1. A photo of the whole screen, and the log file from the card
2. The loader and its version, the video cable, and where the card is plugged in
3. Whether other programs start from the same card
4. For a hang: two versions that differ in one thing only

The case of Star Fox Adventures in full: [On a real GameCube](hardware.md).
