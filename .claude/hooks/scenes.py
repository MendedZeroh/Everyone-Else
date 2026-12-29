"""Keeps every scene word for word in story/scenes/, so a vague event card can be checked against what was really said.

The text comes from the chat's own record (the transcript Claude Code keeps), so nobody retypes it. The turn hook notes
what each of the user's messages is to the story, and this module fetches the replies and works out the scenes:
  - story/scenes/unfinished.md is the scene being played, brought up to date with every message
  - when the user records it, it becomes "story/scenes/0007 Day 4 - Place.md", and the next scene starts empty
Out-of-character talk, tags, ((notes)), color markup, intro cards, and replies that were redone or taken back are left out.

The scenes are worked out afresh every time, from a log of the messages since the last two recorded scenes began. So when
a recording is stopped or taken back, its scene simply goes on, and a late redo still reaches the scene it belongs to. A
finished recording is settled: which chat or branch is played after it no longer matters to it.

Claude Code deletes old transcripts after a while and may change how they're stored. What was copied stays in
scene_draft.json, next to this file, for as long as it's needed. If something goes wrong here, the turn goes on without
it, and the reason is in scene_errors.log.
"""
import hashlib, html, json, os, re, time, traceback
from difflib import SequenceMatcher
from itertools import takewhile

from names import COLORS
from shared import HERE, OOC, PP_CMD, STORY, STORY_CMD, TAG, patient_read, size, users_words, write_file

SCENES = os.path.join(STORY, "scenes")
UNFINISHED = os.path.join(SCENES, "unfinished.md")
DRAFT = os.path.join(HERE, "scene_draft.json")
ERRORS = os.path.join(HERE, "scene_errors.log")
TAKEN_BACK = os.path.join(HERE, "scene_taken_back.md")  # a copy of the last scene file that was taken away

A_DAY = r"(?:[^\n·*_\d]{0,19}[^\s·*_\d][ \t]*\d+[^\n·*_\d]{0,20}|\d+\.?[ \t]*[^\s·*_\d][^\n·*_\d]{0,19})"  # "Day 3" in any language: "Tag 3", "3. nap", "第3天"
FOOTER = re.compile(rf"^[ \t]*[*_]+[ \t]*(Day[ \t]+\d+\b[^*_\n]*?|{A_DAY}[ \t]*·[^*_\n]*?)[ \t]*[*_]+[ \t]*$", re.MULTILINE | re.IGNORECASE)
CARD = re.compile(r"^[ \t]*>[ \t]*\*\*[^*\n]+\*\*[ \t]*·(?:.*#[0-9A-F]{6}\b|(?:[^·\n]*·){4}).*$", re.MULTILINE | re.IGNORECASE)  # an intro card: it's kept in cast.md
LISTED = re.compile(r"^[ \t]*(?:[-*•][ \t]*)?`?\d{4}`?[ \t]*·[ \t]*(?:Day[ \t]+\d+.*|" + A_DAY + r"[ \t]*·.*·[ \t]*\d{1,2}[ \t]*)$", re.MULTILINE)  # a line from the list of recorded events
AFTERWORD = re.compile(r"[\s*_>~-]*(?:\(|ooc\b|out of character\b)", re.IGNORECASE)  # words out of character under a footer
SPAN = re.compile(r"\\\((.*?)(?:\\\)|(?=\\\()|(?=\n[ \t]*\n)|\Z)", re.DOTALL)  # one that was never closed ends with its paragraph
SCENE_FILE = re.compile(r"^(\d{4})\b.*\.md$")
NOT_COPIED = ["The scene couldn't be copied word for word this time. Leave out the Scene line, and say so in one line after the list."]
ABOUT = "◆ marks what the user wrote; the rest is the narrator's. Copied by script, word for word. Nobody in the story knows what's here."


# --- from a reply to plain story text ------------------------------------------------------------------------------

def untex(s, italics=True):
    """The words inside a KaTeX span, without its colors, fonts and sizes."""
    out, i = [], 0

    def group(i):
        depth, j = 0, i
        while j < len(s):
            if s[j] == "\\":
                j += 2
                continue
            depth += (s[j] == "{") - (s[j] == "}")
            j += 1
            if not depth:
                return s[i + 1:j - 1], j
        return s[i + 1:], len(s)

    while i < len(s):
        if s[i] == "\\":
            m = re.compile(r"\\([A-Za-z]+)[ \t]*").match(s, i)
            if not m:  # an escaped character, or a TeX space
                out.append(" " if s[i + 1:i + 2] in (",", ";", ":", " ", "!") else s[i + 1:i + 2])
                i += 2
                continue
            name, i = m.group(1), m.end()
            if name in ("textcolor", "color"):
                if s[i:i + 1] == "{":
                    _, i = group(i)
            elif name in ("ldots", "dots"):
                out.append("…")
            elif s[i:i + 1] == "{":
                inner, i = group(i)
                words = untex(inner, italics and name != "textrm")  # serif italics are how a thought looks
                out.append(f"*{words}*" if name == "textit" and italics and words else words)
        else:
            if s[i] not in "{}":
                out.append(" " if s[i] == "~" else s[i])
            i += 1
    return "".join(out)


