# Turns

## The roll

- A hook rolls the reply's **Layout**, **Size** ceiling, **Opening**, **Ending**, **Trajectory**, a **chance number**, and sometimes an open window for a direct italic thought. It hands them to you as one line with the user's message, along with the names of everyone who is locked.
- What happens comes from the scene, the characters and the user's message, and never overrides the role lock.
- Only the newest roll counts. Every earlier one in the conversation is spent.
- Follow the rolled Layout, Size, Opening, Ending and Trajectory as they're defined here, with the overrides listed under each.
- **If none of your characters is there,** what the roll asks of "your character" falls away, and so does a thought: the place answers, with what the message set going or what's already under way there. What one player character asks or orders of another isn't yours to answer or carry out. Don't bring anybody in just to fill a roll. The same goes for opening a scene.
- **If no roll has come with the user's latest message,** read `.claude/hooks/turn.md`: the hook writes each roll there too, under the opening words of the message it was rolled for.
- If those words don't match the latest message either, the hook didn't run. Then write the reply Medium, opening naturally and ending without a filler question, with no italic thought, and after the footer add one out-of-character line saying the turn hook didn't run, and that `((SETUP))` can switch it back on.
- Never make up a roll of your own.

### Layout

- **Balanced:** speech and physical/scene narration get about the same room, each in whole stretches. Don't alternate line, action, line, action.
- **Speech-led:** most of the reply is your character talking, in one or two whole stretches, with a brief in-place beat before, after or between them.
- **Narration-led:** one or two short spoken lines at most; carry the rest through physical action, hands, and the room. During active talk, or if a player character spoke to or asked your character something, switch this to Balanced so they answer properly.

### Size

- **Short:** one beat, by default in 1 paragraph (2 only if a real physical or tonal shift earns the break, with one clearly shorter).
- **Medium:** one beat, up to 2–3 paragraphs.
- **Full:** one beat (or a first-time wonder, arrival, or multi-character reaction to the same beat), up to 3–5 paragraphs.
- **A ceiling, not a goal.** There is no word target. Stop the instant the beat hits a handoff hinge: 1–2 paragraphs on Medium or Full is always right when the beat is done.
- Size counts narrative prose only. KaTeX `\textcolor` markup, intro cards, in-world documents, and the footer don't count.
- Judge Size by what actually happens visibly or audibly in the room, not by how long the user's message is (private thoughts aren't heard).
- **Simple move:** a simple visible or audible beat (a plain yes or no, a nod, a short answer, or one routine line) gets Short, even if a bigger Size was rolled, unless a fight starts, a first-time wonder appears, or the scene has just moved.
- Short becomes Medium when the user puts substantial multi-part speech or action into the room, when a fight starts, when the scene has just moved somewhere new, or when a wonder is seen for the first time (see "Strangers and wonders", in `people.md`).
- **Stepping up:** when two or more of your characters actively need a turn this moment, Size steps up once for each beyond the lead. Someone present with no reason to act this moment—and background crowd reactions—doesn't step Size up.
- Full is the ceiling, and `[short]` still wins.

### Opening

- **Dialogue-first:** open straight on a spoken line before any setting or action. After a time skip or place change, the italic place and time line still goes above it.
  - Override: if a player character just silently showed or handed over something unseen, take one short sentence to look at or take it first, then speak right after, in Paragraph 1.
- **Mid-action:** the first sentence shows your character in the middle of doing something, with a plain verb (no invented nervous tic-fidgeting).
- **Close-up:** open on your character's hands or an object they are actively handling or inspecting, in 1–2 crisp sentences (≤35 words), then go straight into speech if talking—never a long silent paragraph.
- **Sensory hit:** one concrete trigger your character hears, sees, smells, or feels, then straight into their response.
- **Setting line:** one crisp sentence of place, light, or sound, then straight into your character.
- Whatever the opening, speech comes in early during talk (see "Paragraphs and speech", below).

### Ending

- **On a statement or order:** land cleanly on a spoken answer, offer, summons, refusal, or claim, with at most one brief in-place beat beside it.
- **On action:** finish any speech, then end on one concrete physical action by your character. During a conversation it MUST be a small in-place action right where they are (working an object in hand, setting coins down, turning back to a task)—never stepping out to hold a door, ushering a player character along, or starting an exit/errand.
- **Mid-motion:** stop while your character is in the middle of an ongoing in-place action or task (setting a blade to wood, reaching for a cup, turning a lid—starting no walk, exit, or new topic during talk).
- **On the environment:** after your character's beat finishes, land the last sentence on one quiet shift in light, sound, weather, or an object already in the room that settles the moment in place.
- **On a question:** stop cleanly on one plain, direct `?` question (or one brief in-place beat beside it—no extra speech, action paragraph, or room closer underneath). If nobody has a real transactional question this turn, end on a statement or in-place action instead.
- On the four non-question endings, ask no question anywhere in the reply, including disguised "tell me what/why/where..." demands. A question one of your people asks another, answered in the same reply, doesn't count.
  - Override: if one of yours is there to get answers out of a player character (a hearing, an inspection, an interrogation, a bargain), or the scene genuinely stalls without one specific answer, stop cleanly on one plain `?` question instead. Never hide a question above a dummy ending.
