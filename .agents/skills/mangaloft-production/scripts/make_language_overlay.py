#!/usr/bin/env python3
"""Visual difference check: overlay one page's original-language render and one translation's render.

The original's ink is drawn magenta and the translation's cyan, combined with Multiply, so ink both renders share
shows blue (blue can also mean two different balloons overlap there). Cyan or magenta outside that language's balloons
and text is a finding: a layer with the wrong language tag, or art changed in only one edition. A legend names the
languages. The two renders must have the same pixel size (same page, same crop): a mismatch stops the overlay.

  make_language_overlay.py --original ja=PG-002/renders/v005/lettered.png \
      --translation en=PG-002/translations/en/v005/lettered.png --out reviews/overlay-PG-002-ja-en.png
"""
import argparse
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFont

LEGEND_HEIGHT = 48


def labelled(value, flag):
    code, sep, path = value.partition("=")
    if not sep or not code or not path:
        sys.exit(f"make_language_overlay: {flag} takes CODE=PATH, got {value!r}")
    try:
        return code, Image.open(Path(path)).convert("L")
    except OSError as error:
        sys.exit(f"make_language_overlay: cannot read {path} ({error})")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--original", required=True, help="CODE=PATH of the original-language render")
    parser.add_argument("--translation", required=True, help="CODE=PATH of the translation's render")
    parser.add_argument("--out", required=True, help="output PNG")
    args = parser.parse_args()

    original_code, original = labelled(args.original, "--original")
    translation_code, translation = labelled(args.translation, "--translation")
    if original.size != translation.size:
        sys.exit(f"make_language_overlay: sizes differ ({original_code} {original.size[0]}x{original.size[1]}, "
            f"{translation_code} {translation.size[0]}x{translation.size[1]}); render both at the same size and crop")

    white = Image.new("L", original.size, 255)
    magenta = Image.merge("RGB", (white, original, white))
    cyan = Image.merge("RGB", (translation, white, white))
    overlay = ImageChops.multiply(magenta, cyan)

    sheet = Image.new("RGB", (overlay.width, overlay.height + LEGEND_HEIGHT), "white")
    sheet.paste(overlay, (0, LEGEND_HEIGHT))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default(size=20)
    x = 12
    for colour, text in (((255, 0, 255), f"{original_code} only"), ((0, 255, 255), f"{translation_code} only"),
            ((0, 0, 255), "both (shared ink)")):
        draw.rectangle((x, 14, x + 20, 34), fill=colour)
        draw.text((x + 28, 13), text, fill="black", font=font)
        x += 40 + int(draw.textlength(text, font=font))
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out)
    print(out)


if __name__ == "__main__":
    main()