def tight(text):
    """The text with single blank lines between its paragraphs."""
    return re.sub(r"\n[ \t]*(?:\n[ \t]*)+", "\n\n", text).strip()


def plain(text):
    """A reply the way a book would print it."""
    text = SPAN.sub(lambda m: untex(m.group(1)), re.sub(r"\r\n?", "\n", text))
    text = LISTED.sub("", CARD.sub("", text))
    return tight(re.sub(r"\*?‹([^‹›]*)›\*?", r"*‹\1›*", text))


def drawn_words(code):
    """The words on an in-world document the narrator drew, as one quoted paragraph."""
    title = re.search(r"<title[^>]*>(.*?)</title>", code, re.DOTALL | re.IGNORECASE)
    bits = re.findall(r"<text\b[^>]*>(.*?)</text>", code, re.DOTALL | re.IGNORECASE)
    if not bits:
        body = re.sub(r"<(style|script|title|desc|defs)\b.*?</\1>", " ", code, flags=re.DOTALL | re.IGNORECASE)
        bits = [re.sub(r"<[^>]+>", " ", body)]
    clean = lambda b: re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", b))).strip()
    words = ""
    for bit in filter(None, map(clean, bits)):
        initial = re.search(r"(?:^| )\w$", words) and bit[:1].islower()  # the decorated first letter of the text
        words += ("" if initial or not words else " ") + bit
    label = clean(title.group(1)) if title else "a document"
    return f"> **[Shown: {label}]** {words}" if words else ""


def strip_notes(text):
    """The story in a message the user typed: without its ((notes)), however many brackets they hold, and without OOC: lines."""
    out, i = [], 0
    while i < len(text):
        if text.startswith("((", i):
            depth = 0
            for j in range(i, len(text)):
                depth += (text[j] == "(") - (text[j] == ")")
                if not depth:
                    break
            if not depth:
                i = j + 1
                continue
        out.append(text[i])
        i += 1
    text = re.sub(r"\(\s*ooc\b[^()]*\)|^[ \t]*ooc\b.*$", "", re.sub(r"\r\n?", "\n", "".join(out)), flags=re.IGNORECASE | re.MULTILINE)
    return tight(re.sub(r"[ \t]{2,}", " ", text))


def is_afterword(rest):
    """True if what stands under a footer isn't story: nothing at all, an intro card, or words out of character."""
    return not rest or bool(CARD.match(rest) or AFTERWORD.match(rest))


def footer_of(body):
    """The footer line that ends a reply, as a match. A line like it at the very top is the scene's opening line, and one
    with more story under it is only a line in between."""
    found = list(FOOTER.finditer(body))
    if not found:
        return None
    above, rest = body[:found[-1].start()].strip(), body[found[-1].end():].strip()
    short_remark = len(rest) < 200 and "\\(" not in rest
    return found[-1] if (above or not rest) and (is_afterword(rest) or short_remark) else None


def story_reply(blocks, finished=True):
    """The story part of one reply, its footer, whether it has colored speech, and whether nothing but an afterword follows
    the footer. Blocks are ("text", words), ("doc", drawing) and ("step", "") for any other tool call."""
    texts = [i for i, (kind, _) in enumerate(blocks) if kind == "text"]
    end = next((i for i in reversed(texts) if footer_of(blocks[i][1])), None)
    parts, footer, marked, closed = [], None, False, False
    for i, (kind, body) in enumerate(blocks if end is None else blocks[:end + 1]):
        if kind == "doc":
            parts.append(drawn_words(body))
        elif kind == "text":
            if i == end:
                foot = footer_of(body)
                closed = i == texts[-1] and is_afterword(body[foot.end():].strip())
                footer, body = re.sub(r"\s+", " ", foot.group(1)), body[:foot.start()]
            elif "\\(" not in body and (COLORS or not re.search(r'["“”„«»「『]|^[ \t]*[—–]', body, re.MULTILINE)):  # nobody speaks in it
                later = [k for k, _ in blocks[i + 1:]]
                steps = len(list(takewhile(lambda k: k == "step", later)))
                if steps and later[steps:steps + 1] != ["doc"] and not (finished and len(texts) == 1):
                    continue  # a word between two steps, not story
            marked = marked or "\\(" in body
            parts.append(plain(body))
    return {"reply": "\n\n".join(p for p in parts if p), "footer": footer, "marked": marked, "closed": closed}