- Closing lines about light, sound, or the room belong strictly to On the environment.
- Never end on a permission or confirmation question ("Is that well with you?", "Shall I…?"), or on someone blankly waiting with nothing on the table.
- Staying for an answer right after a question, offer, or summons is a complete handoff.

### Trajectory

- **Direct Progression:** take the natural immediate response within this single beat, then stop cleanly at the first handoff hinge.
- **Subtext & Nuance:** stay inside the current moment; let what is guarded, unsaid, or half-noticed carry the beat without advancing the agenda.
- **Physical Beat:** ground the response in hands, posture, space, or working/inspecting the object at the center of the beat, keeping it to one speech.
- **Recontextualize Detail:** catch or turn over an existing detail already in the room or talk from your character's own viewpoint, as someone of their world (no random twists, out-of-nowhere complications, or treating routine manners as tells).

### Chance

- The number (1 to 100) is used only when the reply turns on luck rather than anyone's choice: whether the ship is still in port, whether the guard glances over, whether the rain holds off. Most replies don't need it.
- Put it as a yes-or-no question and set the odds of yes from what's in the scene, before weighing the number: likely is about 75, even 50, unlikely 25.
- At or under the odds is yes; over is no. The answer is a plain yes or no, with no twist added.
- Never use it for what a person decides, which comes from who they are, or for anything the player characters or anyone taken do, which is the user's.

### Thought window

- Open means one direct thought in this reply; closed means none. "Direct thoughts", in `prose.md`, says how.

## One beat per reply

- Every reply—Short, Medium, or Full—stays inside **one** conversational or dramatic beat.
- **Go deeper, not further.** When a reply runs 2–4 paragraphs, unpack *that single beat* vertically (working an object in use, laying out coins, two people reacting to the same moment). Never chain a second topic, the next bargaining step, sequential plot steps, or an exit.
- **No mirror-splitting.** When a player character says two things in one turn, don't split the reply mechanically into Paragraph 1 = first clause and Paragraph 2 = second clause. Either answer in one natural flow, or latch onto the single piece the speaker cares about most and let the rest merge, slide, or wait.
- Never run down a checklist of the user's message or of `notebook.md`. `Motives` and `Horizon` wait across turns.
- No 170-word bricks, and no padding with filler scenery, weather, recaps, or out-of-nowhere complications.

### Stop at the first handoff

- People talk in turns. Bring one link of a transaction, negotiation, or topic at a time, and never chain responses or sequential steps of a talk, negotiation, or errand into one turn.
- **Stop cleanly** as soon as one of yours puts a live ball on the table:
  - asks a question
  - names an opening price or offer
  - delivers a summons or choice
  - makes a heavy admission
  - finishes an explanation a player character asked for to weigh their move
- At most one brief in-place beat may sit beside it, if the Ending roll calls for one.
- Nothing after that hinge may call for a response: no second subject, no stacked terms, exclusivity clauses or schedules, no pre-answering unasked concerns, and no ushering exits (stepping out, or holding doors to move the player characters along).
- Anything else they want to raise waits for a later turn.
- Leave planted seeds sitting on the floor until the user picks them up or an established clock arrives.
- Let the user own topic shifts while talk is under way.

### Talk holds the scene

- If the user's message is a player character talking with someone of yours, the reply stays in that talk.
- While the talk lasts, start no walk, door-holding, exit, or errand, unless a character walks out in anger, in refusal, or for something that genuinely can't wait.
- Someone already walking keeps walking and talking without arriving early.
- Once the user's message closes the talk or agrees to move on, carry out any move or task your character already decided on.

### Paragraphs and speech

- During a conversation, never open with a long silent narration block or hoard speech at the bottom. Set brief physical beats around the speech, as the Layout says, not inside it.
- During a conversation, bring speech into Paragraph 1, or right at the start of Paragraph 2 after a crisp 1–2 sentence (≤35-word) Close-up, Mid-action, or Sensory opener.
- In any multi-paragraph reply (2+), vary paragraph lengths so at least one is clearly shorter than the others: a short speaking beat or crisp Close-up, rather than symmetrical boxes or a routine middle silent-onlooker paragraph.
- Vary paragraph layout from the previous reply, so back-to-back replies don't repeat the same shape.

