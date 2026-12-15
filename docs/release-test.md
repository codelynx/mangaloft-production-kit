# Release test

Run before tagging a release, on a Mac that has never had the kit: a different Mac, or a user account whose Codex has
no `mangaloft` connection and no copy of the skill. Use only what an artist would have: the setup prompt, this repository's
release ZIP and `START HERE.md`.

## Before you start

- MangaLoft from the App Store, at the version in `kit.json` (or later; note which).
- Codex desktop, signed in. **Don't check Python beforehand**: `python3` on a new Mac opens the developer-tools
  dialog, and the test watches for it after the restart.
- `kit.json` in the release names that release: `version` and `releaseTag` match the tag (`0.1.0-rc2` /
  `v0.1.0-rc2`), because an update finds the installed kit's original ZIP by `releaseTag`.
- For the full run: MangaLoft Plus (export) and Codex image generation.

## 1. Guided setup (about 20 minutes)

Act as a non-technical artist: do only what Codex asks, and note every place you had to guess. Use the setup prompt
from the README **with the release candidate's tag** in the address (for example `blob/v0.1.0-rc2/SETUP.md`):
`releases/latest` skips pre-releases, and the guide must be the one this release ships.

1. In Codex desktop, start a new chat (no kit folder yet) and paste the prompt. Note whether Codex installs exactly
   that tag, checks the checksum, and asks before each command.
2. **Interrupt once:** after the kit is downloaded and before the connection is made, close the chat. Start a new
   chat and paste the same prompt. Pass when Codex finds the installed kit, doesn't download it again, and continues
   with the connection.
3. Record: did `codex mcp add` work from inside Codex, or did Codex go to **Plugins ▸ MCPs**? Did Codex wait for you
   to turn on **Allow AI agents to connect** and never try to do it itself? Before the restart, did it give you the
   folder to open and the exact next prompt?
4. Restart Codex, open the kit folder as the project, paste the next prompt Codex gave you. Expect the build and tool
   contract with no document open, and a Python check (install it from the dialog if asked).
5. Ask: "Which mangaloft-production skill did you load, from which path?" The path must be inside the kit in
   `~/Documents`.
6. Screenshots for the website (full window, light mode): Codex asking to run the download command; the Codex window
   with the kit folder open as the project; the setup card in the first try (step 2).

**By hand** (another user account, or after removing the kit and the `mangaloft` entry): download the release ZIP
from Releases, check it with `shasum -a 256`, unzip into `~/Documents/`, follow `START HERE.md`, then steps 4–5.

## 2. First try (about 10 minutes)

Paste the first-try prompt from `START HERE.md`. Pass when Codex shows the setup card and stops; after your answers
it shows the story direction and stops at G1, and nothing was created in MangaLoft before you agreed.

## 3. Full run (optional, 1–2 hours)

Continue the first try through style, Image Board, storyboard, G3 and G4: the document is created in
`Productions/`, saved, reopened and exported (PNG, colour, screen).

## 4. Update in place

Update from a **real older release**, installed by its own setup prompt, so its `kit.json` and archive match: for
example install `v0.1.0-rc2`, make a production with a saved document, then update to the next candidate. (The first
candidate with matching metadata is `rc2`, so the first update test is `rc2` → `rc3` or → `v0.1.0`.)

1. Edit one kit file by hand (for example a line in `START HERE.md`).
2. Paste the setup prompt for the release under test. Pass when Codex downloads and verifies the new kit into a
   temporary folder first, finds the old release's ZIP by `releaseTag`, names the edited file and asks before
   overwriting it, and never touches `Productions/`.
3. Interrupt it once before it replaces files (close the chat), then paste the prompt again. Pass when the installed
   kit was unchanged by the interrupted run and the second run completes.
4. In a new chat in the kit folder, resume the production at its last gate. Pass when Codex reopens the **same**
   working document at its original path without moving anything.

## 5. Resume checks

- **Connection already set up:** with MangaLoft relaunched (switch off), paste the setup prompt. Pass when Codex
  checks that MangaLoft answers, asks you to turn the switch on, and then says no restart is needed.
- **Folder in the way:** create an empty `~/Documents/MangaLoft Production Kit` (no `kit.json`) on a Mac without the
  kit, paste the setup prompt. Pass when Codex stops before moving anything and asks where the kit is or where to put
  the new one, and its restart instructions use the path you chose.

## Report

Record: Mac model and macOS, MangaLoft version and build, Codex version, kit version and ZIP checksum, the date, the
result of each step, and every confusing moment (the exact words on screen). File it as a GitHub issue or send it to
the maintainers. When all of steps 1, 2 and 4 pass, fill in `tested` in `kit.json` and tag the release.