# --- reading a chat's record ---------------------------------------------------------------------------------------

def words_of(content):
    if isinstance(content, list):
        content = "\n".join(b.get("text", "") for b in content if isinstance(b, dict) and b.get("type") == "text")
    return content if isinstance(content, str) else ""


def key_of(message):
    """A short fingerprint of a message, the same for the hook and for the chat's record."""
    return hashlib.sha1(re.sub(r"\s+", " ", users_words(message)).strip().encode("utf-8", "replace")).hexdigest()[:16]


def opening(r):
    """The words of a message that started a turn, or "" if Claude Code sent it by itself. None for everything else in the
    record: a tool result, a summary, the note that a reply was stopped."""
    if r.get("type") != "user" or not r.get("promptId") or r.get("isCompactSummary") or r.get("toolUseResult"):
        return None
    content = (r.get("message") or {}).get("content")
    if isinstance(content, list) and any(isinstance(b, dict) and b.get("type") == "tool_result" for b in content):
        return None
    words = words_of(content)
    if not words or words.startswith("[Request interrupted"):
        return None
    return "" if r.get("isMeta") else users_words(words)


def late_words(r):
    """The words of a message the user sent while a reply was still being written. It joins the turn under way."""
    a = r.get("attachment")
    if not isinstance(a, dict) or a.get("type") != "queued_command" or a.get("isMeta") or a.get("commandMode", "prompt") != "prompt":
        return ""
    return users_words(words_of(a.get("prompt")))


def finished(entry):
    return any(kind == "text" and footer_of(body) for kind, body in entry["blocks"])


def read_chat(path):
    """Every message in a chat, in order, with the reply it got; the points where the chat was compressed; and its first
    entry, which it shares with its branches. None if the record can't be read. A message is alive (True) or was taken back
    (False), or a compression makes it hard to tell (None). It's halted if its turn ended with a stop or an error."""
    rows, back, cuts = [], None, set()
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            for line in f:
                try:
                    r = json.loads(line)
                except ValueError:  # a line that's still being written
                    continue
                if not isinstance(r, dict) or r.get("isSidechain"):
                    continue
                if r.get("type") == "last-prompt" and r.get("rewound"):
                    back = r  # the user went back to this point, and hasn't written anything since
                    cuts.add(r.get("cutUuid"))
                elif r.get("uuid"):
                    rows.append(r)
                    back = None if r.get("type") in ("user", "assistant") else back
    except (OSError, TypeError):
        return None

    by = {r["uuid"]: r for r in rows}
    up = lambda r: by.get(r.get("parentUuid") or r.get("logicalParentUuid"))
    def was_cut(r):  # the user went back to before it, and the app wrote that down
        seen = set()
        while r is not None and r["uuid"] not in seen | cuts:
            seen.add(r["uuid"])
            r = up(r)
        return r is not None and r["uuid"] in cuts

    newest = next((r for r in reversed(rows) if opening(r) and not (cuts and was_cut(r))), None)  # the last message the user typed
    astray = set()

    def follows(r):  # only what the user typed can take back what came before, not something that merely stands beside it
        while r is not None and r["uuid"] not in astray:
            if newest is None or r is newest:
                return True
            astray.add(r["uuid"])
            r = up(r)
        return False

    chain, child = {}, None  # the conversation as it stands: each entry, and the one that follows it
    n = by.get(back.get("leafUuid")) if back else None
    emptied = back is not None and not back.get("leafUuid")  # back to before the first message
    if n is None and not emptied:
        n = next((r for r in reversed(rows) if r.get("type") in ("user", "assistant") and follows(r)), newest)
    while n is not None and n["uuid"] not in chain:
        chain[n["uuid"]] = child
        child, n = n, up(n)

    def alive(r):
        if emptied:
            return False
        seen = set()
        while r is not None and r["uuid"] not in seen:
            if r["uuid"] in chain:
                after = chain[r["uuid"]]  # what was said just before a compression can hang beside the point it goes on from
                beside = after is not None and after.get("subtype") == "compact_boundary" and not seen & cuts
                return True if not seen else None if beside else False
            seen.add(r["uuid"])
            r = up(r)
        return None  # cut off by a compression: nothing says it was taken back

    current = {(r.get("message") or {}).get("id") for r in rows if r["uuid"] in chain and r.get("type") == "assistant"}
    entries, squeezed = [], []

    def begin(k, r, id_, said, lives, late=False):
        entries.append({"uuid": r["uuid"], "id": id_, "key": key_of(said), "said": said, "late": late, "auto": not said, "alive": lives,
                        "blocks": [], "cut": False, "halted": False, "order": k})

    def halt(how):  # for every message of the turn under way
        for e in takewhile(lambda e: e["id"] == entries[-1]["id"], reversed(entries)):
            e["halted"] = how

    for k, r in enumerate(rows):
        message = r.get("message") or {}
        content = message.get("content")
        cur = entries[-1] if entries else None
        text, late = opening(r), late_words(r)
        if r.get("subtype") == "compact_boundary":
            squeezed.append(k)
        elif late and cur is not None:
            begin(k, r, cur["id"], late, cur["alive"], True)
        elif text or (text == "" and (cur is None or r["promptId"] != cur["id"])):
            begin(k, r, r["promptId"], text, alive(r))
        elif r.get("type") == "user" and cur is not None and words_of(content).startswith("[Request interrupted"):
            cur["cut"] = True
            halt(True)
        elif r.get("type") == "assistant" and cur is not None and isinstance(content, list):
            if r.get("isApiErrorMessage") or message.get("model") == "<synthetic>":
                halt(True)
                continue
            if r["uuid"] not in chain and message.get("id") not in current and cur["alive"] is not False and alive(r) is False:
                continue  # an earlier try at this reply
            if not cur["cut"]:
                halt(False)
            for b in content:
                if b.get("type") == "text" and b.get("text", "").strip():
                    cur["blocks"].append(("text", b["text"]))
                elif b.get("type") == "tool_use":
                    drawing = "show_widget" in b.get("name", "")
                    cur["blocks"].append(("doc", str((b.get("input") or {}).get("widget_code", ""))) if drawing else ("step", ""))

    for e, after in reversed(list(zip(entries, entries[1:]))):
        if after["auto"] and after["blocks"]:  # Claude Code went on with the turn by itself
            e["halted"] = e["cut"] or after["halted"]
            if finished(after) and not finished(e):
                e["blocks"], e["cut"] = e["blocks"] + after["blocks"], after["cut"]
    return {"typed": entries, "squeezed": squeezed, "root": rows[0]["uuid"] if rows else ""}


