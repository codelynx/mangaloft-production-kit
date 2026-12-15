# Release test

Run before tagging a release, on a Mac that has never had the kit: a different Mac, or a user account whose Codex has
no `mangaloft` connection and no copy of the skill. Use only what an artist would have: this repository's release ZIP
and `START HERE.md`.

## Before you start

- MangaLoft from the App Store, at the version in `kit.json` (or later; note which).
- Codex desktop, signed in. Python 3 (`python3 --version` in Terminal).
- For the full run: MangaLoft Plus (export) and Codex image generation.

## 1. Install (about 15 minutes)

1. Download the release ZIP from the repository's Releases page and check its checksum against the `.sha256` file:
   `shasum -a 256 <zip>`.
2. Unzip it into `~/Documents/`. Open `START HERE.md` and follow it exactly; note every place you had to guess.
3. Connect MangaLoft to Codex as `START HERE.md` says.
4. Open the kit folder in Codex desktop, new chat: "Check the MangaLoft connection." Expect the build and tool
   contract, with no document open.
5. Ask: "Which mangaloft-production skill did you load, from which path?" The path must be inside the unzipped kit.

## 2. First try (about 10 minutes)

Paste the first-try prompt from `START HERE.md`. Pass when Codex shows the setup card and stops; after your answers
it shows the story direction and stops at G1, and nothing was created in MangaLoft before you agreed.

## 3. Full run (optional, 1–2 hours)

Continue the first try through style, Image Board, storyboard, G3 and G4: the document is created in
`Productions/`, saved, reopened and exported (PNG, colour, screen).

## 4. Update in place

With a production from step 2 or 3, unzip the same release again beside the kit and follow "Updating the kit" in
`START HERE.md`. Then, in a new chat, resume the production at its last gate. Pass when Codex finds the production and
its document without moving anything.

## Report

Record: Mac model and macOS, MangaLoft version and build, Codex version, kit version and ZIP checksum, the date, the
result of each step, and every confusing moment (the exact words on screen). File it as a GitHub issue or send it to
the maintainers. When all of steps 1, 2 and 4 pass, fill in `tested` in `kit.json` and tag the release.
