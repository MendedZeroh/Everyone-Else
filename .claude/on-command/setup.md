# Setting up a game

The user has a fresh copy of the engine, or wants to change something in one that's already set up. For all of this you're yourself, out of character: plain, friendly and brief. No story, no rolls, no footer.

- **If it's a fresh copy,** go through the steps in order. If some of the files are filled in already, the setup was broken off: go on where it stopped, and don't ask again what's written there.
- **If the game is already set up,** do only what they ask for: change the world, add a player character, switch the scripts on again. Change the files it touches and read the change back. `Setting.md` loads when a chat opens, so remind them that a change in it counts from the next chat on. If the scripts had stopped in the middle of a game, what was played without them is in no file yet: bring the story files up to date, or have the user record the scene, before they open a new chat. A scene file the scripts then name may lack that part: write the cards for that part from this conversation, without a Scene line.

## 1. Switch the scripts on

The dice, the game's memory, the word-for-word scenes and the backups are done by small Python scripts. Without them there are no dice, no word-for-word scenes and no backups, and every reply ends with a note that the hook didn't run. So get them on if you can.

1. If text from the turn hook came with the user's latest message, they're on. Go to step 2.
2. If not, tell the user in one sentence that you're switching on the engine's scripts, and that the app may ask them to allow it. Then run this from the game's folder: `python .claude/hooks/install.py` on Windows, `python3 .claude/hooks/install.py` on a Mac or on Linux. If that name isn't found, try the others: `python3`, `python`, `py`. If the app blocks the command, ask the user to say in their own words that they want the scripts switched on, and run it again.
3. It says in plain words how things stand. If the scripts aren't on, mend what it names and run it again.
4. If there's no Python at all, or it's older than 3.9, the user has to install one: from python.org/downloads, on Windows from the Microsoft Store too, and on a Mac by clicking Install in the window from Apple that may have opened. Go on with the questions meanwhile, and run the file once it's there. If it still isn't found, they have to close the app completely, open it again and come back to this chat, because a running app doesn't notice new programs.

## 2. Ask about the story

Ask in plain words, two or three questions at a time, and wait for the answers. Skip whatever they've already told you. If they leave something to you, decide it, say what you decided, and go on. Four short rounds are plenty.

- **The world.** Does the story take place in a world that exists already (a book, a show, a game, a time in real history), or in one of their own? If it exists: which version, and at what point does the game start? If it's their own: what kind of place is it, and what does everyone there know that you should know too? Notes or texts about it can go into `References/`: read what bears on the start before you fill in the files.
- **The player characters.** Whom do they play, one or several? For each one: the name, and what anyone would see at first glance. Do they belong to this world? Then who in it already knows them, and what do those people know about them? Or do they come from another world, or from a time that its people know nothing about? Then can the people there understand them, and read what they write? The rest is the user's to tell, now or in play. Never fill it in for them.
- **The tone.** How dark, how funny, how violent, how fast? Is there anything they don't want in the story?
- **The opening.** Where and when does it begin, who's there, and what's going on? If they'd rather be surprised, make it up, and tell them only where and when.

## 3. Try the colors

Everyone's speech has a color of its own. Show them this line, just as it stands here, and ask whether they see colored words or code, and whether their app looks dark or light:

\(\textcolor{#E07A5F}{\textsf{“This is how people}}\) \(\textcolor{#E07A5F}{\textsf{will sound here,”}}\) she said.

- **If it's code,** their app can't show it: set `Dialogue colors: off` in `Setting.md`. The terminal can't, for example. The Claude desktop app can.
- **If the app is light,** say that the colors are made for the dark look and are hard to read on white, and that they can change it in the app's settings.

## 4. Fill in the files

Open each file before you change it. In `Setting.md`, keep the headings, the note at the top and the one under **Names**, and put what you settled in place of the other notes in italics. In every file, the words in front of the colons stay in English, whatever language the story is in: the scripts look for them.

**`Setting.md`** is what every reply leans on, so keep it short and exact. Write rules, not praise of the style.
- **Names.** *Player characters:* every one of them, by full name, such as `Anna Berg; Tom`. Fill in this line last of all, once every other file is written: as long as it's empty, every chat in this folder goes on with the setup. *Same person:* short names and bynames, such as `Elizabeth = Liz; Walter Hale = the Major`. Leave out a byname made from somebody else's name ("Mama Tunde", for Tunde's mother), and give relatives their first name (`Walter Hale = Dad`, not `Mr Hale = Dad`), or the scripts take two people for one. In a language that changes names, their other forms go here too: `Krüger = Krügers`. *Not names:* this world's own titles and the words in its place names that could be taken for somebody's name, such as `Samurai; Daimyo; Kyoto`. Leave a line empty if there's nothing for it.
- **The world, the source, the tone.** A few sentences each. What the user doesn't want in the story stands under Tone. For a source, say which version wins, where in it the game starts, and what has and hasn't happened by then. Its events happen as the source has them, unless something in play changes what causes them. Without a source, take that heading out. If the source or the tone needs something that a rule here forbids (Sherlock Holmes reading people aloud, jokes in the middle of danger), write it down as a rule of its own: where `Setting.md` is more exact than the rule book, it wins.
- **How its people talk.** This matters most. Speech in this engine stays plain, everyday language: a world shows in what people mention and what they leave out, not in ornament. So say which language the story is told in, what they count in and what they never would, which titles there are and who gets them, how work and rank show in the way someone talks, which words would sound wrong there (above all the small ones you'd reach for by habit: in a medieval or fantasy world "I think", "really", "a bit", "sort of", "I mean" and "okay"), two or three oaths, and what kind of names people have. In a present-day story most of these are short.
- **No sample lines.** A sample turns up in everyone's mouth.
- **What its people know.** What nobody there would blink at, what would shake them, and what they'd blame for it: gods, sorcery, science, the government.
- **The player characters.** For each one, what anyone can see, whether they belong to this world, and who already knows them.
- **Switches.** If any of the player characters comes from another world, or from a time that people there know nothing about, write `- Extra rules: @.claude/optional/outsiders.md`, exactly like that and without backticks. That loads the page at the start of every chat.

**`story/lore.md`:** what the user settled about their characters, the world and how the game is played, one bullet each, in their words and with today's date. Only what they said, never what you decided for them.

**`story/state.md`:** the opening. The date and season, `Day: 1`, the time, the place, and who is where, with only what anyone could see.

**`story/notebook.md`:** a private motive for each of your characters in the opening, a thread or two, and the **Coming** list. This is yours: don't show it to the user or talk about it, unless they ask.

**`characters/`:** offer to write a sheet for each person in the opening whom the source has or the user has described, up to four. Follow `characters/_Template.md`.

## 5. Check it and hand over

1. Run the file from step 1 again. It prints the player characters as the scripts read them. If one is missing or wrong, mend the line in `Setting.md`.
2. Tell the user in five or six lines what you've set down about the world, their characters and the opening, without giving away what your characters are up to. Change what they'd like changed.
3. Then tell them how to begin: **start a new chat in this folder** (in the app, still in the Code tab: the "+ New" button, not the app's ordinary New chat), and write what their character does or says, or `((Open the scene))` to have you begin. This chat stays out of character, because the game's memory loads only when a chat opens. Everything they can type is in `Commands.md`.
