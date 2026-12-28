#!/usr/bin/env python3
"""Check the wiki in wiki/: every article exists in both markups, both say the same, links resolve, tables are closed.

  python3 tools/wiki_check.py          check wiki/
  python3 tools/wiki_check.py --all    also search every file git knows for references that must not be in the repository

Exit code 1 if anything is wrong. Standard library only.
"""
import argparse
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO_URL = "https://github.com/GamingFanboy365/sfa-e32002-disasm/blob/main/"
# Words that must not appear, stored as character codes so that this file passes its own test.
FORBIDDEN = [bytes(codes) for codes in (
    (116, 99, 114, 102),
    (99, 117, 116, 116, 105, 110, 103, 32, 114, 111, 111, 109),
    (99, 117, 116, 116, 105, 110, 103, 114, 111, 111, 109),
)]


def forbidden(data):
    """True if the bytes contain a forbidden word, with any case and with _, -, %20 or line breaks for spaces."""
    text = re.sub(rb"%20|[\s_\-]+", b" ", data.lower())
    return any(word in text for word in FORBIDDEN)


def page_name(md_name):
    """Title of an article from its Markdown file name without extension."""
    return "Main Page" if md_name == "Home" else md_name.replace("-", " ")


def wiki_file(title):
    return title.replace(" ", "_") + ".wiki"


def md_facts(text):
    text = re.sub(r"^Categories: (.*)$", "", text, flags=re.M)
    return {
        "headings": [h.strip() for h in re.findall(r"^##+ (.*)$", text, re.M)],
        "tables": len(re.findall(r"^\|[ :|-]*---[ :|-]*$", text, re.M)),
        "code": sorted(re.findall(r"`([^`]+)`", text)),
        "numbers": sorted(re.findall(r"\b0x[0-9A-Fa-f]+\b", text)),
        "web": sorted(re.findall(r"\]\((https?://[^)]+)\)", text)),
        "pages": sorted(page_name(p[:-3]) for p in re.findall(r"\]\(([^):]+\.md)\)", text)),
    }


def wiki_facts(text):
    return {
        "headings": [h.strip() for h in re.findall(r"^==+ (.*?) ==+$", text, re.M)],
        "tables": len(re.findall(r"^\{\|", text, re.M)),
        "code": sorted(re.findall(r"<code>(.*?)</code>", text)),
        "numbers": sorted(re.findall(r"\b0x[0-9A-Fa-f]+\b", text)),
        "web": sorted(re.findall(r"(?<!\[)\[(https?://\S+)", text)),
        "pages": sorted(p.strip() for p in re.findall(r"\[\[(?!Category:)([^|\]]+)", text)),
    }


def check_wiki(root):
    """Return a list of problems."""
    problems = []
    md_dir, wk_dir = (os.path.join(root, "wiki", d) for d in ("github", "mediawiki"))
    md = {f[:-3] for f in os.listdir(md_dir) if f.endswith(".md")}
    wk = {f for f in os.listdir(wk_dir) if f.endswith(".wiki")}
    titles = {page_name(m) for m in md}
    for f in sorted(wk - {wiki_file(t) for t in titles}):
        problems.append(f"mediawiki/{f}: no Markdown version")
    linked = set()
    for name in sorted(md):
        title, where = page_name(name), f"github/{name}.md"
        with open(os.path.join(md_dir, name + ".md"), encoding="utf-8") as f:
            text = f.read()
        facts = md_facts(text)
        if not re.search(r"^Categories: \S", text, re.M):
            problems.append(f"{where}: no 'Categories:' line")
        if name != "Home" and "Sources" not in facts["headings"]:
            problems.append(f"{where}: no 'Sources' section")
        for page in facts["pages"]:
            if page not in titles:
                problems.append(f"{where}: link to missing article '{page}'")
            elif name == "Home":
                linked.add(page)
        for url in facts["web"]:
            if url.startswith(REPO_URL) and not os.path.exists(os.path.join(root, url[len(REPO_URL):].split("#")[0])):
                problems.append(f"{where}: link to missing file {url[len(REPO_URL):]}")
        if wiki_file(title) not in wk:
            problems.append(f"{where}: no MediaWiki version")
            continue
        where = f"mediawiki/{wiki_file(title)}"
        with open(os.path.join(wk_dir, wiki_file(title)), encoding="utf-8") as f:
            other_text = f.read()
        other = wiki_facts(other_text)
        for key in facts:
            if facts[key] != other[key]:
                problems.append(f"{where}: {key} differ from the Markdown version")
        cats = re.findall(r"^Categories: (.*)$", text, re.M)
        cats = sorted(c.strip() for line in cats for c in line.split(","))
        if cats != sorted(re.findall(r"\[\[Category:([^\]|]+)", other_text)):
            problems.append(f"{where}: categories differ from the Markdown version")
        if len(re.findall(r"^\{\|", other_text, re.M)) != len(re.findall(r"^\|\}", other_text, re.M)):
            problems.append(f"{where}: table not closed")
        if "{{" in other_text:
            problems.append(f"{where}: uses a template")
    for title in sorted(titles - linked - {"Main Page"}):
        problems.append(f"github/Home.md: does not link to '{title}'")
    return problems


def check_forbidden(root, everything):
    if everything:
        out = subprocess.run(["git", "-C", root, "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
                             check=True, capture_output=True).stdout
        files = [os.path.join(root, f) for f in out.decode().split("\0") if f]
    else:
        files = [os.path.join(d, f) for d, _, names in os.walk(os.path.join(root, "wiki")) for f in names]
        files.append(os.path.abspath(__file__))
    problems = []
    for path in sorted(files):
        if os.path.isfile(path):
            with open(path, "rb") as f:
                if forbidden(path[len(root):].encode() + b"\n" + f.read()):
                    problems.append(f"{os.path.relpath(path, root)}: reference that must not be in the repository")
    return problems


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--all", action="store_true", help="search all files of the repository for forbidden references")
    args = ap.parse_args()
    problems = check_wiki(ROOT) + check_forbidden(ROOT, args.all)
    for p in problems:
        print(p)
    print(f"{len(problems)} problem(s)" if problems else "wiki OK")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
