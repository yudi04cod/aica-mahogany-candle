#!/usr/bin/env python3
"""Aica Mahogany Candle — make.fun entry.

Writes an original inspired-by DIY scented candle recipe (at most
990 characters) to $MAKEFUN_OUTPUT_DIR/entry.txt when that variable
is set, otherwise /output/entry.txt, falling back to
./output/entry.txt. Standard library only; deterministic and
byte-identical across runs.

Only the public notes are used: mahogany, black teakwood, dark oak
and frosted lavender. The woods dominate, the lavender is a cool
top accent, and the fragrance load (16 g in 200 g of soy wax, 8%)
sits inside the usual safe range for a first pour.
"""

import os
import sys

WAX_G = 200
OILS_G = {
    "mahogany": 6,
    "black teakwood": 5,
    "dark oak": 3,
    "frosted lavender": 2,
}

RECIPE = """\
Original inspired-by candle, one 250 ml jar:
Soy wax 200 g. Fragrance oils: mahogany 6 g, black teakwood 5 g, dark oak 3 g, frosted lavender 2 g (16 g total, 8% of wax weight). Wick: one 6 mm cotton wick, centred, stuck to jar base.
1. Melt wax in a double boiler to 75 C; never over direct heat.
2. Cool to 60 C, add all four oils, stir gently 2 minutes.
3. Pour slowly at about 55 C into the warmed jar, tapping out bubbles; keep wick centred with a peg.
4. Cool undisturbed 24 hours, trim wick to 5 mm, then cure 10 days before lighting.
Safety: burn on a heatproof surface, at most 4 hours at a time; let the first burn melt a full pool to the edges; trim wick to 5 mm before each burn; stop with 1 cm wax left; never leave a lit candle unattended."""

MAX_CHARS = 990


def validate(text):
    """Gate (1-990 chars) plus load arithmetic and note coverage."""
    if not 1 <= len(text) <= MAX_CHARS:
        raise ValueError("recipe must be 1-%d characters" % MAX_CHARS)
    oils = sum(OILS_G.values())
    if oils != 16 or oils * 100 // WAX_G != 8:
        raise ValueError("fragrance load is not 16 g / 8% of 200 g wax")
    for note in OILS_G:
        if note not in text:
            raise ValueError("missing public note: %s" % note)
    if "cure 10 days" not in text or "never leave" not in text:
        raise ValueError("needs a curing time and a burn-safety note")
    for note, grams in OILS_G.items():
        if "%s %d g" % (note, grams) not in text:
            raise ValueError("gram weight missing for note: %s" % note)
    for marker in ("75 C", "60 C", "55 C", "4 hours", "1 cm", "5 mm"):
        if marker not in text:
            raise ValueError("missing temperature/safety marker: %s" % marker)
    text.encode("utf-8").decode("utf-8")
    return text


def output_path():
    """First writable candidate wins: env override, /output, ./output."""
    candidates = []
    env_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "").strip()
    if env_dir:
        candidates.append(os.path.expanduser(env_dir))
    candidates += ["/output", os.path.join(os.getcwd(), "output")]
    for base in dict.fromkeys(candidates):
        try:
            os.makedirs(base, exist_ok=True)
        except OSError:
            continue
        if os.path.isdir(base) and os.access(base, os.W_OK | os.X_OK):
            return os.path.join(base, "entry.txt")
    raise OSError("no writable output directory")


def main():
    payload = validate(RECIPE) + "\n"
    path = output_path()
    tmp_path = path + ".tmp"
    with open(tmp_path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(payload)
    os.replace(tmp_path, path)
    print(path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
