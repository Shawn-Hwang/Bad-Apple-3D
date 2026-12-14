"""Check the release or the source tree with stock Python. No Blender required."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys

root = Path(__file__).resolve().parents[1]


def require(test, msg):
    if not test:
        raise SystemExit(str(msg))


def load(path):
    return json.loads((root / path).read_text(encoding="utf-8"))


def digest(path):
    with path.open("rb") as fd:
        return hashlib.file_digest(fd, "sha256").hexdigest()


def check_site(views):
    site = root / "docs/site"
    index = (site.parent / "index.html").read_text(encoding="utf8")
    require('data-edit="public"' in index and (site.parent / '.nojekyll').is_file(), "Pages entry")
    for name in re.findall(r'(?:href|src)="(site/[^"]+)"', index):
        require((site.parent / name.partition("?")[0]).is_file(), name)
    src = (site / "app.js").read_text(encoding="utf8")
    stills = json.loads(re.search(r"const frames=(\[[0-9, ]+\])", src).group(1))
    for frame in stills:
        name = site / f"media/still/{frame}.webp"
        require(name.is_file() and 0 < frame <= 13146, name)
    for video in ("film", "compare", "study"):
        require((site / f"media/{video}.webm").is_file(), f"Missing {video} preview")
    require((site / "media/still/compare.webp").is_file(), "Missing comparison poster")
    bundle = (site / "data.js").read_text(encoding="utf8").split("window.PROJECT_DATA=", 1)[1]
    data = json.loads(bundle.rstrip().removesuffix(";"))
    pairs = load("docs/site/media/evolution/index.json")
    require(len(pairs) == 11 and data["versions"] == pairs, "Run tools/build_site.py")
    for item in pairs:
        for key in ("a", "b"):
            name = site / "media/evolution" / item[key]
            require(name.is_file(), name)
    prompts = data["prompts"]
    translations = load("docs/site/prompts-en.json")
    require(len(prompts) == len(translations) == 21, "Check bilingual prompts")
    for number, (prompt, translation) in enumerate(zip(prompts, translations), 1):
        require(prompt["id"] == translation["id"] == f"p{number:02d}", prompt["id"])
        require(prompt["body"]["en"] == translation["body"] and prompt["body"]["zh"], prompt["id"])
    require(len(data["chapters"]) == len(views), "Chapter count")
    for chapter, view in zip(data["chapters"], views):
        require(chapter["offset"] == view["offset"] and chapter["title"]["zh"] == view["actor"], view)
    print(f"Project page, {len(stills)} stills, 11 version pairs, bilingual archive and chapter index checked.")


def check(full):
    shots = load("notes/edit.json")
    views = load("notes/proof.json")
    require(len(shots) == 42 and len(views) == 32, "Unexpected chapter count")
    last, takes = 0, set()
    expected = {"project/Bad_Apple_Master.blend"}
    for shot in shots:
        first = shot["first"]
        require(last+1 == first and first <= shot["last"], shot)
        last = shot["last"]
        takes.add(first)
        require(shot["take"] in takes, shot)
        folder = Path(shot["folder"]) / "project"
        table = load(folder / (shot["chapter"] + ".json"))
        entry, = [x for x in table if x["start"] == first]
        expected.add((folder / entry["file"]).as_posix())
    require(last*2 == 13146 and len({r["take"] for r in shots}) == 15, "Unexpected edit")
    require(len(expected) == 43, "Some shot paths are duplicated")
    total = last = 0
    for row in views:
        require(row["offset"] == total and last < row["first"] <= row["last"] <= 13146, row)
        last = row["last"]
        total += last - row["first"] + 1
    require(total == 9535, "Unexpected reel length")
    prompts = list((root / "prompts").glob("v*.md"))
    ids = [int(i) for p in prompts for i in re.findall(r'<a id="p(\d+)">', p.read_text())]
    require(sorted(ids) == list(range(1,22)), "Check prompt numbering")
    for folder in [root, root/"prompts", root/"docs", root/"notes", root/"archive/production"]:
        for doc in folder.glob("*.md"):
            for link in re.findall(r'\]\(([^)\s]+)\)', doc.read_text()):
                if link.startswith(("https://","http://")):
                    continue
                file, _, anchor = link.partition("#")
                dest = (doc.parent / file).resolve() if file else doc
                require(dest.is_relative_to(root) and dest.is_file(), f"{doc.name} -> {link}")
                if re.fullmatch(r"p[0-9]+",anchor):
                    require(f'id="{anchor}"' in dest.read_text(),link)
    print("21 prompts, 42 scene strips, 15 takes, 13,146 frames, 32 alternate views")
    check_site(views)
    manifest = load("docs/blends.json")
    require(len(manifest) == 46 and expected.issubset(manifest), "Check Blender manifest")
    if full:
        for name, record in manifest.items():
            p = root / name
            require(p.resolve().is_relative_to(root) and p.is_file() and not p.is_symlink(), name)
            require(p.stat().st_size == record["bytes"] and digest(p) == record["sha256"],
                    f"Missing or modified project file: {name}")
        print("All 46 v8 Blender files match the release manifest.")
    else:
        print("Source check passed. Use --project on a freshly extracted full release.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", action="store_true", help="Also check all 46 Blender files")
    check(parser.parse_args().project)
