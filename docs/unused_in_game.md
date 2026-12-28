# Unused content, tested in the running game

[unused_content.md](unused_content.md) lists content that the game's data does not use. This page says what happens when the shipped executable
of the E3 2002 kiosk build (`sys/main.dol`) is made to use it. Every result comes from a run in the emulator and from looking at its
pictures, its printed text and its list of files read. The pictures are not in the repository, because they show game graphics.

| Result | Meaning |
| --- | --- |
| **Tested in game** | It was loaded and seen |
| **Does not load** | The game was made to use it, and it stops, or nothing of it appears. The cause is given |
| **Not settled** | Tried, but the result does not decide the question |

## In short

- Of the 20 maps named "ZNot Used", 8 show terrain once they have a place in the world and a folder with the right terrain file: 1, 25, 45, 46, 47, 49, 55 and 57. All of this terrain
  belongs to maps that are still used, too.
- The other 12 have no terrain the game can load. Fox falls through an empty blue space, or the game stops.
- **MazeTest and Animtest work** without any change to their data.
- **Test Of Knowledge is complete on the disc**, but its block table is out of date by 42 entries. As shipped, Fox falls through the floor. With a corrected
  table the shrine appears.
- **`BattleDroid`**, an enemy that no map contains, still works: a big dark machine that unfolds its legs and raises a tall tail.
- The old uncompressed `mod<n>.bin` terrain cannot be read by this executable, even when it is packed and named correctly.

## Method