# --- the scenes ----------------------------------------------------------------------------------------------------

def that_count(turns, sid, root):
    """The turns that belong to the story as it stands. A turn's "in" lists the chats that hold it: none once the user took
    it back, several once a chat was branched. root(chat) is the same for all branches of one chat, and only one of them
    counts: `sid`, the chat being played, if it's one of them, and otherwise the one used last. A turn that's "settled" was
    part of a finished recording, or was left out of it, whatever branch is played now."""
    used = {root(t["sid"]): t["sid"] for t in turns}
    used[root(sid)] = sid
    return [t for t in turns if (t["in"] and t["settled"][1] if t.get("settled") else any(used.get(root(s)) == s for s in t["in"]))]


def same_again(old, new):
    """True if a message is the earlier one sent again, perhaps with a small correction, or with more at the end."""
    old, new = (re.findall(r"\w+", x.lower()) for x in (old, new))
    return bool(old) and (new[:len(old)] == old or SequenceMatcher(None, old, new).ratio() > 0.85)


def split(turns, sid, root, now=None):
    """The story cut into scenes: the recorded ones, oldest first, and the exchanges of the one still being played. A
    recorded scene has its exchanges, its turns, and "by", the message that recorded it. `now` is a message that's
    recording a scene at this very moment."""
    counted = that_count(turns, sid, root)
    scenes, out, inside, played = [], [], [], False
    waiting, moved, owed = [], [], []  # without a reply so far: what the user wrote; and the words and the note of a redo
    both = lambda *words: "\n\n".join(filter(None, words))
    told = lambda t: (t.get("footer") and t.get("closed")) or (t.get("marked") and t["text"])  # an aside answered with story
    redone = lambda t: t.get("footer") or (t.get("marked") and not t.get("cut"))  # not stopped, and not only a question back
    more = lambda t: t["kind"] in ("story", "beat") or (told(t) if t["kind"] == "aside" else redone(t))

    def add(t, reply="", words="", carried=()):
        out.append({"user": both(*carried, words), "words": words, "carried": list(carried), "reply": reply, "footer": t.get("footer") if reply else None,
                    "cut": bool(reply and t.get("cut") and not t.get("footer")), "notes": [], "asides": []})
        return out[-1]

    for n, t in enumerate(counted):
        before, after = counted[n - 1] if n else None, counted[n + 1] if n + 1 < len(counted) else None
        kind, words, note, reply = t["kind"], t["text"], t.get("note"), t.get("reply", "")
        footer, marked = t.get("footer"), t.get("marked")
        inside.append(t)
        if kind in ("redo", "another"):
            if not redone(t):
                moved += filter(None, [words])
                owed += filter(None, [note])
                continue
            last = next((e for e in reversed(out) if e["reply"]), None)
            if last is None and not waiting and scenes:  # it redoes the end of the scene recorded before
                last = next(e for e in reversed(scenes[-1]["exchanges"]) if e["reply"])
                scenes[-1]["turns"] += inside
                inside = []
            if waiting or last is None:  # the reply it redoes never came
                last, waiting, played = add(t, reply, "", waiting), [], True
            fresh = [w for w in dict.fromkeys(moved + [words]) if w and w not in last["user"]]
            last.update(user=both(last["user"], *fresh), reply=reply, footer=footer or last["footer"], cut=False)
            last["notes"] += owed + [note] * bool(note)
            moved, owed = [], []
            continue
        if kind == "story":  # a text before a message that joined the same turn is only a word between two steps
            answered = bool(reply and (footer or marked or after is None or after["id"] != t["id"]))
        elif kind == "beat":  # the message that ends the scene: its reply is the list of events
            answered = bool(footer and before is not None and before["id"] == t["id"])
        else:  # an aside: out of character, unless the answer to it was story, or it holds story and got no answer
            answered = bool(told(t))
            if not answered and (reply or not words):
                continue
        # A message that was sent again, because its reply was stopped or never came, counts once.
        waiting, moved = [w for w in waiting + moved if not same_again(w, words)], []
        if out and out[-1]["cut"] and same_again(out[-1]["words"], words):
            waiting = out.pop()["carried"] + waiting
        if answered:
            add(t, reply, words, waiting)["asides"] += [note] if kind == "aside" and note and not words else []
            waiting = []
        elif kind != "beat":
            waiting.append(words)
        played = played or answered or kind != "beat"
        if kind == "beat":
            goes_on = t.get("halted") and any(map(more, counted[n + 1:]))  # its recording was stopped, and then there was more
            ends = t is now or t.get("joins") or (t.get("file") and not goes_on)
            if not answered and (words or (waiting and ends)):
                add(t, "", words, waiting)
                waiting = []
            if ends:
                if any(e["reply"] for e in out):
                    out[-1]["notes"] += owed
                    scenes.append({"exchanges": out, "turns": inside, "by": t})
                    out, inside, played, owed = [], [], False, []
                elif scenes and not played:  # nothing but a last beat, which still belongs to the scene before
                    scenes[-1]["exchanges"] += out
                    scenes[-1]["turns"] += inside
                    out, inside = [], []
    if any(waiting + moved):
        add(counted[-1], "", "", waiting + moved)
    if out:
        out[-1]["notes"] += owed
    return scenes, out


