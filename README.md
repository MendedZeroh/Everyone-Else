![Everyone Else, a roleplay engine for Claude Code. Sixteen painted wooden dolls from all kinds of stories stand around one that nobody has painted.](.github/cover.jpg)

# Everyone Else

**A roleplay engine for Claude Code.** You play your character. Claude plays everyone else, and the world around them.

It's made for long, serious roleplays that span several plots and arcs. It hasn't been made with smut in mind.

Free and fan-made. Not an Anthropic product.

## What it does

- **It doesn't write your character.** That's the rule above all others, and a script reminds Claude of it with every message of the story. If you want to play someone else for a while, `((TAKE Name))` hands them to you, and `((RELEASE Name))` gives them back.
- **It remembers.** When you say a scene is over, Claude records what happened, and a script keeps the scene word for word. Every new chat opens with that memory, and when you mention a person or place from earlier, Claude is pointed to the matching events.
- **Everyone else has a life of their own.** They want things that have nothing to do with you, and they can say no. They only know what they've seen, heard or been told.
- **The replies don't all come out the same.** A script rolls dice for how long each one is, how it opens and how it ends. Claude also gets a list of typical AI habits to avoid.
- **It works for any story.** Use a book, a show, a time in history or a world of your own, in any language. You describe it in the first chat, and Claude sets up the rest.

## What you need

- **The Claude app** for Windows or Mac, and a paid plan that includes Claude Code. The free plan doesn't.
- **[Python](https://www.python.org/downloads/) 3.9 or newer.** It's free, and it runs the small scripts behind the dice and the memory. On Windows, the big button on that page says "Python install manager". That's the right one. If you aren't sure you have it, just start. Claude checks and tells you.

It has only been tested on Windows so far. If you try it on a Mac, please open an issue here and say how it went.

## How to install it

1. Click the green **Code** button near the top of this page, then **Download ZIP**.
2. Unzip it. On Windows, right-click it and choose **Extract All**. On a Mac, double-click it, unless Safari has already unpacked it.
3. Open the new folder until you see `Read me first.txt`. The folder this file is in is your game. Move it to a place where it can stay, such as your Documents, and give it any name you like. Keep the zip, because each story needs its own fresh copy.
4. Open the Claude app and go to the **Code** tab. In the row by the text box, choose **Local**. Then click the folder button, choose **Open folder** and pick your game's folder. If the app asks whether you trust it, say yes.
5. Send this as your first message: `Set up my game and switch its scripts on`. The app may ask you to allow a command. That's Claude switching the scripts on, so allow it. Claude then asks about your story and your characters, and fills in the files for you.
6. When Claude says you're ready, **start a new chat** with **+ New**, still in the Code tab and with the same folder. Then write what your character does or says, or send `((Open the scene))` and Claude begins. Don't play in the setup chat, because the game's memory isn't loaded there.

## Three commands to know before you start

- **Save a scene:** `((Record this scene))`. Send it on its own when a scene is over. Claude writes down what happened and who knows what, and the scene itself is kept word for word. Then start a new chat for the next scene, and it opens with that memory loaded.
- **Talk out of character:** `((your words))`. Anything meant for Claude and not for the story goes in double brackets. If you play in the same message, put them at the very end: `Tom knocks at the door. ((Make the guard a woman.))` If they come first, Claude only answers you and the story doesn't continue. For a longer talk, start a message with `((THIS IS OOC))`, and the whole chat stays out of character until you start one with `((BACK IN SCENE))`.
- **Fix a reply:** `((REDO: what to change))`, at the very start of a message. Claude reworks its last reply and changes only what you point at. The old version never happened, and nobody in the story remembers it.

There are many more, for example to shape the next reply or to pin an old memory. They're all in [Commands.md](Commands.md).

## Good to know

- **One folder is one story.** For another story, unzip a fresh copy somewhere else. Never unzip over a story you've played, because that empties its memory.
- **Your story stays on your own computer,** in the game's folder. What Claude reads of it goes to Claude, like anything else you type.
- **You can read every script.** They're plain Python, in [`.claude/hooks`](.claude/hooks). They read the game's folder and the chat's own record, write only in the game's folder, and never go online.
- **Everyone's words have a color,** made for the app's dark look. If you use a light look or the terminal, ask Claude during the setup to turn the colors off.
- **If a reply ends with a note that the turn hook didn't run,** send `((SETUP))` and Claude fixes it. Then `((BACK IN SCENE))` takes you back to the story.

`Read me first.txt` in the game's folder has the main points too, and `Commands.md` has every command.
