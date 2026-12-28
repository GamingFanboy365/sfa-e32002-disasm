# Text files

| Text files | |
| --- | --- |
| In use | folder `gametext`, 505 files |
| Not in use | `GAMETEXT.bin` (69,376 bytes) and `GAMETEXT.tab` |
| Languages | English, French, German, Italian, Japanese, Spanish |

The disc holds the words of the game twice: the **gametext** folder, which the game shows, and `GAMETEXT.bin`, an older script that is loaded at the start but that no code was found to use. Between the two one can watch the story change.

## The gametext folder

63 sets, most of them for one area, and 48 single files for cutscenes. Each file brings pictures of just the letters it needs.

- 85 texts, such as menus, are repeated in every large set.
- The largest set of its own is `FrontEnd`, with 318 English texts: menus and the task list.
- Messages have numbers, and the same number means the same text in every set.

| Language | State |
| --- | --- |
| English | Complete |
| French, Japanese | Nearly all sets, somewhat fewer texts |
| German, Italian, Spanish | A line of test letters in each set, and 79 real menu texts in `FrontEnd` |

The test text is number 995, the alphabet, the digits and some signs. The alphabet has a slip in it: "abcdefghijklmnompqrstuvwxyz". (Proven)

## Notes left by the writers

All in the English files. (Proven)

| Message | Text |
| --- | --- |
| 0xF2 | "Licensing Details Here. If required." |
| 0x2B8 | "NOT USED ..." in front of a scene |
| 0x2BB | "Re-Write This Scene" |
| 0x3C0 | "Zoom goggles. Work it out for yourself." |
| 0x3C1 | "I have absolutely no idea." |
| 0x3C3 | "I'm just making this up as I go along." about the first [Krazoa Spirit](Krazoa-Spirit.md) |

## The 2001 script

`GAMETEXT.bin` keeps the format of the Nintendo 64 game. It shares 1,220 lines with the *Dinosaur Planet* ROM of December 2000; 738 lines are only on the disc.

Many of the new lines are the script of the version shown in 2001. The trailer from E3 2001 has the scene of the [queen of the CloudRunners](Queen-CloudRunner.md) with the subtitle "For the last time, surrender your Fortress!" and an item window for the [Magic Plant](Magic-Plant.md), "Grows Magic Energy". Both are in this file word for word. In the `gametext` folder the scene is different. (Proven)

It has signs of a story in between:

- Fox has taken over ("I am Fox McCloud, Royal Knight of the Lylat System."), but [Randorn](Randorn.md), [Sabre](Sabre.md) and [Kyte](Kyte.md) are still named.
- Buttons are those of the Nintendo 64: "press the LEFT C BUTTON", "hold down the Z BUTTON".
- Some things have their first names:

| `GAMETEXT.bin` | `gametext` |
| --- | --- |
| Duster | [BafomDad](BafomDad.md) |
| Blue mushroom | [Blue GrubTub](GrubTub.md) |
| Magic gem | Staff energy gem |
| SwapHollow | ThornTail Hollow |
| Warlock Mountain | [Krazoa Palace](Krazoa-Palace.md) |

- It has lists for things this build no longer shows: food bags in three sizes, a "MINDREAD SPELL", replay disks.

## Read them yourself

`python3 tools/extract.py game.iso --only text` writes all of it to the folder `assets/`. The format is described in [formats.md](https://github.com/GamingFanboy365/sfa-e32002-disasm/blob/main/docs/formats.md#gametext).

## Sources

- Disc: `gametext`, `GAMETEXT.bin`; code of `main.dol`
- Text in the *Dinosaur Planet* ROM of December 2000
- The trailer shown at E3 2001 (not on this disc)

Categories: The build, Dinosaur Planet leftovers
