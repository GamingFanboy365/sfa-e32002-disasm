"""Extractor jobs for text, object definitions and maps."""
import hashlib
import re

from . import gametext, objects, tables
from .job import CONVERTED, EMPTY, Job, Result, save
from .textures import decode, png

TEXT_FORMATS = {1: 5, 2: 0}     # picture formats have own numbers in the text files: 1 = RGB5A3, 2 = I4


def text_files(disc):
    """(path, set, number of the cutscene or None, language) of every text file."""
    for path in sorted(disc.files):
        m = re.fullmatch(r"gametext/([^/]+)/(?:(\d+)_)?(\w+)\.bin", path)
        if m:
            yield path, m[1], m[2], m[3]


def do_text(disc, out, paths):
    made, empty = [], 0
    for path in paths:
        t = gametext.parse(disc.read(path))
        if not t:
            empty += 1
            continue
        sheets = []
        for x in t["textures"]:
            image = png(x["width"], x["height"], decode(TEXT_FORMATS[x["format"]], x["width"], x["height"], x["data"]))
            # Many files share a picture. The name comes from the contents, so every job gives it the same one.
            sheets.append(save(out, f"text/fonts/{hashlib.sha1(image).hexdigest()[:12]}.png", image))
        for x in t["texts"]:
            x["phrases"] = [gametext.markup(p) for p in x["phrases"]]
        made.append(save(out, "text/" + path[9:-4] + ".json", {"texts": t["texts"], "chars": t["chars"], "textures": [s[5:] for s in sheets]}))
        made += [s for s in sheets if s not in made]
    return Result(CONVERTED if made else EMPTY, made, f"{empty} empty files" if empty else "")


def do_text_sources(disc, out, paths):
    """The C source of the start-up texts, left on the disc."""
    return Result(CONVERTED, [save(out, f"text/source/{p[9:].replace('/', '_')[:-4]}", disc.read(p)) for p in paths])


def do_objects(disc, out):
    return Result(CONVERTED, [save(out, "objects/objects.json", objects.read_defs(disc)),
                              save(out, "objects/placement_types.json", objects.read_index(disc))])


def name_placements(maps, defs, index):
    for m in maps:
        for p in m["placements"]:
            n = index[p["type"]] if 0 <= p["type"] < len(index) else -1
            p["defno"], p["object"] = n, defs[n]["name"] if 0 <= n < len(defs) else None


def file_name(number, name):
    return f"{number:03}_{re.sub(r'[^A-Za-z0-9]+', '_', name).strip('_')}"


def do_maps(disc, out):
    maps = objects.read_maps(disc)
    name_placements(maps, objects.read_defs(disc), objects.read_index(disc))
    made = []
    for m in maps:
        grid = tables.read_grid(disc, m["map"], m["width"], m["depth"])
        m["blocks"] = [None if c is None else {"file": tables.block_file(c[0]), "block": c[1], "low_bits": c[2]} for c in grid]
        made.append(save(out, f"maps/{file_name(m['map'], m['name'])}.json", m))
    return Result(CONVERTED, made)


def do_map_tables(disc, out):
    return Result(CONVERTED, [
        save(out, "maps/world.json", tables.read_world(disc.read("globalma.bin"))),
        save(out, "maps/warps.json", tables.read_warps(disc.read("WARPTAB.bin"))),
        save(out, "maps/game_bits.json", tables.read_bits(disc.read("BITTABLE.bin"))),
        save(out, "maps/old_level_names.json", tables.read_level_names(disc.read("LEVELNAMES.tab"), disc.read("LEVELNAMES.bin")))])


def jobs(disc):
    sets = {}
    for path, folder, _, language in text_files(disc):
        sets.setdefault((folder, language) if folder == "Sequences" else (folder,), []).append(path)
    for paths in sets.values():
        yield Job("text", do_text, (paths,), tuple(paths))
    sources = tuple(sorted(p for p in disc.files if p.startswith("gametext/") and p.endswith(".c.new")))
    if sources:
        yield Job("text", do_text_sources, (sources,), sources)
    yield Job("objects", do_objects, (), ("OBJECTS.bin", "OBJECTS.tab", "OBJINDEX.bin"))
    yield Job("maps", do_maps, (), ("MAPINFO.bin", "MAPS.bin", "MAPS.tab"))
    yield Job("maps", do_map_tables, (), ("globalma.bin", "WARPTAB.bin", "BITTABLE.bin", "LEVELNAMES.bin", "LEVELNAMES.tab"))
