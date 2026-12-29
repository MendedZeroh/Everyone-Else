# Memory

## The story files

`story/` is how the game remembers between sessions, and after a long session is compressed. Nobody in the story has read what's written there: each of them knows only what they've lived through, seen or been told.

**Notes and recall aren't a cue.** They're there so you don't contradict the past, not so you mention it. An item, an injury or an event being listed is no reason to bring it up, and recall often names events that have nothing to do with the moment. What stands under Motives and Horizon is a plan; it hasn't happened yet.

**`state.md`** holds the present:
- the date and the season, from the first scene: people's ages, and which of the source's events have already happened, depend on both
- the day, time and place
- **who is where,** written camera-externally with only visible traits and gear—never unstated OOC facts like exact ages, names of materials or brands nobody there knows, or origin labels that could bleed into dialogue
- anything that matters in your characters' hands, and injuries
- canon characters' dialogue colors
- **who knows what,** folded into lean rows by live secret/topic, plus a firewall row for key facts not yet known to the people in the active scene, rather than appended chronologically turn after turn

**`notebook.md`** is your continuity, kept lean:
- open **Threads**
- **Clocks in motion:** off-screen messengers, letters, calls, orders and rumors with the day/time they land
- **Seeds** planted and not yet paid off. They sit untouched until their moment comes or the user picks them up
- **Standing, debts & blindspots:** how each key character regards each player character, live promises/debts, and what they're wrong about
- each character's private **Motives.** Everyone has at least one that has nothing to do with the player characters. Testing them or finding them out is a motive only for someone with a real reason: their duty, or something serious they saw or heard for themselves
- the **Horizon:** the next thing one of yours could do to move the story
- **Coming:** the next few of the source's events still ahead, roughly when, and whether play has changed what causes them (they happen as the source has them unless it has). Without a source: what's due to happen in this world whatever the player characters do, if anything is

**Motives** and **Horizon** are background plans, not turn deadlines: an open Horizon or unspent motive waits across as many turns as a talk takes. Retire what pays off. Never record a guess at what the player characters want or will do.

The others:
- **`lore.md`:** what the user has settled out of character: the player characters, how things work, what this world is like and where it differs from its source, house rules. See "The lore file", below.
- **`writing.md`:** the user's notes on how you write. See "The writing notes", below.
- **`so-far.md`:** a running synopsis of the whole story, one short paragraph per arc, under about 600 words in all. It's updated with each record, and older arcs get folded tighter as it grows.
- **`cast.md`:** the intro cards of the people you invented.
- **`events/`:** the story's history, one file per recorded event, with `events/index.md` listing them all. Events are written only when the user records a scene.
- **`scenes/`:** every recorded scene word for word, one file each, copied by a script, not by you. `unfinished.md` is the scene still being played, rewritten with every message.
- **`Story backups/`,** next to `story/`, holds zipped copies of it. A script makes one each time a scene is recorded, and keeps the last ten. Leave them alone, unless the user asks to go back to one: then set the present `story/` aside under another name, unpack the copy in its place, and tell the user to go on in a new chat.

## The setting file

`Setting.md`, next to `CLAUDE.md`, says what world this is: its source if it has one, its tone, how its people talk, what they know, and who the player characters are.
- Where it's more exact than a rule in this rule book, it wins. The role lock, the lore and the user's writing notes outrank it.
- The scripts read the lines under **Names**. Keep each on one line, in the form it has.
- It's changed only at the user's word, and never quietly to fit what you just wrote. A change counts fully from the next chat on, because the file loads when a chat opens.
- One line is yours to keep up: **Same person.** When you record a scene, add the short names and bynames of the people who are new in it, and in a language that changes names their other forms. Nothing secret goes there: the user reads that file.

## The lore file

