# Star Fox Adventures (E3 2002 kiosk demo) disassembly

A matching disassembly of the E3 2002 kiosk build of *Star Fox Adventures* for the Nintendo GameCube
(disc title `08 2002.05.17 E3_2002_StarFox`, game ID `GSAJ01`).

The disc holds two executables, and both are covered. Each links back to a byte-identical file.

| Version | File on the disc | What it is | SHA-1 |
|---|---|---|---|
| `GSAJ01_E3` (default) | `sys/main.dol` | The executable the disc boots | `03ad768abf1dfb6cb207f70b4b4cbe8b70fa16b5` |
| `GSAJ01_E3_DBG` | `files/default.dol` | A leftover debug build, with asserts and hundreds of original source file names | `77d1a4fad2a420bfcc5e6217266bc698542df20e` |

## Progress

<!-- progress:begin -->
| Version | Disassembly progress | DOL match | Code disassembled | Data typed | Code split into source files | Data that nothing reads |
|---|---|---|---|---|---|---|
| E3 2002 kiosk (`sys/main.dol`) | `████████████████████` **100.0%** | 100% | 100.0% | 100.0% | 100.0% | 1,584 bytes |
| Debug leftover (`files/default.dol`) | `████████████████████` **100.0%** | 100% | 100.0% | 100.0% | 100.0% | 1,583 bytes |
<!-- progress:end -->

How these are counted: [docs/progress.md](docs/progress.md).

**No game data is included.** The assembly is generated on your machine from your own disc image.

## Building

You need Python 3 and [ninja](https://ninja-build.org/). The other tools (decomp-toolkit, objdiff, the CodeWarrior linker and, on Linux and macOS,
wibo to run it) are downloaded by the build.

Put your disc image (`.iso`, `.gcm`, `.rvz` or any other format decomp-toolkit reads) in `orig/GSAJ01_E3/`, then:

```bash
python3 configure.py
```

```bash
ninja
```

`ninja` disassembles the executable, links it again and compares the SHA-1. The assembly appears in `build/GSAJ01_E3/asm/`.
For the debug executable, run `python3 configure.py --version GSAJ01_E3_DBG` and `ninja` again.

## Extracting the files

```bash
python3 tools/disc.py --help
```

```bash
python3 tools/extract.py game.iso
```

`disc.py` lists and copies the files of your disc image. `extract.py` turns them into files you can open, in `assets/`, which git ignores: pictures as PNG,
films as AVI, characters, objects and landscapes as glTF (for example for Blender), speech and sounds as WAV, songs as MIDI, and text, objects, maps, cutscenes and all other tables as JSON.
Nothing is made smaller or compressed again on the way. What it cannot convert, it copies unchanged. `--unused` takes only what the game itself does not use. No game data comes with it: bring your own disc image.

## Running it

`tools/emu.py` runs the disc in Dolphin without a screen, plays input scripts, and saves screenshots, the files the game reads and the text it prints. See
[Running and debugging the game](docs/debugging.md).

## Documentation

* [Disc layout](docs/disc_layout.md) and [file formats](docs/formats.md)
* [Unused content in the running game](docs/unused_in_game.md): which unused maps and objects still work
* [Unused content](docs/unused_content.md), with separate pages for the leftovers of
  [Dinosaur Planet](docs/leftovers_dinosaur_planet.md) and [Diddy Kong Racing](docs/leftovers_diddy_kong_racing.md)
* [Code map of the shipped executable](docs/code_map.md) and its [DLL modules](docs/data/dlls.md)
* [133 maps of the old game world](docs/minimaps.md) with the names of the places
* Earlier versions of the game: [E3 2001](docs/e3_2001.md) and [Space World 2001](docs/spaceworld_2001.md), what they had and what of it is still on this disc, and tools that [rebuild them from your own disc](docs/reconstruction.md) or [start the original program of 2001](docs/program_2001.md); [what is known about them on a real GameCube](docs/hardware.md), with a [checklist](docs/hardware_checklist.md)
* A start on [Dinosaur Planet for the GameCube](docs/dinosaur_planet_gc.md), built from your own disc
* [The debug executable](docs/debug_build.md) and its [recovered source files](docs/source_files.md)
* Layouts of the data tables in the [E3 build](docs/data/structs_main.md) and the [debug build](docs/data/structs_debug.md), each with a list of what is still unknown
* Tables: [objects](docs/data/objects.md), [maps](docs/data/maps.md), [text](docs/data/text.md), [audio](docs/data/audio.md)
* [Wiki](wiki/github/Home.md): articles on characters, places and things in this build, also in [MediaWiki markup](wiki/mediawiki)

## License

[CC0 1.0](LICENSE) for everything in this repository. The game itself belongs to its respective owners.