`tools/emu.py warp` makes a copy of the disc image that starts in a chosen map; [debugging.md](debugging.md#starting-in-any-map) lists every
changed address. The original image is never written to. A run looks like this:

```bash
python3 tools/emu.py warp orig/GSAJ01_E3/disc.iso test.iso --map 45 --folder nwastes
python3 tools/emu.py gc test.iso --out run --frames 1500 --every 125 --files
```

The method was tried first on map 23, Ice Mountain. Fox stands on the same platform, at the same position (3584, 6397, 4374), as after choosing that
chapter in the menu.

Before a map was called broken, these points were checked:

1. **Position**: the map's `setuppoint` must lie on a block of its grid. All do. Map 1 has none, map 35 only number 1.
2. **Place in the world**: a map without an entry in `globalma.bin` gets one. Without it, the game shows whatever lies at the same coordinates in the
   world: map 36 then seems to be a forest, but that is LightFoot Village.
3. **Folder**: when the terrain file is in another level folder, `--folder` points the map there.
4. **Start position with terrain**: where only some of the blocks exist, `--point` chooses a `setuppoint` that lies on one of them.

A coloured box (red, blue, green and yellow) stands for an object whose model is not in the level folder. It is model 0, the first in every `MODELS.bin`. The table
entry of a missing model is 0, which is also the position of this box (**Proven**).

## Maps

"Folder" is the level folder used in the test; "changed" means that the game's own table names another one. "Added" means that the map got a place in the
world layout. All runs use Fox and `setuppoint` 0 unless the table says otherwise.

### Maps that load

| Map | Name in the file | Folder | World | What is seen | Result |
| --- | --- | --- | --- | --- | --- |
| 9 | MazeTest | `mazecave` | as shipped | A maze of dark brick walls and light stone pillars, with rock glowing like lava above and iron gratings in the floor. One can walk around. Fox is a coloured box, because the box is the only model in this folder | Tested in game |
| 26 | Animtest | `animtest` | as shipped | A flat brown-green field with low steps, between brown rock walls that stop in mid-air. One can walk around, up to the edge | Tested in game |
| 34 | Test Of Knowledge | `gpshrine`, block table corrected, see below | as shipped | Point 0: a stone chamber with carved pillars and a torch. Point 1: a large hall with columns, a beam of light, a round window, water along the sides and round doorways behind small bridges. One can walk around and swim | Tested in game |
| 56 | LinkB - Ice2Wastes | `linkb`, changed | as shipped | A snowy ledge above lava, with torches, a fence and falling snow. With the game's own folder (`animtest`) Fox falls through white | Tested in game |
| 1 | ZNot Used - Front End2 | `dfshrine`, changed | at 0,0 | A wall of the shrine Test Of Combat at the edge of the picture; the coloured box covers the rest. No Fox and no display: the map has type 3, and the game loads no character. Its only object is a camera | Tested in game |
| 25 | ZNot Used - Ice Mountain 3 | `nwastes`, changed | added | Point 1: a snow slope with trees, 3 blocks of SnowHorn Wastes. The other 17 blocks are missing; at point 0 Fox falls | Tested in game, in part |
| 45 | ZNot Used - WMinsert | `nwastes`, changed | added | A snowy shore with a frozen pool, small tree stumps and rock pillars: 4 blocks of SnowHorn Wastes | Tested in game |
| 46 | ZNot Used - DarkIce Mines - | `darkicemines`, changed | added | A dark rock spur above lava, in front of a wall with glowing cracks | Tested in game |
| 47 | ZNot Used - DarkIce Mines - | `darkicemines`, changed | added | A sloping rock arch above lava. Fox slips off it, passes through the lava and falls out of the map | Tested in game |
| 49 | ZNot Used - MikesLava | `darkicemines`, changed | added | The same as map 47: both have the same blocks and the same start position | Tested in game |
| 55 | ZNot Used - Duster Cave | `linkb`, changed | as shipped | A snowy corner: block 0 of map 56. No cave, so the number probably had another meaning when the map was made. With its own folder, `cloudjoin`, the game stops, because that folder is not on the disc | Tested in game |
| 57 | ZNot Used - CloudRunner2Rac | `dfshrine`, changed | as shipped | Point 1: the hall of the shrine Test Of Combat, with columns, a pool and a round red window; Fox is a coloured box. The two blocks of `mod56`, where point 0 lies, are not on the disc | Tested in game, in part |

The entries of the folder table for maps 55, 56 and 57 are mixed up. The table gives `cloudjoin`, `animtest` and `linkb`. Map 56 needs `linkb`, as the test shows, and
in `cloudjoin` the game asks for `mod56`, which only map 57 uses. So `linkb` for 56 and `cloudjoin` for 57 would fit the data (**Probable**).

### Maps that do not load

| Map | Name in the file | Missing terrain | What happens | Result |
| --- | --- | --- | --- | --- |
| 3 | ZNot Used - Krazoa Palace | `mod2`, not on the disc | Fox falls through blue | Does not load |
| 5 | Rolling Demo - Just In Case | `mod10`: the blocks of that number are now those of MazeTest | Fox falls through pale pink. The environment effects of the map still start | Does not load |
| 6 | ZNot Used - Discovery Falls | `mod12`, only as old `.bin` | Fox falls through blue | Does not load |
| 15 | ZNot Used - CloudRunner - T | `cloudtreasure/mod23`, only as old `.bin` | Black picture. The game stops after loading Fox: its folder has a block table but no terrain file | Does not load |
| 17 | ZNot Used - CloudRunner - T | `mod24`, not on the disc | Fox falls through blue | Does not load |
| 20 | ZNot Used - Krazoa Shrine | `dfptop/mod28`, only as old `.bin` | Fox falls through blue | Does not load |
| 22 | krazchamber | `frontend/mod30`, only as old `.bin` | Fox falls through blue | Does not load |
| 24 | ZNot Used - Ice Mountain 2 | `mod32`, only as old `.bin` | Fox falls through blue. One of the 18 blocks exists, `mod35` block 0, but no start position lies on it | Does not load |
| 30 | ZNot Used - Inside Galleon | `insidegal/mod38`, only as old `.bin` | The game stops as with map 15 | Does not load |
| 35 | ZNot Used - Diamond Bay | `mod49`, only as old `.bin` | Fox falls through blue (start position 1, the only one) | Does not load |
| 36 | ZNot Used - EarthWalker Tem | `mod50`, not on the disc | Fox falls through blue | Does not load |
| 37 | ZNot Used - Willow Grove | `mod1`, only in `BLOCKS.bin` | Fox falls through blue | Does not load |
| 42 | ZNot Used - WGShrine | `mod47`, not on the disc | Fox falls through blue | Does not load |
| 53 | ZNot Used - BOSS Kamerian D | `mod0`, not on the disc | Fox falls through blue | Does not load |
| 64 | LinkK - Nik Test | `linklevel/mod63`, only as old `.bin` | The game stops with an error in `dvdfs.c`: `TEX0.bin` and `TEX0.tab` in this folder are empty | Does not load |

### Test Of Knowledge: a block table that was not renewed

Every terrain block has a number that counts through the whole game. `TRKBLK.tab` says at which number each terrain file begins, and `mod<n>.tab` has one entry
for every number. For `mod43` the first says 998, but the entries in `gpshrine/mod43.tab` begin at 956 (**Proven**). The game therefore finds none of the 13
blocks. Blocks were added to other files after this table was made, so all later numbers moved up by 42 (**Probable**).

For the test the 13 entries were moved to 998-1010 in a new `mod43.tab`; the terrain file stayed as it is. `FFFFFFFF` must follow directly behind the
last entry; with another number there, some blocks stay away. `mod43_old.tab` is the file from the disc.

```bash
python3 -c '
import struct
words = [w for w, in struct.iter_unpack(">I", open("mod43_old.tab", "rb").read())]
blocks = [w for w in words if w >> 24 == 0x10]
open("mod43.tab", "wb").write(struct.pack(">1016I", *[0] * 998, *blocks, 0xFFFFFFFF, *[0] * 4))'
python3 tools/emu.py warp orig/GSAJ01_E3/disc.iso test.iso --map 34 --put gpshrine/mod43.tab=mod43.tab
```

The shrine then appears, with its torches, jars and other objects in the right places. The grid of the map asks for 17 blocks. The last four, 13 to 16, are not in the file.

## The old terrain files

Eight of these maps have no `mod<n>.zlb.bin`, but an old `mod<n>.bin`. Is the format of the file the only obstacle? The blocks of the old file
were packed as ZLB, a new `mod<n>.tab` was written with the numbers from `TRKBLK.tab`, and both replaced the terrain files of the folder that the map uses.

| Test | Result |
| --- | --- |
| Control: the current blocks of `animtest/mod6`, unpacked and packed again the same way | Animtest looks and works as before, so the method is sound |
| Old `animtest/mod6.bin` in Animtest | Only blue. The game prints "TRACK ERROR: Global texanim overflow" 84,912 times in 1500 frames |
| Old `gpshrine/mod43.bin` in Test Of Knowledge | Fox falls through blue, 6370 of these errors |
| Old `mod12` in map 6, `mod28` in map 20, `mod32` in map 24, `mod63` in map 64 (folder `linkb`) | The files are read, but no terrain appears and Fox falls |
| Old `mod38` in map 30 | 14,517 of these errors, then the game stops with a black picture |

The old blocks have another layout. The name of the block is mostly at 0xA1 or 0xA2 instead of 0xA4, the counts before it are in other places, and
in most of the files the parts stand in another order. `mod12` and `mod28` would show no lost area anyway: they are [copies of Animtest](unused_content.md#unused-maps). So the kiosk program cannot use the old terrain (**Tested in game**). To see it, somebody would have to convert it. `mod49.bin`
(Diamond Bay) is older still: it has no block headers with a size and a name.

## Objects that no map contains

One number was changed in the object list of a map that works, in `MAPS.bin`. Four copies of the new object were put around the start position, in place
of four `PinPon` objects of map 21, Ocean Force Point - Bottom. Their loading flags were set so that they always appear; the rest of their settings stayed. Only objects whose model is in the folder of the map can be tried this way.

| Object | Map | What is seen | Result |
| --- | --- | --- | --- |
| `BattleDroid` (type 1063) | 21 | A dark metal machine, about five times as tall as the `WM_dummyfox` below at the same distance. At first it is folded up like a beetle; then it stands up on jointed legs and raises a segmented tail with two blades at the end. It did not attack within 8 seconds. Its model is in the folder `desert`, which only this map uses | Tested in game |
| `SwarmBaddie` (1443) | 21 | A swarm of black dots that flies around. It has no model of its own | Tested in game |
| `WispBaddie` (1446) | 21 | A cloud of small red lights that flies around and leaves a trail | Tested in game |
| `WM_dummyfox` (2006) | 21 | A second Fox, who stands still and does not change into the SharpClaw disguise that the player gets on this map | Tested in game |
| `DR_Geezer` (1132) | 21 | The game stops while loading. The settings meant for `PinPon` may be the cause | Not settled |
| `Trex1` (104) | 13, in place of four `RedEye` | Nothing new appears | Not settled |
| `WCQueenEarthWal` (1275) | 71, in place of four `TriggerPlane` | Nothing new appears | Not settled |

## Not tested

- The old folders `frontend`, `swapcircle` and `Copy of swaphol`. The program has no entry for them, and their terrain is old, too.
- `BattleDroid` in a fight, and the other unused enemies. The models of `ShadowHunter`, `Hagabon`, `Mikaladon`, `Weevil`, `Kooshy` and `Grimble` are
  in none of the folders that the game uses.
