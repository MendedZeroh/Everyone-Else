# Commands

Everything you can type to steer the game, and where it goes in your message. None of it is ever part of the story, and capitals don't matter: `((record this scene))` works as well as `((Record this scene))`. The commands and tags stay in English, whatever language you play in. A plain aside can be in yours.

## Shaping my next reply

Story tags. Put them **anywhere in a story message** (or send `[pp on]` / `[pp off]` or `[story on]` / `[story off]` on its own). Those two stay active across turns until you switch them off; the rest last for that one reply.

| Tag | What it does |
| --- | --- |
| `[pp on]` | Turns on **Ping-Pong mode** across turns: rapid back-and-forth volleys of bare dialogue (~1–12 words, one short sentence or two brief clipped ones, zero action beats or scenery, no `"he said"` unless needed to tell who spoke, footer kept). Works inline on your opening volley or as its own message. |
| `[pp off]` | Turns **Ping-Pong mode** off and returns immediately to normal rolled replies (recording a scene also resets it automatically). Bare `[pp]` toggles between on and off too. |
| `[story on]` | Turns on **story mode**, for when one of your characters tells a story and stops for a reaction. Each reply also rolls how the main listener takes it (they ask, take a side, doubt it, guess ahead, get it wrong, bring up a tale everyone knows or a memory, or have nothing to say). Put it in the message where the story starts, or where the teller first stops. Turns Ping-Pong mode off. |
| `[story off]` | Turns **story mode** off, from that reply on. Put it in the message where the talk moves on. Recording a scene also resets it. Bare `[story]` toggles between on and off too. |
| `[line]` | A quick one-turn line: one character's short spoken sentence (two only if both are very brief, ~20 words total max), bare or with at most a brief 3–5 word gesture/tag clause—no extra stage business or scenery. Overrides other tags for that turn. |
| `[short]` | One beat, one or two paragraphs. |
| `[long]` | The full size, three to five paragraphs. |
| `[slow]` | Stay in this moment: nobody arrives or leaves, no new place, no time skip. It sets no size, so it can go with one: `[slow][long]`. |
| `[thought]` | Opens the thought window for this reply so the active NPC gets one direct italic thought (1–3 sentences), resetting the automatic 3–5 turn countdown. Stacks with other tags (`[short][thought]`, `[slow][thought]`) and works on `((REDO: ...))`. |

Without a tag, the size, opening, and ending are rolled (with anti-repeat rotation). Size follows what happens visibly or audibly in the room (not how long your message is): a simple beat like a yes or a nod gets a short reply, while a fight, a new place, a first-time wonder, or extra NPCs taking part can bump it up.

## Talking to me out of character

| Command | Where | What it does |
| --- | --- | --- |
| `((your words))` | At the very start of the message | I answer as myself, briefly, with no story. |
| `OOC: your words` | At the very start of the message | The same. |
| `((save))` | A message of its own | I bring the state, notebook and cast up to date now. |
| `((SETUP))` | A message of its own | Back to the setup: to change the world or your characters, to add a character of your own, or to switch the scripts on again when a reply says the turn hook didn't run. The chat stays out of character until you write `((BACK IN SCENE))`. |

A `((note))` **at the end of a story message** works too, as an instruction for that one reply: *Tom knocks at the door. ((Make the guard a woman.))* I follow it and still write the story.

## Changing my last reply

You can't edit my messages, so these stand in. Both work on my last story reply only.

| Command | Where | What it does |
| --- | --- | --- |
| `((REDO: what to change, and why))` | At the very start of a message | I rework the reply to your note: only what you pointed at changes (plus whatever that forces later in the reply), in the same length. *Example: `((REDO: Ruth wouldn't cry in front of strangers. Have her go cold instead.))`* |
| `((another take))` | A message of its own | A fresh version from a new roll, for when you want something different without naming what. |

Either way, the old version never happened: nobody in the story learned anything from it, and I undo anything I'd saved because of it.
- **Your own last move:** a redo note can fix that too, e.g. `((REDO: I meant Anna steps back, not forward.))`, and I answer the corrected move.
- **Again and again:** redo as many times as you like; each one changes the latest version.
- **Your reasons can stick:** if your note states something general, I ask once whether to keep it. How I write, or how a character talks, goes in the writing notes; a fact about the world goes in the lore.
- **Something further back:** tell me what to treat as changed, e.g. `((The doctor wasn't in the room earlier. Treat it that way.))`, and I fix the files and carry on from there.

