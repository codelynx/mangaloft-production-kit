#!/usr/bin/env python3
"""Seed a manga series from a CONFIRMED setup card (a one-shot is a series with one episode), add the next episode,
or adopt a finished flat kit as ep001. No app, generation, network or permission changes."""
import argparse
import datetime
import json
import math
import os
import re
import shutil
import subprocess
from pathlib import Path

# The artist's row targets by paper (a pacing reference, not a grid). Custom paper needs --rows.
ROWS_BY_PAPER = {"B5 Doujinshi": 3, "B4 Commercial Manga": 4}


def positive_pages(value):
    number = int(value)
    if number < 1:
        raise argparse.ArgumentTypeError("pages must be positive")
    return number


def point_size(value):
    size = float(value)
    if not math.isfinite(size) or size <= 0:
        raise argparse.ArgumentTypeError("dialogue size must be a finite positive number of points")
    return size


def line_pitch(value):
    pitch = float(value)
    if not math.isfinite(pitch) or not 0.5 <= pitch <= 3:
        raise argparse.ArgumentTypeError("line pitch must be a finite number from 0.5 to 3")
    return pitch


SERIES_TEMPLATE = {
    "schemaVersion": 1,
    "series": None,
    "settings": {},
    "style": {"route": "open", "decisionId": None},
    "references": [],
    "episodes": [],
}
# Series level: bible/ (continuity, episode summaries, design sheets) and references/ (style). Episode level: the work.
EPISODE_FOLDERS = ["story", "pages", "reviews", "exports"]
KIT_FILES = ["brief.md", "beats.md", "review.md", "canon-candidates.md"]


def assets_dir():
    return Path(__file__).resolve().parents[1] / "assets"


def episode_id(number):
    return f"ep{number:03d}"


def safe_component(title):
    """One filename component from a display title: no path separators, no leading dot, never empty."""
    name = "".join("-" if ch in "/\\:" or ord(ch) < 32 else ch for ch in title).strip().lstrip(".")
    return name or "untitled"


def document_name(series, number):
    return f"{safe_component(series)}-{episode_id(number)}.mangaloft"


REF_REVISION = re.compile(r"(REF-[A-Za-z0-9-]+?)[ @](v\d+)")
REVISION_SUFFIX = re.compile(r"@v\d+$")


def decision_references(decision, references):
    """The exact (reference id, revision) pairs a decision names, in any of the recorded forms: an artifact keyed by
    the reference ID ({"REF-X": "v001"}), a value naming one ("REF-X v001", "REF-X@v001"), a reference whose own
    decisionId is this decision, or an attempt/sample the decision names that a reference was made from."""
    pairs = set()
    artifacts = decision.get("artifacts") or {}
    for key, value in artifacts.items():
        if isinstance(key, str) and key.startswith("REF-") and isinstance(value, str):
            pairs.add((key, value))
        if isinstance(value, str):
            pairs.update(REF_REVISION.findall(value))
    # Attempt names repeat across subjects (every sheet has an ATT-001), so a named attempt or sample is matched only
    # for a style decision, and only against style references.
    named = {value for key, value in artifacts.items() if key in ("attempt", "sample") and isinstance(value, str)} \
        if decision.get("gate") == "style" else set()
    for ref in references:
        attempt = ref.get("attempt") or ref.get("attemptId")
        path = ref.get("path") if isinstance(ref.get("path"), str) else ""
        is_style = path.startswith("references/style/")
        if (ref.get("decisionId") and ref.get("decisionId") == decision.get("id")) \
                or (is_style and (attempt in named or any(f"/{name}/" in path for name in named))):
            pairs.add((ref.get("id"), ref.get("revision")))
    return pairs


def approved_revisions(decisions, references):
    """(reference id, revision) pairs an ARTIST decision approved, in decision order: a later artist decision of any
    other kind for the same pair withdraws it. Agent self-review neither grants nor revokes."""
    approved = set()
    for decision in decisions:
        if decision.get("reviewer") != "artist":
            continue
        pairs = decision_references(decision, references)
        if decision.get("decision") == "approved":
            approved |= pairs
        else:
            approved -= pairs
    return approved


