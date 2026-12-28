#!/usr/bin/env python3
"""Names the functions of the DLLs ("dynamic link libraries", the game's own word) in the shipped executable.

    python3 tools/name_dlls.py            update symbols.txt, splits.txt, functions.tsv and docs/data/dlls.md
    python3 tools/name_dlls.py --check    only print what would change

Reads main.dol, OBJECTS.tab and OBJECTS.bin from your own disc image in orig/GSAJ01_E3/ (through dtk). Nothing from the
game is stored here. A name that a person gave to a symbol is never replaced: only fn_<address>, lbl_<address> and names
this script made itself are.

What it relies on (docs/data/dlls.md explains the layout and docs/code_map.md the evidence):
  * the table of DLL descriptors, and the DLL id in every object definition
  * the calls through the descriptors, which give the meaning of slots 1-7 of an object DLL
  * each source file has its own pool of float constants in .sdata2, so two functions that share a constant, and all
    functions between them, come from the same file
  * the initialise function is the last function of its file
"""
import argparse
import bisect
import collections
import csv
import re
import struct
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VERSION = "GSAJ01_E3"
SYMBOLS = ROOT / "config" / VERSION / "symbols.txt"
SPLITS = ROOT / "config" / VERSION / "splits.txt"
TSV = ROOT / "symbols" / VERSION / "functions.tsv"
DOC = ROOT / "docs" / "data" / "dlls.md"

TABLE, COUNT = 0x802B79C0, 782
SDA, SDA2 = 0x803CCCC0, 0x803D00E0          # r13 and r2, set by __init_registers
FIRST_OBJECT_DLL = 0xC9

# Slots 1-7 of an object DLL. "init", "control" and "draw" are the words of the game's own messages.
OBJECT_SLOTS = {1: "init", 2: "update", 3: "updateLate", 4: "draw", 5: "free", 6: "getLoadFlags", 7: "getStateSize"}

# Original source file names. PROVEN: the shipped executable prints the name from this DLL. MATCHED: the code is the
# counterpart of a DLL in the debug executable that names its file in an assert. NAMED: the debug executable names a file
# whose name equals the name of the object. PROBABLE: as MATCHED, but the code differs more.
PROVEN = {
    0x001: "camcontrol.c", 0x00A: "expgfx.c", 0x014: "curves.c", 0x1B4: "mmshrineshrine.c", 0x1D8: "SHthorntail.c",
    0x20C: "DIMBoss.c", 0x262: "laser.c", 0x265: "textblock.c"}
