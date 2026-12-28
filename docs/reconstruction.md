# Rebuilding the earlier versions from your own disc

`tools/rebuild_2001.py` reads **your own image** of the E3 2002 disc and writes a new image that looks and plays like an earlier version of the game:

```
python3 tools/rebuild_2001.py your_disc.iso build/e32001.iso
python3 tools/rebuild_2001.py your_disc.iso build/test.iso --without hud --with letterbox,testoffear
```

It needs Python only and takes some seconds. It accepts only the image with SHA-1 `f315f7e80e5bc6d37acfaa3442c4762d3b73719b`, because it changes the program at fixed places. `--help` lists all parts.

| Tier | Version | State |
|---|---|---|
| `early2001` | The version of the B-roll films, spring 2001 | A first look: display and texts only. Builds, not tried yet |
| `e32001` | [Playable at E3, May 2001](e3_2001.md) | Runs in the emulator: level select and all three missions |
| `spaceworld2001` | [Space World, August 2001](spaceworld_2001.md) | In work |
| - | E3, May 2002 | This is the disc itself |

There is a second way to see the E3 2001 version: the disc also has an original program of that time, see [program_2001.md](program_2001.md). That one is authentic code with few pictures left; this one is the finished game of 2002 in older clothes.

## What `e32001` changes

| Part | Restored: it is on the disc | Remade: it is not |
|---|---|---|
| `menu` | Names and briefings from `default.dol`; plate, logo and labels from an unused picture bank; three pictures of Slippy | Window frames; General Pepper, Peppy and ROB use the heads of the 2002 map screen; START opens a small window that leads back |
| `levels` | - | Fox's models are read for the boss too, so that this level can be started alone |
| `land` | Older ThornTail Hollow (`Copy of swaphol/mod13.bin`) and older CloudRunner Fortress (`mod19.bin`) | A few pictures that the older files lack; heights of the objects of 2002 on the older ground, 31 of them put out of sight; sky of the Fortress |
| `hud` | Scarab, badge and item pictures | Frames, pips, bars and arrows, drawn after the films. Fox's portrait is an older painted head of the disc; the films show a rendered one |
| `window` | - | Blue message window with "PRESS A" |
| `font` | Slanted letters from the unused bank | - |
| `texts` | 160 messages with the words of `GAMETEXT.bin` | - |
| `scene` | Nine speech files of the queen's scene and their texts | Camera and movements are those of 2002 |

Options: `testoffear` (fourth mission; whether visitors could choose it is **Unknown**), `letterbox` (black bars in a fight, as in the trailer), `ytarget` (lock on with Y, as reports describe it).

## State of `e32001`

| Seen in the emulator | Not working or not tried |
|---|---|
| Level select, names and briefings | The queen's scene was seen with a test start only; walking to its trigger did not work yet |
| ThornTail Hollow with Fox, Tricky, map and item window | The C-stick opens no list. Cause **Unknown** |
| CloudRunner Fortress with the status display | Prison and hall of the Fortress, the "PRESS A" window, the display in a fight |
| Arrival scene of the boss | The fight itself |
| START, then A, back to the level select | The three options |

The older Hollow is the closest one on the disc, not the exact one: the recordings have plain masonry where the file has carvings, so a similar picture is used there. Which Fortress was shown is **Unknown**; `mod19.bin` is the oldest that fits.

The Hollow of the B-roll films is `BLOCKS.bin`, with palms and pines all over the meadow (**Probable**). Its pictures are not on the disc.

## Rules

- **No game data in this repository.** The script takes everything from your disc. Finished images are game data: do not put them here.
- **Restored and remade are kept apart**, as in the table above.
- A tier is a reconstruction. It shows what a version looked like, and is no evidence of how it worked inside.

The code that is added to the program is `tools/rebuild/payload_2001.c`; `payload_2001.bin` beside it is its compiled form. `tools/rebuild/land.py` converts the older landscapes.
