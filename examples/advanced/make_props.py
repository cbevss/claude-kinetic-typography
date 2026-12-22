#!/usr/bin/env python3
"""Build Remotion input props from words.json using the skill's caption planner."""
import argparse
import json
import sys
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "scripts"))
import caption_frames  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=HERE / "out" / "props.json")
    args = parser.parse_args()
    words = caption_frames.load_words(json.loads((HERE / "words.json").read_text(encoding="utf-8")))
    plan = caption_frames.build(words, caption_frames.Options(fps=Fraction(30), tail=0.2))
    for warning in plan["warnings"]:
        print("warning:", warning, file=sys.stderr)
    props = {"brand": "TIDEWELL", "headline": "Brewed\novernight", "headlineEnd": 72,
             "tag": "Cold brew", "captions": {"durationInFrames": plan["durationInFrames"], "pages": plan["pages"]},
             "accent": "#c2491d", "ink": "#14213d", "paper": "#f4efe6"}
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(props, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(f"{len(plan['pages'])} caption pages, {plan['durationInFrames']} frames")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