MATCHED = {
    0x00B: "modgfx.c", 0x01C: "dim_partfx.c", 0x026: "df_partfx.c", 0x02F: "pickup.c", 0x03C: "picmenu.c",
    0x03D: "control.c", 0x046: "attention.c", 0x07D: "modcloudrunner2.c", 0x0C9: "animobj.c", 0x0CF: "chuka.c",
    0x0D4: "tumbleweedbush.c", 0x0D6: "skeetla.c", 0x0D9: "MMP_critterspit.c", 0x0E2: "swarm_baddie.c",
    0x0E3: "wisp_baddie.c", 0x0E5: "cannon.c", 0x0E6: "cannonball.c", 0x0E9: "tesla.c", 0x0F4: "collectable.c",
    0x0FA: "flameblast.c", 0x0FE: "crate.c", 0x10B: "smallbasket.c", 0x10C: "mediumbasket.c", 0x10D: "scarab.c",
    0x10E: "zbomb.c", 0x110: "barrel.c", 0x111: "ladders.c", 0x113: "lanternfirefly.c", 0x11D: "fruit.c",
    0x11E: "duster.c", 0x131: "campfire.c", 0x132: "genprops.c", 0x133: "gfxemit.c", 0x136: "autotransporter.c",
    0x13F: "screenoverlay.c", 0x148: "alphaanim.c", 0x149: "groundanim.c", 0x171: "CFexploder.c", 0x184: "IMicicle.c",
    0x19F: "creator.c", 0x1A1: "laser.c", 0x1A6: "MMP_levelcontrol.c", 0x1A8: "MMP_asteroid.c",
    0x1AB: "MMP_gyservent.c", 0x1AE: "gasventControl.c", 0x1B5: "animobj.c", 0x1B8: "cup.c", 0x1B9: "creator.c",
    0x1BB: "creator.c", 0x1BC: "scene.c", 0x1BD: "flybaddie.c", 0x1BE: "colrise.c", 0x1C0: "symbol.c", 0x1C1: "torch.c",
    0x1C4: "creator.c", 0x1C6: "creator.c", 0x1C7: "flybaddie.c", 0x1C8: "projball.c", 0x1C9: "torch.c",
    0x1CD: "NWtricky.c", 0x1D2: "SHmushroom.c", 0x1D3: "SHkillermushroom.c", 0x1D4: "SHrocketmushroom.c",
    0x1D5: "SHspore.c", 0x1E6: "SCtotemlogpuz.c", 0x1EA: "DIMlavaball.c", 0x1EC: "DIMlogfire.c", 0x1ED: "DIMsnowball.c",
    0x1F7: "DIMwooddoor.c", 0x202: "DIM2flameburst.c", 0x203: "DIM2snowball.c", 0x206: "DIM2projrock.c",
    0x209: "DIM2icicle.c", 0x214: "ship.c", 0x216: "shiphead.c", 0x218: "shipgun.c", 0x21E: "cagekyte.c",
    0x221: "scalesanim.c", 0x228: "laser.c", 0x22A: "pswitch.c", 0x230: "torch.c", 0x23A: "wmcrystal.c",
    0x244: "minifire.c", 0x246: "statueball.c", 0x248: "ladders.c", 0x249: "lift1.c", 0x24A: "fireblock.c",
    0x24B: "platform1.c", 0x25F: "DBspike.c", 0x284: "DBbonedust.c", 0x285: "DBkillboulder.c",
    0x297: "TREX_levelcontrol.c", 0x29A: "TREX_Lazerwall.c", 0x2A7: "CRfueltank.c", 0x2AA: "DRbullet.c",
    0x2AD: "DRcreator.c", 0x2B1: "DRexplodeDoor.c", 0x2B4: "DRcloudcage.c", 0x2B6: "DRshackle.c", 0x2CD: "SPshop.c",
    0x2D0: "SPdrape.c", 0x2D9: "WCbeacon.c", 0x2DA: "WCpressureswitch.c", 0x2E1: "WClaser.c", 0x2E2: "WCdial.c",
    0x2E4: "WCfloortile.c", 0x2F9: "LGTpointlight.c", 0x2FA: "LGTdirectionallight.c", 0x2FB: "LGTprojectedlight.c",
    0x0D3: "rope_baddie.c", 0x0F6: "pushpull.c", 0x0FC: "sidekicktoy.c", 0x100: "projswitch.c", 0x15D: "windlift.c",
    0x15F: "cfcrystal.c", 0x160: "cfbaby.c", 0x16F: "CFbarrel.c", 0x1B7: "shrine.c", 0x207: "DIM2lift.c",
    0x22D: "colrise.c", 0x23D: "crawler.c", 0x24C: "doorswitch.c", 0x24E: "draghead.c", 0x252: "lavaflow.c",
    0x254: "spellplace.c", 0x298: "TREX_trex.c", 0x2D8: "WClevcontrol.c", 0x2ED: "ARWarwingattachment.c"}
NAMED = {
    0x0C7: "tricky.c", 0x0D0: "chukachuck.c", 0x0E7: "projball.c", 0x0EB: "grenade.c", 0x105: "magicplant.c",
    0x121: "landedArwing.c", 0x122: "staffaction.c", 0x123: "treasurechest.c", 0x12F: "fire.c", 0x135: "transporter.c",
    0x143: "sfxplayer.c", 0x15C: "cfguardian.c", 0x162: "cfprisonguard.c", 0x188: "IMspacecraft.c", 0x18E: "DFlog.c",
    0x193: "DFpulley.c", 0x195: "DFbarrelanim.c", 0x19D: "DFlantern.c", 0x1A5: "MMP_barrel.c", 0x1AA: "MMP_moonrock.c",
    0x1E2: "SClevelcontrol.c", 0x1E3: "SCbirchtree.c", 0x1E4: "SCtotempole.c", 0x1E8: "SCtotemstrength.c",
    0x1F2: "DIMcannon.c", 0x1F3: "DIMlavasmash.c", 0x1F6: "DIMexplosion.c", 0x1F9: "DIMlevcontrol.c",
    0x201: "DIM2conveyor.c", 0x20E: "DIMbosstonsil.c", 0x211: "DIMbossspit.c", 0x223: "brokecannon.c",
    0x232: "walltorch.c", 0x236: "WMgeneralscales.c", 0x269: "DBpointmum.c", 0x287: "DBstealerworm.c",
    0x29D: "CRsnowbike.c", 0x2A0: "DRcloudrunner.c", 0x2A4: "CRsnowclaw.c", 0x2B0: "DRcagecontrol.c",
    0x2B2: "DRgeezer.c", 0x2B5: "DRvines.c", 0x2B9: "DRpushcart.c", 0x2BA: "DRhightop.c", 0x2BC: "DRpulley.c",
    0x2BD: "DRcradle.c", 0x2C3: "DRcavein.c", 0x2CE: "SPshopkeeper.c", 0x2CF: "SPscarab.c", 0x2DB: "WCpushblock.c",
    0x2FC: "LGTcontrollight.c", 0x178: "CFtreasRobo.c", 0x192: "DFcradle.c", 0x194: "DFbarrel.c"}
