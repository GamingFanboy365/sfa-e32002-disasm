# Dinosaur Planet on the GameCube

*Dinosaur Planet* became *Star Fox Adventures*, and a good part of it is still on the E3 2002 disc (see [leftovers_dinosaur_planet.md](leftovers_dinosaur_planet.md)). `tools/dinosaur_planet_gc.py` puts pieces of it into the program of 2002:

```
python3 tools/dinosaur_planet_gc.py your_disc.iso build/dinosaur_planet.iso
python3 tools/dinosaur_planet_gc.py your_disc.iso build/dinosaur_planet.iso --rom your_dinosaur_planet.z64
```

Disc and ROM are your own; nothing of them is in this repository. The images are only for you. Everything below was seen in the emulator Dolphin.

**This is a reconstruction and a start, not the game:** one place, Willow Grove. There never was a GameCube program with these parts in this form, as far as this disc shows.
For the Nintendo 64 the same disc gives much more: see [the ROM builder](https://github.com/GamingFanboy365/dplanet-disasm/blob/main/docs/kiosk_rom.md) of the Dinosaur Planet repository.

## What it has

| Part | From the disc | From the ROM (`--rom`) | Ours |
|---|---|---|---|
| Title and choice of the hero | Title picture; the cards "Krystal's Adventure . . ." and "Sabre's Adventure . . .", equal to those of the ROM in 98 % of the pixels | - | The menu itself |
| Krystal | Everything. Her skeleton is not that of the ROM | - | - |
| Sabre | Skeleton and movements of Fox, whose tree of 36 joints equals Sabre's (**Proven**) | Mesh of 727 triangles, 21 pictures | Without a ROM, Fox stands in for him |
| Willow Grove | Landscape from `BLOCKS.bin`: 2,723 triangles, all of them also in the ROM, which has 2,767 | 48 pictures; 164 of 174 placed objects | Blending of overlaid ground, slightly raised starting points. Without a ROM, similar pictures of the disc |
| Item texts | `GAMETEXT.bin`; 97 of 108 strings are those of the ROM | The ROM's own | Older names (SwapStone Hollow, SwapStone, Northern Wastes) in the other messages |
| Speech | 89 older lines from `MPEG.bin`, which 27 scenes of 2002 still ask for although their sound list lacks them. 88 are the same clip as in the ROM | - | - |

## What is missing

- All other places. The ten objects of the grove that the program of 2002 does not know (`WGSeqObject`, `WGmutant`, `WGsunDial` and others) stay out, so the grove has no scenes, and there is no rain, night light or sidekick.
- The status display is that of 2002, with "Staff" for Sabre too.
- The speech was tested in one scene only, that of General Scales.
- Krystal is a plain cube in SwapStone Hollow, because that folder has no model of her.

The code added to the program is `tools/rebuild/payload_dp.c`, compiled in `payload_dp.bin`. The number tables of the MPEG decoder in `tools/rebuild/speech.py` are those of the standard, taken from the public domain library dr_mp3.
