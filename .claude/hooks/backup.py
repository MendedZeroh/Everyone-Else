"""Keeps the latest copies of story/ as zip files in "Story backups/", so a save that went wrong can be undone.

The turn hook makes one each time the user records a scene: the scene itself is saved by then, and the narrator hasn't
rewritten anything yet. To go back to one, set the present story folder aside and unpack the zip in the game's folder.
"""
import os, re, time, zipfile

from shared import ROOT, STORY

BACKUPS = os.path.join(ROOT, "Story backups")
KEEP = 10
MADE_HERE = re.compile(r"^Story \d{4}-\d\d-\d\d \d\d-\d\d-\d\d\.zip$")  # nothing else in that folder is ever touched
FAILED = ["The backup of the story folder couldn't be made this time. Say so in one line after the list."]


def patiently(do):
    """Windows: a file that's being written or scanned at this very moment can't be opened. Try again for 2 seconds."""
    for attempt in range(40):
        try:
            return do()
        except PermissionError:
            if attempt == 39:
                raise
            time.sleep(0.05)


def make():
    """Copies story/ into a new zip, checks it, and removes the oldest copies. Any trouble raises an error."""
    os.makedirs(BACKUPS, exist_ok=True)
    path = os.path.join(BACKUPS, time.strftime("Story %Y-%m-%d %H-%M-%S.zip"))
    files = [os.path.join(folder, name) for folder, _, names in os.walk(STORY) for name in sorted(names) if not name.endswith(".tmp")]
    if not files:
        raise OSError("there's nothing in story/ to copy")
    unfinished = f"{path}.{os.getpid()}.tmp"
    try:
        with zipfile.ZipFile(unfinished, "w", zipfile.ZIP_DEFLATED, strict_timestamps=False) as z:
            for file in files:
                patiently(lambda: z.write(file, os.path.relpath(file, ROOT)))
        with zipfile.ZipFile(unfinished) as z:
            if z.testzip() or len(z.namelist()) != len(files):
                raise OSError("the copy isn't complete")
        patiently(lambda: os.replace(unfinished, path))
    finally:
        if os.path.exists(unfinished):
            os.remove(unfinished)
    for old in sorted(filter(MADE_HERE.match, os.listdir(BACKUPS)))[:-KEEP]:
        os.remove(os.path.join(BACKUPS, old))
    return []
