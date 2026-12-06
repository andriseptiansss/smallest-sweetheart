"""Smallest Sweetheart: a tiny rule-based companion.

Reads one JSON line from /input/<id>.in, writes {"reply": ..., "remember": [...]}
to /output/<id>.out. Standard library only, deterministic.
"""
import json
import os
import re
import sys

WORD = re.compile(r"[^\W_]+")

# One warm first sentence per mood, holding exactly one word of that
# mood's list. No other word below is a word of any mood's list.
MOOD = {
    "happy": "Oh %s, yay! Tell me all about it.",
    "sad": "Oh %s, I am so sorry. I am here for you.",
    "tired": "Oh %s, time to rest. Take it easy tonight.",
    "anxious": "Oh %s, breathe with me, nice and slow.",
    "angry": "Oh %s, go ahead and vent. I am listening.",
    "excited": "Oh %s, woohoo! Tell me everything!",
    "lonely": "Oh %s, I am right beside you.",
    "bored": "Oh %s, how about a quick game?",
}


def words(text):
    return WORD.findall(text)


def names(text):
    """Capitalised words other than I: the names in a line."""
    return [w for w in words(text) if w[0].isupper() and w != "I"]


def main():
    args = sys.argv[1:]
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    if args and os.path.isdir(args[0]):
        src = os.path.join(args[0], sorted(
            f for f in os.listdir(args[0]) if f.endswith(".in"))[0])
    elif args and args[0].endswith(".in"):
        src = args[0]
    elif args:
        src = os.path.join(in_dir, args[0] + ".in")
    else:
        src = os.path.join(in_dir, sorted(
            f for f in os.listdir(in_dir) if f.endswith(".in"))[0])
    if len(args) > 1:
        dst = args[1]
    else:
        cid = os.path.basename(src)[:-3]
        dst = os.path.join(out_dir, cid + ".out")

    with open(src, encoding="utf-8") as f:
        case = json.load(f)
    name, mood, history, message = (
        case["name"], case["mood"], case["history"], case["message"])

    # A user line is brought up when it shares a word of 3+ chars with
    # the message, ignoring case. Companion lines are never brought up.
    shared = {w.lower() for w in words(message) if len(w) >= 3}
    recalled = []
    for line in history:
        if not line.startswith("user: "):
            continue
        text = line[6:]
        if shared & {w.lower() for w in words(text) if len(w) >= 3}:
            for n in names(text):
                if n not in recalled:
                    recalled.append(n)

    reply = MOOD[mood] % name
    if recalled:
        if len(recalled) == 1:
            who = recalled[0]
        elif len(recalled) == 2:
            who = recalled[0] + " and " + recalled[1]
        else:
            who = ", ".join(recalled[:-1]) + " and " + recalled[-1]
        reply += " I remember " + who + "."

    # Every name the message gives must appear in remember.
    remember = []
    for n in names(message):
        entry = "mentioned " + n
        if entry not in remember:
            remember.append(entry)

    os.makedirs(os.path.dirname(dst) or ".", exist_ok=True)
    with open(dst, "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps({"reply": reply, "remember": remember[:10]},
                           ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
