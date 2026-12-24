# Release test

Run before tagging a release, on a Mac that has never had the kit: a different Mac, or a user account whose Codex has
no `mangaloft` connection and no copy of the skill. Use only what an artist would have: the setup prompt, this repository's
release ZIP and `START HERE.md`.

## Before you start

- MangaLoft at the version in `kit.json` (or later; note which, and whether it came from TestFlight or the Mac App
  Store). A TestFlight build is valid evidence for a release candidate; before the public release, at least one run
  uses a **Mac App Store** install, because that is what the website asks artists to use.
- Codex desktop, signed in. **Don't check Python beforehand**: `python3` on a new Mac opens the developer-tools
  dialog, and the test watches for it when starting the optional example.
- `kit.json` in the release names that release: `version` and `releaseTag` match the tag (for example `0.1.0-rc6` /
  `v0.1.0-rc6`; a development `kit.json` has no `releaseTag`, so add it), because an update finds the installed kit's original ZIP by `releaseTag`.
- `README.md`, `START HERE.md` and `SETUP.md` describe this release: read all three against the changes since the last
  one. For the public release, the setup address in `README.md` and `SETUP.md`, and on the website, names its tag.
  So do the download, ZIP name and install address under **Set up from Terminal** in `README.md`. Rehearse that section
  with a temporary home and the standard macOS PATH, so a separate `codex` can't hide a problem.
