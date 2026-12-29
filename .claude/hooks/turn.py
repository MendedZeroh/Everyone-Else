"""The per-turn hook (Claude Code's UserPromptSubmit). Runs once for every message the user sends.

It answers each message with one short text:
  - a story message gets its roll on one line: Layout, Size ceiling, Opening, Ending and Trajectory (with anti-repeat
    rotation), a chance number (1-100), whether the thought window is open (every 3 to 5 story replies), and who is
    locked. What each result means is written once, in .claude/rules/turns.md.
  - Recall lists the recorded events and invented people the message touches, so they get read even if a search is
    forgotten: an event's title the first time in a conversation, only its number after that
  - with the first story message of a conversation, the past events that fit it best come along in full (card.py delivers
    them, and any pinned card there's no room for here)
  - a reminder to save when story/state.md hasn't changed for a while
And it handles the commands:
  - "((Record this scene))", "((audit))", "((REDO: note))", "((another take))" and "((THIS IS OOC))" bring their own
    instructions from .claude/on-command/, once per conversation. A redo keeps the last reply's roll.
  - "((BACK IN SCENE))" ends an out-of-character session. During one there are no rolls, and no counters move.
  - "((TAKE Name))" hands one of the narrator's characters to the user until "((RELEASE Name))" or "((RELEASE ALL))"
  - "((PIN 12 13))", "((PIN Name))" and "((UNPIN))" keep whole event cards in front of the narrator for a scene
  - "[story on]" and "[story off]" (or "[story]") switch story mode, for when a player character tells a story: the roll
    gets a Reaction, and .claude/on-command/story.md comes along. It and Ping-Pong mode switch each other off.
  - "[pp on]" and "[pp off]" (or "[pp]") switch Ping-Pong mode; "[line]", "[short]", "[long]", "[slow]" and
    "[thought]" shape one reply
  - "((SETUP))" brings the setup's instructions. Until Setting.md names the player characters, every message does.
Turns that Claude Code starts by itself (a background task reporting back, say) get nothing and count for nothing.
Who the player characters are, and which words are names in this story's world, names.py reads from Setting.md.
It also tells scenes.py which messages belong to the story, so every scene is kept word for word in story/scenes/, and has
backup.py copy the story folder each time a scene is recorded.

The text is also written to turn.md, next to this file, under the opening words of the message it was rolled for, so
the narrator can read it there if it never arrives. The counters live in turn_state.json, next to this file. Delete
that file to reset them.

Pipe-test it:
    echo '{"prompt":"Anna nods.","session_id":"test"}' | python -X utf8 .claude/hooks/turn.py
"""
import json, math, os, random, re, sys

import backup, scenes
from names import IN_FRONT, NOT_NAMES, OWN, OWN_TITLES, PLAYERS, TITLES, PLAYER_KEYS, PLAYER_WORDS, SAME, is_player, name_words, no_capitals, whole, without_article
from shared import (EVENTS, HERE, OOC, PP_CMD, ROOM, STORY, STORY_CMD, TAG, emit, for_session, incoming, list_events, load_counters,
                    on_command, read, save_counters, set_for_session, size, write_file)

TURN_FILE = os.path.join(HERE, "turn.md")
STORY_STATE = os.path.join(STORY, "state.md")
CAST = os.path.join(STORY, "cast.md")
SAVE_NUDGE_AFTER = 12  # story replies without a save before the reminder
RECALL_MAX = 5         # most events the recall net lists in one turn
OPENING_MAX = 3        # most past events handed over with the first story message of a conversation
CARRIERS = 3           # how many times the settings run card.py: that many events come along beside this script's own text
PIN_MAX = 15           # most scene events pinned at once
PIN_NAME_MAX = 6       # most recent events added by one ((PIN Name))
STICKY_NPC_MAX = 8     # most named people kept sticky across plain turns in a scene

# The names below are the ones turns.md defines. Repeats in a list make a result likelier.
LAYOUT_ROLL = ["Balanced", "Balanced", "Speech-led", "Speech-led", "Narration-led"]
SIZE_ROLL = ["Short", "Medium", "Medium", "Full"]
OPENING_ROLL = ["Dialogue-first", "Dialogue-first", "Mid-action", "Close-up", "Sensory hit", "Setting line"]
ENDINGS = {
    "Statement": "On a statement or order",
    "Action": "On action",
    "Mid-motion": "Mid-motion",
    "Environment": "On the environment",
    "Question": "On a question",
}
ENDING_ROLL = ["Action", "Action", "Statement", "Mid-motion", "Environment", "Question"]
TRAJECTORIES = {
    "Direct": "Direct Progression",
    "Subtext": "Subtext & Nuance",
    "Physical": "Physical Beat",
    "Recontextualize": "Recontextualize Detail",
}
TRAJECTORY_ROLL = ["Direct"] * 3 + ["Subtext"] * 3 + ["Physical"] * 3 + ["Recontextualize"]
# Story mode only: what the main listener does when the story stops. on-command/story.md defines these.
REACTION_ROLL = (["Asks"] * 4 + ["Takes a side"] * 3 + ["Doubts"] * 3 + ["Guesses ahead"] * 2 + ["Gets it wrong"] * 2
                 + ["A tale everyone knows"] * 2 + ["A memory"] * 2 + ["Nothing to say"])
ONCE_A_STORY = {"A tale everyone knows", "A memory"}

