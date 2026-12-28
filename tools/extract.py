#!/usr/bin/env python3
"""Extracts the assets of Star Fox Adventures (E3 2002 kiosk disc) from your own disc image.

    python3 tools/extract.py game.iso                         everything, to assets/
    python3 tools/extract.py game.iso --out folder            somewhere else
    python3 tools/extract.py game.iso --only models textures  some kinds only
    python3 tools/extract.py game.iso --files "warlock/*"     only what comes from these disc files
    python3 tools/extract.py game.iso --unused                only what the finished game does not use
    python3 tools/extract.py game.iso --raw                   also an unchanged copy of every file, in raw/
    python3 tools/extract.py --kinds                          the kinds, and what each one makes

No game data comes with this script: bring your own image (.iso or .gcm), or a folder with extracted files. It needs Python 3.9 or
newer and nothing else. The output is game data: keep it to yourself. assets/ is ignored by git.

A file that no converter knows is copied to raw/ as it is, so nothing on the disc is left out. manifest.json says for every file on
the disc what became of it, and for a file that the game itself does not use, how that is known.
"""
import argparse
import collections
import concurrent.futures
import fnmatch
import hashlib
import importlib
import json
import os
import sys
import time
import traceback
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sfa.disc import ROOT, find_disc  # noqa: E402
from sfa.job import CONVERTED, EMPTY, UNPACKED, Job, Result  # noqa: E402
from sfa.usage import unused_files  # noqa: E402

# kind -> (module in tools/sfa with a jobs() function, what it makes)
KINDS = {
    "textures": ("pictures", "every different texture as PNG, and where each one is used"),
    "pictures": ("pictures", "title cards, splash screen, memory card icons, storyboards, TPL: PNG"),
    "text": ("world", "the text of all languages as JSON, font pictures as PNG"),
    "objects": ("world", "object definitions: JSON"),
    "maps": ("world", "maps with their objects, world map, warps, game bits: JSON"),
    "models": ("models", "characters and objects: glTF (.glb)"),
    "terrain": ("models", "landscapes, by block and as whole maps: glTF (.glb)"),
    "streams": ("sound", "speech and music streams: WAV"),
    "sounds": ("sound", "sound effects and instruments: WAV, and lists: JSON"),
    "songs": ("sound", "sequenced music: MIDI"),
    "video": ("video", "films: AVI"),
    "data": ("gamedata", "all other tables: JSON"),
}
MAIN_DOL_SHA1 = "03ad768abf1dfb6cb207f70b4b4cbe8b70fa16b5"
PACKED_IMAGES = {b"RVZ\x01": "RVZ", b"WIA\x01": "WIA", b"CISO": "CISO", b"\x01\xC0\x0B\xB1": "GCZ", b"7z\xBC\xAF": "7z", b"PK\x03\x04": "ZIP"}
LISTED = 12             # manifest.json names the outputs of a disc file up to this many, and only counts them above
RAW = "raw copy"
FAILED = "FAILED"
RANK = {CONVERTED: 0, UNPACKED: 1, EMPTY: 2, RAW: 3, FAILED: 4}


def copy_raw(disc, out, path):
    """Copies one file without changing it."""
    target = out / "raw" / path
    target.parent.mkdir(parents=True, exist_ok=True)
    size = (disc.files.get(path) or disc.system[path])[1]
    with target.open("wb") as f:
        for start in range(0, size, 1 << 24):
            f.write(disc.read(path, start, 1 << 24))
    return Result(RAW if size else EMPTY, [f"raw/{path}"])


def open_disc(source):
    if source and Path(source).is_file():
        with open(source, "rb") as f:
            packed = PACKED_IMAGES.get(f.read(4))
        if packed:
            raise SystemExit(f"{source} is a {packed} file. Unpack it to a plain .iso first (Dolphin: right click, Convert File, ISO).")
    try:
        disc = find_disc(source)
    except (OSError, ValueError) as e:
        raise SystemExit(f"Cannot read the disc: {e}")
    if "sys/main.dol" in disc.system and hashlib.sha1(disc.read("sys/main.dol")).hexdigest() != MAIN_DOL_SHA1:
        print("Warning: this is not the E3 2002 kiosk disc (GSAJ01) that this script was written for. Expect failures.")
    return disc


def collect(disc, kinds):
    """The jobs of the wanted kinds."""
    jobs = []
    for module in dict.fromkeys(KINDS[k][0] for k in kinds):
        jobs += [j for j in importlib.import_module(f"sfa.{module}").jobs(disc) if j.kind in kinds]
    return jobs


_disc = None


def _start(source):
    global _disc
    _disc = find_disc(source)


def _run(func, args, out):
    try:
        return func(_disc, Path(out), *args), None
    except Exception:       # one broken file must not stop the rest; it is reported and makes the exit code 1
        return Result(FAILED, [], traceback.format_exc().strip().splitlines()[-1]), traceback.format_exc()


