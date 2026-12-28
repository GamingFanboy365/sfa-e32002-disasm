# Running and debugging the game

`tools/emu.py` runs either executable of the disc without a screen, plays an input script, saves screenshots and collects the text
the game prints. It can also run a Nintendo 64 ROM, to compare the game with *Dinosaur Planet* or *Diddy Kong Racing*.
You supply the disc image and the ROMs. Do not commit the output: it holds game pictures.

## What you need

| Program | Used for | Where it comes from |
|---|---|---|
| Python 3 | `tools/emu.py` (standard library only) | |
| Xvfb | A virtual screen; screenshots are read from it | Ubuntu package `xvfb` |
| Dolphin, `dolphin-emu-nogui` | The GameCube disc | Built from source, see below (`DOLPHIN` overrides the path) |
| mupen64plus | Nintendo 64 ROMs | Ubuntu packages `mupen64plus-ui-console`, `-rsp-hle`, `-video-rice`, `-audio-sdl`, `-input-sdl`, `-data` (`MUPEN64PLUS` overrides the path) |
| xdotool | Input on the Nintendo 64 only | Ubuntu package `xdotool` |

No graphics card is needed: Mesa draws on the processor. Four shared cores gave about 20 to 50 frames per second.

### Building Dolphin

Tested with release 2409 on Ubuntu 24.04. Only six of its submodules are needed when the other libraries come from the system.

```bash
apt-get install libspng-dev zlib1g-dev libzstd-dev liblz4-dev libxxhash-dev libbz2-dev liblzma-dev libpugixml-dev libcubeb-dev \
  libhidapi-dev libusb-1.0-0-dev libcurl4-openssl-dev libmbedtls-dev libsfml-dev liblzo2-dev libudev-dev libevdev-dev \
  libasound2-dev libpulse-dev libavcodec-dev libavformat-dev libswscale-dev libswresample-dev libxi-dev libxrandr-dev \
  libegl-dev libgl-dev pkg-config
git clone --depth 1 --branch 2409 https://github.com/dolphin-emu/dolphin && cd dolphin
for m in fmt/fmt implot/implot tinygltf/tinygltf enet/enet zlib-ng/zlib-ng minizip-ng/minizip-ng; do
  git submodule update --init --depth 1 Externals/$m
done
cmake -S . -B build -G Ninja -DCMAKE_BUILD_TYPE=Release -DENABLE_QT=OFF -DENABLE_NOGUI=ON -DENABLE_TESTS=OFF \
  -DENABLE_ANALYTICS=OFF -DENABLE_AUTOUPDATE=OFF -DENABLE_VULKAN=OFF -DENABLE_SDL=OFF -DENABLE_LLVM=OFF -DUSE_UPNP=OFF \
  -DUSE_DISCORD_PRESENCE=OFF -DUSE_MGBA=OFF -DUSE_RETRO_ACHIEVEMENTS=OFF -DUSE_SYSTEM_LIBS=AUTO -DLINUX_LOCAL_DEV=ON
ninja -C build
ln -s "$PWD/Data/Sys" build/Binaries/Sys
ln -s "$PWD/build/Binaries/dolphin-emu-nogui" /usr/local/bin/
```

## Running

The shipped executable:

```bash
python3 tools/emu.py gc orig/GSAJ01_E3/disc.iso --out run1 --frames 3600 --every 300 --files
```

The debug executable needs an image that boots it. This copies the disc, appends `default.dol` and changes the offset of the main
executable in the copy's header (0x420). The original is not changed, and it must be a plain image (`.iso` or `.gcm`).

```bash
python3 tools/emu.py image orig/GSAJ01_E3/disc.iso debug.iso
python3 tools/emu.py gc debug.iso --out run2 --frames 900 --files
```

A Nintendo 64 ROM:

```bash
python3 tools/emu.py n64 rom.z64 --out run3 --frames 2400 --every 300 --input script.txt
```

| File in the output folder | Contents |
|---|---|
| `frame001200.png`, ... | Screenshots |
| `osreport.txt` | What the game printed: time (minutes:seconds:milliseconds of the host clock), return address of the call, text |
| `log.txt` | Dolphin's whole log; with `--files`, also every disc file when the game first reads it |
| `watch.txt` | With `--watch ADDRESS`: frame, address and new value each time a 32-bit word changes |