def rerooted(value, kit, prefix):
    """A reference's local paths ("path", "review", "proof", "dependsOn" entries, "file@v001" forms) re-rooted at the
    series when they name a FILE in the kit (root-level files and names containing "@" included; only a trailing
    "@vNNN" is a revision); IDs and other text unchanged."""
    if isinstance(value, list):
        return [rerooted(item, kit, prefix) for item in value]
    if isinstance(value, str) and value and not value.startswith("/"):
        # The whole string first (root-level files, names containing "@"), then a trailing revision ("file@v001").
        revision = REVISION_SUFFIX.search(value)
        for candidate in (value, value[:revision.start()] if revision else None):
            if candidate and (kit / candidate).is_file():
                return f"{prefix}/{value}"
    return value


def is_path_field(key):
    return key == "path" or key.endswith("Path")


def absolute_documents(value, kit):
    """Re-root relative .mangaloft PATH fields ("path", "…Path", nested checkpoints included) at their existing
    location in the ORIGINAL kit. Names and other text are left as written."""
    if isinstance(value, dict):
        return {key: (str((kit / item).resolve()) if is_path_field(key) and isinstance(item, str)
                      and item.endswith(".mangaloft") and not item.startswith("/")
                      else absolute_documents(item, kit))
                for key, item in value.items()}
    if isinstance(value, list):
        return [absolute_documents(item, kit) for item in value]
    return value


def seed_episode(folder, series, number, settings, pages, title, inherited):
    """One episode: its own production.json, story, pages, reviews and exports. The bible, design sheets and style
    references are the SERIES's, so every reference path in this production.json is relative to the series root."""
    assets = assets_dir()
    texts = {name: (assets / name).read_text() for name in KIT_FILES}
    manifest = json.loads((assets / "production.json").read_text())
    manifest["project"] = series
    manifest["episode"] = {"id": episode_id(number), "title": title, "series": "../../series.json",
                           "paths": "references and bible/: from the series root; everything else: from this folder"}
    manifest["settings"] = dict(settings)
    manifest["references"] = [dict(ref, inheritedFrom="series") for ref in inherited]
    manifest["nativeDocuments"] = [{
        "path": str(folder / document_name(series, number)),
        "status": "planned: an empty package the agent creates and opens with the artist's yes (open_mangaloft.py --new); fallback File > Open or File > New",
    }]
    if settings.get("additionalLanguages"):
        manifest["gates"]["translations"] = {"status": "draft", "decisionId": None}
    manifest["reviewMaterial"] = ["brief.md", "story/beats.md", "story/canon-candidates.md", "../../bible/continuity.md"]
    for page in range(1, pages + 1):
        manifest["pages"].append({"id": f"PG-{page:03d}", "order": page,
                                  "revision": "v001", "panels": [], "dependsOn": []})
    folder.mkdir(parents=True, exist_ok=False)
    for sub in EPISODE_FOLDERS:
        (folder / sub).mkdir()
    for source, target in [("brief.md", "brief.md"), ("beats.md", "story/beats.md"),
                           ("canon-candidates.md", "story/canon-candidates.md"), ("review.md", "reviews/G1.md")]:
        (folder / target).write_text(texts[source])
    (folder / "production.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n")
    for page in manifest["pages"]:
        page_folder = folder / "pages" / page["id"]
        page_folder.mkdir()
        (page_folder / "plan.md").write_text(
            f"# {page['id']} plan\n\nStable ID; reading order lives in production.json.\n\n"
            "Record scene/story job, entry/exit state, panel IDs/order, camera/action, dialogue revision, "
            "frame ratios, protected faces/props and balloon body/tail reserves.\n"
            "Append native handles under assembly/ after discovering live schemas.\n"
        )


RECORD_NAME = "mangaloft-kit.json"


