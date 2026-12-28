# Wiki

Our own articles about the E3 2002 kiosk build of *Star Fox Adventures*, written for this repository and [CC0 1.0](../LICENSE) like the rest of it.
Start at [Home](github/Home.md).

Each article exists twice with the same content:

| Folder | Markup | File name |
| --- | --- | --- |
| [`github/`](github) | GitHub Markdown | `Fox-McCloud.md`, main page `Home.md` |
| [`mediawiki/`](mediawiki) | MediaWiki | `Fox_McCloud.wiki`, main page `Main_Page.wiki` |

To put `github/` in a GitHub wiki, copy the files and remove `.md` from the links between articles. The `mediawiki/` files can be pasted into pages of the same
name; they need no templates or extensions.

## Rules

1. **Write about this build.** What is in the objects, maps, text and code of the disc comes first. Do not describe the released game from memory.
2. **Check every claim yourself** in the disc data or the code, and write it in your own words. For history and release facts, link a developer, press or official source. Fan wikis are not a source.
3. **Mark how sure it is**: Proven (every way was checked), No reference found, Probable, Unknown. If you cannot check something, leave it out or say that it was not checked.
4. **"Not placed" is not "unused".** Code and cutscenes create many objects that are in no map.
5. **No game data.** No images, models, sounds or long passages of text from the game. A short quotation as evidence is fine.
6. Object numbers count the definitions in `OBJECTS.bin` from 0. DLL numbers are those of `main.dol`, in hexadecimal with three digits. Map numbers have two digits.
7. Write the Markdown version and make the other one with `python3 tools/wiki_convert.py`. Add the article to `Home.md`.

Then run:

```bash
python3 tools/wiki_check.py
```

It checks that both versions exist and have the same headings, tables, numbers, code words and links, and that the links lead somewhere. `--all` also searches the whole repository for references that must not be in it.

## Template, GitHub Markdown

```markdown
# Subject

| Subject | |
| --- | --- |
| Role | What it is |
| Object | `Name` (number), type 0x000, DLL 0x000 |

**Subject** is ... One short paragraph.

## In this build

| Object | Name | Type | DLL | Placed |
| --- | --- | --- | --- | --- |
| 0 | `Name` | 0x000 | 0x000 | one in map 0x00 "Map name" |

## Internal names

- Older names, source files, prefixes.

## Not in any map

Only if it was checked. Give the confidence.

## Sources

1. Title, date, [publisher](https://example.com)
2. Disc: `OBJECTS.bin`, `MAPS.bin`

Categories: Characters
```

## Template, MediaWiki

```mediawiki
{| class="wikitable" style="float: right; width: 22em; margin: 0 0 1em 1em;"
! colspan="2" | Subject
|-
! scope="row" style="text-align: left;" | Role
| What it is
|-
! scope="row" style="text-align: left;" | Object
| <code>Name</code> (number), type 0x000, DLL 0x000
|}

'''Subject''' is ... One short paragraph.

== In this build ==

{| class="wikitable"
! Object !! Name !! Type !! DLL !! Placed
|-
| 0 || <code>Name</code> || 0x000 || 0x000 || one in map 0x00 "Map name"
|}

== Internal names ==

* Older names, source files, prefixes.

== Not in any map ==

Only if it was checked. Give the confidence.

== Sources ==

# Title, date, [https://example.com publisher]
# Disc: <code>OBJECTS.bin</code>, <code>MAPS.bin</code>

[[Category:Characters]]
```

Categories in use: Main, Characters, Enemies, Places, Items, The build, Unused content, Dinosaur Planet leftovers.
