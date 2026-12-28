# Scarab

| Scarab | |
| --- | --- |
| Role | Currency |
| Objects | `GreenScarab` (1282), `RedScarab` (1283), `GoldScarab` (1284), `RainScarab` (1285) |
| Types | 0x3D3 to 0x3D6 |
| DLL | 0x10D |
| Source file | `scarab.c` (debug executable) |

**Scarabs** are beetles that serve as money on Dinosaur Planet. The game says so itself: "They are the currency of Dinosaur Planet .." (message 0x24C). They sit under rocks and run away once the rock is lifted.

## Values

Read from `main.dol`. When the player touches a scarab, DLL 0x10D picks a byte from the table at 0x803CD498 by colour and passes it to the function at 0x80293D24, which adds it to the total. (Proven)

| Object | Name | Type | Value |
| --- | --- | --- | --- |
| 1282 | `GreenScarab` | 0x3D3 | 1 |
| 1283 | `RedScarab` | 0x3D4 | 5 |
| 1284 | `GoldScarab` | 0x3D5 | 10 |
| 1285 | `RainScarab` | 0x3D6 | 50 |

All four use model 673. None is placed in a map; they are created by code.

## Bags

The same function limits the total. It checks three game bits, the largest bag first (Proven):

| Game bit | Limit |
| --- | --- |
| none | 10 |
| 0x919 | 50 |
| 0x91A | 100 |
| 0x91B | 200 |

The text does not agree with itself. Message 0x46D gives the sizes "50, 100 and 200", which match the code. Message 0x24B, shown for a "SharpClaw scarab bag", says "This bag will hold 20 scarabs", a
number that the code does not have. It is only in the text of SnowHorn Wastes, and probably older. (Probable)

| Object | Name | Placed |
| --- | --- | --- |
| 613 | `NW_SmallScarabB` | one in map 0x0A "SnowHorn Wastes" |
| 660 | `SH_LargeScarabB` | one in map 0x07 [ThornTail Hollow](ThornTail-Hollow.md) |
| 864 | `WM_MediumScarab` | in no map |

The medium bag uses the same model as the large one (214).

## Spending them

Prices in the shop texts (messages 0x271F and 0x274F to 0x2765):

| Item | Scarabs | Item | Scarabs |
| --- | --- | --- | --- |
| DumbleDang Pod | 10 | FireFly Lantern | 20 |
| DumbleDang Pods | 27 | SnowHorn Artifact | 130 |
| PukPuk Egg | 15 | BafomDad Holder | 20 |
| PukPuk Eggs | 37 | Hit Protector | 80 |
| Bomb Spore | 20 | WarpStone Gift | 10 |
| MoonSeed | 30 | Tricky's Ball | 25 |
| Blue GrubTub Fungus | 15 | Fox Zoom Goggles | 50 |
| Firefly | 15 | Maps | 10 to 35 |
| White DocTub Fungus | 20 | | |

These are the prices in the text. For six items the code takes less, see [ThornTail Store](ThornTail-Store.md).

- The [shopkeeper](Shopkeeper.md) also offers a bet: he throws the chosen number of scarabs into the cave, and the player has to collect them (messages 0x2ED to 0x2F2). The object is `SPScarab` (938, DLL 0x2CF).
- The way into Cape Claw costs 60 (message 0x312).

## Internal names

- The *Dinosaur Planet* ROM of December 2000 has `Green_scarab`, `Red_scarab`, `Gold_scarab` and `Rain_scarab`. Here the underscore is gone.
- DLL 0x10D also runs `Blue_bean` (object 1470, type 0x3DF). It is in no map. (Proven)

## Sources

- Disc: `OBJECTS.bin`, `OBJINDEX.bin`, `MAPS.bin`, `gametext`; code of `main.dol` at 0x8017BB34, 0x8017C774 and 0x80293D24
- Object names in the *Dinosaur Planet* ROM of December 2000

Categories: Items
