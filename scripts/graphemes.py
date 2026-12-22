#!/usr/bin/env python3
"""Extended grapheme cluster segmentation (UAX #29), standard library only.

A "character" a viewer sees can be several code points: e + combining acute, a
flag (two regional indicators), a family emoji (joined with U+200D), a Devanagari
conjunct. Animate clusters, never code points.

    python graphemes.py "text"            print one cluster per line with code points
"""
from __future__ import annotations

import argparse
import sys
from bisect import bisect_right

import grapheme_tables as T


def _parse(spec: str) -> tuple[list[int], list[int]]:
    starts, ends = [], []
    for item in spec.split():
        a, _, b = item.partition("-")
        starts.append(int(a, 16))
        ends.append(int(b or a, 16))
    return starts, ends


def _in(table: tuple[list[int], list[int]], cp: int) -> bool:
    index = bisect_right(table[0], cp) - 1
    return index >= 0 and cp <= table[1][index]


_GCB = {name: _parse(getattr(T, name.upper())) for name in (
    "CR", "LF", "Control", "Extend", "ZWJ", "Regional_Indicator", "Prepend", "SpacingMark", "L", "V", "T")}
_PICT = _parse(T.EXTENDED_PICTOGRAPHIC)
_INCB = {name: _parse(getattr(T, "INCB_" + name.upper())) for name in ("Linker", "Consonant", "Extend")}


def break_class(cp: int) -> str:
    if 0xAC00 <= cp <= 0xD7A3:
        return "LV" if (cp - 0xAC00) % 28 == 0 else "LVT"
    for name, table in _GCB.items():
        if _in(table, cp):
            return name
    return "Other"


def graphemes(text: str) -> list[str]:
    """Split text into extended grapheme clusters."""
    if not text:
        return []
    out: list[str] = []
    start = 0
    prev = ""
    ri_run = 0          # regional indicators immediately before the boundary
    pict = 0            # 1: seen ExtPict Extend*, 2: ...followed by ZWJ
    linker = False      # seen InCB=Linker Extend* (rule GB9c)
    for i, ch in enumerate(text):
        cp = ord(ch)
        cur = break_class(cp)
        is_pict = _in(_PICT, cp)
        if i:
            if prev == "CR" and cur == "LF":
                brk = False
            elif prev in ("CR", "LF", "Control") or cur in ("CR", "LF", "Control"):
                brk = True
            elif prev == "L" and cur in ("L", "V", "LV", "LVT"):
                brk = False
            elif prev in ("LV", "V") and cur in ("V", "T"):
                brk = False
            elif prev in ("LVT", "T") and cur == "T":
                brk = False
            elif cur in ("Extend", "ZWJ", "SpacingMark") or prev == "Prepend":
                brk = False
            elif linker and _in(_INCB["Consonant"], cp):
                brk = False
            elif pict == 2 and is_pict:
                brk = False
            elif cur == "Regional_Indicator" and ri_run % 2 == 1:
                brk = False
            else:
                brk = True
            if brk:
                out.append(text[start:i])
                start = i
        ri_run = ri_run + 1 if cur == "Regional_Indicator" else 0
        if is_pict:
            pict = 1
        elif pict == 1 and cur == "Extend":
            pict = 1
        elif pict == 1 and cur == "ZWJ":
            pict = 2
        else:
            pict = 0
        if _in(_INCB["Linker"], cp):
            linker = True
        elif not _in(_INCB["Extend"], cp):
            linker = False
        prev = cur
    out.append(text[start:])
    return out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("text")
    args = parser.parse_args(argv)
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="replace")
    for cluster in graphemes(args.text):
        print(f"{cluster}\t{' '.join(f'U+{ord(c):04X}' for c in cluster)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
