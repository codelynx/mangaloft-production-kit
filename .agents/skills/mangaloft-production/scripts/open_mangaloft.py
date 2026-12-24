#!/usr/bin/env python3
"""Start MangaLoft, or open an episode's new, EMPTY document, in the copy that is already running.

    open_mangaloft.py --check             say which MangaLoft is running; change nothing
    open_mangaloft.py                     start MangaLoft if none is running
    open_mangaloft.py --new <path>        create <path> (a .mangaloft folder that must not exist yet) and open it

A Mac can hold several MangaLofts (an App Store copy, a TestFlight copy, a build from Xcode). `open` treats each as its
own app and would start a second one, while the agent interface keeps answering from the first. So:
    one running    the document opens in that exact copy
    none running   /Applications/MangaLoft.app starts, or the copy named with --app
    two or more    nothing is created or opened; the artist quits all but one
MangaLoft can still be started by someone else between the check and the opening. It looks again afterwards and reports
a second or different copy.
Exit codes: 0 done, 1 refused or failed (the message says what to tell the artist).
"""
import argparse
import plistlib
import subprocess
import sys
import time
from pathlib import Path

PS = "/bin/ps"
OPEN = "/usr/bin/open"
DEFAULT_APP = Path("/Applications/MangaLoft.app")
WAIT_SECONDS = 15
SETTLE_SECONDS = 2
EXECUTABLE = "/Contents/MacOS/MangaLoft"
SWITCH = ("Ask the artist to turn on MangaLoft > Settings > AI Agents > Allow AI agents to connect: it is off after every "
          "launch. The address normally stays the same.")


def stop(message):
    sys.exit(f"open_mangaloft: {message}")


def running():
    """[(process id, app folder)] of every MangaLoft that is running."""
    try:
        result = subprocess.run([PS, "-axo", "pid=,comm="], capture_output=True, text=True, errors="replace")
    except OSError as error:
        stop(f"cannot see which apps are running ({error}); nothing was opened. Ask the artist to open MangaLoft.")
    if result.returncode != 0 or not result.stdout.strip():
        stop("cannot see which apps are running (a sandbox may block it); nothing was opened. Run this again with "
             "permission, or ask the artist to do it in MangaLoft.")
    found = []
    for line in result.stdout.splitlines():
        pid, _, command = line.strip().partition(" ")
        command = command.strip()
        if command.endswith(".app" + EXECUTABLE):
            found.append((int(pid), Path(command[:-len(EXECUTABLE)])))
    return found


def describe(app):
    try:
        info = plistlib.loads((app / "Contents/Info.plist").read_bytes())
        return f"MangaLoft {info['CFBundleShortVersionString']} ({info['CFBundleVersion']}), {app}"
    except (OSError, ValueError, KeyError, plistlib.InvalidFileException):
        return f"MangaLoft (version unknown), {app}"


def listing(copies):
    return "\n".join(f"  {describe(app)}, process {pid}" for pid, app in copies)


def enclosing_document(path):
    """The MangaLoft document `path` would land in, through any links, or None. A document is a folder named
    `*.mangaloft`, or one holding a document's own files under another name. The kits' folder, `~/.mangaloft`, is not one."""
    for folder in (path.parent.resolve() / path.name).parents:
        name = folder.name.lower()
        if name.endswith(".mangaloft") and name != ".mangaloft":
            return folder
        try:
            if (folder / "pages").is_dir() and b'"documentUUID"' in (folder / "info.json").read_bytes():
                return folder
        except OSError:
            pass    # no readable info.json: not a document
    return None


def same(first, second):
    return first.resolve() == second.resolve()


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    what = parser.add_mutually_exclusive_group()
    what.add_argument("--check", action="store_true", help="only say what is running")
    what.add_argument("--new", metavar="PATH", help="the new document to create and open")
    parser.add_argument("--app", type=Path, help="the MangaLoft.app the artist wants to use")
    args = parser.parse_args()

    copies = running()
    if len(copies) > 1:
        stop(f"{len(copies)} copies of MangaLoft are running; nothing was opened. Ask the artist which one to keep, and to "
             f"quit the others:\n{listing(copies)}")
    if args.check:
        print(f"Running:\n{listing(copies)}" if copies else "MangaLoft is not running.")
        return
    if copies and args.app and not same(copies[0][1], args.app):
        stop(f"another copy is already running; nothing was opened. Ask the artist to quit it first, or to use it:\n{listing(copies)}")
    if copies and not args.new:
        print(f"Already running, nothing started:\n{listing(copies)}")
        return
    app = copies[0][1] if copies else args.app or DEFAULT_APP
    if not (app / "Contents/Info.plist").is_file():
        stop(f"no MangaLoft at {app}; nothing was opened. Ask the artist where it is and pass --app.")

    document = None
    if args.new:
        document = Path(args.new).absolute()
        if document.suffix != ".mangaloft":
            stop(f"{document} is not a .mangaloft path")
        outer = enclosing_document(document)
        if outer:
            stop(f"{document} would be inside another MangaLoft document, {outer}; nothing was created. Choose a folder "
                 "outside it.")
        try:
            document.mkdir()
        except FileExistsError:
            stop(f"{document} already exists; it was not opened. Ask the artist to open it with File > Open.")
        except OSError as error:
            stop(f"cannot create {document} ({error})")

    opened = subprocess.run([OPEN, "-a", str(app)] + ([str(document)] if document else []), capture_output=True, text=True)
    if opened.returncode != 0:
        left = ""
        if document:
            try:
                document.rmdir()    # only ever removes the empty folder made above
            except OSError:
                left = f" {document} was left in place."
        stop(f"MangaLoft did not open ({opened.stderr.strip() or opened.returncode}).{left} Ask the artist to open it.")

    # Look again: what `open` really did matters more than what it was asked to do.
    deadline = time.monotonic() + WAIT_SECONDS
    time.sleep(SETTLE_SECONDS)
    now = running()
    while not now and time.monotonic() < deadline:
        time.sleep(0.5)
        now = running()
    if len(now) > 1:
        stop(f"a second MangaLoft started. Do not write to any document. Ask the artist which copy to keep, and to quit the "
             f"other:\n{listing(now)}")
    if not now:
        stop("MangaLoft did not start. Ask the artist to open it.")
    if not same(now[0][1], app) or (copies and now[0][0] != copies[0][0]):
        stop(f"a different MangaLoft is running than expected. Check with the artist before writing:\n{listing(now)}")

    print(f"{'Opened in the running copy' if copies else 'Started'}:\n{listing(now)}")
    if document:
        print(f"New document: {document}\nBefore writing, match it in list_documents by title and path.")
    if not copies:
        print(SWITCH)


if __name__ == "__main__":
    main()