RECORD_WORDS = r"(?:please\s+)?record(?:\s+(?:this|the|that|current|our|last|whole|entire))*"
RECORD_CMD = re.compile(
    rf"(?:\(\(\s*{RECORD_WORDS}(?:(?:\s+(?:now|please))?\s*[.!?]?|\s+scene\b[^()]*(?:\([^()]*\)[^()]*)*)\s*\)\)"
    rf"|^\s*ooc\s*[:,-]?\s*{RECORD_WORDS}(?:\s+scene)?(?:\s+(?:now|please))?\s*[.!]?\s*$)",
    re.IGNORECASE | re.MULTILINE,
)
AUDIT_CMD = re.compile(r"(?:\(\(\s*audit\b([^()]*)\)\)|^\s*ooc\s*:?\s*audit\b(.*)$)", re.IGNORECASE | re.MULTILINE)
OOC_SESSION_ON = re.compile(r"^\s*\(\(\s*this\s+is\s+ooc\s*[.!]*\s*\)\)", re.IGNORECASE)
OOC_SESSION_OFF = re.compile(r"^\s*\(\(\s*back\s+in(?:\s+the)?\s+scene\s*[.!]*\s*\)\)", re.IGNORECASE)
REDO = re.compile(r"^\s*\(\(\s*redo\b", re.IGNORECASE)
ANOTHER = re.compile(r"\banother\s+take\b(?!\s+(?:on|about)\b(?!\s+(?:this|that|it|(?:the|your|my)\s+(?:last|reply|scene))\b))", re.IGNORECASE)
AGAIN = re.compile(  # a redo in plain words, as an order to the narrator: "((She wouldn't say that. Try again.))"
    r"(?:^\s*\(\(\s*|[.!?;:,—–-]\s+|\bplease\s+|\b(?:can|could|would)\s+you\s+)"
    r"(?:(?:try|do|write)\s+(?:(?:that|this|it)\s+(?:(?:one|reply|line)\s+)?)?again\b(?!\s+(?:with|at|on|in|to)\b)|re-?do\b|re-?write\b)",
    re.IGNORECASE,
)
SETUP_CMD = re.compile(r"\(\(\s*set[\s-]?up(?:\s+(?:the\s+)?(?:game|engine|scripts))?(?:\s+again)?\s*[.!?]*\s*\)\)", re.IGNORECASE)
TAKE_CMD = re.compile(r"\(\(\s*take\s+([^()]+?)\s*\)\)", re.IGNORECASE)
RELEASE_CMD = re.compile(r"\(\(\s*release\s+([^()]+?)\s*\)\)", re.IGNORECASE)
PIN_CMD = re.compile(r"\(\(\s*pin\s+([^()]+?)\s*\)\)", re.IGNORECASE)
UNPIN_CMD = re.compile(r"\(\(\s*unpin(?:\s+([^()]+?))?\s*[.!]*\s*\)\)", re.IGNORECASE)

ARCHIVE = None  # this message's scenes.Archive
OPENING = []  # the numbers of the past events that come along with this message
STORY_TURN = {}  # what this message is to the scene: its kind, the user's own words, and a redo's note


def for_the_scene(kind, text="", note=""):
    STORY_TURN.update(kind=kind, text=scenes.strip_notes(text), note=note.strip())


def aside_for_the_scene(body, plainly="aside"):
    for_the_scene("another" if AGAIN.search(body) else plainly, body, body)


def state_mtime():
    try:
        return os.path.getmtime(STORY_STATE)
    except OSError:
        return None


# --- what the reply gets -------------------------------------------------------------------------------------------

def react(c, advance=True, instead=False):
    """Story mode: a Reaction, never the last one again, and some only once a story. instead=True: another take, so it
    stands in for the last one."""
    told = list(c.get("story_told", []))
    spent = ONCE_A_STORY & set(told[:-1] if instead else told)
    chosen = random.choice([r for r in REACTION_ROLL if r not in spent and r not in told[-1:]])
    if advance:
        c["story_told"] = (told[:-1] if instead else told) + [chosen]
    return chosen


def roll(c, tags, window, advance=True, instead=False):
    """Rolls everything for one reply. With advance=False the rotation doesn't move on."""
    layout = random.choice(LAYOUT_ROLL)
    if layout == "Narration-led" and c.get("last_layout") == layout:
        layout = "Balanced"

    chosen = random.choice(SIZE_ROLL)
    if "long" in tags:
        chosen = "Full ([long])"
    elif "short" in tags:
        chosen = "Short ([short])"

    before = list(c.get("recent_openings", []))
    opening = random.choice(OPENING_ROLL)
    senses = ("Sensory hit", "Setting line")
    if opening in senses and before[-1:] and before[-1] in senses:
        opening = "Dialogue-first"
    elif opening == "Close-up" and before[-1:] == ["Close-up"]:
        opening = "Dialogue-first"
    elif opening == "Mid-action" and before[-2:] == ["Mid-action", "Mid-action"]:
        opening = "Dialogue-first"
    elif opening == "Dialogue-first" and before[-2:] == ["Dialogue-first", "Dialogue-first"]:
        opening = "Mid-action"

    ending = random.choice(ENDING_ROLL)
    if ending == "Question" and c.get("last_ending") == "Question":
        ending = random.choice(["Statement", "Action"])
    elif ending == "Environment" and c.get("last_ending") == "Environment":
        ending = random.choice(["Statement", "Action", "Mid-motion"])

    reaction = react(c, advance, instead) if c.get("story") else None
    if reaction == "Asks":  # the only way to a question in story mode
        ending = "Question"
    elif reaction and ending == "Question":
        ending = random.choice(["Statement", "Action"])

    trajectory = random.choice(TRAJECTORY_ROLL)
    if advance:
        c["last_layout"] = layout
        c["recent_openings"] = (before + [opening])[-2:]
        c["last_ending"] = ending
    return {
        "layout": layout, "size": chosen, "opening": opening, "ending": ending, "trajectory": trajectory,
        "chance": random.randint(1, 100), "window": bool(window), "slow": "slow" in tags, "reaction": reaction,
    }


def locked(c):
    """Who is under the role lock, and which event cards are pinned for the scene."""
    taken = c.get("taken", [])
    text = "Locked: " + ", ".join(PLAYERS + taken)
    if taken:
        text += f" (the user is also playing {', '.join(taken)})"
    if c.get("pinned"):
        text += " · Pinned: " + ", ".join(f"{int(n):04d}" for n in sorted(c["pinned"]))
    return text


def shape(mode, r, c, lead):
    """One line: the roll, or what stands in for it, and who is locked."""
    if mode == "pp":
        return f"{lead}Ping-Pong mode, no roll: one character's bare spoken line, then the footer · {locked(c)}"
    if mode == "line":
        return f"{lead}[line], no roll: one character's quick spoken line, then the footer · {locked(c)}"
    bits = [
        f"Layout: {r['layout']}", f"Size: {r['size']}", f"Opening: {r['opening']}", f"Ending: {ENDINGS[r['ending']]}",
        f"Trajectory: {TRAJECTORIES[r['trajectory']]}", f"Chance: {r['chance']}",
        f"Thought window: {'OPEN' if r['window'] else 'closed'}",
    ]
    if r.get("reaction"):
        bits.insert(0, f"Reaction: {r['reaction']}")
    if r.get("slow"):
        bits.append("[slow]: stay in this moment")
    return lead + " · ".join(bits + [locked(c)])


