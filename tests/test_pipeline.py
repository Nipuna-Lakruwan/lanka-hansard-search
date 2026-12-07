"""Tests for the Hansard search pipeline.

File: tests/test_pipeline.py
Author: Nipuna Lakruwan
Date: 2026-12-08
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

import pytest  # noqa: E402
from extract import clean_text  # noqa: E402


def test_clean_removes_double_strike_tail():
    # "පරිපාලන  න" -> "පරිපාලන" (the trailing fragment repeats the word's tail).
    assert clean_text("රාජ්‍ය පරිපාලන  න ඇමති") == "රාජ්‍ය පරිපාලන ඇමති"


def test_clean_collapses_repeated_word():
    assert clean_text("the the parliament") == "the parliament"


def test_clean_collapses_whitespace():
    assert clean_text("a    b\t c") == "a b c"


def test_clean_keeps_normal_text():
    s = "ගරු බිමල් රත්නායක මහතා"
    assert clean_text(s) == s


@pytest.mark.skipif(not (ROOT / "data/index/meta.json").exists(), reason="index not built")
def test_sinhala_safe_token_pattern_keeps_words_whole():
    import re
    from build_index import SINHALA_SAFE
    # A Sinhala word with vowel signs must stay one token, not split on the marks.
    toks = re.findall(SINHALA_SAFE, "පාර්ලිමේන්තුව")
    assert toks == ["පාර්ලිමේන්තුව"]


@pytest.mark.skipif(not (ROOT / "data/index/meta.json").exists(), reason="index not built")
def test_meta_matches_passages():
    import json
    meta = json.load(open(ROOT / "data/index/meta.json"))
    assert len(meta) > 1000
    assert all("date" in m and "id" in m for m in meta[:50])