PROBABLE = {
    0x00F: "objfsa.c", 0x018: "modelfx.c", 0x019: "baddieControl.c", 0x047: "firstperson.c", 0x05C: "modanimeflash1.c",
    0x0CD: "core_snowworm.c", 0x0CE: "wall_crawler.c", 0x0D1: "baby_snowworm.c", 0x0D8: "MMP_cratercritter.c"}
FILES = {i: (n, e) for t, e in ((PROVEN, "proven"), (MATCHED, "matched"), (NAMED, "object name"), (PROBABLE, "probable"))
         for i, n in t.items()}

# Owner names where neither the file nor a single object gives one. The words come from strings of that DLL
# ("in snowFreeSnowCloud", "newseqobj %d: ...") or, for a class used by many objects, from what those objects are.
OWNERS = {
    0x002: "objseq", 0x007: "newclouds", 0x00C: "projgfx", 0x013: "waterfx", 0x017: "gameplay", 0x033: "n_rareware",
    0x04A: "pathcam", 0x0CC: "enemy", 0x0E4: "staff", 0x0F7: "warpPoint", 0x0FB: "door", 0x100: "projectileSwitch",
    0x102: "pressureSwitch", 0x106: "magicDust", 0x116: "seqDoor", 0x117: "useObject", 0x118: "seqobj",
    0x119: "newseqobj", 0x127: "infoText", 0x12C: "trigger", 0x1CC: "NW_mammoth", 0x1E1: "SC_lightfoot",
    0x1FF: "WORLDprops", 0x2CC: "SPItem", 0x2EF: "ARWCollectable", 0x2F0: "ARWRing", 0x0F6: "pushBlock",
    0x1A0: "SpiritPrize", 0x1D8: "SH_thorntail", 0x20C: "DIM_Boss", 0x1B4: "MMSH_Shrine",
    0x15D: "CFWindLift", 0x160: "CFCloudBaby", 0x16F: "GunPowderBarrel", 0x23D: "WM_WallCrawler", 0x24C: "VFP_DoorSwitch",
    0x2EA: "ARWArwing_2EA", 0x2ED: "ARWArwing_2ED"}

AUTO = re.compile(r"^(fn|lbl)_[0-9A-F]{8}$")
LINE = re.compile(r"^(\S+) = (\S+?):0x([0-9A-Fa-f]+); // type:(\w+)(?: size:0x([0-9A-Fa-f]+))?(.*)$")


def s16(v):
    return v - 0x10000 if v & 0x8000 else v


class Dol:
    def __init__(self, data):
        self.data = data
        h = struct.unpack(">64I", data[:256])
        self.sections = [(h[18 + i], h[36 + i], h[i], i < 7) for i in range(18) if h[36 + i]]

    def offset(self, a):
        for base, size, off, _ in self.sections:
            if base <= a < base + size:
                return a - base + off
        return None

    def u32(self, a):
        o = self.offset(a)
        return None if o is None else struct.unpack_from(">I", self.data, o)[0]


def from_disc(name, tmp):
    images = [p for p in (ROOT / "orig" / VERSION).iterdir() if p.suffix.lower() in (".iso", ".gcm", ".rvz", ".wia", ".wbfs", ".ciso", ".gcz", ".nfs", ".tgc")]
    if not images:
        raise SystemExit(f"Put your disc image in orig/{VERSION}/ first")
    subprocess.run([ROOT / "build" / "tools" / "dtk", "vfs", "cp", f"{images[0]}:{name}", tmp], check=True, stdout=subprocess.DEVNULL,
                   stderr=subprocess.DEVNULL)
    return (Path(tmp) / name.rsplit("/", 1)[1]).read_bytes()