FRESH = "Roll for this reply, replacing every earlier one: "


def instructions(name, sid, c):
    """An on-command text in full the first time in a conversation, and a pointer to it after that."""
    given = for_session(c, "given", sid)
    if name in given:
        return f"Follow the instructions from `.claude/on-command/{name}`, given earlier in this conversation (read the file again if they're gone)."
    set_for_session(c, "given", sid, given + [name])
    return on_command(name)


# --- commands that can ride on any message -------------------------------------------------------------------------

def apply_pp(prompt, c):
    """Handles [pp on], [pp off], and bare [pp] toggles. Returns (cleaned_prompt, changed_to_or_None)."""
    changed = None
    for m in PP_CMD.finditer(prompt):
        arg = (m.group(1) or "").lower()
        c["pp"] = True if arg == "on" else False if arg == "off" else not bool(c.get("pp", False))
        changed = c["pp"]
        if changed:
            c["story"] = False
    return PP_CMD.sub("", prompt).strip(), changed


def apply_story(prompt, c):
    """Handles [story on], [story off], and bare [story] toggles. Returns (cleaned_prompt, changed_to_or_None)."""
    changed = None
    for m in STORY_CMD.finditer(prompt):
        arg = (m.group(1) or "").lower()
        changed = c["story"] = arg == "on" if arg else not c.get("story", False)
        c["story_told"] = []  # a new story, or none
        if changed:
            c["pp"] = False
    return STORY_CMD.sub("", prompt).strip(), changed


STORY_OVER = "Story mode is off, from this reply on: no Reaction, and nothing on its page applies any more. Ordinary talk rules."


def with_story(r, c, sid):
    """Story mode's page, beside a roll that carries a Reaction."""
    return ["", instructions("story.md", sid, c), ""] if isinstance(r, dict) and r.get("reaction") else []


NOT_A_PERSON = set("""it its your you us me my we our that this these those them him her his a an some more less note care
    out off back away up down into from another one control turns time""".split())
THE_WHAT = set("scene story next last first rest reply time pace talk part conversation moment long short".split())
ELSEWHERE = set("""outside inside upstairs downstairs home along there here away back out off in up down over forward aside slow slowly easy
    with to further apart""".split())
IN_NAMES = set("""sir dame lord lady king queen prince princess master mr mrs ms miss dr doctor professor captain commander colonel
    admiral lieutenant sergeant detective inspector constable sheriff reverend old young of the""".split()) | {t.lower() for t in OWN_TITLES}
SMALL = set("van von vom zu zum zur der den de des du del della di da do dos la le el al bin ibn ben ap ter ten y".split())  # "Vincent van Gogh"


def people_in(arg):
    """The names a ((TAKE ...)) or ((RELEASE ...)) gives, or [] when it's an ordinary aside, like "take it slow"."""
    names = [n for n in re.split(r"\s*[,&]\s*|\s+and\s+", re.sub(r"^over\s+", "", arg, flags=re.IGNORECASE).strip(" .!?,;:\n")) if n]
    for n in names:
        w = n.lower().split()
        if len(w) > 4 or w[0] in NOT_A_PERSON or w[-1] in ELSEWHERE or (w[0] == "the" and (len(w) == 1 or w[1] in THE_WHAT)):
            return []
        # Three words or more have to look like a name: capitals, or a title in front.
        if len(w) > 2 and w[0] not in IN_NAMES - {"the", "of"} and not all(x[0].isupper() or x.lower() in IN_NAMES or (x in SMALL and n[0].isupper()) for x in n.split()):
            return []
    return names


def apply_takeovers(prompt, c):
    """Handles ((TAKE Name)), ((RELEASE Name)) and ((RELEASE ALL)) anywhere in the message, in the order they're typed.
    Returns the message without them, and notes on what changed."""
    taken = [t for t in c.get("taken", []) if not is_player(t)]  # someone who has become a player character since isn't taken any more
    notes = []
    found = sorted([*TAKE_CMD.finditer(prompt), *RELEASE_CMD.finditer(prompt)], key=lambda m: m.start())
    moves = [(m, name) for m in found for name in people_in(m.group(1))]
    used = []
    for m, name in moves:
        # "((Release the hostage))" is an aside: nobody by that name is taken, and it isn't written like a name.
        if m.re is RELEASE_CMD and name[0].islower() and name.lower() not in [t.lower() for t in taken] + ["all", "everyone", "everybody"]:
            continue
        used.append(m)
        if m.re is RELEASE_CMD:
            if name.lower() in ("all", "everyone", "everybody"):
                notes.append(f"Released: {', '.join(taken)} {'is' if len(taken) == 1 else 'are'} yours to play again, from where the user's last message left them." if taken else "The user isn't playing anyone they took, so there's nobody to release.")
                taken = []
            elif name.lower() in [t.lower() for t in taken]:
                stored = next(t for t in taken if t.lower() == name.lower())
                taken = [t for t in taken if t != stored]
                notes.append(f"Released: {stored} is yours to play again, from where the user's last message left them.")
            else:
                notes.append(f"Not taken: the user isn't playing {name}, so there's nothing to release.")
        elif is_player(name):
            notes.append(f"{name} is always the user's; nothing to take.")
        elif name.lower() in [t.lower() for t in taken]:
            notes.append(f"The user is already playing {name}; nothing changes.")
        else:
            taken.append(name)
            notes.append(
                f"Taken: the user now plays {name}. Until ((RELEASE {name})), {name} is under the role lock exactly like "
                f"the player characters: no words, moves, reflexes, feelings, thoughts or choices from you, frozen where the user's "
                f"last message left them, and seen strictly from outside with zero interiority. Your people know only what {name} says and does."
            )
    c["taken"] = taken
    for m in dict.fromkeys(reversed(used)):  # an ordinary aside stays in the message
        prompt = prompt[:m.start()] + prompt[m.end():]
    return prompt.strip(), notes