def installed_kit_record(parser):
    """The pin for a series: which installed kit made it, with its contents checked now by mangaloft-kit. None when
    the kit runs from its own folder instead of mangaloft-kit's store (<store>/<id>/<version>/)."""
    kit = Path(__file__).resolve().parents[4]
    if len(kit.parents) < 4 or kit.parents[1].name.lower() != "kits":
        return None
    home = kit.parents[3]
    tool = kit.parents[2] / "bin" / "mangaloft-kit"
    # By its place, not by its record: an interrupted installation can leave a kit there without one.
    if kit.parents[2].name.lower() != ".mangaloft" and not tool.is_file():
        return None
    try:
        answer = subprocess.run([str(tool), "list", "--json"], env={**os.environ, "HOME": str(home)},
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=60, check=True)
        found = next(item for item in json.loads(answer.stdout)["kits"] if Path(item["path"]).resolve() == kit)
    except (OSError, ValueError, KeyError, StopIteration, subprocess.SubprocessError) as error:
        parser.error(f"could not check the installed kit {kit}: {error or type(error).__name__}")
    if found["state"] == "unfinished":
        parser.error(f"the installation of {kit} was not finished: it has no record. Nothing was written; tell the "
                     "artist, and install this version again")
    if found["state"] != "ok":
        parser.error(f"the installed kit {kit} is {found['state']}: its files are not the ones that were installed. "
                     "Nothing was written; tell the artist, and install this version again")
    # A local path would reveal the artist's folders to whoever receives the series.
    source = found["source"] if found["kind"] == "github" else None
    return {"recordFormat": 1, "id": found["id"], "version": found["version"], "source": source,
            "sha256": found["sha256"]}


def write_kit_record(root, record):
    if record:
        (root / RECORD_NAME).write_text(json.dumps(record, indent=2) + "\n")


def read_pin(parser, root):
    """The series' kit record, or None for a series that has none. Anything unclear stops before writing."""
    path = root / RECORD_NAME
    if not path.exists() and not path.is_symlink():
        return None
    try:
        pin = json.loads(path.read_text())
    except (OSError, ValueError) as error:
        parser.error(f"the series' kit record is unreadable: {path} ({error})")
    if not isinstance(pin, dict) or type(pin.get("recordFormat")) is not int:
        parser.error(f"the series' kit record has no valid recordFormat: {path}")
    if pin["recordFormat"] != 1:
        parser.error(f"the series' kit record has format {pin['recordFormat']}, which this kit cannot read: {path}")
    patterns = {"id": r"[a-z0-9]+(-[a-z0-9]+)*", "version": r"[0-9]+\.[0-9]+\.[0-9]+(-[0-9a-z.]+)?", "sha256": r"[0-9a-f]{64}"}
    for key, pattern in patterns.items():
        if not isinstance(pin.get(key), str) or not re.fullmatch(pattern, pin[key]):
            parser.error(f"the series' kit record needs a valid {key}: {path}")
    return pin


def check_pin(parser, root):
    """A pinned series takes only the exact kit it names, proven by its digest."""
    pin = read_pin(parser, root)
    if pin is None:
        return
    own = installed_kit_record(parser)
    wanted = f"{pin['id']} {pin['version']}"
    where = f"~/.mangaloft/kits/{pin['id']}/{pin['version']}/"
    if own is None:
        parser.error(f"this series is pinned to {wanted}, and a kit used from its own folder cannot prove it is the "
                     f"same one. Use the installed version in {where}, or ask the artist to move the series")
    if any(pin[key] != own[key] for key in ("id", "version", "sha256")):
        same = pin["id"] == own["id"] and pin["version"] == own["version"]
        parser.error(f"this series is pinned to {wanted}, not to " +
                     ("this kit, which has that name and version but different contents" if same
                      else f"{own['id']} {own['version']}") +
                     f". Use the version in {where}, or ask the artist to move the series")


def refuse_inside_kit(parser, destination, record):
    """An installed kit is read only: a story never goes into it (nor into the store around it)."""
    if record and Path(__file__).resolve().parents[6] in destination.resolve().parents:
        parser.error(f"the story belongs in the artist's folder, not in the installed kits: {destination}")


def seed_series_bible(root):
    (root / "bible").mkdir()
    (root / "references").mkdir()
    (root / "bible" / "continuity.md").write_text((assets_dir() / "continuity.md").read_text())
    (root / "bible" / "episodes.md").write_text((assets_dir() / "episodes.md").read_text())


def write_series(root, series):
    (root / "series.json").write_text(json.dumps(series, indent=2, ensure_ascii=False) + "\n")


def read_series(parser, root):
    try:
        return json.loads((root / "series.json").read_text())
    except (OSError, ValueError) as error:
        parser.error(f"not a series folder (series.json unreadable): {root} ({error})")


