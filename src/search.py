"""Hybrid trilingual search over the Hansard passages.

File: src/search.py
Author: Nipuna Lakruwan
Date: 2026-12-08

Fuses the dense (multilingual embedding) and lexical (BM25) rankings with reciprocal
rank fusion. Because the embedding model is multilingual, an English query retrieves
the Sinhala and Tamil record of the same debate, and vice versa.

Usage: python src/search.py "your query" [top_k]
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
from build_index import SINHALA_SAFE  # noqa: E402  (reuse the one token pattern)


def rrf(rankings, k=60):
    score: dict[int, float] = {}
    for ranking in rankings:
        for rank, idx in enumerate(ranking):
            score[idx] = score.get(idx, 0.0) + 1.0 / (k + rank + 1)
    return score


def load():
    meta = json.load(open(IDX / "meta.json"))
    vecs = np.load(IDX / "vectors.npy").astype(np.float32) / 127.0
    return meta, vecs


def search(query: str, top_k: int = 5):
    meta, vecs = load()
    texts = {r["id"]: r["text"] for r in
             (json.loads(l) for l in open(DATA / "passages.jsonl", encoding="utf-8"))}
    ids = [m["id"] for m in meta]

    from fastembed import TextEmbedding
    q = next(TextEmbedding(MODEL).query_embed([query]))
    q = np.asarray(q); q /= np.linalg.norm(q) + 1e-9
    dense = (vecs @ q).argsort()[::-1][:50].tolist()

    import bm25s
    retr = bm25s.BM25.load(str(IDX / "bm25"), load_corpus=False)
    qtok = bm25s.tokenize([query], token_pattern=SINHALA_SAFE, stopwords=None, show_progress=False)
    res, _ = retr.retrieve(qtok, k=min(50, len(ids)), show_progress=False)
    lexical = res[0].tolist()

    fused = rrf([dense, lexical])
    for idx in sorted(fused, key=fused.get, reverse=True)[:top_k]:
        m = meta[idx]
        print(f"\n[{m['date']}]  (dense#{dense.index(idx)+1 if idx in dense else '-'}, "
              f"bm25#{lexical.index(idx)+1 if idx in lexical else '-'})")
        print("   " + texts[ids[idx]][:280].replace("\n", " "))


if __name__ == "__main__":
    q = sys.argv[1] if len(sys.argv) > 1 else "fuel price increase"
    search(q, int(sys.argv[2]) if len(sys.argv) > 2 else 5)