def run(jobs, disc, out, workers):
    """Runs the jobs and yields (job, result). Failures are written to errors.txt."""
    errors, done, started = [], 0, time.time()
    with concurrent.futures.ProcessPoolExecutor(workers, initializer=_start, initargs=(str(disc.source),)) as pool:
        waiting = {pool.submit(_run, j.func, j.args, str(out)): j for j in jobs}
        try:
            for future in concurrent.futures.as_completed(waiting):
                job = waiting[future]
                result, trace = future.result()
                done += 1
                if trace:
                    errors.append(f"{job.kind}: {', '.join(job.sources[:4])}\n{trace}")
                if sys.stdout.isatty():
                    print(f"\r{done}/{len(jobs)}  {time.time() - started:.0f} s  {job.kind:<10}", end="", flush=True)
                yield job, result
        except KeyboardInterrupt:
            pool.shutdown(wait=False, cancel_futures=True)
            raise
    if sys.stdout.isatty():
        print()
    log = out / "errors.txt"
    if errors:
        log.write_text("\n".join(errors), encoding="utf-8")
    elif log.exists():
        log.unlink()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("disc", nargs="?", help="disc image (.iso, .gcm) or extracted folder; default: the image in orig/GSAJ01_E3/")
    ap.add_argument("--out", type=Path, default=ROOT / "assets", help="output folder (default: assets/)")
    ap.add_argument("--only", nargs="+", metavar="KIND", choices=KINDS, help="only these kinds, see --kinds")
    ap.add_argument("--files", nargs="+", metavar="PATTERN", help='only jobs that use disc files like "warlock/*"')
    ap.add_argument("--unused", action="store_true", help="only jobs that use disc files that the game does not read")
    ap.add_argument("--raw", action="store_true", help="also copy every file unchanged to raw/ (841 MB)")
    ap.add_argument("--jobs", type=int, default=os.cpu_count() or 1, help="processes at the same time (default: one per core)")
    ap.add_argument("--kinds", action="store_true", help="list the kinds and stop")
    args = ap.parse_args()
    if args.kinds:
        for kind, (_, text) in KINDS.items():
            print(f"{kind:<10} {text}")
        return 0

    disc = open_disc(args.disc)
    everything = {**disc.files, **disc.system}
    try:
        unused = unused_files(disc)
    except (KeyError, ValueError) as e:     # another build: its file table is somewhere else
        if args.unused:
            raise SystemExit(f"--unused only works with the E3 2002 kiosk disc: {e}")
        unused = {}

    def wanted(path):
        return (not args.files or any(fnmatch.fnmatch(path, p) for p in args.files)) and (not args.unused or path in unused)

    jobs = [j for j in collect(disc, args.only or list(KINDS)) if any(map(wanted, j.sources))]
    covered = {s for j in jobs for s in j.sources}
    unknown = covered - set(everything)
    if unknown:
        raise SystemExit(f"Error in a converter: it names files that are not on this disc: {sorted(unknown)[:5]}")
    for path in sorted(everything):
        if wanted(path) and (args.raw or not args.only and path not in covered):
            jobs.append(Job(RAW, copy_raw, (path,), (path,)))
    args.out.mkdir(parents=True, exist_ok=True)

    files = {p: {"size": everything[p][1], "unused": unused.get(p), "state": None, "outputs": [], "notes": []} for p in sorted(everything) if wanted(p)}
    total = collections.defaultdict(collections.Counter)
    for job, result in run(jobs, disc, args.out, max(1, args.jobs)):
        total[job.kind][result.state] += 1
        total[job.kind]["files"] += len(result.outputs)
        for path in job.sources:
            entry = files.get(path)
            if entry is None:
                continue
            entry["outputs"] += result.outputs
            if result.note and result.note not in entry["notes"]:
                entry["notes"].append(result.note)
            # A file can be the source of several jobs. A failure must stay visible; otherwise the best result counts.
            old = entry["state"]
            if old is None or result.state == FAILED or old != FAILED and RANK[result.state] < RANK[old]:
                entry["state"] = result.state
    for e in files.values():
        e["outputs"] = sorted(set(e["outputs"]))
        if len(e["outputs"]) > LISTED:
            folders = collections.Counter(o.rpartition("/")[0] + "/" for o in e["outputs"])
            e["outputs"] = [f"{folder} ({n} files)" for folder, n in folders.items()]
    files = {p: {k: v for k, v in e.items() if v not in (None, [])} for p, e in files.items() if e["state"]}
    (args.out / "manifest.json").write_text(json.dumps(files, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")

    print(f"\n{'kind':<10} {'jobs':>6} {'files made':>11} {'failed':>7}")
    for kind in [*KINDS, RAW]:
        if kind in total:
            c = total[kind]
            print(f"{kind:<10} {sum(c.values()) - c['files']:>6} {c['files']:>11} {c[FAILED] or '-':>7}")
    states = collections.Counter(e["state"] for e in files.values())
    print(f"\n{len(files)} disc files: " + ", ".join(f"{states[s]} {s}" for s in RANK if states[s]))
    states_unused = collections.Counter(e["state"] for e in files.values() if "unused" in e)
    print(f"{sum(states_unused.values())} of them are not used by the game: " + ", ".join(
        f"{states_unused[s]} {s}" for s in RANK if states_unused[s]))
    print(f"Output: {args.out}   What became of each file: {args.out / 'manifest.json'}")
    if states[FAILED]:
        print(f"Some files could not be read. Details: {args.out / 'errors.txt'}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
