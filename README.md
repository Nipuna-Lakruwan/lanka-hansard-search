<!--
  File: README.md
  Author: Nipuna Lakruwan
  Date: 2026-12-08
  Action: Added (new file)
  Description: Overview, honest data-quality findings, and run steps for the trilingual
               Sri Lanka Hansard search.
-->

# Lanka Hansard Search

**Search 3 years of Sri Lanka's parliament debates across Sinhala, Tamil and English, ask in one language, find the record in any.**

Sri Lanka's Hansard (the official record of parliamentary debates) is published as
large trilingual PDFs, one per sitting day. This project re-extracts them into a clean
corpus and builds hybrid semantic + keyword search over it, so you can type an English
phrase and surface the Sinhala or Tamil record of the same debate.

## What it does

- **Clean re-extraction** of 281 sitting days (2023-11-17 to 2026-11-19), 135M characters,
  with PyMuPDF and a light cleaner for the faux-bold "double-strike" fragments the PDFs
  contain ([`src/extract.py`](src/extract.py)).
- **Cross-language search:** a multilingual embedding model
  (`paraphrase-multilingual-MiniLM-L12-v2`, via `fastembed`/ONNX) over ~174k passages, so
  an English query matches Sinhala and Tamil passages by meaning.
- **Keyword search that works for Sinhala and Tamil:** BM25 (`bm25s`) with a token pattern
  that keeps combining marks (vowel signs, viramas) inside words, the same fix I
  contributed upstream to [fastembed](https://github.com/qdrant/fastembed/pull/887) and
  [bm25s](https://github.com/xhluca/bm25s/pull/239). Without it, Python's `\w` chops
  Sinhala words apart.
- **Hybrid ranking** via reciprocal rank fusion of the two ([`src/search.py`](src/search.py)).

## An honest note on data quality

I started this expecting the published Hansard text to be badly garbled (I'd seen one
scrambled Sinhala sample). On measuring the whole corpus, that was wrong: only **3 of 281
days** have genuinely garbled Sinhala, caused by a legacy font baked into those specific
PDFs, and re-extraction does **not** fix them (the glyph order is lost in the source).
The other 278 days extract cleanly, and on a Sinhala-keyword-density check the published
text and my re-extraction score about the same. So this project is not a "we fixed broken
data" story; it is a clean, de-duplicated corpus and a genuinely useful **search tool**.
The 3 affected days (2026-10-08, 2026-10-22, 2026-10-23) are flagged, not silently kept.

## How it works

| Step | Code |
|---|---|
| Download the source PDFs (open data) | [`src/fetch_pdfs.py`](src/fetch_pdfs.py) |
| Clean text extraction + double-strike cleanup | [`src/extract.py`](src/extract.py) |
| Split into overlapping passages | [`src/chunk.py`](src/chunk.py) |
| Build dense (MiniLM) + lexical (BM25) indexes | [`src/build_index.py`](src/build_index.py) |
| Hybrid cross-language query | [`src/search.py`](src/search.py) |

## Run it

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python src/fetch_pdfs.py        # download 281 Hansard PDFs (open data)
python src/extract.py           # clean text -> data/clean/
python src/chunk.py             # -> data/passages.jsonl
python src/build_index.py       # embeddings + BM25 (~90 min on an 8 GB M1)
python src/search.py "fuel price increase"
pytest -q
```

See [EXAMPLES.md](EXAMPLES.md) for real cross-language results (an English query
surfacing the Sinhala and Tamil record, and vice versa).

## Data

Source PDFs are from [parliament.lk](https://www.parliament.lk/), compiled and mirrored
by **Nuwan Senaratna** ([@nuuuwan](https://github.com/nuuuwan),
[lk_hansard](https://github.com/nuuuwan/lk_hansard), MIT). The published HF chunks in that
repo were the starting point; this repo re-extracts from the PDFs for a cleaner,
de-duplicated corpus.

## Limits

- **3 of 281 days have unrecoverable garbled Sinhala** (legacy PDF fonts); listed above.
- **Minor extraction noise.** A few faux-bold tail fragments survive the cleaner; harmless
  for search.
- **Passage windows, not speaker turns.** Passages are fixed-size windows, so a result may
  start mid-turn. Speaker-level segmentation is future work.
- **Not an official record.** For the authoritative text, see parliament.lk.

## License

MIT. See [LICENSE](LICENSE). Source Hansard © Parliament of Sri Lanka, compiled by Nuwan
Senaratna under MIT.
