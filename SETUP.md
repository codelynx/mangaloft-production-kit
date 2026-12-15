# Setup, guided by Codex

This file is for the AI agent, usually Codex, that an artist asks to set up the MangaLoft Production Kit. The artist
may not be technical. You do the technical work; they do only the steps that need their own hands.

The artist starts with a prompt that names this file **at one release tag**:

> Help me set up the MangaLoft Production Kit. Follow
> https://github.com/codelynx/mangaloft-production-kit/blob/v0.1.0/SETUP.md step by step, and tell me whenever I
> need to click something.

**The tag in that address is the release you install** (`v0.1.0` above). Read it from the address you were given and
use it everywhere below as `<tag>`. Never install a different release, and never look for a newer one, unless the
artist asks for an update in so many words. If they ask, see section 6.

## How to guide

- Talk in the artist's language. Use short sentences and the exact names they will see on screen, in **bold**.
- Give **one** hand step at a time, then wait until they say it's done. Never send a list of clicks to do at once.
- Before each command that downloads something or writes outside the current folder, say in one line what it does.
- Never use `sudo`, never change MangaLoft's settings yourself, and never turn on **Allow AI agents to connect**
  for them. That switch is the artist's own decision: it lets programs on this Mac read and edit open documents.
- If a step fails twice, stop, say plainly what happened, and point to the help section of `START HERE.md` or to
  https://mangaloft.org/learn/production-kit.html.

## 1. Find out what is already done

The artist may paste the prompt again after a setup that stopped part-way. Check, and report in one line each:

- **MangaLoft**: `defaults read /Applications/MangaLoft.app/Contents/Info CFBundleShortVersionString`. It must be 1.3 or
  later; if it is missing or older, ask the artist to install or update **MangaLoft** from the **Mac App Store**.
- **The kit**: the default place is `~/Documents/MangaLoft Production Kit`. If there is no `kit.json` there, ask
  whether they put the kit somewhere else; `mdfind 'kMDItemFSName == "kit.json"'` can help find it (a kit folder has
  `kit.json` naming `"MangaLoft Production Kit"`). Confirm the folder with the artist, then use **that path** as
  `<kit>` everywhere below. Note which `version` and `releaseTag` its `kit.json` names.