def name_tokens(text):
    """Proper-name words in a 'Who:' list or a cast card, minus titles, common words and the player characters. Somebody who
    has nothing else is found by the title: "Captain", "Chief Inspector", or "Mrs Bennet" beside Elizabeth Bennet."""
    found = set()
    for p in (name_words(p) for p in re.split(r"[;,；，、]", re.sub(r"\([^)]*\)|（[^）]*）", "", text))):
        own = {t for t in p if t not in NOT_NAMES and t not in PLAYER_WORDS}
        if not own and set(p) & (TITLES - OWN_TITLES) and not is_player(" ".join(p)):
            own = {" ".join(t for t in p if t in TITLES - OWN_TITLES or t in PLAYER_WORDS)}
        found |= own
    return found


NOT_ASKING = r"(?!\s+(?:I|you|he|she|it|we|they|the|this|that|there|your|my|his|her|our|their)\b)"  # "Will you wait?" names nobody


def named_in(names, text):
    """The names a text mentions, under whichever name it calls them."""
    pattern = lambda x: whole(x) + (rf"(?:(?<=\w {x})|{NOT_ASKING})" if x in ("Will", "May") else "")  # "She tells Will the news" does
    return {n for n in names if any(re.search(pattern(x), text) for x in SAME.get(n, (n,)))}


def event_terms(head):
    """Names (matched case-sensitively) and phrases (matched case-insensitively) from an event's header lines."""
    names, phrases = set(), set()
    for line in head.splitlines():
        key, _, rest = line.partition(":")
        key = key.strip().lower()
        if key == "who":
            names |= name_tokens(rest)
        elif key == "where":
            for part in re.split("[,，、]", re.sub(r"\([^)]*\)", "", rest)):
                part = part.strip()
                if len(part) >= 4 and any(x.isupper() for x in part) or no_capitals(part):  # proper places only, not "the yard"
                    phrases.add(part.lower())
        elif key == "keys":
            for part in re.split("[,，、]", re.sub(r"\([^)]*\)", "", rest)):
                part = part.strip().strip('"').lower()
                if (len(part) >= 4 or no_capitals(part)) and part not in PLAYER_KEYS:
                    phrases.add(part)
    return names, phrases


def fitting_events(message, c):
    """The past events that fit the opening of a scene best, at most OPENING_MAX, oldest first. People count most, then the
    place, then keywords; a match that few events share says more than one that many do; and later events come before
    earlier ones. If the message names nobody, the people of the scene still being played count. What's left is filled up
    with the last events the player character in the message was in."""
    events, low = list_events(), message.lower()
    said = lambda word, text: re.search(whole(word), text)
    line = lambda head, key: next((l for l in head.splitlines() if l.lower().startswith(key)), "")
    terms, count = {}, {}
    for num, _, _, head in events:
        people, _ = event_terms(line(head, "who:"))
        _, places = event_terms(line(head, "where:"))
        _, things = event_terms(line(head, "keys:"))
        terms[num] = (people, places, things - {p.lower() for p in people}, line(head, "who:"))
        for kind, words in zip("ptk", terms[num]):
            for w in words:
                count[kind, w] = count.get((kind, w), 0) + 1
    rare = lambda kind, words: sum(math.log((len(events) + 1) / count[kind, w]) for w in words)
    known = {p for people, *_ in terms.values() for p in people}
    here = named_in(known, message) or known & set(c.get("scene_npcs", []))
    everyone = {p.lower() for p in known}
    fits = []
    for age, (num, _, _, _) in enumerate(events, 1):
        people, places, things, _ = terms[num]
        people = people & here
        places = {p for p in places if said(p, low)}
        things = {k for k in things if k not in everyone and said(k, low)}
        fit = 3 * rare("p", people) + 2 * rare("t", places) + rare("k", things)
        if fit >= 3 and (people or places or len(things) > 1):
            fits.append((fit + 1.5 * age / len(events), num))
    pinned = set(c.get("pinned", []))
    chosen = [num for _, num in sorted(fits, reverse=True) if num not in pinned][:OPENING_MAX]
    named = [w for p in PLAYERS if any(said(w, message) for w in OWN[p]) for w in OWN[p]]
    with_them = named or ([] if chosen else [t.split()[-1] for t in c.get("taken", [])] or [w for p in PLAYERS for w in OWN[p]])
    for num, *_ in reversed(events):
        if len(chosen) < OPENING_MAX and num not in chosen and num not in pinned and named_in(with_them, terms[num][3]):
            chosen.append(num)
    return sorted(chosen)


BY_ANY_NAME = {name.lower(): people for name, people in SAME.items()}
RANGE = re.compile(r"\b(\d{1,4})\s*(?:-|–|—|to|through|thru)\s*(\d{1,4})\b", re.IGNORECASE)
FILLER = set("the and all events event scene cards card this that these those for to from with in on of please also too again now just".split())


def match_pin_arg(arg, evs, most=PIN_NAME_MAX):
    """Parses a ((PIN ...)) or ((UNPIN ...)) argument (event numbers and/or names) into (matched_nums, missing_terms, name_words)."""
    by_num = {num for num, _, _, _ in evs}
    matched, missing, name_words = [], [], set()
    arg = RANGE.sub(lambda m: " ".join(str(n) for n in range(int(m[1]), int(m[2]) + 1)) if int(m[2]) - int(m[1]) < 50 else m[0], arg)
    for seg in re.split(r"[,;&]+", arg):
        seg = seg.strip()
        if not seg:
            continue
        for tok in re.findall(r"\b\d{1,4}\b", seg):
            n = int(tok)
            if n in by_num:
                if n not in matched:
                    matched.append(n)
            else:
                missing.append(tok)
        phrase = re.sub(r"\b\d{1,4}\b", "", seg).strip()
        if not phrase:
            continue
        words = [w for w in re.findall(r"[^\W\d_](?:[^\W_]|['’])+", phrase) if w.lower() not in FILLER]
        words = [w for k, w in enumerate(words) if w.capitalize() not in IN_FRONT or k + 1 == len(words)]  # "Captain Hale" is Hale
        if without_article(phrase).lower() in BY_ANY_NAME:
            words = [without_article(phrase)]
        if not words:
            if not re.search(r"\d", seg):
                missing.append(phrase)
            continue
        low_words = [{x.lower() for x in BY_ANY_NAME.get(w.lower(), (w,))} for w in words]  # each word, and what else it goes by
        name_words = name_words.union(*low_words)
        # First choice: events whose Who line has every word. Otherwise: the title and header lines.
        hits = []
        for num, title, _, head in reversed(evs):
            low_names = {n.lower() for n in event_terms(head)[0]}
            if all(w & low_names for w in low_words):
                hits.append(num)
        if not hits:
            for num, title, _, head in reversed(evs):
                hay = (title + "\n" + head).lower()
                if all(any(re.search(whole(x), hay) for x in w) for w in low_words):
                    hits.append(num)
        if hits:
            matched += [n for n in hits[:most] if n not in matched]
        else:
            missing.append(phrase)
    return matched, missing, name_words


