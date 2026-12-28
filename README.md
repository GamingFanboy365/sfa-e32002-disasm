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
| Version | Documentation progress | DOL match | Functions identified | Functions named | Functions described | Globals named |
|---|---|---|---|---|---|---|
| E3 2002 kiosk (`sys/main.dol`) | `░░░░░░░░░░░░░░░░░░░░` **1.8%** | 100% | 2.0% | 2.0% | 0.0% | 3.4% |
| Debug leftover (`files/default.dol`) | `░░░░░░░░░░░░░░░░░░░░` **1.6%** | 100% | 0.9% | 0.9% | 0.0% | 3.9% |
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

## License

[CC0 1.0](LICENSE) for everything in this repository. The game itself belongs to its respective owners.
