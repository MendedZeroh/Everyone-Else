"""The session-start hook (Claude Code's SessionStart). Runs when a conversation opens, and again after a long one has
been compressed.

It puts the game's memory straight into the conversation, so the story never depends on a summary:
  story/state.md, story/lore.md, story/writing.md, story/so-far.md, story/notebook.md, story/cast.md, the last
  INDEX_LINES lines of story/events/index.md, any pinned scene events from ((PIN ...)), and the last exchanges of a
  scene that hasn't been recorded yet, word for word. It also lists who has a sheet in characters/, and the
  texts in References/.
The past events that fit the first story message come along with that message (see turn.py). After a compression, they
come again from here.

Claude Code delivers at most 10,000 characters per hook, so the memory is cut into numbered parts, and the settings
(install.py writes them) run this script once per part:
    python session_start.py <part> <how many parts the settings run>
Every run works out the same parts and prints its own; a run with nothing left to print stays silent. Anything that
wouldn't fit even then is named in the last part, to be read by hand before the first reply.

A conversation that is resumed or forked already has its memory in it, so nothing is loaded twice.

Pipe-test it (part 1 of 14):
    echo '{"source":"startup","session_id":"test"}' | python -X utf8 .claude/hooks/session_start.py 1 14
"""
import json, os, re, sys, time

import scenes
from names import PLAYERS
from shared import (EVENTS, ROOM, ROOT, STORY, emit, for_session, list_events, load_counters, read, save_counters, set_for_session, size)

INDEX_LINES = 30  # how many of the latest index lines to load
STEP = 0.2        # seconds between parts: they all start at once, and Claude gets them in the order they finish
MARKER = "loaded by the session-start hook"  # how a resumed conversation shows it already has its memory
INDEX_ENTRY = re.compile(r"^\d{4}\b")
UNFINISHED_TITLE = "The scene still being played: its last exchanges, word for word (◆ marks what the user wrote)"


def has_entries(text):
    """True if a template file holds anything beyond its headings and italic notes."""
    for line in text.splitlines():
        s = line.strip()
        if s and not s.startswith("#") and not (s.startswith("*") and s.endswith("*")):
            return True
    return False


def index_tail():
    lines = [l for l in read(os.path.join(EVENTS, "index.md")).splitlines() if INDEX_ENTRY.match(l.strip())]
    tail = lines[-INDEX_LINES:]
    text = "\n".join(tail) if tail else "(no events yet)"
    if len(lines) > len(tail):
        text = f"({len(lines) - len(tail)} earlier events are in the full index: search it or read it when you need them)\n" + text
    return text


def sheets():
    """Whose character sheet is in characters/. Others.md holds several people, one under each of its headings."""
    folder = os.path.join(ROOT, "characters")
    try:
        files = sorted(n for n in os.listdir(folder) if n.lower().endswith(".md") and not n.startswith("_"))
    except OSError:
        return []
    inside = lambda n: re.findall(r"^## +(.+?)[ \t]*$", read(os.path.join(folder, n)), re.MULTILINE) if n.lower() == "others.md" else []
    return [n[:-3] + (f" ({', '.join(inside(n))})" if inside(n) else "") for n in files]


def texts():
    """What the user has put into References/, for the narrator to search."""
    folder = os.path.join(ROOT, "References")
    found = sorted(os.path.relpath(os.path.join(d, n), folder).replace(os.sep, "/") for d, _, names in os.walk(folder) for n in names)
    found = [n for n in found if n != "About this folder.txt" and not re.search(r"(?:^|/)\.", n)]
    return found[:40] + [f"and {len(found) - 40} more"] * (len(found) > 40)


