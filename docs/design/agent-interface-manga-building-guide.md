# Building manga pages through the MangaLoft agent interface

Use this guide when an agent must turn a story brief into an editable MangaLoft page using the local MCP
interface and generated panel artwork. It comes from MangaLoft's own production trials.

The useful loop is **plan → generate → assemble → render → revise → reopen**. The final page, rather
than the individual image, is the unit of creative review. Preserve native frames, balloons and text
so the artist can revise the result.

⭐ **The app serves its own agent guide** through the `read_guide` tool: the page-building workflow for the running
build. Where it and this document differ on a tool, the app's guide wins. This document adds the production detail.

For continuing stories, use [the production playbook](manga-production-playbook.md) and
[mangaloft-production skill](../../.agents/skills/mangaloft-production/SKILL.md) for persistent references, attempts and human
checkpoints. The single-page mechanics below remain the native assembly reference.

## 1. Establish the brief and workspace

For a new project, show the artist the [setup card](manga-production-playbook.md#setup-card-a-new-project-only)
before creating a document or laying out frames: paper, colour mode, reading direction, lettering orientation, rows,
dialogue size, intended output and the art style route, confirmed in one reply. Never infer paper, colour mode or
reading direction; English and Japanese setting cues are not substitutes for the artist's instruction. When resuming,
or working on a page already open, use the recorded settings and ask nothing. Other story details may stay proposals
until the next checkpoint.

Use the artist's chosen working folder, never an installed kit. Only when the artist opened the kit's own folder do
productions go in its `Productions/`.

```text
production/
  README.md
  kit/                  brief, script, cast sheet, storyboard, self-review, verification
  prompts/              exact generation and correction prompts
  images/               original images plus transport copies
  previews/             art-only, lettered and final page renders
  logs/                 redacted requests, summaries and failures
  document.json         returned document identity and scratch path
  page-layout.json      returned frame bounds and bindings
  handles.json          current element handles and layer UIDs
  Finished Page.mangaloft/
```

Give each panel a stable number, story job and layer name. Keep dialogue in a small ledger with
camera, action, speaker and the prop states that must persist. A compact comedy often benefits from
setup, escalation, a silent beat and a clearly changed final image.

## 2. Discover the running interface before producing final art

In shipped MangaLoft on macOS, the artist launches the app (or agrees that the agent does, with
`scripts/open_mangaloft.py`), then turns on **Allow AI agents to connect**
under **MangaLoft ▸ Settings ▸ AI Agents**. Use the URL in **Copy Connection Settings**. The listener is local to
that Mac and the switch starts off at every launch. See the [Mac quickstart](manga-production-playbook.md#start-on-your-mac) to connect
a local Codex chat.

Query `tools/list` and read the returned descriptions and input schemas. The lasting working document is an empty
`.mangaloft` folder the agent creates and, with the artist's yes, opens with `open_mangaloft.py --new` (MangaLoft fills it as a new
document in place); otherwise the artist creates it. Use `list_documents` to match its title and path and verify edit access before any page changes.
The artist can control access through **File ▸ AI Agent Access**, and the app takes a safety copy before the first
agent change. Shared collaboration documents are excluded. Stop revokes permission. If the artist re-enables it,
re-read the document's current state before resuming. Use `create_document` for scratch work.

For generated-image assembly, discover `add_image` before proceeding. It was added during the demo
and may be absent from older or unbuilt branches. If absent, resolve the capability gap within the
authorized scope or agree on a UI-import fallback. Do not silently write page internals or redesign
the task as a flattened image.

A small client can use the same HTTP path the demo used. The example below reads a small JSON file with a top-level
`url`: save the URL found under `mcpServers.mangaloft` in **Copy Connection Settings** there.
A full MCP client should follow the server's advertised protocol and lifecycle.

```python
import json
import urllib.request
from pathlib import Path

class LocalMangaLoft:
	def __init__(self, credentials_path):
		self.credentials_path = Path(credentials_path).expanduser()
		self.request_id = 0

	def rpc(self, method, params):
		credentials = json.loads(self.credentials_path.read_text())
		self.request_id += 1
		body = {"jsonrpc": "2.0", "id": self.request_id, "method": method, "params": params}
		request = urllib.request.Request(
			credentials["url"], data=json.dumps(body).encode(),
			headers={"Content-Type": "application/json"})
		with urllib.request.urlopen(request, timeout=180) as response:
			answer = json.loads(response.read())
		if "error" in answer:
			raise RuntimeError(answer["error"])
		return answer["result"]

	def call(self, name, arguments):
		result = self.rpc("tools/call", {"name": name, "arguments": arguments})
		if result.get("isError"):
			raise RuntimeError([c.get("text", "") for c in result.get("content", [])])
		return result

def text_value(result):
	text = "\n".join(c["text"] for c in result["content"] if c["type"] == "text")
	try:
		return json.loads(text)
	except ValueError:
		return text

# client = LocalMangaLoft(the_credentials_file)
# schemas = client.rpc("tools/list", {})
# documents = text_value(client.call("list_documents", {}))
```

An HTTP 200 can carry an MCP tool refusal (`isError: true`). Check both protocol errors and tool
errors. Decode `render_page` image content from base64 and save it; its accompanying text is not the
image. A request that times out may still have committed. Inspect state before retrying a create,
place or delete operation. The server's serialization does not make these operations idempotent.

## 3. Design characters, storyboard the episode, then final panel images

Create a cast/prop reference sheet with contrasting silhouettes, costume anchors, expressions and
signature objects. Describe observable features; reference sheets help continuity but do not guarantee
it. For a short page, a shared sheet can establish the cast and scale relationships efficiently.

Storyboard the whole episode (ネーム) before any final panel art: one rough per page with every panel drawn
together, placed in MangaLoft as provisional art under native frames and balloons, and one overview sheet of all
pages for pacing. The [production playbook](manga-production-playbook.md#the-storyboard-ネーム-see-the-whole-episode-before-final-art)
describes it. Review the storyboard before final art:

- Can the scene be followed without reading the text?
- Does the eye move in the chosen reading direction, including speaker order inside each panel?
- Does each panel change something, and does each page turn land the intended beat?
- Are hands, props and expressions large enough to read at page size?
- Can balloons fit without hiding faces or essential action?

Write down corrections. In the demo, changing the slime's final expression to deadpan improved the
joke before final rendering began.

**Final art, after the artist approves the storyboard.** When imagegen is available, use its skill and built-in tool. Generate one final panel per call,
referencing the cast sheet and the approved rough explicitly. Specify **one illustration, not a whole page**,
its approximate aspect ratio, camera, action, prop state and negative space for dialogue. Ask for no
balloons, lettering, panel borders or watermark. Inspect the actual result anyway: the demo needed a
targeted edit to remove a generated ellipsis balloon.

Keep original images and exact prompts. Use image editing for creative corrections. Make separate
transport encodings when needed; do not overwrite a good source just to satisfy a request-size limit.

## 4. Create native frames and use their reported geometry

Create a new document, save the returned identity and path, and set its frames. `set_page_frames` works on
a page open in the editor (one undo step there), on a page with artwork (the artwork stays), and replaces an
existing layout when given `replace: true` (the old frames' layers stay in the layer panel). Read the live
tool description for current restrictions.

Example creation and frame arguments for an English LTR page:

```json
{
	"title": "New Fantasy Short",
	"paperPreset": "b5Doujinshi",
	"bindingDirection": "leftToRight",
	"pageCount": 1
}
```

`colorMode` is `"grayscale"` (the default) or `"rgb"`; it is fixed once the document exists. The two paper presets
are the only sizes an agent can choose (custom trim and bleed are an artist setting).

```json
{
	"axis": "horizontal",
	"dividers": [0.34, 0.68],
	"children": [
		{"axis": "vertical", "dividers": [0.55], "children": [
			{"label": "01 Setup"}, {"label": "02 Boast"}
		]},
		{"axis": "vertical", "dividers": [0.60], "children": [
			{"label": "03 Spell"}, {"label": "04 Silence"}
		]},
		{"label": "05 Payoff"}
	]
}
```

Pass that tree as `frame` to `set_page_frames`, with the returned `documentId` and `pageId`.
Here `horizontal` means rows, and `vertical` means columns. Children are in reading order;
LTR columns run left to right, RTL columns right to left. Fractions are split positions, not pixels.

Call `describe_page` afterward. Use its numbered frame list, `bounds` and layer bindings. Coordinates
are page points with the origin at top left and positive y downward. A storyboard's pixels, the
paper's millimetres, and the screen's zoomed pixels are different coordinate spaces. Do not derive
production placement from a screenshot when the tool reports native bounds.

Keep human panel labels in your own ledger. Layer-array order is not panel reading order; the demo's
group array differed from the numbered frame order. Match by reported frame number/binding, not by
array position or an invented UID. Handles identify elements within a page; retain their document
and page context too.

## 5. Place art inside its frame

Create a named art layer with `add_layer(frame: n)`, or identify the existing drawable child of the
correct frame group. Use the returned UID. `add_image` accepts image bytes and a destination rectangle;
adding an image to a page layer does not give it a panel clip. Use a layer inside the intended group.

For the demo implementation, the decoded image limit is 700,000 bytes, the encoded field limit is
940,000 bytes and the HTTP body limit is 1,000,000 bytes. Base64 expands bytes by roughly one third,
and JSON adds more. Leave headroom and check the live implementation/schema before relying on these
numbers. A transport JPEG below 650,000 bytes worked for the demo's ink drawings. Preserve the PNG.

```python
import base64

# frame_bounds comes from describe_page, not from image pixel dimensions.
pixels = Path(panel_transport_image).read_bytes()
arguments = {
	"documentId": document_id, "pageId": page_id, "layerUID": art_layer_uid,
	"imageBase64": base64.b64encode(pixels).decode(),
	"rect": frame_bounds, "fit": "cover"
}
placed = text_value(client.call("add_image", arguments))
# Keep placed["handle"] exactly as returned, including its placedImage kind.
```

Use scale to fill (`fit: "cover"`) for panel artwork, not scale to fit (`contain`). Check **each image**
against its actual frame: it must cover the entire visible panel without unintended white bands.
The original demo accepted some bands; that is a historical result, not the default for new pages.

Filling the frame crops the source. Review the clipped result in MangaLoft's page render, not just
the original image or its destination rectangle:

- Keep key characters' faces, eyes and expressions fully readable. Check hands and gestures when
	they carry the action, and preserve any key item or visual punchline.
- Leave breathing room between essential content and the frame edge, like a composition safe area.
	Start with roughly 5–10% of the panel dimensions where practical; judge the actual composition
	rather than treating that margin as a print or document Safe Area setting.
- Check the final balloon placement too: a safe crop can still become unreadable under lettering.
	Intentional edge crops of nonessential scenery or a deliberately close shot are fine when the
	story remains clear.

Generate near the panel's aspect ratio and tell imagegen which faces, props and balloon spaces must
survive the crop. If filling loses essential content, adjust the crop position or scale using the
live tool capabilities, or edit/regenerate the source with more room. Do not switch to `contain`
just to rescue the composition. Re-render and inspect that panel again after every correction.

## Reading and changing what is on a page

`describe_page` with `detail: "full"` lists every object with its handle, bounds and properties, under the same
names `update_element` takes (add `layerUID` to list one layer). Change a path's or shape's `stroke`,
`strokeWidth`, `fill`, `fillOpacity`, `lineCap`, `lineJoin` or `dash`, or a text's or balloon's style by handle (a
compound's style is read-only); `update_layer` renames, hides, locks or fades a layer, one property per call. `draw` makes a plain path from
an object with only a fill or only a line (restylable), and a group from one with both. When the page is open in
the editor, `describe_page` reports the artist's `selection`, and `set_selection` selects objects on one layer so
the artist sees what you mean.

A page that already has frames is re-laid-out with `edit_frames`: `split` by a line across one frame
(page points), `moveDivider` to a new line, or `merge` at a divider (its id is in `describe_page`'s
`dividers`). Divider ends are kept 10–90% across their region, as the frame tool keeps them.

Script Tones and path decorations: `list_scripts` (kind `tone` or `decoration`) lists the bundled presets with their
sliders (the artist's personal script library is not shared); your own script goes in as `{text: source}`. `add_script_tone` places one over a region; `update_element` changes a
Script Tone's `script`, slider `params`, `invert`, `roll` (new seed) or `region`, and a path's `decoration`
(`{script, params, invert, roll}` or `"none"`) or its `subpaths` — style, geometry and decoration in separate calls (geometry; read them with `describe_page`
`geometry: true`). Scripts run in the background: the reply's `drawing` is `ready`, `drawing`, `failed`, `blocked`, `paused`,
`unavailable` or `overBudget`, with `drawingMessage` when not ready. A change to a page open in the editor is one
undo step there; a page that is not open is changed in its saved file, with no undo history.
On the page the artist has open, the agent works on any layer without moving the artist's active layer or active
element, refuses while the artist is mid-gesture or typing, and leaves the save to the editor: the reply says
`"saved": "pending"`. `edit_layers` deletes, moves and groups layers; `edit_pages` moves pages, moves them to Trash
(alone or as a spread), restores them, and brings Scrapbook pages into the chapter — nothing is deleted for good.
`ink` draws with the artist's own brush presets (G-pen, mapping pen, brush pen, pencil and the rest — their width,
pressure response, grain and taper) from points with pressure, and erases with `erase: true`; each call is one undo
step. `arrange_objects` runs the editor's own object commands — duplicate, group / ungroup, bring to front / send to
back, unite / subtract (join a tail to a balloon), release (a compound back into its parts) — on objects of one layer.
`replace_image` swaps a placed image's picture for a new PNG or JPEG in one undo step, keeping its handle, layer,
stacking and clip — the regenerate-and-look loop. Pass `fitToPanel: true` so a picture with a new aspect ratio takes
the panel's space (by default it fits inside the old image's own frame, which can shrink across replacements); zoom or
shift it afterwards with `edit_elements` on the same handle.

## 6. Letter with native objects and review at page size

Add a dialogue layer above the art in the same frame group. Create the balloon with page-point
coordinates, then call `fit_text_in_balloon` with its returned handle and the lettering layer UID.
Set `orientation: "horizontal"` explicitly for ordinary English; the tool's default is vertical.
Pass the project's dialogue size as `maxFontSize` and its line pitch as `linePitch` on every call (the tool's
defaults are 32 pt, and line pitch 1.2 for horizontal text and 1.0 for vertical since contract 9; 1.0 for both
before). The fitted size is returned: check it before accepting the result. If it came back
smaller than the project size, the text was shrunk to fit; follow the dialogue rule below instead.

**Dialogue size and line pitch are project settings, changeable late** (12 pt and line pitch 1.0, the font's natural
line spacing, unless the setup card says otherwise; `linePitch` multiplies that natural spacing). Size balloon bodies
with room around the baseline, not tightly around it. When a line doesn't fit, enlarge or reshape the balloon first,
then re-render and check the tail, faces and reading order; if it still doesn't fit, ask the artist to shorten the
line or approve an exception to the size or the pitch, and record it PER SETTING: a balloon whose size is a deliberate
exception still takes a later project-wide pitch change, and the reverse. When the artist changes the size or the
pitch, apply it to existing dialogue that uses the project value and to new pages; keep the recorded exceptions. When
the request could cover an exception ("all dialogue"), ask one concrete question before editing, such as "Page 2 has a
1.0 pitch exception. Keep it, or change it to 1.15 too?", record the answer, and name each affected exception in the
next gate message. Re-render every affected page and check for clipping, awkward wraps and crowding. If a balloon must
be resized or moved to fit, show the artist that case before changing it; artwork, frames and tails stay where they
are.

Reserve space for the **balloon body**, not just the words. The fitting helper uses a smaller inner
area, so a long word or extra line can shrink the type more than expected. If type becomes too small,
shorten dialogue or change the body; do not keep shrinking it to protect an untested composition.
Explicit line breaks can help, but check the renderer's actual wrapping.

Lettering options (all optional, on `add_text`, `fit_text_in_balloon` and `update_element`): `fontFamily` (one of
the faces `text_fonts` lists as installed), `alignment` start|center|end, `linePitch` 0.5–3, `ink` black|white, and `outline`
`{width, ink}` or `"none"` for 縁取り. Ruby and 縦中横 are written in the text itself:
`[[ruby:漢字|かんじ]]`, `[[tcy:12]]`. To change the words of fitted lettering, call `update_element` with the
new `text` and `refitBalloon` set to the balloon's handle; it re-measures and re-centres in one undo step.

Since contract 9 (2026-12-13) a new oval from `add_balloon` is 50% full (`shape` `contour` 0.5), as the balloon
tool draws it; before, it was the plain ellipse. Since contract 8 (2026-11-26) a tail is its own object, as the artist's Tail tool makes it: letter and shape the
balloon first, then `add_tail` (balloon handle, `tip`) and `arrange_objects` `unite` [balloon, tail]. To change it
later, `release` the compound, change the parts and unite again. `add_balloon` no longer takes a tail.
A flash (ウニフラッシュ) or an Ornate Frame (飾り枠, `family: "frame"`) is the exception: it can't be combined with
other objects — `unite` and `subtract` refuse it, as the editor's Unite, Subtract and Intersect do — so it takes no tail.

Aim tail tips near the speaker without crossing eyes, hands or a crucial prop. A distant tip can
produce a long needle even when the body looks reasonable. Shorten it or move the body after review.
The demo kept a silent ellipsis balloon and a larger, simple payoff line to preserve comic timing.

Render again after lettering. Inspect the whole page and then the details: speaker order, line breaks,
smallest type, balloon/face collisions, gutter crossings and whether the joke still reads. In the demo,
the first lettered page needed shorter dialogue, smaller bodies and shorter tails. Individual panel
previews had not revealed those problems.

Balloon families (contract 8, schemas 36–41): oval, rect, cloud, burst, shout (叫び), anxious (不安), flash and frame,
on `add_balloon` and `update_element`. Every balloon outside a compound also takes a line style — `lineVariation`,
`lineCount` 1–3 drawn inward and `lineGap`. A frame takes `lineVariation` but refuses `lineCount` and `lineGap`, because
it draws its own decorative strokes (`secondaryStrokes`). A burst's spike `spacing` and `depth` are measured in points,
so a bigger balloon gets more spikes, not longer ones; `direction` is a separate setting.
Not on the agent surface in 1.3: Fill Region, Select Fill Areas, Guide Pen, setting a picture's 2-tone print mode
(reading it works) and Script Tone from selected areas.

Since 2026-11-18 `update_element` also changes a balloon's shape by handle: `family`, `bodyRect`, `shape`, and the
built-in tails of older balloons by `tailId` (move a tip, switch `tailKind`, remove); see the shipped guide. Refit the lettering after a shape change. In the
original demo the tool changed only text and appearance, and the balloon had to be rebuilt.

Put titles on a page layer outside the clipped panel groups, using actual page and frame bounds to
leave a suitable margin. The demonstrated text tools used the app's default font; do not promise font,
bold or ruby controls that the running schema does not expose.

## 7. Save a durable document and verify reopening

**Durable copy:** `create_document` makes a scratch package under the app's temporary folder, and delivering only
that path is not durable delivery. Call `save_document_copy` (documentId, optional name) to flush and copy the package into
the app container's `Documents/AgentExports`; it returns the path, never overwrites, and accepts no path as a name. There is
still no move tool and no arbitrary-path write.
Saving or moving a document to another destination, and reopening it with File > Open, is the
artist's MangaLoft File workflow; ask for it. The native file dialog also supplies the sandbox access
to the selected location; do not assume an HTTP tool can write arbitrary home paths.

In the original demonstration (before that tool existed), the outside-interface workaround was to copy the complete, flushed package
to the production folder with a filesystem operation, then reopen it through File > Open. Only that
copy-and-reopen route was exercised; no native Save As workflow or agent save tool was validated.
Do not copy a package while writes are pending, overwrite an existing deliverable, or edit its
manifest/resources to manufacture a successful result.

Preserve all assets embedded by the app, not just the source paths or thumbnail. Reopen the durable
copy in MangaLoft, open the page editor and inspect the images, lettering and layers. Closed-page
authoring does not preserve an editor's undo history across reopening; saved checkpoints and asset
versions matter even when each live-session edit is undoable.

Work in MangaLoft only through the agent interface. Never click, type into, launch, open files in or
switch MangaLoft yourself (no computer use, screen control, AppleScript, `open` or keystrokes), except
through the skill's `scripts/open_mangaloft.py`: several
builds or instances can share the MangaLoft name and bundle ID, and only the one listening for agents
answers you. The script uses the copy that is running and refuses when there are two. The artist opens
every other document. If the interface is unreachable or the
document isn't open, stop, name the blocked action, and tell the artist what to check; resume only after
confirming the build, document and write access again. Opening REVIEW IMAGES in Preview, after the
artist agrees, is still fine.

## 8. Leave evidence another agent can use

Save document/page identities, frame bounds, current handles, exact prompts and preview revisions.
Log tool names and parameters, but replace image base64 with its byte count and hash.
Keep result summaries and record any capability additions with their build/commit state.

For verification, distinguish file checks, structural inspection and visual checks.

Before delivery, verify the expected panel and element counts from a recursive page inventory, then
inspect the rendered page and reopened file. Counting alone does not prove readability or persistence.
Give the artist links to the document, final preview and production kit, and say which parts are native
objects versus raster art. State the actual verification scope.

## Starter instruction for another agent

> Use the `mangaloft-production` skill and read `docs/design/agent-interface-manga-building-guide.md`. Build the
> artist's requested manga through the running MangaLoft agent interface. Discover its tools first;
> never assume `add_image` or a particular build exists. Use the agreed language, reading direction,
> page format and working folder. Make a cast/prop kit and panel ledger, generate and self-review a
> storyboard (one rough per page and an overview sheet) for my approval, then generate separate unlettered panel
> images that follow the approved roughs. Assemble native frames, clipped artwork
> layers, balloons and text. Fill each frame with its image (`cover`, not `contain`), and inspect every
> clipped panel for safe breathing room around faces, essential gestures and key props. Save returned
> identities and handles. Render after art placement and again
> after lettering, correct composition problems, and reopen a durable saved copy. Preserve source
> images, exact prompts and a redacted call record. Leave unrelated documents and files
> alone. Deliver the editable document, final preview, kit and an honest verification report.
