# Krystal

| Krystal | |
| --- | --- |
| Role | Playable at the start of the story, later a prisoner |
| Player object | `Krystal` (object 3), type 0x1F |
| Model number | 1252 |
| Cutscene object | `AnimKrystal` (707) |
| Source file | `krystal.c` (debug executable) |

**Krystal** is the first playable character of the story and the owner of the staff that [Fox](Fox-McCloud.md) later finds. The press release for the finished game
calls her a mysterious young woman whom Fox meets [1]. A visitor to the E3 2002 show wrote that the game opened with Krystal in control, bringing down an airship [2].

## In this build

- The text set `ShipBattle` has instructions for playing as her: message 0x297 begins "Your adventure begins!" and explains how "to move Krystal around the Galleon",
  message 7 is "Krystal!  Try shooting the cannon!". Map 0x00 is "Ship Battle". (Proven)
- The task list has "Discovered Krystal's staff." (0x0FE) and "Found Krystal" (0x13B, "Make your way up through the palace.").
- The item text calls the weapon "KRYSTAL'S STAFF", "Weapon of magical power." (0x2814).

| Object | Name | Type | DLL | Placed |
| --- | --- | --- | --- | --- |
| 3 | `Krystal` | 0x01F | none | no |
| 707 | `AnimKrystal` | 0x774 | 0x0C9 | no |
| 668 | `SH_krystalHead` | 0x16E | 0x0C9 | no |
| 172 | `CFPickKrystalSt` | 0x5E8 | 0x0F4 | one in map 0x10 "CloudRunner - Dungeon" |

Player and cutscene objects are made by code, so "not placed" says nothing about their use. `SH_krystalHead` has the prefix of
[ThornTail Hollow](ThornTail-Hollow.md); what it was for is unknown.

The definitions `Krystal` and [`Sabre`](Sabre.md) hold the same list of models: hers, Fox's and a third one, number 1253. (Proven)

## Internal names

- The [debug executable](Debug-executable.md) has the source file name `krystal.c`, the messages "Krystal Has No Carry Object to Drop" and "Hit Krystal", and an assertion that calls
  `krystalIsClaw(objGetMain())`. The function name suggests a test for the SharpClaw disguise, on whoever is the player. (Probable)
- "Hit Krystal" is in `main.dol` too.
- `KRYSTALHELP.bin` on the disc is empty (0 bytes), and neither executable has its name.

## Older story

*Dinosaur Planet* had two leads, Sabre and Krystal, and the player switched between them [3]. The debug executable keeps a conversation from that story, in which Krystal speaks with [Randorn](Randorn.md), a dying man who
is Sabre's father. See [Sabre](Sabre.md). The strings are not in `main.dol`. (Proven)

## Sources

1. Nintendo of America press release, 23 September 2002, [printed by Nintendo World Report](https://nintendoworldreport.com/pr/7793/star-fox-adventures-ships)
2. E3 2002 impressions, 23 May 2002, [Nintendo World Report](https://nintendoworldreport.com/hands-on-preview/2863)
3. Interview with Phil Tossell of Rare, [Time Extension](https://www.timeextension.com/features/the-making-of-star-fox-adventures-nintendo-was-really-trusting-of-our-ability-to-make-a-great-game)
4. Disc: `OBJECTS.bin`, `MAPS.bin`, `gametext`, `main.dol`, `default.dol`

Categories: Characters, Dinosaur Planet leftovers
