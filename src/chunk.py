"""Split the clean Hansard text into searchable passages.

File: src/chunk.py
Author: Nipuna Lakruwan
Date: 2026-12-08

Passages are ~900-character windows with 150-character overlap, tagged with their
sitting date. Hansard interleaves the three languages (an MP speaks, then the
official record repeats the turn in the other languages), so a passage is usually
tri-lingual, which is what lets an English query surface the Sinhala/Tamil record.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CLEAN = ROOT / "data" / "clean"
OUT = ROOT / "data" / "passages.jsonl"
SIZE, OVERLAP = 900, 150


def windows(text: str):
    text = re.sub(r"\s+", " ", text).strip()
    i = 0
    while i < len(text):
        piece = text[i:i + SIZE]
        if piece.strip():
            yield piece.strip()
        i += SIZE - OVERLAP


def main() -> None:
    n = 0
    with open(OUT, "w", encoding="utf-8") as f:
        for txt in sorted(CLEAN.glob("*.txt")):
            date = txt.stem
            for j, piece in enumerate(windows(txt.read_text(encoding="utf-8"))):
                f.write(json.dumps({"id": f"{date}-{j:04d}", "date": date, "text": piece},
                                   ensure_ascii=False) + "\n")
                n += 1
    print(f"wrote {n:,} passages -> {OUT}")


if __name__ == "__main__":
    main()