def apply_pins(prompt, c):
    """Handles ((PIN ...)) and ((UNPIN ...)) anywhere in the message. Returns (cleaned_prompt, notes)."""
    if not (PIN_CMD.search(prompt) or UNPIN_CMD.search(prompt)):
        return prompt, []
    evs = list_events()
    titles = {num: title for num, title, _, _ in evs}
    pinned = [int(n) for n in c.get("pinned", []) if int(n) in titles]
    loaded = c.get("pinned_loaded") if isinstance(c.get("pinned_loaded"), dict) else {}
    notes = []

    for m in sorted([*PIN_CMD.finditer(prompt), *UNPIN_CMD.finditer(prompt)], key=lambda m: m.start()):
        if m.re is UNPIN_CMD:
            arg = (m.group(1) or "").strip()
            if not arg or arg.lower() in ("all", "everything"):
                notes.append("Cleared all active scene pins and sticky scene recall." if pinned or c.get("scene_npcs") else "No active scene pins to clear.")
                pinned, loaded, c["scene_npcs"] = [], {}, []
                continue
            nums, missing, name_words = match_pin_arg(arg, [e for e in evs if e[0] in pinned], PIN_MAX)
            pinned = [n for n in pinned if n not in nums]
            loaded = {s: [n for n in ns if n not in nums] for s, ns in loaded.items()}
            if name_words and c.get("scene_npcs"):
                c["scene_npcs"] = [t for t in c["scene_npcs"] if t.lower() not in name_words]
            if nums:
                notes.append("Unpinned: " + ", ".join(f"{n:04d}" for n in sorted(nums)) + ".")
            if missing:
                notes.append("Not pinned: " + ", ".join(missing) + ".")
            continue
        nums, missing, _ = match_pin_arg(m.group(1).strip(), evs)
        asked_again = {n for n in nums if n in pinned}  # sent again after a rewind, say: hand the card over again too
        loaded = {s: [n for n in ns if n not in asked_again] for s, ns in loaded.items()}
        added, capped = [], False
        for n in nums:
            if n not in pinned:
                if len(pinned) < PIN_MAX:
                    pinned.append(n)
                    added.append(n)
                else:
                    capped = True
        pinned = sorted(set(pinned))
        if added:
            notes.append("Pinned for this scene: " + "; ".join(f"{n:04d} {titles[n]}" for n in sorted(added)) + ".")
        elif nums and not capped:
            notes.append("Already pinned for this scene: " + ", ".join(f"{n:04d}" for n in sorted(nums)) + ".")
        if capped:
            notes.append(f"Pin cap ({PIN_MAX}) reached; unpin older cards with ((UNPIN ...)) before adding more.")
        if missing:
            notes.append("No recorded event matched: " + ", ".join(missing) + ".")

    c["pinned"], c["pinned_loaded"] = pinned, loaded
    return UNPIN_CMD.sub("", PIN_CMD.sub("", prompt)).strip(), notes


def pinned_blocks(sid, c, room, cards):
    """Pinned cards this conversation hasn't had yet: in full while they fit in `room`, then through `cards` (the ones
    card.py delivers), and by path for the rest."""
    evs = {num: (title, fname) for num, title, fname, _ in list_events()}
    pinned = [n for n in sorted(set(int(n) for n in c.get("pinned", []))) if n in evs]
    already = set(for_session(c, "pinned_loaded", sid))
    to_load = [n for n in pinned if n not in already]
    if not to_load:
        return []
    out, overflow = [], []
    # Set aside the two lines around the cards, and every card's path, in case it has to be read by hand.
    room -= 300 + sum(size(evs[n][1]) + 16 for n in to_load)
    for n in to_load:
        fname = evs[n][1]
        block = f"===== story/events/{fname} (PINNED)\n{read(os.path.join(EVENTS, fname))}"
        if size(block) + 1 <= room:
            out.append(block)
            room -= size(block) + 1
        elif len(cards) < CARRIERS and size(block) <= ROOM:
            cards.append(fname)
        else:
            overflow.append(f"story/events/{fname}")
    if out:
        out.insert(0, "Pinned scene cards, loaded once for this conversation (what they record, happened):")
    if cards:
        out.append("More pinned scene cards come along in full. If one isn't there, read it before replying: " + "; ".join(f"story/events/{f}" for f in cards) + ".")
    if overflow:
        out.append("Pinned scene cards that didn't fit here. Read each in full before replying: " + "; ".join(overflow) + ".")
    set_for_session(c, "pinned_loaded", sid, sorted(already | set(to_load)))
    set_for_session(c, "recalled", sid, sorted(set(for_session(c, "recalled", sid)) | set(to_load)))
    return out


