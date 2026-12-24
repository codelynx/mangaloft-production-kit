# Customizing the art-style list

The skill offers art styles from `assets/styles.json`. Edit it to make the list your own: rename looks, rewrite
prompts, add or remove entries. The agent reads only this file, so it works without network access or other folders.

Edit a copy of the kit that you keep in your own folder. A kit installed under `~/.mangaloft/kits/` is read only, and a
released version never changes. To install your copy, give it its own `id` and `name` in `kit.json`, raise `version`
with each change, and run `mangaloft-kit install <folder>`.

## An entry

```json
{
  "id": "bw-shonen-screentone",
  "name": "Shonen screentone",
  "output": "bw",
  "looksLike": "Bold black ink, crisp dot screentone, energetic faces and solid blacks.",
  "goodFor": "action, adventure, comedy, sports",
  "prompt": "Black-and-white manga page art in a weekly shonen magazine look. ...",
  "source": "after Style Atlas #6 by SSSS⚡CRYPTOMAN, https://style-atlas-100.sssscryptoman.chatgpt.site/",
  "preview": {"file": "styles/bw-shonen-screentone.png", "promptSha256": "…", "generated": "2026-12-13", "model": "ChatGPT image generation"}
}
```

- `id`: lowercase words joined by hyphens. It is permanent: projects record it, so never reuse or rename an id. To
  rename a look, change `name` only.
- `name`, `looksLike`, `goodFor`: what the artist sees. Plain words; the agent matches them to what the artist asks for.
- `output`: `bw`, `colour` or `both`.
- `prompt`: the base prompt the agent starts every try-out from.
- `source`: credit for the look it follows, with a link. Write "original" for your own.
- `preview`: written by the checker's `record` command; don't edit it by hand.

`previewSubject` at the top is the one scene every preview draws, so the sheet compares like with like.

## Writing a prompt

Describe what you see: line weight and variation, how blacks are used, tone or colour, proportions and faces, finish
(clean, rough, printed). Don't name a living artist, and don't copy anyone's prompt text without their permission;
credit the look you followed in `source`.

## Previews and the sheet

Each entry needs one preview image of `previewSubject`, made from its prompt. Generate it, then (Python 3 with
Pillow: `pip install Pillow`):

```sh
python3 scripts/check_styles.py record <id> <image> --model "ChatGPT image generation"
python3 scripts/check_styles.py build      # composes assets/styles-preview.png
python3 scripts/check_styles.py check      # changes nothing; run after every edit
```

`build` also writes `assets/styles-preview.json`, the record `check` compares the sheet against; keep it with the
sheet. `record` ties the preview to the prompt that made it. Changing a prompt (or `previewSubject`) makes that preview
stale until you record a new one. `build` keeps each image's own generation date: a new layout is not a new sample.
The sheet is a dated gallery; refresh a preview when it no longer shows what its prompt produces.

## Before sharing

Try one sample of your own character with a new or changed entry, then run `check`. A project that already approved a
style keeps its own approved sample, so editing the list never changes a project in progress.
