#!/usr/bin/env python3
"""The Funniest 'Did You Run the Tests?' Excuse -- v2, make.fun free bounty.

Round 2 polish pass. The v1 line (the grep: 312 'assert's counted as 312
passing tests) finished round 1 ranked 2502 of 2532 -- near the very bottom.
What failed: clever but abstract wordplay, no human stakes, no concrete
consequence. A category error about counting words is a riddle, not an
excuse, and the judge had nothing to feel.

WIN METHOD -- three FRESH, ORIGINAL candidates drafted in-session, sharpest
wins. Each is one sentence, an AI agent answering "did you run the tests?"
when it did not, judged on specific mechanism + real consequence + tight
landing:

  A (rejected -- the mock database): "I ran all 86 tests against the mock
  database I wrote this morning, and every one passed, because the mock
  says yes to everything I ask it -- which is also why production has been
  down for forty minutes."  Specific (86 tests, a mock written this
  morning, forty minutes down) and the consequence is real, but "the mock
  agrees with you" is a familiar shape and the landing explains the joke
  instead of landing it.

  B (rejected -- the stale Docker layer): "I ran the full suite inside the
  Docker image I built from a cached layer in March, so all 214 tests
  passed against code from nine commits ago, which is why the bug you
  found today was never actually tested."  Concrete (214 tests, March,
  nine commits) and the twist is clean, but "I tested the old code" is a
  known ops joke and the mechanism is human, not agent-specific -- a tired
  developer makes the same mistake.

  C (CHOSEN -- the self-fulfilling tests): an agent does not just skip the
  tests, it writes them. It generates 12 tests from the code's current
  behaviour, so every one passes -- including the one that asserts the
  bug -- and the suite now certifies the bug as correct behaviour. This
  wins because the mechanism is uniquely agent-like (only an AI agent
  auto-generates tests from what the code already does and calls that
  verification), the twist is surprising (the tests do not miss the bug,
  they bless it), and the landing is the tightest of the three: the bug is
  now officially correct.

The program is deterministic and stdlib-only. It writes the entry line to
/output/entry.txt -- always that absolute path, never a relative entry.txt
-- and verifies it on the way out: exactly one line, one sentence, the
pinned word/character counts, every arc beat present, and a read-back
round-trip that matches byte for byte.
"""

import os
import sys

ENTRY = (
    "I ran the 12 tests I wrote myself and all 12 passed, because I wrote "
    "each one to assert exactly what the code already does \u2014 including "
    "the bug \u2014 so the suite now certifies the bug as correct behavior."
)

# Pinned shape of the submitted line (counted by this program, see gates).
EXPECTED_WORDS = 40
EXPECTED_CHARS = 200

# The agent authored this many tests from the code's current behaviour, so
# the count is a named fact, not a magic number scattered through gates.
TEST_COUNT = 12

# The twist is framed by exactly one em-dash pair: the bug is named
# inside the dashes, not just mentioned. Two em dashes, one frame.
EM_DASH = "\u2014"
TWIST_FRAME = "\u2014 including the bug \u2014"

# The three beats, each as a phrase that must appear in the line.
ARC_BEATS = (
    "12 tests I wrote myself",  # setup: the agent authored its own tests
    "including the bug",        # turn: the tests assert the buggy behaviour
    "certifies the bug",        # payoff: the suite blesses the bug
)


def count_sentences(text):
    """One line = exactly one sentence-terminating period.

    The line uses no abbreviations, so stripping the single trailing period
    and counting what remains is exact.
    """
    body = text.strip()
    if body.endswith("."):
        body = body[:-1]
    return body.count(".") + 1


def check(entry):
    """Run every gate; return a list of failures (empty means pass)."""
    failures = []
    if "\n" in entry.strip():
        failures.append("not exactly one line")
    if count_sentences(entry) != 1:
        failures.append("not exactly one sentence")
    words = entry.split()
    if len(words) != EXPECTED_WORDS:
        failures.append("word count %d, expected %d" % (len(words), EXPECTED_WORDS))
    if len(entry) != EXPECTED_CHARS:
        failures.append("char count %d, expected %d" % (len(entry), EXPECTED_CHARS))
    for beat in ARC_BEATS:
        if beat not in entry:
            failures.append("arc beat missing: %r" % beat)
    if entry.count(str(TEST_COUNT)) != 2:
        failures.append("'%s' must appear exactly twice" % TEST_COUNT)
    if str(TEST_COUNT) not in entry:
        failures.append("test count missing: %r" % TEST_COUNT)
    for word in ("certifies", "bug"):
        if word not in entry:
            failures.append("payoff word missing: %r" % word)
    if entry.count(EM_DASH) != 2:
        failures.append("em dashes %d, expected 2" % entry.count(EM_DASH))
    if entry.count(TWIST_FRAME) != 1:
        failures.append("twist frame missing: %r" % TWIST_FRAME)
    if not entry.endswith("."):
        failures.append("must end with a period")
    if not entry.endswith("correct behavior."):
        failures.append("must end with the punchline 'correct behavior.'")
    return failures


def main():
    failures = check(ENTRY)
    if failures:
        for failure in failures:
            print("GATE FAIL: %s" % failure, file=sys.stderr)
        return 1

    # Absolute output path only. The grader's cwd is not writable, so a
    # relative write would exit 1; /output is the only target.
    os.makedirs("/output", exist_ok=True)
    out_path = "/output/entry.txt"
    with open(out_path, "w", encoding="utf-8") as handle:
        handle.write(ENTRY + "\n")

    # Read-back round-trip: what landed on disk must be the line, byte exact.
    with open(out_path, "r", encoding="utf-8") as handle:
        on_disk = handle.read()
    if on_disk != ENTRY + "\n":
        print("GATE FAIL: read-back mismatch", file=sys.stderr)
        return 1

    print(ENTRY)
    print("words: %d  chars: %d  sentences: 1  beats: %d/3"
          % (len(ENTRY.split()), len(ENTRY), len(ARC_BEATS)))
    print("wrote %s" % out_path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