def body_of(scene):
    """The exchanges as text, with a heading wherever the time or the place changes."""
    out, where = [], None
    for e in scene:
        part = []
        if e["footer"] and e["footer"] != where:
            where = e["footer"]
            part.append(f"## {where}")
        part += [re.sub(r"^(?=.*\S)", "◆ ", p, flags=re.MULTILINE) for p in re.split(r"\n{2,}", e["user"]) if p.strip()]
        if e["reply"]:
            part.append(e["reply"])
        if e["cut"]:
            part.append("*(This reply was interrupted.)*")
        out.append("\n\n".join(part))
    return out


def day_and_place(scene):
    """("Day 4" or "Days 4-5", the first place) from the footers."""
    feet = [e["footer"] for e in scene if e["footer"]]
    days = [int(re.search(r"\d+", f).group()) for f in feet]
    day = "" if not days else f"Day {days[0]}" if min(days) == max(days) else f"Days {min(days)}-{max(days)}"
    fields = [p.strip() for p in feet[0].split("·")] if feet else []
    return day, " · ".join(fields[2:]) or (fields[-1] if len(fields) == 2 else "")


def file_name(number, scene):
    day, place = day_and_place(scene)
    place = re.sub(r"\s+", " ", re.sub(r'[\\/:*?"<>|·]+', " ", place)).strip(" .")
    if len(place) > 60:
        place = place[:60].rsplit(" ", 1)[0].strip(" ,.")
    return f"{number:04d} " + " - ".join(p for p in (day or "Scene", place) if p) + ".md"


def whole(title, scene):
    text = f"# {title}\n\n*{ABOUT}*\n\n" + "\n\n".join(body_of(scene)) + "\n"
    return text.encode("utf-8", "replace").decode("utf-8")


def numbered(name, scene):
    """The whole text of a recorded scene. `name` starts with its number."""
    day, _ = day_and_place(scene)
    return whole(f"Scene {name[:4]}" + (f" · {day}" if day else ""), scene)


