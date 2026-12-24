# Repeatable manga production with agents

Use this playbook to start, continue or hand off an editable MangaLoft story. It turns the three-page production
pilot into a reusable working format. The artist supplies direction and approves creative checkpoints; the agent
keeps the records, generates/reviews attempts, assembles native pages and verifies delivery.

The companion [mangaloft-production skill](../../.agents/skills/mangaloft-production/SKILL.md) is the agent entry point.
The [native building guide](agent-interface-manga-building-guide.md) covers live MCP operations and saving.

## Start on your Mac

Use MangaLoft and Codex on the same Mac: the Codex desktop app (tested) or Codex CLI.

**Connect MangaLoft to Codex**

1. Open MangaLoft. Choose **MangaLoft ▸ Settings ▸ AI Agents**, turn on **Allow AI agents to connect**, then choose
   **Copy Connection Settings**. On first use, read the access notice before allowing connections.
2. If `mangaloft` is already configured in Codex, reuse it. Codex desktop and CLI share MCP settings on the same Mac.
   - **Codex desktop:** open **Plugins ▸ MCPs ▸ Add**. Name it `mangaloft`, choose **Streamable HTTP**, paste the URL
     from MangaLoft, then save and restart. An entry added for the CLI already shows there.
   - **Codex CLI:** add the following to your Codex `config.toml`, then start a new Codex session. Use the exact URL
     from **Copy Connection Settings** if it differs from this example.

     ```toml
     [mcp_servers.mangaloft]
     enabled = true
     url = "http://127.0.0.1:47615/mcp"
     ```

   [Codex MCP setup](https://learn.chatgpt.com/docs/extend/mcp)

**Start or resume an episode**

Open your manga's folder as your local Codex project, once the kit is
[set up for your Mac account](../../START%20HERE.md#open-your-manga-folders-directly); or open this kit's own folder and
keep your stories in `Productions/`. From Terminal: `codex app <folder>` opens it in the desktop app; `cd <folder>` then `codex` starts the
CLI.

For a new episode, paste a prompt like this:

> Use the mangaloft-production skill. I want a four-page Japanese manga about a retired lighthouse keeper who
> takes in a seagull. Read right to left with vertical dialogue. Leave the art style open. Ask me for the setup
> choices, then show me the story direction and stop for my G1 approval.

After you confirm the setup choices, Codex asks to create and open the episode's document (an empty
`<series-title>-ep001.mangaloft` in the episode folder, which MangaLoft fills as a new document). Say yes, or create it
yourself with **File ▸ New** and save it under the name and folder Codex gives. Leave it open. Codex should report the connected build and tool contract, and confirm the document's name, location and edit
access before changing pages. At each checkpoint, open the review image from the path Codex gives you and reply with
approval or a concrete page or panel change.

To resume, open the same working document and tell Codex where the production folder is and which checkpoint to
continue from. For example:

> Use the mangaloft-production skill to resume my episode. The working document is open in MangaLoft. Read the
> production records, show me the current storyboard, and stop at G2 for my decision.

If Codex can't find the document, check that **Allow AI agents to connect** is still on and that **File ▸ AI Agent
Access ▸ Can Read and Edit** is selected for that document. MangaLoft turns the AI Agents switch off each time it
launches. To keep another open document out of the connection, choose **File ▸ AI Agent Access ▸ No Access** for it.

## The kit and the workspace

Two places, never mixed:

| Place | Holds | The agent |
| --- | --- | --- |
| Kit root (`<kit>` below) | These instructions, templates, assets and scripts | Reads it, runs its scripts by full path, writes nothing |
| Workspace (`<workspace>` below) | The artist's stories, references, images, records and MangaLoft documents | Writes only here |

`<kit>` is the folder holding this kit's `kit.json`; `<workspace>` is the folder the artist opened or named. Replace
both with full paths and keep the quotes: names can contain spaces or Japanese. A kit installed under
`~/.mangaloft/kits/` is read only and is never the workspace. When the artist opened the kit's own folder, `<workspace>`
is its `Productions/` folder.

A series made with an installed kit has a `mangaloft-kit.json` beside its `series.json`: the kit, version and digest it
was started with. Every episode and quick page in the series keeps that version, whatever is installed later. Change it
only when the artist agrees to move the series.

## Start a project

For one standalone page, use the shorter [quick page](#quick-page).

Give the agent a brief: story purpose, length, direction, language, style, existing references, output format and
working destination. Unknown story details may remain proposals until the next checkpoint. Do not infer RTL from
Japanese or invent a different genre because the demonstration used fantasy comedy.

**Connect before the first app write.** The agent works in MangaLoft only through its agent interface; the only
thing it starts or opens itself goes through `scripts/open_mangaloft.py`, which uses the copy that is running and
reports it if a second one starts anyway. A lasting project lives in the episode's `<series-title>-ep001.mangaloft` in its folder
([Series and episodes](#series-and-episodes)). With the artist's yes, the agent makes that EMPTY folder and opens it
with `open_mangaloft.py --new <path>`: in the copy that is running, or in `/Applications/MangaLoft.app` when none is.
With two copies running it opens nothing, and the artist quits one. MangaLoft fills the folder as a new document in
place (1.2 and later). This is the only
thing the agent opens in MangaLoft: never a non-empty package or another document. If it fails, the artist opens
the path with File ▸ Open, or creates the document with File ▸ New and saves it there.
`create_document` is for scratch work only (a temporary folder, a suffixed name). Preflight, before any write: compare the tool contract `initialize` reports
with the kit's `agentToolContractVersion` (the compatibility baseline), then record the live values in `app` in
production.json (version, build, tool contract, and `checkedAt`, the time of the check). Then identify the intended document with
`list_documents`, by title AND path, and confirm its write access before editing pages. The setup card states the
build and contract when connected ("MangaLoft <version> (<build>), tool contract <n>"); the document comes after the
card: once the artist has created and opened it, and before the first page write, one message reports it ("document
<title>, <path>, editable"). Every gate message repeats the build and contract with its route. Repeat the preflight
after any reconnection, and inspect the page before retrying a write that may have been interrupted. When the
interface is unreachable or the document isn't open, stop app work, name the blocked action, tell the artist what to
check (build, only one copy running, Settings ▸ AI Agents, the open document and its File ▸ AI Agent Access, a session
restart) and wait. The operator
of an eval also records which commit was launched: two builds can report the same contract.

### Setup card (a new project only)

A [quick page](#quick-page) asks for its setup in one shorter message instead.

Before creating a document or laying out frames, show the artist ONE setup card. Fill each line from the brief first,
then the artist's saved defaults, then your own suggestion, and give one concrete value per line, except paper and art
style, which the artist answers:

| Line | Show | Settle |
| --- | --- | --- |
| Paper | "Choose B5 Doujinshi (3 rows), B4 Commercial Manga (4 rows), or custom." Recommend none; the row targets are there to help the artist choose. Custom trim and bleed are set by the artist in MangaLoft; verify them before layout. | Before opening or laying out pages |
| Colour mode | Grayscale (or the brief's choice) | Before opening or laying out pages |
| Reading direction | RTL or LTR: the eye path through panels and balloons. A single page has one too | Before opening or laying out pages |
| Binding | Right-to-left, left-to-right or single: how pages pair into spreads, separate from direction ([reading direction](#reading-direction-and-lettering)). For an RTL story shown a page at a time, offer right-to-left first | Before opening or laying out pages |
| Lettering orientation | Vertical or horizontal, separate from direction | Before the first lettered page |
| Rows per page | The paper's target: B5 3, B4 4. A pacing target, broken for a reveal, splash or quiet beat | Per page, on the storyboard |
| Dialogue | 12 pt, natural line spacing (line pitch 1.0); both can change later ([lettering](agent-interface-manga-building-guide.md#6-letter-with-native-objects-and-review-at-page-size)) | Any time |
| Intended output | Screen, grayscale print or Monochrome 2-tone (separate from colour mode). A 2-tone target means the first style proof is 2-tone | Before opening or laying out pages |
| Print spec | Only when there is one: trim, bleed, safe area; confirm the publisher's measurements before the storyboard depends on them | Before the storyboard |
| Pages, languages | From the brief; list only the languages the brief or artist names. Give each its lettering orientation. State the confirmed reading direction and binding outright (for example "right-to-left, right binding"), even when pages are shown one at a time, and say that a translation keeps the original's page sequence and panel order without mirroring and that balloons shaped for one orientation may be reshaped or given a separate balloon per language | Any time |
| Art style | No proposed value. Ask: "Describe the look you want, name a manga or comic whose look you like, share a reference image, ask me for a few options, or leave it open for now." Suggest only when asked ([art style](#art-style-try-out-and-decision)) | After G1, before the storyboard |

The artist may answer "<paper>, <style or open>, OK to the rest" in one turn; never suggest a reply that picks a paper
or a style. A bare "OK" confirms the proposed values and leaves paper and art style unanswered: ask for those two alone,
without repeating the card. "Open" is a valid style answer; an unanswered style is not. Create nothing until paper, colour mode, reading direction, binding
and intended output are all confirmed; a value the brief names is confirmed, not assumed. The card is its own message
and a stop: G1 follows the answers. If the brief asks for something its sizes make impossible (a mouse lifting a
cookie bigger than himself), say so in one sentence; G1 proposes the staging. Story sketching may continue meanwhile. After the
document exists, read back its paper, colour mode and binding and compare them with the card.

Never show the card when resuming ("Continue page 3") or when working on a page already open: use the project's
recorded settings.

Seed the series with the confirmed card. Every project is a series; a one-shot is a series
with one episode:

```sh
python3 "<kit>/.agents/skills/mangaloft-production/scripts/init_project.py" \
  --out "<workspace>/my-story" --title "My Story" --pages 3 \
  --direction RTL --binding rightToLeft --language ja --paper "B5 Doujinshi" --color-mode grayscale \
  --lettering vertical --output monochrome-2-tone --style-route open
```

Rows default from the paper (custom paper needs `--rows`); dialogue defaults to 12 pt (`--dialogue-pt`) and line
pitch 1.0 (`--dialogue-pitch`, 0.5–3).
Add `--also-language` once per further dialogue language and `--print-spec` for a print spec's trim, bleed and safe
area. Every card line is recorded in `series.json` `settings` (the series defaults) and in the episode's
`production.json` `settings` (what the episode actually used), with the date it was confirmed. This creates records
only and refuses an existing destination. It does not generate images, launch MangaLoft, call MCP, create a document
or approve a gate. Edit the brief and fill the bible/beat records before presenting G1. To continue an existing
project, read its records instead of running the initializer over it; to start the next episode, see
[Series and episodes](#series-and-episodes).

## Quick page

For one standalone page: a gag, a short scene, a style test. The full checkpoints protect long stories from expensive
rework; on a single page they cost more than redrawing it. The quick page keeps the two decisions that matter, setup
and the rough, and drops the separate stops for story, style sample, design sheets and representative page.

**When.** The artist asks for something quick, or the brief is one standalone page. Use the full process for two or more
story pages, a series episode, a publisher's print spec, or when the artist asks for it. Unsure: ask in the setup message.

**1. Setup, in one message.** Say this is the quick page and that the full process is available. Ask for what the brief
leaves open:
- Paper and art style, without proposing either. Style must be answered here, because there is no later style stop; if
  the artist asks for ideas, offer a few from `assets/styles.json` by name and "looks like" line.
- One line of proposed settings to correct or accept: colour mode, reading direction and binding, lettering
  orientation, output, dialogue size (12 pt; the tools' own 32 pt default is too large for a page), language and any
  translations.
- "May I create and open `<path>` in MangaLoft?"

After the answers, run `init_project.py` with `--pages 1` and `--out "<workspace>/<title>"` (the page gets its own
folder and kit record, never a place in the kit), add `"workflow": "quick-page"` to `settings` in the episode's
`production.json`, and open and check the document as in [Series and episodes](#series-and-episodes), step by step. Set
the original language and every translation with `set_document_settings` BEFORE any page work:
the agent can set the original language only while the document is blank. After that the artist sets it in
**File ▸ Document Settings ▸ Languages**.

**2. One rough, then stop.** Draw one loose rough of the whole page ([the storyboard](#the-storyboard-ネーム-see-the-whole-episode-before-final-art),
step 2), with room for each balloon. No native frames are needed yet. The message gives:
- the rough's full path;
- the dialogue, numbered in reading order with its speaker, and any sound effects;
- one look line per character;
- the story in one sentence: the setup, and the payoff in the last panel.

Self-review first: the joke or scene reads from the picture and dialogue alone, reading order is clear, and hands and
props make sense. The artist's approval covers the story, looks and layout. Changes go into a new rough.

**3. Finish.** Without another stop:
- Draw each panel's final art from the approved rough, at its frame's ratio, with no lettering or balloons in it. Check
  that characters and props match from panel to panel.
- Build native frames, art, balloons, tails and lettering. Use one dialogue font on the page unless a line's delivery
  calls for another. A sound effect is native text when that can carry the look; a picture otherwise, one per language.
- Translate only the languages the artist listed, following [Translations](#translations) without its separate stop.
  Look at a render of every language: a line pitch or balloon that suits one language can look loose or cramped in another.
- Run the Lettering self-review, and Localization when there are translations. Fix, render again and check.

**4. Show the finished page.** Give the page's full path, one self-review line, anything still open, and the export
steps ([Sequence review](#sequence-review-and-delivery)). Ask the artist to save (⌘S) and reopen the document. With
translations, say how to see one language at a time: the eye button at the top right of the page editor, then the globe
menu. With **All languages** chosen, the translations are drawn on top of each other. A fix the artist asks for goes
straight to that fix.

**Records.** Keep prompts, the approved rough and the selected attempts as usual. In `production.json`, the rough's
approval is one decision that approves G1 and G2; Image Board, sheets and G3 are `waived` by the
artist's setup answer, once the setup message has said this is the quick page; G4 is the artist's approval of the finished page. Record an approval only when the artist gives it.

**The same page in another style.** Add a page and reuse the approved rough and dialogue. Ask only for the style if the
artist hasn't named it, then finish; no new rough unless the layout changes.

**When it grows.** If the artist wants more story, move to the full process in the same folder. The page keeps its
approvals; write its look lines into the series bible with the artist, and draw design sheets for recurring characters
before the next storyboard.

## Kit layout

The series owns what every episode shares; an episode owns its own work.

```text
my-story/                            the series
  series.json                        series defaults, style decision, approved references, episode list
  mangaloft-kit.json                 the installed kit and version this series uses (absent when made in the kit folder)
  bible/                             shared by every episode; canon only after the artist approves it
    continuity.md                    world rules, cast, location and prop baseline
    episodes.md                      a few lines per finished episode
    characters/<character-id>/       design sheet attempts and expressions
    locations/<location-id>/         background reference, plan, camera axis, light
    props/<prop-id>/                  scale, appearance and state changes
  references/                        indexed reference assets and provenance
    style/attempts/<id>/              style try-outs: exact prompt (kept local), sample, review
  episodes/ep001/                    one episode (three digits, as page IDs)
    brief.md
    production.json                  the episode's state and explicit selections
    <series-title>-ep001.mangaloft   the episode's working document, created and saved here by the artist
    story/beats.md                   scenes, page turns and dialogue
    story/canon-candidates.md        new facts awaiting the artist's approval as canon
    pages/<page-id>/
      plan.md                        stable panel IDs, order, action and safe areas
      storyboards/<revision>/        text storyboard, rough prompt and image, native page render, review
      panels/<panel-id>/attempts/<id>/ prompt, references, original, transport, review
      assembly/                      native IDs/handles and placement records
      renders/                       art-only and lettered proofs by revision/edition
    reviews/                         checkpoint material, overview sheets and issue rechecks
    sequence/                        combined document assembly and verification
    exports/                         final outputs and delivery manifest
  episodes/ep002/                    the next episode, same shape
```

In an episode's `production.json`, reference and `bible/` paths are relative to the series root; every other path is
relative to the episode folder. `make_overview.py --kit` takes the episode folder, not the kit root.

Create nothing in the kit root. The initializer creates the base records and page plans. Create deeper folders when needed. A character sheet and
location plan can serve many pages; don't duplicate them per panel. Index external references with stable IDs,
revision, path, source and rights/usage information when relevant. Bundle assets for another-machine handoff rather
than leaving links into an ignored local folder. Never bundle credentials or raw authenticated request headers.

## Series and episodes

A series is the unit; an episode is one pass through G1–G4. What the episodes share lives at the series level and is
written there only with the artist's approval; what one episode makes stays in its folder.

**Series defaults, episode records.** A new episode inherits the series settings, the approved style and the approved
reference revisions. Its own `production.json` records the settings it actually used and its own page count; a change
for one episode is recorded there and becomes a series default only if the artist says so.

**Canon only on approval.** A new character, place, object, world rule or relationship stays in the episode's
`story/canon-candidates.md` until the artist approves it as canon; then it moves into the series bible (and gets a
design sheet when the art needs one). A suggestion in one episode never becomes canon by accident.

**The working document.** One MangaLoft document per episode, named `<series-title>-ep001.mangaloft` (ep002, …) in the episode folder; a title's `/` or
`:` becomes `-` in the file name, and the series keeps the title as written.
The agent asks once to create and open it (above: Connect before the first app write). `open` runs only if the
agent's own `mkdir` (no `-p`) just created the folder; an existing folder or a retry is never opened. In order, before
any page work:
1. Match the document in `list_documents` by title AND path and confirm write access (the first MCP write follows).
2. `set_document_settings`: the confirmed binding, paper preset, colour mode and languages; read them back with
   `describe_document`. Only B4 Commercial and B5 Doujinshi are presets: for custom paper the artist sets the confirmed
   dimensions in MangaLoft, and the agent reads them back before layout.
3. Only after the settings, change the page count: MangaLoft refuses settings once the page list has changed. A new
   document starts with six blank publishing pages. Bring them to the episode's confirmed count with `add_page`, or
   with `edit_pages` trashSpread from the end, a whole spread per call, because each call can need the artist's
   approval. For one page: 6, then 4–5, then 2–3. Single binding has no spreads; MangaLoft takes neighbouring pairs
   there: 5–6, then 3–4, then 2 (one page per call if a pair is refused). Read the count back before assigning page IDs
   or laying out frames.

If the artist creates it instead, give that exact name and folder. Record the path in `nativeDocuments`, and match it in `list_documents` by title AND path.

**Episode summary.** After G4 approval, add a few lines to `bible/episodes.md` from what the approved pages SHOW (not
from the plans): what happened, what changed, who learned what. A later episode reads the bible and the summaries, not
old storyboards.

**The next episode.** With the kit version the series is pinned to:

```sh
python3 "<kit>/.agents/skills/mangaloft-production/scripts/init_project.py" \
  --series "<workspace>/my-story" --add-episode --pages 4 --episode-title "Storm Night"
```

It adds the next episode (`ep002`, …) with the series settings and approved references, and changes no earlier episode. Then:
- no setup card: confirm only what changes for this episode;
- the style carries forward;
- G1 lists the sheets reused (by revision) and only the NEW subjects that need sheets; the sheet stop covers new or
  changed sheets only;
- G2, G3 and G4 as for any episode;
- the sheet check and continuity also compare with earlier episodes: costume, props, places, injuries, season.

**Panel references.** "2-3" is page 2, panel 3, in reading order; across episodes, "ep001 2-3". These are the
artist-facing positions. A relayout updates the positions and records the mapping ("old 2-3 is now 2-4"). An approval
follows a panel whose content stayed the same; a split, merge or content change sends the affected material back to
review.

**Changes across episodes.** Changing an approved sheet or a canon fact lists every affected panel in this episode
and in any episode still in progress; the artist chooses what to revise. Finished episodes stay as they are unless
the artist asks.

**Reader test.** Checklists can all pass while the story does not read: in the series kit's proof the reader could
not tell who led or why the dragon was there, because the cause and effect lived in the notes, not on the page.
- At G1, name the panel where each payoff's setup is PLANNED.
- At G2 and G4, retell the episode from the rendered pages alone, beside the pages: what they establish, the panels
  that show why one event leads to the next, and what had to be inferred. A gap between the retelling and the intent
  is a finding.
- For a later episode, earlier summaries contribute only what a returning reader could know from the published pages.

**Self-review before each gate.** Before presenting a stop, run its list, fix what it finds, and record the result in
that gate's review (`reviews/Gn.md`: checks, found, fixed, still open, for the reviewed revision, even when nothing
was found). Put one line in the gate message naming what was
checked and what is left for the artist to inspect ("Checked reading order and continuity against G2; Mio's bag
changes shoulders in 2-3."). Self-review is not approval. Aim for five points per list: group related checks, and keep
any check that can catch a defect on its own.

Story (G1):
1. The setting makes the situation make sense: who, where, and why this place allows it.
2. Every payoff has a planned setup panel; cause and effect will show on the page, not only in the notes.
3. The ending answers the question page 1 raises; each lead's want and change can be seen.
4. Every recurring character has a look line; new or changed ones are listed verbatim. Each measured prop can do what
   the story asks of it (held, carried, worn, fits through) at those sizes; if it can't, propose a way to stage the
   action at the stated size (roll or drag the cookie) or a size change if the action must stay.
5. Every line of dialogue has its delivery and speaker, and each character's voice holds.

Storyboard (G2; again at G3):
1. Reader test: retell the episode from the pages alone.
2. Each panel has one clear subject; poses and how hands hold props are physically believable and show the handling
   agreed at G1.
3. Reading order runs through panels and balloons; a reveal lands on a page turn; a much larger figure sharing the
   space has a ground or spatial anchor ([scale staging](#scale-staging)).
4. Each character matches their look line and sheet, allowing changes the panel plan calls for. Sizes: in the record,
   one line per panel where measured subjects can be compared, drawn against expected
   (`2-3 · cookie/Pip ≈0.8× drawn, 1.3× expected · redraw`); where perspective or cropping prevents a comparison, name
   the visible scale cue or the nearby panel that sets it, and revise the rough if the scale matters and the reader
   has no cue. The gate message summarizes the findings.
5. Balloons have room without covering faces or the key action.

At G3, compare the finished page with its approved G2 rough on these points; if it carries a page-turn beat, check it
beside the neighbouring rough.

Lettering (G3, G4):
1. The balloon family matches each line's delivery: the record lists each line with its delivery and the treatment
   used (whisper → small oval; thought → cloud; shout → shout or burst; sleepy or low → plain oval, recorded as a
   match).
2. Breaks follow the orientation's rules: vertical, as in Vertical lettering; horizontal, no word broken mid-word.
3. Each balloon fits its text with about one character of breathing room, inspected on every side in the render
   (extra clearance around spikes); type size and spacing stay as approved.
4. Tails point to the speaker; balloons read in order within the panel.
5. The rendered text matches the approved script: nothing missing, nothing changed.

Localization (each translation):
1. Meaning, tone and each character's voice hold.
2. Names and honorifics follow one glossary across pages.
3. Text fits at the approved type size: reshape the balloon rather than shrink the text.
4. Sound effects get one treatment (kept, translated or subtitled).
5. The language switch is clean: every text layer is tagged and no source text is left.

**A finished flat kit** (made before this layout) can be adopted as `ep001` of a new series:

```sh
python3 "<kit>/.agents/skills/mangaloft-production/scripts/init_project.py" \
  --adopt "<workspace>/old-kit" --out "<workspace>/my-story"
```

The kit is copied intact into `episodes/ep001` (the original is unchanged), so every path inside it still resolves; its
`bible/` and `references/` stay inside `ep001`. `series.json` lists only the reference revisions an artist decision
approved (a later needs-revision withdraws one), from the series root, and keeps the approved style decision. MangaLoft
documents are not copied: a relative document path is rewritten to the package's existing location in the original
kit. Write the episode summary and the canon into the series `bible/` with the artist before starting ep002.

## The records that carry the workflow

`production.json` is the authority for current state, including `agentToolContractVersion` (the MangaLoft tool-contract version the kit was tested against; a higher number reported by the running app means the tool list has had a breaking change). Prose gives creative detail; it does not maintain a second
approval list. The initial JSON template is deliberately small; add fields when actual production needs them.
When a changed page becomes the current review version (art, frames or lettering), update that page's `revision` in
the same step. A gate record cites each page ID with the exact revision shown, never a description such as "pitch
correction". An approved gate keeps the revisions it approved; a later change appears in the page record and the next
gate.

| Record | Required meaning |
|---|---|
| Page/panel ID | Permanent identity; reading order is separate. Moving PG-003 to first place does not rename it. |
| Revision | Exact brief, script, reference, storyboard or assembled proof being reviewed. |
| Dependency | Reference/script revision used by an artifact; change triggers an impact review. |
| Selection | Specific attempt path and review, never "newest image". |
| Gate decision | Human reviewer, quoted/linked response, date, scope, exact revisions, approved/revise/waived. |
| Issue | Observed defect, artifact/revision, repair attempt and rechecked result; blocking or advisory. |
| Delivery | Native source revision, edition, page order, export settings, paths and checksums. |

Gate states are draft, ready-for-review, approved and needs-revision; an explicit artist waiver is recorded as waived.
Each gate points to a decision ID in the append-only `decisions` list. A decision example:

```json
{
  "id": "DEC-003",
  "gate": "G2",
  "decision": "approved",
  "reviewer": "artist",
  "evidence": "Exact response and the review message it answered",
  "date": "YYYY-MM-DD",
  "artifacts": {"overview": "overview-v003", "PG-001": "storyboard-v002", "PG-002": "storyboard-v001"},
  "scope": "Episode flow, layouts and rough dialogue; final art begins page by page"
}
```

Only record approval when the response refers to the presented material. A short "good, go on" can approve the
checkpoint just presented; it does not approve unseen future images. If an approved design changes, identify affected
artifacts and record whether they need revision, remain usable or return to a human gate. Do not erase history.

## The storyboard (ネーム): see the whole episode before final art

The storyboard (Japanese ネーム) is how the artist sees an 8- or 16-page episode's flow and keeps its pace. It is not
draft art for single panels. Make it before any final panel art, for every page of the episode:

1. **Text storyboard** per page in `pages/<page-id>/storyboards/<revision>/`: row layout, panel IDs, camera, action,
   rough dialogue, balloon kind, the intended eye path through panels and balloons, what the page turn reveals, and
   the readable-text list (below).
2. **One rough per page**: a LOOSE line sketch of the WHOLE page, every panel drawn together, at the paper's
   proportions: gesture lines and simple shapes for the setting, no rendering, texture or lighting, with just enough
   detail to see what the reader notices first. The prompt includes the approved look line of every character on the page
   (continuity bible), so an outfit the brief leaves open is not reinvented per page; the panel plan says where the
   look changes on purpose (a jacket off, a bag handed over). One generation per page; don't
   retry for polish. Redraw only when the
   action, reading order or balloon space is unclear, a character drifts from their look line (outfit, hair, props, scale) beyond what the panel plan calls for,
   or when the artist asks for a cleaner proof. A cheap rough is
   what keeps pacing changes cheap. When the
   artist asks for speed, boxes and stick figures will do if the action, reading order and balloon space stay clear.
3. **Native page**: place the rough as provisional art and lay native frames, balloons and the rough dialogue over it
   at the card's dialogue size and line pitch, so balloon space and reading order are real and stay editable. When text
   doesn't fit, change the balloon, not the size or pitch (see the native guide, lettering). Render each page as
   `render.png` in its revision folder. Roughs follow the approved style sample and sheets but stay loose pencil;
   review them as roughs, never as 2-tone: on a
   Monochrome 2-tone project the style proof tests the 2-tone look, and finished pages are checked in 2-tone from G3
   onward. A 1-bit storyboard reads as finished art, and finished-looking pages stop the artist changing the pace.
4. **Overview sheet**: every page render on one image, in the document's reading order and spread pairing, including
   an unpaired first or last page. The script takes the expected pages from `production.json` (in `order`) and needs
   exactly one storyboard revision for each; it reads that revision's `render.png` from the page's own folder and
   labels the page with its ID and revision:

   ```sh
   python3 "<kit>/.agents/skills/mangaloft-production/scripts/make_overview.py" \
     --kit "<workspace>/my-story/episodes/ep001" --stage storyboard \
     --direction RTL --first-single --title "Episode 1, storyboard v3" \
     --out "<workspace>/my-story/episodes/ep001/reviews/overview-v003.png" \
     PG-001=v002 PG-002=v001 ...
   ```

   It refuses a missing, extra, duplicate or unreadable page and never overwrites a sheet. At G4, `--stage final`
   builds the finished-sequence sheet from each page's `renders/<revision>/lettered.png` under a new file name, so
   the G2 sheet stays as evidence. Present the sheet for
   pacing and the page renders for close inspection.

Revise inside G2 until the flow works: renumber, merge, cut, move a beat across a page turn, redraw one page. Each
change makes a new rough revision and a new sheet; keep the old ones. The artist may approve pages inside G2 ("page 2
approved" lets that rough stand while page 6 changes). When a beat moves across a page turn, name the affected pages
and carry forward approvals only for pages that did not change. **Final art starts only after the episode
approval**, recorded against the exact overview and page revisions shown. Each panel's final art then follows its
approved rough, page by page; G4 ends with a final overview sheet of the finished pages.

One new page whose composition is still open gets one whole-page rough before final art. A page with an approved
layout, or a request to letter it or fix a tail, goes straight to the requested work.

## Reading direction and lettering

Three settings, each answered and recorded on its own; one never implies another:
- **Reading direction** (RTL or LTR): the eye path through panels and balloons. Every page has one, a single page
  included.
- **Binding** (right-to-left, left-to-right or single): how pages pair into spreads.
- **Lettering orientation** (vertical or horizontal), per language. Translating vertical Japanese into horizontal English
  does not reverse the page.

**Frame order.** `set_page_frames` orders frames RTL only when the binding is right-to-left; `single` gets LTR order.
Under `single`, left-to-right numbering is expected, and MangaLoft has no control to reorder frames. For an RTL story
shown one page at a time, offer right-to-left binding (it numbers from the right; once a document has frames only the
artist can change it, in File ▸ Document Settings) and apply it only with the artist's agreement. If the artist keeps
`single`, keep their RTL eye path separate from MangaLoft's numbers: agree panels by POSITION and record a mapping
("middle row, right panel → frame 3"), verified with `describe_page` (bounds and layer binding) before placing art or
lettering. Stop when a planned panel can't be matched to an actual frame. Record the intended reading direction
separately from the actual binding.

**Eye path.** Mark the intended path through panels and balloons on each storyboard rough. RTL: the reader generally
enters a row at the upper right and moves left; LTR the reverse. On a spread, mark which page comes first and where the
eye crosses the gutter. Check the sequence on the rendered page or spread at reading size.

**Composition defaults.** The entry side is right in RTL, left in LTR.
- Compose each panel so the eye enters where the previous one ended.
- The first speaker stands on the entry side and the second on the other; each balloon stays on its speaker's side.
- The first balloon sits nearest the upper corner on the entry side; each next one sits further from it or lower.
- A shout's open space is on the side the eye reaches first, beside the head and inside the border, with room for the
  whole burst outline.
- Art that breaks a default (existing art with the first speaker on the far side) is not automatically wrong. First
  check whether balloon positions and tails still make the order clear. Move, redraw or mirror only if they don't;
  mirroring is a new revision the artist reviews, never a silent flip.

**Balloons.** Defaults from the starter kit, recorded as the project's balloon style (`settings.balloonStyle`) so the
artist can change them once instead of fixing each balloon:
- A speech oval starts about as tall as it is wide for its lettering, then takes 50% fullness (`update_element`,
  `shape: {"contour": 0.5}`; check the key in the live schema).
- A tail only shows who speaks: aim it from the balloon edge toward the speaker's mouth and stop after about a third of
  the gap, its tip clear of face and hair. When the speaker is obvious, shorter is fine.
- A shout sits beside the speaker's head, never over the face or hair; its spikes don't cut into the character. Give it
  a short tail, or none when the speaker is obvious, and a body big enough that the lettering sits well inside the
  spikes.
- The family follows the line's delivery, recorded per line in the beats and approved at G2: spoken → oval; called
  out or shouted → shout (叫び), or burst for a sudden cry; worried or shaken → anxious (不安); thought → cloud;
  whispered → a small oval, at the approved type size and pitch; sleepy or low → a plain oval. A plain oval for a
  shouted line is a defect unless the artist chose it.
- Size the balloon around the rendered text, aiming for about one character of breathing room inside the outline, so
  a short or quiet line gets a small balloon. After resizing, refit and render again. Keep the approved type size,
  column spacing and breaks. Give spiked balloons extra clearance where needed.

**Vertical lettering.** Break each line with `\n` at natural phrase boundaries in that line's own language, aiming for
about eight characters per phrase, and judge the rendered columns at a readable size: a phrase split mid-word is a
defect. In Japanese, keep a phrase in one column when it fits the eight characters (「これ、／お嬢ちゃんのかい」); otherwise
break at a natural boundary (after 「、」, or between phrases 文節), keeping each particle with the word it follows
(not 「お嬢ちゃん／のかい」; 「あっ、／待って！」 is fine), and never start a column with a particle, small kana, 「ー」, 「、」「。」 or 「！」「？」. Fewer columns beat more. Write "!?" and "!!" as `[[tcy:!?]]` and `[[tcy:!!]]`. For Latin or Cyrillic text, set the bundled
`ShantellSansNormal-Regular` after confirming the running app lists it.

## Tones and effects as objects

Optional. Propose effects in the storyboard notes; add only those approved at G2.
- An effect is always a MangaLoft object (dot tone, concentration lines, speed lines, Shock, a Script Tone), never
  painted into the art. Put it on a layer named "Tones" inside the panel's frame, so the frame clips it.
- Starting defaults the artist may override: at most one effect per panel; dot screens at 60 lpi, 45°, one screen per
  area, on light backgrounds.
- Never shade a figure with a tone: shading on a character belongs in the art.
- An effect behind the characters needs a "Figures" layer above "Tones": a transparent cutout of the exact panel image.
  Before placing the effect, check the cutout against the original crop (same size, outside transparent, whites
  opaque); after placing it, check that the effect stays behind the figure.
Calls and parameters come from live schema discovery; the starter kit's `TONES.md` is a worked example.

## Translations

When the setup card lists other languages, translation is its own checkpoint after G4:
- Translate from the original only, keeping each character's voice. Keep the page direction unless the artist asks for
  a layout change.
- One page layer per language ("Text <code>"), tagged with that language; check its `shownIn` before lettering. One fit
  per balloon. French uses a no-break space before ! ? : ; and inside « »; vertical languages follow the rules above.
- A line that doesn't fit: ask before shortening it. Where the original and a translation need different balloon
  shapes, the artist chooses a shared shape or independent balloons. If reshaping a shared balloon would change the
  approved original, show both editions before asking.
- **Visual difference check**, every page, the original paired with each translation (ja–en, ja–fr, …):
  `"<kit>/.agents/skills/mangaloft-production/scripts/make_language_overlay.py" --original ja=<render> --translation en=<render> --out "<episode folder>/reviews/overlay-<page>-ja-en.png"`.
  Both renders have the same size and crop, or the script stops. The original's ink is magenta, the translation's
  cyan, shared ink blue (blue can also be two different balloons overlapping). Cyan or magenta outside that language's
  balloons and text is a finding: a mis-tagged layer, or art changed in one edition only.
- Also compare the current original-language render with its approved G4 proof, pixel for pixel: that catches a
  change inside the balloon area (an outline redrawn when balloons were split by language).
- Present a proof per language and each original–translation overlay (link them all in the message), the
  language-switch check, and one sentence naming anything the artist still needs to judge; then wait.

## Human checkpoints

| Gate | Agent prepares and self-reviews | Artist decides | Next work |
|---|---|---|---|
| G1 Direction | Beats, dialogue, ending, bible notes, with one look line per recurring character (new or changed lines verbatim) and the design-sheet list; Story self-review | Story and creative direction | Style, then Image Board |
| Image Board | The style sample's sheets the storyboard needs: characters, a size line-up when sizes must read across panels, props and places the action depends on; changed look lines listed | Their look and sizes | Storyboard |
| G2 Storyboard (ネーム) | Every page as a rough with native frames and balloons, and one overview sheet of the episode; Storyboard self-review | Flow, pacing, composition and page turns | Sheets the storyboard added, then the representative page |
| Added sheets (when needed) | Sheets for designs G2 showed were missing, in the approved style | Their look for final art | Representative page |
| G3 Representative page | Native frames/art/lettering, crop/occlusion review, saved proof; Storyboard self-review against the G2 rough, Lettering self-review | Style, scale, lettering and assembly | Remaining pages |
| G4 Sequence | Final overview sheet (`--stage final`), adjacent-page proof, continuity check, the durable copy the artist reopened; Lettering self-review and the reader test | Complete sequence | Translations, then the artist's export |
| Translations (when listed) | A proof per language, the visual difference overlays and the language-switch check; Localization self-review | Each translation | The artist's export |

**A review message stands on its own in a terminal.** In a CLI nothing renders inline, so the message itself says
what is ready, what changed and what decision is asked:
- Name what is under review, one line each: the sheet candidates at G1 (text only), the pages and the readable-text
  list at G2, each sheet at the Image Board and the added-sheets stop, the pages and any open mismatch at G3/G4. A link is extra, never the
  content.
- At a visual stop (style, storyboard, sheets, pages), give the combined image or single proof first, with its full
  path, then the individual files by page or sheet name and revision. For a long sequence, list only the changes and
  open mismatches.
- Say what changed since the last stop and where to look ("book sheet v002: torn top corner, round spine sticker").
- The artist still inspects the images before approving visual work: offer to open the review images in Preview and
  run `open <image paths>` only after they agree. If `open` fails (a sandbox may block it), give the paths and stop;
  never drive Preview or another app's windows to show a file. MangaLoft documents stay the artist's to open.
- Put each full absolute path on its own line as bare text, with its label on a separate line. Markdown links can
  hide the path in the terminal, and the artist must be able to copy it. (In Codex, Cmd-click opens a side pane that
  may not show the image; offer Preview.)

**Name the route.** Each gate MESSAGE itself (not only its review file) says in one line how its changes reached the app ("frames placed through
MangaLoft's agent interface, order checked with `describe_page`"). Anything done outside the interface is a finding
to name, not a step.

These are defaults. An artist can explicitly combine/waive gates or approve a subset; record which revisions and
work that covers. The agent prepares a concrete review set before requesting a decision. Pending is not approval.
During a wait, organize records or references; do not generate work dependent on the pending decision.
App security prompts and per-document permission remain separate from creative approval.

## Art style: try-out and decision

The artist leads, in plain words. Style names come from the skill's own list,
[`assets/styles.json`](../../.agents/skills/mangaloft-production/assets/styles.json): each look has a stable ID, a name, a
one-line "looks like", what it is good for, its output (B&W, colour or both), MangaLoft's own base prompt, a credit
for the look it follows, and a preview. The list is a starting point, not a limit, and a fork may edit it
([customizing](../../.agents/skills/mangaloft-production/CUSTOMIZING.md)). ChatGPT image generation is the first workflow.

- **No preference** ("open", "no preference yet"): leave the style open and carry on with the story. It must be decided
  after G1 and before the storyboard: roughs come out looking finished, so a style chosen later reads as a different
  drawing. While it is open, end the G1 message with one line: "Art style is still open; it's needed before the
  storyboard." After G1, ask whether the artist wants to describe a look, share a reference or see options. If the
  artist asks at the setup card, a try-out may run alongside G1; story approval and sample approval stay separate.
- **Asked for ideas** ("show me a few options", "I don't know any style names"): this is a stop. Use what the artist
  already said (genre, mood, a manga they like); ask only about a missing choice that matters, such as B&W or colour.
  Show two or three looks matching the output IN the message, by name with their "looks like" line, none preselected,
  plus the preview sheet (`assets/styles-preview.png`). For more, point to
  [Style Atlas](https://style-atlas-100.sssscryptoman.chatgpt.site/) and
  [Open Style Atlas](https://github.com/codelynx/open-style-atlas). Then wait for the artist to try one, choose one, or
  say "later". Story work waits for that answer. The sheet is a dated gallery: it helps choose what to try, and decides
  nothing.
- **A look not in the list**: the artist describes it, shares a reference image, or pastes a prompt they have. Never
  fetch or invent another author's prompt text.
- **Try-out**, any time before final art: "try Shojo white-out", "Shonen screentone with thicker lines", "mix these
  two". Each makes ONE sample of the story's own lead, from the base prompt plus the character notes, checked in 2-tone
  when that is the output, and recorded as an attempt in `references/style/attempts/<id>/`. Show the sample in the
  message and stop: use it, adjust it, or try another. A try-out approves nothing.
- **Decision**: only the artist's explicit choice of one sample makes it the project style ("use this thicker-line
  version"). Record a decision naming the sample's attempt, the style entry ID and the style-instruction revision
  approved, and add the sample as a reference revision.
- **Every final panel** reuses the approved sample as a reference and the approved style instructions, plus its own
  camera, action and composition. G3 and later sessions follow the approved sample, even if the list entry or its
  preview changes later. If a generation drifts from the sample, compare and show the artist a new proof before going
  on. Storyboard roughs follow the approved sample as loose pencil; G3 confirms the style on a real page.
- **Changing the style later**: review the impact first. Re-rough the pages where readability, staging, character
  recognition or balloon space change; otherwise record that G2 holds and show the new look at G3. Redraw the
  affected sheets. Say whether the change is for this episode or the series.
- **Colours**: if the approved sample changes a character's colours, update the affected look lines and list the
  changes in the Image Board message. The document's colour mode is a separate artist decision.

**Prompts from elsewhere stay private.** A prompt the artist pastes, or any prompt quoting someone else's text, is kept
only in the local attempt records; treat a panel prompt that quotes one as private too. A kit shared with someone else
carries the approved sample and the shareable notes, not those records. `production.json` and anything shared record
the style entry ID or the artist's description, the entry's credit, the approved style notes and the approved sample's
reference revision. With another image generator, treat a style as a description.

## Design sheets: the look of what the art must keep

A design sheet fixes how a character, object or place looks before final art, so panels follow a reference rather
than a prompt and an earlier panel. Without sheets, a missing detail (a timetable that makes a pole read as a bus
stop) is found only on a finished page.

1. **G1 lists the candidates**, one line each: every recurring character, object and location, plus any detail that
   must read even if it appears once (a prop or a fixed detail that explains the action). The artist may add or drop
   items. No design sheets at G1 (a style try-out the artist asks for is separate).
2. **Image Board: draw the sheets after the style sample is approved, before the storyboard**: every recurring
   character, a size line-up when sizes must read across panels, and the props and places the action depends on.
   Show them together and wait for explicit approval before the ネーム; later episodes stop here only for new or
   revised sheets. **Refine the list at G2** against the storyboard: a detail the action depends on goes in the
   storyboard notes, and a missing design gets its sheet approved before G3; reopen the affected G2 pages if it
   changes staging or readability.
3. **Draw each sheet** in the approved style, one image per subject, with no
   labels or captions. Characters and objects stand on a plain background; a location shows the actual setting,
   including a sign or timetable when the action depends on it. Choose the views the episode needs:
   - a character seen from several angles: full body front, three-quarter, side and back, same size, plus the
     expressions the episode uses; a minor character may need fewer views;
   - an object: how it is held or used first, its scale beside a simple outline of its carrier, then the other views the
     panels need;
   - a location: one establishing view. Optional, for a room seen from more than one angle (the camera crosses the
     room, or a prop's position must match across angles): suggest a floor plan for where
     everything stands plus a straight-down, one-point perspective cutaway (真俯瞰の一点透視図) for how tall it is
     (door, window sill and top, shelves, posters, furniture), so panels keep them in place; a floor plan alone has
     no heights. The artist decides; open spaces and one-off rooms need only a note of where figures and landmarks
     stand. Record the fixed details, camera axis, light, and the
     establishing view's camera height, horizon and vanishing points in the location record, and check the sheet as
     a panel is checked (Perspective, below): panels copy it, errors included. Another angle only when the storyboard
     calls for it;
   - a size line-up when a size difference needs to read consistently across panels (Hina a head taller than Sora, a
     giant beside a human): only the characters, objects and landmarks the comparison needs, side by side on one
     ground line at the sizes in their look lines. An artist's image can stand in when it shows those sizes against a
     clear reference.
4. **Check each sheet as a whole image** before showing it: every character, costume, prop and setting it shows, not
   only its subject, against the notes and the approved sheets. In one trial an umbrella sheet drew the boy in the
   wrong clothes and the bench in the wrong material; a side-by-side check of the umbrella alone missed both.
5. **Show all new or changed sheets in one message, then STOP** with "approve, or change a sheet". Reuse a sheet the
   artist already approved and that hasn't changed; don't redraw it.

Each sheet is a reference with an ID and revision (`REF-CHAR-…`, `REF-PROP-…`, `REF-LOC-…`), kept as an immutable
attempt with its prompt and review under `bible/characters|props|locations/<id>/`. Its approval is a decision naming the
exact revisions. Panel attempts cite the sheet revisions they used, as they cite the style reference. A change is a new
revision: unchanged approvals carry forward, and the change triggers the impact review for art already made from the
old revision.

To review sheets and the representative page together, the artist must say so. Then make the representative page
from provisional sheets, show the sheets and the page in one G3 message, and draw no other page until both are
approved. Record the combined scope.

Resuming a kit that has no `sheets` gate: keep its recorded approvals and references. If final art is already
underway, continue from the existing references and raise only the missing sheets that affect the next work.

### Scale staging

When the reader needs to see how a much larger figure occupies the same space as a smaller one, show a point of
contact with the ground or another clear spatial anchor (feet, knees, hands, a chin on the paving). If a panel crops
that anchor out, establish it in a nearby panel. In one trial a 36 m girl beside a 1.35 m boy first sank into the
paving (her coat hem on his ground line), then floated (a face in the sky with no body); lying prone with her chin
and arms on the ground fixed both. Check sizes against the measured line-up, allowing for perspective: a figure
behind another is smaller on the page, not smaller in the story.

### Perspective (パース)

Broken perspective is a SPACE problem, not a pose problem: floors that tilt, walls and tables whose edges run to
different points, figures standing on different ground. A harder pose (a fight, a leap) does not fix it, and is a
separate question. Fix the space first, before the panel is drawn, and check it after. This applies to final panels
and to location views that show perspective, not to storyboard roughs or character sheets.

**Camera views.** Name the view in every panel plan and location sheet, using these words, and check the result
against the name:

- **間取り図 / floor plan:** straight down, orthographic: no perspective, no heights. Measurements only.
- **真俯瞰の一点透視図 / straight-down, one-point perspective cutaway:** the room seen from above with the ceiling
  removed. The one vanishing point is where the camera aims, near the centre of the floor; every vertical edge (wall corners, furniture
  sides) runs to it, and the taller a thing is, the further it reaches out from the floor toward the viewer. Edges
  that lie flat stay parallel to the frame, so the floor plan maps onto it. With a floor plan, it gives a room's
  full layout, and it is checked against one point. It has no horizon on the page (the horizon is at infinity):
  report "horizon: none". Not a floor plan.
- **展開図 / unfolded walls:** optional; each wall drawn flat around the floor plan, with its heights marked.
- **俯瞰 / high angle:** looking down at a slant; verticals converge downward, to a point below or even inside the
  frame.
- **アイレベル / level view:** looking straight ahead; verticals stay vertical. Say standing or seated.
- **あおり / low angle:** looking up; verticals converge upward, to a point above or inside the frame.
- **One-, two- or three-point:** looking straight at a wall or down a corridor; at a corner; tilted up or down.

A plan reads, for example, "panel 4: アイレベル, seated, two-point" or "location: 間取り図 + 真俯瞰の一点透視図, and
アイレベル standing, one-point".

Before drawing, imagine the panel as a 3D scene and write its layout in the panel plan:

1. **The room or ground, seen from above:** where the floor or ground is, the walls, large furniture and props, and
   where each figure stands on it (the location's ground plan, when there is one). Carry the room's geometry
   forward; reuse a recorded horizon and vanishing points only when the camera setup and framing repeat, and
   work them out again for a new view.
2. **The camera:** where it stands, how high (eye level, アイレベル: a seated eye, a standing eye, low, high) and which
   way it looks.
3. **The horizon and vanishing points (消失点) this gives:** the horizon is at eye level; name where it crosses the
   frame (for example, "a third from the top") and how many vanishing points the panel uses: one (looking straight
   down a corridor), two (a corner of a room or a building), three (looking well up or down). Say where each lies,
   inside the frame or off it to one side.

Give that layout to the image generator in plain words (camera height, where the horizon sits, which edges run to
which point). Where words are not enough, draw a simple layout sketch (horizon line, vanishing points, a floor grid,
boxes where figures stand) and pass it as a reference.

After drawing, check perspective before judging anything else, in this order:

1. **Does it look right?** Furniture and rooms keep their approved shape and proportions; feet rest on the one floor;
   figures and props shrink as they go back. No object reaches or crosses its own vanishing point: a table that does
   looks like a ramp, whatever its numbers say.
2. **Do the art's own lines agree?** On a scratch copy, extend long edges that run in the same 3D direction (short
   edges magnify small marking errors) and find the point they meet at. Use three or more where the art has them: two
   lines always meet somewhere. Report that point and the largest miss, measured at right angles, as a share of the
   panel width, naming the edge. Aim for about 1%; this is a target, not a cutoff. With a level camera, the eyes of
   figures at the camera's height sit on the horizon.
3. **Does it match the plan?** Report how far the art's horizon and vanishing points are from the planned ones, in
   the plan's coordinates (allow for the crop when the art is placed with cover). A coherent view that differs from
   the plan is not a defect; retry for it only when it breaks continuity or the shot's purpose.

Measure the generated art, not a reference beside it or an exact layout drawing. Report unstable readings (nearly
parallel lines, few usable edges) instead of retrying, and say what could not be checked.

On a clear failure of 1 or 2, retry once with the layout sketch as a reference; the retry is one of the panel loop's
attempts, not an extra one. Name the broken object or line and the fix ("the table's edges run past the point where
they meet; keep the approved low table"). Then keep the attempt that looks right: never replace a better-looking
attempt because another has a lower number. State what remains wrong and let the artist accept it or redraw by hand.
Keep the layout with the attempt. Fix perspective by redrawing the art, never by covering it with MangaLoft shapes: a
vector box laid over a drawn one has the right angles and the wrong look.

## Repeat the panel loop

1. Plan the panel's story job, camera/action, reference revisions, entry/exit state and dialogue. Use actual frame
   bounds/ratio before final generation. Name protected faces, hands, objects and balloon body/tail routes. Write
   its 3D layout: ground plan, camera height and direction, horizon and vanishing points (Perspective, above).
2. Generate unlettered artwork with those references. Preserve the original, exact prompt and reference list.
   A transport JPEG is a separate derivative; retain the original. Inspect perspective first (looks right,
   lines agree, matches the plan), then identity, anatomy, action and props.
3. Select/reject explicitly. A retry states a specific defect and targeted repair. Suggested default: three attempts
   per panel, including corrections; stop with the remaining issue and options rather than regenerate indefinitely.
4. Assemble inside native frame groups with **cover / scale to fill**. Inspect the actual clipped render for bands,
   lost faces or key objects. Leave breathing room where practical (5–10% is a starting point, not print Safe Area).
   Reposition or recompose/redraw when essential content cannot survive the crop; don't switch to contain to hide it.
5. Add native lettering. Inspect body AND tail placement: occlusion, speaker attribution, length, tangles and order.
   A pointer need not touch the speaker's mouth. Check reading size and record fitted sizes; fitting is not readability.
6. Correct and re-render. Confirm the repaired artifact, not just the intended edit. Check neighbouring panels too.
   Record remaining issues before calling a page ready for review.

**Incidental text.** Signs, posters, labels, screens and small props carry blank or unreadable marks, drawn in the
art: something is written there, without words. Only text the story depends on is readable, and the G2 storyboard
lists it: the exact wording and the panels where it reads. The same object can carry marks in a wide shot and its
words in a close-up (a card unreadable at a distance, the name legible in the reveal). The list stays open to changes
the artist approves; record a request for readable text as a decision before adding it. Never add native lettering
for incidental text unless the artist asks.

**Sheet check.** Citing a sheet is not checking against it. At G3, compare each panel of the representative page
with the approved sheet revisions it uses, side by side at panel size: silhouette and proportions, the defining marks
(a torn corner, a sticker), face shape, hair and costume. At G4, do the same for the remaining pages and recheck any
panel revised since G3. Fix a mismatch with a new attempt, or name it in the gate message with the panel and the
visible difference. A named mismatch stays open for review; if the artist accepts it, record that as its own decision.
Record the result per panel in its review (checked against REF-… vN: match, fixed or open).

Use an `ATT-001`, `ATT-002` etc. directory per immutable attempt. Store `prompt.txt`, `references.json`, `original.png`
and `review.md`; transport files and output hashes can live beside them. The selected attempt path lives in the index.
Storyboards are named by page and revision rather than ambiguous files such as `final-final-2.png`.

The pilot's useful failure: a silver vambrace was mistaken for an extra mug. Editing that supposed defect degraded
the image. Check references and anatomy before diagnosing; preserve rejected attempts and keep the better original.

## Sequence review and delivery

Review adjacent pages for identity/costume, camera axis, lighting/time, prop state and ownership, dialogue order and
page-turn payoff. Fixed location references reduce background drift. Record deliberate exceptions and unresolved
details rather than calling every difference a continuity error.

Discover live tools before operating. A source-code tool list or old client does not establish running capability.
Keep native handles separate from story IDs; rebuilding may change handles. After timeouts, inspect state before
retrying a create. Existing-document permission is the artist's decision; do not bypass it or write package internals.
Keep ONE working document per episode. It is saved in place by the artist (⌘S); the agent cannot save or close
documents, opens only the episode's new empty package (with the artist's yes), and never moves the work into another
document.
`save_document_copy` (written to the app container's `Documents/AgentExports`, never overwriting) is a checkpoint, or
the delivery of a scratch document made by `create_document` (a lasting project is the artist's own document, saved in
place); the artist reopens a delivery through File > Open to
verify it, and a checkpoint is never opened to continue work in. Consult the native guide for the actual build's
export route and undo limitations. Verify an approved baseline remains intact when reused.

The artist exports; the agent never exports. The G4 message states how many publishing pages the document has and names any blank or unused ones. The G4 MESSAGE ends with the steps, so the artist can follow them without opening another document: "On the Mac, in the approved document you reopened, choose File ▸ Export Document… (⌘E; needs MangaLoft Plus). Format: PDF (one file), PNG (ZIP) or TIFF (ZIP) (one picture per page, with a README.txt of the spec); HTML (ZIP) is the separate web reader. Color: Grayscale or Monochrome 2-tone. Bounds and Resolution: For Print at the DPI your printer asks for, for a print project; the agreed display settings (For Display) for a screen project." After the artist exports, verify
the files: reopen/decode them, check page count and dimensions, record checksums, and visually inspect the pages. A raster preview does not prove native persistence, PDF layout or another edition.
Record executable bookkeeping, structural inspection and visual smoke evidence separately. A file check cannot
prove image quality. Tested end to end: Japanese right-to-left with vertical lettering, English left-to-right with horizontal
lettering, grayscale and colour, and translated editions. Shared (collaboration) documents are not supported.

For future localization, preserve shared art and IDs, keep dialogue per language, and allow separate balloon geometry.
Use only supported language-tag/export capabilities.

## Handoff to another agent

Give an agent with access to this kit and the app this prompt, replacing the bracketed brief and paths:

> Use the `mangaloft-production` skill and follow the production playbook.
> My brief is: [story, length, direction, languages, style, references, format and deliverables].
> Work in [authorized story folder]. For an existing series, read production.json and the current checkpoint first; preserve
> approvals, selected assets and native handles. For a new series, show the setup card, initialize records from my answers, draft the bible and
> beats, then present G1. Use the default G1–G4 checkpoints and the design-sheet stop unless I explicitly change them. Self-review and correct within the
> approved direction. Fill frames with cover, protect faces/props and inspect native balloon bodies/tails. Keep exact
> prompts, attempts, references and repairs. Discover the live interface, respect document permission, save/reopen a
> durable native document, and verify requested exports. End each stage with absolute review paths, known issues and the next
> decision. Do not inherit the demo story or silently approve unseen work.

If the agent cannot open this folder, attach the skill, playbook, native guide and a portable kit with its referenced
assets. It can plan/review from those files; operating MangaLoft still requires access to the running app/interface.

## Routine check before ending a session

Update the index with the exact checkpoint, selected attempts, open issues and next action. Confirm referenced paths
exist and native identities point to the intended document. State what actually ran, what was only inspected and
what remains pending. Leave creation scripts clearly marked as one-shot or resumable; don't make the next agent guess.
The next session resumes the current gate rather than starting the project again.
