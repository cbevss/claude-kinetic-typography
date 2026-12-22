<p align="center">
  <img src="assets/banner.svg" alt="Kinetic Typography: Type that moves with intent and can still be read" width="100%">
</p>

# Kinetic Typography

> Claude budgets reading time, splits text without breaking it, times words to speech and builds the animation in Remotion or GSAP.

[![Validate](https://github.com/cbevss/claude-kinetic-typography/actions/workflows/validate.yml/badge.svg)](https://github.com/cbevss/claude-kinetic-typography/actions/workflows/validate.yml)
[![Release](https://img.shields.io/github/v/release/cbevss/claude-kinetic-typography?sort=semver)](https://github.com/cbevss/claude-kinetic-typography/releases)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Agent Skills](https://img.shields.io/badge/Agent%20Skills-compatible-informational)](https://agentskills.io)
[![Claude Code](https://img.shields.io/badge/Claude%20Code-skill-8A63D2)](https://code.claude.com/docs/en/skills)

Animated type usually fails in one of two ways: it leaves before it has been read, or it falls apart on text that is not plain ASCII. This skill gives Claude the numbers for the first and tested code for both.

The clip below is a fictional five-second spot.

![Five-second spot: a headline rising word by word, then captions with the spoken word highlighted over a brand end line](assets/previews/spot.gif)

Rendered from `templates/remotion` with `examples/advanced` props using Remotion 4.0.551, converted by `scripts/make_preview.py` with FFmpeg 9.1.

## What it does

- Calculates how long text must hold still under the UK BCAP rules for TV supers, subtitle-style rules, or an editorial default, and checks a whole schedule, counting overlapping supers together.
- Splits copy by grapheme cluster (Unicode 18.0 rules), keeps Arabic and Indic words whole and can keep f-ligatures together.
- Turns word timestamps into caption pages and per-word frames, with optional beat snapping.
- Provides Remotion components and a GSAP SplitText version that share one preset file of entrances and an exit.

## Use cases

- Legal and offer supers on a TV or pre-roll advert that must survive clearance.
- Voice-over captions with the spoken word marked, for muted feeds.
- A headline sequence cut to a music bed.
- Localising a kinetic spot where the translated copy is longer.

## Install

Requires [Claude Code](https://code.claude.com/docs/en/setup). The commands use the [`skills` CLI](https://github.com/vercel-labs/skills), which needs Node.js 22.20 or newer.

Every project on this machine:

```bash
npx skills add cbevss/claude-kinetic-typography --agent claude-code --global --yes
```

One project (run in the project root):

```bash
npx skills add cbevss/claude-kinetic-typography --agent claude-code --yes
```

Without Node.js, clone the repository into your skills folder under the skill's name:

```bash
git clone https://github.com/cbevss/claude-kinetic-typography.git ~/.claude/skills/kinetic-typography
```

On Windows PowerShell use `git clone https://github.com/cbevss/claude-kinetic-typography.git "$HOME\.claude\skills\kinetic-typography"`. For a single project, clone into `.claude/skills/kinetic-typography` inside it.

Start a new Claude Code session, or run `/reload-skills`, then type `/kinetic-typography`.

To update: `npx skills update kinetic-typography --global`. To remove: `npx skills remove kinetic-typography --global --agent claude-code`.

To install the whole collection, see [Cinematic Production Director](https://github.com/cbevss/claude-cinematic-production-director).

## Use

Claude loads the skill when a task matches its description, or call it with `/kinetic-typography` followed by the task.

```text
/kinetic-typography check whether these supers can be read in this 20-second cut
Animate this headline word by word in Remotion and keep it legible on a phone
Turn this Whisper word-timestamp JSON into highlighted captions at 29.97 fps
Our terms super is three lines long and legal wants it on UK TV. How long must it hold?
The emoji in our animated captions break into pieces. Fix the splitting.
Make the words land on the beats in beats.json without losing lip sync
The tracking animation on the end card jitters. Find out why.
```

## Example output

`python scripts/reading_time.py check examples/basic/supers.json` (BCAP rule, 25 fps) gave:

| Super | Words | Hold available | Hold required | Verdict |
|---|---|---|---|---|
| Half price for your first month | 6 | 3.1 s | 3.2 s | short by 0.1 s |
| New members only. Then £14 a month. Cancel any time. | 10 | 2.8 s | 5.0 s | short by 2.2 s |

The entrance vocabulary, seeked to four moments by `examples/intermediate/capture.mjs` (GSAP 3.15.1, headless Chrome 159):

![Contact sheet of six text entrances at 0.1, 0.25, 0.45 and 1.2 seconds](assets/previews/entrances.png)

## Compatibility

| Item | Status |
|---|---|
| Python scripts, Python 3.13.14, Windows 11 | Tested |
| Remotion 4.0.551 template, installed Chrome | Tested |
| GSAP 3.15.1 version, headless Chrome 159 | Tested |
| FFmpeg 9.1 preview script | Tested |
| Remotion downloaded browser, Studio, Lambda; Firefox and Safari | Documented, not tested |
| Arabic, Indic and CJK text in rendered video | Conceptual |

Details and licences are in `references/compatibility.md`. Remotion needs a paid Company License for organisations of four or more people ([FAQ](https://www.remotion.dev/docs/license/faq)).

## Requirements

To use the guidance: Claude Code.

To run the scripts: Python 3.10 or newer (only 3.13 was tried), no packages. For video: Node.js (tested 26.15.1), Chrome, and `npm install` in the template or example folder. For preview GIFs: FFmpeg.

## Repository structure

```text
SKILL.md                     instructions Claude loads
references/                  fundamentals, workflows, techniques, QC, troubleshooting, sources
scripts/reading_time.py      hold budgets, schedule check, minimum font size
scripts/split_text.py        lines, words and animation units
scripts/graphemes.py         Unicode grapheme segmentation (tables generated beside it)
scripts/caption_frames.py    word timestamps to frames
scripts/make_preview.py      video to GIF or contact sheet
templates/remotion/          Remotion project and reusable components
templates/gsap/              SplitText implementation of the same presets
templates/                   type brief and schedule schema
examples/                    basic, intermediate, advanced
tests/                       pytest suite and Unicode conformance data
assets/previews/             output of this repository's code
```

## Testing and validation

```bash
python -m pip install -r tests/requirements.txt
python scripts/validate.py
python -m pytest tests -q
```

The tests cover the Unicode grapheme break test file, agreement between the Python and TypeScript splitters, the BCAP duration table, word counting, overlapping supers, caption frame maths, example files and every script's `--help`. The FFmpeg test skips without FFmpeg; the TypeScript comparison skips without Node.js 24 or newer. CI runs the two commands above on Ubuntu.

Local run on 2026-12-22 (Windows 11, Python 3.13.14, Node.js 26.15.1, FFmpeg 9.1): 64 passed, 0 failed, 0 skipped; validator 0 errors and 0 warnings. CI does not render video; the Remotion type check and render and the GSAP capture were run by hand.

## Troubleshooting

- A line jumps when the animation ends: split and unsplit text differ in kerning. Split from the first frame.
- Wrong font in some frames: load it with `loadFont()` before rendering or measuring.
- Remotion cannot download a browser: pass `--browser-executable` and `--chrome-mode=chrome-for-testing`.
- Caption warnings about characters per second: the voice-over is fast; edit the caption text.

More in `references/troubleshooting.md`.

## FAQ

**Is the `ad` rule an industry standard?** No. It is an editorial default chosen for this skill. Use `bcap` for UK TV legal text.

**Why not split every headline into letters?** It costs legibility and shaping, and words are what people read.

**Do I need Remotion?** No. The calculators and splitter are plain Python and there is a GSAP version.

**Are fonts included?** No. Inter is installed from npm under the SIL Open Font License.

## Known limitations

- Word counting cannot know which text is a brand name or how a number will be read aloud; use `--exclude` and check figures.
- Regulatory figures are for UK television. Other markets have their own rules.
- Script detection for keeping words whole is by code point range and may miss rarely used scripts.
- The caption planner places one speaker's words; it does not handle overlapping speech or shot changes.
- Captions in languages without spaces need phrases as tokens: the planner joins tokens with a space.
- `split.ts` does not do the CJK line-break handling that `split_text.py` does.
- The TypeScript splitter uses the runtime's Unicode version (17.0 in the Node.js tested); the Python one uses 18.0.

## Related skills

- [motion-graphics](https://github.com/cbevss/claude-motion-graphics): layout, shapes, lower thirds and choreography.
- [3d-typography](https://github.com/cbevss/claude-3d-typography): extruded and 3D text.
- [commercial-copywriting](https://github.com/cbevss/claude-commercial-copywriting): writing the words.
- [cinematic-logo-reveals](https://github.com/cbevss/claude-cinematic-logo-reveals): logo animation.
- [audio-beat-analysis](https://github.com/cbevss/claude-audio-beat-analysis): beat and onset times.
- [advanced-animation-easing](https://github.com/cbevss/claude-advanced-animation-easing): curve and spring mathematics.

The collection hub is [Cinematic Production Director](https://github.com/cbevss/claude-cinematic-production-director).

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md).

If this skill saves you time, a star helps other people find it.

## License

[MIT](LICENSE). The Unicode-derived data in `scripts/grapheme_tables.py` and `tests/data/` is under the [Unicode License v3](tests/data/UNICODE-LICENSE.txt). Remotion, GSAP and Inter keep their own licences and are not bundled.
