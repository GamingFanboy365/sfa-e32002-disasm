"""Turns the sound files of the disc into WAV, MP3 and MIDI.

Four generations of formats lie on the disc:
  .adp                      music and speech that the disc drive streams (GameCube "disc track" ADPCM)
  .sdi .sam .pro .poo .son  MusyX, the sound library of the game: samples, project, instruments, songs
  AUDIO SFX MUSIC AMBIENT   the sound library of the Nintendo 64: banks of samples and compact MIDI songs
  MPEG                      speech of the Nintendo 64 version, MPEG audio
"""
import array
import collections
import functools
import hashlib
import posixpath
import re
import struct
import sys

from .audio import STREAM_RATE, read_defines, read_music, read_sfx, read_streams, read_wad
from .job import CONVERTED, EMPTY, UNPACKED, Job, Result, save

SAMPLES_PER_JOB = 7_000_000     # about a second of work
BROKEN = (ValueError, struct.error, IndexError)     # what reading a cut-off or garbled file ends in


def job(func):
    """For the functions that jobs() names: any trouble with the data becomes a ValueError that says which piece it was."""
    @functools.wraps(func)
    def run(disc, out, *args):
        try:
            return func(disc, out, *args)
        except BROKEN as e:
            raise ValueError(f"{func.__name__}{args}: broken data ({e})") from e
    return run


# ---------------------------------------------------------------------------------------------------------------- WAV