def add_episode(parser, args):
    root = args.series.expanduser().absolute()
    series = read_series(parser, root)
    if not args.pages:
        parser.error("--add-episode needs --pages")
    check_pin(parser, root)
    number = len(series["episodes"]) + 1
    folder = root / "episodes" / episode_id(number)
    if folder.exists():
        parser.error(f"refusing to overwrite existing episode: {folder}")
    seed_episode(folder, series["series"], number, series["settings"], args.pages,
                 args.episode_title, series["references"])
    series["episodes"].append({"id": episode_id(number), "folder": f"episodes/{episode_id(number)}",
                               "title": args.episode_title, "status": "in progress"})
    write_series(root, series)
    print(f"Added {folder}: {args.pages} page records, settings and {len(series['references'])} approved references "
          "inherited from the series; G1 draft; earlier episodes unchanged.")


def adopt(parser, args):
    """Wrap a finished flat kit as ep001 of a new series. The kit is COPIED intact, so every path inside it resolves;
    MangaLoft documents are never copied (one working document per episode) and keep their recorded paths."""
    kit = args.adopt.expanduser().absolute()
    root = args.out.expanduser().absolute()
    try:
        manifest = json.loads((kit / "production.json").read_text())
    except (OSError, ValueError) as error:
        parser.error(f"not a kit (production.json unreadable): {kit} ({error})")
    if root.exists():
        parser.error(f"refusing to overwrite existing destination: {root}")
    if root == kit or kit in root.parents:
        parser.error("the series folder must be outside the kit")
    kit_record = installed_kit_record(parser)
    refuse_inside_kit(parser, root, kit_record)
    title = manifest.get("project") or kit.name
    episode = root / "episodes" / episode_id(1)
    shutil.copytree(kit, episode, ignore=shutil.ignore_patterns("*.mangaloft"))
    seed_series_bible(root)
    # Only the exact revisions an artist decision approved (and no later decision withdrew), re-rooted at the series.
    decisions = manifest.get("decisions", [])
    references = manifest.get("references", [])
    revisions = approved_revisions(decisions, references)
    prefix = f"episodes/{episode_id(1)}"
    approved = [dict({key: rerooted(value, kit, prefix) for key, value in ref.items()},
                     source=episode_id(1), status="approved")
                for ref in references if (ref.get("id"), ref.get("revision")) in revisions]
    episode_manifest = episode / "production.json"
    adopted = json.loads(episode_manifest.read_text())
    for key in ("nativeDocuments", "deliveries"):
        adopted[key] = absolute_documents(adopted.get(key, []), kit)
    episode_manifest.write_text(json.dumps(adopted, indent=2, ensure_ascii=False) + "\n")
    series = json.loads(json.dumps(SERIES_TEMPLATE))
    series.update(series=title, settings=manifest.get("settings", {}), references=approved)
    # The latest ARTIST style approval whose reference revisions still survive (same rule as the reference list).
    style_decision = next((d for d in reversed(decisions) if d.get("gate") == "style"
                           and d.get("decision") == "approved" and d.get("reviewer") == "artist"
                           and decision_references(d, references)
                           and decision_references(d, references) <= revisions), None)
    series["style"] = {"route": manifest.get("settings", {}).get("styleRoute", "open"),
                       "decisionId": f"{episode_id(1)}:{style_decision['id']}" if style_decision else None,
                       "approved": (style_decision or {}).get("artifacts"),
                       "references": sorted(f"{ref}@{rev}" for ref, rev in
                                            decision_references(style_decision, references)) if style_decision else []}
    series["episodes"].append({"id": episode_id(1), "folder": f"episodes/{episode_id(1)}",
                               "title": None, "status": "adopted from a flat kit"})
    write_series(root, series)
    write_kit_record(root, kit_record)
    skipped = sorted(p.name for p in kit.rglob("*.mangaloft"))
    print(f"Adopted {kit} as {episode}: copied intact except relative document paths, now absolute (the original kit is unchanged); {len(approved)} "
          f"approved reference revisions listed for the series. Not copied: {', '.join(skipped) or 'no MangaLoft documents'} "
          "(they stay where the kit records them). Write the episode summary and canon into bible/ with the artist.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, help="The new series folder")
    parser.add_argument("--series", type=Path, help="An existing series folder (with --add-episode)")
    parser.add_argument("--add-episode", action="store_true", help="Add the next episode to --series")
    parser.add_argument("--adopt", type=Path, help="A finished flat kit to wrap as ep001 of a new series at --out")
    parser.add_argument("--episode-title", default=None)
    parser.add_argument("--title", help="The series title (the whole story for a one-shot)")
    parser.add_argument("--pages", type=positive_pages)
    parser.add_argument("--direction", choices=["LTR", "RTL"])
    parser.add_argument("--binding", choices=["rightToLeft", "leftToRight", "single"],
                        help="How pages pair into spreads; defaults from --direction. Separate from reading direction")
    parser.add_argument("--language", help="Source language tag")
    parser.add_argument("--paper",
                        help='The artist\'s answer: "B5 Doujinshi", "B4 Commercial Manga", or a custom size set in the app')
    parser.add_argument("--color-mode", choices=["grayscale", "rgb"])
    parser.add_argument("--lettering", choices=["vertical", "horizontal"])
    parser.add_argument("--output", choices=["screen", "grayscale-print", "monochrome-2-tone"])
    parser.add_argument("--rows", type=positive_pages, help="Row target per page; defaults by paper (B5 3, B4 4)")
    parser.add_argument("--dialogue-pt", type=point_size, default=12.0, help="Baseline dialogue size (default 12)")
    parser.add_argument("--dialogue-pitch", type=line_pitch, default=1.0,
                        help="Dialogue line pitch, a multiple of the font's natural spacing (default 1.0)")
    parser.add_argument("--also-language", action="append", default=[], help="A further dialogue language; repeatable")
    parser.add_argument("--print-spec", help="The print spec's trim, bleed and safe area, as the artist confirmed them")
    parser.add_argument("--style-route", default="open",
                        help='"style:<id>" (assets/styles.json), "reference:<file>", "description" or "open" (decided after G1, before the storyboard)')
    args = parser.parse_args()
    if args.add_episode:
        return add_episode(parser, args)
    if args.adopt:
        if not args.out:
            parser.error("--adopt needs --out (the new series folder)")
        return adopt(parser, args)
    missing = [name for name in ["out", "title", "pages", "direction", "language", "paper", "color_mode", "lettering",
                                 "output"] if getattr(args, name) in (None, "")]
    if missing:
        parser.error("a new series needs: " + ", ".join("--" + name.replace("_", "-") for name in missing))
    root = args.out.expanduser().absolute()
    if root.exists():
        parser.error(f"refusing to overwrite existing destination: {root}")
    kit_record = installed_kit_record(parser)
    refuse_inside_kit(parser, root, kit_record)
    if not args.title.strip() or not args.language.strip() or not args.paper.strip():
        parser.error("title, language and paper must be nonempty")
    rows = args.rows or ROWS_BY_PAPER.get(args.paper)
    if rows is None:
        parser.error("custom paper: pass --rows (the artist's row target)")
    settings = {
        "readingDirection": args.direction,
        "binding": args.binding or ("rightToLeft" if args.direction == "RTL" else "leftToRight"),
        "sourceLanguage": args.language,
        "additionalLanguages": args.also_language, "paper": args.paper,
        "printSpec": args.print_spec, "colorMode": args.color_mode,
        "letteringOrientation": args.lettering, "intendedOutput": args.output,
        "rowTarget": rows, "rowTargetNote": "Pacing target; break it for a reveal, splash or quiet beat.",
        "dialoguePointSize": args.dialogue_pt, "dialogueLinePitch": args.dialogue_pitch,
        "dialogueSizeNote": "Size and pitch changeable late; exceptions recorded per setting (native guide, lettering).",
        "balloonStyle": {"speechOvalFullness": 0.5, "tailReach": "about a third of the gap to the mouth"},
        "styleRoute": args.style_route, "setupConfirmed": datetime.date.today().isoformat(),
        "attemptLimitPerPanel": 3,
        "attemptLimitNote": "Suggested default, original plus corrections; artist may change.",
    }
    root.mkdir(parents=True, exist_ok=False)
    seed_series_bible(root)
    series = json.loads(json.dumps(SERIES_TEMPLATE))
    series.update(series=args.title, settings=settings)
    series["style"]["route"] = args.style_route
    series["episodes"].append({"id": episode_id(1), "folder": f"episodes/{episode_id(1)}",
                               "title": args.episode_title, "status": "in progress"})
    write_series(root, series)
    write_kit_record(root, kit_record)
    seed_episode(root / "episodes" / episode_id(1), args.title, 1, settings, args.pages,
                 args.episode_title, [])
    print(f"Created series {root} with episodes/{episode_id(1)}: {args.pages} page records; G1 draft; "
          f"the episode's document is planned as {document_name(args.title, 1)} in its folder; "
          "no approval, images or app changes.")


if __name__ == "__main__":
    main()
