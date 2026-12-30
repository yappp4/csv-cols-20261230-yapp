# SPDX-License-Identifier: MIT
"""Count the CSV fields on every line of the input file.

The brief's scanner walks a line with an in-quotes flag.  A double
quote toggles the flag, except that a doubled double quote met while
the flag is on is consumed as one literal quote and leaves the flag
on.  A comma met while the flag is off ends one field and starts the
next, so a line holds one field more than its boundary commas.

That scanner has a shorter equivalent.  A doubled quote is two
adjacent quote characters with nothing between them, so consuming the
pair without toggling changes the toggle count by exactly two and
cannot change the flag state at any comma.  The flag in front of a
comma is therefore on exactly when an odd number of quote characters
stand before it.  Splitting the line at its quotes puts the text the
scanner reads with the flag off into the even-numbered pieces, and
the boundary commas are precisely the commas in those pieces.

Only the bytes for comma, double quote and line feed mean anything.
Those byte values never occur inside a multi-byte UTF-8 sequence, so
working on the raw bytes treats every other character -- other
scripts' commas and quotation marks, a byte-order mark, NUL and the
separator characters -- as ordinary field content, as required.
Lines end at a line feed and nowhere else.
"""

import os

COMMA = b","
QUOTE = b'"'
LINE_FEED = b"\n"


def fields_in(line):
    """Return how many fields one line holds under the scanner."""
    if QUOTE not in line:
        return line.count(COMMA) + 1
    pieces = line.split(QUOTE)
    fields = 1
    for piece in pieces[::2]:
        fields += piece.count(COMMA)
    return fields


def split_lines(data):
    """Split file bytes into lines at line feeds only.

    The file ends with one trailing line feed, which ends its last
    line rather than starting another one, so exactly one final line
    feed is dropped before splitting.  Empty lines anywhere, the
    first and the last included, survive as empty entries.
    """
    if not data:
        return []
    if data.endswith(LINE_FEED):
        data = data[:-1]
    return data.split(LINE_FEED)


def render(lines):
    """Render one plain decimal field count per line, LF-terminated."""
    if not lines:
        return b""
    counts = [str(fields_in(line)) for line in lines]
    return ("\n".join(counts) + "\n").encode("ascii")


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    names = sorted(os.listdir(in_dir))
    inputs = [name for name in names if name.endswith(".in")]
    name = inputs[0] if inputs else names[0]
    stem = name[:-3] if name.endswith(".in") else name
    with open(os.path.join(in_dir, name), "rb") as handle:
        data = handle.read()
    answer = render(split_lines(data))
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, stem + ".out"), "wb") as handle:
        handle.write(answer)


if __name__ == "__main__":
    main()
