"""Build the hybrid search index over the Hansard passages.

File: src/build_index.py
Author: Nipuna Lakruwan
Date: 2026-12-08

Two indexes over the same passages:
  - dense: multilingual MiniLM embeddings (fastembed, ONNX) for cross-language search;
  - lexical: BM25 (bm25s) with a Sinhala/Tamil-safe token pattern that keeps combining
    marks inside words (the same fix I contributed upstream to fastembed and bm25s).

Usage: python src/build_index.py [max_passages]
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
IDX = DATA / "index"
MODEL = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
# A token is a word character followed by word characters, combining marks or ZW(N)J.
SINHALA_SAFE = r"(?u)\w[\ẁ-֑ͯ-ֽؐ-ًؚ-ٰٟ" \
               r"ऀ-ॣঁ-ৣஂ-ௗඁ-ෳ‌‍]+"


def main() -> None:
    IDX.mkdir(parents=True, exist_ok=True)
    rows = [json.loads(l) for l in open(DATA / "passages.jsonl", encoding="utf-8")]
    cap = int(sys.argv[1]) if len(sys.argv) > 1 else len(rows)
    rows = rows[:cap]
    texts = [r["text"] for r in rows]
    json.dump([{"id": r["id"], "date": r["date"]} for r in rows], open(IDX / "meta.json", "w"))
    print(f"indexing {len(rows):,} passages")

    # --- dense ---
    from fastembed import TextEmbedding
    model = TextEmbedding(MODEL)
    vecs = np.zeros((len(texts), 384), dtype=np.float32)
    for i, v in enumerate(model.embed(texts, batch_size=64)):
        vecs[i] = v
        if i % 5000 == 0:
            print(f"  embedded {i:,}/{len(texts):,}")
    vecs /= np.linalg.norm(vecs, axis=1, keepdims=True) + 1e-9
    np.save(IDX / "vectors.npy", (vecs * 127).astype(np.int8))

    # --- lexical ---
    import bm25s
    tokens = bm25s.tokenize(texts, token_pattern=SINHALA_SAFE, stopwords=None, show_progress=False)
    retr = bm25s.BM25()
    retr.index(tokens, show_progress=False)
    retr.save(str(IDX / "bm25"))
    print(f"saved dense + lexical indexes to {IDX}")


if __name__ == "__main__":
    main()
