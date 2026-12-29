"""What both hooks share: the folders, the counters, the recorded events, and how text reaches Claude."""
import hashlib, json, os, re, time

HERE = os.path.dirname(os.path.abspath(__file__))  # .claude/hooks
ROOT = os.path.dirname(os.path.dirname(HERE))      # the game's folder
STORY = os.path.join(ROOT, "story")
EVENTS = os.path.join(STORY, "events")
ON_COMMAND = os.path.join(ROOT, ".claude", "on-command")
COUNTERS = os.path.join(HERE, "turn_state.json")

# Claude Code cuts any single hook text over 10,000 characters down to a short preview, so nothing goes past this.
ROOM = 9500
SESSIONS_KEPT = 30  # how many conversations the per-conversation notes in turn_state.json remember

EVENT_FILE = re.compile(r"^(\d{4}) (.*)\.md$")

OOC = re.compile(r"^\s*(\(\(|ooc\b|\(ooc\b)", re.IGNORECASE)
TAG = re.compile(r"\[(line|short|long|slow|thought)\]", re.IGNORECASE)
PP_CMD = re.compile(r"\[\s*pp(?:\s+(on|off))?\s*\]", re.IGNORECASE)
STORY_CMD = re.compile(r"\[\s*story(?:\s+(on|off))?\s*\]", re.IGNORECASE)

# Messages the user didn't write: reports and events that Claude Code passes on as a turn of their own.
AUTOMATIC = re.compile(
    r"<(?:task-notification|agent-message|cross-session-message|teammate-message|ci-monitor-event|side-sessions-event|"
    r"scheduled-task|local-command|command-name|command-message|bash-input|bash-stdout|bash-stderr)\b"
    r"|\[SYSTEM NOTIFICATION|\[Artifact comment sent to Claude\]",
    re.IGNORECASE,
)
AUTOMATIC_WHOLE = re.compile(r"^\s*(?:Tool loaded\.|Continue from where you left off\.(?:\s+Note: this session was .*)?|/[a-z][\w:-]*(?:\s.*)?)\s*$", re.IGNORECASE | re.DOTALL)
REMINDER = re.compile(r"<system-reminder\b[^>]*>.*?</system-reminder\b[^>]*>", re.IGNORECASE | re.DOTALL)
PASTED = re.compile(r"</?pasted_content\b[^>]*>[ \t]*\n?", re.IGNORECASE)


def users_words(message):
    """What the user typed, without what Claude Code wraps around it. "" for a message it sent by itself."""
    message = PASTED.sub("", REMINDER.sub("", message)).strip()
    return "" if AUTOMATIC.search(message) or AUTOMATIC_WHOLE.match(message) else message


def incoming(data):
    """The user's words from what Claude Code hands a message hook ("" if it sent the message by itself), and what tells
    this message from every other one: its chat, its id and a fingerprint of the words."""
    prompt = users_words(data["prompt"]) if isinstance(data.get("prompt"), str) else ""
    return prompt, [str(data.get("session_id") or ""), str(data.get("prompt_id") or ""), hashlib.sha1(prompt.encode("utf-8", "replace")).hexdigest()]


def size(text):
    """A text's length the way Claude Code counts it (an emoji counts as two)."""
    return len(text.encode("utf-16-le", "surrogatepass")) // 2


def read(path):
    """A file's text without the blank space around it, or "" if it isn't there."""
    try:
        return patient_read(path, "utf-8-sig").strip()
    except OSError:
        return ""


def patient_read(path, encoding):
    """Windows: a file that's being replaced or scanned at this very moment can't be opened. Try again for 2 seconds."""
    for attempt in range(40):
        try:
            with open(path, encoding=encoding, errors="replace") as f:
                return f.read()
        except PermissionError:
            if attempt == 39:
                raise
            time.sleep(0.05)


def write_file(path, text):
    """Writes a file in one step, so another process never reads half of it."""
    temp = f"{path}.{os.getpid()}.tmp"
    try:
        with open(temp, "w", encoding="utf-8", errors="replace", newline="\n") as f:
            f.write(text)
        for _ in range(20):
            try:
                os.replace(temp, path)
                return
            except PermissionError:  # Windows: someone is reading the old one at this very moment
                time.sleep(0.05)
        with open(path, "w", encoding="utf-8", errors="replace", newline="\n") as f:
            f.write(text)
    except OSError:
        pass
    finally:
        try:
            os.remove(temp)
        except OSError:
            pass


def load_counters():
    try:
        data = json.loads(patient_read(COUNTERS, "utf-8-sig"))
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def save_counters(c):
    write_file(COUNTERS, json.dumps(c, indent=2, ensure_ascii=False))


def for_session(c, key, sid):
    """This conversation's own list under c[key] (what it has already been given), as a plain list."""
    table = c.get(key)
    entry = table.get(sid, []) if isinstance(table, dict) and sid else []
    return list(entry) if isinstance(entry, list) else []


def set_for_session(c, key, sid, value):
    """Stores that list, and forgets the oldest conversations."""
    if not sid:
        return
    table = c.get(key) if isinstance(c.get(key), dict) else {}
    table.pop(sid, None)
    table[sid] = value
    for old in list(table)[:-SESSIONS_KEPT]:
        table.pop(old, None)
    c[key] = table


def list_events():
    """Every recorded event as (number, title, file name, header lines), oldest first."""
    try:
        files = sorted(n for n in os.listdir(EVENTS) if EVENT_FILE.match(n))
    except OSError:
        return []
    out = []
    for fname in files:
        m = EVENT_FILE.match(fname)
        lines = read(os.path.join(EVENTS, fname)).split("\n")[:20]  # the lines above the account
        head = "\n".join(lines[:next((n for n, line in enumerate(lines) if n > 4 and not line.strip()), len(lines))])
        out.append((int(m.group(1)), m.group(2), fname, head))
    return out


def on_command(name):
    """One of the instruction texts that load only when they're needed."""
    return read(os.path.join(ON_COMMAND, name)) or f"(Its instructions are missing: look for `.claude/on-command/{name}`.)"


def emit(event, text):
    """Hands text to Claude. Prints nothing at all when there's nothing to say."""
    if text:
        print(json.dumps({"hookSpecificOutput": {"hookEventName": event, "additionalContext": text}}))
