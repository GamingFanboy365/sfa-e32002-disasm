# Debug executable

| Debug executable | |
| --- | --- |
| File | `default.dol`, in the root of the disc's file system |
| Size | 3,336,256 bytes |
| Shipped program | `main.dol`, 3,330,624 bytes |
| Name in the disassembly | `GSAJ01_E3_DBG` |

`default.dol` is a second program on the disc, left over from development. The console starts `main.dol`, which does not contain the name `default.dol`. (No reference found) It is an older and more talkative version of the same game, which makes it
valuable: assertions and error messages in it name hundreds of source files.

## Differences from main.dol

| | `default.dol` | `main.dol` |
| --- | --- | --- |
| Source file names | Hundreds, such as `krystal.c`, `tricky.c` and `scarab.c` | Few, such as `SHthorntail.c` |
| "Failed assertion" messages | Yes | None found |
| Code modules (DLL table) | 764 entries | 782 entries |
| Folder names | No `shipbattle` | `shipbattle` |
| Library dates | 22 and 23 May 2001 | 17 December 2001 |
| Sound files | `/audio/starfox.*` | `/audio/starfoxm.*` and `starfoxs.*` |

The library dates come from Nintendo's development kit. So `default.dol` was not built before 23 May 2001; how much later is unknown. (Probable) Object definitions on the disc use the DLL numbers of `main.dol`; those of `default.dol` are shifted, so it does not belong to this data. (Proven)

For its own date, `main.dol` has the string `dino_np_internalUTD_090502_1900`, which probably means 9 May 2002, 19:00.

## The mission menu

For the menu of the developers, see [Development menu](Development-menu.md).

`default.dol` has menu text that `main.dol` lacks. (Proven) It offers four missions, each with a message from a member of the team:

| Mission | Speaker |
| --- | --- |
| [ThornTail Hollow](ThornTail-Hollow.md) | General Pepper |
| [CloudRunner Fortress](CloudRunner-Fortress.md) | Peppy |
| Test of Fear | Rob, in what is probably its message |
| [Dark Ice Mines](Dark-Ice-Mines.md) Boss | Slippy |

Pepper says that "The head honchos at Nintendo have set up an exclusive E3 mission for you." So this menu was made for a show: the trailer of the [E3 2001 version](E3-2001-version.md) has Slippy's message word for word. (Proven) Rob's text is about fighting with the staff, and does not name its level.

The shipped build has another list instead, on its [Game Front](Game-Front.md). The English text of the set `FrontEnd` is: CHAPTER SELECT, Play Full Game, Ice Mountain, ArWing, ThornTail Hollow (messages 0x450 to 0x454). The French and Japanese texts hold other lists.

With converted data from the same disc the program runs in an emulator ([how](https://github.com/GamingFanboy365/sfa-e32002-disasm/blob/main/docs/program_2001.md)). The menu appears with a planet, floating islands and the [Arwing](Arwing.md), and three of the four missions can be entered; the boss level stays empty. (Proven)

## Older story text

It also holds the lines of a scene between [Krystal](Krystal.md) and Randorn from *Dinosaur Planet*. See [Sabre](Sabre.md).

## More

- [The debug build](https://github.com/GamingFanboy365/sfa-e32002-disasm/blob/main/docs/debug_build.md)
- [Source files](https://github.com/GamingFanboy365/sfa-e32002-disasm/blob/main/docs/source_files.md)

## Sources

- Disc: strings and DLL tables of `default.dol` and `main.dol`

Categories: The build
