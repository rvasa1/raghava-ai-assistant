"""Rename upstream Freefall names to Raghava in files brought in from upstream.

This project is a renamed copy of Freefall (https://github.com/walidboulanouar/freefall,
MIT). When you bring in a file or a fix from upstream, run this on those paths so the
names match the rest of the project:

    python3 -I scripts/rename_upstream.py path/to/file.py another/file.swift

Text replacements, in order: upstream repo links, then FREEFALL -> RAGHAVA,
Freefall -> Raghava, freefall -> raghava. Path renames are not done here; move files
with `git mv` yourself. Never run it on LICENSE (the original notice must stay) or on
README.md's credit line, which links to upstream on purpose.
"""

import sys
from pathlib import Path

NEVER = {"LICENSE", "scripts/rename_upstream.py"}

SPECIFIC = [
    ("walidboulanouar.github.io/freefall", "YOUR-GITHUB-USER.github.io/raghava-ai-assistant"),
    ("walidboulanouar/freefall", "YOUR-GITHUB-USER/raghava-ai-assistant"),
    ("walidboulanouar", "YOUR-GITHUB-USER"),
]
GENERIC = [("FREEFALL", "RAGHAVA"), ("Freefall", "Raghava"), ("freefall", "raghava")]


def rename_text(s: str) -> str:
    for old, new in SPECIFIC + GENERIC:
        s = s.replace(old, new)
    return s


def main(paths: list[str]) -> int:
    if not paths:
        print(__doc__)
        return 2
    root = Path(__file__).resolve().parents[1]
    for arg in paths:
        p = Path(arg).resolve()
        rel = p.relative_to(root).as_posix() if p.is_relative_to(root) else arg
        if rel in NEVER:
            print(f"skipped {rel} (kept as it is on purpose)")
            continue
        raw = p.read_bytes()
        if b"\0" in raw:
            print(f"skipped {rel} (binary)")
            continue
        text = raw.decode("utf-8")
        new = rename_text(text)
        if new != text:
            p.write_bytes(new.encode("utf-8"))
            print(f"renamed names in {rel}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
