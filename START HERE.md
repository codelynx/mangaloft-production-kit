# Start here

The MangaLoft Production Kit lets an AI agent make an editable manga with you in MangaLoft: story, art style,
character sheets, storyboard (ネーム), finished pages, lettering and translations. You approve each step; the agent
keeps the records and builds real MangaLoft pages you can keep editing.

Made by MangaLoft for use with Codex. Independently published and unaffiliated with OpenAI.

## Get started

You need a Mac with **MangaLoft 1.3 or later** and a current **Codex desktop app** or **Codex CLI**. Unzip the kit
and keep the whole folder together. If you want Codex to download or update it for you, use the setup prompt in
the [README](README.md).

1. In MangaLoft, open **Settings…**. At the bottom, under **AI Agents**, turn on **Allow AI agents to connect**.
   On first use, read the notice and choose **Allow Connections** if you agree. Turn the switch on again after
   each MangaLoft launch.
2. In Codex desktop, choose **File ▸ Open Folder…**, select the whole **MangaLoft Production Kit** folder, and
   choose **Trust folder** when asked. If you use Codex CLI, open the kit folder in Finder, Control-click it, and
   choose **New Terminal at Folder** under **Services** if shown. Then type `codex` and press Return. If you
   already have Terminal open, type `cd ` (including the space), drag the kit folder into Terminal, press Return,
   then type `codex` and press Return. Trust the kit folder if Codex asks.
3. Paste this into Codex:

   > Check the MangaLoft connection for this kit and tell me the app version and tool contract. Help me if it
   > doesn't connect. Check that Python 3 works. Then use the `mangaloft-production` skill. I want a two-page
   > comedy manga in English, read left to right, about a cat who guards a goldfish bowl from a very patient
   > seagull. Leave the art style open. Show me the setup card, then the story direction, and stop at G1.
   > Talk to me in the language I use.

The kit includes the usual MangaLoft address. If the connection works, you can go straight to the setup card.
No document needs to be open for the connection check. A successful check reports the app version and tool
contract, for example “MangaLoft 1.3.0 (46), tool contract 8.” If your Mac offers to install the **Command Line
Developer Tools** for Python, choose **Install** and tell Codex when it finishes.

The first try takes about ten minutes and generates no images. After G1, you'll need image generation for the
art and Pillow for the review sheets. Ask Codex to help install Pillow if needed. Editing is free. Exporting
requires **MangaLoft Plus**.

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

**Codex can't connect.** Check that **Allow AI agents to connect** is on and that you opened and trusted the
whole kit folder. If it still can't connect, choose **Copy Connection Settings** in MangaLoft and paste the
settings block into Codex. Ask it to check the address and fix the connection for this kit. After a setting
changes, open a new chat in the kit folder for Codex to load it.

**Set it up by hand.** In Codex desktop settings, open **Plugins** and the **MCPs** tab. Reuse an existing
`mangaloft` entry if it has the correct address. Otherwise add or edit the entry named `mangaloft`, choose
**Streamable HTTP**, and paste the `url` from MangaLoft's settings block. Save and restart Codex. If the kit's
connection still has a different address, ask Codex to update it to match. CLI users can ask Codex to set
the address for the kit from its folder.

**Codex connects but can't edit.** Check **File ▸ AI Agent Access ▸ Can Read and Edit** in the document.
See the [production playbook](docs/design/manga-production-playbook.md) for the full workflow.
