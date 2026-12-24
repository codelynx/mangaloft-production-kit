# MangaLoft Production Kit

An agent skill and playbook for making editable manga in [MangaLoft](https://mangaloft.org) with an AI agent: story,
art style, character sheets, storyboard, finished pages, lettering and translations, with the artist approving each
step. Made by MangaLoft for use with Codex. Independently published and unaffiliated with OpenAI.

**Artists:** on a Mac, Codex is part of the **ChatGPT desktop app** (ChatGPT.app). Open it, choose **Codex** (not
ChatGPT) from the menu at the top left, start a new chat and paste this. Codex sets everything up with you:

> Help me set up the MangaLoft Production Kit. Follow
> https://github.com/codelynx/mangaloft-production-kit/blob/v0.2.0/SETUP.md step by step, and tell me whenever I need
> to click something.

Already have the kit? Turn on AI Agents in MangaLoft and run the connection check in [START HERE](START%20HERE.md).
You can work from the kit workspace or use the one-time setup to open each manga's own folder in Codex directly.
To download it yourself, get the ZIP from
[Releases](https://github.com/codelynx/mangaloft-production-kit/releases).

## Set up from Terminal

Prefer typing commands? These set the kit up for your Mac account, so you can open any manga folder in Codex. You need
MangaLoft and the ChatGPT desktop app installed. Use one Terminal window for all the steps, and stop if a command fails.

1. Download the kit into a temporary folder, check it against its published checksum, and unzip it:

   ```sh
   cd "$(mktemp -d)" &&
   base="https://github.com/codelynx/mangaloft-production-kit/releases/download/v0.2.0" &&
   zip="MangaLoft-Production-Kit-0.2.0.zip" &&
   curl -fLO "$base/$zip" &&
   curl -fLO "$base/$zip.sha256" &&
   shasum -a 256 -c "$zip.sha256" &&
   unzip -q "$zip"
   ```

   Continue only if it says `MangaLoft-Production-Kit-0.2.0.zip: OK`.

2. Let this Terminal window find the `codex` command inside the ChatGPT app, if you don't have it separately:

   ```sh
   if ! command -v codex >/dev/null 2>&1; then
     export PATH="/Applications/ChatGPT.app/Contents/Resources/codex-cli/bin:$PATH"
   fi
   ```

3. Install the kit. The first run installs nothing: it shows who made the kit and prints a second command ending in
   `--trust sha256:…`. It stops there on purpose (exit code 3) to wait for your yes. Run the second command if you agree.

   ```sh
   "MangaLoft Production Kit/installer/mangaloft-kit" install https://github.com/codelynx/mangaloft-production-kit/releases/tag/v0.2.0
   ```

4. Look at the `Connection:` line at the end:
   - `ok`: nothing to do.
   - `missing`: connect Codex to MangaLoft with `codex mcp add mangaloft --url http://127.0.0.1:47615/mcp`.
   - `different`: Codex already has another `mangaloft` connection. Look at what it is before you change it.
   - `unknown`: the `codex` command wasn't found or didn't answer. Follow "Set it up by hand" in
     [START HERE](START%20HERE.md).

5. Check the setup. It should say `Starter skill: in place` and `Connection: ok`:

   ```sh
   ~/.mangaloft/bin/mangaloft-kit list --connection
   ```

6. That checks the settings only. To check the real connection, turn on **Allow AI agents to connect** in MangaLoft's
   **Settings…**, quit and reopen the ChatGPT app, open a manga folder in Codex and paste this into a new chat:

   > Check that the mangaloft-production skill is available, tell me which kit version you would use, and call
   > MangaLoft's read_guide tool. Report whether everything works, then stop.

If the install stops because a `mangaloft-production` skill is already there, follow section 7 of [SETUP](SETUP.md).

To update a kit installed this way, run `~/.mangaloft/bin/mangaloft-kit update mangaloft-production`.

## What you can do

- **Make a full series.** Go from an idea to finished pages, approving each step.
- **Make one quick page.** For a gag or a test, approve one rough and Codex finishes the page.
- **Start in any folder.** Set the kit up once for your Mac, then open any manga folder in Codex.
- **Keep a series on its kit version.** Each series remembers the version it started with, so an update doesn't change it.
- **Choose your kit.** Use this one, one made by someone else, or none. Codex shows you who made a kit and asks before
  installing it.

The last four need kit 0.2.0 or later. [START HERE](START%20HERE.md) has the prompts to paste, and explains how to save
your work and update the kit.

## What's inside

| Path | What it is |
|---|---|
| `START HERE.md` | Connecting MangaLoft to Codex, starting, saving or continuing a manga, and updating the kit |
| `SETUP.md` | For the agent: setting up the kit with the artist, one step at a time |
| `.agents/skills/mangaloft-production/` | The skill: instructions, record templates, style list with reference images, helper scripts |
| `docs/design/manga-production-playbook.md` | The production playbook: gates, self-review, lettering, translations |
| `docs/design/agent-interface-manga-building-guide.md` | Building native MangaLoft pages through the agent interface |
| `Productions/` | Default story location if you choose to keep your work in the kit |
| `installer/` | `mangaloft-kit`, which installs kits for every manga folder on the Mac, and its starter skill |
| `docs/release-test.md` | The clean-Mac test run before each release |
| `kit.json` | Kit version and the MangaLoft build, tool contract and client it was tested with |

## Forks and contributions

Forks and adaptations are welcome. Please give your fork a distinct name. You may say "Based on the MangaLoft
Production Kit" and link back to this project. Please avoid implying that MangaLoft publishes or endorses your fork.

Improvements are welcome as pull requests: see [CONTRIBUTING](CONTRIBUTING.md) and the
[code of conduct](CODE_OF_CONDUCT.md). Security or privacy problems: see [SECURITY](SECURITY.md).

## Licence

Blank production templates use CC0, documents and cleared images use CC BY 4.0, and scripts use MIT. See [LICENSE](LICENSE.md) for which files fall under each.
