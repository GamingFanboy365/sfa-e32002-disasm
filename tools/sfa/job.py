"""What tools/extract.py runs: jobs, each of which turns some files of the disc into files people can open."""
import json
from typing import Callable, NamedTuple

CONVERTED = "converted"     # a common format: PNG, WAV, MIDI, glTF, AVI, JSON with named fields
UNPACKED = "unpacked"       # split or decompressed, but the contents are still in the game's own format
EMPTY = "empty"


class Job(NamedTuple):
    """`func(disc, out, *args)` does the work and returns a Result. It runs in another process, so it must be a function at the
    top level of a module, and the arguments must be plain values. `sources` are the disc files it accounts for."""
    kind: str               # the group that --only selects, such as "models"
    func: Callable
    args: tuple
    sources: tuple


class Result(NamedTuple):
    state: str
    outputs: list           # paths below the output folder, as strings with "/"
    note: str = ""          # anything that was left out or could not be read


def save(out, name, data):
    """Writes bytes, text or JSON to `out`/`name` and returns the name."""
    path = out / name
    path.parent.mkdir(parents=True, exist_ok=True)
    if isinstance(data, (bytes, bytearray)):
        path.write_bytes(data)
    elif isinstance(data, str):
        path.write_text(data, encoding="utf-8")
    else:
        path.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    return name