def merged(old, mine, new):
    """The new version of a scene, with the corrections made by hand in the old one, wherever their passage is still there."""
    o, m, n = (x.split("\n\n") for x in (old, mine, new))
    for op, i1, i2, j1, j2 in reversed(SequenceMatcher(None, o, m, autojunk=False).get_opcodes()):
        if op == "equal":
            continue
        length = i2 - i1
        spots = [k for k in range(len(n) - length + 1) if n[k:k + length] == o[i1:i2]] if length else [k + 1 for k in range(len(n)) if i1 and n[k] == o[i1 - 1]]
        if spots:
            k = min(spots, key=lambda k: abs(k - i1))
            n[k:k + length] = m[j1:j2]
    return "\n\n".join(n)


def begun():
    """True once anything has been played: there's a log of the story's messages, or a recorded scene."""
    return os.path.exists(DRAFT) or next_number() > 1


def next_number():
    try:
        return max([int(m.group(1)) for m in map(SCENE_FILE.match, os.listdir(SCENES)) if m], default=0) + 1
    except OSError:
        return 1


def exact(path):
    try:
        return patient_read(path, "utf-8")
    except OSError:
        return None


APART = re.compile(r"\s*\(\(\s*(?:(set[\s-]?up\s*[.!]*\s*\)\)|this\s+is\s+ooc\b)|back\s+in\b)", re.IGNORECASE)


def guess(message):
    """What a message that the hook never got to see must have been to the story."""
    said = TAG.sub("", STORY_CMD.sub("", PP_CMD.sub("", message))).strip()
    words, kind = strip_notes(said), "story"
    if OOC.match(said) or not words:
        kind = "redo" if re.match(r"\(\(\s*redo\b", said, re.IGNORECASE) else "another" if re.search(r"\banother\s+take\b", said, re.IGNORECASE) else "aside"
    return {"kind": kind, "text": words, "note": "" if kind == "story" else said}


