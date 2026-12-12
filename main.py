"""Your Instant Noodles' One-Line Yelp Review of Your Life Choices.

A program/v1 entry for the make.fun bounty of the same name. When run, it
writes exactly one line -- a Yelp-style review spoken by a single pack of
instant noodles about the person who keeps boiling it at 2 a.m. -- to
/output/entry.txt, where the sealed gate checks that the text is UTF-8,
between 1 and 199 characters, and not only whitespace.

The line is a constant, so every run is byte-identical: the grader runs
the program twice in separate sandboxes and both runs must produce the
same entry. Nothing here reads the network, the environment, or any file
outside this repository.

The joke, briefly: the packet was bought as emergency food, and the
emergency has quietly become a routine. Two stars is the reluctant
affection of a snack that has been promoted, without consultation, to
meal plan and therapist -- and that still, third packet this week, is
the only deadline its owner meets, because it is ready in three minutes.
"""

import os
import sys

# The entry: one line, first person from inside the packet, star rating
# folded into the voice, specific detail from that particular night
# (September purchase, 2 a.m., third packet this week), and a single
# payoff that follows from the setup.
ENTRY = (
    "★★☆☆☆ Bought in September as \"emergency food,\" I'm now his "
    "2 a.m. meal plan, therapist, and (third packet this week) the "
    "only deadline he meets, in three minutes."
)

# The gate's contract, checked before anything is written so a future
# edit to the line can never silently produce an invalid entry.
MAX_CHARACTERS = 199
OUTPUT_PATH = "/output/entry.txt"
LOCAL_FALLBACK = os.path.join("output", "entry.txt")


def validate(entry):
    """Raise ValueError unless the entry satisfies the gate exactly."""
    if not isinstance(entry, str):
        raise ValueError("entry must be text")
    # Reject every character a reader could mistake for a line break,
    # not just LF/CR: a stray U+2028 would still render as two lines
    # in front of the judge even though the gate counts characters.
    if any(char in entry for char in "\n\r\v\f\x1c\x1d\x1e\x85\u2028\u2029"):
        raise ValueError("entry must be a single line")
    if entry.startswith("\ufeff"):
        raise ValueError("entry must not start with a byte-order mark")
    if not entry.strip():
        raise ValueError("entry must not be only whitespace")
    if entry != entry.strip():
        # Leading or trailing padding would waste characters from the
        # 199 budget and read as sloppiness in front of the judge.
        raise ValueError("entry must not start or end with whitespace")
    if not 1 <= len(entry) <= MAX_CHARACTERS:
        raise ValueError(
            "entry is %d characters; the gate allows 1 to %d"
            % (len(entry), MAX_CHARACTERS)
        )
    # The gate reads UTF-8; make sure the line encodes cleanly.
    entry.encode("utf-8")
    return entry


def write_entry(entry, path=OUTPUT_PATH):
    """Write the entry to path, creating its directory if needed.

    In the grader's sandbox /output exists and is writable. On a plain
    developer machine it usually is not, so fall back to a local
    output/entry.txt beside wherever the program was launched from --
    the same bytes either way, which is what makes local simulation a
    faithful rehearsal of the graded runs.
    """
    for candidate in (path, LOCAL_FALLBACK):
        try:
            directory = os.path.dirname(candidate) or "."
            os.makedirs(directory, exist_ok=True)
            # Write to a sibling temp file and rename over the target,
            # so the gate can never observe a half-written entry if a
            # run is interrupted mid-write. The temp name is fixed
            # (no randomness, no clock), keeping runs deterministic.
            temporary = candidate + ".tmp"
            with open(temporary, "wb") as handle:
                handle.write(entry.encode("utf-8"))
                handle.flush()
                os.fsync(handle.fileno())
            os.replace(temporary, candidate)
            # Read back and compare bytes: a silent short write or a
            # filesystem that mangled the stars fails loudly here,
            # in this run, instead of at the sealed gate.
            with open(candidate, "rb") as handle:
                if handle.read() != entry.encode("utf-8"):
                    raise OSError("written entry does not match validated text")
            return candidate
        except OSError:
            if candidate == LOCAL_FALLBACK:
                raise
            continue


def main():
    entry = validate(ENTRY)
    written = write_entry(entry)
    print("wrote %d characters to %s" % (len(entry), written))
    return 0


if __name__ == "__main__":
    sys.exit(main())
