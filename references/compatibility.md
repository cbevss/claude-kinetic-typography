# Compatibility

| Item | Status | Detail |
|---|---|---|
| Python scripts | Tested | 3.13.14, Windows 11; standard library only |
| Grapheme segmentation | Tested | Unicode 18.0.0 data; all 853 cases of GraphemeBreakTest.txt pass |
| Remotion template | Tested | remotion, @remotion/cli, fonts, layout-utils 4.0.551; React 19.3.1; TypeScript 5.9.3; Node.js 26.15.1; type check, a 150-frame render and stills of all six presets, with installed Chrome |
| Remotion's own downloaded headless browser | Documented, not tested | renders here used `--browser-executable` |
| Remotion Studio and Lambda | Documented, not tested | |
| GSAP version | Tested | GSAP 3.15.1 (SplitText, CustomEase), headless Chrome 159 |
| GSAP in Firefox and Safari | Documented, not tested | |
| `Intl.Segmenter` | Tested | Chrome 159 and Node.js 26.15.1 (ICU 78.3, Unicode 17); MDN lists it as widely available since April 2024 |
| FFmpeg preview script | Tested | FFmpeg 9.1 |
| Arabic, Hebrew, Indic and CJK rendering in video | Conceptual | splitting is unit-tested; no render of those scripts was reviewed |
| Caption planner with real speech-to-text output | Conceptual | tested with hand-written timestamps in the documented shapes |

## Licences

- Remotion is source-available, not open source. It is free for individuals, organisations of up to three people and most non-profits; others need a paid Company License, and a client's headcount is added to an agency's when the client owns or operates the Remotion project (not when it only receives the video). Read https://www.remotion.dev/docs/license/faq before commercial work.
- GSAP is free, including SplitText and commercial use, under GSAP's standard licence, which prohibits use in no-code animation builders that compete with Webflow without written consent.
- Inter is under the SIL Open Font License 1.1; it is installed by npm and not committed here.
- The Unicode data in `scripts/grapheme_tables.py` and `tests/data/` is under the Unicode License v3 (`tests/data/UNICODE-LICENSE.txt`).

## Version notes

SplitText was rewritten in GSAP 3.13, which added `mask`, `autoSplit`, `onSplit` and `aria`; earlier versions ignore them. `new SplitText(el, config)` and `SplitText.create(el, config)` take the same options in 3.15.1. `useDelayRender()` needs Remotion 4.0.342; before that use the global `delayRender()` and `continueRender()`. `breakOnSilenceAfterMilliseconds` in `createTikTokStyleCaptions` needs 4.0.514.