def recall(prompt, sid, c, track_scene=False):
    """Names the recorded events and invented people touched by this message, or by people still in this scene."""
    body = prompt.strip()
    low = body.lower()
    pinned = set(int(n) for n in c.get("pinned", []))
    cast_cards = [(card.strip(), name_tokens(card)) for card in re.findall(r"\*\*([^*]+)\*\*", read(CAST))]

    people, named = set(), set()
    for card, toks in cast_cards:
        hit = named_in(toks, body)
        if hit:
            people.add(card)
            named |= hit

    matches = []
    for num, title, _, head in list_events():
        names, phrases = event_terms(head)
        d_names = named_in(names, body)
        d_phrases = {p for p in phrases if re.search(whole(p), low)}
        named |= d_names
        matches.append((num, title, names, d_names, d_phrases))

    sticky = set()
    if track_scene:
        scene = [t for t in c.get("scene_npcs", []) if t not in named] + sorted(named)
        c["scene_npcs"] = scene[-STICKY_NPC_MAX:]
        sticky = set(c["scene_npcs"])

    hits = []
    for num, title, names, d_names, d_phrases in matches:
        if num in pinned:
            continue
        s_names = (names & sticky) - d_names
        score = 3 * len(d_names) + len(d_phrases) + 2 * len(s_names)
        if score:
            labels = sorted(d_names) + sorted(d_phrases) + [f"scene: {n}" for n in sorted(s_names)]
            hits.append((score, num, title, labels[:3]))
    hits.sort(key=lambda h: (-h[0], -h[1]))

    out = []
    known = set(for_session(c, "recalled", sid))
    shown = hits[:RECALL_MAX]
    if shown:
        new = [f"{num:04d} {title} ({', '.join(words)})" for _, num, title, words in shown if num not in known]
        again = [f"{num:04d}" for _, num, _, _ in shown if num in known]
        bits = (["; ".join(new)] if new else []) + (["again " + ", ".join(again)] if again else [])
        more = f" (and {len(hits) - RECALL_MAX} more: search for the rest)" if len(hits) > RECALL_MAX else ""
        out.append("Recall, read any that bear on this reply: " + "; ".join(bits) + more + ".")
        set_for_session(c, "recalled", sid, sorted(known | {num for _, num, _, _ in shown}))

    if sticky:
        people |= {card for card, toks in cast_cards if toks & sticky}
    fresh = sorted(people - set(for_session(c, "recalled_people", sid)))
    if fresh:
        out.append("Recall, invented people with a card in story/cast.md: " + ", ".join(fresh) + ".")
        set_for_session(c, "recalled_people", sid, sorted(set(for_session(c, "recalled_people", sid)) | set(fresh)))
    return out


# --- putting it together -------------------------------------------------------------------------------------------

def redo_mode(tags, pp_changed, c):
    """Which kind of reply a redo or another take should be: the last one's, unless the note says otherwise."""
    if "line" in tags:
        return "line"
    if tags & {"short", "long", "thought"}:
        return "normal"
    if pp_changed is not None:
        return "pp" if pp_changed else "normal"
    return c.get("last_mode") or "normal"


def restart_countdown(tags, c):
    """A [thought] on a redo or another take starts the automatic thought countdown again, like on any other reply."""
    if "thought" in tags and "line" not in tags:
        c["thought_in"] = random.randint(3, 5)


def record_text(prompt, sid, c):
    c["pp"] = c["story"] = False
    c["story_told"] = []
    c["last_mode"] = "normal"
    beat = scenes.strip_notes(TAG.sub("", RECORD_CMD.sub("", prompt)))
    kept = scenes.guarded(lambda: ARCHIVE.finish(beat, sid in c.get("forks", [])), scenes.NOT_COPIED) if ARCHIVE else scenes.NOT_COPIED
    if ARCHIVE:
        scenes.guarded(ARCHIVE.save)
    kept = kept + scenes.guarded(backup.make, backup.FAILED)  # now that the scene is filed, and before the narrator rewrites anything
    out = [
        "Out of character: the user wants the scene recorded (including any final beat above the command). Follow these "
        "instructions, then list what you recorded, one line per event, and write no story.",
        *kept, "", instructions("record.md", sid, c),
    ]
    taken = c.get("taken", [])
    if taken:
        out += ["", f"End the list with one line reminding them they're still playing {', '.join(taken)}, and that ((RELEASE ALL)) hands them back."]
    return out


def audit_text(prompt, sid, c):
    m = AUDIT_CMD.search(prompt)
    arg = (m.group(1) or m.group(2) or "").strip()
    evs = list_events()
    files = {num: f"story/events/{fname}" for num, _, fname, _ in evs}
    arg = RANGE.sub(lambda m: " ".join(str(n) for n in range(int(m[1]), int(m[2]) + 1)) if int(m[2]) - int(m[1]) < 50 else m[0], arg)
    nums = [int(t) for t in re.findall(r"\b\d{1,4}\b", arg)]
    targets = [files[n] for n in nums if n in files]
    targets += [f"story/{n}.md" for n in ("state", "notebook", "so-far", "cast", "lore", "writing") if re.search(rf"\b{n}(?:\.md)?\b", arg, re.IGNORECASE)]
    missing = [f"{n:04d}" for n in nums if n not in files]
    if not targets and not missing and evs and not arg.strip(" .!?:"):
        targets = [files[evs[-1][0]]]
    out = ["Out of character: the user wants an audit. Follow these instructions, and write no story."]
    if targets:
        out.append("Target: " + "; ".join(targets) + ".")
    if missing:
        out.append("No recorded event has the number " + ", ".join(missing) + ".")
    return out + ["", instructions("audit.md", sid, c)]


def setup_text(sid, c):
    """((SETUP)) in a game that's under way. It takes questions and answers, so the chat stays out of character until it's done."""
    c["ooc_sessions"] = ([s for s in c.get("ooc_sessions", []) if s != sid] + [sid])[-50:]
    return ["Out of character: the user wants to go through the setup, or to change something in it. Follow these instructions, and write no story. "
            "This chat stays out of character from here on. When everything's done, tell them that ((BACK IN SCENE)) takes them back to the story.",
            "", instructions("setup.md", sid, c)]


def before_the_game(prompt, sid, c):
    """What a message gets while there's no game to play yet: in a copy whose Setting.md names nobody, and in the chat the
    game was set up in, which began without the game's memory. None once the game is on."""
    chats = c.get("setup_chats", [])
    if not PLAYERS and (list_events() or scenes.begun()):
        return ["Out of character, and no story for now: the line \"Player characters:\" in Setting.md is empty or missing, so nobody is "
                "locked. Tell the user, and put the names back together with them."]
    if not PLAYERS:
        c["setup_chats"] = chats if sid in chats else (chats + [sid])[-50:]
        return ["Out of character, with no story and no rolls: this copy isn't set up yet, because Setting.md names no player characters. "
                "Whatever this message says, go on with the setup.", "", instructions("setup.md", sid, c)]
    if sid in chats and not OOC_SESSION_OFF.match(prompt):
        return ["Out of character, with no story and no rolls: this is the chat the game was set up in, so its memory isn't loaded here. "
                "Finish or change what the user asks for, as `.claude/on-command/setup.md` says. To play, they start a new chat in this folder. "
                "If the story was already being played in this chat, tell them that ((BACK IN SCENE)) goes on with it here."]
    c["setup_chats"] = [s for s in chats if s != sid]
    return None


