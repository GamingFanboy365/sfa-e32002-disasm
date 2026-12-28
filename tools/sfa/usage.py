"""Which files of the disc the kiosk program does not use, and how that is known. See docs/unused_content.md."""
import re

from .audio import read_streams

NOT_NAMED = "no name in main.dol"
NOT_REQUESTED = "in the file table of main.dol, but never asked for"
ROOT_COPY = "copy in the root; the game reads terrain from the level folders"
NOT_LISTED = "not in audio/data/Streams.bin"
MARKER = "marker of the build tools"
OLD_TERRAIN = "old terrain format; the game reads .zlb.bin"
OLD_FOLDERS = ("frontend/", "swapcircle/", "Copy of swaphol/")
# Entries of the file table at 0x802BBABC that no loading call asks for (docs/unused_content.md)
NEVER_REQUESTED = {n + e for n in ("AUDIO", "SFX", "AMBIENT", "MUSIC", "MPEG", "DLLS") for e in (".bin", ".tab")} | {
    "MUSICACT.bin", "DLLSIMPO.bin"}
ROOT_TABLE = (0x802BBABC, 88)


def _table(dol):
    """The file names in the table of main.dol, in lower case."""
    offsets, addresses, sizes = ([int.from_bytes(dol[b + 4 * i:b + 4 * i + 4], "big") for i in range(18)] for b in (0, 0x48, 0x90))

    def at(address):
        for o, a, n in zip(offsets, addresses, sizes):
            if a <= address < a + n:
                return address - a + o
        raise ValueError(f"{address:#x} is not in main.dol")

    start, count = at(ROOT_TABLE[0]), ROOT_TABLE[1]
    names = (at(int.from_bytes(dol[start + 4 * i:start + 4 * i + 4], "big")) for i in range(count))
    return {dol[p:dol.index(b"\0", p)].decode("latin-1").lower() for p in names}


def unused_files(disc):
    """path -> reason, for every file that the kiosk program (sys/main.dol) has no way to read, as far as is known."""
    table = _table(disc.read("sys/main.dol"))
    listed = {s["name"].lower() for s in read_streams(disc.read("audio/data/Streams.bin"))}
    out = {}
    for path in disc.files:
        folder, _, name = path.rpartition("/")
        if not folder:
            if path.endswith(".changed"):
                out[path] = MARKER
            elif re.match(r"mod\d+\.", path):
                out[path] = ROOT_COPY
            elif path in NEVER_REQUESTED:
                out[path] = NOT_REQUESTED
            elif path.lower() not in table and path != "starfox.thp":
                out[path] = NOT_NAMED
        elif path.startswith("streams/"):
            if path[8:].rpartition(".")[0].lower() not in listed:
                out[path] = NOT_LISTED
        elif path.startswith((*OLD_FOLDERS, "musyxbin/", "modules/", "card/")) or path.endswith(".c.new"):
            out[path] = NOT_NAMED
        elif re.match(r"mod\d+\.(lzo\.)?bin$", name):
            out[path] = OLD_TERRAIN
    return out
