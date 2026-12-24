# Setup, guided by Codex

This file is for the AI agent, usually Codex, that an artist asks to set up the MangaLoft Production Kit. The artist
may not be technical. You do the technical work; they do only the steps that need their own hands.

The artist starts with a prompt that names this file **at one release tag**:

> Help me set up the MangaLoft Production Kit. Follow
> https://github.com/codelynx/mangaloft-production-kit/blob/v0.2.0/SETUP.md step by step, and tell me whenever I
> need to click something.

**The tag in that address is the release you install** (`v0.2.0` above). Read it from the address you were given and
use it everywhere below as `<tag>`. Never install a different release, and never look for a newer one, unless the
artist asks for an update in so many words. If they ask, see section 6. If they want to open their manga folders directly, see section 7.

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

1. Ask the artist to open **MangaLoft ▸ Settings…** and turn on **Allow AI agents to connect** in the **AI Agents**
   section at the bottom. On first use, they read the notice and choose **Allow Connections** if they agree.
   Only ask if the artist has not already enabled it. MangaLoft turns the switch off each time it starts.
2. If the installed kit has its own `.codex/config.toml` defining `mangaloft`, use that connection for the kit.
   Continue to section 4. The connection is loaded when the artist opens and trusts the kit folder.
   Verify it in the chat opened from that folder. An existing entry outside the kit can make a check in the
   installation chat pass even when the project connection is unavailable.
3. For a kit without the project configuration, or if the project connection fails after the folder is trusted,
   ask the artist to choose **Copy Connection Settings** in MangaLoft and paste the block. Read only
   `mcpServers.mangaloft.url`. Accept a local HTTP address at `127.0.0.1` with an explicit port and the `/mcp`
   path. Keep the verified address in the kit's `mcp_servers.mangaloft` configuration. Explain the change
   before writing it, preserve any other settings, and open a new chat in the kit folder to verify it.
4. If the kit configuration still cannot be loaded, walk the artist through the manual connection in **Help**
   in `START HERE.md`, one step at a time. If `codex` is available, offer to register the copied address with
   `codex mcp add mangaloft --url <address>` instead. Ask first because this also affects other folders.
   Reuse an existing matching entry. If one differs, explain the old and new addresses and let the artist
   edit it in settings. After a new or changed global entry, restart Codex and check again from the kit.

## 4. Finish the connection check

Tell the artist “The kit is installed. This folder is your manga workspace. Come back to it for every story.”
Give the actual path on a line of its own. On desktop, the next action is **File ▸ Open Folder…**. They select
that folder and choose **Trust folder** if asked. Explain that the setup chat stays where it started and that
the artist should switch to the new chat in the opened workspace. If they cannot find the folder in the picker,
have them press **⌘⇧G** and paste the path you gave them. CLI users open Terminal in that folder and run `codex`;
see **Set up once** in `START HERE.md` for the Finder route.

Give the artist the connection-only prompt from **Set up once** in `START HERE.md`, in their language. If
they reply in the old setup chat, check the current directory. When it is still outside the workspace, give
only the next step to open or switch to the workspace. In the workspace chat, verify the current directory,
call MangaLoft's `read_guide`, and report the live build and tool contract. A direct HTTP response outside
the workspace doesn't establish that Codex loaded the workspace connection. If it fails, use section 3.

Once the connection is verified, say “Setup is complete. You can start a new manga or continue an existing one
whenever you're ready.” Stop there. Setup doesn't check Python, ask creative questions or a story destination,
or create story files. Point to the separate prompts in `START HERE.md`, including the optional example.

## 5. Update an installed kit

Only when the installed kit is older than `<tag>` **and** the artist agreed.

1. Do section 2, steps 1–3: download, verify and unzip `<tag>` into a temporary folder. Nothing changes yet.
2. **Find edited kit files.** Read `releaseTag` from the installed `kit.json` and download that release's ZIP the same
   way (verified) into the temporary folder as `<temp>/old`. A kit file the artist edited is one whose installed copy
   differs from its copy in `old`. If the new ZIP introduces a path that already exists locally, treat the installed
   file as an edit even if the old ZIP had no such path. This includes an artist's existing `.codex/config.toml`.
   If the old release can't be found, treat every kit file that differs from the new one as possibly edited.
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