def compose(prompt, sid, c):
    """Everything the narrator gets for a new message, as lines. Updates the counters in c."""
    mine = for_session(c, "last", sid)  # this chat's own last story reply; a new chat goes on from the newest anywhere
    if mine:
        c["last_mode"], c["last_roll"] = mine
    # Take-overs and scene pins can ride on any message, so they're handled first and stripped out.
    if RECORD_CMD.search(prompt) and not REDO.match(TAG.sub("", prompt)):  # the old scene's pins go; any typed here are for the next one
        c["pinned"], c["pinned_loaded"], c["scene_npcs"] = [], {}, []
    prompt, take_notes = apply_takeovers(prompt, c)
    prompt, pin_notes = apply_pins(prompt, c)
    setup = take_notes + pin_notes

    # A whole session out of character: switched on by ((THIS IS OOC)), off by ((BACK IN SCENE)).
    sessions = c.get("ooc_sessions", [])
    opening_ooc = bool(OOC_SESSION_ON.match(prompt))
    if opening_ooc:
        c["ooc_sessions"] = sessions if sid in sessions else (sessions + [sid])[-50:]
        prompt = OOC_SESSION_ON.sub("", prompt, count=1).strip()
    elif OOC_SESSION_OFF.match(prompt):
        c["ooc_sessions"] = [s for s in sessions if s != sid]
        prompt = OOC_SESSION_OFF.sub("", prompt, count=1).strip()
        if not prompt:
            return setup + ["Back in scene: the out-of-character session is over. Say so in one short line; the story picks up from the user's next message."]
    if opening_ooc or sid in c.get("ooc_sessions", []):
        note = ["Out-of-character session: no story, no rolls, no footer, until ((BACK IN SCENE)). Nothing in story/ changes unless the user asks."]
        if (opening_ooc or "ooc-session.md" not in for_session(c, "given", sid)) and not SETUP_CMD.search(prompt):  # one page at a time
            note += ["", instructions("ooc-session.md", sid, c), ""]
        prompt, pp_changed = apply_pp(prompt, c)
        if pp_changed is not None:
            setup.append(f"Note: Ping-Pong mode is now {'ON ([pp on])' if pp_changed else 'OFF ([pp off])'} for upcoming story turns.")
        prompt, story_changed = apply_story(prompt, c)
        if story_changed is not None:
            setup.append(f"Note: story mode is now {'ON ([story on])' if story_changed else 'OFF ([story off])'} for upcoming story turns.")
        if RECORD_CMD.search(prompt):
            return note + setup + record_text(prompt, sid, c)
        if AUDIT_CMD.search(prompt):
            return note + setup + audit_text(prompt, sid, c)
        if SETUP_CMD.search(prompt):
            return note + setup + setup_text(sid, c)
        return note + setup + recall(prompt, sid, c)

    if setup and not prompt:
        return setup + ["Acknowledge it in one short out-of-character line; the story goes on from the user's next message."]

    prompt, story_changed = apply_story(prompt, c)
    prompt, pp_changed = apply_pp(prompt, c)
    if story_changed and not c["story"]:  # a [pp on] in the same message had the last word
        story_changed = None
    if story_changed is not None and not prompt:
        setup.append("Story mode ON ([story on]): acknowledge in one short out-of-character line; it starts with the user's next message, until [story off]."
                     if story_changed else
                     "Story mode OFF ([story off]): acknowledge in one short out-of-character line. " + STORY_OVER.replace("from this reply on", "from the user's next message on"))
        if pp_changed is None:
            return setup
    if pp_changed is not None and not prompt:
        return setup + [
            "Ping-Pong mode ON ([pp on]): acknowledge in one short out-of-character line; every story reply from the user's next message onward is a bare-dialogue volley until [pp off]."
            if pp_changed else
            "Ping-Pong mode OFF ([pp off]): acknowledge in one short out-of-character line; story replies return to normal rolled turns from the user's next message onward."
        ]

    tags = {t.lower() for t in TAG.findall(prompt)}
    body = TAG.sub("", prompt).strip()
    out = list(setup)
    if story_changed is False:
        out.append(STORY_OVER)

    # ((REDO: ...)): the last story reply, reworked to the user's note, in the same shape. Not a new turn.
    if REDO.match(body):
        before = c.get("last_mode") or "normal"
        mode = c["last_mode"] = redo_mode(tags, pp_changed, c)
        r, lead = None, "Shape for the redo: "
        if mode == "normal":
            r = c.get("last_roll")
            if isinstance(r, dict):
                r = dict(r, window=r["window"] or "thought" in tags, slow=r["slow"] or "slow" in tags)
                if tags & {"short", "long"}:
                    r["size"] = "Full ([long])" if "long" in tags else "Short ([short])"
                if c.get("story") and not r.get("reaction"):  # switched on with the redo
                    r["reaction"] = react(c)
                    r["ending"] = "Question" if r["reaction"] == "Asks" else "Statement" if r["ending"] == "Question" else r["ending"]
                elif not c.get("story"):
                    r["reaction"] = None
                lead = "Same roll as the reply being redone: "
            else:
                lead = ("Switching to a rolled reply. " if before != "normal" or tags & {"short", "long"} else "No earlier roll on record. ") + FRESH
                r = roll(c, tags, "thought" in tags, advance=False)
        c["last_roll"] = r
        restart_countdown(tags, c)
        for_the_scene("redo", body, re.sub(r"^\(\(\s*redo\s*:?\s*|\s*\)\).*$", "", body, flags=re.IGNORECASE | re.DOTALL))
        out += ["Redo: the user wants your last story reply reworked, as their note in this message says. Send only the reworked reply.",
                "", instructions("redo.md", sid, c), *with_story(r, c, sid), "", shape(mode, r, c, lead)]
        offer = for_session(c, "offered", sid)
        if offer and not tags:
            out.append(shape(offer[0], offer[1], c, "But if that reply is the one you wrote for the user's aside, its roll was: "))
        return out + recall(body, sid, c, track_scene=True)

    if RECORD_CMD.search(prompt):
        return out + record_text(prompt, sid, c)

    if SETUP_CMD.search(prompt):
        return out + setup_text(sid, c)

    if OOC.match(body) and ANOTHER.search(prompt):
        mode = c["last_mode"] = redo_mode(tags, pp_changed, c)
        r = None
        if mode == "normal":
            last = c.get("last_roll") if isinstance(c.get("last_roll"), dict) else {}
            r = roll(c, tags | ({"slow"} if last.get("slow") else set()), "thought" in tags or last.get("window", False), instead=True)
        c["last_roll"] = r
        restart_countdown(tags, c)
        for_the_scene("another", body)
        out += ["Another take: write a fresh version of your last story reply from this new roll. The old version never happened. Send only the new reply.",
                "", instructions("redo.md", sid, c), *with_story(r, c, sid), "", shape(mode, r, c, FRESH if mode == "normal" else "")]
        return out + recall(body, sid, c, track_scene=True)

    if OOC.match(prompt) and AUDIT_CMD.search(prompt):
        return out + audit_text(prompt, sid, c)

    if OOC.match(prompt):
        aside_for_the_scene(body)
        if pp_changed is not None:
            out.append(f"Note: Ping-Pong mode is now {'ON ([pp on])' if pp_changed else 'OFF ([pp off])'} for upcoming story turns.")
        out.append("Out of character: the user is talking to you, not playing. Answer as yourself, plainly and briefly, and write no story unless they ask for it.")
        out += recall(body, sid, c)
        bounce = bool(c.get("pp")) and not (tags & {"short", "long", "thought"})
        r = None if bounce else roll(c, tags, "thought" in tags, advance=False)
        out.append(shape("pp" if bounce else "normal", r, c, "If they do ask for story: "))
        set_for_session(c, "offered", sid, ["pp" if bounce else "normal", r])
        return out

    if OOC.match(body):  # an aside with a tag in front
        aside_for_the_scene(body, "story" if scenes.strip_notes(body) else "aside")
    else:
        for_the_scene("story", body)
    # A story turn: advance the counters (the thought countdown holds during [line] and [pp on] replies).
    m = state_mtime()
    if m != c.get("state_mtime"):
        c["state_mtime"] = m
        c["since_save"] = 0
    thought_in = c.get("thought_in")
    if not isinstance(thought_in, int):
        thought_in = random.randint(3, 5)

    if "line" in tags:
        mode = "line"
    elif c.get("pp") and not (tags & {"short", "long", "thought"}):
        mode = "pp"
    else:
        mode = "normal"
    c["last_mode"] = mode
    if mode != "pp":
        c["since_save"] = c.get("since_save", 0) + 1
    r = None
    if mode == "normal":
        thought_in -= 1
        window = thought_in <= 0 or "thought" in tags
        if window:
            thought_in = random.randint(3, 5)
        r = roll(c, tags, window)
    c["thought_in"] = thought_in
    c["last_roll"] = r  # kept for ((REDO)), which reuses it
    set_for_session(c, "offered", sid, [])
    out.append(shape(mode, r, c, FRESH if mode == "normal" else ""))
    out += with_story(r, c, sid)
    if not for_session(c, "opened", sid):  # the first story message of this conversation
        OPENING[:] = fitting_events(body, c)
        set_for_session(c, "opened", sid, list(OPENING) or [0])
        for key in ("recalled", "pinned_loaded"):
            set_for_session(c, key, sid, sorted(set(for_session(c, key, sid)) | set(OPENING)))
    out += recall(body, sid, c, track_scene=True)
    if mode != "pp" and c["since_save"] >= SAVE_NUDGE_AFTER:
        out.append(f"Save due: story/state.md hasn't changed in {c['since_save'] - 1} replies.")
    return out


