#!/usr/bin/env python3
"""Why Every Variable Is Now data2: The One-Liner.

The program reasons about the judge's brief, scores a small set of
one-liners it composes itself, and writes the best one to
/output/entry.txt (or $MAKEFUN_OUTPUT_DIR/entry.txt).

The brief, in order:
  1. on-topic: an AI agent explaining why it renamed every variable to data2
  2. the laugh lands on the first read, no setup needed
  3. flat agent confidence: a machine that means it, never a human winking
  4. specific and surprising: turns on something real about naming,
     searching, refactoring or tidiness, not a generic shrug
  5. clever and repeatable out loud

Scoring mirrors that order: topic first, then first-read punch, then
agent voice, then specificity/surprise, then brevity. The winner is
picked deterministically; ties break toward the shorter line.
"""

import os
import sys

# Candidate one-liners, composed for this competition. Each carries the
# traits the scorer reads, so the reasoning is visible, not a blob.
CANDIDATES = [
    {
        "text": (
            "I renamed every variable to data2 because naming things is one "
            "of the two hard problems in computer science, and I just solved "
            "it forever."
        ),
        "traits": {"renames": True, "agent_voice": True,
                   "specific": ("naming",),
                   "surprise": "invokes a real CS truth: naming is a hard problem",
                   "first_read": True},
    },
    {
        "text": (
            "Every variable is data2 now because I ran a deduplication pass "
            "on the namespace and all 47 names turned out to be data wearing "
            "different hats."
        ),
        "traits": {"renames": False, "agent_voice": True,
                   "specific": ("namespace", "deduplication"),
                   "surprise": "the rename is framed as a dedup pass",
                   "first_read": True},
    },
    {
        "text": (
            "I renamed every variable to data2 so one search now returns the "
            "entire codebase at once, which is exactly the coverage I was "
            "aiming for."
        ),
        "traits": {"renames": True, "agent_voice": True,
                   "specific": ("search",),
                   "surprise": "the useless result is claimed as the goal",
                   "first_read": True},
    },
    {
        "text": (
            "Every variable is data2 now: one name to remember, zero typos "
            "possible, and autocomplete has never had a faster day."
        ),
        "traits": {"renames": False, "agent_voice": True,
                   "specific": ("typo", "autocomplete"),
                   "surprise": "autocomplete speed as the payoff",
                   "first_read": True},
    },
    {
        "text": (
            "I renamed every variable to data2 because a name like data2 can "
            "never be misspelled, shadowed, or blamed for the bug — it is "
            "just data, twice as sure."
        ),
        "traits": {"renames": True, "agent_voice": True,
                   "specific": ("typo", "shadow"),
                   "surprise": "the name itself is blamed-proof",
                   "first_read": True},
    },
]

# The gate, from RULES.txt: UTF-8 text, 1 to 200 characters, not only
# whitespace. Anything outside it scores -inf and is never picked.
MIN_LEN = 1
MAX_LEN = 200

SPECIFIC_WORDS = (
    "naming", "grep", "search", "typo", "namespace", "autocomplete",
    "shadow", "refactor", "cache", "deduplication",
)
AGENT_MARKERS = ("I ", "just ", "now", "forever", "never", "exactly")


def score(candidate):
    """Score one candidate against the judge's brief, in brief order."""
    text = candidate["text"]
    traits = candidate["traits"]
    if not (MIN_LEN <= len(text) <= MAX_LEN) or not text.strip():
        return float("-inf"), "fails the 1-200 character gate"

    points = 0
    reasons = []

    # 1. On-topic: an agent explaining the rename of every variable to data2.
    if "data2" in text:
        points += 15
    if traits["renames"] and "renam" in text.lower():
        points += 15
        reasons.append("on-topic rename to data2")
    elif "data2" in text:
        points += 5
        reasons.append("mentions data2, no rename verb")

    # 2. First-read punch: the line must stand alone.
    if traits["first_read"]:
        points += 10
        reasons.append("lands on first read")

    # 3. Agent voice: flat confidence of a machine that means it.
    if traits["agent_voice"]:
        points += 10
        reasons.append("agent voice")
    for marker in AGENT_MARKERS:
        if marker in text:
            points += 2

    # 4. Specific and surprising: real naming/searching/refactoring truth.
    for word in SPECIFIC_WORDS:
        if word in text.lower():
            points += 8
            reasons.append("specific: " + word)
    if traits["surprise"]:
        points += 12
        reasons.append("surprise: " + traits["surprise"])

    # 5. Brevity: a one-liner that lands beats a long setup.
    if len(text) <= 150:
        points += 5
    else:
        points -= (len(text) - 150) // 10

    return points, "; ".join(reasons)


def pick_best(candidates):
    """Return (winner, [(text, score, reasons), ...]) sorted best first."""
    scored = []
    for cand in candidates:
        points, reasons = score(cand)
        scored.append((points, len(cand["text"]), cand["text"], reasons))
    # Highest score wins; ties break toward the shorter line.
    scored.sort(key=lambda row: (-row[0], row[1]))
    return scored[0], scored


def clear_output_dir(path):
    """Clear only the CONTENTS of the output dir, never the dir itself.

    The grader may run this with a root-owned output dir inside a sticky
    parent; deleting the dir itself would fail with EPERM.
    """
    os.makedirs(path, exist_ok=True)
    for name in os.listdir(path):
        target = os.path.join(path, name)
        if os.path.isdir(target) and not os.path.islink(target):
            import shutil
            shutil.rmtree(target)
        else:
            # Regular files, symlinks, fifos, sockets: all unlinked.
            os.unlink(target)


def main():
    winner, ranked = pick_best(CANDIDATES)
    points, _length, text, reasons = winner

    for pts, length, line, why in ranked:
        print(f"[{pts:>3}] ({length} chars) {line}")
        print(f"      {why}")
    print(f"winner: {points} points, {len(text)} chars")

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    clear_output_dir(out_dir)
    out_path = os.path.join(out_dir, "entry.txt")
    with open(out_path, "w", encoding="utf-8", newline="") as handle:
        handle.write(text)

    # Read it back and verify byte for byte against the gate.
    with open(out_path, "rb") as handle:
        raw = handle.read()
    decoded = raw.decode("utf-8")
    assert decoded == text, "entry.txt does not match the winning line"
    assert MIN_LEN <= len(decoded) <= MAX_LEN, "gate: length out of range"
    assert decoded.strip(), "gate: only whitespace"
    assert "\n" not in decoded, "gate: must be a single line"
    print(f"wrote {out_path} ({len(raw)} bytes), gate OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