To follow the state of the game over thousands of frames, pictures are not needed: with `--config Dolphin.Core.GFXBackend=Null` and `--speed 0` the game ran at 100 to 200
frames a second instead of 3 to 40, and `--watch` still writes the values. The screenshots of such a run are empty.

Every run starts with empty memory cards and default settings. On the GameCube a frame is one video field, 60 per second of game
time, counted by the emulator, so a script behaves the same at any speed. mupen64plus gives no such count: there a frame is 1/60 second of real time.

### Input scripts

One event per line: frame, action, arguments. `#` starts a comment.

| Action | Meaning |
|---|---|
| `press BUTTON [frames]` | Hold a button, 6 frames unless given |
| `hold BUTTON`, `release BUTTON` | |
| `stick X Y [frames]`, `cstick X Y [frames]` | -1 to 1, right and up are positive; centred again after `frames` |
| `trigger L 0.5` | Analogue part of L or R |
| `shot [name]` | Screenshot |
| `quit` | End the run |

GameCube buttons: `A B X Y Z START L R D_UP D_DOWN D_LEFT D_RIGHT`. Nintendo 64: the same without `X` and `Y`, plus `C_UP C_DOWN C_LEFT C_RIGHT`;
`cstick` and `trigger` do not exist there.

This script reaches the chapter list of the demo:

```
1100 press START 10     # leave the film
1400 press A 10         # START
1700 press A 10         # first empty slot
1900 press A 10         # name: A, A, A
2000 press A 10
2100 press A 10
2250 press A 10         # End
2500 press A 10         # Play game
2700 stick 0 -1 6       # one line down for each of these, 40 frames apart
2760 press A 10
```

## Starting in any map

The `warp` command makes a copy of the disc image that starts in the map you ask for, instead of the title screen:

```bash
python3 tools/emu.py warp orig/GSAJ01_E3/disc.iso map26.iso --map 26
python3 tools/emu.py gc map26.iso --out run4 --frames 1500 --every 125 --files
```

The Rareware logo still comes first; the map appears after about 1000 frames. Map numbers are in [data/maps.md](data/maps.md). What this showed for
the unused maps is in [unused_in_game.md](unused_in_game.md).

| Option | Meaning |
|---|---|
| `--map N` | Map to start |
| `--point K` | Which start position of the map: the number stored in its `setuppoint` objects (default 0) |
| `--player 0` or `1` | Krystal or Fox (default) |
| `--folder NAME` | Take the map's files from another level folder. Many unused maps point to `animtest`, which does not have their terrain |
| `--place X,Z` | Position in the world layout, in blocks. A map without a position gets 45,0, where no other map lies |
| `--put DISC_PATH=FILE` | Replace a file of the disc by one of yours, or add one |

### What is changed in the copy

The game starts a map with the function at `0x80022154`: map, `setuppoint` number, player and act. Its only caller is `dll_032_initialise` (`0x80112B40`),
which starts the front end, map 63 (**Proven**). `warp` changes the constants there:

| Address in `main.dol` | Before | After |
|---|---|---|
| `0x80112B5C` | folder number 61 | folder number of the map |
| `0x80112B6C`, `0x80112B84` | map 63 | the map |
| `0x80112B88` | `setuppoint` 0 | `--point` |
| `0x80112B8C` | player 0 | `--player` |
| `0x80112B20` | mode 4, title screen | mode 1, game |
| `0x8002DA78` | the fixed title camera is used from mode 2 on | from mode 3 on, so the map gets the game camera |
| `0x802BBF14` + 4 x map | folder of the map | only with `--folder` |

`globalma.bin` gets one more entry when the map has no place in the world layout or `--place` is given; the file has room for exactly one. New versions of files
are appended to the image, and a new file table points to them.

The start function calls `0x80057AD8`, which looks through the object list of the map for the `setuppoint` with the right number. It takes the position from
it, and also the act and the object groups that are switched on. Map 1 is an exception in the code: it always starts at position 0, 0, 0 (**Proven**).

### A debug shortcut that no longer works

The main loop (`0x80022384`) tests Z on the third controller and would then warp to entry `0x60` of `WARPTAB.bin`, the World Map.
The function that reads the buttons (`0x800147CC`) returns 0 for every controller but the first, so it can never happen (**Proven** from the code).

## Printed text

