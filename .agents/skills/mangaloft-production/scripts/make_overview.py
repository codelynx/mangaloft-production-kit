#!/usr/bin/env python3
"""Build one storyboard (ネーム) overview sheet from page renders, in the document's reading order and spreads.

The expected pages and their reading order come from the kit's production.json (`pages`, by `order`). Give exactly one
revision per page as PAGE-ID=REVISION (e.g. PG-002=v002); the render is read from the kit's own path, so a page can
only show its own render. --stage storyboard (G2) reads pages/<page-id>/storyboards/<revision>/render.png; --stage
final (G4) reads pages/<page-id>/renders/<revision>/lettered.png. Each page is labelled with its ID, stage and revision.
Pages are paired into spreads the way the document pairs them: --first-single when the first page stands alone, and
an unpaired last page stands alone. RTL puts a spread's first page on the right and fills each row from the right.
A missing, extra, duplicate or unreadable page stops the build: the sheet never has a silent gap.
"""
import argparse
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


def expected_pages(kit):
    try:
        manifest = json.loads((kit / "production.json").read_text())
    except (OSError, ValueError) as error:
        sys.exit(f"make_overview: cannot read {kit / 'production.json'} ({error})")
    pages = sorted(manifest.get("pages", []), key=lambda page: page["order"])
    if not pages:
        sys.exit("make_overview: production.json lists no pages")
    return [page["id"] for page in pages]


RENDER_PATHS = {"storyboard": ("storyboards", "render.png"), "final": ("renders", "lettered.png")}


def load_pages(kit, renders, expected, stage):
    given = {}
    for item in renders:
        page_id, separator, revision = item.partition("=")
        if not separator or not page_id or not revision or "/" in revision or revision.startswith("."):
            sys.exit(f"make_overview: expected PAGE-ID=REVISION (e.g. PG-002=v002), got: {item}")
        if page_id in given:
            sys.exit(f"make_overview: two revisions for {page_id}")
        given[page_id] = revision
    extra = [page_id for page_id in given if page_id not in expected]
    if extra:
        sys.exit(f"make_overview: not pages of this kit: {', '.join(extra)}")
    omitted = [page_id for page_id in expected if page_id not in given]
    if omitted:
        sys.exit(f"make_overview: no render for {', '.join(omitted)} (every page must be on the sheet)")
    pages = []
    for page_id in expected:
        folder, name = RENDER_PATHS[stage]
        path = kit / "pages" / page_id / folder / given[page_id] / name
        if not path.is_file():
            sys.exit(f"make_overview: missing render for {page_id}: {path}")
        try:
            pages.append((f"{page_id} {stage} {given[page_id]}", Image.open(path).convert("RGB")))
        except OSError as error:
            sys.exit(f"make_overview: unreadable render for {page_id}: {path} ({error})")
    return pages


def spreads_of(pages, first_single):
    spreads, index = [], 0
    if first_single and pages:
        spreads.append([pages[0]])
        index = 1
    while index < len(pages):
        spreads.append(pages[index:index + 2])
        index += 2
    return spreads


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("renders", nargs="+", help="PAGE-ID=REVISION, one per page")
    parser.add_argument("--stage", required=True, choices=sorted(RENDER_PATHS),
                        help="storyboard (G2 sheet) or final (G4 sheet)")
    parser.add_argument("--kit", required=True, type=Path, help="The kit folder holding production.json")
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--direction", required=True, choices=["LTR", "RTL"])
    parser.add_argument("--first-single", action="store_true", help="The first page stands alone (no facing page)")
    parser.add_argument("--title", default="", help="Sheet title, e.g. the episode and name revision")
    parser.add_argument("--page-height", type=int, default=800)
    parser.add_argument("--spreads-per-row", type=int, default=2)
    args = parser.parse_args()
    if args.page_height < 100 or args.spreads_per_row < 1:
        parser.error("page height must be at least 100 and spreads per row at least 1")
    if args.out.exists():
        parser.error(f"refusing to overwrite: {args.out} (give each sheet a new revision name)")

    height, gap, gutter, label_h = args.page_height, args.page_height // 16, args.page_height // 80, 28
    font = ImageFont.load_default(size=18)
    kit = args.kit.expanduser().absolute()
    scaled = [(label, image.resize((round(image.width * height / image.height), height)))
              for label, image in load_pages(kit, args.renders, expected_pages(kit), args.stage)]
    width = max(image.width for _, image in scaled)
    spread_w = 2 * width + gutter
    rows = [spreads_of(scaled, args.first_single)[i:i + args.spreads_per_row]
            for i in range(0, len(spreads_of(scaled, args.first_single)), args.spreads_per_row)]
    title_h = 48 if args.title else 0
    sheet_w = args.spreads_per_row * spread_w + (args.spreads_per_row + 1) * gap
    sheet_h = title_h + len(rows) * (height + label_h) + (len(rows) + 1) * gap
    sheet = Image.new("RGB", (sheet_w, sheet_h), (232, 230, 226))
    draw = ImageDraw.Draw(sheet)
    if args.title:
        draw.text((gap, gap // 2), args.title, fill=(30, 30, 30), font=ImageFont.load_default(size=28))

    rtl = args.direction == "RTL"
    for row_index, row in enumerate(rows):
        top = title_h + gap + row_index * (height + label_h + gap)
        for slot, spread in enumerate(row):
            column = args.spreads_per_row - 1 - slot if rtl else slot
            left = gap + column * (spread_w + gap)
            # Reading order within a spread: LTR left→right, RTL right→left. A page standing alone keeps its side in
            # the printed book: a lone first page is a recto (right in LTR, left in RTL), a lone last page a verso.
            sides = [1, 0] if rtl else [0, 1]
            if len(spread) == 1:
                lone_first = args.first_single and row_index == 0 and slot == 0
                sides = [sides[1]] if lone_first else [sides[0]]
            for (label, image), side in zip(spread, sides):
                x = left + side * (width + gutter) + (width - image.width) // 2
                sheet.paste(image, (x, top))
                draw.text((x, top + height + 4), label, fill=(60, 60, 60), font=font)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(args.out)
    print(f"Wrote {args.out}: {len(scaled)} pages, {args.direction}, {len(rows)} rows.")


if __name__ == "__main__":
    main()