def main():
    try:
        data = json.load(sys.stdin)
    except Exception:
        data = {}
    if not isinstance(data, dict):
        data = {}
    prompt, key = incoming(data)
    if not prompt:
        return
    sid = key[0]

    c = load_counters()
    current = c.get("current") if isinstance(c.get("current"), dict) else {}
    if key[1] and current.get("key") == key:  # the same message handed over twice: same answer, no new turn
        emit("UserPromptSubmit", current.get("text", ""))
        return

    global ARCHIVE
    ARCHIVE = scenes.guarded(lambda: scenes.Archive(sid, data.get("transcript_path"), key[1], prompt))
    lines = before_the_game(prompt, sid, c)
    if lines is None:
        if ARCHIVE and (sid not in c.get("ooc_sessions", []) or RECORD_CMD.search(prompt) or OOC_SESSION_OFF.match(prompt)):
            scenes.guarded(ARCHIVE.fetch)
        lines = compose(prompt, sid, c)
    if ARCHIVE:
        scenes.guarded(lambda: ARCHIVE.log(**STORY_TURN) if STORY_TURN else ARCHIVE.pass_by())
        scenes.guarded(ARCHIVE.save)
    set_for_session(c, "last", sid, [c.get("last_mode"), c.get("last_roll")])
    cards = []
    lines += pinned_blocks(sid, c, ROOM - 700 * bool(OPENING) - size("\n".join(lines)) - 1, cards)
    if OPENING:  # beside any pinned cards, while there's room
        names = {num: fname for num, _, fname, _ in list_events()}
        cards += [names[n] for n in OPENING][:CARRIERS - len(cards)]
        lines.append("Past events that fit this opening come along in full, so you know them. If one isn't there, read it before replying: "
                     + "; ".join(f"story/events/{names[n]}" for n in OPENING) + ".")
    text = "\n".join(lines)
    c["current"] = {"key": key, "text": text, "cards": cards}
    save_counters(c)
    write_file(TURN_FILE, f"Rolled by the turn hook for the message that begins: \"{' '.join(prompt.split())[:80]}\"\n\n{text}\n")
    emit("UserPromptSubmit", text)


if __name__ == "__main__":
    main()