class Archive:
    """The log of the story's messages, from the start of the last two recorded scenes, across every chat they were played in."""

    def __init__(self, sid, path, prompt_id="", message=""):
        self.sid, self.path, self.prompt_id, self.message = sid, path, prompt_id, message
        self.saved = exact(DRAFT)
        if self.saved is None and os.path.exists(DRAFT):
            raise OSError("scene_draft.json is there, but can't be read")
        try:
            data = json.loads(self.saved or "{}")
        except ValueError:  # damaged: it's set aside, with the scene as it was last written
            data = {}
            for p in (DRAFT, UNFINISHED):
                try:
                    os.replace(p, f"{p}.damaged-{time.strftime('%Y%m%d-%H%M%S')}")
                except OSError:
                    pass
        data = data if isinstance(data, dict) else {}
        turns = data.get("turns") if isinstance(data.get("turns"), list) else []
        self.turns = [t for t in turns if isinstance(t, dict) and {"id", "sid", "in", "kind", "text"} <= t.keys()]
        self.chats = data.get("chats") if isinstance(data.get("chats"), dict) else {}
        self.order, self.squeezed = {}, []  # where this chat's record has the turns, and where it was compressed

    def root(self, sid):
        return (self.chats.get(sid) or {}).get("root") or sid

    # --- keeping the log

    def log(self, kind="aside", text="", note=""):
        """Notes what this message is to the story. Its reply is fetched when the next message arrives."""
        if not self.prompt_id:
            return None
        key = key_of(self.message)
        turn = next((t for t in reversed(self.turns) if t["id"] == self.prompt_id and t.get("key") == key), None)
        if turn is None:
            turn = {"id": self.prompt_id, "sid": self.sid, "in": [self.sid], "key": key, "at": time.strftime("%Y-%m-%d %H:%M")}
            self.turns.append(turn)
        turn.update(kind=kind, text=text, note=note)
        if self.path:
            self.chats.setdefault(self.sid, {})["path"] = self.path
        return turn

    def pass_by(self):
        """Logs a message that's nothing to the story, such as ((TAKE Ruth)), so it isn't taken for one the hook missed. In
        a chat without story, nothing is logged."""
        key = key_of(self.message)
        here = [t for t in self.turns if t["sid"] == self.sid]
        if here and not any(t["id"] == self.prompt_id and t.get("key") == key for t in here):
            self.log()

    def match(self, entries, sid):
        """Which turn each entry of a chat's record is, as {position: turn}. A message that the hook never got to see, after
        the first one it did, is added to the turns."""
        with_id, found = {}, {}
        for i, e in enumerate(entries):
            if not e["auto"]:
                with_id.setdefault(e["id"], []).append(i)
        for t in self.turns:
            if t["sid"] == sid:
                free = [i for i in with_id.get(t["id"], []) if i not in found]
                best = [i for i in free if entries[i]["uuid"] == t.get("uuid")] or [i for i in free if entries[i]["key"] == t.get("key")] or [i for i in free if not entries[i]["late"]]
                if best:
                    found[best[-1]] = t
        apart = False  # between ((SETUP)) or ((THIS IS OOC)) and ((BACK IN SCENE)), while the hook wasn't there to say so
        for i in range(min(found, default=len(entries)), len(entries)):
            e = entries[i]
            out = APART.match(e["said"])
            apart = bool(out[1]) if out else apart
            if i not in found and e["alive"] is not False and not e["auto"]:
                what = guess(e["said"])
                if apart and what["kind"] == "story":
                    what["kind"] = "aside"
                turn = {"id": e["id"], "sid": sid, "in": [sid], "key": e["key"], "uuid": e["uuid"], **what}
                last = found[max(k for k in found if k < i)]
                self.turns.insert(next(n for n, t in enumerate(self.turns) if t is last) + 1, turn)
                found[i] = turn
        return found

    def fetch(self):
        """Brings the log up to date from the records of the chats the story was played in."""
        if self.path and self.sid in self.chats:
            self.chats[self.sid]["path"] = self.path
        for sid in list(dict.fromkeys([t["sid"] for t in self.turns] + [s for t in self.turns for s in t["in"]] + [self.sid])):
            chat = self.chats.get(sid) or ({"path": self.path} if sid == self.sid else {})
            try:
                stamp = [os.path.getmtime(chat["path"]), os.path.getsize(chat["path"])]
            except (OSError, TypeError, KeyError):
                continue  # deleted: what was copied before stays
            if sid != self.sid and chat.get("stamp") == stamp:
                continue
            record = read_chat(chat["path"])
            if record is None:
                continue
            chat.update(stamp=stamp, root=record["root"])
            entries = record["typed"]
            own = {id(t): entries[i] for i, t in self.match(entries, sid).items()}
            copies = {e["uuid"]: e for e in entries}  # a branch starts with a copy of the chat it came from, uuids included
            for t in self.turns:
                got = own.get(id(t)) if t["sid"] == sid else copies.get(t.get("uuid"))
                if got is None:
                    continue
                t["uuid"] = got["uuid"]
                if got["alive"] is False:
                    t["in"] = [s for s in t["in"] if s != sid]
                    continue
                if got["alive"] is None and not t["in"]:
                    continue  # it's known to have been taken back
                if sid not in t["in"]:
                    t["in"].append(sid)
                self.chats.setdefault(sid, chat)
                if sid == self.sid:
                    self.order[id(t)] = got["order"]
                if t["sid"] == sid:
                    t["halted"] = got["halted"]
                if not t.get("reply") or (t["sid"] == sid and got["blocks"]):
                    t.update(story_reply(got["blocks"], not (got["cut"] or got["halted"])), cut=got["cut"])
            if sid == self.sid:
                self.squeezed = record["squeezed"]

    # --- keeping the files

    def settle(self, now=None):
        """Brings the scene files in line with the story as it counts now. Returns the scenes, like split()."""
        for n, t in enumerate(self.turns):
            if t.get("file") and t.get("uuid") and t["in"] and not t.get("halted") and not t.get("settled"):  # a finished recording
                upto = self.turns[:n + 1]
                part = {id(x) for x in that_count(upto, t["sid"], self.root)}
                for x in upto:
                    x.setdefault("settled", [t["file"], id(x) in part])
        scenes, out = split(self.turns, self.sid, self.root, now)
        again = False
        closing, counted = ({id(t) for t in some} for some in ([s["by"] for s in scenes], that_count(self.turns, self.sid, self.root)))
        for t in self.turns:
            if t.get("file") and id(t) not in closing and (not t["in"] or t.get("halted") or id(t) in counted):
                # This recording was taken back, or stopped before more story came: its scene goes on, and gets a file later.
                name = t.pop("file")
                path = os.path.join(SCENES, name)
                mine = exact(path)
                if mine not in (None, t["saved"]):
                    t["mine"] = mine  # corrections made by hand go along
                try:
                    os.replace(path, TAKEN_BACK)
                except OSError:
                    pass
                for x in self.turns:
                    if (x.get("settled") or [""])[0] == name:
                        del x["settled"]
                again = True
        if again:
            scenes, out = split(self.turns, self.sid, self.root, now)
        for scene in scenes:
            t = scene["by"]
            text = numbered(t["file"], scene["exchanges"]) if t.get("file") else None
            if text and text != t["saved"]:
                path = os.path.join(SCENES, t["file"])
                mine = exact(path)
                if mine is not None:
                    write_file(path, text if mine == t["saved"] else merged(t["saved"], mine, text))
                t["saved"] = text
        return scenes, out

    def save(self):
        _, out = self.settle()
        used = {s for t in self.turns for s in t["in"] + [t["sid"]]}
        draft = json.dumps({"turns": self.turns, "chats": {s: c for s, c in self.chats.items() if s in used}}, indent=1, ensure_ascii=False)
        draft = draft.encode("utf-8", "replace").decode("utf-8")
        if draft == self.saved or not (self.saved or used):
            return
        write_file(DRAFT, draft)
        if exact(DRAFT) != draft:
            raise OSError("scene_draft.json couldn't be written")
        if out:
            os.makedirs(SCENES, exist_ok=True)
            write_file(UNFINISHED, whole("The scene still being played", out))
        elif os.path.exists(UNFINISHED):
            try:
                os.remove(UNFINISHED)
            except OSError:
                pass

    def finish(self, beat="", branched=False):
        """Closes the scene and saves it under the next number. Returns what the narrator needs to know, as lines."""
        if os.path.exists(DRAFT) and not os.access(DRAFT, os.W_OK):
            return NOT_COPIED
        self.prompt_id = self.prompt_id or f"beat-{time.time_ns()}"
        command = self.log("beat", beat)
        scenes, out = self.settle(command)
        if not scenes or scenes[-1]["by"] is not command:
            if out:
                return NOT_COPIED
            command["joins"] = True
            name = scenes[-1]["by"].get("file") if scenes else None
            if name and os.path.exists(os.path.join(SCENES, name)):
                return [f"Nothing was played since the last scene was saved, as `story/scenes/{name}`. If its events still have to be written, read that file, and put `Scene: {name[:4]}` in every card you write from it."]
            return []
        exchanges, turns = scenes[-1]["exchanges"], scenes[-1]["turns"]
        name = file_name(next_number(), exchanges)
        path = os.path.join(SCENES, name)
        text = full = numbered(name, exchanges)
        for t in self.turns:
            if "mine" in t:
                full = merged(t["saved"], t.pop("mine"), full)
        os.makedirs(SCENES, exist_ok=True)
        write_file(path, full)
        if exact(path) != full:
            return NOT_COPIED
        command.update(file=name, saved=text)
        if len(scenes) > 2:  # what's older than the last two recorded scenes is settled for good
            self.turns = self.turns[next(n for n, t in enumerate(self.turns) if t is scenes[-3]["turns"][-1]) + 1:]
        start = min((self.order[id(t)] for t in turns if id(t) in self.order), default=None)
        elsewhere = any(self.sid not in t["in"] for t in turns)
        listed = lambda notes: " / ".join(n[:200] + ("…" if len(n) > 200 else "") for n in notes[-8:])
        notes, asides = ([n for e in exchanges for n in e[k]] for k in ("notes", "asides"))
        lines = [f"The finished scene is saved word for word as `story/scenes/{name}`. Put `Scene: {name[:4]}` in every card you write from it."]
        if branched and self.path and not os.path.exists(self.path):
            lines.append("This chat was only just branched off another one, so the file may still hold what was played there after that point. None of that counts: record only what this conversation has. The file is put right with the user's next message.")
        elif elsewhere or (start is not None and any(k > start for k in self.squeezed)):
            lines.append("Read that file before you record: part of the scene was played in another chat, or before this one was compressed.")
        if notes:
            lines.append("The user redid replies with these notes. If one of them corrected the user's own move, correct that line in the scene file: " + listed(notes))
        if asides:
            lines.append("These out-of-character messages were answered with story. If one of them asked you to redo a reply, delete the old version of that reply from the scene file: " + listed(asides))
        return lines

    def tail(self, room):
        """The last exchanges of the scene still being played, as many as fit."""
        scenes, scene = split(self.turns, self.sid, self.root)
        name = "unfinished.md"
        if not scene and scenes and scenes[-1]["by"].get("halted"):  # its recording was stopped, so it may go on
            scene, name = scenes[-1]["exchanges"], scenes[-1]["by"].get("file") or name
        parts = body_of(scene)
        if not parts:
            return ""
        out, left = [], len(parts)
        while left and size("\n\n".join([parts[left - 1]] + out)) <= room:
            left -= 1
            out.insert(0, parts[left])
        if not out:  # one exchange that's longer than the room there is: its end
            left = len(parts) - 1
            out = ["… " + parts[-1][-(room - 10):]]
        more = f"(The scene has {left} earlier exchange{'s' if left != 1 else ''}, in story/scenes/{name}.)\n\n" if left else ""
        return more + "\n\n".join(out)


def guarded(what, default=None):
    """Runs one step of the archive. A mistake in here must never cost the user a turn."""
    try:
        return what()
    except Exception:
        try:
            old = exact(ERRORS) or ""
            write_file(ERRORS, (old + time.strftime("\n%Y-%m-%d %H:%M:%S\n") + traceback.format_exc())[-20000:])
        except Exception:
            pass
        return default
