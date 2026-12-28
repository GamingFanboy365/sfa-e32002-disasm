# ThornTail Store

| ThornTail Store | |
| --- | --- |
| Role | Shop |
| Map | 0x33 "Shop" |
| Title in the game | "ThornTail Store" (message 0x433) |
| Objects | 936 to 962, prefix `SP` |
| DLLs | 0x2CC goods, 0x2CD shop, 0x2CE keeper, 0x2CF scarabs of the bet, 0x2D0 and 0x2D1 drapes and light |
| Name in *Dinosaur Planet* | "Swap Store" |

The **ThornTail Store** sells maps, food and equipment for [scarabs](Scarab.md). The [shopkeeper](Shopkeeper.md) haggles: the player names a price, and the program knows the least he will take. That number is not always the price in the text.

## Prices

The table is at 0x803174A0 in `main.dol`, 60 entries of 12 bytes. Every item has three opening prices. Each time the shop is loaded, one of them is drawn at random for each item. (Proven)

| No. | Item | Opening price | Least accepted | Price in the text |
| --- | --- | --- | --- | --- |
| 0 | DumbleDang Pod | 5, 7 or 10 | 10 | 10 |
| 1 | DumbleDang Pods | 22, 24 or 25 | 25 | 27 |
| 2 | PukPuk Egg | 10, 12 or 15 | 15 | 15 |
| 3 | PukPuk Eggs | 30, 33 or 35 | 35 | 37 |
| 4 | [Bomb Spore](Bomb-Spore.md) | 15, 17 or 20 | 20 | 20 |
| 5 | MoonSeed | 25, 27 or 30 | 30 | 30 |
| 6 | [Blue GrubTub](GrubTub.md) | 10, 12 or 15 | 15 | 15 |
| 7 | Firefly | 10, 12 or 15 | 15 | 15 |
| 8 | [White DocTub](GrubTub.md) | 5, 7 or 10 | 10 | 20 |
| 20 | Tricky's Ball | 5, 7 or 10 | 10 | 25 |
| 21 | FireFly Lantern | 15, 18 or 20 | 20 | 20 |
| 22 | SnowHorn Artifact | 110, 120 or 130 | 120 | 130 |
| 23 | [BafomDad](BafomDad.md) Holder | 15, 17 or 20 | 20 | 20 |
| 24 | Staff Hit Booster | 70, 75 or 80 | 80 | 80 |
| 25 | [WarpStone](WarpStone.md) Gift | 8, 9 or 10 | 10 | 10 |
| 26 | `SPPda` | 18, 20 or 22 | 22 | none of its own |
| 27 | Fox Zoom Goggles | 23, 25 or 27 | 27 | 50 |
| 40 | Map of DarkIce Mines | 13, 14 or 15 | 15 | 15 |
| 41 | Map of Cape Claw | 25, 28 or 30 | 30 | 30 |
| 42 | Map of ThornTail Hollow | 8, 9 or 10 | 10 | 10 |
| 43 | Map of Moon Mountain Pass | 18, 20 or 22 | 22 | 22 |
| 44 | Map of Walled City | 30, 32 or 35 | 35 | 35 |
| 45, 46 | Maps of CloudRunner Fortress, LightFoot Village | 30, 32 or 35 | 35 | 35 |

Three things stand out:

- The artifact is the only item with an opening price above the least one. At 130 the player can save 10 scarabs.
- For six items the text asks for more than the program: Pods, Eggs, White DocTub, ball, artifact and goggles.
- Entry 26, a PDA, points to the text of the "Hit Protector", 80 scarabs. That is a placeholder or a slip. (Probable)

## Haggling

The number starts at the opening price and the stick changes it by one. It stays between half and double the opening price, and never goes above what the player owns. An offer below the least price is refused ("No! That's too low."). After the second refusal the keeper throws the player out: "I don't need business from cheapskates! Get out!" (message 0x2EA). (Proven, from the code at 0x801DD2CC)

## What the money buys

The sale is at 0x801DC248. (Proven)

- One pod or a bunch of pods: both add 1 unit of health. One egg or several: both add 2. Yet message 0x4A2 says that "Buying in bulk gives a big boost of energy." In this build the large packs are a bad buy.
- Items 4 to 8 raise a counter by one.
- Most other items set a game bit of their own, and are sold out from then on.
- The BafomDad Holder and the Staff Hit Booster have neither a bit nor an effect in the shop code. It takes the money and does nothing else. No other code was found that would react. (No reference found)

## The bet

The keeper offers "a little game" (messages 0x2ED to 0x2F2). The bet is 5 to 20 scarabs. He throws as many scarabs as were bet, and always five of a second kind. Each of the second kind that is touched lowers the score by one. The player wins if the score reaches the bet within 30 seconds. (Proven)

## Goods that are not for sale

| Item | State |
| --- | --- |
| Maps of Cape Claw and Walled City | Have a price and a name, but no object in the shop and no help text |
| `SPReplayDisk` (961) | Not placed. The ROM's shop has two |
| `SPDoor` (940) | Not placed |

## Dinosaur Planet

The ROM of December 2000 has the same map number, called "Swap Store", with DLLs 767 to 772. The keeper haggles and bets there too. The goods differ: food bags in several sizes, magic chests, a fishing net, two replay disks.

## Sources

- Disc: `OBJECTS.bin`, `MAPS.bin`, `gametext`, code and tables of `main.dol`
- Map, objects, code and text in the *Dinosaur Planet* ROM of December 2000

Categories: Places, Items