## 7. Optional: use the kit from any manga folder

Do this only when the artist asks to use MangaLoft from folders outside the kit. It applies to the artist's Mac
account, Codex desktop and CLI alike. First say in a few lines what will change, and wait for their agreement:

- `~/.mangaloft/` holds a read-only copy of the kit, one folder per version, and the small `mangaloft-kit` command;
- `~/.agents/skills/mangaloft-production/` holds a small starter skill that finds the right kit in a new chat;
- Codex's account settings get a `mangaloft` connection, only if they don't have one.

Their manga folders and the kit folder in Documents stay as they are. Work through these steps, one approval at a time:

0. **Check what it needs.** The installer uses the Perl that comes with macOS: `/usr/bin/perl -MJSON::PP -e 1` must
   print nothing. If macOS has no Perl, stop and use the kit from its own folder (sections 3 and 4). Installing needs
   no Python; making a manga does, and that is checked when the artist starts one.
1. **Install.** Locate the kit folder as in section 1; it needs `installer/mangaloft-kit` (version 0.2.0 or later;
   offer to update an older kit first: to the release the artist names, section 5, or the latest stable one, section 6).
   Codex may ask for network access and to write outside the open folder. Install from GitHub, with the `releaseTag`
   in that folder's `kit.json` as `<tag>`, also when the artist says to reuse their installed kit: that means using its
   installer, and `update` can fetch new versions only for a kit installed from the address.

   ```sh
   "<kit>/installer/mangaloft-kit" install https://github.com/codelynx/mangaloft-production-kit/releases/tag/<tag>
   ```

   Use `"<kit>"` in place of the address only if network access is refused or fails, and tell the artist that `update`
   won't fetch new versions until the kit is installed from the address.
   The first run installs nothing: it prints the kit's source, author, licence and digest, and exits with code 3. Show
   these to the artist, and after their yes run the command it printed, with its `--trust` value. Never pass `--trust`
   without that yes.
2. **If it refuses.** A skill named `mangaloft-production` may already be there, for example a link made by an earlier
   version of this section. The command leaves it alone. Tell the artist what it is and where it points, and move it
   aside only after their yes. Then repeat step 1.
3. **Check the connection.** The install ends with a `Connection:` line about the ACCOUNT's settings, not this folder's:
   - `ok`: reuse it.
   - `missing`: with the artist's yes, run `codex mcp add mangaloft --url http://127.0.0.1:47615/mcp`. First check that
     MangaLoft answers there; if it doesn't, use **Copy Connection Settings** and the address check in section 3.
   - `different`: explain what is there and what MangaLoft uses, and let the artist decide. Change nothing yourself first.
   - `unknown`: have the artist look in **Plugins ▸ MCPs**, as in **Help** in `START HERE.md`.

   Leave their other connections and settings as they are. `~/.mangaloft/bin/mangaloft-kit list --connection` repeats
   the check.
4. **Verify in a new chat.** Have the artist quit and reopen Codex desktop, or start a new CLI session, open a manga
   folder outside the kit, and paste the check from **Open your manga folders directly** in `START HERE.md`. Pass only
   when that chat finds the starter skill, names the kit version, and calls MangaLoft's `read_guide`. An answer in this
   setup chat proves neither. Stop after reporting the result.

Codex decides when a skill fits a request, so an ordinary sentence may not always start it. Naming the
`mangaloft-production` skill in the request does.

**Later.** `~/.mangaloft/bin/mangaloft-kit update` installs a newer release beside the old one. MangaLoft's own kit
updates on the artist's request; for anyone else's, the command shows what changed and waits for their yes again. New series use the new
version; a series already started keeps the version in its `mangaloft-kit.json`.
