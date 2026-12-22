#!/usr/bin/env python3
"""Split copy into lines, words and animation units without breaking characters.

Units are extended grapheme clusters (graphemes.py), with two protections:
  * words in scripts whose letters join or reorder (Arabic, Devanagari, Thai and
    others) stay whole, because separate boxes break their shaping;
  * with --keep-ligatures, f-ligature sequences stay in one unit.

    python split_text.py "Fizz, fine coffee" --keep-ligatures
    python split_text.py --file copy.txt --by word
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

from graphemes import graphemes

# Longest first. These are the sequences Latin text fonts commonly ligate.
LIGATURES = ("ffi", "ffl", "ff", "fi", "fl")
# Code point ranges of scripts that must not be split into letters.
SHAPED = ((0x0590, 0x08FF), (0x0900, 0x109F), (0x1780, 0x18AF), (0x1A00, 0x1CFF),
          (0xA800, 0xABFF), (0xFB1D, 0xFDFF), (0xFE70, 0xFEFF), (0x10800, 0x10FFF), (0x11000, 0x11FFF),
          (0x1E800, 0x1EFFF))
# Scripts written without spaces where a line may break between most characters.
UNSPACED = ((0x3040, 0x30FF), (0x3400, 0x4DBF), (0x4E00, 0x9FFF), (0xF900, 0xFAFF), (0x20000, 0x3FFFF))
# Must not start a line, so they attach to the word before (subset of JIS X 4051 rules).
NO_LINE_START = set("、。，．・：；？！）〕］｝」』】々ぁぃぅぇぉっゃゅょゎァィゥェォッャュョヮー")
NO_LINE_END = set("（〔［｛「『【")
# Breaking white space only: U+00A0, U+202F and U+2007 glue words together.
BREAKING = re.compile("[\t \u1680\u2000-\u2006\u2008-\u200a\u205f\u3000]+")


def _within(ch: str, ranges) -> bool:
    return any(a <= ord(ch) <= b for a, b in ranges)


def needs_whole_word(word: str) -> bool:
    return any(_within(ch, SHAPED) for ch in word)


def words(line: str) -> list[dict]:
    """Words of one line, each {"text", "space_after"}. Joining them rebuilds the line."""
    out: list[dict] = []
    for chunk in filter(None, BREAKING.split(line)):
        pieces: list[str] = []
        glue = False
        for cluster in graphemes(chunk):
            first = cluster[0]
            unspaced = _within(first, UNSPACED) or first in NO_LINE_START or first in NO_LINE_END
            previous_unspaced = bool(pieces) and (
                _within(pieces[-1][-1], UNSPACED) or pieces[-1][-1] in NO_LINE_START)
            if pieces and (glue or first in NO_LINE_START or not (unspaced or previous_unspaced)):
                pieces[-1] += cluster
            else:
                pieces.append(cluster)
            glue = first in NO_LINE_END
        out.extend({"text": p, "space_after": False} for p in pieces)
        if out:
            out[-1]["space_after"] = True
    if out:
        out[-1]["space_after"] = False
    return out


def units(word: str, keep_ligatures: bool = False) -> list[str]:
    """Animation units of one word. ''.join(units(w)) == w always holds."""
    if needs_whole_word(word):
        return [word]
    clusters = graphemes(word)
    if not keep_ligatures:
        return clusters
    out, i = [], 0
    while i < len(clusters):
        for lig in LIGATURES:
            if clusters[i:i + len(lig)] == list(lig):
                out.append(lig)
                i += len(lig)
                break
        else:
            out.append(clusters[i])
            i += 1
    return out


def split(text: str, keep_ligatures: bool = False) -> dict:
    lines, index, word_index = [], 0, 0
    for raw in text.replace("\r\n", "\n").split("\n"):
        line = []
        for word in words(raw):
            parts = units(word["text"], keep_ligatures)
            line.append({"index": word_index, **word,
                         "units": [{"index": index + i, "text": p} for i, p in enumerate(parts)]})
            index += len(parts)
            word_index += 1
        lines.append(line)
    return {"text": text, "lines": lines, "word_count": word_index, "unit_count": index}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("text", nargs="?", help="copy to split; \\n separates lines")
    source.add_argument("--file", type=Path)
    parser.add_argument("--by", choices=["unit", "word", "line"], default="unit",
                        help="unit prints full JSON; word and line print plain lists")
    parser.add_argument("--keep-ligatures", action="store_true")
    args = parser.parse_args(argv)
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    try:
        text = args.file.read_text(encoding="utf-8-sig") if args.file else args.text.replace("\\n", "\n")
    except (OSError, UnicodeError) as problem:
        print(f"cannot read {args.file}: {problem}", file=sys.stderr)
        return 2
    result = split(text, args.keep_ligatures)
    if args.by == "word":
        print(json.dumps([w["text"] for line in result["lines"] for w in line], ensure_ascii=False))
    elif args.by == "line":
        print(json.dumps(text.split("\n"), ensure_ascii=False))
    else:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
