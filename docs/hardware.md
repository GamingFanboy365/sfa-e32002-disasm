# On a real GameCube

The [rebuilt versions](reconstruction.md) are made and tested with the emulator Dolphin. This page has what is known about a real console. For a list to tick off before a first try, see [hardware_checklist.md](hardware_checklist.md).

## State

| Step | On a console |
| --- | --- |
| The loader Swiss accepts the image | **Yes**, since the image has its own banner and the true length, see [reconstruction.md](reconstruction.md#banner-icon-and-loaders) |
| Logos of Nintendo and Rare | **Yes** |
| `e32001` past the logos | **Yes**, since the [correction](#why-it-stopped-after-the-logos) (December 2026). Before it, the game stopped there |
| Each mission to its end | Not reported yet |

## Why it stopped after the logos

The cause is a mistake in the program of 2002, which our own start order brought to light.

1. `zlib_func00_8004CC3C` unpacks files. It counts the bits it has used in the register r7, but never sets r7 to 0 at the start. All seven calls leave it as it is (**Proven** from the code). It does set r9, which it does not need there.
2. So r7 holds what the functions before left in it. In the emulator that was 0 at each of the 212 calls up to the title of the demo.
3. The loader Swiss replaces the `memcpy` of a game with a faster one of its own. The one in the versions r1695 and r1788 moves 32 bytes at a time through r5 to r12, so r7 holds a piece of the copied file afterwards. The one in r1913 does not touch r7 (**Proven** from its [source](https://github.com/emukidid/swiss-gc), `cube/patches/base/memmove.S`).
4. `e32001` starts the level select right after the logos, when `MAPS.bin` is already in memory. It is copied with `memcpy` and then unpacked, and the routine reads from a wrong address.

A photo of the test display on a console showed `P8004CC80 L80049E3C`, `80057C8C 80022210` and `ERROR2 A8C3045A7` (the last digit but one is hard to read). With the `memcpy` of those versions of Swiss put into the game, the emulator stops at the same place, with the same callers and the same error. The address is another one, because the file lies elsewhere in memory, but it fits: r7 is 0x580BF88E, the third word of the last 32 bytes copied, and an eighth of that added to a place aligned to 32 bytes gives the address in the photo. Which version of Swiss the console had is not known.

The builders now change the useless `li r9, 0` at 0x8004CC50 to `li r7, 0`, in all rebuilt versions. With it the level select comes up with the same `memcpy`, and the game works on the console that had stopped before.

To look for more mistakes of this kind:

- All calls in both programs were searched for registers that the called function reads and nobody has set. No other hit is known to lead to an error. Those that were looked at are branches that do not happen, or instructions the search did not understand; not every hit was followed by hand.
- The missions were run with random values in r5 to r12 and f0 to f13 after every call for memory, and in r5 to r12 after every `OSRestoreInterrupts`: the arrival of Galdon, Test of Fear with its fight, and the prison. All ran.

The demo of 2002 has the same mistake. It came up to its title with that `memcpy` in the emulator; whether it fails later was not tested.

## When the game stops

After an error, or when there has been no new picture for ten seconds and nothing is being loaded, four lines appear at the bottom of the screen. Take a photo of them. To see them all the time:

```bash
python3 tools/rebuild_2001.py your_disc.iso test.iso --with hwtest
```

They are written from the interrupt of the picture change, so they go on when the game itself hangs. The tiers `early2001` and `e32001` have them, `spaceworld2001` does not.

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

Dolphin forgives things that a console does not. These were tested for the way to the level select before the cause was found, and all of them run:

| Test | Result |
| --- | --- |
| Memory full of random values or of FF at the start, not of zeros | runs |
| 128 KB and 512 KB less memory | runs |
| Slow medium: 3 and 1 MB per second | runs, but the logo of Rare stands still for a long time: 25 MB are read before the level select |
| Emulation of the MMU, and the exact but slow emulation of the processor | runs |
| All lists for the graphics chip (108,000): place, length and size of every vertex | right. One strip without a single vertex, in the stars, is in the demo of 2002 too |
| The other program of the disc, `default.dol`, started by mistake | stops at once, without the logos |

One mistake was found: plain rectangles were drawn with neither a colour channel nor a texture coordinate. The [description of the library](https://libogc.devkitpro.org/gx_8h.html) asks for at least one of them, and the game itself never does this. It came with the first briefing, so after the point where the console stops. It is corrected in all rebuilt versions.