- **The connection entry**: is there a `mangaloft` entry in Codex, and at which address? Try `codex mcp list` (if
  `codex` isn't found, the path in the environment variable `CODEX_CLI_PATH`). If neither works, you can't tell yet.

Then: section 2 if there is no kit, section 3 always (it ends quickly when everything works), section 4 at the end.
If the installed kit is older than `<tag>`, tell the artist both versions and ask whether to update (section 5).

## 2. Get the kit

1. Read the release: `curl -fsSL https://api.github.com/repos/codelynx/mangaloft-production-kit/releases/tags/<tag>`.
   Take the asset whose name ends in `.zip` and the one ending in `.zip.sha256`.
2. Make a new temporary folder (`mktemp -d`). Download both there and check the ZIP with `shasum -a 256 -c` on the
   `.sha256` file, run inside that folder. **Stop if it doesn't match.**
3. Unzip in the temporary folder: `ditto -x -k <zip> <temp>/new`. It holds one folder, `MangaLoft Production Kit`.
4. **Check the destination before moving anything.** If `~/Documents/MangaLoft Production Kit` already exists but has
   no readable `kit.json`, stop and ask the artist: is their kit somewhere else (then use that, and this is an
   update or nothing), or should the new kit go to another place (they name it, for example
   `~/Documents/MangaLoft Production Kit 2`)? Never move, merge into, or replace an existing folder you didn't create.
5. Move the folder to the destination; that path is `<kit>`. Remove the temporary folder.

Nothing outside the temporary folder changes until step 5.

**Network access.** Codex often runs commands in a sandbox without network, so the first `curl` can fail with
`Could not resolve host`. Then ask once to run the same command with network access, saying in one line what it
downloads. If that is refused or not possible, **the artist downloads the files**, in one step: give them
`https://github.com/codelynx/mangaloft-production-kit/releases/tag/<tag>` and ask them to download **both** files
under **Assets**, the one ending in `.zip` and the one ending in `.zip.sha256` (not **Source code**), into
**Downloads**. Copy both from `~/Downloads` into the temporary folder and continue at step 2, checksum first. If the
browser renamed the checksum file (for example `.sha256.txt`), use it as it is. Never send the artist to the release
page only to look at it.

## 3. Connect MangaLoft to Codex

The connection works when MangaLoft answers at the address Codex has. Check it even when a `mangaloft` entry already
exists: the entry can be stale, and MangaLoft turns **Allow AI agents to connect** off each time it starts.

1. Ask the artist to open **MangaLoft** and choose **MangaLoft ▸ Settings…**. Settings is one page: the **AI Agents**
   section is at the bottom (there is no tab to click). Ask them to make sure **Allow AI agents to connect** is on. The first time, MangaLoft explains what an agent can see; they choose **Allow
   Connections**. Tell them MangaLoft turns this switch off each time it starts, so they turn it on again whenever
   they work with Codex.
2. Ask them to choose **Copy Connection Settings** and paste the result into the chat. It is a settings block
   (`{"mcpServers": {"mangaloft": {"type": "http", "url": …}}}`); the address is its `url`, usually
   `http://127.0.0.1:47615/mcp`.
3. **Check that MangaLoft answers** at that address:
   `curl -s -m 5 -X POST <address> -H 'Content-Type: application/json' -H 'Accept: application/json, text/event-stream' -d '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-06-18","capabilities":{},"clientInfo":{"name":"kit-setup","version":"1"}}}'`
   A working MangaLoft answers with `mangaloft/toolContractVersion`. If it doesn't, the switch is usually off: ask
   the artist to check it, then try once more.
4. If a `mangaloft` entry **already has that address** and MangaLoft answered, the connection is ready and nothing
   changed: **no restart is needed.** Go to section 4 and say so.
5. If the entry has a **different** address, tell the artist the old and the new one and that MangaLoft now uses the
   new one, and replace it only after they agree. If there is no entry, add one.
6. **Shortcut, optional:** `codex mcp add mangaloft --url <address>` (after `codex mcp remove mangaloft` when
   replacing). If `codex` isn't found, the command is refused, or it fails, don't retry: go straight to step 7.
7. **Otherwise, guide the artist**, one step at a time: in Codex's settings, open **Plugins** and the **MCPs** tab,
   choose **Add** (or open the existing `mangaloft` entry), name `mangaloft`, type **Streamable HTTP**, paste the
   address, **Save**. Write the address out for them on its own line to copy: what they copied from MangaLoft is the
   whole settings block, not the address.

A new or changed entry needs a Codex restart (section 4).

## 4. Next: the first try

Give the artist these, written out in full. **If section 3 added or changed the entry**, this chat ends with a
restart, so give them **before** they quit:

1. Only after a new or changed entry: "Quit Codex (**⌘Q**) and open it again."
2. How to open the kit as the project: "Choose **File ▸ Open Folder…**, select **<name of the kit folder>** in
   **<its parent folder>** and choose **Open**. When asked **Trust this folder?**, choose **Trust folder**: Codex
   loads the kit's skill only from a trusted folder. A new chat opens for that folder." Give the full `<kit>` path,
   as it really is.
3. The exact next prompt, to paste in that chat:
   > Check the MangaLoft connection. Then check that Python 3 works, and help me install it if it doesn't.
4. "Then follow **First try** in `START HERE.md`."

Codex answers the next prompt with the MangaLoft version and tool contract, for example "MangaLoft 1.3.0 (46), tool
contract 8". If it can't reach MangaLoft, **Allow AI agents to connect** is usually off.

For the agent in that next chat: Python 3 is checked with `python3 --version`. On a new Mac this may open a dialog
offering the **Command Line Developer Tools**: the artist chooses **Install**, waits until it finishes, and you check
again. The first try needs Python; nothing before it does, so don't run `python3` during setup.

## 5. Update an installed kit

Only when the installed kit is older than `<tag>` **and** the artist agreed.

1. Do section 2, steps 1–3: download, verify and unzip `<tag>` into a temporary folder. Nothing changes yet.
2. **Find edited kit files.** Read `releaseTag` from the installed `kit.json` and download that release's ZIP the same
   way (verified) into the temporary folder as `<temp>/old`. A kit file the artist edited is one whose installed copy
   differs from its copy in `old`. If the old release can't be found, treat every kit file that differs from the new
   one as possibly edited.
3. If any kit file was edited, list them and ask before overwriting: keep a copy beside it (`<name>.mine`), or skip it.
4. Replace in place **only the kit's own files**: the files the new ZIP contains outside `Productions/`, plus delete
   files the old release had and the new one doesn't (ask first if one was edited). **Never touch `Productions/`**:
   episode records point to their documents at their current paths.
5. Remove the temporary folder and tell the artist the new version. The kit stays at `<kit>`.

If anything fails before step 4, the installed kit is unchanged: say so.

## 6. When the artist asks for an update

Read `https://api.github.com/repos/codelynx/mangaloft-production-kit/releases/latest` (stable releases only). If it is
newer than the installed kit, tell the artist its version and that the setup prompt for it is on
https://mangaloft.org/learn/production-kit.html, with that version's address; pasting it updates the kit through
section 5. Don't install from `latest` yourself.