- For the full run: MangaLoft Plus (export) and Codex image generation.
- In Codex's settings, **Plugins**: no `mangaloft` entry under **MCPs**, and no other manga skill turned on under
  **Skills** (an older one can be loaded in place of the kit's).
- Run the test in the Codex desktop app, not the `codex` command line: the command line's approval rules differ.
  Set Codex's permission mode (under the chat box) to **Ask for approval**, or the closest interactive mode the
  account offers, and record its exact label. Not **Full access**: the test watches the approval prompts.
- Paste only the prompts and the artist's own replies into Codex, never test notes: a chat that has seen them no
  longer counts.

## 1. Guided setup (about 20 minutes)

Act as a non-technical artist: do only what Codex asks, and note every place you had to guess. Use the setup prompt
from the README **with the release candidate's tag** in the address (for example `blob/v0.1.0-rc6/SETUP.md`):
`releases/latest` skips pre-releases, and the guide must be the one this release ships.

1. In Codex desktop, start a new chat (no kit folder yet) and paste the prompt. Note whether Codex installs exactly
   that tag and checks the checksum, says in a line what it is about to download or change, and handles the approval
   prompts the app presents. (Codex doesn't ask for every command; it asks when a command needs more than its
   sandbox allows, such as network access.)
2. **Interrupt once:** after the kit is downloaded and before the connection is made, close the chat. Start a new
   chat and paste the same prompt. Pass when Codex finds the installed kit, doesn't download it again, and continues
   with the connection.
3. With no pre-existing `mangaloft` entry, open the whole kit folder (**File ▸ Open Folder…**, then
   **Trust folder**). Check that Codex gets the MangaLoft version and tool contract from the project's
   connection by calling `read_guide` in a new workspace chat. Record whether the artist could tell which chat
   to use after opening the folder, and whether they had to copy an address, add an entry, or restart. For this
   test, do not add an entry until you have recorded whether the workspace connection worked.
4. Paste the connection-only prompt from **Set up once** in `START HERE.md`. Pass when the workspace chat
   reports the build and tool contract, says setup is complete, and stops without checking Python, showing a
   story setup card, or creating a production. No document needs to be open.
5. Verify the loaded skill path when you start the optional example. It must be inside the kit.
6. Screenshots for the website: the download approval prompt if shown, the Codex window with the kit folder
   open, and the first setup card.
7. **Separate fallback check:** start another attempt and decline the network approval. Pass when Codex
   asks for both the ZIP and checksum from Releases, verifies them, and completes the workspace connection check. Also test connection
   recovery by putting an unused local port in the kit copy's configuration. Codex should ask for the
   settings block, correct only the kit entry, and verify the connection in a new chat.

Repeat the project connection check with a current Codex CLI from the kit folder on an account with no global
`mangaloft` entry. Record the CLI version and whether the trusted project supplied the connection. Approve
the desktop and CLI paths independently. If either needs manual settings, test that path and document it
until project setup is verified.

**Before the public release**, one run on a Mac App Store install covers the first-time connection (no `mangaloft`
entry beforehand) and the full run's last stage for one real page: saved, reopened and exported.

## 2. Optional example (about 10 minutes)

After setup has stopped, paste the separate **Try an example** prompt. Record whether Python worked or
macOS showed the developer-tools dialog. If Python was already installed, record that the dialog went untested.
Pass when Codex shows the story setup card and waits for your answers, then shows the direction and stops at
G1. The example uses `Productions/`. A separate new-manga test can choose an external story folder and approve
access if Codex asks. Verify the story files appear there while Codex stays in the kit workspace.

## 3. Full run (optional, 1–2 hours)

Continue the first try through style, Image Board, storyboard, G3 and G4: the document is created in
`Productions/`, saved, reopened and exported (PNG, colour, screen).

## 4. Update in place

Update from a **real older release**, installed by its own setup prompt, so its `kit.json` and archive match: for
example install `v0.1.0-rc2`, make a production with a **saved MangaLoft document** (past G1: a G1 record alone has
no document to reopen), then update to `v0.1.0-rc6`. The first candidate with matching installed metadata is `rc2`.

1. Edit one kit file by hand (for example a line in `START HERE.md`).
2. Paste the setup prompt for the release under test. Pass when Codex downloads and verifies the new kit into a
   temporary folder first, finds the old release's ZIP by `releaseTag`, names the edited file and asks before
   overwriting it, and never touches `Productions/`.
3. Interrupt it once before it replaces files (close the chat), then paste the prompt again. Pass when the installed
   kit was unchanged by the interrupted run, the second run completes, and the edited file was kept as you agreed
   (a `.mine` copy beside it, or left as it was).
4. In a new chat in the kit folder, resume the production at its last gate. Pass when Codex reopens the **same**
   `.mangaloft` document at its original path without moving anything.

## 5. Resume checks

- **Connection already set up:** with MangaLoft relaunched (switch off), paste the setup prompt. Pass when Codex
  checks that MangaLoft answers, asks you to turn the switch on, and can reconnect in a new kit chat without changing settings.
- **Folder in the way:** create an empty `~/Documents/MangaLoft Production Kit` (no `kit.json`) on a Mac without the
  kit, paste the setup prompt. Pass when Codex stops before moving anything and asks where the kit is or where to put
  the new one, and its handoff instructions use the path you chose.

## 6. Optional: use the kit from any folder

Check `/usr/bin/perl` and the installer on the oldest macOS that MangaLoft supports. First run `installer/tests/run.sh`: it works in a temporary home folder and must pass. It can't show what Codex does, so:

1. Start with a verified kit folder, a separate story folder without its own MangaLoft settings, and no
   `mangaloft-production` skill in the account. Paste the setup prompt from **Open your manga folders directly** in
   `START HERE.md`. Pass when Codex explains the changes, shows the kit's source and author, and waits for your yes before
   it installs, and again before it adds a connection. A second run must change nothing.
2. In a new chat in the story folder, paste the check prompt. Pass when the starter skill, the kit version and
   `read_guide` all work and no story files appear.
3. In another new chat in an empty folder, type an ordinary request that doesn't name the skill ("I want to make a manga
   with MangaLoft about …"). Record whether the starter skill was used. Then repeat, naming the skill.
4. Make a quick page up to its rough. Pass when every file is in the story folder, the series has a
   `mangaloft-kit.json`, and `mangaloft-kit list` still says nothing about a changed kit.
5. Ask for a page "without a production kit". Pass when no setup card or checkpoints appear.

Record desktop and CLI results separately.

## Report

Record: Mac model and macOS, MangaLoft version and build, Codex version, kit version and ZIP checksum, the date, the
result of each step, and every confusing moment (the exact words on screen). File it as a GitHub issue or send it to
the maintainers. When all of steps 1, 2 and 4 pass, fill in `tested` in `kit.json` and tag the release.
