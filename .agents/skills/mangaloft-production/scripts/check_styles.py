#!/usr/bin/env python3
"""Check, record and build the bundled art-style list (assets/styles.json).

  check_styles.py check                 validate the list, its previews and the sheet; changes nothing
  check_styles.py record ID IMAGE --model NAME [--date YYYY-MM-DD]
                                        copy IMAGE in as ID's preview and stamp the prompt it was made from
  check_styles.py build                 compose assets/styles-preview.png from the previews

A preview is tied to the prompt and subject that produced it: editing either makes it stale until a new
image is recorded. Building the sheet keeps each image's own generation date; a new layout is not a new sample.
"""

import argparse
import datetime
import hashlib
import json
import re
import shutil
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ASSETS = Path(__file__).resolve().parent.parent / "assets"
LIST = ASSETS / "styles.json"
PREVIEWS = ASSETS / "styles"
SHEET = ASSETS / "styles-preview.png"
SHEET_RECORD = ASSETS / "styles-preview.json"
OUTPUTS = {"bw", "colour", "both"}
TEXT_FIELDS = ("name", "looksLike", "goodFor", "prompt", "source")
ID_PATTERN = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
DATE_PATTERN = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def valid_date(text):
	if not isinstance(text, str) or not DATE_PATTERN.match(text):
		return False
	try:
		datetime.date.fromisoformat(text)
	except ValueError:
		return False
	return True


def prompt_hash(doc, entry):
	return hashlib.sha256(f"{entry['prompt']}\n{doc['previewSubject']}".encode()).hexdigest()


def file_hash(path):
	return hashlib.sha256(path.read_bytes()).hexdigest()


def load():
	return json.loads(LIST.read_text())


def sheet_inputs(doc):
	"""Everything the sheet shows: names, images, and the model and date printed in its caption."""
	return [
		{
			"id": e["id"],
			"name": e["name"],
			"image": file_hash(ASSETS / e["preview"]["file"]),
			"model": e["preview"]["model"],
			"generated": e["preview"]["generated"],
		}
		for e in doc["styles"]
	]


def problems(doc, require_sheet):
	found = []
	readable = True
	if not str(doc.get("previewSubject", "")).strip():
		found.append("previewSubject is empty")
	seen = set()
	for index, entry in enumerate(doc.get("styles", [])):
		sid = entry.get("id")
		where = sid or f"entry {index + 1}"
		if not sid or not ID_PATTERN.match(sid):
			found.append(f"{where}: id must be lowercase words joined by hyphens")
		elif sid in seen:
			found.append(f"{where}: duplicate id")
		seen.add(sid)
		for field in TEXT_FIELDS:
			if not str(entry.get(field, "")).strip():
				found.append(f"{where}: {field} is empty")
		if entry.get("output") not in OUTPUTS:
			found.append(f"{where}: output must be one of {sorted(OUTPUTS)}")
		preview = entry.get("preview")
		if not preview:
			found.append(f"{where}: no preview recorded")
			readable = False
			continue
		path = ASSETS / preview.get("file", "")
		try:
			with Image.open(path) as image:
				image.verify()
		except Exception:
			found.append(f"{where}: preview {preview.get('file')} is missing or unreadable")
			readable = False
			continue
		if not valid_date(preview.get("generated")):
			found.append(f"{where}: preview date must be a real YYYY-MM-DD date")
			readable = False
		if not str(preview.get("model", "")).strip():
			found.append(f"{where}: preview model is empty")
			readable = False
		if "prompt" in entry and doc.get("previewSubject") and preview.get("promptSha256") != prompt_hash(doc, entry):
			found.append(f"{where}: preview is stale (prompt or subject changed since it was made); record a new one")
	if readable and require_sheet:
		if not SHEET.exists() or not SHEET_RECORD.exists():
			found.append("sheet not built; run build")
		else:
			try:
				with Image.open(SHEET) as image:
					image.verify()
				record = json.loads(SHEET_RECORD.read_text())
			except Exception:
				found.append("sheet or its record is unreadable; run build")
			else:
				if record.get("sheet") != file_hash(SHEET):
					found.append("sheet image does not match its record; run build")
				elif record.get("styles") != sheet_inputs(doc):
					found.append("sheet is stale; run build")
	return found


