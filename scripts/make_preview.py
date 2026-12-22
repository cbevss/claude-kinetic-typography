#!/usr/bin/env python3
"""Turn a rendered clip into an optimised GIF, or a labelled-order contact sheet.

    python make_preview.py spot.mp4 --gif spot.gif --width 480 --fps 15
    python make_preview.py spot.mp4 --sheet sheet.png --at 0.2 1.0 2.0 --columns 3

FFmpeg is taken from --ffmpeg, the FFMPEG environment variable or PATH.
"""
from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


def gif_command(ffmpeg: str, source: Path, out: Path, width: int, fps: int) -> list[str]:
    graph = (f"fps={fps},scale={width}:-2:flags=lanczos,split[a][b];"
             "[a]palettegen=stats_mode=diff[p];[b][p]paletteuse=dither=bayer:bayer_scale=4:diff_mode=rectangle")
    return [ffmpeg, "-y", "-v", "error", "-i", str(source), "-filter_complex", graph, "-loop", "0", str(out)]


def frame_command(ffmpeg: str, source: Path, out: Path, seconds: float, width: int) -> list[str]:
    return [ffmpeg, "-y", "-v", "error", "-ss", f"{seconds:.3f}", "-i", str(source), "-frames:v", "1",
            "-vf", f"scale={width}:-2:flags=lanczos,pad=iw+8:ih+8:4:4:color=0x808080", str(out)]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("source", type=Path)
    target = parser.add_mutually_exclusive_group(required=True)
    target.add_argument("--gif", type=Path)
    target.add_argument("--sheet", type=Path)
    parser.add_argument("--at", type=float, nargs="+", help="seconds to sample for --sheet")
    parser.add_argument("--columns", type=int, default=3)
    parser.add_argument("--width", type=int, default=480, help="GIF width, or width of each sheet cell")
    parser.add_argument("--fps", type=int, default=15)
    parser.add_argument("--ffmpeg", default=os.environ.get("FFMPEG") or shutil.which("ffmpeg"))
    args = parser.parse_args(argv)
    if args.sheet and not args.at:
        parser.error("--sheet needs --at")
    if not args.ffmpeg:
        print("ffmpeg not found: install it, set FFMPEG or pass --ffmpeg", file=sys.stderr)
        return 2
    if not args.source.is_file():
        print(f"no such file: {args.source}", file=sys.stderr)
        return 2
    try:
        if args.gif:
            args.gif.parent.mkdir(parents=True, exist_ok=True)
            subprocess.run(gif_command(args.ffmpeg, args.source, args.gif, args.width, args.fps), check=True)
        else:
            args.sheet.parent.mkdir(parents=True, exist_ok=True)
            with tempfile.TemporaryDirectory() as temp:
                for i, seconds in enumerate(args.at):
                    cell = Path(temp) / f"{i:03d}.png"
                    subprocess.run(frame_command(args.ffmpeg, args.source, cell, seconds, args.width), check=True)
                    if not cell.exists():
                        print(f"no frame at {seconds} s", file=sys.stderr)
                        return 2
                rows = -(-len(args.at) // args.columns)
                subprocess.run([args.ffmpeg, "-y", "-v", "error", "-i", str(Path(temp) / "%03d.png"),
                                "-vf", f"tile={args.columns}x{rows}:color=0x808080", "-frames:v", "1",
                                str(args.sheet)], check=True)
    except subprocess.CalledProcessError as problem:
        print(f"ffmpeg failed with exit code {problem.returncode}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