class Game:
    def __init__(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.dol = Dol(from_disc("sys/main.dol", tmp))
            tab, objects = from_disc("files/OBJECTS.tab", tmp), from_disc("files/OBJECTS.bin", tmp)
        offsets = struct.unpack(f">{len(tab) // 4}I", tab)
        self.objects = collections.defaultdict(list)
        for o in offsets[:offsets.index(0xFFFFFFFF) - 1]:
            self.objects[struct.unpack_from(">H", objects, o + 0x50)[0]].append(
                objects[o + 0x58:o + 0x67].split(b"\0")[0].decode("latin1"))
        self.lines = SYMBOLS.read_text(encoding="utf-8").splitlines()
        self.names, self.size, self.at = {}, {}, {}
        self.data_size = {}
        for n, line in enumerate(self.lines):
            m = LINE.match(line)
            if not m:
                continue
            a = int(m[3], 16)
            if m[4] == "function":
                self.size[a] = int(m[5] or "0", 16)
            elif m[4] == "object":
                self.data_size[a] = int(m[5] or "0", 16)
            self.names[a], self.at[a] = m[1], n
        self.code = [a for a in sorted(self.size) if a >= 0x800066C0]
        self.index = {a: i for i, a in enumerate(self.code)}
        self.scan()
        self.read_descriptors()
        self.find_files()
        self.name_owners()

    def scan(self):
        """Constants, called functions and stored function addresses of each function."""
        self.constants, self.users = {}, collections.defaultdict(set)
        sdata2 = next((b, b + n) for b, n, _, _ in self.dol.sections if b == 0x803C80E0)
        for a in self.code:
            consts, high = set(), {}      # the debugger stub at 0x802841E0 uses r2 as an ordinary register
            for pc in range(a, a + self.size[a], 4):
                w = self.dol.u32(pc)
                op, rd, ra, im = w >> 26, (w >> 21) & 31, (w >> 16) & 31, w & 0xFFFF
                if op == 18 and not w & 2:
                    t = pc + (((w & 0x3FFFFFC) ^ 0x2000000) - 0x2000000)
                    if t in self.size and t != a:
                        self.users[t].add(a)
                elif 32 <= op <= 55 and ra == 2 and not 0x802841E0 <= a < 0x8028CD00 and sdata2[0] <= SDA2 + s16(im) < sdata2[1]:
                    consts.add(SDA2 + s16(im))
                elif op == 15 and ra == 0:
                    high[rd] = im << 16
                elif op == 14 and ra in high:
                    t = (high[ra] + s16(im)) & 0xFFFFFFFF
                    if t in self.size:
                        self.users[t].add(a)
            self.constants[a] = consts
        self.in_data = set()
        for base, size, _, text in self.dol.sections:
            if not text and base >= 0x802B2FA0:
                self.in_data |= {self.dol.u32(base + k) for k in range(0, size - 3, 4)} & self.size.keys()

    def read_descriptors(self):
        """id -> (descriptor, count, [initialise, release, slot 0, slot 1, ...]); placeholders have no functions."""
        self.dlls = {}
        for i in range(COUNT):
            d = self.dol.u32(TABLE + 4 * i)
            if not d:
                continue
            count = self.dol.u32(d + 12) >> 16
            if d >= SDA - 0x8000 or self.dol.u32(d) == 0xFFFFFFFF:
                self.dlls[i] = (d, 0, [])
                continue
            functions = [self.dol.u32(d + 16 + 4 * k) for k in range(count + 1)]
            if i == 5:      # the count of this one is stale; the pointers run up to the padding
                functions = [self.dol.u32(d + 16 + 4 * k) for k in range(24)]
            self.dlls[i] = (d, count, functions)

    def pool(self, lo, hi):
        p = collections.defaultdict(set)
        for f in self.code[lo:hi + 1]:
            for c in self.constants[f]:
                n = self.data_size.get(c, 0)
                if n in (4, 8):
                    o = self.dol.offset(c)
                    p[self.dol.data[o:o + n]].add(c)
        return p

    def find_files(self):
        """The range of functions each DLL certainly owns: id -> (first, last) as positions in self.code."""
        spans = {}
        by_const = collections.defaultdict(list)
        for i, f in enumerate(self.code):
            for c in self.constants[f]:
                by_const[c].append(i)
        intervals = [(min(v), max(v), None) for v in by_const.values()]
        for i, (_, _, functions) in self.dlls.items():
            own = functions
            if i == 0x115:   # its initialise and release point into DLL 02E
                own = functions[2:]
            p = [self.index[f] for f in own if f]
            if p:
                intervals.append((min(p), max(p), i))
        merged = []
        for lo, hi, i in sorted(intervals, key=lambda t: t[:2]):
            if merged and lo <= merged[-1][1]:
                merged[-1][1] = max(merged[-1][1], hi)
                merged[-1][2] += [] if i is None else [i]
            else:
                merged.append([lo, hi, [] if i is None else [i]])
        self.other_files = [(lo, hi) for lo, hi, ids in merged if not ids]
        cores = [(lo, hi, ids[0]) for lo, hi, ids in merged if ids]
        assert all(len(ids) < 2 for _, _, ids in merged), "two DLLs share a constant"
        for n, (lo, hi, i) in enumerate(cores):
            floor = cores[n - 1][1] + 1 if n else lo
            # Functions before the DLL's first known one: keep the longest run in which the first function is used only by
            # this file, and whose constants do not repeat a value of this file at another address.
            start, own = lo, self.pool(lo, hi)
            for g in range(lo - 1, floor - 1, -1):
                f = self.code[g]
                users = [self.index[u] for u in self.users[f]]
                here = self.pool(g, g)
                if any(v in own and not here[v] & own[v] for v in here):
                    break
                if users and f not in self.in_data and all(g <= u <= hi for u in users):
                    start = g
            spans[i] = (start, hi)
        self.spans = spans

    def name_owners(self):
        self.owner = {}
        for i, (d, count, functions) in self.dlls.items():
            names = list(dict.fromkeys(self.objects.get(i, [])))
            if i in OWNERS:
                o = OWNERS[i]
            elif len(names) == 1:
                o = names[0]
            elif i in FILES:
                o = FILES[i][0][:-2]
            elif names:
                prefix = names[0]
                for n in names[1:]:
                    while not n.startswith(prefix):
                        prefix = prefix[:-1]
                prefix = prefix.rstrip("_0123456789")
                o = prefix if len(prefix) >= 7 else names[0]
            else:
                o = self.effect_owner(i, functions) or f"dll_{i:03X}"
            self.owner[i] = re.sub(r"\W", "_", o)
        repeated = {o for o, n in collections.Counter(self.owner.values()).items() if n > 1}
        self.owner = {i: f"{o}_{i:03X}" if o in repeated else o for i, o in self.owner.items()}

    def effect_owner(self, i, functions):
        """Projectile effects print "<name Do>No Longer supported"; model effects call the modgfx interface."""
        if not 0x5B <= i < FIRST_OBJECT_DLL or len(functions) != 4 or not functions[3]:
            return None
        f, high, uses_modgfx = functions[3], {}, False
        for pc in range(f, f + self.size[f], 4):
            w = self.dol.u32(pc)
            op, rd, ra, im = w >> 26, (w >> 21) & 31, (w >> 16) & 31, w & 0xFFFF
            if op == 15 and ra == 0:
                high[rd] = im << 16
            elif op == 14 and ra in high:
                o = self.dol.offset((high[ra] + s16(im)) & 0xFFFFFFFF)
                m = o and re.match(rb"<(proj\w+) Do>", self.dol.data[o:o + 40])
                if m:
                    return m[1].decode()
            elif op == 32 and ra == 13 and SDA + s16(im) == 0x803C65AC:
                uses_modgfx = True
        return f"modgfx_{i:03X}" if uses_modgfx else None

    def slot_name(self, i, slot):
        if slot in (-2, -1):
            return ("initialise", "release")[slot + 2]
        if i >= FIRST_OBJECT_DLL and slot in OBJECT_SLOTS:
            return OBJECT_SLOTS[slot]
        if 0x5B <= i < FIRST_OBJECT_DLL and slot == 1:
            return "do"
        return f"func{slot:02X}"

    def function_names(self):
        """address -> (name, evidence)"""
        out = {}
        for i, (d, count, functions) in sorted(self.dlls.items()):
            o = self.owner[i]
            for k, f in enumerate(functions):
                if f and f not in out and self.names.get(f) and not (i == 0x115 and k < 2):
                    slot = k - 2
                    where = ("initialise pointer", "release pointer")[k] if k < 2 else f"slot {slot}"
                    out[f] = (f"{o}_{self.slot_name(i, slot)}", f"DLL 0x{i:03X} descriptor 0x{d:08X}, {where}", i)
            if i in self.spans:
                lo, hi = self.spans[i]
                for f in self.code[lo:hi + 1]:
                    if f not in out:
                        out[f] = (f"{o}_func00_{f:08X}", f"inside the source file of DLL 0x{i:03X}", i)
        return out

    # Small functions whose whole meaning can be read off mechanically.
    def decode(self, f):
        size = self.size[f]
        if not 4 <= size <= 28 or size % 4:
            return None
        ws = [self.dol.u32(f + k) for k in range(0, size, 4)]
        if ws[-1] != 0x4E800020 or any(w >> 26 in (16, 18, 19) for w in ws[:-1]):
            return None
        body = ws[:-1]
        if not body:
            return "Does nothing."
        loads = {32: "word", 34: "byte", 40: "unsigned halfword", 42: "signed halfword", 48: "float", 50: "double"}
        stores = {36: "word", 38: "byte", 44: "halfword", 52: "float", 54: "double"}
        reg = {}
        order = ["first", "second", "third", "fourth", "fifth", "sixth"]
        arg = lambda r: f"its {order[r - 3]} argument" if 3 <= r <= 8 else None
        done, result, fresult = [], None, None
        for w in body:
            op, rd, ra, im = w >> 26, (w >> 21) & 31, (w >> 16) & 31, w & 0xFFFF
            if op == 14 and ra == 0:
                reg[rd] = ("const", s16(im))
            elif op == 15 and ra == 0:
                reg[rd] = ("const", im << 16)
            elif op == 14 and reg.get(ra, ("",))[0] == "const":
                reg[rd] = ("const", (reg[ra][1] + s16(im)) & 0xFFFFFFFF)
            elif op == 14 and ra == 13:
                reg[rd] = ("const", SDA + s16(im))
            elif op in loads:
                if ra in (2, 13):
                    where = ("global", (SDA if ra == 13 else SDA2) + s16(im))
                elif reg.get(ra, ("",))[0] == "const":
                    where = ("global", (reg[ra][1] + s16(im)) & 0xFFFFFFFF)
                elif ra not in reg and arg(ra):
                    where = ("field", s16(im), arg(ra))
                elif reg.get(ra, ("",))[0] == "load" and reg[ra][1] == "word":
                    where = ("deref", s16(im), reg[ra][2])
                else:
                    return None
                reg[rd + (32 if op >= 48 else 0)] = ("load", loads[op], where)
            elif op in stores:
                v = reg.get(rd + (32 if op >= 48 else 0))
                if v is None:
                    v = ("arg", (arg(rd) if op < 48 else "its float argument" if rd == 1 else None))
                    if v[1] is None:
                        return None
                if ra in (2, 13):
                    where = ("global", (SDA if ra == 13 else SDA2) + s16(im))
                elif reg.get(ra, ("",))[0] == "const":
                    where = ("global", (reg[ra][1] + s16(im)) & 0xFFFFFFFF)
                elif ra not in reg and arg(ra):
                    where = ("field", s16(im), arg(ra))
                elif reg.get(ra, ("",))[0] == "load" and reg[ra][1] == "word":
                    where = ("deref", s16(im), reg[ra][2])
                else:
                    return None
                done.append((stores[op], where, v))
            elif w >> 26 == 31 and (w >> 1) & 0x3FF == 954 and ra == rd:      # extsb rN, rN
                v = reg.get(rd)
                if not v or v[0] != "load" or v[1] != "byte":
                    return None
                reg[rd] = ("load", "signed byte", v[2])
            else:
                return None

        def place(w):
            if w[0] == "global":
                return "`@%08X`" % w[1]
            if w[0] == "deref":
                return f"offset 0x{w[1]:X} of the structure that {place(w[2])} points to"
            return f"offset 0x{w[1]:X} of {w[2]}" if w[1] >= 0 else f"offset -0x{-w[1]:X} of {w[2]}"

        def value(v):
            if v[0] == "const":
                n = v[1]
                if n in self.size or n in self.at:
                    return "the address of `@%08X`" % n
                return str(n) if -1024 < n < 1024 else f"0x{n & 0xFFFFFFFF:X}"
            if v[0] == "arg":
                return v[1]
            if v[2][0] == "global" and self.dol.sections and 0x803C80E0 <= v[2][1] < 0x803D1E40 and v[1] in ("float", "double"):
                o = self.dol.offset(v[2][1])
                return "%.7g" % struct.unpack_from(">f" if v[1] == "float" else ">d", self.dol.data, o)[0]
            return f"the {v[1]} at {place(v[2])}"

        text = []
        for kind, where, v in done:
            text.append(f"writes {value(v)} to the {kind} at {place(where)}")
        if 3 in reg:
            text.append(f"returns {value(reg[3])}")
        elif 33 in reg:
            text.append(f"returns {value(reg[33])}")
        if not text:
            return None
        s = "; ".join(text) + "."
        return s[0].upper() + s[1:]


SLOT_TEXT = {
    "initialise": "Called when the DLL is loaded for the first user.",
    "release": "Called when the last user of the DLL is gone.",
    "init": "Sets up a new object from its placement data.",
    "update": "Runs the object's behaviour once a frame.",
    "updateLate": "Second pass over the object each frame, after hit detection.",
    "draw": "Draws the object.",
    "free": "Cleans up when the object is freed.",
    "getLoadFlags": "Returns the flags that say which extra buffers the object needs when it is created.",
    "getStateSize": "Returns the number of bytes of private state to allocate for the object (its field 0xB8).",
}


def describe(game, names, name_at):
    """Rows this script can write itself. Only the small functions that decode() understands completely."""
    rows = {}
    for f in sorted(game.size):
        text = game.decode(f)
        if not text:
            continue
        name, evidence, i = names.get(f, (name_at[f], "", None))
        role = name.rsplit("_", 1)[-1]
        if role == "getStateSize" and (m := re.match(r"Returns (\d+|0x[0-9A-F]+)\.$", text)):
            n = int(m[1], 0)
            text = f"Returns the size of the object's private state: 0x{n:X} bytes." if n else "Returns 0: the object has no private state."
        elif role == "getLoadFlags" and (m := re.match(r"Returns (-?\d+|0x[0-9A-F]+)\.$", text)):
            text = f"Returns the load flags of the object: 0x{int(m[1], 0) & 0xFFFFFFFF:X}."
        elif role in SLOT_TEXT and text == "Does nothing.":
            text = {"initialise": "Empty: nothing to do when the DLL is loaded.", "release": "Empty: nothing to do when the DLL is unloaded.",
                    "init": "Empty: the object needs no set-up.", "update": "Empty: the object has no per-frame behaviour.",
                    "updateLate": "Empty: the object does nothing after hit detection.", "draw": "Empty: the object draws nothing.",
                    "free": "Empty: nothing to clean up when the object is freed."}.get(role, text)
        text = re.sub(r"`@([0-9A-F]{8})`", lambda m: f"`{name_at.get(int(m[1], 16), '0x' + m[1])}`", text)
        rows[f] = (text, "auto: whole function decoded" + (f"; {evidence}" if evidence else ""))
    return rows


def write_tsv(rows, name_at, check):
    old = {}
    if TSV.exists():
        with TSV.open(encoding="utf-8", newline="") as f:
            for r in csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE):
                if not r["evidence"].startswith("auto:"):
                    old[int(r["address"], 16)] = (r["description"], r["evidence"])
    merged = {**rows, **old}
    out = ["address\tname\tdescription\tevidence"]
    out += [f"0x{a:08X}\t{name_at[a]}\t{d}\t{e}" for a, (d, e) in sorted(merged.items()) if a in name_at]
    if not check:
        TSV.parent.mkdir(parents=True, exist_ok=True)
        TSV.write_text("\n".join(out) + "\n", encoding="utf-8")
    return len(out) - 1


