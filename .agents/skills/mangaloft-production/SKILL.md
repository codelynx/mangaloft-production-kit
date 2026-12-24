---
name: mangaloft-production
description: Produce or continue editable MangaLoft manga from a story brief with a persistent production kit, visual references, reviewed storyboards, native assembly and artist checkpoints. Use for creative manga production and handoffs, not app implementation or UI-string localization.
---

# Manga production

This skill is part of the MangaLoft Production Kit. Follow the artist's brief and the kit folder's instructions.
Keep two places apart. The **kit root** is three folders above this file's folder: instructions, templates, assets and
scripts, only read. The **workspace** is the folder the artist opened or named: every story, image, record and document
goes there. A kit under `~/.mangaloft/kits/` is never the workspace. Only when the artist opened the kit's own folder
is it both; stories then go in its `Productions/`. Call scripts by full path (`<kit root>/…`) and pass full output
paths, quoted. If the series has a `mangaloft-kit.json`, it names the kit version to use: if this kit's `kit.json` has
another `id` or `version`, stop and ask the artist before continuing.
Read [the playbook](../../../docs/design/manga-production-playbook.md) for setup, records, checkpoints and a handoff prompt.
Once the connection is verified, report the build and tool contract only; share the [Mac quickstart](../../../docs/design/manga-production-playbook.md#start-on-your-mac) when the connection fails or the artist asks.
Read [the native assembly guide](../../../docs/design/agent-interface-manga-building-guide.md) before operating the app.
Discover live schemas; do not assume a tool/build, port, language feature or permission.

## Start or resume

Every project is a series; a one-shot is a series with one episode (playbook: Series and episodes). For an existing
series, read series.json, the series bible and episode summaries, then the episode's production.json, brief, current
checkpoint and latest review. `agentToolContractVersion` in production.json is the MangaLoft tool-contract version the kit was last tested against; compare it with `serverInfo.toolContractVersion` from `initialize` (or `_meta` in `tools/list`), and if the running app reports a higher number, re-read the tool schemas before relying on the kit's habits. Reconcile paths with actual
artifacts and live app identities. Do not blindly replay creation scripts. For one standalone page, follow Quick page below. For any other new series, first show the playbook's setup card as its OWN message and stop: G1
comes after the answers (create no document or frames until the artist has confirmed paper, colour mode, reading
direction, binding and output; ask for paper and art style without proposing either). A brief that names a value is
an answer to confirm, not one to assume; a brief that says pages are shown alone does not settle the binding: offer
right-to-left binding first for an RTL story. Then use scripts/init_project.py with the confirmed answers
and `--out` as a full path at the artist's authorized destination in the workspace. It seeds files only; no app access, generation or permissions.
For the next episode, add it with `init_project.py --series … --add-episode` (no setup card: series settings, style
and approved references carry forward; ask only what changes). New facts stay in the episode's canon candidates until
the artist approves them for the series bible. Ask only about unresolved choices affecting the next step. New stories need not inherit the demo's genre, cast, panel grid or page count.

## Quick page (one standalone page)

Use this instead of the production loop when the artist asks for something quick, or the brief is one standalone page
(a gag, a short scene). Say in the setup message that this is the quick page and that the full process is available.
Use the full loop for a story of two or more pages, a series episode, or whenever the artist asks for it. It has two
stops before the finished page (playbook: Quick page):

1. **Setup, one message.** Ask for paper and art style unless the brief names them (never propose either), propose the
   other settings in one line (dialogue 12 pt; the tools' own 32 pt default is too large for a page), and ask to
   create and open the document. Create nothing until the artist answers.
2. **One rough.** Show one loose rough of the whole page, with the numbered dialogue and one look line per character in
   the text. STOP until the artist approves it; no final art before that.
3. **Finish without another stop:** final panels, native frames, balloons and lettering, any translations, the
   self-review, then show the finished page and ask the artist to save it with ⌘S in MangaLoft, then close and reopen
   it. Never say the document is saved because your edits succeeded: only the artist's save keeps it.

Only the stops are fewer. Every rule under Visual and operational rules still applies: work only through the agent
interface, keep art, balloons and dialogue as separate editable objects, and re-render after each correction.

## Production loop

1. Draft beats/dialogue, bible notes and the design-sheet list (playbook: Design sheets), and name the panel where
   each payoff's setup is planned. Write one look line per recurring character (hair, face marks, outfit with colours,
   carried props, and size: relative, or in cm/m/km when it is far from human size or matters to the story) into the episode's canon candidates, filling what the
   brief leaves open; list new or changed lines verbatim in the G1 message, measurements included, and name the approved ones that carry
   forward. Once approved at G1 they move into the series bible. Present G1. Art style follows
   the playbook's try-out and decision and is settled after G1, before the storyboard: if it is still open, ask
   whether the artist wants to describe a look, share a reference or see options; suggest only when asked, and STOP
   after showing options or a sample until the artist answers. The storyboard waits until the artist explicitly
   approves a style sample. Looks come from assets/styles.json: speak in their
   names and "looks like" lines, never bare numbers.
2. Image Board (playbook: Design sheets): after the style sample is approved, draw the sheets the storyboard needs in
   that style (every recurring character, a size line-up when a size difference must read across panels, and the
   props and places the action depends on), show them together and STOP for explicit approval. If the approved
   sample changed a character's colours, update the affected look lines and list the changes in this message. Later
   episodes reuse approved sheets and stop here only for new or revised ones.
   Then storyboard the whole episode (ネーム): a text storyboard, one rough per page with every panel, placed under native frames
   and balloons, and one overview sheet (scripts/make_overview.py). Every rough prompt includes the approved look lines and sheets of the characters it shows, asking for loose pencil; before G2,
   check each character across every panel against its line and sheet, and sizes against the line-up, allowing the changes the panel plan calls for (a jacket
   taken off, a bag handed over), and fix a drifted rough before showing it. Retell the episode
   from the rendered pages alone (playbook: reader test). Revise until the flow works; present G2. No final
   panel art before the episode approval.
3. Design sheets the storyboard added: after G2, draw any sheet G2 showed is missing, in the approved style, and STOP
   for approval before G3; reopen the affected G2 pages if a design changes staging or readability. Panel attempts
   cite sheet revisions.
4. Finish one representative native page: unlettered art, cover placement, native lettering, render and correction.
   Present G3 before batching the remainder.
5. Finish the sequence, check adjacent pages, make the final overview sheet (make_overview.py --stage final), repeat
   the reader test and present G4. After G4 approval, add the episode summary to the series bible. The artist saves their document in place and reopens it; for a scratch document made with
   `create_document`, deliver the `save_document_copy` copy in AgentExports and ask the artist to reopen THAT copy. G4's reopen
   check stays pending until the artist reports it.
6. Translations, when the setup card lists other languages: their own checkpoint after G4 (playbook: Translations).
7. The artist exports, from the approved, reopened document; the agent never does. The G4 message states the publishing page count and any blank pages, and ends with the export
   steps (File ▸ Export Document…, needs MangaLoft Plus; Format, Color, then For Print at the printer's DPI for print or
   the agreed display settings for a screen; playbook: Sequence review).
   Verify the files the artist exported and record source revision, settings and checksums.

Before presenting G1, G2, G3, G4 or a translation, run the playbook's self-review for that stop, fix what it finds,
and give its one line in the gate message.

These are default gates for this workflow. Honor an artist's explicit choice to combine/waive a gate and record scope;
retain app security checks. Approval covers the presented revision; agent self-review is not human approval. Changed
approved dependencies need an impact decision before affected downstream work. Prepare concrete review material first.

## Visual and operational rules

- Preserve immutable attempts with exact prompts, reference revisions, review and explicit selection. Verify suspected
  defects against references/anatomy before editing: the pilot misread wrist armour as a mug and made it worse.
- Storyboard roughs are LOOSE: gesture lines, simple shapes for setting, no rendering, texture or lighting; one
  generation per page, no retries for polish. Redraw only when action, reading order or balloon space is unclear, or
  when the artist asks for a cleaner proof. A cheap rough keeps pacing changes cheap.
- Each line's delivery (recorded in the beats) picks its balloon family, and each balloon is sized around its rendered text with about one character of breathing room, then refit and rendered again; Japanese keeps a phrase in one column when it fits, otherwise breaks at a natural boundary, keeping each particle with the word it follows (playbook: Balloons, Vertical lettering).
- Ordinary dialogue stays at the project size AND line pitch (pass both on every lettering call; check the returned
  size): enlarge or reshape the balloon first, re-render and check tail, faces and reading order; if it still doesn't
  fit, ask the artist to shorten the line or approve an exception, recorded per setting (size or pitch) so a later
  project-wide change to the other setting still applies. A project-wide change keeps recorded exceptions; when its
  wording could cover one ("all dialogue"), ask about that exception before editing and name it in the next gate.
- A changed page that becomes the current review version updates its `revision` in production.json in the same step;
  gate records cite page ID and exact revision.
- Reading direction, binding and lettering orientation are separate settings. Mark the eye path on each rough, check the
  frame order before placing art, and follow the composition and vertical-lettering defaults (playbook: Reading
  direction and lettering). Effects are MangaLoft objects, never painted in (playbook: Tones and effects).
- Before the first write, compare the contract `initialize` reports with `agentToolContractVersion`, record the live
  values in `app` in production.json (version, build, tool contract, checkedAt), and state them in one line in the setup message. Each gate MESSAGE names the route AND that line ("through MangaLoft
  1.3.0 (46)'s agent interface, contract 8, checked with describe_page"). For an RTL story shown a page at a time,
  first offer right-to-left binding and apply it only with the artist's agreement; under `single` MangaLoft numbers
  panels left to right, so agree panels by position and record the mapping to frame numbers (playbook: Frame order).
- Every review message works in a terminal: name what is under review in the text, lead a visual stop with the
  combined image's full path, say what changed, and offer in one line to open the images in Preview. Put each full
  absolute path on its own line as bare text and any label on a separate line, without backticks or Markdown links.
  This keeps the path visible and copyable in a terminal (in Codex, Cmd-click opens a side pane that may not show
  the image; Preview does). Run `open <image paths>` only after the artist agrees; if it fails, give the paths and stop. Never
  drive Preview or any other app's windows (no computer use or screen control) to show a file.
- Check a design sheet as a whole image: every character, costume, prop and setting it shows, not only its subject,
  against the notes and approved sheets (an umbrella sheet drew the boy in the wrong clothes and the bench in the
  wrong material, and a side-by-side check of the umbrella alone missed both).
- Incidental text (signs, labels, small props) is blank or unreadable marks; only the wording the G2 storyboard lists
  reads, in the panels it names. Before G3 and G4, compare each panel with the sheet revisions it cites; fix or name
  any mismatch, and keep a named one open until the artist decides (playbook: panel loop).
- Perspective (パース) is fixed in the space, not the pose; this applies to final panels and location views that show
  perspective, not to storyboard roughs or character sheets. Before drawing a panel, imagine it as a 3D scene: the
  ground plan, where figures stand, the camera's height and direction; from those set the horizon (eye level) and
  the vanishing points (消失点), and give them to the generator, with a layout sketch if words are not enough. After
  drawing, check in this order: (1) it looks right: objects keep their approved shape, figures stand on one floor, and
  nothing reaches or crosses its own vanishing point; (2) the art's own long edges agree on a shared point, aiming for
  about 1% of the panel width (a target, not a cutoff); (3) it matches the plan: report the difference, but retry for
  it only when it breaks continuity or the shot. Report numbers, and unstable readings as unstable. On a clear failure
  of 1 or 2, retry once with a layout sketch, counted as one of the panel's attempts; never replace a better-looking
  attempt because another has a lower number.
  Reuse a location's horizon and points only when the camera setup repeats. A straight-down view has no horizon
  on the page: report "horizon: none". Redraw the art; never cover it with shapes. Name each panel's and sheet's camera view
  (真俯瞰の一点透視図, 俯瞰, アイレベル standing or seated, あおり; one-, two- or three-point). The location sheet records its
  view's horizon and vanishing points. Optional, for a room seen from more than one angle: suggest a floor plan plus a
  straight-down, one-point perspective cutaway (真俯瞰の一点透視図) to keep its positions and heights steady; the artist
  decides. Open spaces and one-off rooms need only where figures and landmarks stand (playbook: Perspective, design
  sheets).
- Generate near actual frame ratios. Place with cover and inspect the clipped result. Keep faces, gestures and key
  props safely inside; recompose/redraw rather than rescue a bad composition with fit/contain bands.
- Follow the project balloon style (default: speech ovals at 50% fullness; tails stop about a third of the way to the
  speaker's mouth). Inspect balloon bodies AND tails for speaker/order, occlusion, excessive length and tangles.
  Short pointers need not touch a mouth. Re-render every correction. A fitted text result is not visual QA.
- Check identity, costume, location axis, prop state/ownership and page-turn beats across pages. A fixed location
  reference matters; prompts alone did not preserve every background detail in the pilot.
- Do not edit document packages or grant agent permission in code. After a timeout, inspect whether the operation
  committed before retrying. Stop/revocation is not a transient failure to work around.
- Work in MangaLoft only through its agent interface (the mangaloft MCP tools). Never click, type into, launch, open files in or switch MangaLoft or its windows yourself — no computer use, screen control, AppleScript, `open` or keystrokes — even to fix a setting. The one exception is `scripts/open_mangaloft.py`, which uses the copy that is running and reports it if a second one starts anyway: with no option it starts MangaLoft when none is running and the artist asked or agreed; `--new` opens the episode's new, EMPTY document, below; `--check` says which copy is running. When it refuses, tell the artist what it says and wait; never call `open` yourself instead. If the interface is unreachable, or the document you need isn't open, stop app work: name the blocked action and tell the artist what to check (the intended build running, only one copy open: `open_mangaloft.py --check`, Settings ▸ AI Agents on, the document open in that window with File ▸ AI Agent Access set to Can Read and Edit (`list_documents` hides a document below Can Read), the session restarted if your client loads tools at start). Resume app work only after confirming the intended build, document and write access; a different instance can answer too. After MangaLoft restarts, the artist normally only turns **Allow AI agents to connect** on again; the address stays the same. Ask for **Copy Connection Settings** only if MangaLoft still doesn't answer. If a write was interrupted, check whether it landed before trying again.
- Keep ONE working document per episode: `<series-title>-ep001.mangaloft` (ep002, …) in the episode folder. Set it up
  in this order, before any page work:
  1. **Ask.** After the setup card is answered, ask the artist once: "May I create and open `<path>` in MangaLoft?"
  2. **Create and open.** On yes, run
     `python3 "<kit>/.agents/skills/mangaloft-production/scripts/open_mangaloft.py" --new "<path>"`. It creates the
     empty folder and opens it in the copy that is running, or starts `/Applications/MangaLoft.app` when none is
     (`--app` for a copy the artist names); with two copies running it creates nothing. MangaLoft fills an empty
     `.mangaloft` folder as a new document in place. An existing folder, a path inside another document, or a retry
     after a partial attempt is never opened: ask the artist. If it fails (a sandbox may block it) or the artist
     prefers, give the path and ask them to open it with File ▸ Open, or to create the document with File ▸ New and
     save it there. Never open anything else: no non-empty package, no other document.
  3. **Match.** Find the document in `list_documents` by title AND path, confirm write access, and record the path in
     `nativeDocuments`.
  4. **Settings, before the page count.** MangaLoft refuses settings once the page list has changed. Set the confirmed
     binding, paper preset (B4 Commercial or B5 Doujinshi; a custom paper is the artist's to set in MangaLoft, read
     back before layout), colour mode and languages with `set_document_settings`; read them back with
     `describe_document`.
  5. **Page count.** A new document starts with six blank pages. Bring the publishing pages to the episode's confirmed
     count with `add_page`, or remove from the end with `edit_pages` trashSpread, a whole spread per call because each
     call can need the artist's approval. For one page: 6, then 4–5, then 2–3; with single binding, which has no
     spreads, neighbouring pairs: 5–6, then 3–4, then 2 (one page per call if a pair is refused). Read the count back
     before assigning page IDs or laying out frames.
- `create_document` is for scratch work only: it lives in a temporary folder under a suffixed name. Saving in place is
  the artist's (⌘S); the agent cannot save or close documents, opens only the episode's new empty package as above, and
  never moves the work into another document. `save_document_copy` (when the live schema lists it) writes a copy to the
  app container's `Documents/AgentExports`, recorded and never edited: a checkpoint, or the DELIVERY of a scratch
  document.
  Closed-page writes may have no undo history. Preserve approved baselines.

Use the available image-generation skill/tool for raster work. If unavailable, preserve plans and report the gap,
rather than flattening the intended native page. Use a PDF skill for PDFs. Keep dialogue editable. Editions share art
and story IDs but may need independent balloons; only use supported language capabilities. Japanese RTL vertical
lettering has eval evidence; other directions, single binding and collaboration need their own. No app code changes,
merge, publishing or credential exposure are implied.