def command_check(_):
	found = problems(load(), require_sheet=True)
	for line in found:
		print(f"✗ {line}")
	if found:
		return 1
	print(f"✓ {len(load()['styles'])} styles, previews current, sheet current")
	return 0


def command_record(args):
	doc = load()
	entry = next((e for e in doc["styles"] if e.get("id") == args.id), None)
	if entry is None:
		sys.exit(f"no style with id {args.id}")
	if args.date and not valid_date(args.date):
		sys.exit(f"--date {args.date} is not a real YYYY-MM-DD date; nothing recorded")
	if not args.model.strip():
		sys.exit("--model is empty; nothing recorded")
	source = Path(args.image).expanduser()
	with Image.open(source) as image:
		image.verify()
	PREVIEWS.mkdir(exist_ok=True)
	target = PREVIEWS / f"{args.id}{source.suffix.lower()}"
	shutil.copyfile(source, target)
	entry["preview"] = {
		"file": str(target.relative_to(ASSETS)),
		"promptSha256": prompt_hash(doc, entry),
		"generated": args.date or datetime.date.today().isoformat(),
		"model": args.model,
	}
	LIST.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n")
	print(f"recorded {target.relative_to(ASSETS)} for {args.id}")
	return 0


def command_build(_):
	doc = load()
	found = problems(doc, require_sheet=False)
	if found:
		for line in found:
			print(f"✗ {line}")
		return 1
	columns, cell, gap, label = 4, 360, 24, 52
	styles = doc["styles"]
	rows = (len(styles) + columns - 1) // columns
	title_band, foot_band = 70, 60
	width = gap + columns * (cell + gap)
	height = title_band + rows * (cell + label + gap) + foot_band
	sheet = Image.new("RGB", (width, height), (238, 236, 232))
	draw = ImageDraw.Draw(sheet)
	draw.text((gap, 22), "MangaLoft art styles", fill=(30, 30, 30), font=ImageFont.load_default(size=30))
	name_font = ImageFont.load_default(size=20)
	for index, entry in enumerate(styles):
		x = gap + (index % columns) * (cell + gap)
		y = title_band + (index // columns) * (cell + label + gap)
		with Image.open(ASSETS / entry["preview"]["file"]) as image:
			image = image.convert("RGB")
			image.thumbnail((cell, cell))
			sheet.paste(image, (x + (cell - image.width) // 2, y + (cell - image.height) // 2))
		draw.text((x, y + cell + 8), entry["name"], fill=(40, 40, 40), font=name_font)
	made = sorted({(e["preview"]["model"], e["preview"]["generated"][:7]) for e in styles})
	months = "; ".join(
		f"{model}, {datetime.date.fromisoformat(month + '-01').strftime('%B %Y')}" for model, month in made
	)
	draw.text((gap, height - foot_band + 18), f"Examples generated with {months}. A sample of your own character decides.",
		fill=(70, 70, 70), font=ImageFont.load_default(size=18))
	sheet.save(SHEET)
	SHEET_RECORD.write_text(json.dumps({"sheet": file_hash(SHEET), "styles": sheet_inputs(doc)}, indent=2) + "\n")
	print(f"built {SHEET.relative_to(ASSETS.parent)} ({len(styles)} styles)")
	return 0


def main():
	parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
	sub = parser.add_subparsers(dest="command", required=True)
	sub.add_parser("check").set_defaults(run=command_check)
	record = sub.add_parser("record")
	record.add_argument("id")
	record.add_argument("image")
	record.add_argument("--model", required=True, help='The image generator, e.g. "ChatGPT image generation"')
	record.add_argument("--date", help="Generation date, YYYY-MM-DD (default today)")
	record.set_defaults(run=command_record)
	sub.add_parser("build").set_defaults(run=command_build)
	args = parser.parse_args()
	sys.exit(args.run(args))


if __name__ == "__main__":
	main()