def unit_name(game, i):
    return f"dlls/{i:03X}/{FILES[i][0] if i in FILES else game.owner[i] + '.c'}"


def write_splits(game, check):
    text = SPLITS.read_text(encoding="utf-8")
    blocks = [b for b in re.split(r"\n(?=\S)", text.rstrip("\n")) if not re.match(r"dlls/", b)]
    blocks = [b.rstrip("\n") for b in blocks]
    units = []
    for i, (lo, hi) in game.spans.items():
        start, end = game.code[lo], game.code[hi] + game.size[game.code[hi]]
        after = game.code[hi + 1] if hi + 1 < len(game.code) else end
        end = after if after - end < 16 else end
        units.append((start, f"{unit_name(game, i)}:\n\t.text       start:0x{start:08X} end:0x{end:08X}"))
    for b in blocks[1:]:
        m = re.search(r"\.(?:text|init)\s+start:0x([0-9A-Fa-f]+)", b)
        units.append((int(m[1], 16) if m else 0, b))
    units.sort()
    if not check:
        SPLITS.write_text("\n\n".join([blocks[0]] + [u for _, u in units]) + "\n", encoding="utf-8")
    return sum(1 for _, u in units if u.startswith("dlls/"))


def write_doc(game, check):
    def size_of(functions):
        if len(functions) > 9 and functions[9] and (t := game.decode(functions[9])):
            m = re.match(r"Returns (\d+|0x[0-9A-F]+)\.$", t)
            return f"0x{int(m[1], 0):X}" if m else "varies"
        return "varies" if len(functions) > 9 and functions[9] else "-"
    rows = []
    for i in range(COUNT):
        if i not in game.dlls:
            rows.append(f"| {i:03X} | (null pointer) | | | | | | |")
            continue
        d, count, functions = game.dlls[i]
        objects = list(dict.fromkeys(game.objects.get(i, [])))
        shown = ", ".join(objects[:6]) + (f" and {len(objects) - 6} more" if len(objects) > 6 else "")
        if not functions:
            rows.append(f"| {i:03X} | (removed) | {shown} | `{d:08X}` | | | | |")
            continue
        lo, hi = game.spans.get(i, (None, None))
        span = f"`{game.code[lo]:08X}`-`{game.code[hi] + game.size[game.code[hi]]:08X}`" if lo is not None else ""
        source = f"`{FILES[i][0]}` ({FILES[i][1]})" if i in FILES else ""
        state = size_of(functions) if i >= FIRST_OBJECT_DLL else ""
        rows.append(f"| {i:03X} | `{game.owner[i]}` | {shown} | `{d:08X}` | {span} | {sum(1 for f in functions[3:] if f)} | {state} | {source} |")
    text = DOC_HEAD + "\n".join(rows) + "\n"
    if not check:
        DOC.parent.mkdir(parents=True, exist_ok=True)
        DOC.write_text(text, encoding="utf-8")


