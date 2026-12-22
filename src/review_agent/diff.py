"""Unified-diff parser.

Parses `git diff` output into per-file hunks with added/removed lines so the
checks and prompt builder work on structured data instead of raw text.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

FILE_HEADER = re.compile(r"^diff --git a/(.+?) b/(.+)$")
HUNK_HEADER = re.compile(r"^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@")


@dataclass
class FileDiff:
    path: str
    added: list[tuple[int, str]] = field(default_factory=list)    # (new_lineno, text)
    removed: list[tuple[int, str]] = field(default_factory=list)  # (old_lineno, text)
    is_new_file: bool = False
    is_deleted: bool = False

    @property
    def additions(self) -> int:
        return len(self.added)

    @property
    def deletions(self) -> int:
        return len(self.removed)


def parse_diff(text: str) -> list[FileDiff]:
    files: list[FileDiff] = []
    current: FileDiff | None = None
    old_lineno = new_lineno = 0

    for line in text.splitlines():
        header = FILE_HEADER.match(line)
        if header:
            current = FileDiff(path=header.group(2))
            files.append(current)
            continue
        if current is None:
            continue
        if line.startswith("new file"):
            current.is_new_file = True
            continue
        if line.startswith("deleted file"):
            current.is_deleted = True
            continue
        hunk = HUNK_HEADER.match(line)
        if hunk:
            old_lineno = int(hunk.group(1))
            new_lineno = int(hunk.group(3))
            continue
        if line.startswith(("---", "+++", "index ", "similarity", "rename")):
            continue
        if line.startswith("+"):
            current.added.append((new_lineno, line[1:]))
            new_lineno += 1
        elif line.startswith("-"):
            current.removed.append((old_lineno, line[1:]))
            old_lineno += 1
        elif line.startswith(" "):
            old_lineno += 1
            new_lineno += 1
    return files