def active_notes(c, unplayed=False):
    """What isn't in the story files: who has a sheet, which texts there are, who the user has taken with ((TAKE Name)),
    [pp on], and active ((PIN ...)) scene cards."""
    notes = []
    if unplayed:
        notes.append("Nothing has been played yet: `story/state.md` holds the opening, as it was settled in the setup. Open the scene from it.")
    if sheets():
        notes.append("In characters/, to be read the first time that person walks into a scene: " + ", ".join(sheets()) + ".")
    if texts():
        notes.append("In References/, to be searched when a scene needs it: " + ", ".join(texts()) + ".")
    taken = c.get("taken", [])
    if taken:
        names = ", ".join(taken)
        notes.append(
            f"The user is also playing {names} (taken with ((TAKE ...)), until they release them). "
            f"The role lock covers {names} exactly as it covers the player characters."
        )
    if c.get("pp"):
        notes.append(
            "Ping-Pong mode ([pp on]) is still active: reply with rapid bare-dialogue volleys (1-12 words, zero action "
            "beats, footer kept) until [pp off]."
        )
    if c.get("story"):
        notes.append("Story mode ([story on]) is still on, until [story off]: the next roll carries a Reaction, and its page comes along.")
    if c.get("pinned"):
        nums = ", ".join(f"{int(n):04d}" for n in c["pinned"])
        notes.append(f"Active scene pins from ((PIN ...)): {nums} (cleared on ((UNPIN)) or ((Record this scene))).")
    return "\n".join(notes)


def chop(line, room):
    """A line too long for any part, cut at spaces."""
    while size(line) > room:
        cut = line.rfind(" ", 0, room)
        cut = cut if cut > room // 2 else room
        yield line[:cut]
        line = line[cut:].lstrip(" ")
    yield line


def pack(pieces, first_room, room):
    """Fills parts with the pieces, in order. A piece that fits a part whole is never cut; a longer one is cut at line
    ends and marked as continued."""
    parts, cur, cap = [], "", first_room
    for name, text in pieces:
        block = f"===== {name}\n{text or '(empty)'}"
        gap = 2 if cur else 0
        if size(cur) + gap + size(block) <= cap:
            cur += "\n\n" * bool(cur) + block
            continue
        if size(block) <= room and (cur or cap == room):
            if cur:
                parts.append(cur)
            cur, cap = block, room
            continue
        if cur and cap - size(cur) < 2500:  # too little space left to start a long file in
            parts.append(cur)
            cur, cap = "", room
        cur += "\n\n" * bool(cur) + f"===== {name}"
        again = f"===== {name} (continued)"
        for line in text.split("\n"):
            for bit in chop(line, room - size(again) - 1):
                if size(cur) + 1 + size(bit) > cap:
                    parts.append(cur)
                    cur, cap = again, room
                cur += "\n" + bit
    if cur:
        parts.append(cur)
    return parts


def build(c, runs, tail="", opened=(), played=True):
    """All the parts for this conversation, plus the numbers of the events and pins they hold in full. `opened` are the
    events that came along with its first story message, if it has had one. `played` is False before the very first scene."""
    state = read(os.path.join(STORY, "state.md"))
    lore = read(os.path.join(STORY, "lore.md"))
    writing = read(os.path.join(STORY, "writing.md"))
    events = list_events()
    fresh = not events and not tail
    empty = fresh and (not PLAYERS or not re.search(r"^- Day:[ \t]*\S", state, re.MULTILINE))
    notes = active_notes(c, fresh and not empty and not played)
    header = 250  # room for the line on top of each part
    room = ROOM - header

    if empty:
        intro = "The story files are empty: this is a new game. Follow \"At the start of every session\" in your rules."
        if not PLAYERS:
            intro = ("This copy isn't set up yet: Setting.md names no player characters. Whatever the user's first message says, read "
                     "`.claude/on-command/setup.md` and follow it. No story before that's done.")
        pieces = []
        if has_entries(lore):
            pieces.append(("story/lore.md (the user has already settled this for the new game; it's canon)", lore))
        if has_entries(writing):
            pieces.append(("story/writing.md (the user's notes on how you write carry over; follow them)", writing))
        top = intro + ("\n" + notes if notes else "")
        parts = pack(pieces, room - size(top) - 2, room)
        parts = [top + "\n\n" + parts[0]] + parts[1:] if parts else [top]
        return parts[:runs], [], [], []

    by_num = {num: fname for num, _, fname, _ in events}
    pinned = [n for n in sorted(set(int(n) for n in c.get("pinned", []))) if n in by_num]
    recent = [(num, by_num[num]) for num in opened if num in by_num and num not in pinned]
    fixed = [
        ("story/state.md", state),
        ("story/lore.md", lore),
        ("story/writing.md", writing),
        ("story/so-far.md", read(os.path.join(STORY, "so-far.md"))),
        ("story/notebook.md", read(os.path.join(STORY, "notebook.md"))),
        ("story/cast.md", read(os.path.join(STORY, "cast.md"))),
        (f"story/events/index.md (the latest {INDEX_LINES} lines)", index_tail()),
    ]
    skipped = []
    while True:
        pieces = fixed + [(f"story/events/{by_num[n]} (PINNED)", read(os.path.join(EVENTS, by_num[n]))) for n in pinned]
        pieces += [(f"story/events/{fname}", read(os.path.join(EVENTS, fname))) for _, fname in recent]
        if tail:
            pieces.append((UNFINISHED_TITLE, tail))
        spare = room - (150 + sum(size(s) + 2 for s in skipped) if skipped else 0)  # the last part names what's left out
        parts = pack(pieces, spare - (size(notes) + 2 if notes else 0), spare)
        if len(parts) <= runs or not (pinned or recent or len(fixed) > 1):
            break
        # More than the settings have runs for: leave out the last pins first, then the oldest of the other events.
        if pinned:
            skipped.insert(0, f"story/events/{by_num[pinned.pop()]}")
        elif recent:
            skipped.append(f"story/events/{recent.pop(0)[1]}")
        else:
            skipped.append(fixed.pop()[0])
    if notes:
        parts[0] = notes + "\n\n" + parts[0]
    return parts[:runs], skipped, [n for n, _ in recent], pinned