def wav(pcm, rate, channels=1, root=None, loop=None):
    """A 16-bit WAV file. `root` is the MIDI key that plays the sample at `rate`; `loop` is (first sample, one past the last)."""
    chunks = [(b"fmt ", struct.pack("<HHIIHH", 1, channels, rate, rate * 2 * channels, 2 * channels, 16)), (b"data", pcm)]
    if root is not None or loop:
        smpl = struct.pack("<9I", 0, 0, 1_000_000_000 // max(rate, 1), 60 if root is None else root, 0, 0, 0, 1 if loop else 0, 0)
        if loop:
            smpl += struct.pack("<6I", 0, 0, loop[0], loop[1] - 1, 0, 0)
        chunks.append((b"smpl", smpl))
    body = b"".join(name + struct.pack("<I", len(data)) + data + b"\0" * (len(data) & 1) for name, data in chunks)
    return b"RIFF" + struct.pack("<I", len(body) + 4) + b"WAVE" + body


def little(samples):
    """The bytes of an array of numbers, lowest byte first."""
    if sys.byteorder == "big":
        samples = array.array(samples.typecode, samples)
        samples.byteswap()
    return samples.tobytes()


# ----------------------------------------------------------------------------------------------- streams (.adp files)
#
# 32 bytes hold 28 samples of the left and the right channel. Byte 0 is for the left and byte 1 for the right channel; bytes 2 and 3
# repeat them. High half: one of four filters that predict a sample from the two before it. Low half: how far the 4-bit differences are
# shifted down. In the other 28 bytes the low half is left and the high half is right.
#
#   guess  = (before * K1 + before_that * K2 + 32) >> 6     limited to 22 bits
#   sample = (difference << 12 >> shift << 6) + guess       kept with 6 extra bits; what is heard is sample >> 6, limited to 16 bits
#
# The disc has 580 million of these samples, so the usual case, where no limit is reached, is written for speed: one function per filter,
# with the 28 steps written out, and the check for the limits afterwards on many samples at once.

FILTERS = ((0, 0), (60, 0), (115, -52), (98, -55))
BLOCKS = 24                     # blocks that are decoded before the limits are checked
SAMPLE_MAX = (1 << 21) - 1


def _step_function(k1, k2, count, shift, offset, nibbles=False):
    """Makes a function (a, b, x, table) that decodes the `count` codes in x[offset:]; a and b are the two samples before, b the newer
    one. They take turns: each new sample goes into the name that holds the older one. With `nibbles`, each byte holds two codes with a
    table for each half, and the function gets the two factors p and q as well."""
    steps, bytes_read = [], count // 2 if nibbles else count
    for i in range(count):
        new, old = ("a", "b") if i % 2 == 0 else ("b", "a")
        code = f"{'hl'[i % 2]}[x{i // 2}]" if nibbles else f"t[x{i}]"
        terms = [f"{old} * {k1}"] * bool(k1) + [f"{new} * {k2}"] * bool(k2) + [code]
        steps.append(f"({new} := ({' + '.join(terms)}) >> {shift})")
    names = ", ".join(["_"] * offset + [f"x{i}" for i in range(bytes_read)])
    scope = {}
    exec(f"def step(a, b, x, {'h, l, p, q' if nibbles else 't'}):\n    {names} = x\n    return ({', '.join(steps)})\n", scope)
    return scope["step"]


def _signed4(n):
    return n - 16 if n > 7 else n


def _stream_tables():
    """For each channel and shift: what each of the 256 possible bytes adds, with the 32 for rounding, before the >> 6."""
    return [[[((_signed4(b >> 4 if side else b & 15) << 12 >> shift) << 12) + 32 for b in range(256)] for shift in range(16)]
            for side in (0, 1)]


STREAM_STEPS = [_step_function(k1, k2, 28, 6, 4) for k1, k2 in FILTERS]
STREAM_TABLES = _stream_tables()
# High bytes of samples that are so far from the limits that the guess cannot have been outside either, for each shift.
SAFE_HIGH = [bytes(b for b in range(256) if (b if b < 128 else 255 - b) < 127 - (0x8000 >> shift >> 8)) for shift in range(16)]
SIGN = bytes(128) + b"\xff" * 128


def _stream_exact(rows, side, a, b):
    """The careful way, for blocks that may have reached a limit. Returns the low and high bytes of the samples, and the last two."""
    out = []
    for x in rows:
        kind, shift = x[side] >> 4, x[side] & 15
        table = STREAM_TABLES[side][shift]
        block = STREAM_STEPS[kind](a, b, x, table)
        if max(max(block), -min(block)) + (0x200000 >> shift) > SAMPLE_MAX:
            k1, k2 = FILTERS[kind]
            block = []
            for code in x[4:]:
                guess = (b * k1 + a * k2 + 32) >> 6
                a, b = b, ((table[code] - 32) >> 6) + max(-SAMPLE_MAX - 1, min(SAMPLE_MAX, guess))
                block.append(b)
            out += [max(-0x8000, min(0x7FFF, v >> 6)) for v in block]
        else:
            out += [v >> 6 for v in block]
            a, b = block[26], block[27]
    raw = little(array.array("h", out))
    return raw[0::2], raw[1::2], a, b


def decode_stream(data, side):
    """One channel of a stream: the low and the high bytes of its samples."""
    low, high = [], []
    a = b = 0
    tables, steps = STREAM_TABLES[side], STREAM_STEPS
    for at in range(0, len(data), 32 * BLOCKS):
        part = data[at:at + 32 * BLOCKS]
        heads = part[side::32]
        if max(heads) > 0x3F:
            raise ValueError(f"unknown filter in the blocks at {at:#x}")
        rows = list(struct.iter_unpack("32B", part))
        a0, b0, out = a, b, []
        for x, head in zip(rows, heads):
            block = steps[head >> 4](a, b, x, tables[head & 15])
            out += block
            a, b = block[26], block[27]
        # Shifting all numbers at once moves the 16 bits that are heard to bytes 1 and 2 of each four.
        lo = None
        try:
            raw = (int.from_bytes(little(array.array("i", out)), "little") << 2).to_bytes(4 * len(out) + 1, "little")
            lo, hi, top = raw[1:-1:4], raw[2::4], raw[3::4]
            shift = min((h & 15 for h in set(heads) if h > 15), default=15)
            if top != hi.translate(SIGN) or hi.translate(None, SAFE_HIGH[shift]):
                lo = None
        except OverflowError:
            pass
        if lo is None:
            lo, hi, a, b = _stream_exact(rows, side, a0, b0)
        low.append(lo)
        high.append(hi)
    return b"".join(low), b"".join(high)


SAME_HALVES = bytes(i * 17 for i in range(16))


def is_mono(data):
    """True when both channels of a stream are the same."""
    if data[0::32] != data[1::32]:
        return False
    rest = bytearray(data)
    for i in range(4):
        rest[i::32] = bytes(len(data) // 32)
    return not rest.translate(None, SAME_HALVES)


def stream_wav(data):
    """Returns the WAV file and the number of channels: 1 when left and right are the same."""
    data = data[:len(data) // 32 * 32]
    channels = 1 if is_mono(data) else 2
    pcm = bytearray(len(data) // 32 * 28 * 2 * channels)
    for side in range(channels):
        pcm[2 * side::2 * channels], pcm[2 * side + 1::2 * channels] = decode_stream(data, side)
    return wav(pcm, STREAM_RATE, channels), channels


@job
def stream_job(disc, out, paths):
    """Decodes the files in `paths`, which have the same size; equal ones only once."""
    listed = {}
    if STREAM_LIST in disc:
        for s in read_streams(disc.read(STREAM_LIST)):
            listed[s["name"].lower()] = s["id"]
    done, outputs, notes = {}, [], []
    for path in paths:
        data = disc.read(path)
        name = path[:-4]
        if len(data) < 32:
            notes.append(f"{path} is empty")
            continue
        key = hashlib.sha1(data).digest()
        try:
            file = (out / done[key]).read_bytes() if key in done else stream_wav(data)[0]
        except ValueError as e:
            notes.append(f"{path}: {e}")
            continue
        outputs.append(save(out, name + ".wav", file))
        done[key] = outputs[-1]
        if name.split("/", 1)[1].lower() not in listed:
            notes.append(f"{path} is not in {STREAM_LIST}")
        if len(data) % 32:
            notes.append(f"{path}: the last {len(data) % 32} bytes are no whole block")
    return Result(CONVERTED if outputs else EMPTY, outputs, "; ".join(notes))


@job
def stream_list_job(disc, out):
    """streams/streams.json: the game's list, then the files that it does not name."""
    paths = stream_files(disc)
    files = {p.split("/", 1)[1][:-4].lower(): p for p in paths}
    entries, listed, by_size = [], set(), collections.defaultdict(list)
    for s in read_streams(disc.read(STREAM_LIST)):
        path = files.get(s["name"].lower())
        listed.add(path)
        entries.append({"id": s["id"], "name": s["name"], "volume": s["volume"], "unk3": s["unk3"], "in_game_list": True,
                        "file": path and path[:-4] + ".wav"})
    missing = [e["name"] for e in entries if not e["file"]]
    for p in listed - {None}:
        by_size[disc.files[p][1]].append(p)
    others = [p for p in paths if p not in listed]
    for path in others:
        data = disc.read(path)
        same = sorted(p[:-4] + ".wav" for p in by_size[len(data)] if disc.read(p) == data)
        entries.append({"id": None, "name": path[len("streams/"):-4], "in_game_list": False, "file": path[:-4] + ".wav", "same_as": same})
    alone = sum(not e["same_as"] for e in entries if not e["in_game_list"])
    note = f"{len(entries) - len(others)} entries; {len(others)} files are not in the list, {alone} of them without a listed copy"
    if missing:
        note += "; no file for " + ", ".join(missing)
    return Result(CONVERTED, [save(out, "streams/streams.json", entries)], note)


# ------------------------------------------------------------------------------------------------- MusyX samples and projects

MUSYX = ("audio/starfoxs", "audio/starfoxm", "musyxbin/global/global", "musyxbin/starfox/starfox")
OLD_NAMES = "musyxbin/starfox/starfox"      # the only project with a C header, which names its sounds
STREAM_LIST = "audio/data/Streams.bin"

MusyxSample = collections.namedtuple("MusyxSample", "id key rate count loop offset size coefs loop_state")


def dsp_size(count):
    return (count + 13) // 14 * 8


def read_sample_list(sdi):
    """.sdi: 32 bytes for each sample, a word FFFFFFFF, then 40 bytes for each with what the decoder needs."""
    out = []
    for at in range(0, len(sdi) - 31, 32):
        ident, _, offset, _, key, _, rate, count, loop, loop_size, info = struct.unpack_from(">2H2I2BH4I", sdi, at)
        if ident == 0xFFFF:
            break
        if info + 40 > len(sdi):
            raise ValueError(f"sample {ident}: its decoder values are outside of the file")
        _, _, _, old, new, *coefs = struct.unpack_from(">H2B2h16h", sdi, info)
        kind, count = count >> 24, count & 0xFFFFFF
        if kind:
            raise ValueError(f"sample {ident}: unknown sample type {kind}")
        out.append(MusyxSample(ident, key, rate, count, (loop, loop + loop_size) if loop_size else None, offset, dsp_size(count),
                               tuple(coefs), (old, new)))
    return out


def _dsp_tables():
    """What each byte adds, for each scale: first for its high half, then for its low half, with the 1024 for rounding."""
    return [[[(_signed4(half(b)) << scale + 11) + 1024 for b in range(256)] for half in (lambda b: b >> 4, lambda b: b & 15)]
            for scale in range(16)]


DSP_TABLES = _dsp_tables()
DSP_STEP = _step_function("p", "q", 14, 11, 1, nibbles=True)


def decode_dsp(data, count, coefs, state=(0, 0)):
    """GameCube DSP ADPCM: 8 bytes hold 14 samples. The first byte picks one of eight pairs of factors and the scale."""
    out, frames = array.array("h"), list(struct.iter_unpack("8B", data[:dsp_size(count)]))
    a, b = state
    for at in range(0, len(frames), 32):
        part = frames[at:at + 32]
        a0, b0, block = a, b, []
        for x in part:
            head = x[0]
            k = head >> 3 & 14
            got = DSP_STEP(a, b, x, *DSP_TABLES[head & 15], coefs[k], coefs[k + 1])
            block += got
            a, b = got[12], got[13]
        try:
            out.extend(array.array("h", block))     # fails when a sample is outside of 16 bits
            continue
        except OverflowError:
            a, b = a0, b0
        for x in part:
            k, tables = x[0] >> 3 & 14, DSP_TABLES[x[0] & 15]
            for i in range(14):
                v = (b * coefs[k] + a * coefs[k + 1] + tables[i & 1][x[1 + i // 2]]) >> 11
                a, b = b, max(-0x8000, min(0x7FFF, v))
                out.append(b)
    del out[count:]
    return out


MACRO_NAMES = {     # names of the MusyX editor, see docs/formats.md
    0x00: "end", 0x01: "stop", 0x02: "splitKey", 0x03: "splitVel", 0x04: "waitTicks", 0x05: "loop", 0x06: "goto", 0x07: "waitMs",
    0x08: "playMacro", 0x09: "sendKeyOff", 0x0A: "splitMod", 0x0C: "setAdsr", 0x0D: "scaleVolume", 0x0E: "panning", 0x0F: "envelope",
    0x10: "startSample", 0x11: "stopSample", 0x12: "keyOff", 0x13: "splitRnd", 0x14: "fadeIn", 0x16: "setAdsrCtrl", 0x17: "rndNote",
    0x18: "addNote", 0x19: "setNote", 0x1C: "vibrato", 0x21: "scaleVolumeDls", 0x22: "mod2Vibrange", 0x25: "gosub", 0x28: "trapEvent",
    0x29: "untrapEvent", 0x31: "setAgeCount", 0x33: "pitchWheelRange", 0x36: "setPriority", 0x38: "ageCountSpeed",
    0x47: "spanSelect", 0x58: "modeSelect", 0x5A: "srcModeSelect"}
MACRO_CALLS = {0x02, 0x03, 0x06, 0x08, 0x0A, 0x13, 0x25, 0x28}      # commands that continue in another macro


def read_macro(data):
    """A macro is a list of commands of two words. The lowest 7 bits of the first word are the command."""
    commands = []
    for a, b in struct.iter_unpack(">2I", data[:len(data) & ~7]):
        op = a & 0x7F
        c = {"command": MACRO_NAMES.get(op, f"0x{op:02X}"), "words": f"{a:08X} {b:08X}"}
        if op == 0x10:
            c["sample"] = a >> 8 & 0xFFFF
        elif op in MACRO_CALLS:
            c["macro"], c["step"] = a >> 16, b & 0xFFFF
        elif op == 0x19:
            c["key"] = a >> 8 & 0x7F
        elif op == 0x07 and b >> 16 != 0xFFFF:
            c["ms"] = b >> 16
        commands.append(c)
    return commands


def read_pool(poo):
    """.poo: macros, tables, key maps and layers. Returns them by number; the numbers of key maps have 0x4000 added and those of
    layers 0x8000."""
    parts = []
    for at in struct.unpack_from(">4I", poo, 0):
        part = {}
        while at and at + 8 <= len(poo):
            size, ident = struct.unpack_from(">IH", poo, at)
            if size == 0xFFFFFFFF:
                break
            if size < 8 or at + size > len(poo):
                raise ValueError(f"broken entry at {at:#x}")
            part[ident] = poo[at + 8:at + size]
            at += size
        parts.append(part)
    macros, tables, keymaps, layers = parts
    return {
        "macros": {i: read_macro(d) for i, d in macros.items()},
        "tables": {i: d.hex() for i, d in tables.items()},
        "keymaps": {i: [{"key": k, "object": o, "transpose": t, "pan": p, "priority": pr}
                        for k, (o, t, p, pr) in enumerate(struct.iter_unpack(">HbBh2x", d)) if o != 0xFFFF]
                    for i, d in keymaps.items()},
        "layers": {i: [{"object": o, "low_key": lo, "high_key": hi, "transpose": t, "volume": v, "priority": pr, "surround": s, "pan": p}
                       for o, lo, hi, t, v, pr, s, p in struct.iter_unpack(">H2BbBb2B3x", d[4:4 + 12 * struct.unpack_from(">I", d)[0]])]
                   for i, d in layers.items()}}


def read_id_list(data, at):
    """Numbers that end with 0xFFFF; one with bit 15 set starts a range, and the next one ends it."""
    out = []
    while True:
        n = struct.unpack_from(">H", data, at)[0]
        at += 2
        if n == 0xFFFF:
            return out
        if n & 0x8000:
            out += range(n & 0x7FFF, struct.unpack_from(">H", data, at)[0] + 1)
            at += 2
        else:
            out.append(n)


def read_groups(pro):
    """.pro: groups of sounds, or of instruments with the songs that use them."""
    groups, p = [], 0
    while p + 0x28 <= len(pro):
        end, ident, kind = struct.unpack_from(">I2H", pro, p)
        if not p < end <= len(pro):
            break
        at = struct.unpack_from(">8I", pro, p + 8)
        g = {"id": ident, "kind": "sounds" if kind == 1 else "songs"}
        for name, a in zip(("macros", "samples", "tables", "keymaps", "layers"), at):
            g[name] = read_id_list(pro, a)
        if kind == 1:
            count = struct.unpack_from(">H", pro, at[5])[0]
            g["sounds"] = [dict(zip(("id", "object", "priority", "voices", "velocity", "pan", "key"),
                                    struct.unpack_from(">2H5B", pro, at[5] + 4 + 10 * k))) for k in range(count)]
        else:
            for name, a in (("instruments", at[5]), ("drums", at[6])):
                g[name] = {}
                while struct.unpack_from(">H", pro, a)[0] != 0xFFFF:
                    o, priority, voices, program = struct.unpack_from(">H3B", pro, a)
                    g[name][program] = {"object": o, "priority": priority, "voices": voices}
                    a += 6
            g["songs"] = {}
            for a in range(at[7], end - 83, 84):
                rows = struct.iter_unpack("5B", pro[a + 4:a + 84])
                g["songs"][struct.unpack_from(">H", pro, a)[0]] = [
                    dict(zip(("program", "volume", "pan", "reverb", "chorus"), r)) for r in rows]
        groups.append(g)
        p = end
    return groups


def samples_of(pool, number, seen=None):
    """The samples that a macro, key map or layer can play, through everything it calls."""
    seen = set() if seen is None else seen
    if number in seen:
        return []
    seen.add(number)
    out = []
    if number & 0x8000 or number & 0x4000:
        for entry in pool["layers" if number & 0x8000 else "keymaps"].get(number, []):
            out += samples_of(pool, entry["object"], seen)
    else:
        for c in pool["macros"].get(number, []):
            if "sample" in c:
                out.append(c["sample"])
            elif "macro" in c:
                out += samples_of(pool, c["macro"], seen)
    return list(dict.fromkeys(out))


def short_name(name):
    """The names in the C header end with the name of the macro template, such as `_a_basicvolnote`."""
    return re.sub(r"_a_(basic|looped)volnote$", "", name)


def load_musyx(disc, base):
    return read_groups(disc.read(base + ".pro")), read_pool(disc.read(base + ".poo")), read_sample_list(disc.read(base + ".sdi"))


def name_sounds(disc):
    """Number of a sound in the old project -> its name in the C header."""
    path = OLD_NAMES + ".h"
    return read_defines(disc.read(path).decode("latin-1"))["SFX"] if path in disc else {}


def names_by_contents(disc):
    """Names for samples, found through the old project: contents -> name of the sound that plays it."""
    if any(OLD_NAMES + e not in disc for e in (".h", ".pro", ".poo", ".sdi", ".sam")):
        return {}
    try:
        groups, pool, samples = load_musyx(disc, OLD_NAMES)
    except BROKEN:                          # its own job reports this
        return {}
    data = disc.read(OLD_NAMES + ".sam")
    contents = {s.id: hashlib.sha1(data[s.offset:s.offset + s.size]).digest() for s in samples}
    defines, names = name_sounds(disc), {}
    for g in groups:
        for sound in g.get("sounds", []):
            if sound["id"] in defines:
                for i in samples_of(pool, sound["object"]):
                    if i in contents:
                        names.setdefault(contents[i], short_name(defines[sound["id"]]))
    return names


@job
def musyx_sample_job(disc, out, base, first, last):
    samples = read_sample_list(disc.read(base + ".sdi"))[first:last]
    names, outputs, notes = names_by_contents(disc), [], []
    total = disc.files[base + ".sam"][1]
    for s in samples:
        if s.offset + s.size > total:
            notes.append(f"sample {s.id} runs past the end of {base}.sam")
            continue
        data = disc.read(base + ".sam", s.offset, s.size)
        name = musyx_file(base, s.id, names.get(hashlib.sha1(data).digest()))
        outputs.append(save(out, name, wav(little(decode_dsp(data, s.count, s.coefs)), s.rate, 1, s.key & 0x7F, s.loop)))
    return Result(CONVERTED, outputs, "; ".join(notes))


def musyx_file(base, ident, name):
    return f"sounds/{base}/{ident:04}{'_' + name if name else ''}.wav"


def used_sounds(disc):
    """Number of a MusyX sound -> numbers of the game's sound list that play it."""
    used = collections.defaultdict(list)
    if "audio/data/Sfx.bin" in disc:
        for s in read_sfx(disc.read("audio/data/Sfx.bin")):
            for n in s["sounds"]:
                used[n].append(s["id"])
    return used


@job
def musyx_project_job(disc, out, base):
    """<base>.json: everything in the project, with the WAV files that each sound and instrument plays."""
    groups, pool, samples = load_musyx(disc, base)
    names = names_by_contents(disc)
    data = disc.read(base + ".sam")
    files = {s.id: musyx_file(base, s.id, names.get(hashlib.sha1(data[s.offset:s.offset + s.size]).digest())) for s in samples}
    game, defines = (used_sounds(disc) if base.startswith("audio/") else {}), name_sounds(disc) if base == OLD_NAMES else {}
    by_sound, by_song = collections.defaultdict(list), set()
    for g in groups:
        for s in g.get("sounds", []):
            s["name"] = defines.get(s["id"])
            s["in_game_list"] = game.get(s["id"], [])
            s["files"] = [files[i] for i in samples_of(pool, s["object"]) if i in files]
            for i in samples_of(pool, s["object"]):
                by_sound[i].append(s["id"])
        for part in ("instruments", "drums"):
            for e in g.get(part, {}).values():
                found = [i for i in samples_of(pool, e["object"]) if i in files]
                e["files"] = [files[i] for i in found]
                by_song.update(found)
    listed = []
    for s in samples:
        listed.append({"id": s.id, "file": files[s.id], "rate": s.rate, "key": s.key, "samples": s.count, "loop": s.loop,
                       "sounds": by_sound.get(s.id, []), "in_an_instrument": s.id in by_song,
                       "used": s.id in by_song or any(game.get(n) for n in by_sound.get(s.id, []))})
    outputs = [save(out, f"sounds/{base}.json", {"samples": listed, "groups": groups, **pool})]
    if base + ".h" in disc:
        outputs.append(save(out, f"sounds/{base}.h", disc.read(base + ".h")))
    unused = sum(not s["used"] for s in listed)
    if base.startswith("audio/"):
        note = f"{len(listed)} samples, {unused} that no instrument and no sound in the game's list plays"
    else:
        note = f"{len(listed)} samples of an earlier project that the game does not load"
    return Result(CONVERTED, outputs, note)


@job
def sound_list_job(disc, out):
    """sounds/sfx.json: the game's list of sound effects with the WAV files that each can play."""
    names, files, known = names_by_contents(disc), {}, {}
    for base in ("audio/starfoxs", "audio/starfoxm"):
        if base + ".pro" not in disc:
            continue
        groups, pool, samples = load_musyx(disc, base)
        data = disc.read(base + ".sam")
        where = {s.id: musyx_file(base, s.id, names.get(hashlib.sha1(data[s.offset:s.offset + s.size]).digest())) for s in samples}
        for g in groups:
            for s in g.get("sounds", []):
                known[s["id"]] = s
                files.setdefault(s["id"], [where[i] for i in samples_of(pool, s["object"]) if i in where])
    entries = read_sfx(disc.read("audio/data/Sfx.bin"))
    missing = set()
    for e in entries:
        missing.update(n for n in e["sounds"] if n not in known)
        e["sounds"] = [{"id": n, "weight": w, "files": files.get(n, [])} for n, w in zip(e.pop("sounds"), e.pop("weights"))]
    note = f"{len(entries)} sounds"
    if missing:
        note += "; not in the projects: " + ", ".join(map(str, sorted(missing)))
    return Result(CONVERTED, [save(out, "sounds/sfx.json", entries)], note)


@job
def filler_job(disc, out, paths):
    same = len({hashlib.sha1(disc.read(p)).digest() for p in paths}) == 1
    return Result(EMPTY, [], "filler, random letters and signs" + (", the same in all of these files" if same and len(paths) > 1 else ""))


# ------------------------------------------------------------------------------------------------------------------- songs

def variable(n):
    """A number as MIDI files write it: 7 bits in each byte."""
    out = bytearray([n & 0x7F])
    while n > 0x7F:
        n >>= 7
        out.insert(0, n & 0x7F | 0x80)
    return bytes(out)


def meta(kind, data):
    return bytes((0xFF, kind)) + variable(len(data)) + data


def tempo(microseconds):
    return meta(0x51, max(1, min(0xFFFFFF, microseconds)).to_bytes(3, "big"))


# Order of events at the same time: notes end before settings change, and those change before new notes start.
OFF, SETTING, ON, LAST = range(4)


def midi(tracks, division):
    """Tracks are lists of (tick, order, bytes)."""
    out = [struct.pack(">4sI3H", b"MThd", 6, 1, len(tracks), division)]
    for events in tracks:
        body, now = bytearray(), 0
        for tick, _, data in sorted(events, key=lambda e: e[:2]):
            body += variable(tick - now) + data
            now = tick
        body += b"\0" + meta(0x2F, b"")
        out.append(struct.pack(">4sI", b"MTrk", len(body)) + body)
    return b"".join(out)


def clamp7(n):
    return max(0, min(127, n))


SONG_DIVISION = 384             # ticks in a quarter note of a MusyX song
SPECIAL_CONTROLS = {104, 105, 106}      # commands to the player: 104 ends a loop, 105 and 106 pick an instrument


def read_wheel(data, at, start, value):
    """Changes of pitch or modulation: pairs of time and difference, each of one byte, or two if bit 7 is set. 80 00 ends them."""
    out, tick = [], start
    while at + 1 < len(data):
        if data[at] == 0x80 and data[at + 1] == 0:
            return out
        pair = []
        for bits in (15, 15):
            if data[at] & 0x80:
                n, size = (data[at] & 0x7F) << 8 | data[at + 1], 15
                at += 2
            else:
                n, size = data[at], 7
                at += 1
            pair.append((n, size))
        tick += pair[0][0]
        n, size = pair[1]
        value += n - (1 << size) if n >> size - 1 else n
        out.append((tick, value))
    raise ValueError("a list of pitch changes has no end")


def read_song(data):
    """A MusyX song (.son, or one of midi.wad). Returns tempo changes, the notes of its up to 64 tracks and what they are made of."""
    if len(data) < 0x58:
        raise ValueError("too short for a song")
    track_at, region_at, channel_at, tempo_at, bpm = struct.unpack_from(">5I", data)
    if channel_at + 64 > len(data) or track_at + 256 > len(data):
        raise ValueError("the lists are outside of the file")
    tempos = [(0, bpm & 0x7FFFFFFF)]
    while tempo_at and tempo_at + 8 <= len(data) and data[tempo_at:tempo_at + 4] != b"\xff" * 4:
        tempos.append(struct.unpack_from(">2I", data, tempo_at))
        tempo_at += 8
    tracks = []
    for number in range(64):
        at = struct.unpack_from(">I", data, track_at + 4 * number)[0]
        if not at:
            continue
        channel, events, begins = data[channel_at + number] & 15, [], []
        program, notes, loop, end = None, [], None, 0
        while True:
            start, prog, volume, region, transpose, louder = struct.unpack_from(">I2B2xh2b", data, at)
            if region < 0:
                if region == -2:
                    target = struct.unpack_from(">H", data, at + 10)[0]
                    if target < len(begins):
                        loop = (begins[target], start)
                end = max(end, start)
                break
            begins.append(start)
            at += 12
            if prog != 0xFF:
                events.append((start, SETTING, bytes((0xC0 | channel, prog & 127))))
            if volume != 0xFF:
                events.append((start, SETTING, bytes((0xB0 | channel, 7, volume & 127))))
            p = struct.unpack_from(">I", data, region_at + 4 * region)[0]
            _, pitch_at, mod_at = struct.unpack_from(">3I", data, p)
            p, tick = p + 12, start
            while True:
                delta, x, y = struct.unpack_from(">H2B", data, p)
                tick += delta
                p += 4
                if x == 0xFF and y == 0xFF:
                    break
                if x & 0x80:
                    if y & 0x80 and y & 127 not in SPECIAL_CONTROLS:
                        events.append((tick, SETTING, bytes((0xB0 | channel, y & 127, x & 127))))
                    elif y == 0:
                        events.append((tick, SETTING, bytes((0xC0 | channel, x & 127))))
                    else:
                        events.append((tick, SETTING, meta(1, f"player command {y:#x}, value {x & 127}".encode())))
                elif x or y:                    # both zero: only time passes
                    length = struct.unpack_from(">H", data, p)[0]
                    p += 2
                    key, velocity = clamp7(x + transpose), clamp7(y + louder)
                    notes.append((tick, key))
                    events.append((tick, ON, bytes((0x90 | channel, key, velocity))))
                    events.append((tick + max(length, 1), OFF, bytes((0x80 | channel, key, 64))))
                    end = max(end, tick + length)
            if pitch_at:
                for t, v in read_wheel(data, pitch_at, start, 0x2000):
                    if t <= tick:           # the player drops what lies after the end of the region
                        v = max(0, min(0x3FFF, v))
                        events.append((t, SETTING, bytes((0xE0 | channel, v & 127, v >> 7))))
            if mod_at:
                for t, v in read_wheel(data, mod_at, start, 0):
                    if t <= tick:
                        events.append((t, SETTING, bytes((0xB0 | channel, 1, max(0, min(0x3FFF, v)) >> 7))))
        if loop:
            events += [(loop[0], SETTING, meta(6, b"loopStart")), (loop[1], LAST, meta(6, b"loopEnd"))]
        tracks.append({"track": number, "channel": channel, "events": events, "notes": notes, "loop": loop, "end": end})
    return tempos, tracks


def song_midi(data, name="", setup=None):
    """Returns the MIDI file and a summary. `setup` has program, volume, pan, reverb and chorus of the 16 channels."""
    tempos, tracks = read_song(data)
    first = [(0, SETTING, meta(3, name.encode()))] + [(t, SETTING, tempo(60_000_000 // max(1, b))) for t, b in tempos]
    used = sorted({t["channel"] for t in tracks if t["notes"]})
    if setup:
        for c in used:
            s = setup[c]
            first += [(0, SETTING, bytes((0xC0 | c, s["program"] & 127)))]
            for number, name in ((7, "volume"), (10, "pan"), (91, "reverb"), (93, "chorus")):
                first.append((0, SETTING, bytes((0xB0 | c, number, s[name] & 127))))
    out = midi([first] + [t["events"] for t in tracks if t["events"]], SONG_DIVISION)
    loops = [t["loop"] for t in tracks if t["loop"]]
    return out, {"tempo": tempos[0][1], "tracks": len(tracks), "notes": sum(len(t["notes"]) for t in tracks), "channels": used,
                 "seconds": round(ticks_to_seconds(max((t["end"] for t in tracks), default=0), tempos), 2),
                 "loops": bool(loops)}


def ticks_to_seconds(end, tempos):
    seconds = 0
    for (tick, bpm), (after, _) in zip(tempos, tempos[1:] + [(end, 0)]):
        seconds += max(0, min(after, end) - tick) * 60 / SONG_DIVISION / max(1, bpm)
    return seconds


def all_notes(data):
    return collections.Counter(n for t in read_song(data)[1] for n in t["notes"])


def song_setups(disc, base):
    """Number of a song -> the settings of its channels, from all groups of a project."""
    out = {}
    if base + ".pro" in disc:
        for g in read_groups(disc.read(base + ".pro")):
            out.update(g.get("songs", {}))
    return out


def song_files(disc):
    return sorted(p for p in disc.files if p.lower().endswith(".son"))


@job
def wad_job(disc, out):
    """The songs of the game. midi.wad has no names, but some songs also lie in musyxbin/ under a name, in an earlier state."""
    wad = disc.read("audio/midi.wad")
    setups = {**song_setups(disc, "audio/starfoxm"), **song_setups(disc, "audio/starfoxs")}
    listed = collections.defaultdict(list)
    if "audio/data/Music.bin" in disc:
        for m in read_music(disc.read("audio/data/Music.bin")):
            listed[m["song"]].append(m["id"])
    old = {}
    for path in song_files(disc):
        try:
            old.setdefault(posixpath.basename(path)[:-4], all_notes(disc.read(path)))
        except BROKEN:
            pass
    songs, outputs, notes = [], [], []
    for i, (offset, size) in enumerate(read_wad(wad)):
        data = wad[offset:offset + size]
        try:
            mine = all_notes(data)
            score, name = max(((sum((mine & o).values()) / max(1, sum((mine | o).values())), n) for n, o in old.items()), default=(0, ""))
            name = f"{i:03}_{name}" if score >= 0.5 else f"{i:03}"
            file, info = song_midi(data, name, setups.get(i))
        except BROKEN as e:
            notes.append(f"song {i}: {e}")
            continue
        outputs.append(save(out, f"songs/audio/{name}.mid", file))
        songs.append({"song": i, "file": outputs[-1], **info, "same_notes_as_old_song": round(score, 2) if score >= 0.5 else None,
                      "in_game_list": listed.get(i, []), "setup": setups.get(i)})
    outputs.append(save(out, "songs/audio/songs.json", songs))
    notes.append(f"{len(songs)} songs, {sum(not s['in_game_list'] for s in songs)} that audio/data/Music.bin does not name")
    return Result(CONVERTED, outputs, "; ".join(notes))


@job
def old_song_job(disc, out, path):
    """A .son file of an earlier project. The project has settings for songs by number only; the C header names five of them."""
    base = OLD_NAMES if path.startswith(posixpath.dirname(OLD_NAMES) + "/") else None
    name, setup = posixpath.basename(path)[:-4], None
    if base and base + ".h" in disc:
        numbers = {n: i for i, n in read_defines(disc.read(base + ".h").decode("latin-1"))["SNG"].items()}
        setup = song_setups(disc, base).get(numbers.get(name))
    file, info = song_midi(disc.read(path), name, setup)
    return Result(CONVERTED, [save(out, f"songs/{path[:-4]}.mid", file)],
                  f"earlier song, not loaded by the game; {info['notes']} notes" + ("" if setup else ", instruments not known"))


@job
def music_list_job(disc, out):
    rows = struct.iter_unpack(">3H10s", disc.read("audio/data/Music.bin"))
    songs = [{"id": r[0], "song": r[1], "unk4": r[2], "unk6": r[3].hex()} for r in rows]
    return Result(CONVERTED, [save(out, "songs/music.json", songs)], f"{len(songs)} entries; see songs/audio/songs.json for the files")


# --------------------------------------------------------------------------------- left over from the Nintendo 64: sample banks

def _vadpcm_function():
    """Makes f(older, newer, e, c, d) for half a frame: eight samples from the two before it and the eight differences. c and d are
    the two rows of the code book. Every sample is a sum over the two samples before this half and the differences so far."""
    sums = []
    for i in range(8):
        terms = [f"a * c{i}", f"b * d{i}"] + [f"e{j} * d{i - 1 - j}" for j in range(i)] + [f"(e{i} << 11)"]
        sums.append(f"({' + '.join(terms)}) >> 11")
    names = [", ".join(f"{n}{i}" for i in range(8)) for n in "ecd"]
    scope = {}
    exec(f"def step(a, b, e, c, d):\n    {names[0]} = e\n    {names[1]} = c\n    {names[2]} = d\n    return [{', '.join(sums)}]\n", scope)
    return scope["step"]


VADPCM_STEP = _vadpcm_function()
VADPCM_CODES = [[(_signed4(b >> 4) << s, _signed4(b & 15) << s) for b in range(256)] for s in range(16)]


def decode_vadpcm(data, book):
    """Nintendo 64 ADPCM: 9 bytes hold 16 samples. The first byte is the scale and the row of the code book."""
    out, a, b = [], 0, 0
    for x in struct.iter_unpack("9B", data[:len(data) // 9 * 9]):
        codes, (c, d) = VADPCM_CODES[x[0] >> 4], book[(x[0] & 15) % len(book)]
        for half in (x[1:5], x[5:9]):
            e = [n for byte in half for n in codes[byte]]
            got = VADPCM_STEP(a, b, e, c, d)
            if max(got) > 0x7FFF or min(got) < -0x8000:
                got = [max(-0x8000, min(0x7FFF, v)) for v in got]
            out += got
            a, b = got[6], got[7]
    return array.array("h", out)


def read_bank(ctl):
    """The control part of a bank of the Nintendo 64 sound library ("B1"). Returns its instruments and its samples by place."""
    magic, count = struct.unpack_from(">2H", ctl)
    if magic != 0x4231 or not count:
        raise ValueError("not a bank of sounds")
    banks, waves = [], {}

    def sound(at):
        env, key, wave, pan, volume, flags = struct.unpack_from(">3I3B", ctl, at)
        attack, decay, release, attack_volume, decay_volume = struct.unpack_from(">3i2B", ctl, env)
        low_vel, high_vel, low_key, high_key, root, detune = struct.unpack_from(">5Bb", ctl, key)
        if wave not in waves:
            base, size, kind = struct.unpack_from(">2IB", ctl, wave)
            loop_at, book_at = struct.unpack_from(">2I", ctl, wave + 12)
            w = {"index": len(waves), "offset": base, "size": size, "adpcm": kind == 0, "loop": None, "key": root, "rate": None}
            if kind == 0:
                order, rows = struct.unpack_from(">2i", ctl, book_at)
                if order != 2 or not 1 <= rows <= 16:
                    raise ValueError(f"sample at {wave:#x}: broken code book")
                values = struct.unpack_from(f">{16 * rows}h", ctl, book_at + 8)
                w["book"] = [(values[16 * r:16 * r + 8], values[16 * r + 8:16 * r + 16]) for r in range(rows)]
            if loop_at:
                start, end, times = struct.unpack_from(">3I", ctl, loop_at)
                if times and end > start:
                    w["loop"] = (start, end)
                    w["state"] = struct.unpack_from(">16h", ctl, loop_at + 12) if kind == 0 else None
            waves[wave] = w
        return {"sample": waves[wave]["index"], "volume": volume, "pan": pan, "keys": [low_key, high_key], "velocities": [low_vel, high_vel],
                "root_key": root, "detune": detune, "attack_us": attack, "decay_us": decay, "release_us": release,
                "attack_volume": attack_volume, "decay_volume": decay_volume, "unk_flags": flags}

    def instrument(at):
        volume, pan, priority, _ = struct.unpack_from(">4B", ctl, at)
        effects = struct.unpack_from(">8B", ctl, at + 4)
        bend, n = struct.unpack_from(">2h", ctl, at + 12)
        return {"volume": volume, "pan": pan, "priority": priority, "tremolo": effects[:4], "vibrato": effects[4:], "bend_range": bend,
                "sounds": [sound(p) for p in struct.unpack_from(f">{n}I", ctl, at + 16)]}

    for at in struct.unpack_from(f">{count}I", ctl, 4):
        n, _, rate, drums = struct.unpack_from(">hHiI", ctl, at)
        places = struct.unpack_from(f">{n}I", ctl, at + 12)
        banks.append({"rate": rate, "drums": instrument(drums) if drums else None,
                      "instruments": [instrument(p) if p else None for p in places]})
        for w in waves.values():
            w["rate"] = w["rate"] or rate
    return banks, sorted(waves.values(), key=lambda w: w["index"])


def old_sound_list(disc):
    """The sound effects of the Nintendo 64 version: 14 bytes for each, numbered from 1."""
    if "AUDIO.tab" not in disc or "AUDIO.bin" not in disc:
        return []
    tab = read_tab(disc.read("AUDIO.tab"))
    rows = struct.iter_unpack(">H6B3H", disc.read("AUDIO.bin", tab[0], (tab[1] - tab[0]) // 14 * 14))
    return [(i, r) for i, r in enumerate(rows, 1) if r[0] & 0x7FFF]


def read_tab(data):
    """Offsets that end with FFFFFFFF."""
    values = struct.unpack(f">{len(data) // 4}I", data[:len(data) & ~3])
    return list(values[:values.index(0xFFFFFFFF)]) if 0xFFFFFFFF in values else list(values)


OUTPUT_RATE = 22050             # of the sound library in the Nintendo 64 version


@job
def bank_job(disc, out, name):
    """SFX, MUSIC and AMBIENT: a bank and its samples."""
    ctl_at, data_at, end = read_tab(disc.read(name + ".tab"))[:3]
    banks, waves = read_bank(disc.read(name + ".bin", ctl_at, data_at - ctl_at))
    data = disc.read(name + ".bin", data_at, end - data_at)
    outputs, notes = [], []
    for w in waves:
        raw = data[w["offset"]:w["offset"] + w["size"]]
        if len(raw) < w["size"]:
            notes.append(f"sample {w['index']} is cut off")
        if w["adpcm"]:
            pcm = decode_vadpcm(raw, w["book"])
        else:
            pcm = array.array("h", struct.unpack(f">{len(raw) // 2}h", raw[:len(raw) & ~1]))
        loop = w["loop"] and (w["loop"][0], min(w["loop"][1], len(pcm)))
        w["file"], w["samples"], key = f"sounds/{name}/{w['index']:04}.wav", len(pcm), min(w["key"], 127)
        if name == "SFX":           # the player for sound effects takes the key as a change of speed: 60 is the speed of its output
            w["rate"], key = round(OUTPUT_RATE * 2 ** ((w["key"] - 60) / 12)), 60
        outputs.append(save(out, w["file"], wav(little(pcm), w["rate"], 1, key, loop if loop and loop[1] > loop[0] else None)))
    listed = [{k: w[k] for k in ("file", "rate", "key", "samples", "loop")} for w in waves]
    if name == "SFX":
        named = {r[0] for _, r in old_sound_list(disc)}
        places = [s["sample"] for b in banks for i in b["instruments"] if i for s in i["sounds"]]
        used = {n for k, n in enumerate(places, 1) if k in named}
        for n, entry in enumerate(listed):
            entry["in_old_sound_list"] = n in used
        notes.append(f"{len(waves) - len(used)} of them are not in the sound list of AUDIO.bin either")
    outputs.append(save(out, f"sounds/{name}.json", {"samples": listed, "banks": banks}))
    notes.insert(0, f"{len(waves)} samples of the Nintendo 64 version; the game does not load them")
    return Result(CONVERTED, outputs, "; ".join(notes))


# ------------------------------------------------------------------------------------------ left over: songs, speech, sound lists

class PackedTrack:
    """Reads the bytes of a compressed track: FE hh ll nn repeats nn bytes from hhll bytes before the FE; FE FE is a plain FE."""

    def __init__(self, data, at):
        self.data, self.at, self.repeat = data, at, iter(b"")

    def byte(self):
        for b in self.repeat:
            return b
        b = self.data[self.at]
        self.at += 1
        if b != 0xFE:
            return b
        if self.data[self.at] == 0xFE:
            self.at += 1
            return b
        back, count = self.data[self.at] << 8 | self.data[self.at + 1], self.data[self.at + 2]
        start = self.at - 1 - back
        if start < 0:
            raise ValueError(f"a repeat at {self.at - 1:#x} starts before the song")
        self.repeat = iter(self.data[start:start + count])
        self.at += 3
        return self.byte()

    def number(self):
        n = 0
        while True:
            b = self.byte()
            n = n << 7 | b & 0x7F
            if b < 0x80:
                return n


def compact_midi(data, name=""):
    """A compact MIDI song of the Nintendo 64 sound library: 16 tracks, one for each channel, with the length of a note in the note."""
    offsets, division = struct.unpack_from(">16I", data), struct.unpack_from(">I", data, 64)[0]
    if not 0 < division < 0x8000 or any(o >= len(data) for o in offsets):
        raise ValueError("not a song")
    tracks, notes, programs = [[(0, SETTING, meta(3, name.encode()))]], 0, set()
    for channel, at in enumerate(offsets):
        if not at:
            continue
        track, tick, status, events = PackedTrack(data, at), 0, 0, []
        byte, number = track.byte, track.number
        while True:
            tick += number()
            b = byte()
            if b == 0xFF:                       # does not change the status that later events may leave out
                kind = byte()
                if kind == 0x51:
                    events.append((tick, SETTING, meta(0x51, bytes((byte(), byte(), byte())))))
                elif kind == 0x2E:
                    events.append((tick, SETTING, meta(6, b"loopStart")))
                    byte(), byte()
                elif kind == 0x2D:              # times, times left, distance back to the start; the player reads these unpacked
                    times = data[track.at]
                    track.at += 6
                    events.append((tick, LAST, meta(6, b"loopEnd" if times in (0, 255) else f"loopEnd, {times} times".encode())))
                elif kind == 0x2F:
                    break
                else:
                    raise ValueError(f"channel {channel}: unknown event FF {kind:02X}")
                continue
            if b >= 0x80:
                status, b = b, byte()
            kind = status & 0xF0
            if kind == 0x90:
                velocity, length = byte(), number()
                events.append((tick, ON, bytes((status, b & 127, velocity & 127))))
                events.append((tick + max(length, 1), OFF, bytes((0x80 | status & 15, b & 127, 64))))
                notes += 1
            elif kind in (0xC0, 0xD0):
                events.append((tick, SETTING, bytes((status, b & 127))))
                if kind == 0xC0:
                    programs.add(b)
            elif kind in (0x80, 0xA0, 0xB0, 0xE0):
                events.append((tick, SETTING, bytes((status, b & 127, byte() & 127))))
            else:
                raise ValueError(f"channel {channel}: unknown event {status:02X}")
        tracks.append(events)
    return midi(tracks, division), {"tracks": len(tracks) - 1, "notes": notes, "programs": sorted(programs)}


@job
def old_audio_job(disc, out):
    """AUDIO.bin: a list of sounds, two collections of songs, and settings for the reverb."""
    tab, data = read_tab(disc.read("AUDIO.tab")), disc.read("AUDIO.bin")
    if len(tab) < 4:
        raise ValueError("AUDIO.tab is too short")
    outputs, notes, sounds, files = [], [], [], []
    if "SFX.tab" in disc and "SFX.bin" in disc:
        ctl_at, ctl_end = read_tab(disc.read("SFX.tab"))[:2]
        for bank in read_bank(disc.read("SFX.bin", ctl_at, ctl_end - ctl_at))[0]:
            for i in bank["instruments"]:
                files += [f"sounds/SFX/{s['sample']:04}.wav" for s in i["sounds"]] if i else []
    clips = disc.files["MPEG.tab"][1] // 4 if "MPEG.tab" in disc else 0
    for i, r in old_sound_list(disc):
        number, file = r[0] & 0x7FFF, None              # both kinds count from 1
        if r[0] & 0x8000:
            file = f"sounds/MPEG/{number - 1:04}.mp3" if 0 < number < clips else None
        elif 0 < number <= len(files):
            file = files[number - 1]
        sounds.append({"id": i, "file": file, "volume": r[1], "lowest_volume": r[2], "pitch_percent": r[3], "pan": r[4], "reverb": r[5],
                       "flags": r[6], "unk8": r[7], "near": r[8], "far": r[9]})
    outputs.append(save(out, "sounds/AUDIO.json", sounds))
    for part, folder in ((1, "songs/AUDIO/music"), (2, "songs/AUDIO/ambient")):
        block = data[tab[part]:tab[part + 1]]
        magic, count = struct.unpack_from(">2H", block)
        if magic != 0x5331:
            notes.append(f"part {part} is no collection of songs")
            continue
        songs = []
        for i in range(count):
            at, size = struct.unpack_from(">2I", block, 4 + 8 * i)
            try:
                file, info = compact_midi(block[at:at + size], f"{i:03}")
            except BROKEN as e:
                notes.append(f"{folder} {i}: {e}")
                continue
            outputs.append(save(out, f"{folder}/{i:03}.mid", file))
            songs.append({"song": i, "file": outputs[-1], **info, "empty": not info["notes"]})
        outputs.append(save(out, folder + ".json", songs))
        notes.append(f"{folder}: {len(songs)} songs, {sum(s['empty'] for s in songs)} without notes")
    reverbs = []
    for at, end in zip(tab[3:], tab[4:]):
        if end - at < 8:
            continue
        count, length = struct.unpack_from(">2I", data, at)
        if 8 + 32 * count > end - at:
            notes.append(f"reverb settings at {at:#x}: too many parts")
            continue
        names = ("input", "output", "feedback", "feedforward", "gain", "chorus_rate", "chorus_depth", "lowpass")
        sections = [dict(zip(names, struct.unpack_from(">8i", data, at + 8 + 32 * k))) for k in range(count)]
        reverbs.append({"length": length, "sections": sections})
    outputs.append(save(out, "sounds/AUDIO_reverb.json", reverbs))
    return Result(CONVERTED, outputs, "; ".join(notes) + "; Nintendo 64 version, the game does not load it")


MPEG_RATES = {3: (44100, 48000, 32000), 2: (22050, 24000, 16000), 0: (11025, 12000, 8000)}
MPEG_KBPS = {True: (0, 32, 40, 48, 56, 64, 80, 96, 112, 128, 160, 192, 224, 256, 320),
             False: (0, 8, 16, 24, 32, 40, 48, 56, 64, 80, 96, 112, 128, 144, 160)}


def mpeg_frame(data, at):
    """Length in bytes, samples, rate and channels of the MPEG layer III frame at `at`, or None."""
    if at + 4 > len(data) or data[at] != 0xFF or data[at + 1] & 0xE6 != 0xE2:
        return None
    version, kbps, rate = data[at + 1] >> 3 & 3, data[at + 2] >> 4, data[at + 2] >> 2 & 3
    if version == 1 or kbps in (0, 15) or rate == 3:
        return None
    rate, first = MPEG_RATES[version][rate], version == 3
    size = (144 if first else 72) * MPEG_KBPS[first][kbps] * 1000 // rate + (data[at + 2] >> 1 & 1)
    return size, 1152 if first else 576, rate, 1 if data[at + 3] >> 6 == 3 else 2


def read_clip(data):
    """Follows the frames of an MP3 file. Returns rate, channels, seconds, and the number of bytes that are no whole frame."""
    at = samples = 0
    rate = channels = None
    while True:
        f = mpeg_frame(data, at)
        if not f or at + f[0] > len(data):
            return rate, channels, round(samples / rate, 3) if rate else 0, len(data) - at
        at, samples, rate, channels = at + f[0], samples + f[1], f[2], f[3]


@job
def speech_job(disc, out):
    tab, total = struct.unpack(f">{disc.files['MPEG.tab'][1] // 4}I", disc.read("MPEG.tab")), disc.files["MPEG.bin"][1]
    outputs, clips, notes, named = [], [], [], {r[0] & 0x7FFF for _, r in old_sound_list(disc) if r[0] & 0x8000}
    for i, (at, end) in enumerate(zip(tab, tab[1:])):
        if end <= at:
            break
        if end > total:
            notes.append(f"clip {i} runs past the end")
            continue
        data = disc.read("MPEG.bin", at, end - at)
        rate, channels, seconds, rest = read_clip(data)
        if not rate:
            notes.append(f"clip {i} does not start with an MPEG frame")
        if rest and data[-rest:] == b"\xff" * rest:      # 8 or 10 bytes of filler
            data, rest = data[:-rest], 0
        outputs.append(save(out, f"sounds/MPEG/{i:04}.mp3", data))
        clips.append({"clip": i, "file": outputs[-1], "rate": rate, "channels": channels, "seconds": seconds, "bytes_after_last_frame": rest,
                      "in_old_sound_list": i + 1 in named})
    outputs.append(save(out, "sounds/MPEG.json", clips))
    notes.append(f"{len(clips)} clips of the Nintendo 64 version, {sum(c['seconds'] for c in clips) / 60:.0f} minutes; the game does not load them")
    notes.append(f"{sum(not c['in_old_sound_list'] for c in clips)} of them are not in the sound list of AUDIO.bin either")
    return Result(CONVERTED, outputs, "; ".join(notes))


@job
def old_list_job(disc, out):
    """SFXACTIONS, SFXEVENTS, SFXINDEX, INSTRUMENTS: small lists whose fields are not known."""
    outputs = []
    if "SFXACTIONS.bin" in disc:
        rows = struct.iter_unpack(">H14s", disc.read("SFXACTIONS.bin"))
        rows = [{"index": i, "number": r[0], "unk2": r[1].hex()} for i, r in enumerate(rows)]
        outputs.append(save(out, "sounds/SFXACTIONS.json", [r for r in rows if r["number"] or r["unk2"].strip("0")]))
    if "SFXEVENTS.bin" in disc and "SFXEVENTS.tab" in disc:
        data, tab = disc.read("SFXEVENTS.bin"), read_tab(disc.read("SFXEVENTS.tab"))
        fields = ("type", "unk1", "unk2", "unk4")
        outputs.append(save(out, "sounds/SFXEVENTS.json", [
            [dict(zip(fields, r)) for r in struct.iter_unpack(">2BHi", data[a:b])] for a, b in zip(tab, tab[1:])]))
    if "SFXINDEX.tab" in disc:
        outputs.append(save(out, "sounds/SFXINDEX.json", read_tab(disc.read("SFXINDEX.tab"))))
    note = "numbers of the Nintendo 64 version, meaning not known"
    if "INSTRUMENTS.bin" in disc:
        note += "; INSTRUMENTS.bin is " + ("an empty list" if disc.read("INSTRUMENTS.bin") == b"\xff\xff" else "not read")
    return Result(UNPACKED, outputs, note)


# -------------------------------------------------------------------------------------------------------------------- jobs

def stream_files(disc):
    return sorted(p for p in disc.files if p.startswith("streams/") and p.lower().endswith(".adp"))


def jobs(disc):
    groups = collections.defaultdict(list)
    for p in stream_files(disc):
        groups[disc.files[p][1]].append(p)
    for _, paths in sorted(groups.items(), reverse=True):       # the long ones first, so that no long one is left at the end
        yield Job("streams", stream_job, (paths,), tuple(paths))
    if STREAM_LIST in disc:
        yield Job("streams", stream_list_job, (), (STREAM_LIST,))

    for base in MUSYX:
        sources = tuple(base + e for e in (".sdi", ".sam", ".pro", ".poo", ".h") if base + e in disc)
        if base + ".sdi" in disc and base + ".sam" in disc:
            try:
                samples = read_sample_list(disc.read(base + ".sdi"))
            except BROKEN:                      # the job runs into the same and reports it
                samples = []
                yield Job("sounds", musyx_sample_job, (base, 0, None), sources[:2])
            first = total = 0
            for i, s in enumerate(samples):
                total += s.count
                if total >= SAMPLES_PER_JOB or i == len(samples) - 1:
                    yield Job("sounds", musyx_sample_job, (base, first, i + 1), sources[:2])
                    first, total = i + 1, 0
        if all(base + e in disc for e in (".sdi", ".sam", ".pro", ".poo")):
            yield Job("sounds", musyx_project_job, (base,), sources)
    if "audio/data/Sfx.bin" in disc:
        yield Job("sounds", sound_list_job, (), ("audio/data/Sfx.bin",))
    filler = tuple(sorted(p for p in disc.files if re.fullmatch(r"audio/data/Empty\d+\.bin", p)))
    if filler:
        yield Job("sounds", filler_job, (filler,), filler)
    for name in ("SFX", "MUSIC", "AMBIENT"):
        if name + ".bin" in disc and name + ".tab" in disc:
            yield Job("sounds", bank_job, (name,), (name + ".tab", name + ".bin"))
    if "MPEG.bin" in disc and "MPEG.tab" in disc:
        yield Job("sounds", speech_job, (), ("MPEG.tab", "MPEG.bin"))
    lists = tuple(p for p in ("SFXACTIONS.bin", "SFXEVENTS.bin", "SFXEVENTS.tab", "SFXINDEX.tab", "INSTRUMENTS.bin") if p in disc)
    if lists:
        yield Job("sounds", old_list_job, (), lists)

    if "audio/midi.wad" in disc:
        yield Job("songs", wad_job, (), ("audio/midi.wad",))
    if "audio/data/Music.bin" in disc:
        yield Job("songs", music_list_job, (), ("audio/data/Music.bin",))
    for path in song_files(disc):
        yield Job("songs", old_song_job, (path,), (path,))
    if "AUDIO.bin" in disc and "AUDIO.tab" in disc:
        yield Job("songs", old_audio_job, (), ("AUDIO.tab", "AUDIO.bin"))
