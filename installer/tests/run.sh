#!/bin/zsh
# Tests for mangaloft-kit and the kit's own scripts. Everything happens in a temporary home folder: the real
# ~/.mangaloft, ~/.agents and ~/.codex are never read or written, and nothing is downloaded.
#   installer/tests/run.sh            run all
# Needs python3 (to build bad ZIP files and run init_project.py).
set -u
unsetopt nomatch
repo=${0:A:h:h:h}
work=$(mktemp -d "${TMPDIR:-/tmp}/mangaloft-kit-tests.XXXXXX")
work=${work:A}
trap 'chmod -R u+w "$work"; rm -rf "$work"' EXIT
passed=0 failed=0
python=$(command -v python3)
export PYTHONDONTWRITEBYTECODE=1

ok() { if eval "$2"; then ((passed++)); else ((failed++)); print "FAILED: $1"; print -r -- "${out:-}" | sed 's/^/    /'; fi }
fresh() { export HOME="$work/home $1 漫画"; unset CODEX_HOME; mkdir -p "$HOME"; kit="$repo/installer/mangaloft-kit"; own="$HOME/.mangaloft/bin/mangaloft-kit"; export PATH="$work/fake:/usr/bin:/bin"; }
run() { out=$("$@" 2>&1); code=$?; }
trust() { print -r -- "$out" | sed -n 's/.*--trust \(sha256:[0-9a-f]*\).*/\1/p'; }
# Install, agreeing to what the first run showed.
agree() { run "$kit" install "$@"; [[ $code == 3 ]] && run "$kit" install "$@" --trust "$(trust)"; }
snapshot() { (cd "$1" && find . -exec stat -f '%N %HT %p %z %Y' {} + | sort; find . -type f ! -name .lock -exec shasum {} + | sort) 2>/dev/null; }
make_kit() { # folder id version text
	mkdir -p "$1/docs"
	print -r -- "{\"kitFormat\":1,\"id\":\"$2\",\"name\":\"Kit $2\",\"version\":\"$3\",\"author\":\"Someone\",\"license\":\"MIT\",\"entry\":\"docs/start.md\"}" > "$1/kit.json"
	print -r -- "$4" > "$1/docs/start.md"
}
field() { print -r -- "$out" | /usr/bin/jq -r "$1"; }

# A codex command that answers from a file, and a curl that serves files instead of the network.
mkdir -p "$work/fake" "$work/web"
print '#!/bin/sh\necho "$PWD $*" >> "$FAKE_LOG"\n[ -f "$FAKE_CODEX" ] || exit 1\ncat "$FAKE_CODEX"' > "$work/fake/codex"
print '#!/bin/sh\nfor a; do last=$a; done\nf="$FAKE_WEB/$(printf %s "$last" | shasum | cut -c1-40)"\n[ -f "$f" ] || exit 22\ncat "$f"' > "$work/fake/curl"
chmod +x "$work/fake/"*
export FAKE_LOG="$work/codex.log" FAKE_CODEX="$work/codex.json" FAKE_WEB="$work/web"

# A codex that never answers: started now because the tool waits 20 seconds for it, looked at near the end.
mkdir -p "$work/hung/bin" "$work/hung/home"
print '#!/bin/sh\nexec sleep 60' > "$work/hung/bin/codex"; chmod +x "$work/hung/bin/codex"
( began=$SECONDS; HOME="$work/hung/home" PATH="$work/hung/bin:/usr/bin:/bin" "$repo/installer/mangaloft-kit" list --connection > "$work/hung/out" 2>&1
	print $((SECONDS - began)) > "$work/hung/seconds" ) &
hung=$!
serve() { cp "$2" "$FAKE_WEB/$(printf %s "$1" | shasum | cut -c1-40)"; }
# The tool fixes its own PATH; this copy looks in the fake folder first. Nothing else differs.
mkdir -p "$work/tool"; cp -R "$repo/installer/starter" "$work/tool/"
sed "s|^\$ENV{PATH} = \"|&$work/fake:|" "$repo/installer/mangaloft-kit" > "$work/tool/mangaloft-kit"; chmod +x "$work/tool/mangaloft-kit"

repo_before=$(snapshot "$repo")

