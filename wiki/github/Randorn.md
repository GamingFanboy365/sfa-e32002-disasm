# Randorn

| Randorn | |
| --- | --- |
| Role | Wizard of *Dinosaur Planet*; only named in leftovers |
| Object | none in this build |
| Where he is named | `default.dol`, [`GAMETEXT.bin`](Text-files.md) |

**Randorn** was the wizard of *Dinosaur Planet* and the father of [Sabre](Sabre.md). He has no object, no cutscene and no line in the kiosk game. Two leftovers on the disc still name him.

## In the kiosk build

| Place | Finding | Confidence |
| --- | --- | --- |
| `main.dol` | The name does not occur | Proven |
| `gametext`, all languages | The name does not occur in Latin letters, and "wizard" does not occur in English | Proven |
| `OBJECTS.bin` | No name with "Randorn" or "Wizard" among the 1526 | Proven |

## In the debug executable

`default.dol` holds a talk between him and [Krystal](Krystal.md), as text lines in its code. The function at 0x802869F8 prints them. It belongs to the module that matches `WM_seqpoint` in `main.dol`, DLL 0x239, the cutscene points of Krazoa Palace. What they say:

1. Krystal calls for him. There are "Skeetas" about, and only the light of a torch keeps them off.
2. He asks after his son. He once left Sabre, because he blamed himself for the death of Sabre's brother.
3. He is weak, "I'm dying..I need food", and the mountain has little energy left.
4. They remember their arrival. In a lost city on their own world they found a room with a message from the King EarthWalker, who begged for help. He went through a wormhole, and she followed with Sabre.
5. Krystal or Sabre must find a similar room, so that they can go home.

He calls Krystal "My Dear Girl" and says that finding her made him a father again. So she is something like his adopted daughter in this version. (Text: Proven; reading: Probable)

The same lines are in the *Dinosaur Planet* ROM. (Proven)

## In GAMETEXT.bin

This file is the text of the Nintendo 64 version, already half changed to the Star Fox story. Three lines on the disc name him; the ROM has more:

| Line | Same in the ROM? |
| --- | --- |
| "WIZARD RANDORN", with the subtitle "Sabre's father" | yes |
| "I sure hope Randorn's right about this place." | yes |
| "You must be Fox, Randorn spoke very highly of you." | yes |

The third is the odd one. The King EarthWalker speaks to Fox, who asks "You know my Father?" So for a while, already in the ROM of December 2000, Fox had simply been put in Sabre's place as the wizard's son. (Text: Proven; reading: Probable) A few lines later the king says that he called General Pepper.

The kiosk build loads the file but takes its text from the `gametext` folder.

## In Dinosaur Planet

- The ROM has an object `WM_Wizard`, which is not in this build. WM probably stands for Warlock Mountain, the older name of [Krazoa Palace](Krazoa-Palace.md). (Name: Proven; that it is Randorn: Probable)
- Two tasks there are about him: "FOUND RANDORN AND COLLECTED PROJECTILE SPELL" and "SEARCH CLOSE TO RANDORN".
- He sends Krystal to free Princess [Kyte](Kyte.md), is hurt by [General Scales](General-Scales.md), and gives Krystal his spell book, whose pages Scales has torn out.

An unused object of this build, `WM_Spellbook` (882, type 0x33D), may be a remnant of that scene. Its model is the empty stand-in number 1131, which other unused `WM_` objects share. (Probable)

## Who took his place

The jobs he had are shared out in the kiosk text. [General Pepper](Peppy-Slippy-and-ROB.md) sends the hero on his way, and a dying creature of the palace (`WM_deaddino`) tells Krystal about the Krazoa Spirits. (Probable)

## Sources

- Disc: `default.dol`, `main.dol`, `GAMETEXT.bin`, `gametext`, `OBJECTS.bin`
- Object names and text of the *Dinosaur Planet* ROM of December 2000

Categories: Characters, Dinosaur Planet leftovers
