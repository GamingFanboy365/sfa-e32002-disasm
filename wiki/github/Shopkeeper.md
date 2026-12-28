# Shopkeeper

| Shopkeeper | |
| --- | --- |
| Role | Owner of the [store](ThornTail-Store.md) in [ThornTail Hollow](ThornTail-Hollow.md) |
| Object | `SPShopKeeper` (942), type 0x45D, DLL 0x2CE |
| Model | 1092 |
| Map | 0x33 "Shop" |

The **Shopkeeper** sells things for [scarabs](Scarab.md). He has a green, crocodile-like face, a purple hood with a feather, a purple robe and a collar of gold armour. He has no legs. His body ends in a tail, and he floats.

He has no name in this build. "A strange floating dinosaur" was in the [SnowHorn Wastes](SnowHorn-Wastes.md) when something was stolen there (message 0x48). That thing is an artifact, and he now sells it for 130 scarabs (0x2759). So the thief was very likely he. (Probable)

## Behaviour

From the code (Proven):

- **At the counter** he hovers. A press of A plays one of three scenes.
- **Offering a game**, he waits for A, which sets game bit 0x61D.
- **During the game** he is invisible.
- **Gone**: he waits for game bit 0x617.
- **Coming back**, he fades in near the player.

## Haggling

Each item has a lowest price that he takes, and a figure at which the haggling starts. That figure is chosen from three when the shop is set up, and is mostly below the lowest price. (Proven) So "You pay this much." (0x2E5) is only a start: the player has to go up until he agrees. The numbers are in the article about the [store](ThornTail-Store.md).

He answers an offer with "OK I'll sell it to you" (0x2E6), "No! That's too low." (0x2E8) or "I don't need business from cheapskates! Get out!" (0x2EA).

The price table has a third number for each item, below the lowest price. A function returns it, but nothing calls that function. (Proven) It was perhaps the limit for a rude offer.

## The bet

"How about playing a little game?" (0x2ED). The player chooses how many scarabs to bet, and the Shopkeeper throws them into the cave. The timer is 30 seconds. The code throws the chosen number of scarabs, and five of a second kind that count against the player. (Proven) In the older program on the disc, the [debug executable](Debug-executable.md), the second kind was three quarters of the bet. (Proven) What the player does not catch, he keeps (0x2F2).

## A shop for two heroes

The code asks who the player is before it looks up what is in stock and what is sold, but then does nothing with the answer. (Proven) That is probably a remnant of *Dinosaur Planet* with its two heroes, [Sabre](Sabre.md) and [Krystal](Krystal.md).

## Compared with *Dinosaur Planet*

The ROM of December 2000 already has `SPShop` and `SPShopKeeper`. Their code there matches this build function by function in large parts, with the haggling and the scarab game included. (Proven)

## Sources

1. Disc: `OBJECTS.bin`, `MAPS.bin`, `gametext`; code of `main.dol`
2. Object names of the *Dinosaur Planet* ROM of December 2000

Categories: Characters
