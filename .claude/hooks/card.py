"""Hands over past events in full along with a message (Claude Code's UserPromptSubmit). The settings (install.py writes
them) run it three times beside turn.py, because one hook can deliver only about one event.

turn.py decides which events the narrator should have in front of it, and lists them in turn_state.json once it's done with
the message. Each run waits for that and delivers one of them:
    python card.py <which one>
For nearly every message the list is empty, and nothing is printed.
"""
import json, os, sys, time

from shared import EVENTS, emit, incoming, load_counters, read

WAIT = 6  # seconds, in case turn.py never gets there


def main():
    which = int(sys.argv[1])
    try:
        data = json.load(sys.stdin)
    except Exception:
        return
    prompt, key = incoming(data if isinstance(data, dict) else {})
    end = time.time() + WAIT
    while prompt and time.time() < end:
        current = load_counters().get("current")
        if isinstance(current, dict) and current.get("key") == key:
            cards = current.get("cards") or []
            if which <= len(cards):
                emit("UserPromptSubmit", f"===== story/events/{cards[which - 1]}\n{read(os.path.join(EVENTS, cards[which - 1]))}")
            return
        time.sleep(0.03)


if __name__ == "__main__":
    main()