# ---- first install, consent, the starter
fresh first
run "$kit" install "$repo"
ok "first install asks for consent" '[[ $code == 3 && $out == *"--trust sha256:"* ]]'
ok "and changes nothing" '[[ -z $(ls -A "$HOME") ]]'
digest=$(trust)
run "$kit" install "$repo" --trust sha256:$(printf %064d 0)
ok "consent to another digest is refused" '[[ $code != 0 && -z $(ls -A "$HOME") ]]'
run "$kit" install "$repo" --trust $digest
ok "installs after consent" '[[ $code == 0 ]]'
ok "connection reported missing" '[[ $out == *"Connection: missing"* ]]'
ok "codex only asked to read, from /" '[[ $(sort -u "$FAKE_LOG") == "/ mcp get mangaloft --json" ]]'
ok "no Codex settings written" '[[ ! -e "$HOME/.codex" ]]'
run "$own" list --json
version=$(field '.kits[0].version'); root=$(field '.kits[0].path')
[[ $root == $HOME/.mangaloft/kits/* ]] || { print "FAILED: no kit listed"; print -r -- "$out"; exit 1 }
ok "list gives the kit" '[[ $(field ".kits|length") == 1 && $(field ".kits[0].state") == ok && $(field ".kits[0].default") == true && -f $(field ".kits[0].entry") ]]'
ok "starter in place" '[[ $(field .starter) == ours && $(ls "$HOME/.agents/skills") == mangaloft-production ]]'
ok "no private or hidden files installed" '[[ ! -e "$root/Productions" && ! -e "$root/.git" && ! -e "$root/.codex" && ! -e "$root/dist" ]]'
ok "links in the skill and guides resolve" '[[ -f "$root/docs/design/manga-production-playbook.md" && -f "$root/docs/design/agent-interface-manga-building-guide.md" ]]'
before=$(snapshot "$HOME"); run "$own" install "$repo"
ok "again: nothing asked, nothing changed" '[[ $code == 0 && $(snapshot "$HOME") == $before ]]'

# ---- folder and ZIP give one digest
mkdir "$work/zip"; (cd "$repo" && cp -R . "$work/zip/MangaLoft Production Kit" && rm -rf "$work/zip/MangaLoft Production Kit/.git" "$work/zip/MangaLoft Production Kit/dist")
ditto -c -k --keepParent "$work/zip/MangaLoft Production Kit" "$work/kit.zip"
run "$kit" install "$work/kit.zip"
ok "ZIP: same contents, nothing to ask" '[[ $code == 0 && $out == *"Already installed"* ]]'

# ---- a series in a workspace with spaces and Japanese
space="$work/私の 漫画"; mkdir "$space"
init="$root/.agents/skills/mangaloft-production/scripts/init_project.py"
card=(--pages 1 --direction RTL --language ja --paper "B5 Doujinshi" --color-mode grayscale --lettering vertical --output screen)
before=$(snapshot "$root")
run "$python" "$init" --out "$space/伝説の 剣" --title "伝説の剣" $card
ok "new series" '[[ $code == 0 && -f "$space/伝説の 剣/series.json" ]]'
ok "pinned" '[[ $(/usr/bin/jq -r "[.recordFormat,.id,.version,.sha256]|join(\" \")" "$space/伝説の 剣/mangaloft-kit.json") == "1 mangaloft-production $version ${digest#sha256:}" ]]'
ok "the record holds no local path" '[[ $(/usr/bin/jq .source "$space/伝説の 剣/mangaloft-kit.json") == null ]]'
run "$python" "$init" --series "$space/伝説の 剣" --add-episode --pages 2
ok "next episode" '[[ $code == 0 && -d "$space/伝説の 剣/episodes/ep002" ]]'
run "$python" "$init" --adopt "$space/伝説の 剣/episodes/ep001" --out "$space/adopted"
ok "adopted series is pinned" '[[ $code == 0 && -f "$space/adopted/mangaloft-kit.json" ]]'
ok "installed kit unchanged" '[[ $(snapshot "$root") == $before ]]'
run "$python" "$init" --out "$root/Productions/x" --title x $card
ok "a story inside the installed kit is refused" '[[ $code != 0 && ! -e "$root/Productions" ]]'
run "$python" "$init" --out "$HOME/.mangaloft/kits/x" --title x $card
ok "and inside the store" '[[ $code != 0 && ! -e "$HOME/.mangaloft/kits/x" ]]'
run touch "$root/x"; ok "installed kit is read only" '[[ $code != 0 ]]'
run "$python" "$repo/.agents/skills/mangaloft-production/scripts/init_project.py" --out "$space/plain" --title plain $card
run "$python" "$repo/.agents/skills/mangaloft-production/scripts/init_project.py" --series "$space/plain" --add-episode --pages 1
ok "a series without a record still grows" '[[ $code == 0 && -d "$space/plain/episodes/ep002" ]]'
rm -rf "$space/plain"; run "$python" "$repo/.agents/skills/mangaloft-production/scripts/init_project.py" --out "$space/plain" --title plain $card
ok "from the kit's own folder: no record" '[[ $code == 0 && ! -e "$space/plain/mangaloft-kit.json" ]]'

# ---- a pinned series takes only the exact installed kit
own_init=".agents/skills/mangaloft-production/scripts/init_project.py"; series="$space/伝説の 剣"
episode() { run "$python" "$1" --series "$series" --add-episode --pages 1; }
still() { [[ $code != 0 && $(snapshot "$series") == $series_before ]]; }
cp -R "$work/zip/MangaLoft Production Kit" "$work/edited"; print "changed rule" >> "$work/edited/AGENTS.md"
series_before=$(snapshot "$series")
episode "$work/edited/$own_init"; ok "same version, edited, not installed: refused" 'still && [[ $out == *"cannot prove"* ]]'
episode "$repo/$own_init"; ok "even an unedited kit folder: refused" 'still && [[ $out == *"Use the installed version"* ]]'
pin="$series/mangaloft-kit.json"; cp "$pin" "$work/pin.json"
for change in 'del(.recordFormat)' '.recordFormat=2' '.recordFormat="1"' '.recordFormat=true' 'del(.sha256)' '.sha256="x"' 'del(.id)' '.version=1' '[.]'; do
	/usr/bin/jq "$change" "$work/pin.json" > "$pin"; series_before=$(snapshot "$series")
	episode "$init"; ok "record with $change: refused" 'still && [[ $out == *"kit record"* ]]'
done
print "not json" > "$pin"; series_before=$(snapshot "$series"); episode "$init"; ok "unreadable record: refused" 'still && [[ $out == *unreadable* ]]'
/usr/bin/jq '.sha256=("0"*64)' "$work/pin.json" > "$pin"; series_before=$(snapshot "$series")
episode "$init"; ok "another digest: refused" 'still && [[ $out == *"different contents"* ]]'
cp "$work/pin.json" "$pin"
chmod u+w "$root/AGENTS.md"; cp "$root/AGENTS.md" "$work/agents.md"; print "tampered" >> "$root/AGENTS.md"; series_before=$(snapshot "$series")
episode "$init"; ok "installed kit edited afterwards: refused" 'still && [[ $out == *"is changed"* ]]'
run "$python" "$init" --out "$space/new" --title new $card; ok "and starts no new series" '[[ $code != 0 && ! -e "$space/new" ]]'
chmod u+w "$root/kit.json"; cp "$root/kit.json" "$work/kit.json"; print broken > "$root/kit.json"; run "$own" list --json
ok "a damaged kit is still listed, as changed" '[[ $code == 0 && $(field ".kits[0].state") == changed ]]'
cat "$work/kit.json" > "$root/kit.json"; cat "$work/agents.md" > "$root/AGENTS.md"; chmod a-w "$root/kit.json" "$root/AGENTS.md"; before=$(snapshot "$root")
episode "$init"; ok "after the refusals, the right kit adds the episode" '[[ $code == 0 && -d "$series/episodes/ep003" ]]'

# ---- installed, but its record is missing
records="$HOME/.mangaloft/kits/mangaloft-production/.records"; record="$records/$version.json"
for lost in file folder; do
	[[ $lost == file ]] && rm "$record" || rm -r "$records"
	run "$own" list --json; ok "record $lost lost: unfinished" '[[ $(field ".kits[0].state") == unfinished ]]'
	run "$python" "$init" --out "$space/repaired $lost" --title r $card
	ok "record $lost lost: no new series" '[[ $code != 0 && $out == *"not finished"* && ! -e "$space/repaired $lost" ]]'
	run "$python" "$init" --adopt "$space/伝説の 剣/episodes/ep001" --out "$space/repaired $lost"
	ok "record $lost lost: no adoption" '[[ $code != 0 && ! -e "$space/repaired $lost" ]]'
	series_before=$(snapshot "$series"); episode "$init"; ok "record $lost lost: no episode" 'still'
	run "$own" install "$repo"; ok "record $lost lost: repair asks" '[[ $code == 3 && ! -e "$record" ]]'
	run "$own" install "$repo" --trust "$(trust)"; ok "record $lost lost: repaired" '[[ $code == 0 && $("$own" list --json | /usr/bin/jq -r ".kits[0].state") == ok ]]'
	run "$python" "$init" --out "$space/repaired $lost" --title r $card
	ok "record $lost lost: then a pinned series" '[[ $code == 0 && $(/usr/bin/jq -r .sha256 "$space/repaired $lost/mangaloft-kit.json") == ${digest#sha256:} ]]'
done
/usr/bin/jq '.sha256="0"' "$record" > "$work/wrong.json"; cat "$work/wrong.json" > "$record"
run "$own" install "$repo"; ok "record with another digest: repair asks" '[[ $code == 3 ]]'
run "$own" install "$repo" --trust "$(trust)"; ok "and repairs it" '[[ $code == 0 && $("$own" list --json | /usr/bin/jq -r ".kits[0].state") == ok ]]'
before=$(snapshot "$root")

# ---- an update leaves the pinned version alone
cp -R "$work/zip/MangaLoft Production Kit" "$work/newer"
/usr/bin/jq '.version="9.0.0"' "$repo/kit.json" > "$work/newer/kit.json"; print "new rule" >> "$work/newer/AGENTS.md"
agree "$work/newer"
ok "newer becomes current" '[[ $code == 0 && $(readlink "$HOME/.mangaloft/kits/mangaloft-production/current") == 9.0.0 ]]'
ok "old version untouched" '[[ $(snapshot "$root") == $before ]]'
run "$python" "$init" --series "$space/伝説の 剣" --add-episode --pages 1
ok "pinned version still serves its series" '[[ $code == 0 ]]'
run "$python" "$HOME/.mangaloft/kits/mangaloft-production/9.0.0/.agents/skills/mangaloft-production/scripts/init_project.py" --series "$space/伝説の 剣" --add-episode --pages 1
ok "the newer one refuses that series" '[[ $code != 0 && $out == *"pinned to"* && ! -e "$space/伝説の 剣/episodes/ep005" ]]'
chmod -R u+w "$root"; rm -rf "$root"; run "$own" list --json
ok "missing pinned version is not listed" '[[ $(field ".kits|map(.version)|join(\" \")") == 9.0.0 ]]'
agree "$repo"
ok "putting the old version back does not make it current" '[[ $code == 0 && $(readlink "$HOME/.mangaloft/kits/mangaloft-production/current") == 9.0.0 && -d "$root" ]]'

# ---- two kits, and one claiming the other's id
make_kit "$work/other" other-kit 1.0.0 one
agree "$work/other"
ok "second kit installs, one starter" '[[ $code == 0 && $(ls "$HOME/.agents/skills") == mangaloft-production ]]'
ok "default stays" '[[ $(cat "$HOME/.mangaloft/default") == mangaloft-production ]]'
run "$own" install "$work/other" --default
ok "default can be changed" '[[ $(cat "$HOME/.mangaloft/default") == other-kit ]]'
make_kit "$work/other" other-kit 1.0.1 changed; before=$(snapshot "$HOME/.mangaloft")
run "$own" install "$work/other"
ok "same folder, new contents: asks again" '[[ $code == 3 && $out == *"Installed now: other-kit 1.0.0"* && $out != *DIFFERENT* && $(snapshot "$HOME/.mangaloft") == $before ]]'
make_kit "$work/zipped" zip-kit 1.0.0 a; (cd "$work/zipped" && zip -qr "$work/same.zip" .); agree "$work/same.zip"
ok "a ZIP installs" '[[ $code == 0 ]]'
make_kit "$work/zipped" zip-kit 1.1.0 b; rm "$work/same.zip"; (cd "$work/zipped" && zip -qr "$work/same.zip" .); run "$own" install "$work/same.zip"
ok "another ZIP at the same path: asks again" '[[ $code == 3 && $(readlink "$HOME/.mangaloft/kits/zip-kit/current") == 1.0.0 ]]'
agree "$work/same.zip"; ok "and installs after a new yes" '[[ $code == 0 && $(readlink "$HOME/.mangaloft/kits/zip-kit/current") == 1.1.0 ]]'
make_kit "$work/other" other-kit 1.0.0 one
make_kit "$work/impostor" other-kit 1.0.0 two; before=$(snapshot "$HOME/.mangaloft")
agree "$work/impostor"
ok "same id and version, other contents: refused" '[[ $code == 1 && $(snapshot "$HOME/.mangaloft") == $before ]]'
make_kit "$work/impostor" other-kit 2.0.0 two
run "$kit" install "$work/impostor"
ok "same id, other source: asks and changes nothing" '[[ $code == 3 && $out == *"DIFFERENT source"* && $(snapshot "$HOME/.mangaloft") == $before ]]'

# ---- version order: each pair both ways round
expect_current() { # id, first, second, current afterwards
	for v in $2 $3; do rm -rf "$work/order"; make_kit "$work/order" $1 $v "text $v"; agree "$work/order"; done
	ok "$2 then $3: current is $4" '[[ $(readlink "$HOME/.mangaloft/kits/'$1'/current") == '$4' ]]'
}
n=0
while read low high; do
	((n++)); expect_current "order-$n-up" $low $high $high; expect_current "order-$n-down" $high $low $high
done <<'PAIRS'
0.3.0-1 0.3.0-alpha
0.3.0-dev.2 0.3.0-dev.10
0.3.0-dev.1 0.3.0-dev.beta
0.3.0-dev 0.3.0-dev.1
0.3.0-rc1 0.3.0
0.3.0 0.3.1-dev.1
PAIRS

# ---- interrupted before, and just after, the version switch
make_kit "$work/other" other-kit 1.1.0 newer
for spot in 'symlink($version, $temp)' 'rename($temp, "$KITS'; do
	"$python" - "$repo/installer/mangaloft-kit" "$work/tool/broken" "$spot" <<'PY'
import sys
s = open(sys.argv[1]).read(); assert s.count(sys.argv[3]) == 1
open(sys.argv[2], "w").write(s.replace(sys.argv[3], "kill('KILL', $$) && " + sys.argv[3]))
PY
	run /usr/bin/perl "$work/tool/broken" install "$work/other"
	ok "killed at the switch: previous version stays current" '[[ $code != 0 && $(readlink "$HOME/.mangaloft/kits/other-kit/current") == 1.0.0 ]]'
	run "$own" list; ok "and list still works" '[[ $code == 0 ]]'
done
"$python" - "$repo/installer/mangaloft-kit" "$work/tool/broken" <<'PY'
import sys
s = open(sys.argv[1]).read(); spot = 'rename($stage, "$base'; assert s.count(spot) == 1
open(sys.argv[2], "w").write(s.replace(spot, "kill('KILL', $$) && " + spot))
PY
make_kit "$work/other" other-kit 1.2.0 newest
run /usr/bin/perl "$work/tool/broken" install "$work/other"
ok "killed while copying: version not there" '[[ $code != 0 && ! -e "$HOME/.mangaloft/kits/other-kit/1.2.0" ]]'
agree "$work/other"
ok "the next run finishes and cleans up" '[[ $code == 0 && $(readlink "$HOME/.mangaloft/kits/other-kit/current") == 1.2.0 && -z $(ls -d "$HOME/.mangaloft/kits/other-kit/".stage.* 2>/dev/null) ]]'

# ---- an existing skill of the same name
for kind in folder link codex; do
	fresh "skill-$kind"
	case $kind in
		folder) mkdir -p "$HOME/.agents/skills/mangaloft-production"; print mine > "$HOME/.agents/skills/mangaloft-production/SKILL.md" ;;
		link) mkdir -p "$HOME/.agents/skills"; mkdir "$HOME/older kit"; print older > "$HOME/older kit/SKILL.md"; ln -s "$HOME/older kit" "$HOME/.agents/skills/mangaloft-production" ;;
		codex) mkdir -p "$HOME/.codex/skills/mangaloft-production" ;;
	esac
	before=$(snapshot "$HOME"); agree "$repo"
	ok "existing skill ($kind) is left alone" '[[ $code == 1 && $(snapshot "$HOME") == $before && ! -e "$HOME/.mangaloft" ]]'
done
fresh edited; agree "$repo"; print "my note" >> "$HOME/.agents/skills/mangaloft-production/SKILL.md"
run "$own" install "$repo"; ok "an edited starter is left alone" '[[ $code == 1 && $(tail -1 "$HOME/.agents/skills/mangaloft-production/SKILL.md") == "my note" ]]'

fresh newer; agree "$repo"
mkdir -p "$work/v2"; cp -R "$repo/installer/starter" "$work/v2/"; print "second edition" >> "$work/v2/starter/SKILL.md"
sed 's/^our $TOOL_VERSION = .*/our $TOOL_VERSION = 99;/' "$repo/installer/mangaloft-kit" > "$work/v2/mangaloft-kit"
run /usr/bin/perl "$work/v2/mangaloft-kit" install "$repo"
ok "a newer tool replaces itself and the starter" '[[ $code == 0 && $(tail -1 "$HOME/.agents/skills/mangaloft-production/SKILL.md") == "second edition" ]] && grep -q "VERSION = 99;" "$own"'
run "$kit" install "$repo"
ok "an older one does not" '[[ $code == 0 && $(tail -1 "$HOME/.agents/skills/mangaloft-production/SKILL.md") == "second edition" ]] && grep -q "VERSION = 99;" "$own"'
own="$repo/installer/mangaloft-kit"

# ---- the printed command can be pasted as it is
fresh "it's"; mkdir "$HOME/a tool"; cp -R "$repo/installer/." "$HOME/a tool/"
make_kit "$HOME/Someone's \$kit" quoted-kit 1.0.0 x; make_kit "$work/first" first-kit 1.0.0 x; agree "$work/first"
run "$HOME/a tool/mangaloft-kit" install "$HOME/Someone's \$kit" --default
printed=$(print -r -- "$out" | sed -n 's/^  \(.* --trust .*\)/\1/p')
ok "it names the tool and keeps --default" '[[ $code == 3 && $printed == *"a tool/mangaloft-kit"* && $printed == *" --default" ]]'
(cd / && eval "$printed") > /dev/null 2>&1
ok "and works" '[[ $(cat "$HOME/.mangaloft/default") == quoted-kit ]]'
own="$HOME/.mangaloft/bin/mangaloft-kit"

# ---- the connection
print '{"enabled":true,"transport":{"url":"http://127.0.0.1:47615/mcp"}}' > "$FAKE_CODEX"
run "$own" list --connection; ok "matching connection" '[[ $out == *"Connection: ok"* ]]'
print '{"enabled":true,"transport":{"url":"http://user:secret@127.0.0.1:5000/mcp?key=secret"}}' > "$FAKE_CODEX"
run "$own" list --connection; ok "other address: a decision, no key shown" '[[ $out == *"Connection: different"* && $out == *"Ask the artist"* && $out != *secret* ]]'
print '{"enabled":false,"transport":{"url":"http://127.0.0.1:47615/mcp"}}' > "$FAKE_CODEX"
run "$own" list --connection; ok "turned off: a decision" '[[ $out == *"Connection: different"* ]]'
rm "$FAKE_CODEX"; PATH=/usr/bin:/bin run "$own" list --connection; ok "no codex command" '[[ $out == *"Connection: unknown"* ]]'

# ---- bad kits
fresh bad
refused() { run "$kit" install "$2"; ok "refused: $1" '[[ $code == 1 && $out == *"'$3'"* && -z $(ls -A "$HOME") ]]'; }
bad() { rm -rf "$work/bad"; make_kit "$work/bad" bad-kit 1.0.0 x; }
bad; ln -s /etc/hosts "$work/bad/docs/hosts"; refused "symbolic link" "$work/bad" "links are not allowed"
bad; ln "$work/bad/docs/start.md" "$work/bad/docs/again.md"; refused "hard link" "$work/bad" "links are not allowed"
bad; mkfifo "$work/bad/docs/pipe"; refused "pipe" "$work/bad" "only plain files"
bad; rm "$work/bad/docs/start.md"; refused "missing entry" "$work/bad" "entry"
for id in current ../up Bad; do bad; sed -i '' "s|bad-kit\",\"name|$id\",\"name|" "$work/bad/kit.json"; refused "id $id" "$work/bad" "id must be"; done
for v in current 1.0 01.0.0 1.0.0/..; do bad; sed -i '' "s|1.0.0|$v|" "$work/bad/kit.json"; refused "version $v" "$work/bad" "version must"; done
bad; sed -i '' 's|"kitFormat":1,||' "$work/bad/kit.json"; refused "0.1.0-style manifest" "$work/bad" "older than the installer"
bad; sed -i '' 's|"kitFormat":1|"kitFormat":2|' "$work/bad/kit.json"; refused "future format" "$work/bad" "newer mangaloft-kit"
"$python" - "$work" <<'PY'
import json, stat, struct, sys, zipfile
work = sys.argv[1]
manifest = json.dumps(dict(kitFormat=1, id="bad-kit", name="n", version="1.0.0", author="a", license="l", entry="s.md"))
def make(name, extra=(), method=zipfile.ZIP_DEFLATED):
    with zipfile.ZipFile(f"{work}/{name}.zip", "w", method) as z:
        z.writestr("kit.json", manifest); z.writestr("s.md", "start")
        for item, data in extra: z.writestr(item, data)
def info(name, mode):
    i = zipfile.ZipInfo(name); i.create_system = 3; i.external_attr = mode << 16; return i
make("good")
make("up", [("../evil", "x")]); make("inner", [("docs/../../evil", "x")]); make("absolute", [("/tmp/evil", "x")])
make("backslash", [("..\\evil", "x")]); make("link", [(info("l", stat.S_IFLNK | 0o777), "/etc/hosts")])
make("hiddenlink", [(info(".x", stat.S_IFLNK | 0o777), "/etc/hosts")])
make("case", [("S.md", "x")]); make("accent", [("caf\u00e9", "x"), ("cafe\u0301", "x")])
make("folders", [("docs/a", "x"), ("Docs/b", "x")]); make("clash", [("s.md/x", "x")])
make("many", [(f"f{i}", "") for i in range(4100)])
make("bomb", [("big", b"\0" * (130 * 1024 * 1024))])
data = bytearray(open(f"{work}/good.zip", "rb").read())
make("liar", [("big", b"\0" * 5_000_000)])
liar = bytearray(open(f"{work}/liar.zip", "rb").read())
at = liar.rindex(b"PK\x01\x02"); liar[at + 24:at + 28] = struct.pack("<I", 10); open(f"{work}/liar.zip", "wb").write(liar)
at = data.index(b"start") if b"start" in data else data.index(b"s.md") + 5; data[at] ^= 0xFF
open(f"{work}/damaged.zip", "wb").write(data); open(f"{work}/cut.zip", "wb").write(data[:100])
PY
run "$kit" install "$work/good.zip"; ok "a plain ZIP is offered" '[[ $code == 3 ]]'
for name in up inner absolute backslash; do refused "ZIP $name" "$work/$name.zip" "unsafe"; done
for name in link hiddenlink; do refused "ZIP $name" "$work/$name.zip" "links are not allowed"; done
for name in case accent folders clash; do refused "ZIP $name" "$work/$name.zip" "collide"; done
for name in damaged liar cut; do refused "ZIP $name" "$work/$name.zip" "damaged"; done
refused "ZIP many" "$work/many.zip" "too many"; refused "ZIP bomb" "$work/bomb.zip" "too large"
refused "another website" "https://example.com/kit.zip" "GitHub address"
refused "look-alike address" "https://github.com.example.com/a/b" "GitHub address"

# ---- GitHub, served from files
fresh github; kit="$work/tool/mangaloft-kit"
release() { # version, folder; served as the latest and by tag
	local base="https://github.com/someone/their-kit/releases/download/v$1/Kit.zip"
	(cd "$2" && rm -f "$work/r.zip" && zip -qr "$work/r.zip" .); serve "$base" "$work/r.zip"
	print "$(shasum -a 256 < "$work/r.zip" | cut -c1-64)  Kit.zip" > "$work/r.sum"; serve "$base.sha256" "$work/r.sum"
	print "{\"tag_name\":\"v$1\",\"assets\":[{\"browser_download_url\":\"$base\"},{\"browser_download_url\":\"$base.sha256\"}]}" > "$work/r.json"
	for w in latest "tags/v$1"; do serve "https://api.github.com/repos/someone/their-kit/releases/$w" "$work/r.json"; done
}
make_kit "$work/their" their-kit 1.0.0 one; release 1.0.0 "$work/their"
agree https://github.com/someone/their-kit
ok "GitHub install" '[[ $code == 0 && $(readlink "$HOME/.mangaloft/kits/their-kit/current") == 1.0.0 ]]'
run "$kit" update; ok "up to date" '[[ $code == 0 && $out == *"up to date"* ]]'
make_kit "$work/their" their-kit 1.10.0 two; release 1.10.0 "$work/their"
before=$(snapshot "$HOME/.mangaloft/kits"); run "$kit" update their-kit
ok "third-party update asks again" '[[ $code == 3 && $out == *"Installed now: their-kit 1.0.0"* && $out == *"releases/tag/v1.10.0"* && $(snapshot "$HOME/.mangaloft/kits") == $before ]]'
run "$kit" install https://github.com/someone/their-kit/releases/tag/v1.10.0 --trust "$(trust)"
ok "and installs after a new yes" '[[ $code == 0 && $(readlink "$HOME/.mangaloft/kits/their-kit/current") == 1.10.0 && -d "$HOME/.mangaloft/kits/their-kit/1.0.0" ]]'
make_kit "$work/their" their-kit 1.9.0 old; release 1.9.0 "$work/their"
run "$kit" update; ok "1.9.0 is not newer than 1.10.0" '[[ $out == *"up to date"* ]]'
make_kit "$work/their" their-kit 2.0.0 three; release 2.0.0 "$work/their"
print "$(print x | shasum -a 256 | cut -c1-64)  Kit.zip" > "$work/r.sum"; serve "https://github.com/someone/their-kit/releases/download/v2.0.0/Kit.zip.sha256" "$work/r.sum"
run "$kit" update; ok "wrong checksum: nothing installed" '[[ $code == 1 && $out == *checksum* && ! -e "$HOME/.mangaloft/kits/their-kit/2.0.0" ]]'
make_kit "$work/their" their-kit 3.0.0 x; release 3.1.0 "$work/their"
run "$kit" update; ok "tag and version differ: refused" '[[ $code == 1 && $out == *"does not match"* ]]'
make_kit "$work/their" stolen-id 4.0.0 x; release 4.0.0 "$work/their"
run "$kit" update; ok "another kit at the same address: refused" '[[ $code == 1 && ! -e "$HOME/.mangaloft/kits/stolen-id" ]]'
sed 's|^my $OFFICIAL = .*|my $OFFICIAL = "https://github.com/someone/their-kit";|' "$work/tool/mangaloft-kit" > "$work/tool/official"
make_kit "$work/their" their-kit 5.0.0 five; release 5.0.0 "$work/their"
run /usr/bin/perl "$work/tool/official" update their-kit
ok "MangaLoft's own address: an asked-for update goes ahead" '[[ $code == 0 && $(readlink "$HOME/.mangaloft/kits/their-kit/current") == 5.0.0 ]]'
official() { run /usr/bin/perl "$work/tool/official" install https://github.com/someone/their-kit "$@"; }
record="$HOME/.mangaloft/kits/their-kit/.records/5.0.0.json"
for damage in 'another digest' missing; do
	[[ $damage == missing ]] && rm "$record" || { /usr/bin/jq '.sha256="0"' "$record" > "$work/wrong.json"; cat "$work/wrong.json" > "$record"; }
	before=$(snapshot "$HOME/.mangaloft"); official
	ok "official kit, record $damage: repair asks" '[[ $code == 3 && $(snapshot "$HOME/.mangaloft") == $before ]]'
	official --trust "$(trust)"; ok "official kit, record $damage: repaired after a yes" '[[ $code == 0 && $("$kit" list --json | /usr/bin/jq -r ".kits|map(.state)|unique|join(\" \")") == ok ]]'
	official; ok "official kit, record $damage: then nothing to ask" '[[ $code == 0 ]]'
done
make_kit "$work/their" their-kit 5.1.0 six; release 5.1.0 "$work/their"
run /usr/bin/perl "$work/tool/official" update; ok "official update still needs no second yes" '[[ $code == 0 && $(readlink "$HOME/.mangaloft/kits/their-kit/current") == 5.1.0 ]]'
fresh official; run /usr/bin/perl "$work/tool/official" install https://github.com/someone/their-kit
ok "but its first install asks" '[[ $code == 3 ]]'
agree "$work/their"; kit="$work/tool/mangaloft-kit"; run "$kit" install https://github.com/someone/their-kit
ok "a change of update source is announced" '[[ $out == *"will come from github.com/someone/their-kit. Each new version will require your approval."* ]]'
run "$kit" install https://github.com/someone/their-kit; ok "once" '[[ $code == 0 && $out != *"Future updates"* ]]'
ok "same contents from GitHub: updates now come from there" '[[ $code == 0 && $("$kit" list --json | /usr/bin/jq -r ".kits[0].kind") == github ]]'
rm "$work/web/"*; before=$(snapshot "$HOME"); run "$kit" update
ok "offline: says so, changes nothing" '[[ $code == 1 && $out == *network* && $(snapshot "$HOME") == $before ]]'

# ---- open_mangaloft.py: never a second MangaLoft
fresh open
apps="$work/apps 漫画"; state="$work/running"; opens="$work/opens"
for app in Store Xcode; do
	mkdir -p "$apps/$app/MangaLoft.app/Contents"
	print '<?xml version="1.0"?><plist version="1.0"><dict><key>CFBundleShortVersionString</key><string>1.4.0</string><key>CFBundleVersion</key><string>49</string></dict></plist>' > "$apps/$app/MangaLoft.app/Contents/Info.plist"
done
store="$apps/Store/MangaLoft.app"; xcode="$apps/Xcode/MangaLoft.app"
export FAKE_STATE="$state" FAKE_OPENS="$opens"
# ps lists the state file; open starts the app it is given unless that same app is already running, as macOS does.
print '#!/bin/sh\n[ -z "$FAKE_PS_FAILS" ] || exit 1\necho "    1 /sbin/launchd"\necho "   77 /x/MangaLoft.app/Contents/PlugIns/A.appex/Contents/MacOS/QuickLookThumbnail"\ncat "$FAKE_STATE"' > "$work/fake/ps"
print '#!/bin/sh\necho "$*" >> "$FAKE_OPENS"\n[ -z "$FAKE_OPEN_FAILS" ] || exit 1\napp=${FAKE_OTHER:-$2}\ngrep -qF "$app/" "$FAKE_STATE" || echo "  900 $app/Contents/MacOS/MangaLoft" >> "$FAKE_STATE"' > "$work/fake/open"
chmod +x "$work/fake/ps" "$work/fake/open"
sed -e "s|^PS = .*|PS = \"$work/fake/ps\"|" -e "s|^OPEN = .*|OPEN = \"$work/fake/open\"|" -e "s|^DEFAULT_APP = .*|DEFAULT_APP = Path(\"$store\")|" \
	-e 's|^WAIT_SECONDS = .*|WAIT_SECONDS = 1|' -e 's|^SETTLE_SECONDS = .*|SETTLE_SECONDS = 0|' \
	"$repo/.agents/skills/mangaloft-production/scripts/open_mangaloft.py" > "$work/tool/open.py"
now() { : > "$state"; : > "$opens"; local n=100; for a; do print "  $n $a/Contents/MacOS/MangaLoft" >> "$state"; ((n++)); done; }
opening() { run "$python" "$work/tool/open.py" "$@"; }
doc="$HOME/雨宿り 一名-ep001.mangaloft"
now "$xcode"; opening --new "$doc"
ok "one running: the document opens in that copy" '[[ $code == 0 && -d $doc && $(cat "$opens") == "-a $xcode $doc" && $(wc -l < "$state") -eq 1 ]]'
now "$xcode"; opening --new "$doc"; ok "an existing document is never opened" '[[ $code == 1 && ! -s $opens ]]'
rmdir "$doc"; now; opening --new "$doc"
ok "none running: the one in Applications starts" '[[ $code == 0 && $(cat "$opens") == "-a $store $doc" && $out == *"Allow AI agents to connect"* ]]'
rmdir "$doc"; now "$xcode" "$store"; opening --new "$doc"
ok "two running: nothing created or opened, both named" '[[ $code == 1 && ! -e $doc && ! -s $opens && $out == *"$xcode"* && $out == *"$store"* ]]'
opening --check; ok "--check reports two" '[[ $code == 1 && ! -s $opens ]]'
now "$xcode"; opening --new "$doc" --app "$store"
ok "another copy than the one asked for is running: refused" '[[ $code == 1 && ! -e $doc && ! -s $opens ]]'
now; opening --new "$doc" --app "$xcode"; ok "none running: the copy the artist named starts" '[[ $code == 0 && $(cat "$opens") == "-a $xcode $doc" ]]'
rmdir "$doc"; now "$xcode"; FAKE_OTHER="$store" opening --new "$doc"
ok "a second copy started anyway: said, exit 1" '[[ $code == 1 && $out == *"second MangaLoft started"* ]]'
rmdir "$doc"; now; FAKE_OTHER="$xcode" opening --new "$doc"
ok "a different copy started: said, exit 1" '[[ $code == 1 && $out == *"different MangaLoft"* ]]'
rmdir "$doc"; now "$xcode"; FAKE_OPEN_FAILS=1 opening --new "$doc"
ok "open failed: the empty folder is taken back" '[[ $code == 1 && ! -e $doc ]]'
now; FAKE_PS_FAILS=1 opening --new "$doc"; ok "cannot see what runs: nothing opened" '[[ $code == 1 && ! -e $doc && ! -s $opens ]]'
now "$xcode"; opening; ok "start: one is already running" '[[ $code == 0 && ! -s $opens ]]'
now; opening; ok "start: none is running" '[[ $code == 0 && $(cat "$opens") == "-a $store" ]]'
now; opening --check; ok "--check starts nothing" '[[ $code == 0 && ! -s $opens && $out == *"not running"* ]]'
now; opening --new "$HOME/notes"; ok "only a .mangaloft path" '[[ $code == 1 && ! -e $HOME/notes && ! -s $opens ]]'

# Never inside another document, directly, deeper, through a link, or when that document lost its extension.
outer="$HOME/Outer.mangaloft"; mkdir -p "$outer/pages/one"; ln -s "$outer/pages" "$HOME/link"
mkdir -p "$HOME/Renamed/pages"; print '{"documentUUID":"X"}' > "$HOME/Renamed/info.json"; mkdir -p "$HOME/UPPER.MANGALOFT"
for place in "$outer" "$outer/pages/one" "$HOME/link" "$HOME/link/one" "$HOME/Renamed" "$HOME/UPPER.MANGALOFT"; do
	now "$xcode"; opening --new "$place/Nested.mangaloft"
	ok "not inside another document: ${place#$HOME/}" '[[ $code == 1 && ! -e "$place/Nested.mangaloft" && ! -s $opens && $out == *"inside another"* ]]'
done
mkdir -p "$HOME/.mangaloft/somewhere"; now "$xcode"; opening --new "$HOME/.mangaloft/somewhere/A.mangaloft"
ok "the folder named .mangaloft is not a document" '[[ $code == 0 && -s $opens ]]'
mkdir -p "$HOME/Site/pages"; print '{}' > "$HOME/Site/info.json"; now "$xcode"; opening --new "$HOME/Site/A.mangaloft"
ok "an ordinary folder with info.json and pages is fine" '[[ $code == 0 && -d "$HOME/Site/A.mangaloft" ]]'
ln -s "$work" "$HOME/plain"; now "$xcode"; opening --new "$HOME/plain/B.mangaloft"
ok "a link to an ordinary folder is fine" '[[ $code == 0 && -d "$work/B.mangaloft" ]]'

# ---- from the kit and starter before this one: tool 1, 0.2.0-dev.2
fresh upgrade
mkdir -p "$work/old"; (cd "$repo" && tar --exclude .git --exclude Productions -cf - .) | tar -xf - -C "$work/old"
sed -i '' 's/^our $TOOL_VERSION = .*/our $TOOL_VERSION = 1;/' "$work/old/installer/mangaloft-kit"
sed -i '' 's/^  "version": .*/  "version": "0.2.0-dev.2",/' "$work/old/kit.json"
print "old starter" >> "$work/old/installer/starter/SKILL.md"
kit="$work/old/installer/mangaloft-kit"; agree "$work/old"
ok "premise: the old tool, kit and starter" '[[ $code == 0 && $(tail -1 "$HOME/.agents/skills/mangaloft-production/SKILL.md") == "old starter" ]] && grep -q "^our .TOOL_VERSION = 1;" "$own"'
init() { run "$python" "$HOME/.mangaloft/kits/mangaloft-production/$1/.agents/skills/mangaloft-production/scripts/init_project.py" "${@:2}"; }
settings=(--pages 1 --direction RTL --binding rightToLeft --language ja --paper "B5 Doujinshi" --color-mode grayscale --lettering vertical --output screen --rows 3 --dialogue-pt 12 --dialogue-pitch 1.0 --style-route undecided)
init 0.2.0-dev.2 --out "$HOME/Series" --title Series "${settings[@]}"; pin=$(cat "$HOME/Series/mangaloft-kit.json")
version=$(/usr/bin/jq -r .version "$repo/kit.json")
kit="$repo/installer/mangaloft-kit"; agree "$repo"
ok "the new kit installs beside the old one" '[[ $code == 0 && $("$own" list --json | /usr/bin/jq -r "[.kits[]|.version+\" \"+.state]|join(\"\n\")" | sort) == "$(print -l "0.2.0-dev.2 ok" "$version ok" | sort)" && $(readlink "$HOME/.mangaloft/kits/mangaloft-production/current") == $version ]]'
ok "the tool and the starter are the new ones" 'cmp -s "$own" "$repo/installer/mangaloft-kit" && cmp -s "$HOME/.agents/skills/mangaloft-production/SKILL.md" "$repo/installer/starter/SKILL.md"'
ok "the starter carries the connection rules" 'grep -q "Silence is not permission" "$HOME/.agents/skills/mangaloft-production/SKILL.md" && grep -q "create_document. is temporary" "$HOME/.agents/skills/mangaloft-production/SKILL.md"'
ok "an existing series stays on the old kit" '[[ $pin == *0.2.0-dev.2* && $(cat "$HOME/Series/mangaloft-kit.json") == $pin ]]'

wait $hung
ok "a codex that hangs is given up after 20 seconds" '[[ $(<"$work/hung/out") == *"Connection: unknown"*"did not answer"* && $(<"$work/hung/seconds") -lt 35 ]]'
ok "the kit repository itself is unchanged" '[[ $(snapshot "$repo") == $repo_before ]]'
print "$passed passed, $failed failed"
[[ $failed == 0 ]]
