# On a real GameCube

The [rebuilt versions](reconstruction.md) are made and tested with the emulator Dolphin. This page has what is known about a real console.

## State

| Step | On a console |
| --- | --- |
| The loader Swiss accepts the image | **Yes**, since the image has its own banner and the true length, see [reconstruction.md](reconstruction.md#banner-icon-and-loaders) |
| Logos of Nintendo and Rare | **Yes** |
| Level select | **No**: it stops after the logos (December 2026). The cause is not known yet |

## The test display

```bash
python3 tools/rebuild_2001.py your_disc.iso test.iso --with hwtest
```

Four lines on every picture show what the game is doing. They are written from the interrupt of the picture change, so they go on when the game itself hangs. If the game stops, wait half a minute and take a photo.

| Line | Text | Meaning |
| --- | --- | --- |
| 1 | `T` | pictures of the television since the start, 60 in a second. If this stands still, the whole console has stopped |
| 1 | `F` | pictures finished by the game |
| 1 | `D` | state of the disc drive: 0 = nothing to do, 1 = reading, -1 = error |
| 1 | `N` | reads so far |
| 1 | `W` | seconds since the last piece of data. While `N` goes up and `W` stays near 0, the game is still loading |
| 2 | `P`, `L` | where the main program is, and where it was called from. Look the addresses up in `config/GSAJ01_E3/symbols.txt` |
| 2 | `G` | state of the graphics chip. Bit 2: has read everything, bit 3: has done everything |
| 3, 4 | addresses | the callers before that |
| 4 | `R`, `Q` | where the graphics chip reads, and how much waits for it. If both stand still and `Q` is not 0, the graphics chip has stopped |
| 4 | `ERROR` | in place of the fourth line, after an error of the processor: its number (2 = wrong address for data, 3 = for code, 5 = odd address, 6 = wrong instruction), `A` the address, `S` the reason. `P` is then the instruction that failed |

The code is `tools/rebuild/hwtest.c`.

The game has a crash screen of its own, "Please power off and on to restart the GameCube" (`crashScreenThread`, 0x80133158). In our tests in the emulator it does not come up: the address of the picture it draws into (0x803C7564) is only set by the crash screen itself, so its first write fails (**Proven** in the emulator and from the code). After an error the picture just stands still or stays black.

## What has been looked at

Dolphin forgives things that a console does not. These were tested for the way to the level select, and none of them is the cause:

| Test | Result |
| --- | --- |
| Memory full of random values or of FF at the start, not of zeros | runs |
| 128 KB and 512 KB less memory | runs |
| Slow medium: 3 and 1 MB per second | runs, but the logo of Rare stands still for a long time: 25 MB are read before the level select |
| Emulation of the MMU, and the exact but slow emulation of the processor | runs |
| All lists for the graphics chip (108,000): place, length and size of every vertex | right. One strip without a single vertex, in the stars, is in the demo of 2002 too |
| The other program of the disc, `default.dol`, started by mistake | stops at once, without the logos |

One mistake was found: plain rectangles were drawn with neither a colour channel nor a texture coordinate. The [description of the library](https://libogc.devkitpro.org/gx_8h.html) asks for at least one of them, and the game itself never does this. It came with the first briefing, so after the point where the console stops. It is corrected in all rebuilt versions.
