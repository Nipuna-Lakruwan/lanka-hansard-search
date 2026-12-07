"""Re-extract clean trilingual text from the Hansard PDFs.

File: src/extract.py
Author: Nipuna Lakruwan
Date: 2026-12-08

The published lk_hansard Hugging Face chunks contain garbled Sinhala (an older
extractor mangled the legacy-font glyph order). PyMuPDF's text extraction, by
contrast, returns clean Unicode Sinhala, Tamil and English, so this rebuilds the
corpus from the source PDFs. A light cleaner removes the faux-bold "double-strike"
tail fragments (e.g. "මහතා තා" -> "මහතා") and collapses whitespace.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

import fitz  # PyMuPDF

ROOT = Path(__file__).resolve().parent.parent
PDF_DIR = ROOT / "data" / "pdf"
OUT = ROOT / "data" / "clean"


def clean_text(text: str) -> str:
    # Drop a short fragment (1-3 chars) that merely repeats the tail of the word before
    # it, the signature of the double-struck bold glyphs ("පරිපාලන  න" -> "පරිපාලන").
    text = re.sub(r"(\S{4,})\s{1,2}(\S{1,3})(?=\s|$)",
                  lambda m: m.group(1) if m.group(1).endswith(m.group(2)) else m.group(0), text)
    # Collapse an immediately repeated whole word ("word word" -> "word").
    text = re.sub(r"\b(\w{3,})\s+\1\b", r"\1", text)
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    pdfs = sorted(PDF_DIR.glob("*.pdf"))
    manifest = []
    for pdf in pdfs:
        date = pdf.stem
        try:
            doc = fitz.open(pdf)
        except Exception as exc:  # corrupt / truncated download
            print(f"  SKIP {date}: {exc}")
            continue
        pages = [clean_text(p.get_text()) for p in doc]
        text = "\n\n".join(pages)
        (OUT / f"{date}.txt").write_text(text, encoding="utf-8")
        si = sum(1 for c in text if 0x0d80 <= ord(c) <= 0x0dff)
        ta = sum(1 for c in text if 0x0b80 <= ord(c) <= 0x0bff)
        manifest.append({"date": date, "pages": doc.page_count, "chars": len(text),
                         "sinhala_chars": si, "tamil_chars": ta})
    json.dump(manifest, open(OUT / "manifest.json", "w"), indent=1)
    tot = sum(m["chars"] for m in manifest)
    print(f"extracted {len(manifest)} sitting days, {tot/1e6:.1f}M chars -> {OUT}")


if __name__ == "__main__":
    main()