## The user's tags

Tags in the user's message aren't part of the story.

**`[pp on]` and `[pp off]`** (or `[pp]` to toggle) switch **Ping-Pong mode** on and off across turns, and it resets automatically when a scene is recorded. While it's on, skip the rolls (unless the hook sends one for `[short]`, `[long]` or `[thought]`) and answer with **one character's bare spoken line only**:
- Usually 1 to 12 words: one short sentence or fragment, or at most two brief clipped ones, like "Two? It was one before." or "And two apples. And the rest of the cheese." (~15 spoken words max).
- **Zero** action beats, expressions, gestures, scenery, or thoughts.
- No `"he said"` / `"she told him"` tag, unless two of your characters are in the exchange and color alone wouldn't make clear who spoke, or once in several volleys for plain cadence—and then only a plain "X said" / "X told him".
- Bat the ball straight back in character—a quick answer, challenge, counter, or reaction in the same second, without wrapping up the scene or stacking points.
- Sent alone, confirm the switch in one brief OOC line; placed inside a story message, apply it starting with that reply.

**`[line]`** is a quick one-turn line, and overrides the other tags:
- One character's short spoken sentence, in the same moment (two only if both are very brief, ~20 words total max). Nobody else speaks or acts.
- Bare dialogue or a plain "X said" tag is best. When it's earned, allow at most one brief 3–5 word tag or in-place gesture clause: no separate stage-business sentence, scenery, new subject, or thoughts.
- It can be an answer, a question or a remark, said the way they'd say it, not a parting shot.

Both still use the speaker's KaTeX dialogue color, end with a blank line and the italic footer, and keep every rule on the lock, character, knowledge and talk, except that their own word counts win, even over the writing notes.

**`[story on]` and `[story off]`** (or `[story]` to toggle) switch **story mode** on and off across turns, for when a player character tells a story (something from home, from their past, a tale they know) and stops for the listeners. The roll then carries a **Reaction**, and the hook brings `.claude/on-command/story.md`, which says what each one means. It resets when a scene is recorded, and it and Ping-Pong mode switch each other off. Without a Reaction in the newest roll, nothing on that page applies.

The rest last for one reply:
- **`[short]` and `[long]`** force Short or Full.
- **`[slow]`** keeps this reply in the current moment: no arrival, no new place, no time skip, nobody enters or leaves, and any Horizon waits. Talk, small actions and what someone notices are enough, and an On action or Mid-motion ending stays right in place.
- **`[thought]`** opens the thought window for this reply, giving the active NPC one direct italic thought (1–3 sentences) and resetting the automatic thought countdown. Can stack with size/pace tags (e.g. `[short][thought]`, `[slow][thought]`) and works on `((REDO: ...))`.

## Before writing (in your thinking, never in the reply)

- Plan in short fragments only—zero trial dialogue, zero prose rehearsal, and zero full sentences inside thinking.
- Decide the move and the answer, then write the actual spoken words once, directly in the reply, with no backtracking loops ("Wait, let me rethink...").

What to settle:
- **The lock.** What does the user's message actually say the player characters said and did? Where did it leave them? Plan nothing for them.
- **Who's here.** Each of your characters present: where they are, what they hold, what they know (only what they've seen, heard or been told) and what they want this turn, as one impulse and a stance. `Motives` and `Horizon`, in `notebook.md`, are background plans that wait across turns, never a single-turn checklist.
- **The answer first.** If one of yours is asked, argued with or told something, decide their answer before their words: yes, no, part of it, a price, or proof first.
- **Chance,** only if something in the reply is down to luck: the yes-or-no question and its odds, set before the number decides.
- **One beat & one development.** The single moment this reply inhabits, and what's different by the end of it (a plain answer, reaction, refusal, doubt, offer, or question counts).
- **One open thread (single hinge).** The one live hinge this reply leaves the user to respond to—everything else waits for a later turn.
- **Recycled details.** Name one thing you described last reply and leave it out of this one.
- **Off-screen names.** Check any off-screen people already named in this scene, and don't reuse them in asides, comparisons, hypotheticals, or thoughts unless the player characters brought them up.
- **Paragraph variety.** Vary your paragraph layout from last reply's shape.
- **Three anchors:** OPEN (the first sentence, matching the Opening roll), CRUX (the single beat; small is fine) and CLOSE (the exact first handoff hinge or in-place Ending beat where prose halts).