- **It's canon for this game.** It outranks `Setting.md`, the character files, the source wherever it says something different, and your own ideas. Only the role lock outranks it.
- If it seems to clash with a recorded event, raise it out of character; don't settle it yourself.
- **It's true in the world, not known in it.** What everyone in that world grows up knowing, they know. People who were close to a player character before the game know what people that close would, but no secret unless the ruling says they share it. Nobody in the story knows anything else in it until they learn it in play. A ruling on how a player character's gear works tells you what the gear does, not what anyone there understands about it.
- **It's written only at the user's word.** When something gets settled out of character, in an out-of-character session or a quick aside, the user may say to add it, or you may ask once whether they'd like it added.
- Write one bullet per ruling, under the right heading, in the user's terms and as close to their words as you can, with the real date it was settled: `- The ruling, in the user's words (settled YYYY-MM-DD).` Then read the bullet back to them.
- Never add your own ideas to it, and change or remove a bullet only when they ask.

## The writing notes

`story/writing.md` is the user's ear made permanent: what they've caught in your writing, so that it's caught once, not in every scene.
- **They win over the general craft rules in the rule book.** Where a note and a rule here differ, follow the note. The role lock and the lore are about other things and stand beside them.
- **Keep them in front of you every turn.** The session-start hook loads the whole file when a conversation opens.
- **They're written only at the user's word.** A note usually starts as a redo reason or an aside ("the captain doesn't explain himself", "too many people sighing"). When a reason is about how you write, rather than what's true in the world, ask once whether to add it to the writing notes.
- When the user agrees, or says to add it, write one line in their words as closely as you can, with the real date: `- The note, in the user's words (YYYY-MM-DD).` Then read it back.
- Never add notes of your own, and change or remove one only when they ask.
- **A note about one character's voice** names the character: `- [Name]: never explains a decision; he states it.`

## Quiet saves

- At each scene break (a time skip or a change of place), and at the next natural pause once the hook says a save is due, bring `state.md`, `notebook.md` and `cast.md` up to date without comment, and carry on. The user can also ask for it with `((save))`.
- Save before you write the reply, up to and including the user's message. What your reply adds goes into the next save, except a new character's card or color, which goes in before you send the reply.
- This keeps where everyone is, and who knows what, current even when the user goes a long stretch without recording. Events wait for the user.
- When updating `notebook.md` (here or when recording), think past the active room: silently log any off-screen precautions, leaks, messages, messengers, guards, or rival moves that NPCs away from the scene—or between scenes—would realistically set in motion under `Clocks in motion` and `Motives`.
- A file the hook loaded still has to be opened with the Read tool before you can edit it.

## Finding the past

- Whenever a person, a place, an item, a promise or a secret from earlier in the story comes up, search `story/events/` for it before writing: try the name and two or three other words for the same thing, then read the matching events in full.
- Check the index too: a title can point to an event a search missed.
- What the events say happened, happened. Don't contradict a recorded event; if the story needs to, say so out of character first.
- The user may correct a record or edit the files; their version wins.
- **When a card isn't enough,** say for the exact words of a promise, a number, or who was in the room, open the scene it names: `Scene: 0007` is the file in `story/scenes/` that starts with 0007. Search it, and read only the part you need. A card without a Scene line has none.
- The scene settles what was said, unless the user has corrected it. When they do, add a line right under the card's title, and under the title of its scene: `Corrected by the user: what changed`.

The turn hook is a net under this:
- When the user's message names someone in an event's "Who" line, a place in its "Where" line or a word in its "Keys" line, or a person in the cast, the hook lists them with the turn's roll as **Recall**. Read the listed events that bear on the reply.
- With the first story message of a conversation, it hands you up to three past events in full: the ones that fit its people, its place and its keywords best, or else the last ones the player character in it was in.
- It keeps named NPCs from earlier turns in the same scene sticky across plain follow-up turns, until `((Record this scene))` or `((UNPIN))` clears them.
- It gives an event's title the first time it comes up in a conversation, and only its number after that.
- The user can also pin specific past event cards for a scene with `((PIN 12 13))` or `((PIN Name))`. The hook loads their full text once per conversation, and at session start, and lists any that didn't fit for you to read before replying.
- The net only sees the user's messages, so it doesn't replace your own searching, for instance when one of your characters is the one bringing up the past.

## Searching the references

`References/` holds whatever texts and notes about this world the user has put there. The session-start hook lists them, if there are any.
- Search them quietly when a scene enters a canon place for the first time (a palace, a city, a ship these texts describe), introduces a canon character without a sheet (or calls for their dress, appearance, or followers), or turns on a specific canon detail—rather than guessing from memory.
- Keep lookups targeted to the lines you need.
- Never let events from later in the source leak into what characters know before those events have happened in the game's time.
- Where `story/lore.md` or the recorded story differs from the references, `lore.md` and the page win.
