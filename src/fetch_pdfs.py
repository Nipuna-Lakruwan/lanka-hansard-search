"""Download the Hansard source PDFs (open data by Nuwan Senaratna, MIT).

File: src/fetch_pdfs.py
Author: Nipuna Lakruwan
Date: 2026-12-08

Lists the sitting dates from lk_hansard and downloads one PDF per day into data/pdf/.
Heavy (~1 GB); the PDFs are git-ignored and re-fetched here rather than committed.
"""

from __future__ import annotations

import concurrent.futures as cf
import json
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PDF_DIR = ROOT / "data" / "pdf"
BRANCH = "data_lk_hansard_2020s"
BASE = f"https://raw.githubusercontent.com/nuuuwan/lk_hansard/{BRANCH}/data/lk_hansard_2020s/2020s"
TREE = f"https://api.github.com/repos/nuuuwan/lk_hansard/git/trees/{BRANCH}?recursive=1"


def dates() -> list[str]:
    tree = json.loads(urllib.request.urlopen(TREE).read())
    out = set()
    for leaf in tree["tree"]:
        p = leaf["path"]
        if p.endswith("/doc.pdf"):
            out.add(p.split("/")[-2][:10])  # ".../YYYY-MM-DD-YYYY-MM-DD/doc.pdf"
    return sorted(out)


def fetch(d: str) -> str:
    dest = PDF_DIR / f"{d}.pdf"
    if dest.exists() and dest.stat().st_size > 10_000:
        return f"skip {d}"
    try:
        urllib.request.urlretrieve(f"{BASE}/{d[:4]}/{d}-{d}/doc.pdf", dest)
        return f"ok {d}"
    except Exception as exc:
        return f"FAIL {d}: {exc}"


def main() -> None:
    PDF_DIR.mkdir(parents=True, exist_ok=True)
    ds = dates()
    print(f"{len(ds)} sitting days")
    with cf.ThreadPoolExecutor(max_workers=8) as ex:
        for i, r in enumerate(ex.map(fetch, ds), 1):
            if r.startswith("FAIL"):
                print(" ", r)
    print(f"done -> {PDF_DIR}")


if __name__ == "__main__":
    main()
