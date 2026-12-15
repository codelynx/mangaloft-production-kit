# Start here

The MangaLoft Production Kit lets an AI agent make an editable manga with you in MangaLoft: story, art style,
character sheets, storyboard (ネーム), finished pages, lettering and translations. You approve each step; the agent
keeps the records and builds real MangaLoft pages you can keep editing.

Made by MangaLoft for use with Codex. Independently published and unaffiliated with OpenAI.

## What you need

- A Mac with **MangaLoft 1.3 or later** from the App Store. Editing is free; **exporting needs MangaLoft Plus**.
- The **Codex desktop app** and **Python 3** for the first try.
- After G1, you'll need **image generation** for the art and **Pillow** for the review sheets. If Codex reports Pillow
  missing, ask it to help install Pillow for the Python interpreter it uses.

## Connect MangaLoft to Codex (once)

1. In MangaLoft choose **MangaLoft ▸ Settings…**. In the **AI Agents** section at the bottom, turn on **Allow AI
   agents to connect**, then choose **Copy Connection Settings**. What it copies is a small settings block; the
   address is its `url`, usually `http://127.0.0.1:47615/mcp`.
2. In Codex desktop's settings, open **Plugins** and the **MCPs** tab. Reuse the `mangaloft` entry if it already
   exists. Otherwise choose **Add**, name it `mangaloft`, choose **Streamable HTTP**, paste that address, save, and
   restart Codex.

**After each MangaLoft launch**, turn **Allow AI agents to connect** on again: MangaLoft turns it off when it starts.

## First try (about ten minutes, no images)

1. In Codex desktop choose **File ▸ Open Folder…**, select the folder containing this guide and choose **Open**.
   When asked **Trust this folder?**, choose **Trust folder**: Codex loads the kit's skill only from a trusted folder.
   A new chat opens for that folder.
2. Ask “Check the MangaLoft connection.” You can do this before opening a document. Codex should report the build
   and tool contract, for example “MangaLoft 1.3.0 (46), tool contract 8.”
3. Paste:

   > Use the `mangaloft-production` skill. I want a two-page comedy manga in English, read left to right, about a
   > cat who guards a goldfish bowl from a very patient seagull. Leave the art style open. Show me the setup card,
   > then the story direction, and stop at G1.

Codex shows a setup card (paper, colour, direction, lettering, style) and waits for your answers, then the story
direction. That is G1, the first approval. Reply with changes or approval, and it continues: art style, an image
board of the characters and places, the storyboard, finished pages and lettering, each waiting for you.

## Your work

Each production is a folder in `Productions/`. Its MangaLoft document is saved there; keep it open in MangaLoft while
Codex works. To resume later, open the document and tell Codex which production to continue.

## Privacy

MangaLoft talks to Codex only on your Mac. Codex may send your prompts, images and the page content it reads to its
provider. To keep a document out, choose **File ▸ AI Agent Access ▸ No Access** for it. Shared (collaboration)
documents are never available to agents.

## Updating the kit

Unzip the new version beside your current kit. Copy its kit files into your current kit folder and keep working
from that folder. Leave your existing `Productions` folder where it is, since the episode records point to documents
at that location.

In Finder, press **Command–Shift–.** to show hidden files. Replace the skill folder at
`.agents/skills/mangaloft-production/`, the two guides in `docs/design/`, and the licence and instruction files
from the new kit. Copy its `kit.json` as well. Start a new Codex chat in your current kit folder when you resume.

## Help

If Codex can't find MangaLoft: check that **Allow AI agents to connect** is on, that the `mangaloft` entry exists in
Codex, and that its URL matches **Copy Connection Settings** in MangaLoft. If the connection works but Codex can't
edit your document, check **File ▸ AI Agent Access ▸ Can Read and Edit**. The full guide is
[the production playbook](docs/design/manga-production-playbook.md).