def already_loaded(path):
    """True if this conversation's own record shows its memory was loaded before."""
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            return any(MARKER in line for line in f)
    except (OSError, TypeError):
        return False


def inherit(sid):
    """A branch goes on with the books of the chat it was made from: as far as anyone can tell, the one used last."""
    c = load_counters()
    parent = ((c.get("current") or {}).get("key") or [""])[0]
    for key in ("pinned_loaded", "recalled", "recalled_people", "given", "last", "opened"):
        set_for_session(c, key, sid, for_session(c, key, parent))
    c["forks"] = (c.get("forks", []) + [sid])[-50:]
    for key in ("ooc_sessions", "setup_chats"):
        if parent in c.get(key, []):
            c[key] = (c[key] + [sid])[-50:]
    save_counters(c)


def main():
    part, runs = int(sys.argv[1]), int(sys.argv[2])
    try:
        data = json.load(sys.stdin)
    except Exception:
        data = {}
    if not isinstance(data, dict):
        data = {}
    sid = str(data.get("session_id") or "")
    if data.get("source") == "fork":  # its transcript doesn't exist yet, but the copied conversation has the memory
        if part == 1:
            inherit(sid)
        return
    archive = scenes.guarded(lambda: scenes.Archive(sid, data.get("transcript_path")))
    if data.get("source") == "resume" and already_loaded(data.get("transcript_path")):
        return
    tail = ""
    if archive:
        scenes.guarded(archive.fetch)
        tail = scenes.guarded(lambda: archive.tail(ROOM - 700), "")
    c = load_counters()
    played = archive is None or scenes.next_number() > 1 or any(t["kind"] == "story" for t in archive.turns)
    parts, skipped, recent, pinned = build(c, runs, tail, for_session(c, "opened", sid), played)

    if part == 1 and archive:
        scenes.guarded(archive.save)
    if part == 1:  # one run keeps the books: what this conversation now has in front of it
        c = load_counters()  # again, in case another chat changed them meanwhile
        set_for_session(c, "pinned_loaded", sid, sorted(set(recent) | set(pinned)))
        set_for_session(c, "recalled", sid, sorted(set(recent) | set(pinned)))
        set_for_session(c, "recalled_people", sid, [])
        set_for_session(c, "given", sid, [])
        if sid and not PLAYERS and not scenes.begun() and not list_events():  # the setup will run in this chat (see turn.py)
            c["setup_chats"] = ([s for s in c.get("setup_chats", []) if s != sid] + [sid])[-50:]
        save_counters(c)
    if part > len(parts):
        return
    text = f"Game memory, part {part} of {len(parts)}, {MARKER}. Nobody in the story has read it.\n\n{parts[part - 1]}"
    if skipped and part == len(parts):
        text += "\n\nNot loaded, because there was no room left. Read these yourself before the first reply: " + ", ".join(skipped)
    time.sleep(STEP * (part - 1))
    emit("SessionStart", text)


if __name__ == "__main__":
    main()
