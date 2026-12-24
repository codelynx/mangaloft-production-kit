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