- **Debug executable**: `OSReport` works and its text goes to the emulated serial port. Nothing else is needed.
- **Shipped executable**: `OSReport` (0x8007CE08) is an empty function, but the game still calls it with all its arguments.
  Dolphin can print the arguments of a function that has this name, so `tools/emu.py` gives it a one-line symbol map. `--no-hook` turns this off.
- The number in brackets is the address the call returns to. Look it up in `build/GSAJ01_E3/asm/` to find the function that prints the message.
- `--hook NAME=ADDRESS` names other functions. Useful names are `OSReport`, `OSPanic` and `printf`. A hooked `OSPanic` prints its message
  and *returns*, so the game goes on after a failed assertion.

The messages name functions. Seen in the shipped executable:

| Return address | Text |
|---|---|
| 0x800E6F5C | `gplayNewGame: name AAA` |
| 0x800E78D8 | `gplaySetAct: mapno 23 actno 1` |
| 0x800E7404 | `gplaySetObjGroupStatus: mapno 23 groupno 5 status 1` |
| 0x800E7C00 | `gplaySetPlayerno: playerno 1` |
| 0x800E80A0 | `gplaySavepoint: x 3584, y 6397, z 4374` |
| 0x800E7F7C | `gplayGotoSavegame: x 3584 y 6397 z 4374, playerno 1` |
| 0x80058FD0 | `asking load smap 23 gamno 30` |
| 0x80024C8C | `WARNING <freeNow> freeing from Static region size 64` |
| 0x80024374 | `mem 7738k/11776k 531k/1792k 88k/639k 4680k/5119k`, then `slot 133/850 250/1700 546/600` |
| 0x8017444C | `newseqobj 277526: Need Bit 34, Used Bit 427` |

## What the two executables do

### `sys/main.dol`

1. The Rareware logo, about 800 frames.
2. A film (`starfox.thp`) on a screen inside Fox's ship, with "Copyright 2002 Nintendo. Game by Rare." below. It has been watched for one minute.
3. Start zooms out to the title screen. Left and right on the stick change between START (Fox) and OPTIONS (Peppy); the directional buttons did nothing.
   Options holds screen ratio, subtitles and rumble.
4. START leads to three save slots, a name of three letters and then a chapter list.

| Chapter | Map number | Folder on the disc | What happens without input |
|---|---|---|---|
| Play Full Game | 0 | `warlock`, `shipbattle` | Krystal's flight through a storm, with subtitles, up to a ship with a dragon's head. Recorded for about 45 seconds |
| Ice Mountain | 23 | `icemountain` | Fox stands on a glowing platform in a cave, with the in-game display shown |
| ArWing | 61 | `arwingcity` | Flight with seven gold rings to collect. The run ends by itself and the front end comes back |
| ThornTail Hollow | 7 | `swaphol` | A film of the Arwing landing |

The front end itself is map 63 (folder `gamefront`).

With Dolphin's default of two processor threads, and before its `Sys` folder was in place, the first film of *Play Full Game* stopped on one picture.
With one thread and the folder it plays, and `tools/emu.py` now uses one thread. Which of the two changes mattered was not tested.

### `files/default.dol`

It starts, prints its set-up messages and reads the shared tables, then stops on a failed check before it shows a picture:

```
GXInitTexObj: width too large in "GXTexture.c" on line 512.
```

The likely cause (**Probable**) is that the data on the disc is newer than this executable. Signs of that:

- It asks for `/audio/starfox.poo`, `.pro`, `.sdi` and `.sam`. The disc has `starfoxm` and `starfoxs` instead.
- Its libraries are older: the kernel says May 22 2001 and the sound library May 23 2001. The kernel of `main.dol` says Dec 17 2001.
- With `--hook OSPanic=800099F8` it goes on, reads `animtest/` and `starfox.thp`, and calls `mainChangeMap(1,0,0)`. (The log also shows a read of
  `musyxbin/starfox/starfox.sam`. That is an accident: just before it, the program reports "specified area is out of the file", so a wrong offset ran into
  the next files on the disc.)
  Then nearly every model fails the checks in `models_dolphin.c` (for example `model->displayLists>=modelBase && model->displayLists<modelEnd`).
  It ends with a jump to address 0. The screen stays black.

So this executable is useful for its messages, assertions and file names, not for playing.
