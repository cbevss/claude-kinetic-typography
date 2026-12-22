#!/usr/bin/env python3
"""Reading-time budgets for on-screen text.

    python reading_time.py text "Order by Friday. Free delivery." --rule ad --fps 30
    python reading_time.py check supers.json
    python reading_time.py size --video-height 1080 --x-height 0.546

Rules (sources in references/sources.md):
  bcap      UK TV legal supers: 0.2 s per word plus 2 s (9 words or fewer) or
            3 s (10 or more); 0.25 s per word when more than two full lines.
  subtitle  Netflix English adult ceiling: 20 characters per second, 20 frames minimum.
            Other languages differ: pass --cps (or "cps" in a schedule).
  bbc       BBC subtitle target minimum: 0.3 s per word.
  ad        This skill's editorial default for headline supers, not a standard:
            0.6 s to find the text plus 0.3 s per word, never under 1.0 s.
Hold means time fully visible and still. Entrance and exit animation are added on top.
"""
from __future__ import annotations

import argparse
import json
import math
import re
import sys
from fractions import Fraction
from pathlib import Path

RULES = ("ad", "bcap", "subtitle", "bbc")


def spoken_number_words(digits: str) -> int:
    """Words in a whole number as read aloud, leaving out 'hundred', 'thousand' and 'and'."""
    if len(digits) > 1 and digits[0] == "0":        # codes and phone numbers are read digit by digit
        return len(digits)
    n = int(digits)
    if 1100 <= n <= 9999 and n // 100 % 10:         # "twelve fifty-five", BCAP's own example for 1,255
        return spoken_number_words(str(n // 100)) + (spoken_number_words(str(n % 100)) if n % 100 else 0)
    if n < 20:
        return 1
    if n < 100:
        return 1 if n % 10 == 0 else 2
    for scale in (10**9, 10**6, 1000, 100):
        if n >= scale:
            head, rest = divmod(n, scale)
            extra = 1 if scale >= 10**6 else 0      # "million" and "billion" are counted
            return (spoken_number_words(str(head)) + extra
                    + (spoken_number_words(str(rest)) if rest else 0))
    return 1


# Scripts written without spaces: Thai to Myanmar, Khmer, kana, Han.
UNSPACED = re.compile("[\u0e00-\u0eff\u1000-\u109f\u1780-\u17ff\u3040-\u30ff\u3400-\u9fff\uf900-\ufaff"
                      "\U00020000-\U0003ffff]")
URL = re.compile(r"https?://\S+|www\.\S+|[\w-]+(\.[\w-]+)*\.[a-z]{2,}(/\S*)?")
EDGES = ".,;:!?\"'()[]{}\u2018\u2019\u201c\u201d*+&%\u00a3$\u20ac-"


def _token_words(bare: str) -> int:
    if not bare:
        return 0
    if re.fullmatch(r"\d+:\d+", bare):              # clock times
        return sum(0 if set(p) == {"0"} else spoken_number_words(p) for p in bare.split(":"))
    if re.fullmatch(r"\d[\d,]*(\.\d+)?", bare):
        whole, _, fraction = bare.replace(",", "").partition(".")
        return spoken_number_words(whole) + (spoken_number_words(fraction) if fraction.strip("0") else 0)
    if "-" in bare:
        return sum(_token_words(p.strip(EDGES)) for p in bare.split("-"))
    return 1


def count_words(text: str, exclude: list[str] | None = None) -> int:
    """Word count following BCAP guidance 8.5 to 8.7 as far as text alone allows."""
    for phrase in exclude or []:
        text = re.sub(re.escape(phrase), " ", text, flags=re.IGNORECASE)
    total = 0
    for token in re.split(r"[\s\u2013\u2014]+", text):
        bare = token.strip(EDGES)
        if "@" in bare or URL.fullmatch(bare):
            total += 1
        else:
            total += sum(_token_words(part.strip(EDGES)) for part in bare.split("/"))
    return total


def hold_seconds(text: str, rule: str, full_lines: int = 1, significant: bool = False,
                 exclude: list[str] | None = None, fps: float = 30.0, cps: float | None = None) -> float:
    """Minimum time the text must be fully visible."""
    if fps <= 0 or (cps is not None and cps <= 0):
        raise ValueError("fps and cps must be positive")
    if UNSPACED.search(text) and not (rule == "subtitle" and cps):
        raise ValueError("this script has no spaces, so words cannot be counted: use the subtitle rule with a "
                         "characters-per-second figure for the language (Netflix: Japanese 4, Chinese 9)")
    words = count_words(text, exclude)
    if words == 0:
        return 0.0
    if rule == "bcap":
        per_word = 0.25 if full_lines > 2 else 0.2
        recognition = 2.0 if words <= 9 else 3.0
        if significant:
            recognition += 2.0
        return round(words * per_word + recognition, 3)
    if rule == "subtitle":
        characters = len(" ".join(text.split()))
        return round(max(characters / (cps or 20.0), 20.0 / fps), 3)
    if rule == "bbc":
        return round(words * 0.3, 3)
    if rule == "ad":
        return round(max(1.0, 0.6 + 0.3 * words) + (2.0 if significant else 0.0), 3)
    raise ValueError(f"unknown rule {rule!r}; choose from {', '.join(RULES)}")


def to_frames(seconds: float, fps: float) -> int:
    """Frames needed to cover a duration: rounds up, tolerating float noise."""
    return math.ceil(seconds * fps - 1e-6)


def min_font_size(video_height: int, x_height: float, lines_at_1080: int = 30,
                  video_width: int | None = None) -> int:
    """CSS px font size whose x-height reaches the BCAP minimum line height.

    With video_width the shorter side is used, so a portrait frame is not scaled by its long side.
    """
    side = min(video_height, video_width or video_height)
    return math.ceil(lines_at_1080 * side / 1080 / x_height - 1e-9)


def check_schedule(data: dict) -> list[dict]:
    """Check each super's own still time against every word on screen with it (BCAP 8.4).

    Text that overlaps a super only partly still counts in full, which errs on the long side.
    """
    fps = float(Fraction(str(data.get("fps", 30))))
    rule = data.get("rule", "ad")
    supers = sorted(data["supers"], key=lambda s: (s["in"], s["out"]))
    results = []
    for item in supers:
        if item["out"] <= item["in"]:
            raise ValueError(f"super {item.get('id', item['text'])!r}: out must be after in")
        together = [o for o in supers if o is not item and o["in"] < item["out"] and item["in"] < o["out"]]
        text = " ".join([item["text"]] + [o["text"] for o in together])
        exclude = [phrase for o in [item] + together for phrase in o.get("exclude", [])]
        available = item["out"] - item["in"] - item.get("in_anim", 0.0) - item.get("out_anim", 0.0)
        required = hold_seconds(text, rule, item.get("full_lines", 1), item.get("significant", False),
                                exclude, fps, data.get("cps"))
        results.append({
            "id": item.get("id", item["text"][:24]),
            "words": None if UNSPACED.search(text) else count_words(text, exclude),
            "counted_with": [o.get("id", o["text"][:24]) for o in together],
            "available_s": round(available, 3),
            "required_s": required,
            "required_frames": to_frames(required, fps),
            "ok": available + 1e-9 >= required,
            "shortfall_s": round(max(0.0, required - available), 3),
        })
    return results


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    text = sub.add_parser("text", help="budget for one piece of copy")
    text.add_argument("copy")
    text.add_argument("--rule", choices=RULES, default="ad")
    text.add_argument("--fps", type=Fraction, default=Fraction(30), help="e.g. 25 or 30000/1001")
    text.add_argument("--cps", type=float, help="characters per second for --rule subtitle, default 20")
    text.add_argument("--full-lines", type=int, default=1)
    text.add_argument("--significant", action="store_true", help="qualifier the viewer must not miss")
    text.add_argument("--exclude", action="append", help="brand name not to count; repeatable")
    text.add_argument("--in-anim", type=float, default=0.0, help="entrance seconds")
    text.add_argument("--out-anim", type=float, default=0.0, help="exit seconds")
    check = sub.add_parser("check", help="check a JSON schedule; exit 1 if any super is too short")
    check.add_argument("schedule", type=Path)
    size = sub.add_parser("size", help="minimum font size from the BCAP line height")
    size.add_argument("--video-height", type=int, default=1080)
    size.add_argument("--video-width", type=int, help="give this for portrait or square frames")
    size.add_argument("--x-height", type=float, required=True, help="x-height divided by font size")
    size.add_argument("--lines", type=int, default=30, help="30 preferred, 26 on an opaque block")
    args = parser.parse_args(argv)

    if args.command == "text":
        try:
            hold = hold_seconds(args.copy, args.rule, args.full_lines, args.significant,
                                args.exclude, float(args.fps), args.cps)
        except ValueError as problem:
            print(f"error: {problem}", file=sys.stderr)
            return 2
        total = hold + args.in_anim + args.out_anim
        words = None if UNSPACED.search(args.copy) else count_words(args.copy, args.exclude)
        print(json.dumps({"rule": args.rule, "words": words, "hold_s": hold,
                          "hold_frames": to_frames(hold, float(args.fps)),
                          "total_s": round(total, 3), "total_frames": to_frames(total, float(args.fps)),
                          "words_per_second": round(words / hold, 2) if hold and words is not None else None}, indent=2))
        return 0
    if args.command == "size":
        if not 0.2 <= args.x_height <= 0.9:
            print("--x-height is a ratio of font size, typically 0.45 to 0.58", file=sys.stderr)
            return 2
        print(min_font_size(args.video_height, args.x_height, args.lines, args.video_width))
        return 0
    try:
        results = check_schedule(json.loads(args.schedule.read_text(encoding="utf-8-sig")))
    except (OSError, ValueError, KeyError, TypeError) as problem:
        print(f"{args.schedule}: {problem}", file=sys.stderr)
        return 2
    print(json.dumps(results, indent=2))
    return 0 if all(r["ok"] for r in results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