## Scenes and memory

| Command | Where | What it does |
| --- | --- | --- |
| `((Record this scene))` | A message of its own, when a scene is done | I split the scene into events, write each to `story/events/`, update the index, the synopsis, who knows what, the notebook and the cast, then list what I recorded so you can correct it. The scene itself is kept word for word in `story/scenes/`. Also resets `[pp on]`, active `((PIN ...))` cards, and sticky scene recall for the next scene. Then start a new chat for the next scene: the memory loads fresh, and the old rolls are gone. |
| `((audit))` or `((audit 0021))` | A message of its own (or in OOC) | I run a lean continuity audit on the latest event card (or the numbered event(s) / story files you name): trimming fluff inside 200–400 words, checking role-lock accuracy, sharpening `Who knows` and the ignorance firewall, pruning `Keys`, and checking alignment with `state.md` and `notebook.md`. |
| `((PIN 12 13))` or `((PIN Walter))` | Anywhere in a message (alone, in OOC, or inside a story turn) | Pins specific past event cards (up to 15 total; pinning by name pulls up to the 6 newest matching events) for the active scene. Their full text is injected once per conversation (and loaded at session start if you open a fresh chat), staying active until `((UNPIN))` or `((Record this scene))`. New pins add to existing ones. |
| `((UNPIN))` or `((UNPIN 12))` | Anywhere in a message | Clears all active scene pins and sticky scene recall (or removes just the named numbers/character). |
| `((add it to the lore))` | Out of character, after you've settled something | One dated bullet in `story/lore.md`, in your words, read back to you. From then on it's canon, and every session loads it. |
| `((add it to the writing notes))` | Out of character, after you've told me something about how I write | One dated line in `story/writing.md`, in your words, read back to you. They load at the start of every chat, and they win over my general rules. *Example: `((Walter never explains a decision; he states it. Add it to the writing notes.))`* |

## Whole sessions out of character

| Command | Where | What it does |
| --- | --- | --- |
| `((THIS IS OOC))` | At the very start of a message, ideally the session's first | The whole session stays out of character: lore, how something could work, the story so far, where it's going. No story, no rolls. |
| `((BACK IN SCENE))` | At the very start of a message; story can follow it in the same message | Ends it. |

## Playing someone else

| Command | Where | What it does |
| --- | --- | --- |
| `((TAKE Ruth))` | Anywhere in a message; story can follow it in the same message | You play Ruth until you release her, across scenes and sessions. I never write her, and your own characters stay yours too. |
| `((RELEASE Ruth))` | Anywhere in a message | Ruth is mine again, from where you left her. |
| `((RELEASE ALL))` | Anywhere in a message | Everyone you've taken is mine again. |

Release with the same name you took: `((TAKE Ruth))` pairs with `((RELEASE Ruth))`, not `((RELEASE Miss Hale))`. You can take more than one person at a time. Each time you record a scene, I remind you who you're still playing.

## Steering in plain words

Any out-of-character aside works; you don't need set phrases. Some that steer well:

- **The opening:** `((Open the scene.))` I begin, and you answer.
- **Time and place:** `((Skip to the next morning.))` · `((Cut to the farm, three days later.))`
- **Pace:** `((Slow down here.))` · `((Move this along.))`
- **A character:** `((Let Ruth push harder.))` · `((She wouldn't say that. Try again.))`
- **Facts:** `((The doctor wasn't there, so he can't know that.))` I fix the reply, and the files if needed.
- **Questions:** `((What does Ruth know right now?))` · `((What exactly did Walter promise? Check the scene.))` · `((Which of the book's events are coming up?))`
- **The record:** `((Fix event 0012: it was Walter, not his brother.))` Or edit the file yourself, and tell me if it's mid-session.
- **A save that went wrong:** `((Go back to the last backup of the story.))` Each time you record a scene, the story folder is first copied to `Story backups/`. The last ten copies are kept.
