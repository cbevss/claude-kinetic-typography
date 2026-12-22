#!/usr/bin/env python3
"""Turn word timestamps into caption pages with per-word animation frames.

Accepts any of:
  [{"word": "Cold", "start": 0.42, "end": 0.71}, ...]     seconds
  {"words": [...]}  or  {"segments": [{"words": [...]}]}  Whisper-style verbose JSON
  [{"text": " Cold", "startMs": 420, "endMs": 710}, ...]  Remotion Caption objects

    python caption_frames.py words.json --fps 30 --out plan.json
    python caption_frames.py words.json --fps 30000/1001 --beats beats.json

Frames are half-open: a page or word is visible while start <= frame < end.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from dataclasses import asdict, dataclass
from fractions import Fraction
from pathlib import Path

SENTENCE_END = (".", "!", "?", "\u2026", "\u3002", "\uff1f", "\uff01")


@dataclass
class Options:
    fps: Fraction = Fraction(30)
    max_words: int = 5          # words per page
    max_chars: int = 42         # characters per page (all lines together)
    max_gap: float = 0.5        # a pause this long starts a new page, seconds
    lead: int = 2               # frames a word appears before it is spoken
    tail: float = 0.4           # page stays this long after its last word, seconds
    min_page: float = 1.0       # minimum page duration, seconds
    gap_frames: int = 2         # blank frames kept between consecutive pages
    max_cps: float = 20.0       # warn above this many characters per second
    snap_window: float = 0.08   # word starts move to a beat this close, seconds


def load_words(data) -> list[dict]:
    """Normalise the accepted shapes to [{"text", "start", "end"}] in seconds."""
    if isinstance(data, dict):
        if "words" in data:
            data = data["words"]
        elif "segments" in data:
            data = [w for segment in data["segments"] for w in segment.get("words", [])]
        else:
            raise ValueError("expected a list, or an object with 'words' or 'segments'")
    words = []
    for number, item in enumerate(data):
        if "startMs" in item:
            start, end = item["startMs"] / 1000, item["endMs"] / 1000
        elif "start" in item and "end" in item:
            start, end = item["start"], item["end"]
        else:
            raise ValueError(f"word {number}: needs start/end (seconds) or startMs/endMs")
        text = str(item.get("word", item.get("text", ""))).strip()
        if not text:
            continue
        if start < 0 or end < start:
            raise ValueError(f"word {number} ({text!r}): bad times {start} to {end}")
        words.append({"text": text, "start": float(start), "end": float(end)})
    if any(b["start"] < a["start"] for a, b in zip(words, words[1:])):
        raise ValueError("words are not in time order")
    return words


def frame_at(seconds: float, fps: Fraction) -> int:
    """Nearest frame, halves rounding up, computed exactly for NTSC rates."""
    return math.floor(Fraction(str(round(seconds, 6))) * fps + Fraction(1, 2))


def snap(seconds: float, beats: list[float], window: float) -> float:
    near = min(beats, key=lambda b: abs(b - seconds), default=None)
    return near if near is not None and abs(near - seconds) <= window else seconds


def paginate(words: list[dict], options: Options) -> list[list[dict]]:
    pages: list[list[dict]] = []
    for word in words:
        page = pages[-1] if pages else None
        if page:
            length = len(" ".join(w["text"] for w in page + [word]))
            full = len(page) >= options.max_words or length > options.max_chars
            paused = word["start"] - page[-1]["end"] >= options.max_gap
            ended = page[-1]["text"].rstrip("\"'\u201d\u2019)").endswith(SENTENCE_END)
        if not page or full or paused or ended:
            pages.append([word])
        else:
            page.append(word)
    return pages


def build(words: list[dict], options: Options, beats: list[float] | None = None) -> dict:
    fps = options.fps
    raw_pages = paginate(words, options)
    starts = []
    for page in raw_pages:
        for word in page:
            when = snap(word["start"], beats or [], options.snap_window)
            word["frame"] = max(0, frame_at(when, fps) - options.lead)
        starts.append(page[0]["frame"])

    pages, warnings = [], []
    previous_end = 0
    for number, page in enumerate(raw_pages):
        start = max(starts[number], previous_end)
        spoken_end = frame_at(page[-1]["end"], fps)
        wanted = max(spoken_end + frame_at(options.tail, fps), start + frame_at(options.min_page, fps))
        if number + 1 < len(raw_pages):
            limit = starts[number + 1] - options.gap_frames
            # Close short gaps (under half a second) so the screen does not blink.
            end = limit if limit - wanted < frame_at(0.5, fps) else wanted
        else:
            end = wanted
        end = max(end, start + 1)
        out_words = []
        for i, word in enumerate(page):
            earliest = out_words[-1]["startFrame"] + 1 if out_words else start
            w_start = min(max(word["frame"], earliest), end - 1)    # one active word at a time
            following = page[i + 1]["frame"] if i + 1 < len(page) else end
            w_end = max(w_start + 1, min(following, end))
            out_words.append({"text": word["text"], "startFrame": w_start, "endFrame": w_end})
        text = " ".join(w["text"] for w in page)
        seconds = float((end - start) / fps)
        cps = len(text) / seconds
        if cps > options.max_cps:
            warnings.append(f"page {number} {text!r}: {cps:.1f} characters per second")
        if seconds < options.min_page - float(1 / fps):
            warnings.append(f"page {number} {text!r}: on screen {seconds:.2f} s, under {options.min_page} s")
        pages.append({"text": text, "startFrame": start, "endFrame": end, "cps": round(cps, 1),
                      "words": out_words})
        previous_end = end
    settings = {**asdict(options), "fps": str(options.fps)}
    return {"fps": float(fps), "durationInFrames": previous_end, "options": settings,
            "pages": pages, "warnings": warnings}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("words", type=Path, help="word timestamp JSON")
    parser.add_argument("--out", type=Path, help="write the plan here instead of stdout")
    parser.add_argument("--beats", type=Path, help='beat times in seconds: [0.5, 1.0] or {"beats": [...]}')
    parser.add_argument("--strict", action="store_true", help="exit 1 if the plan has warnings")
    defaults = Options()
    parser.add_argument("--fps", type=Fraction, default=defaults.fps)
    for name in ("max_words", "max_chars", "lead", "gap_frames"):
        parser.add_argument("--" + name.replace("_", "-"), type=int, default=getattr(defaults, name))
    for name in ("max_gap", "tail", "min_page", "max_cps", "snap_window"):
        parser.add_argument("--" + name.replace("_", "-"), type=float, default=getattr(defaults, name))
    args = parser.parse_args(argv)
    if args.fps <= 0:
        parser.error("--fps must be positive")
    options = Options(**{k: getattr(args, k) for k in asdict(defaults)})
    try:
        words = load_words(json.loads(args.words.read_text(encoding="utf-8-sig")))
        beats = None
        if args.beats:
            beats = json.loads(args.beats.read_text(encoding="utf-8-sig"))
            beats = beats["beats"] if isinstance(beats, dict) else beats
        plan = build(words, options, beats)
    except (OSError, ValueError, KeyError, TypeError) as problem:
        print(f"error: {problem}", file=sys.stderr)
        return 2
    text = json.dumps(plan, ensure_ascii=False, indent=2) + "\n"
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(text, encoding="utf-8", newline="\n")
        print(f"{len(plan['pages'])} pages, {plan['durationInFrames']} frames -> {args.out.name}")
    else:
        sys.stdout.reconfigure(encoding="utf-8")
        print(text, end="")
    for warning in plan["warnings"]:
        print(f"warning: {warning}", file=sys.stderr)
    return 1 if args.strict and plan["warnings"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
