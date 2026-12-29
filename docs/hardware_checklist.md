# Hardware checklist: changed GameCube games

Things that work in Dolphin and can fail on a real GameCube, for games that are changed or rebuilt and started from a loader such as [Swiss](https://github.com/emukidid/swiss-gc). Each point comes from a case in this project; [hardware.md](hardware.md) has the details.

**[console]** = the fault was seen on a real GameCube. **[source]** = read in the source of Swiss. **[emulator]** = only seen or tried in Dolphin.

## The image

- [ ] **The disc number is not that of a known game with another size,** or the image has its own `opening.bnr`. Otherwise Swiss says "File is a bad dump". **[console]** **[source]**
- [ ] **The header has the true length** (0x434 and 0x438). **[source]**
- [ ] **A second `.dol` on the disc is mentioned to the player.** Swiss asks which one to start: B starts the normal one. **[source]**
- [ ] **The save file has a banner and an icon of its own.** They are not the ones of the disc. An old save keeps its old pictures. **[emulator]**

## Registers and functions

- [ ] **No function reads a register that nobody has set.** Our game stopped after the logos because the routine that unpacks files never set r7 to 0. In Dolphin it always was 0 by chance. Setting it was the whole cure. Look at routines written by hand in assembly first. **[console]**
- [ ] **The loader may replace functions of the game.** Swiss puts in its own `memcpy`, among others, and it leaves other values in r5 to r12 than the original. Code that relies on what is left in a register after a call breaks. **[source]**
- [ ] **Test it with junk.** In Dolphin, let `memcpy`, the memory functions and `OSRestoreInterrupts` leave random values in r5 to r12, CTR, XER, CR0, CR1 and CR5 to CR7, and the memory functions also in f0 to f13. The game must still run. **[emulator]**
- [ ] **A new start order is a new test.** The original order may hide a mistake that a shortcut to the menu brings out. **[console]**

## Memory, disc, graphics

- [ ] **Runs with free memory full of junk,** not of zeros, and with 128 to 512 KB less of it: loaders keep some for themselves. **[emulator]**
- [ ] **Runs from a slow medium,** 1 MB per second. **[emulator]**
- [ ] **Runs with Dolphin's MMU emulation.** It stops at wrong addresses, as a console does. **[emulator]**
- [ ] **Every draw has a colour channel or a texture coordinate.** The [description of the library](https://libogc.devkitpro.org/gx_8h.html) asks for at least one of them. **[emulator]**

## When it stops all the same

- [ ] **The game says where.** Write the program address, its callers and the error into the finished picture from the interrupt of the picture change, so that it works when the game hangs. One photo was enough to find our fault. **[console]**
- [ ] **The crash screen of the game is not trusted.** The one of the 2002 demo fails itself. **[emulator]**
- [ ] **The fault is repeated in Dolphin** before the correction, with the same address and the same callers. Then the correction can be tested without a console.
- [ ] **Ask the tester for** a photo of the whole screen, the version of the loader, and where the card is plugged in.
