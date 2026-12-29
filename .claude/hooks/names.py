"""Who is who in this game. Everything that belongs to one particular story stands in Setting.md, on three lines under
"Names", and is read from there:
  Player characters: Anna Berg; Tom        the user's own characters, always locked
  Same person: Elizabeth = Liz             short names and bynames
  Not names: Samurai; Daimyo; Kyoto        words that look like a name in a Who line but aren't: titles, parts of places
"""
import os, re

from shared import ROOT, read

SETTING = os.path.join(ROOT, "Setting.md")
TEXT = read(SETTING)

TITLES = set("""Sir Dame Lord Lady King Queen Prince Princess Duke Duchess Count Countess Baron Baroness Earl Emperor Empress
    Master Mistress Mister Mr Mrs Ms Miss Madam Madame Dr Doctor Professor Captain Commander Major Colonel General Admiral
    Lieutenant Sergeant Serjeant Corporal Private Officer Detective Inspector Constable Sheriff Deputy Marshal Agent Chief
    Judge Nurse Reverend Pastor Bishop Abbot Mother Father Brother Sister Uncle Aunt Grandmother Grandfather Cousin Saint St
    President Minister Senator Governor Mayor Director Chancellor Ambassador""".split())
NOT_NAMES = TITLES | set("""The And But For Not His Her Their Your My Our Its He She It We They You An As At By From In Into Of On
    Or To Up With No All Any Both Each Every Everyone Everybody Nobody Some Someone Several Various Other Others Another
    First Second Third Last Oh Do Go So
    Old Young Big Little Great Grand New Day Night North South East West Northern Southern Eastern Western
    House Castle Tower Gate Court Harbor Harbour Keep Quay Street Road Avenue Square Station Hotel Inn Office Hospital School
    University Palace Port City Town Village Market Dock Docks Deck""".split())
NOTHING = {"", "none", "none yet", "nobody", "no one", "nothing", "tbd", "-", "–", "—", "…", "..."}


COLORS = not re.search(r"^[ \t>*_#-]*dialogue colou?rs?[ \t*_]*:[ \t*_]*(?:off|no|none)\b", TEXT, re.IGNORECASE | re.MULTILINE)  # the switch in Setting.md


def on_line(label):
    """What Setting.md says on one of the three lines, without any markup and without (remarks in brackets)."""
    m = re.search(rf"^[ \t>*_#-]*{label}[ \t*_]*:(.*)$", TEXT, re.IGNORECASE | re.MULTILINE)
    return re.sub(r"\s*\([^)]*\)|[*_`\"“”„]", "", m[1]).strip() if m else ""


def entries(text, between):
    """The entries on a line, without the empty ones and those that only say there aren't any."""
    found = (re.sub(r"(?<=[^\W\d_]{3})\.$", "", e.strip()) for e in re.split(between, text))
    return list(dict.fromkeys(e for e in found if e.lower() not in NOTHING))


def no_capitals(text):
    """True for a script that has none, such as Chinese, Hindi or Arabic."""
    return text.lower() == text.upper() and any(x.isalpha() for x in text)


def name_words(text):
    """The words with a capital in a text, in any alphabet. "O'Brien" gives Brien, and "Tom's" gives Tom. In a script without
    capitals, every word."""
    text = re.sub(r"['’]s\b|(?<=[^\W\d_])['’](?=[^\W\d_a-z])", " ", text)
    return [w for w in re.findall(r"(?<!\w)[^\W\d_][^\W_]+(?:['’][^\W\d_]+)*", text) if w[0].isupper() or no_capitals(w)]


def whole(word):
    """The pattern for a name or a phrase that stands by itself. Scripts without capitals may write words together."""
    return re.escape(word) if no_capitals(word) else r"(?<!\w)" + r"\.?\s+".join(map(re.escape, word.split())) + r"(?!\w)"


def without_article(name):
    return re.sub(r"^\s*(?:the|der|die|das|le|la|les|el|los|las|il|lo|het|de)\s+", "", name, flags=re.IGNORECASE).strip()


def one_word(name):
    """What a short name or a byname is found by: "Liz", "Fox" for "the Fox", but "Night King" as a whole."""
    bare = without_article(name)
    words = name_words(bare) or [name.strip()]
    if len(words) > 1 and (bare != name.strip() or words[0] in NOT_NAMES - IN_FRONT):
        return bare
    return next((w for w in words if w not in NOT_NAMES), words[0])


OWN_TITLES = {re.sub(r"['’]s$", "", e) for e in entries(on_line("not (?:a )?names?"), r"[;,\s]+")}  # the ones only this world has
OWN_TITLES |= {t[:1].upper() + t[1:] for t in OWN_TITLES}
TITLES |= OWN_TITLES
NOT_NAMES |= OWN_TITLES
IN_FRONT = TITLES | {"Old", "Young", "Big", "Little"}  # what can stand in front of a name: "Captain Hale" is Hale

SAME = {}  # each name, and everything the same person goes by
for people in entries(on_line("same (?:person|persons|people)"), ";"):
    pieces = people.split(",")
    for group in pieces if all("=" in p for p in pieces) else [people.replace(",", "=")]:
        group = [one_word(n) for n in group.split("=") if n.strip()]
        for n in group:
            SAME[n] = tuple(dict.fromkeys(SAME.get(n, (n,)) + tuple(group)))

PLAYERS = entries(on_line("player characters?"), r"[;,&]|\band\b")  # as Setting.md writes them


def found_by(player):
    """The words a player character is recognized by: the name without titles, and what else they go by."""
    words = name_words(player) or name_words(player.title()) or [player]
    words = [w for w in words if w not in NOT_NAMES] or [max(words, key=len)]
    return {other for w in words for other in SAME.get(w, (w,))}


WORDS = {p: found_by(p) for p in PLAYERS}
OWN = {p: WORDS[p] - {w for q in PLAYERS if q != p for w in WORDS[q]} or WORDS[p] for p in PLAYERS}  # without a shared family name
PLAYER_WORDS = {w for words in WORDS.values() for w in words}  # in nearly every event, so never a useful match
PLAYER_KEYS = {w.lower() for w in PLAYER_WORDS} | {p.lower() for p in PLAYERS}


def is_player(name):
    """True for a player character, whether it's the whole name, a part of it or a short name. "Mrs Bennet" isn't Elizabeth."""
    parts = lambda text: set(re.findall(r"[^\W_]{2,}", text.lower())) - {"the"}
    plain = parts(name) - {t.lower() for t in TITLES}
    known = {p: {w.lower() for w in WORDS[p]} for p in PLAYERS}
    return any(name.lower().strip(" .") == p.lower().strip(" .") or (parts(name) <= known[p] | parts(p) if plain else bool(parts(name)) and parts(name) <= known[p])
               for p in PLAYERS)
