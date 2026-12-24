# Start here

The MangaLoft Production Kit lets an AI agent make an editable manga with you in MangaLoft: story, art style,
character sheets, storyboard (ネーム), finished pages, lettering and translations. You approve each step; the agent
keeps the records and builds real MangaLoft pages you can keep editing.

Made by MangaLoft for use with Codex. Independently published and unaffiliated with OpenAI.

## Set up once

You need a Mac with **MangaLoft 1.3 or later** and a current **Codex desktop app** or **Codex CLI**. Unzip the kit
and keep the whole folder together. That **MangaLoft Production Kit** folder is **your manga workspace**. If you
want Codex to download or update it for you, use the setup prompt in the [README](README.md). If you prefer Terminal,
see [Set up from Terminal](README.md#set-up-from-terminal).

1. In MangaLoft, open **Settings…**. At the bottom, under **AI Agents**, turn on **Allow AI agents to connect**.
   On first use, read the notice and choose **Allow Connections** if you agree. Turn the switch on again after
   each MangaLoft launch.
2. In Codex desktop, choose **File ▸ Open Folder…**, select the whole **MangaLoft Production Kit** folder in
   Documents, and choose **Trust folder** when asked. If the kit is somewhere else, use the path Codex gave you
   during setup. Open a new chat from that workspace. If you use Codex CLI, open the kit folder in Finder, Control-click it, and
   choose **New Terminal at Folder** under **Services** if shown. Then type `codex` and press Return. If you
   already have Terminal open, type `cd ` (including the space), drag the kit folder into Terminal, press Return,
   then type `codex` and press Return. Trust the kit folder if Codex asks.
3. Paste this into the workspace chat:

   > Check that this chat is in my MangaLoft Production Kit folder and that the MangaLoft connection works.
   > Tell me the app version and tool contract. Help me if it doesn't connect. Stop when setup is complete.
   > Talk to me in the language I use.

A successful check reports the live app version and tool contract, for example “MangaLoft 1.3.0 (46), tool
contract 8.” No document needs to be open. Once connected, you're ready. Come back to this workspace when you
want to make or continue a manga. If you'd rather open each manga's own folder in Codex, set that up once below.

## Open your manga folders directly

Set the kit up once for your Mac, then make manga in any folder. Codex keeps a read-only copy of the kit in a hidden
folder (`.mangaloft` in your home folder). Your stories stay where you put them. Paste this into Codex:

> Set up MangaLoft for my Mac account so I can open any manga folder directly in Codex. Reuse my installed
> MangaLoft Production Kit and follow section 7 of its SETUP.md. Ask before installing anything or changing my
> account settings. Leave my manga files as they are, and tell me when to restart Codex.

After any changes, quit and reopen Codex desktop, or start a new Codex CLI session. Open one of your manga
folders and paste:

> Confirm this chat is in my manga folder. Check that the mangaloft-production skill is available, tell me which kit
> version it would use, and call MangaLoft's read_guide tool. Tell me whether these work, then stop.

Once the checks pass, you can open any of your manga folders with **File ▸ Open Folder…**. If you already use
Terminal and your CLI supports it, run `codex app .` from that folder to open it in Codex desktop. If you relaunch MangaLoft, turn on **Allow AI agents
to connect** again.

**Which kit?** A new manga uses the kit you installed. Each manga remembers its kit version, so an update never changes
one you've already started. To work without a kit, say so: "Make this without a production kit." To use a kit made by
someone else, give Codex its GitHub address, folder or ZIP. Codex shows you who made it and asks before installing it.
A kit's text tells the agent what to do, so install only kits from people you trust.

## Start a new manga

Tell Codex your idea and where you want to save the story. Open its folder directly if you've set up your account
as above, or start from the kit workspace and choose a destination. If the open folder already exists, Codex can
create the new series folder inside it. Codex will ask if it needs permission to write to your chosen location.

> Use the `mangaloft-production` skill to help me start a new manga. Ask me for my idea and where I'd like to save
> it. Check that Python 3 works, then show me the story setup card and wait for my answers. Stop at G1 for my
> approval of the story direction.

The card covers choices like paper size, colour, reading direction, and lettering. If your Mac offers to install
the **Command Line Developer Tools** for Python, choose **Install** and tell Codex when it finishes. After G1,
you'll need image generation for art and Pillow for review sheets. Editing is free. Exporting requires
**MangaLoft Plus**.

### Make one quick page

For a single page, such as a gag, Codex asks for the setup once, shows you one rough to approve, then finishes the page.

> Use the `mangaloft-production` skill to make a quick one-page manga: a wizard and a hero find a legendary sword
> that won't come out of its stone.

### Try an example

> Use the `mangaloft-production` skill. Check Python first. I want a two-page comedy manga in English, read left
> to right, about a cat who guards a goldfish bowl from a very patient seagull. Save the sample under
> `Productions` and leave the art style open. Show me the story setup card, wait for my answers, then show me
> the story direction and stop at G1.

This example takes about ten minutes and generates no images through G1.

## When Codex asks permission

Depending on its permission mode, Codex may ask before each MangaLoft step. **Allow once** permits that step.
**Always allow** stops the question for that one tool, also in later chats. It suits tools that only look, such as
`list_documents` and `describe_page`; for tools that change your pages, choose what you're comfortable with.

If you want a different permission mode, change it between messages, not while Codex is working. After a change in the
middle of a task, MangaLoft's tools can be refused until you send your next message.

## Save your work

With this kit, Codex normally creates the document in your manga's folder, after asking you. Save it there with
**File ▸ Save** (⌘S).

Sometimes, for example when you work without a kit, Codex makes a document in a temporary place instead and tells you
so. Save that one yourself once, in your manga's folder:

1. In MangaLoft, click the window Codex names.
2. Choose **File ▸ Save As…** (⇧⌘S), not **Save**. Some versions of MangaLoft save to the temporary place when you
   choose Save.
3. Use the name and folder Codex gives you, then tell Codex you saved it. It checks that the document is in the right place.

After that, **Save** (⌘S) works as usual.

## Continue a manga

Open your manga folder in Codex if you've enabled direct access, or open the kit and give Codex your manga
folder's location. Open the episode document in MangaLoft if one already exists, then tell Codex which episode
to resume.

> Use the `mangaloft-production` skill to continue my manga. Ask me which story and episode to resume, then use
> its saved project records to pick up at the last checkpoint.

## Privacy

MangaLoft talks to Codex only on your Mac. Codex may send your prompts, images and the page content it reads to its
provider. To keep a document out, choose **File ▸ AI Agent Access ▸ No Access** for it. Shared (collaboration)
documents are never available to agents.

## Updating the kit

If you set the kit up for your Mac, ask Codex: "Update my MangaLoft production kit." For a kit folder you work in:

Unzip the new version beside your current kit. Copy its kit files into your current kit folder and keep working
from that folder. Leave your existing `Productions` folder where it is, since the episode records point to documents
at that location.

In Finder, press **Command–Shift–.** to show hidden files. Replace the skill folder at
`.agents/skills/mangaloft-production/`, the `installer` folder, the two guides in `docs/design/`, and the licence and instruction files
from the new kit. Copy its `kit.json` as well. Start a new Codex chat in your current kit folder when you resume.

## Help

**Codex can't connect.** Check that **Allow AI agents to connect** is on and that you opened and trusted the
whole kit folder. Keep only one MangaLoft open: with two, Codex may talk to the wrong one. If it still can't connect, choose **Copy Connection Settings** in MangaLoft and paste the
settings block into Codex. Ask it to check the address and fix the connection for this kit. After a setting
changes, open a new chat in the kit folder for Codex to load it.

**Set it up by hand.** In Codex desktop settings, open **Plugins** and the **MCPs** tab. Reuse an existing
`mangaloft` entry if it has the correct address. Otherwise add or edit the entry named `mangaloft`, choose
**Streamable HTTP**, and paste the `url` from MangaLoft's settings block. Save and restart Codex. If the kit's
connection still has a different address, ask Codex to update it to match. CLI users can ask Codex to set
the address for the kit from its folder.

**Codex connects but can't edit.** Check **File ▸ AI Agent Access ▸ Can Read and Edit** in the document.
See the [production playbook](docs/design/manga-production-playbook.md) for the full workflow.
