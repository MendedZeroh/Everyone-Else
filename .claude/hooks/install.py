"""Switches the engine's scripts on for this computer. Run it once after unpacking the folder, and again if Python has moved:
    python .claude/hooks/install.py

Claude Code runs the scripts as hooks: some when a chat opens, some with every message. This file writes them into
.claude/settings.local.json, with the full path of a Python that works here. It leaves everything else in there alone, and
running it twice does no harm. Then it tries them out and says in plain words how things stand.
"""
import io, json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SETTINGS = os.path.join(os.path.dirname(HERE), "settings.local.json")
OLDEST = (3, 9)  # the oldest Python the scripts work with
PARTS = 14  # how many hooks deliver the game's memory. Each can carry about 10,000 characters.
CARDS = 3   # how many hooks deliver past events along with a message (CARRIERS in turn.py)


def answer(python, *args, **more):
    """What a Python prints when it's run the way Claude Code runs a hook: (exit code, output, complaints)."""
    try:
        p = subprocess.Popen([python] + list(args), stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        out, err = p.communicate(more.get("given", "").encode("utf-8"), timeout=60)
        return p.returncode, out.decode("utf-8", "replace").strip(), err.decode("utf-8", "replace").strip()
    except Exception as e:
        return 1, "", str(e)


def steady_path():
    """The Python that runs this file, by the name it has on the PATH if there is one: that one usually survives an update."""
    who = "import sys; print(sys.version, sys.base_prefix)"
    me = answer(sys.executable, "-c", who)
    names = ["python.exe", "python3.exe"] if os.name == "nt" else ["python3", "python"]
    found = [os.path.join(d, n) for d in os.environ.get("PATH", "").split(os.pathsep) if d for n in names]
    found = [p for p in found if os.path.exists(p) and os.path.isabs(p)]
    found.sort(key=lambda p: "WindowsApps" in p)  # Windows' own stand-ins for Python come last
    return next((p for p in found if answer(p, "-c", who) == me), sys.executable)


def hook(python, script, *args):
    path = "${CLAUDE_PROJECT_DIR}/.claude/hooks/" + script
    return {"type": "command", "command": python, "args": ["-X", "utf8", "-B", path] + [str(a) for a in args], "timeout": 30}


def ours(h):
    return any("/.claude/hooks/" in str(a) for a in h.get("args") or [])


def write_settings(python):
    data = {}
    if os.path.exists(SETTINGS):
        with io.open(SETTINGS, encoding="utf-8-sig") as f:
            data = json.loads(f.read() or "{}")
    wanted = {
        "SessionStart": [hook(python, "session_start.py", n, PARTS) for n in range(1, PARTS + 1)],
        "UserPromptSubmit": [hook(python, "turn.py")] + [hook(python, "card.py", n) for n in range(1, CARDS + 1)],
    }
    hooks = data.setdefault("hooks", {})
    for event, mine in wanted.items():
        others = [dict(g, hooks=[h for h in g.get("hooks", []) if not ours(h)]) for g in hooks.get(event, [])]
        hooks[event] = [{"hooks": mine}] + [g for g in others if g["hooks"]]
    with io.open(SETTINGS, "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(data, indent=2) + "\n")


def main():
    if sys.version_info < OLDEST:
        print("This Python is too old (%s). The scripts need %d.%d or newer." % (sys.version.split()[0], OLDEST[0], OLDEST[1]))
        return 1
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # Windows would trip over an accented name
    python = steady_path()
    trouble = []
    for script, args, given in (("session_start.py", ["1", str(PARTS)], '{"source": "startup"}'), ("turn.py", [], "{}"), ("card.py", ["1"], "{}")):
        code, out, err = answer(python, "-X", "utf8", "-B", os.path.join(HERE, script), *args, given=given)
        if code or err:
            trouble.append("%s doesn't run: %s" % (script, err or "it stopped with code %s" % code))
    if trouble:
        print("The scripts are NOT on. They were tried with %s, and:\n  %s" % (python, "\n  ".join(trouble)))
        return 1
    try:
        write_settings(python)
    except ValueError:
        print("The scripts are NOT on: .claude/settings.local.json isn't valid JSON. Mend or remove that file, then run this again.")
        return 1

    sys.path.insert(0, HERE)
    import scenes
    from names import PLAYERS
    from shared import list_events, load_counters, save_counters
    chat = os.environ.get("CLAUDE_CODE_SESSION_ID")
    begun = scenes.begun() or bool(list_events())
    if chat:  # the chat the setup runs in never becomes a chat for playing; one that a game is played in waits for ((BACK IN SCENE))
        c = load_counters()
        begun = begun and chat not in c.get("setup_chats", [])
        key = "ooc_sessions" if begun else "setup_chats"
        c[key] = ([s for s in c.get(key, []) if s != chat] + [chat])[-50:]
        save_counters(c)
    print("The scripts are on. They run with %s (Python %s)." % (python, sys.version.split()[0]))
    print("Player characters, as the scripts read them from Setting.md: %s." % (", ".join(PLAYERS) or "none yet"))
    print("They work from the next message on. The game's memory, and a changed Setting.md, load when a chat opens.")
    if chat and begun:
        print("This chat is out of character now. Tell the user that ((BACK IN SCENE)) takes them back to the story.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
