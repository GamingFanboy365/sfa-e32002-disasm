# Fox McCloud

| Fox McCloud | |
| --- | --- |
| Role | Player character |
| Player object | `Sabre` (object 2) and `Krystal` (object 3) both list his model |
| Model number | 1 |
| Cutscene objects | `AnimFox` (1146), `AnimFoxLink` (1147) |
| Pilot model | 1169, object `ARWArwingFox` (1336) |

**Fox McCloud** is the hero of the game. He is a pilot on hire: messages from General Pepper talk about a bonus, and the crew of the Great Fox
helps him by radio. In this build he reaches Dinosaur Planet by Arwing, finds the staff of [Krystal](Krystal.md) and takes
[Tricky](Tricky.md) along. The press release for the finished game presents it as the first time Fox leaves the Arwing to explore a planet
on foot [1].

## In this build

No object is called simply "Fox". His model, number 1, is used by seven definitions:

| Object | Name | Type | DLL | Placed |
| --- | --- | --- | --- | --- |
| 2 | `Sabre` | 0x000 | none | no |
| 3 | `Krystal` | 0x01F | none | no |
| 303 | `WCSabreChase` | 0x508 | 0x2D7 | no |
| 863 | `WM_dummyfox` | 0x7D6 | 0x132 | no |
| 1146 | `AnimFox` | 0x7B0 | 0x0C9 | no |
| 1147 | `AnimFoxLink` | 0x7E1 | 0x0C9 | no |
| 1151 | `AnimSabre` | 0x538 | 0x0C9 | no |

- That model 1 is Fox follows from `AnimFox` and `WM_dummyfox`, which have no other model. (Proven)
- `Sabre` and `Krystal` hold the same three models: 1252 (Krystal, also the only model of `AnimKrystal`), 1 (Fox) and 1253, which no
  other object uses. (Proven)
- They have no DLL, so the player is run by code outside the module system. (Probable)

Other objects of his:

| Object | Name | Where |
| --- | --- | --- |
| 1336 | `ARWArwingFox` | Not placed; model 1169 |
| 967 | `FrontFox` | Map 0x3F "Game Front", the menu room, next to `FrontPeppy`, `FrontSlippy` and `FrontRob` (DLL 0x30D) |
| 16 | `fox_shield` | One in map 0x12 "Moon Mountain Pass" (DLL 0x0EC) |
| 1200 | `Landed_Arwing` | Seven, in six maps, among them [ThornTail Hollow](ThornTail-Hollow.md), [Dark Ice Mines](Dark-Ice-Mines.md) and [CloudRunner Fortress](CloudRunner-Fortress.md) |

## Equipment in the text

Messages 0x3AB and 0x3FD to 0x401 list what the player can use: Fire Blaster, Freeze Blast (also "Ice Blast"), SharpClaw Suit or Disguise, Ground Quake, Super Ground Quake,
Rocket Boost and Portal Device. Message 0x24D calls the Fire Blaster a staff upgrade.

## Internal names

The engine began as *Dinosaur Planet*, whose two heroes were [Sabre](Sabre.md) and [Krystal](Krystal.md) [2]. Fox stands where they stood: the player definitions kept
the old names and got his model.

## Sources

1. Nintendo of America press release, 23 September 2002, [printed by Nintendo World Report](https://nintendoworldreport.com/pr/7793/star-fox-adventures-ships)
2. Interview with Phil Tossell of Rare, [Time Extension](https://www.timeextension.com/features/the-making-of-star-fox-adventures-nintendo-was-really-trusting-of-our-ability-to-make-a-great-game)
3. Disc: `OBJECTS.bin`, `OBJINDEX.bin`, `MAPS.bin`, `gametext`

Categories: Characters
