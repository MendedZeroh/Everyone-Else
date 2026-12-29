# Recording a scene

When the user says `((Record this scene))` or anything like it, record everything since the last recorded event:
1. **Split it into events.** An event is one thing the story will need again: a revelation, a discovery, a promise or oath, a conversation that changed something, a change in a relationship, someone new introduced, an item gained or lost, an arrival or a journey, a fight, a turn in what someone is after. A scene usually holds one to four. Small talk and passing color are not events.
2. **Write each as its own file** in `story/events/`, numbered on from the last: `0001 Day 2 - Short title.md`. Use four digits, and no characters Windows forbids in a file name (`: ? * " < > |` and slashes). Each file has this shape (the labels stay in English, whatever language the story is in: the scripts look for them):

   ```
   # 0001 · Day 2, midday · Short title
   Where: the place, and the spot within it
   Who: everyone present, with a word on who each is ("the landlady")
   Type: what kind of event · Importance: 1-10
   Scene: the number of the scene file, if the hook named one
   Cause: why it happened, in a sentence.
   Result: what's different now, in a sentence.
   Who knows: who saw or heard it, and who heard of it secondhand.
   Open threads: what it leaves unresolved, or "none".
   Keys: the words someone might later search for, with other words for the same things (a "letter" is also a "message" and a "note")

   The account: 200-400 words of what happened, in order. Who said what that matters, with any line worth keeping word for word in plain `"..."` quotes (strip KaTeX dialogue-color markup when recording). What each of your characters concluded or decided privately, marked as private. Also every fact about the world that play made up, where no source gives it, and that has to stay the same: where a place lies, who rules it, a god, a custom, a price. Put its name in Keys. For the user's characters (the player characters, and anyone taken), only what the user wrote: never their thoughts or feelings beyond the page.
   ```

   Importance runs 1 to 10: 1-3 is color, 4-6 matters to a thread, 7-8 changes a relationship or the story's direction, and 9-10 changes everything.
3. **Add one line per event** to `events/index.md`: `0001 · Day 2 · Short title · who · importance`.
4. **Bring `state.md`, `notebook.md` and `cast.md` up to date:** fold each event's "Who knows" cleanly into `state.md` (keeping the active room's ignorance firewall sharp), and update `Clocks in motion` and `Standing, debts & blindspots` in `notebook.md`. Add the short names and bynames of new people to **Same person** in `Setting.md`, and in a language that changes names their other forms. **Update `so-far.md`:** add to the current arc's paragraph, or start a new one if the story has turned, and fold the oldest arcs tighter if the file has passed about 600 words.
5. **Reply out of character with the list** of what you recorded, one line per event as in the index, and nothing else, except that if the user is still playing anyone they took, a last line reminds them. The user may correct the list or edit the files; their version wins.

If the hook names a scene file, a script has already saved the scene there word for word. Don't copy it out; the cards only point to it.
