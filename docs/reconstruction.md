# Rebuilding the earlier versions from your own disc

**Work in progress, nothing to run yet.** The plan is one script that reads your own image of the E3 2002 disc and writes a new image that looks and plays like an earlier version of the game. Each version is a tier:

| Tier | Version | Main evidence | What the disc still has of it |
|---|---|---|---|
| `early2001` | The version of the B-roll films, spring 2001 | Films | Old level files, not matched yet |
| `e32001` | [Playable at E3, May 2001](e3_2001.md) | Trailer, recordings, reports, the text in `default.dol` | Mission menu text, script, title picture, voices of the queen's scene |
| `spaceworld2001` | [Space World, August 2001](spaceworld_2001.md) | Recording, a report, the silent trailer on the disc | Voices of Krystal's message, its English text |
| - | E3, May 2002 | This disc | Everything: it is the disc itself |

`e32001` comes first. A second way is tried for it as well: to make `default.dol`, the older program on the disc, run with converted data.

## Rules

- **No game data in this repository.** The script takes everything from your disc. Finished images are game data: do not put them here.
- **Two kinds of change are kept apart.** *Restored* means that the text, sound, picture or model is on the disc and is only put back in its place. *Remade* means that it is not on the disc and was made new after the films. The script will list both.
- A tier is a reconstruction. It shows what a version looked like, and is no evidence of how it worked inside.