DOC_HEAD = """# DLL table

Generated by `python3 tools/name_dlls.py`; do not edit by hand.

The game is built from numbered modules that its own strings call DLLs. On the Nintendo 64 they were loaded from the
cartridge. Here they are all linked into the executable, and the loader only counts users and calls the set-up function.
The table at `0x802B79C0` has 782 entries, one pointer to a descriptor for each DLL id.

## Descriptor

| Offset | Type | Meaning |
|---|---|---|
| 0x00 | 3 words | Zero |
| 0x0C | u16 | Count: the number of the last slot + 2 |
| 0x0E | u16 | Zero |
| 0x10 | pointer | `initialise`, called by `dllLoad` when the DLL gets its first user |
| 0x14 | pointer | `release`, called by `dllUnload` when the last user is gone |
| 0x18 | pointer | Slot 0, always null |
| 0x18 + 4n | pointer | Slot n |

So count 9 means `initialise`, `release`, the empty slot 0 and slots 1 to 7. Any pointer can be null: callers test for that.
`dllLoad` returns the address of an entry in a table at `0x80327688`, and that entry holds descriptor + 0x18. A call to slot n
therefore reads the pointer at offset 4n of the loaded value.

## Slots of an object DLL

An object definition in `OBJECTS.bin` holds a DLL id at offset 0x50. The object keeps the loaded DLL in its field 0x68.

| Slot | Name here | Arguments | Called from |
|---|---|---|---|
| 1 | `init` | object, placement data, flag | `objInit` (`0x8002E7DC`) |
| 2 | `update` | object | `objUpdate` (`0x8002E510`), once a frame |
| 3 | `updateLate` | object | `objUpdateAll` (`0x80030248`), a second loop after hit detection |
| 4 | `draw` | object, four values passed through, visible flag | `objDraw` (`0x8003E998`) |
| 5 | `free` | object, flag | `objFreeInternals` (`0x8002DC98`) |
| 6 | `getLoadFlags` | object being created | `objSetupObjectActual` (`0x8002F1AC`): bits 0x2, 0x40, 0x100 and others choose the extra buffers |
| 7 | `getStateSize` | object, address of the buffer | `objGetAllocSize` (`0x8002ED80`) and `objSetupObjectActual`: bytes of private state, stored in object field 0xB8 |

`initialise`, `release`, `Init`, `control` (slot 2) and `draw` are the game's own words: retired DLLs print messages such as
`<platform1 control>No Longer supported` from exactly these slots. Slots 8 and up differ for each DLL.

Object types 0 and 0x1F (the two player characters) skip the DLL: `objInit`, `objUpdate`, `objDraw` and `objFreeInternals` call the player
code at `0x80292A1C`-`0x802B1358` directly.

## Removed DLLs

"(removed)" marks an id whose descriptor is only a stub. Some stubs hold -1 in the first word. The others are 8 zero bytes in
`.sdata`, too small to be a descriptor: `dllLoad` would read whatever follows them as the `initialise` pointer. **Unknown**: whether
any map can still create one of these objects.

## Table

Address ranges cover the functions that certainly belong to the file. "Slots" counts the filled slots. "State" is what
`getStateSize` returns. The last column gives the original source file name and how it is known:

- **proven**: a string in this executable, used by this DLL, holds the name.
- **matched**: the DLL has a clear counterpart in the debug executable, which names its file in an assert.
- **object name**: the debug executable names a file that is called the same as the object.
- **probable**: matched as well, but the two versions of the code differ more.

Without a file name in that column, the owner name comes from the object or was chosen here.

| Id | Owner | Objects | Descriptor | Code | Slots | State | Source file |
|---|---|---|---|---|---|---|---|
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--check", action="store_true", help="do not write anything")
    args = parser.parse_args()
    game = Game()
    names = game.function_names()
    generated = re.compile(r"^(?:%s)_(?:%s|func[0-9A-F]+(?:_[0-9A-F]{8})?)$" % (
        "|".join(re.escape(o) for o in sorted(set(game.owner.values()), key=len, reverse=True)),
        "|".join(["initialise", "release", "do", *OBJECT_SLOTS.values()])))
    wanted = {f: n for f, (n, _, _) in names.items()}
    for i, (d, count, functions) in game.dlls.items():
        if functions:
            wanted[d] = f"{game.owner[i]}_dll"
    wanted[TABLE] = "gDllTable"
    taken = {n for a, n in game.names.items() if a not in wanted}
    changed = 0
    name_at = dict(game.names)
    for a, name in sorted(wanted.items()):
        old = game.names.get(a)
        if old is None or old == name:
            continue
        if not (AUTO.match(old) or generated.match(old) or re.search(r"_dll$", old)):
            continue
        if name in taken:
            name = f"{name}_{a:08X}"
        n = game.at[a]
        game.lines[n] = re.sub(r"^\S+", name, game.lines[n], count=1)
        name_at[a] = name
        changed += 1
    names = {f: (name_at[f], e, i) for f, (_, e, i) in names.items()}
    if not args.check:
        SYMBOLS.write_text("\n".join(game.lines) + "\n", encoding="utf-8")
    rows = describe(game, names, name_at)
    described = write_tsv(rows, name_at, args.check)
    units = write_splits(game, args.check)
    write_doc(game, args.check)
    print(f"{changed} symbols renamed, {described} functions described, {units} DLL source files")


if __name__ == "__main__":
    main()
